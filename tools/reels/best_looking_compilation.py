"""Europe compilation: everyone says their country over the organ, then four kicks per country. python3 eu.py aud | plan | people | i,j,k"""
import sys,os; sys.path.insert(0,'/dev/shm/old'); os.chdir('/dev/shm/old'); from lib import *; import lib
SR='/dev/shm/src/'; X='/dev/shm/ft/'+os.environ.get('VER','a')+'/'; os.makedirs(X+'F',exist_ok=True)
# voice: file, in, out, beats, talking crop (centre x, top y, width) in 1080 wide pixels
VER=os.environ.get('VER','w')
if VER=='w':
    HD='Best looking men in the world?'
    Q_=[('look_spain',18.66,21.60,7.5,(540,400,900),'')]
    W_=[('look_spain',25.22,25.96,'(380,440,600)','Spain'),('fr',3.74,4.04,'(330,500,760)','French'),('sww',1.03,1.51,'(440,505,500)','Sweden'),
        ('look_eng',10.70,11.06,'(330,500,600)','England'),('ro',3.40,3.82,'(380,640,620)','Romania'),('hola',1.05,1.82,'(560,80,900)','¡España!'),('eng2',7.32,7.74,'(560,410,680)','England')]
    P={'a':('look_spain',25.4,360,440,520,.45),'b':('fr',4.9,330,500,700,.5),'c':('sww',1.9,440,505,500,.5),'d':('look_eng',11.2,330,500,520,.45),
       'e':('ro',3.9,380,640,620,.5),'f':('hola',2.0,560,80,800,.4),'g':('eng2',7.4,560,410,680,.4),'h':('look_spain',27.2,540,400,900,.5),
       'i':('look_eng',9.2,300,500,520,.45),'j':('look_swe',17.3,570,440,860,.45),'k':('look_spain',22.6,360,440,520,.45),'l':('look_eng',12.6,520,440,940,.5)}
else:
    HD='Best looking women in the world?'
    Q_=[('walk',0.,1.28,3.5,(540,435,1080),''),('walk',1.82,3.88,5.5,(540,435,1080),'')]
    W_=[('walk',11.40,12.08,'(500,210,900)','Sweden'),('fram',2.90,3.28,'(420,270,760)','France'),('walk',25.00,25.38,'(500,330,900)','England'),
        ('ita',8.84,9.56,'(680,300,700)','Italiano'),('swi',8.70,9.14,'(760,430,700)','Switzerland'),('mia',5.50,5.86,'(780,310,640)','England'),
        ('nord',4.60,5.12,'(597,428,640)','Sweden'),('nord',6.02,6.50,'(570,428,560)','Norway'),('nord',7.02,7.40,'(597,428,640)','Denmark')]
    P={'a':('nord',5.7,597,430,640,.5),'b':('walk',11.6,480,240,680,.45),'c':('fram',3.3,420,270,760,.45),'d':('ita',10.2,680,300,700,.45),
       'e':('swi',9.3,760,430,700,.45),'f':('mia',5.9,780,310,640,.45),'g':('walk',25.4,500,330,900,.4),'h':('nord',7.0,597,428,640,.4),
       'i':('walk',3.0,540,435,1000,.4),'j':('swi',13.0,760,430,620,.45),'k':('nord',6.3,570,428,560,.4),'l':('fram',5.0,420,270,760,.45)}
