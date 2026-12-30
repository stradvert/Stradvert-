"""England and Sweden edits: a stranger names a country, the drop of Ryan's own remix lands on it. Split on the ===== markers: en.py, se.py (se imports en).
Footage and song stay out of git."""

# ===== en.py =====
"""England edit: "What country has got the best looking men?" "England." Drop lands on his smug look, on the beat of his own remix.
python3 en.py aud | en.py 3,4,5 (shot numbers) | en.py plan"""
import sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/309832187677/scratchpad/'; M='mm/dl/marb.mp4'; H='sam/raw/la_IMG5980_2ns.mp4'; R1='sam/raw/ist_5854.mp4'; R2='sam/raw/ist_5855.mp4'; U='nm/k/ryan_brum2.mp4'
FPS=30; B=.4025; SONG='/dev/shm/euro/dr/whole_song.mp3'; SD=51.384
# talk: in, out, zoom, cx, cy
A=[(450.26,452.55,1.2,.45,.45),(453.35,453.95,1.5,.42,.43),(454.55,455.62,2.2,.37,.40),(455.68,456.32,2.0,.66,.41)]
Z=[(456.88,458.77,2.0,.66,.42),(458.77,461.58,1.5,.53,.45)]
HOLD=(461.58,1.0,1.8,1.5,.53,.45)  # source in, source seconds, seconds on screen: both smiling, slowed, nobody speaking
# edit: file, in, beats, zoom, cx, cy, fast, slow
E=[(M,456.18,2,2.7,.655,.375,1.3,.22),(R1,7.95,2,1.45,.5,.54,1.6,.30),(H,11.2,1,2.3,.45,.285,2.4,.6),(H,14.4,1,2.9,.42,.27,2.4,.6),(M,45.75,2,1.45,.55,.57,1.8,.45),
 (U,1.5,1,1.35,.55,.52,1.6,.5),(M,68.35,1,1.25,.5,.45,1.6,.7),(R1,10.1,.5,1.15,.5,.5,1.6,.8),(M,587.55,.5,1.9,.6,.38,1.6,.6),(R2,2.5,.5,1.3,.5,.52,1.6,.8),(H,23.0,.5,2.7,.4,.28,1.6,.8),
 (M,566.4,1,1.9,.7,.40,1.6,.5),(R2,11.3,1,1.1,.45,.5,1.1,.4),(U,3.55,1,1.7,.7,.51,1.6,.5),(H,17.7,1,2.9,.40,.275,1.6,.5),(M,456.36,2,3.4,.655,.345,1.0,.16)]
