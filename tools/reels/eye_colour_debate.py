# short street recut: eye colour argument. python3 ey.py out.mp4 [prev]
import os
src=open('mk2.py').read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('def build(')])
from scipy.signal import butter,sosfilt
SR=48000
for n in '1367': A['e'+n]=P+f'eyesrc/e{n}.mp4'
def zc(z,fx,fy,ox=.5,oy=.38): return (z,min(1,max(0,(fx*z-ox)/(z-1))),min(1,max(0,(fy*z-oy)/(z-1))))
her=zc(1.75,.43,.56,.5,.45); herb=zc(1.9,.42,.57,.45,.45)
TOP=['Most attractive','eye colour?']
S=[('e1',32.60,33.84,zc(1.6,.50,.57,.5,.45),[(['Blue eyes *beautiful*'],32.6)]),
 ('e1',33.84,34.86,zc(2.0,.45,.57,.5,.45),[(['Green eyes *greedy*'],33.84)]),
 ('e1',34.90,36.0,zc(2.3,.46,.56,.45,.45),[(['Brown eyes *ugly*'],34.9)]),
 ('e3',86.18,87.14,zc(1.9,.45,.33,.45,.42),[(['Obviously *green*'],86.18)]),
 ('e7',17.76,19.26,zc(1.35,.25,.50,.45,.45),[(['Everyone says *blue*'],17.76)]),
 ('e7',19.26,20.12,zc(1.35,.25,.50,.45,.45),[(['Everyone says *green*'],19.26)]),
 ('e7',20.62,21.80,zc(1.75,.27,.52,.45,.45),[(['but not a lot of','people say *brown*'],20.62)]),
 ('e1',61.48,63.60,zc(1.85,.40,.47,.47,.45),[(['*Blue*, yeah'],61.48),(['without question','of a doubt'],62.45)]),
 ('e6',200.18,201.44,zc(1.6,.33,.23,.45,.40),[(['I do think blue','are *special*'],200.18)]),
 ('e6',202.10,203.14,zc(2.0,.34,.23,.45,.42),[(["but they're *scary*"],202.1)]),
 ('e1',47.06,48.7,zc(2.1,.50,.735,.5,.47),[(['*Her* eyes'],47.06)]),
 ('e1',95.56,100.66,zc(1.6,.52,.47,.5,.42),[(['This was us filming an ad','for a *mobile app*'],95.56),(['Want the same for yours?','DM *STREET*'],98.1)])]
out=sys.argv[1]; prev=len(sys.argv)>2; import cv2; TP=[None]
def hide(fr):  # soften the phone notification so the sender's name can't be read; follows the app icon
    fr=fr.copy()
    if TP[0] is None: TP[0]=REF
    r=cv2.matchTemplate(fr[550:1100],TP[0],cv2.TM_CCOEFF_NORMED); _,v,_,(x,y)=cv2.minMaxLoc(r); y+=550; hits.append((x,y,round(float(v),2)))
    a=fr[y-8:y+62,x+46:x+392]; m=np.zeros(a.shape[:2],np.float32); m[8:-8,8:-8]=1; m=cv2.GaussianBlur(m,(15,15),0)[...,None]; b=cv2.GaussianBlur(a,(0,0),22); a[:]=(a*(1-m)+b*m).astype(np.uint8); return fr
hits=[]; q=0; T=[]; au=[]; seg=[]
for k,a,b,fr,caps in S:
    n=round((b-a)*F); seg.append(((k,a,*fr),n)); au.append((k,a,q,n))
    for i,(l,t) in enumerate(caps):
        T.append((text(l,104,1420),q+round((t-a)*F),q+(round((caps[i+1][1]-a)*F) if i+1<len(caps) else n)))
    q+=n
last=q-seg[-1][1]-seg[-2][1]; T.append((text(TOP,92,330),0,last)); TOT=q
sm=lambda f:round(f*SR/F); L=np.zeros(sm(TOT),np.float32); hp=butter(3,95,'hp',fs=SR,output='sos')
for k,a,st,n in au:
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(n/F),'-i',A[k],'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    x=sosfilt(hp,np.frombuffer(b,np.float32)).astype(np.float32)[:sm(st+n)-sm(st)]; f=x[:len(x)//960*960].reshape(-1,960); r=np.sqrt((f**2).mean(1)); r=np.sqrt((r[r>r.max()*.25]**2).mean()); x*=min(6,.17/r)
    w=int(.008*SR); x[:w]*=np.linspace(0,1,w); x[-w:]*=np.linspace(1,0,w); L[sm(st):sm(st)+len(x)]=x
L=np.tanh(L*1.05)/1.05*.95; print('total',TOT,round(TOT/F,2),'s; cuts',[a[2] for a in au])
def paint(fr,q):
    fr=np.array(fr,np.uint8)
    for (y0,c,ia),a,b in T:
        if a<=q<b: p=fr[y0:y0+c.shape[0]]; p[:]=np.clip(p.astype(np.float32)*ia+c,0,255).astype(np.uint8)
    return fr
if prev:
    O=[];q=0
    for s,n in seg:
        for p in (0,n//2,n-1): O.append(Image.fromarray(paint(frames((s[0],s[1]+p/F,*s[2:]),1)[0],q+p)).resize((198,352)))
        q+=n
    im=Image.new('RGB',(10*198,3*352)); [im.paste(x,(i%10*198,i//10*352)) for i,x in enumerate(O)]; im.save(out); sys.exit()
wav=out+'.f32'; np.repeat(L[:,None],2,1).astype(np.float32).tofile(wav)
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','256k','-movflags','+faststart',out],stdin=subprocess.PIPE)
q=0
for s,n in seg:
    lut=(255*(np.arange(256)/255)**(.78 if s[0]=='e7' else 1)).astype(np.uint8)
    A_=frames(s,n)
    if s[1]==47.06:
        k=27; REF=A_[k][755:815,288:335].copy(); A_=[hide(f) for f in A_]; print(hits)
    for fr in A_: fr=lut[fr]; e.stdin.write(paint(fr,q).tobytes()); q+=1
e.stdin.close(); assert e.wait()==0; os.remove(wav); print('done',q)
