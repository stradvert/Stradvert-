# "Asking strangers for $20": three asks, the first stranger is a dog. Own voices, Ryan's own tune ducked underneath, music stops for the last answer
import re
src=open(__file__.replace('asking_for_20.py','mk2.py')).read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('key,out=')])
from scipy.signal import butter,sosfilt
SR=48000; J='jps'; MUS=P+'crm/ausgang.mp3'; M0=61.05; BT=.4765
def fz(z,l,t): return (z,min(1,max(0,l*z/(z-1))),min(1,max(0,t*z/(z-1)))) if z>1 else ()   # static punch-in, l/t = left/top edge kept
dg=fz(1.3,.02,.2); tl=fz(1.42,.24,.22); tl2=fz(1.3,.14,.22); br=fz(1.2,.14,.16); b0=fz(1.25,.14,.12)
# start, end, framing, captions (text, start), speech audible until
S=[(3.2,4.75,dg,[(['Can I borrow *$20*','for petrol?'],3.2)],None),
 (5.25,7.7,fz(1.3,.02,.05),[(['No?'],5.95),(['Never mind'],6.3),(None,7.0)],None),
 (26.3,27.6,fz(1.3,.2,.1),[(['Can I borrow *$20*','for petrol?'],26.3)],None),
 (27.9,28.78,tl,[(['What?'],27.9),(['*Petrol*'],28.3)],None),
 (31.0,33.75,tl,[(['Sorry, my *English*','is not that...'],31.0),(['Can I borrow *$20*','for petrol?'],32.36)],None),
 (34.1,36.42,tl,[(['Can *you* borrow *me*','$20 for petrol?'],34.1)],None),
 (37.45,38.72,fz(1.75,.36,.19),[(["No, I *don't have*",'money, sorry'],37.45)],None),
 (40.4,41.57,tl2,[(['Times are *tough*'],40.4)],None),
 (75.15,77.68,b0,[(['Can I borrow *$20*','for petrol?'],75.4)],None),
 (80.2,82.42,br,[(['Parla *italiano?*'],80.4),(['*Russo?*'],81.93)],None),
 (85.25,87.08,(),[(["So no, I can't",'borrow *$20?*'],85.3)],None),
 (87.8,89.95,(),[(['No?'],87.8),(None,88.35)],88.45),
 (93.0,95.83,(),[],93.0)]
out=sys.argv[1]; prev=len(sys.argv)>2; seg=[];T=[];au=[];q=0;pos=[]
for a,b,fr,caps,til in S:
    n=round((b-a)*F); seg.append((J,a,*fr)); pos.append((q,n)); au.append((a,q,n,til))
    for i,(l,t) in enumerate(caps):
        if l: T.append((text(l,104,1450),q+round((t-a)*F),q+(round((caps[i+1][1]-a)*F) if i+1<len(caps) else n)))
    q+=n
TOT=q; hk=text(['Asking strangers','for *$20*'],122,275)
T.append((hk,0,pos[2][0]))
for i,(a,b) in enumerate([(0,2),(2,8),(8,11)]): T.append((text([f'Stranger {i+1}'],62,440 if i==0 else 300),pos[a][0],pos[b][0]))
c0=pos[11][0]+round((88.45-87.8)*F); c1=c0+66
T+=[(text(['This was us filming','an ad for a *mobile app*'],96,1450),c0,c1),(text(['Want one for your brand?','DM *STREET*'],96,1450),c1,TOT)]
drop=pos[1][0]+round((6.95-5.25)*F); stop=pos[9][0]; back=c0-2
print('total',TOT,TOT/F,'drop',drop/F,'stop',stop/F,'back',back/F,'cta',c0/F,c1/F)
def dec(f,a,d,ch):
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(d+.05),'-i',f,'-vn','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch); n=round(d*SR); return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n].copy()
sm=lambda f:round(f*SR/F); L=np.zeros((sm(TOT),2),np.float32); sp=np.zeros(len(L),np.float32); hp=butter(3,110,'hp',fs=SR,output='sos')
for a,st,n,til in au:
    x=sosfilt(hp,dec(A[J],a,n/F,1)[:,0]).astype(np.float32)
    if til is not None: k=max(0,round((til-a)*SR)); w=min(k,2400); x[k:]=0; x[k-w:k]*=np.linspace(1,0,w)
    if not np.abs(x).max(): continue
    fr=x[:len(x)//960*960].reshape(-1,960); r=np.sqrt((fr**2).mean(1)); r0=r.max()
    # even the two voices out: gain follows loudness slowly, never lifts the wind between lines
    e=np.convolve(np.pad(r,9,'edge'),np.ones(19)/19,'valid'); gn=np.clip(.13/np.maximum(e,.03),.7,2.4); gn=np.convolve(np.pad(gn,6,'edge'),np.ones(13)/13,'valid'); x*=np.interp(np.arange(len(x)),np.arange(len(gn))*960+480,gn)
    w=480; x[:w]*=np.linspace(0,1,w); x[-w:]*=np.linspace(1,0,w); sp[sm(st):sm(st)+len(x)]+=x
sp=np.tanh(sp*1.3)/1.3
def bed(f0,f1,src,full):   # full = frame ranges at full level, ducked elsewhere
    n=sm(f1)-sm(f0); m=dec(MUS,src,n/SR,2); lv=np.full(n,.30,np.float32)
    for a,b in full: lv[max(0,sm(a)-sm(f0)):max(0,sm(b)-sm(f0))]=.95
    k=3600; lv=np.convolve(np.pad(lv,k//2,'edge'),np.ones(k)/k,'valid')[:n]; m*=lv[:,None]; m[:240]*=np.linspace(0,1,240)[:,None]; m[-1200:]*=np.linspace(1,0,1200)[:,None]; L[sm(f0):sm(f1)]+=m
tt=pos[7][0]+round((41.15-40.4)*F)
bed(drop,stop,M0,[(drop-9,pos[2][0]),(tt,pos[8][0]+5)]); bed(back,TOT,M0+16*BT,[(back-9,TOT+9)])
L+=sp[:,None]; L[-1440:]*=np.linspace(1,0,1440)[:,None]; L=np.clip(L,-.97,.97); wav=out+'.f32'; L.astype(np.float32).tofile(wav)
def paint(fr,q):
    fr=np.array(fr,np.uint8)
    for (y0,c,ia),a,b in T:
        if a<=q<b: p=fr[y0:y0+c.shape[0]]; p[:]=np.clip(p.astype(np.float32)*ia+c,0,255).astype(np.uint8)
    return fr
if prev:
    pts=sorted({x for _,a,b in T for x in (a,(a+b)//2,b-1)}); I=[]
    for (s,(st,n)) in zip(seg,pos):
        w=[p-st for p in pts if st<=p<st+n]
        if w: fs=frames(s,max(w)+1); I+=[Image.fromarray(paint(fs[i],i+st)).resize((216,384)) for i in w]
    c=12; O=Image.new('RGB',(c*216,-(-len(I)//c)*384)); [O.paste(x,(i%c*216,i//c*384)) for i,x in enumerate(I)]; O.save(out); sys.exit()
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','medium','-crf','15','-threads','4','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE)
for s,(st,n) in zip(seg,pos):
    for i,fr in enumerate(frames(s,n)): e.stdin.write(paint(fr,st+i).tobytes())
e.stdin.close(); assert e.wait()==0; os.remove(wav); print('done')
