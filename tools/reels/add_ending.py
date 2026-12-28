# Adds a call to action ending to a finished reel. Uses the helpers in my_name_is_ryan_v2.py (copy it next to this file as mk2.py)
# Add a call to action ending to a finished reel without touching what is already there.
# The song is found inside the finished mix, its fade-out is filled back in, and it carries on under the new shots.
import sys,os; key,out=sys.argv[1:3]; prev=len(sys.argv)>3
src=open(__file__.replace('add_ending.py','mk2.py')).read(); a_=sys.argv; sys.argv=['x',key,out]; exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('key,out=')]); sys.argv=a_
import subprocess,numpy as np
from PIL import Image
from scipy.signal import correlate
SR=48000
def fz(z,l,t): return (z,min(1,max(0,l*z/(z-1))),min(1,max(0,t*z/(z-1))))
J=dict(
 walk=('He_Walked_To_Venice_v2.mp4','crm/houston.mp3',130.965,88,.45,(16.3,18.6),[('nm/k/adforme_198.mov',.9,3.6,fz(1.25,.02,.16))],[(['*Follow along*',"It's easier than *walking*"],0)]),
 arm=('../../../../../dev/shm/e/two.mov','crm/iq.mp3',137.563,84,.001,(9,13.4),[('../../../../../dev/shm/e/thumb.mp4',0,2.857,(1,.5,.5))],[(['So does the','*follow button*'],0)]))
f,song,md,bpm,fd,ref,vis,txt=J[key]; bt=60/bpm
def au(p,ch=2,*a): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error',*a,'-i',p,'-vn','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
N0=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
x=au(f); n0=round(N0*SR/F); x=np.pad(x,((0,max(0,n0-len(x))),(0,0)))[:n0]; s=au(song)
w=x[int(ref[0]*SR):int(ref[1]*SR)].mean(1); c=correlate(s.mean(1),w,'valid',method='fft'); e=np.convolve(s.mean(1)**2,np.ones(1),'same'); e=np.cumsum(np.r_[0,e]); e=e[len(w):]-e[:-len(w)]; r=c/np.sqrt(e*(w**2).sum()+1e-9)
k=int(r.argmax()); off=k-int(ref[0]*SR); g=c[k]/e[k]; print(key,'song match',round(float(r[k]),3),'song at zero',round(off/SR,3),'gain',round(float(g),3))
last=slice(n0-int(2.2*SR),n0-int((fd+.02)*SR)); sl=s[off+last.start:off+last.stop]; gl=float((x[last]*sl).sum()/(sl**2).sum()); print('gain just before the end',round(gl,3))
d=(md*SR-off)/SR; T0=N0/F; L=sum(v[2] for v in vis); nb=np.ceil((T0+L-d)/bt-.1); N=round((d+nb*bt)*F)-N0; n1=round((N0+N)*SR/F)
y=np.zeros((n1,2),np.float32); y[:n0]=x; m=s[off:off+n1]
fade=np.zeros(n1,np.float32); q=int(fd*SR); fade[n0-q:n0]=1-np.linspace(1,0,q); fade[n0:]=1
G=np.full(n1,gl,np.float32); u=int(.25*SR); G[n0-u:n0]=np.linspace(gl,max(g,gl),u); G[n0:]=max(g,gl); G[:n0-u]=gl
y+=m*(fade*gl)[:,None]; y+=m*(G-gl)[:,None]; z=int(.6*SR); y[-z:]*=np.linspace(1,0,z)[:,None]; pk=np.abs(y).max(); y=np.clip(y,-.86,.86); print('peak',round(float(pk),2),'new length',round((N0+N)/F,2),'ending',round(N/F,2))
P0=P; seg=[]; left=N
for i,(c_,a,L_,fr) in enumerate(vis): n=left if i==len(vis)-1 else round(L_*F); seg.append((c_,a,n,fr)); left-=n
T=[(text(l,*((128,1440) if key=='arm' else (112,1180))),0,N) for l,_ in txt]; frs=[]
A=globals().get('A',{}); 
for c_,*_ in vis: A[c_]=P+c_
def paint(fr):
    fr=np.array(fr,np.uint8)
    for (y0,c,ia),a,b in T: p=fr[y0:y0+c.shape[0]]; p[:]=np.clip(p.astype(np.float32)*ia+c,0,255).astype(np.uint8)
    return fr
if prev:
    I=[Image.fromarray(paint(frames((c_,a+i/F,*fr),1)[0])).resize((270,480)) for c_,a,n,fr in seg for i in (0,n//4,n//2,3*n//4,n-2)]
    O=Image.new('RGB',(270*len(I),480)); [O.paste(i,(270*j,0)) for j,i in enumerate(I)]; O.save(out); sys.exit()
t='/dev/shm/tail_%s.mp4'%key; wv='/dev/shm/tail_%s.f32'%key; y.astype(np.float32).tofile(wv)
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',t],stdin=subprocess.PIPE)
for c_,a,n,fr in seg:
    for i in frames((c_,a,*fr),n): e.stdin.write(paint(i).tobytes())
e.stdin.close(); assert e.wait()==0
open('/dev/shm/l_%s.txt'%key,'w').write(f"file '{P+f}'\nfile '{t}'\n")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','/dev/shm/l_%s.txt'%key,'-f','f32le','-ar',str(SR),'-ac','2','-i',wv,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',out],check=True)
[os.remove(p) for p in (t,wv,'/dev/shm/l_%s.txt'%key)]; print('done')