CAP=[(0,'What country has got the',None,0),(.0,'best looking men?','best looking',1)]
D=sum(a[1]-a[0] for a in A); BK=D+sum(e[2] for e in E)*B; END=BK+sum(z[1]-z[0] for z in Z)+HOLD[2]
def grab(f,t,n,z,x,y,fps):
    W,Hh=1080,1920; p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',S+f],capture_output=True,text=True).stdout.split(',')[:2]; w,h=sorted(int(v) for v in p)
    cw=int(w/z)//2*2; ch=int(cw*16/9)//2*2; X=int(np.clip(x*w-cw/2,0,w-cw)); Y=int(np.clip(y*h-ch/2,0,h-ch))
    o=subprocess.run(['ffmpeg','-v','error','-threads','2','-ss',str(t),'-i',S+f,'-frames:v',str(n),'-vf',f'fps={fps},crop={cw}:{ch}:{X}:{Y},scale={W}:{Hh}:flags=lanczos:in_color_matrix=bt709,unsharp=5:5:{.5 if z>1.6 else .25}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(o,'u1').reshape(-1,Hh,W,3)
def grade(f,k):
    x=f.astype('f4')/255; g=x.mean(2,keepdims=True); x=g+(x-g)*(1.08+.2*k); x=x+k*.16*(x-.5)*(1-np.abs(2*x-1)); x=x*np.array([1+.035*k,1,1-.045*k],'f4'); return (np.clip(x*(VIG if k else 1),0,1)*255).astype('u1')
yy,xx=np.mgrid[-1:1:1920j,-1:1:1080j]; VIG=(1-.22*np.clip(xx**2*.6+yy**2*.6-.25,0,1))[...,None].astype('f4')
FN='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
def text(im,lines,size,y,flag=False):
    # lines: list of [(txt,yellow)]
    p=Image.fromarray(im); L=Image.new('RGBA',p.size); d=ImageDraw.Draw(L); f=ImageFont.truetype(FN,size)
    for i,ln in enumerate(lines):
        w=sum(d.textlength(t,font=f) for t,_ in ln); x=(1080-w)/2; yl=y+i*size*1.18
        for t,c in ln: d.text((x,yl),t,font=f,fill=(255,222,60) if c else (255,255,255),stroke_width=max(3,size//16),stroke_fill=(0,0,0,235)); x+=d.textlength(t,font=f)
    sh=Image.fromarray(cv2.GaussianBlur(np.array(L)[...,3],(0,0),9)); p.paste((0,0,0),(0,4),sh.point(lambda v:int(v*.45))); p.paste(L,(0,0),L); return np.array(p)
def cap(t):
    if t<A[0][1]-A[0][0]: return [[('What country has got the',0)],[('best looking men?',1)]],68,1290
    a=D-(A[3][1]-A[3][0]); b=a-(A[2][1]-A[2][0])
    if b+.06<=t<a: return [[('England.',1)]],118,1270
    t-=BK
    if t<0: return None
    e=Z[0][1]-Z[0][0]
    if t<e: return [[('Not ',0),('bad',1),('. Not ',0),('bad',1),('.',0)]],80,1290
    if t<e+1.65: return [[("Maybe I'll take ",0)],[('your number ',1),('after this',0)]],72,1270
    if e+2.2<=t<e+2.81: return [[('Who ',0),('knows',1),('?',0)]],92,1280
    if t>=e+2.81: return [[('Comment your ',0),('country',1),('.',0)],[('Next edit is yours.',0)]],70,1270
def shots():
    o=[];n=0;T=0
    for a in A: T+=a[1]-a[0]; m=round(T*FPS); o.append(('t',a,n,m)); n=m
    for e in E: T+=e[2]*B; m=round(T*FPS); o.append(('e',e,n,m)); n=m
    for a in Z: T+=a[1]-a[0]; m=round(T*FPS); o.append(('t',a,n,m)); n=m
    o.append(('h',HOLD,n,round(END*FPS))); return o
def save(n,im): cv2.imwrite(f'F/{n:04d}.jpg',im[...,::-1],[1,97])
def run(k,K):
    cv2.setNumThreads(1); dis=cv2.DISOpticalFlow_create(1); gy,gx=np.mgrid[0:1920,0:1080].astype('f4'); W=lambda im,fw,s: cv2.remap(im,gx-fw[...,0]*float(s),gy-fw[...,1]*float(s),1,borderMode=cv2.BORDER_REPLICATE)
    for q,(kind,s,a,b) in enumerate(shots()):
        if q not in K: continue
        N=b-a
        if kind=='h': s=(M,s[0],0,*s[3:],s[1]/s[2],s[1]/s[2])
        if kind=='t':
            C=grab(M,s[0],N,*s[2:5],30)
            for i in range(N):
                im=grade(C[min(i,len(C)-1)],0); c=cap((a+i)/FPS); save(a+i,text(im,*c) if c else im)
        else:
            f,t,_,z,x,y,fa,sl=s; sf=60 if f in(H,R1,R2) else 30; v=sl+(fa-sl)*np.exp(-np.arange(N)/2.6); p=np.concatenate([[0],np.cumsum(v)[:-1]])*(sf/30); C=grab(f,t,int(p[-1])+3,z,x,y,sf); fl={}
            for i in range(N):
                j=min(int(p[i]),len(C)-2); w=p[i]-int(p[i])
                if w>.04 and v[i]*(sf/30)<.95:
                    if j not in fl:
                        g=[cv2.cvtColor(cv2.resize(C[r],(540,960)),7) for r in (j,j+1)]; fl[j]=[cv2.resize(dis.calc(g[r],g[1-r],None),(1080,1920))*2 for r in (0,1)]
                    im=(W(C[j],fl[j][0],w)*(1-w)+W(C[j+1],fl[j][1],1-w)*w).astype('u1')
                else: im=C[j]
                im=grade(im,0 if kind=='h' else 1)
                if kind=='h': im=text(im,*cap((a+i)/FPS)); save(a+i,im); continue
                if i<2:  # whip on the cut: sideways smear plus a lift in light, no zoom
                    L=[91,31][i]; im=cv2.blur(im,(L,1)); im=np.clip(im.astype('f4')*[1.35,1.12][i]+[26,8][i],0,255).astype('u1')
                save(a+i,im)
        print(q,a,b,flush=True)
def aud():
    import soundfile as sf; from scipy.signal import butter,sosfilt
    R=48000; dec=lambda f,s,d: np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
    n=int(END*R); V=np.zeros((n,2),'f4'); T=0
    def put(a,g):
        x=dec(S+M,a[0],a[1]-a[0]); x=x.mean(1,keepdims=True).repeat(2,1); x=sosfilt(butter(2,90,'high',fs=R,output='sos'),x,axis=0)*g; k=int(.012*R); x[:k]*=np.linspace(0,1,k)[:,None]; x[-k:]*=np.linspace(1,0,k)[:,None]; i=int(T*R); V[i:i+len(x)]+=x[:n-i]
    lv=lambda a: np.sqrt(np.mean(np.sort(np.abs(dec(S+M,a[0],a[1]-a[0]).mean(1)))[-20000:]**2))
    for a,g in zip(A,(1,.8,1,.7)): put(a,g*.34/lv(a) if g==1 else g*.34/lv(A[0])); T+=a[1]-a[0]
    T=BK
    for a in Z: put(a,.34/lv(a)); T+=a[1]-a[0]
    V=np.tanh(V*1.15)/1.15; mu=dec(SONG,SD-D,END+.1)[:n]; t=np.arange(n)/R; low=sosfilt(butter(2,900,fs=R,output='sos'),mu,axis=0)
    full=np.interp(t,[0,D-.012,D,BK-.03,BK+.05,END],[0,0,1,1,0,0]); bed=np.interp(t,[0,.05,D-.02,D,BK-.03,BK+.05,END-.35,END],[.30,.34,.34,0,0,.26,.26,0])
    mu=mu*full[:,None]*.80+(mu*(t<D)[:,None]+low*(t>=D)[:,None])*bed[:,None]; sf.write('mix.wav',V+mu,R); sf.write('voice.wav',V,R)
if __name__=='__main__':
    a=sys.argv[1]
    if a=='plan': print('drop %.2f back %.2f end %.2f frames %d'%(D,BK,END,shots()[-1][3])); [print(i,*q[1:]) for i,q in enumerate(shots())]
    elif a=='aud': aud()
    else: run(0,[int(v) for v in a.split(',')])

# ===== se.py =====
"""Sweden edit: a stranger says "Sweden, of course", drop lands, then he keeps listing. Source is the posted 720p reel, so pictures sit in frames that leave its burned-in captions out.
python3 se.py aud | se.py plan | se.py 0,1,2 (part numbers)"""
import sys,subprocess,numpy as np,cv2; sys.path.insert(0,'/dev/shm/eng'); import en
from en import text,grade
V='/dev/shm/euro/v/'; a_,b_=V+'DghTJOth-vS.mp4',V+'DgsXwhhMCSI.mp4'; FPS=30; B=.4025; W,H=1080,1920
A=[(2.46,4.34),(4.44,5.59)]; Z=[(5.60,9.02)]; HOLD=(b_,9.62,.75,1.9)
D=sum(q-p for p,q in A); BEATS=18; BK=D+BEATS*B; T2=BK+Z[0][1]-Z[0][0]; END=T2+HOLD[3]
# shots: file, in, seconds on the clock, crop (x,y,w in 720p pixels), fast, slow
SH={'cam':(a_,20.15,2.4,(262,290,400),1.4,.35),'open':(a_,21.35,1.7,(190,275,530),1.4,.5),'drink':(a_,33.2,1.7,(210,275,420),1.4,.6),'shock':(a_,17.0,1.7,(0,275,560),1.4,.5),'lean':(a_,13.4,1.7,(190,275,420),1.4,.6),
 'look':(a_,40.6,1.3,(170,275,440),1.4,.4),'grin':(b_,9.55,.9,(0,275,560),1.4,.6),'smoke':(b_,11.1,.9,(200,300,400),1.4,.6),'hey':(a_,19.2,1.3,(170,275,470),1.4,.4),'talk':(b_,13.7,.9,(170,275,440),1.4,.6),'trio':(b_,8.5,.9,(60,275,620),1.4,.6),'laugh':(b_,17.3,.9,(0,275,560),1.4,.6)}
# edit: beats, layout, shots. big = one tall picture on the flag, stack = widescreen strips landing one per beat
E=[(2,'big',['cam']),(1,'big',['open']),(1,'big',['shock']),(3,'stack',['lean','drink','grin']),(1,'swap',['hey','look','trio']),(2,'big',['look']),(.5,'big',['smoke']),(.5,'big',['laugh']),(.5,'big',['talk']),(.5,'big',['trio']),
 (3,'stack',['open','cam','laugh']),(1,'swap',['shock','lean','drink']),(2,'big',['hey'])]
def flag(T,yc=960):
    y,x=np.mgrid[0:H:2,0:W:2].astype('f4'); ph=x/W*6+y/H*2.2-T*3.6; ph2=x/W*2.7-y/H*3-T*2.3; dx=14*np.sin(ph)+20*np.sin(ph2); dy=16*np.sin(ph2+1)
    sh=1+.12*np.cos(ph)+.12*np.cos(ph2)+.04*np.cos(x/W*15-T*4+y/H*3); u=x+dx; v=y+dy; k=lambda d,h: np.clip((h-np.abs(d))/2+.5,0,1)
    m=np.maximum(k(u-390,105),k(v-yc,105))[...,None]; c=np.array([0,82,147],'f4')*(1-m)+np.array([254,204,2],'f4')*m
    return cv2.resize(np.clip(c*sh[...,None]*.95,0,255),(W,H)).astype('u1')
def grab(f,t,n,x,y,w,h,ow,oh):
    w,h,x,y=[int(v)//2*2 for v in (w,h,x,y)]
    o=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',str(t),'-i',f,'-frames:v',str(n),'-vf',f'fps=30,crop={w}:{h}:{x}:{y},scale={ow}:{oh}:flags=lanczos:in_color_matrix=bt709,unsharp=5:5:.6','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(o,'u1').reshape(-1,oh,ow,3)
BH=876; SHH=600
def ramp(name,big,N):
    f,t,_,(x,y,w),fa,sl=SH[name]; h=w*(BH if big else SHH)/W
    if big and y+h>862: h=862-275; y=275; w2=h*W/BH; x=np.clip(x+w/2-w2/2,0,720-w2); w=w2      # tall window stops above the old captions
    v=sl+(fa-sl)*np.exp(-np.arange(N)/2.6); p=np.concatenate([[0],np.cumsum(v)[:-1]]); C=grab(f,t,int(p[-1])+3,x,y,w,h,W,BH if big else SHH); dis=cv2.DISOpticalFlow_create(1); fl={}; hh,ww=C[0].shape[:2]; gy,gx=np.mgrid[0:hh,0:ww].astype('f4'); R=[]
    wp=lambda im,fw,s: cv2.remap(im,gx-fw[...,0]*float(s),gy-fw[...,1]*float(s),1,borderMode=cv2.BORDER_REPLICATE)
    for i in range(N):
        j=min(int(p[i]),len(C)-2); q=p[i]-int(p[i])
        if q>.04:
            if j not in fl: g=[cv2.cvtColor(cv2.resize(C[r],(ww//2,hh//2)),7) for r in (j,j+1)]; fl[j]=[cv2.resize(dis.calc(g[r],g[1-r],None),(ww,hh))*2 for r in (0,1)]
            im=(wp(C[j],fl[j][0],q)*(1-q)+wp(C[j+1],fl[j][1],1-q)*q).astype('u1')
        else: im=C[j]
        im=np.clip((im.astype('f4')/255)**.86*255*1.04,0,255).astype('u1'); g=im.mean(2,keepdims=True); im=np.clip(g+(im-g)*1.08,0,255); im*=np.array([.97,1,1.05]); im=np.clip(im,0,255).astype('u1')
        if i<2: im=np.clip(cv2.blur(im,([91,31][i],1)).astype('f4')*[1.35,1.12][i]+[26,8][i],0,255).astype('u1')
        R.append(im)
    return R
def put(bg,im,y):
    h=im.shape[0]; bg[y-6:y+h+6]=255; bg[y:y+h]=im
def cap(t):
    if t<A[0][1]-A[0][0]: return [[("What country's got the",0)],[('most attractive women?',1)]],74,1300
    if t<D: return [[('Sweden',1),(', of course.',0)]],100,1310
    s=5.60+t-BK
    if BK-.02<=t<T2:
        for e,l in ((6.72,[[('And then ',0),('Norway',1),(',',0)]]),(7.68,[[('and then ',0),('Denmark',1),(',',0)]]),(9.9,[[('and then not ',0),('Finland',1),('.',0)]])):
            if s<e: return l,96,1310
    if t>=T2: return [[('Comment your ',0),('country',1),('.',0)],[('Next edit is yours.',0)]],76,1300
def save(n,im): cv2.imwrite(f'F/{n:04d}.jpg',im[...,::-1],[1,97])
def parts():
    o=[]; T=0; n=0
    for k,(p,q) in enumerate(A): T+=q-p; m=round(T*FPS); o.append(('t',(a_,p),n,m)); n=m
    for e in E: T+=e[0]*B; m=round(T*FPS); o.append((e[1],e,n,m)); n=m
    m=round(T2*FPS); o.append(('t',(a_,Z[0][0]),n,m)); n=m; o.append(('h',HOLD,n,round(END*FPS))); return o
def run(K):
    cv2.setNumThreads(1); PY=300; YS=[42,660,1278]
    for q,(kind,e,a,b) in enumerate(parts()):
        if q not in K: continue
        N=b-a
        if kind in 'th':
            f=e[0]; n=N if kind=='t' else int(e[2]*30)+2; C=grab(f,e[1],n,0,278,720,584,W,BH); 
            for i in range(N):
                im=C[min(i,len(C)-1)] if kind=='t' else C[min(int(i*e[2]/e[3]),len(C)-1)]
                im=np.clip((im.astype('f4')/255)**.88*262,0,255).astype('u1')
                bg=cv2.resize(cv2.GaussianBlur(cv2.resize(im[:, 290:790],(108,192)),(0,0),7),(W,H)); bg=(bg*.42).astype('u1')
                if kind=='h': bg=flag((a+i)/FPS,1660)
                put(bg,im,PY); c=cap((a+i)/FPS); save(a+i,text(bg,*c) if c else bg)
        elif kind=='big':
            R=ramp(e[2][0],True,N)
            for i in range(N): bg=flag((a+i)/FPS,285); put(bg,R[i],522); save(a+i,bg)
        else:
            at=[0,1,2] if kind=='stack' else [0,0,0]; st=[round(k*B*FPS) for k in at]; R=[ramp(s,False,N-k) for s,k in zip(e[2],st)]
            for i in range(N):
                bg=flag((a+i)/FPS)
                for s in range(3):
                    if i>=st[s]: put(bg,R[s][i-st[s]],YS[s])
                save(a+i,bg)
        print(q,a,b,flush=True)
def aud():
    import soundfile as sf; from scipy.signal import butter,sosfilt
    R=48000; dec=lambda f,s,d: np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
    n=int(END*R); X=np.zeros((n,2),'f4')
    def pt(p,q,T,fo=.012):
        x=sosfilt(butter(2,110,'high',fs=R,output='sos'),dec(a_,p,q-p),axis=0); x*=.27/np.sqrt(np.mean(x**2)); k=int(.012*R); x[:k]*=np.linspace(0,1,k)[:,None]; k=int(fo*R); x[-k:]*=np.linspace(1,0,k)[:,None]; i=int(T*R); X[i:i+len(x)]+=x[:n-i]
    pt(*A[0],0); pt(*A[1],A[0][1]-A[0][0]); pt(*Z[0],BK,.05); X=np.tanh(X*1.1)/1.1
    mu=dec(en.SONG,en.SD-D,END+.1)[:n]; t=np.arange(n)/R; low=sosfilt(butter(2,900,fs=R,output='sos'),mu,axis=0); full=np.interp(t,[0,D-.012,D,BK-.03,BK+.05,T2-.02,T2,END-.4,END],[0,0,1,1,0,0,.75,.75,0]); bed=np.interp(t,[0,.05,D-.02,D,BK-.03,BK+.05,T2-.02,T2],[.25,.28,.28,0,0,.22,.22,0])
    sf.write('mix.wav',X+mu*full[:,None]*.80+(mu*(t<D)[:,None]+low*(t>=D)[:,None])*bed[:,None],R)
if __name__=='__main__':
    k=sys.argv[1]
    if k=='plan': print('drop %.2f back %.2f end %.2f'%(D,BK,END)); [print(i,x[0],x[1],x[2],x[3]) for i,x in enumerate(parts())]
    elif k=='aud': aud()
    else: run([int(v) for v in k.split(',')])