import math
V_=Q_+[(f,a,b,max(1.5,math.ceil((b-a+.08)/.2)/2),eval(c),'“'+n+'.”' if n[-1]!='!' else '“'+n+'”') for f,a,b,c,n in W_]
VO=[v[:5] for v in V_]; TX=[v[5] for v in V_]; PRE=0; CTA=''
D=sum(v[3] for v in VO)*B; END=D+13.6
def cr(cx,ty,w,ow=PW,oh=PH):
    h=w*oh/ow
    if h>1500: h=1500; w=h*ow/oh
    x=np.clip(cx-w/2,0,1080-w); return [int(v)//2*2 for v in (w,h,x,ty)]
def grab(f,t,n,c,ow,oh):
    w,h,x,y=c; o=subprocess.run(['ffmpeg','-v','error','-threads','2','-ss',str(t),'-i',SR+f+'.mp4','-frames:v',str(n),'-vf',f'fps=30,scale=1080:-2,crop={w}:{h}:{x}:{y},scale={ow}:{oh}:flags=lanczos:in_color_matrix=bt709,unsharp=5:5:.4' if w>560 else f'fps=30,crop=iw*{w}/1080:iw*{h}/1080:iw*{x}/1080:iw*{y}/1080,scale={ow}:{oh}:flags=lanczos:in_color_matrix=bt709,unsharp=5:5:.4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(o,'u1').reshape(-1,oh,ow,3)
lib.grab=lambda f,t,n,c,ow,oh: grab(f,t,n,c,ow,oh)
lib.crop=lambda cx,cy,w,ow,oh: cr(cx,cy,w,ow,oh)
for k,(f,t,cx,ty,w,s) in P.items(): lib.SH[k]=(f,t,cx,ty,w,s)
import mk
P_=lambda n: '/dev/shm/old/pic/'+n+'.jpg'
G=lambda n: '/dev/shm/pic/g/'+n+'.jpg'
f1=lambda b,x: (b,1,'full',[x])
cols=lambda b,I: (b,4,'cols',I,(1,2,3))
swap=lambda b,I: (b,4,'swap',I,(1,2,3))
if os.path.exists(os.path.dirname(__file__)+'/drop.py'): exec(open(os.path.dirname(__file__)+'/drop.py').read())
def parts():
    o=[]; T=PRE*B
    for v in VO: o.append(('t',v,round(T*FPS),round((T+v[3]*B)*FPS))); T+=v[3]*B
    for e in globals().get('PE',[]): o.append(('p',e,round(e[0]*B*FPS),round((e[0]+e[1])*B*FPS)))
    for e in globals().get('E',[]): o.append(('e',e,round((D+e[0]*B)*FPS),round((D+(e[0]+e[1])*B)*FPS)))
    return o
def big(fr,l):
    p=Image.fromarray(fr); d=ImageDraw.Draw(p); F='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
    if l: Q=((HD,50,300,190),(l,90,390,255))
    else: i=HD.index(' in the'); Q=((HD[:i],92,275,255),(HD[i+1:],92,385,255))
    for t,z,y,c in Q: f=ImageFont.truetype(F,z); d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=(c,)*3)
    return np.array(p)
def run(K):
    L=parts()
    for q in K:
        k,x,a,b=L[q]; N=b-a; O=[]
        if k=='t':
            F_=grab(x[0],x[1],N+1,cr(*x[4]),PW,PH); O=[F_[min(i,len(F_)-1)] for i in range(N)]
        else:
            kd,I=x[2],x[3]; at=[round(t*B*FPS) for t in (x[4] if len(x)>4 else ())]; O=[f.copy() for f in mk.it(I[0],N)]
            bx=[(c*360,0,360,PH) for c in range(3)] if kd=='cols' else [(180,135,720,540)]*3 if kd=='swap' else []
            for n,s,(X_,Y,w,h) in zip(I[1:],at,bx):
                R=mk.it(n,N-s,w,h,.6 if kd=='cols' else 1.)
                for i in range(N-s): O[s+i][Y:Y+h,X_:X_+w]=R[i]
        for i in range(N):
            fr=np.zeros((H,W,3),'u1')
            if k=='t' and (a+i)/FPS>=D-.17: cv2.imwrite(X+f'F/{a+i:04d}.jpg',fr); continue      # a breath of black before the hit
            fr[PY:PY+PH]=O[i]
            if k=='t': fr=big(fr,TX[q])
            if k=='p': fr=big(fr,'')
            pass
            cv2.imwrite(X+f'F/{a+i:04d}.jpg',fr[...,::-1],[1,97])
        print(q,k,a,b,flush=True)
def aud():
    import soundfile as sf; from scipy.signal import butter,sosfilt,fftconvolve
    R=48000; n=int(END*R); SP=np.zeros((n,2),'f4'); T=PRE*B
    dec=lambda f,s,d,af='anull': np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',f,'-af',af,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
    for f,s,e,b,_ in VO:
        y=dec(SR+f+'.mp4',s-.6,e-s+.7,'highpass=f=120,afftdn=nr=8:nf=-36,equalizer=f=3200:t=q:w=1.1:g=5,equalizer=f=250:t=q:w=1:g=-2')[int(.6*R):int((.6+e-s)*R)]; y=np.repeat(y.mean(1,keepdims=True),2,1); a=np.abs(y); y*=.2/np.sqrt(np.mean(y[a>np.percentile(a,55)]**2))*1.15
        k=int(.012*R); y[:k]*=np.linspace(0,1,k)[:,None]; k=int(.03*R); y[-k:]*=np.linspace(1,0,k)[:,None]; i=int(T*R); SP[i:i+len(y)]+=y[:n-i]*(1.); T+=b*B
    g=np.random.default_rng(1); t=np.arange(int(2.4*R))/R; ir=g.normal(0,1,(len(t),2))*np.exp(-t*3.0)[:,None]; ir=sosfilt(butter(2,[250,3800],'band',fs=R,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); pre=int(.028*R); tt=np.arange(n)/R
    wet=np.stack([fftconvolve(SP[:,c],ir[:,c])[:n] for c in (0,1)],1); wet=np.vstack([np.zeros((pre,2)),wet])[:n]; wet*=np.interp(tt,[0,D-.05,D],[1,1,0])[:,None]
    V=np.tanh((SP+wet*.08)*2.0)/1.25
    x=dec(mk.SONG,0,60,f'aresample=48000,asetrate={round(48000*mk.RATE)},aresample=48000'); i0=int(mk.DROPS/mk.RATE*R); dr=x[i0:i0+int(12.86*R)].copy(); k=int(.35*R); dr[-k:]*=np.linspace(1,0,k)[:,None]**2
    o=dec(mk.ORG,0,13.3,'atempo=1.07175'); od=13.74/1.07175; j=int(round((od-D)*R)); o=o[j:] if j>=0 else np.vstack([np.zeros((-j,2),'f4'),o]); o=np.pad(o.astype('f4'),((0,max(0,n-len(o))),(0,0)))[:n]
    A=.42/np.sqrt((dr**2).mean()); Go=.13/np.sqrt((o[int(1*R):int((D-1)*R)]**2).mean()); ow=np.stack([fftconvolve(o[:,c],ir[:,c])[:n] for c in (0,1)],1)*.55; o=(o+ow)*Go
    ev=np.convolve(np.abs(SP[::48,0]),np.ones(120)/120,'same'); ev=np.clip(ev/.05,0,1); ev=np.interp(np.arange(n),np.arange(len(ev))*48,ev); lp=sosfilt(butter(2,900,'low',fs=R,output='sos'),o,axis=0); o=o*(1-ev)[:,None]+(lp*.8+o*.12)*(.62*ev)[:,None]      # organ steps back under each word
    mu=o*np.interp(tt,[0,PRE*B,PRE*B+.05,D*.6,D-1.2,D-.35,D-.16,D-.14,END],[0 if PRE else .26,0 if PRE else .26,.28,.30,.32,.36,.8,0,0])[:,None]; q=int(round(D*R)); m=min(len(dr),n-q); mu[q:q+m]+=dr[:m]*A      # organ climbs under the voices
    if PRE: j=int((PRE*B-.02)*R); mu[:j]=dr[:j]*A*np.minimum(1,(j-np.arange(j))/(.01*R))[:,None]
    tl=np.stack([fftconvolve(dr[:,c],ir[:,c])[:n-q] for c in (0,1)],1); w=np.interp(np.arange(len(tl))/R,[0,12.4,12.8,14],[0,0,1,.6]); mu[q:]+=tl*w[:,None]*A*.5
    sf.write(X+'mix.wav',np.clip((V*.74+mu)*.62,-1,1),R,subtype='FLOAT'); sf.write(X+'dry.wav',V[:int(D*R)],R); print('drop',D,'end',END,'organ starts',od-D)
if __name__=='__main__':
    k=sys.argv[1]
    if k=='aud': aud()
    elif k=='plan': print(D); [print(i,p[0],p[2],p[3],str(p[1])[:90]) for i,p in enumerate(parts())]
    elif k=='people':
        nm=sys.argv[2].split(','); [cv2.imwrite(X+f'p_{n}.png',cv2.resize(mk.it(n,3)[1],(400,300),interpolation=3)[...,::-1]) for n in nm]
    else: run([int(i) for i in k.split(',')])
# ---- drop.py: the kicks
# # one picture on every kick, 32 kicks: person, old photo, person, old photo
# import glob
# PH_=[G(n) for n in 'mata alh wes wind lon pool toledo arch lamb eton eiffel arc vesu ven mat tur pip swg'.split()]+[P_(n) for n in 'pulpit opening tivoli stave cph pony fish window'.split()]
# ORD='abcdefghijkl'
# E=[]; p=0
# for i in range(30):
#     E.append(f1(i,ORD[(i//2)%12]) if i%2==0 else f1(i,PH_[(i//2)%len(PH_)]))
# E.append((30,2,'full',['a']))
# PE=[]
