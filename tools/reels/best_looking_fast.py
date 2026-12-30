"""Europe compilation: everyone says their country over the organ, then four kicks per country. python3 eu.py aud | plan | people | i,j,k"""
import sys,os; sys.path.insert(0,'/dev/shm/old'); os.chdir('/dev/shm/old'); from lib import *; import lib
SR='/dev/shm/src/'; X='/dev/shm/ft/'+os.environ.get('VER','a')+'/'; os.makedirs(X+'F',exist_ok=True)
# voice: file, in, out, beats, talking crop (centre x, top y, width) in 1080 wide pixels
VER=os.environ.get('VER','a')
L_={'fs':('walk',10.60,12.27,4.5,(500,210,900)),'sp':('look_spain',24.66,25.85,3,(380,440,600)),'en':('look_eng',10.62,11.60,2.5,(330,500,600)),'en2':('look_eng',10.55,11.72,3,(520,440,940)),
    'sw':('nord',4.44,5.62,3,(597,428,640)),'no':('nord',5.63,6.84,3,(570,428,560)),'dk':('nord',6.84,7.66,2.5,(597,428,640)),
    'w1':('walk',0.,1.28,3.5,(540,435,1080)),'w2':('walk',1.82,3.88,5.5,(540,435,1080)),'qe':('look_eng',5.68,8.50,7.5,(520,440,940))}
T_={'fs':'“It’s f***ing Sweden.”','sp':'“I think Spain.”','en':'“England.”','en2':'“England.”','sw':'“Sweden, of course.”','no':'“And then Norway.”','dk':'“And then Denmark.”','w1':'','w2':'','qe':''}
CF={'a':(0,['fs','sp','en','sw','no','dk'],'Best looking people in the world?','Did your country get robbed?'),
    'b':(0,['w1','w2','sw','sp','en','fs'],'Best looking people in the world?','Who did they miss?'),
    'c':(4,['sp','en','fs'],'Best looking people in the world?','Go on then. Which country?'),
    'd':(0,['qe','en2','sp'],'Best looking men in the world?','Is she right?')}
PRE,ks,HD,CTA=CF[VER]; VO=[L_[k] for k in ks]; TX=[T_[k] for k in ks]
D=(PRE+sum(v[3] for v in VO))*B; END=D+7.6
# people after the drop: file, time, centre x, top y, width, speed
P={'lads':('nord',5.7,597,430,640,.5),'lad2':('walk',11.6,480,240,680,.45),'swe':('look_swe',17.2,400,470,520,.45),'swe2':('look_swe',14.6,400,470,520,.45),'swe3':('look_swe',17.3,570,440,860,.45),
   'ca':('look_spain',25.4,360,440,520,.45),'ry':('look_spain',20.4,740,320,520,.45),'ca2':('look_spain',22.6,360,440,520,.45),'caw':('look_spain',27.2,540,400,900,.5),
   'eg':('look_eng',9.2,300,500,520,.45),'eh':('look_eng',13.2,770,440,520,.4),'eg2':('look_eng',11.2,330,500,520,.45),'ew':('look_eng',12.6,520,440,940,.5),'wk':('walk',3.0,540,435,1000,.4)}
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
            if k=='e' and (a+i)/FPS>=D+9*B: fr=words(fr,[CTA],58)
            cv2.imwrite(X+f'F/{a+i:04d}.jpg',fr[...,::-1],[1,97])
        print(q,k,a,b,flush=True)
def aud():
    import soundfile as sf; from scipy.signal import butter,sosfilt,fftconvolve
    R=48000; n=int(END*R); SP=np.zeros((n,2),'f4'); T=PRE*B
    dec=lambda f,s,d,af='anull': np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',f,'-af',af,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
    for f,s,e,b,_ in VO:
        y=dec(SR+f+'.mp4',s-.6,e-s+.7,'highpass=f=120,afftdn=nr=8:nf=-36,equalizer=f=3200:t=q:w=1.1:g=5,equalizer=f=250:t=q:w=1:g=-2')[int(.6*R):int((.6+e-s)*R)]; y=np.repeat(y.mean(1,keepdims=True),2,1); a=np.abs(y); y*=.2/np.sqrt(np.mean(y[a>np.percentile(a,55)]**2))*1.15
        k=int(.012*R); y[:k]*=np.linspace(0,1,k)[:,None]; k=int(.03*R); y[-k:]*=np.linspace(1,0,k)[:,None]; i=int(T*R); SP[i:i+len(y)]+=y[:n-i]*(1.25 if f in ('look_swe',) else 1.); T+=b*B
    g=np.random.default_rng(1); t=np.arange(int(2.4*R))/R; ir=g.normal(0,1,(len(t),2))*np.exp(-t*3.0)[:,None]; ir=sosfilt(butter(2,[250,3800],'band',fs=R,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); pre=int(.028*R); tt=np.arange(n)/R
    wet=np.stack([fftconvolve(SP[:,c],ir[:,c])[:n] for c in (0,1)],1); wet=np.vstack([np.zeros((pre,2)),wet])[:n]; wet*=np.interp(tt,[0,D-.05,D],[1,1,0])[:,None]
    V=np.tanh((SP+wet*.08)*2.0)/1.25
    x=dec(mk.SONG,0,60,f'aresample=48000,asetrate={round(48000*mk.RATE)},aresample=48000'); i0=int(mk.DROPS/mk.RATE*R); dr=x[i0:i0+int(6.72*R)].copy(); lo=sosfilt(butter(2,110,'low',fs=R,output='sos'),dr,axis=0); dr=np.tanh((dr+lo*.45)*1.5)/1.5; k=int(.22*R); dr[-k:]*=np.linspace(1,0,k)[:,None]**2
    o=dec(mk.ORG,0,13.3,'atempo=1.07175'); od=13.74/1.07175; j=int(round((od-D)*R)); o=o[j:] if j>=0 else np.vstack([np.zeros((-j,2),'f4'),o]); o=np.pad(o.astype('f4'),((0,max(0,n-len(o))),(0,0)))[:n]
    A=.50/np.sqrt((dr**2).mean()); Go=.13/np.sqrt((o[int(1*R):int((D-1)*R)]**2).mean()); ow=np.stack([fftconvolve(o[:,c],ir[:,c])[:n] for c in (0,1)],1)*.55; o=(o+ow)*Go
    ev=np.convolve(np.abs(SP[::48,0]),np.ones(120)/120,'same'); ev=np.clip(ev/.05,0,1); ev=np.interp(np.arange(n),np.arange(len(ev))*48,ev); lp=sosfilt(butter(2,900,'low',fs=R,output='sos'),o,axis=0); o=o*(1-ev)[:,None]+(lp*.8+o*.12)*(.62*ev)[:,None]      # organ steps back under each word
    mu=o*np.interp(tt,[0,PRE*B,PRE*B+.05,D*.6,D-1.2,D-.35,D-.16,D-.14,END],[0 if PRE else .26,0 if PRE else .26,.28,.30,.32,.36,.8,0,0])[:,None]; q=int(round(D*R)); m=min(len(dr),n-q); mu[q:q+m]+=dr[:m]*A      # organ climbs under the voices
    if PRE: j=int((PRE*B-.02)*R); mu[:j]=dr[:j]*A*np.minimum(1,(j-np.arange(j))/(.01*R))[:,None]
    tl=np.stack([fftconvolve(dr[:,c],ir[:,c])[:n-q] for c in (0,1)],1); w=np.interp(np.arange(len(tl))/R,[0,6.35,6.6,7.6],[0,0,1,.7]); mu[q:]+=tl*w[:,None]*A*.5
    sf.write(X+'mix.wav',np.clip((V*.74+mu)*.62,-1,1),R,subtype='FLOAT'); sf.write(X+'dry.wav',V[:int(D*R)],R); print('drop',D,'end',END,'organ starts',od-D)
if __name__=='__main__':
    k=sys.argv[1]
    if k=='aud': aud()
    elif k=='plan': print(D); [print(i,p[0],p[2],p[3],str(p[1])[:90]) for i,p in enumerate(parts())]
    elif k=='people':
        nm=sys.argv[2].split(','); [cv2.imwrite(X+f'p_{n}.png',cv2.resize(mk.it(n,3)[1],(400,300),interpolation=3)[...,::-1]) for n in nm]
    else: run([int(i) for i in k.split(',')])
# ---- drop.py: the kicks
# h=lambda b,x: (b,.5,'full',[x]); q=lambda b,x: (b,.25,'full',[x])
# M_=G('mata')+'@.5@.12'; A_=G('alh')+'@.5@.6'; To=G('toledo')+'@.5@.7'; Ar=G('arch')+'@.5@.4'
# # four beat blocks: a full beat on a person, half beats on the old photos
# BK={'SW':lambda b:[f1(b,'lad2'),h(b+1,P_('opening')),h(b+1.5,P_('hurdle')),f1(b+2,'lads'),h(b+3,P_('kung')),h(b+3.5,P_('expo'))],
#  'SP':lambda b:[f1(b,'ca'),h(b+1,M_),h(b+1.5,A_),f1(b+2,'caw'),h(b+3,G('pool')),h(b+3.5,To)],
#  'EN':lambda b:[f1(b,'eg2'),h(b+1,G('wes')),h(b+1.5,G('wind')),f1(b+2,'ew'),h(b+3,G('lon')),h(b+3.5,G('lamb'))],
#  'NO':lambda b:[h(b,'wk'),h(b+.5,P_('pulpit')),h(b+1,P_('pony')),h(b+1.5,P_('stave')),h(b+2,P_('cph')),h(b+2.5,P_('tivoli')),q(b+3,'lad2'),q(b+3.25,'ry'),q(b+3.5,'lads'),q(b+3.75,'eh')],
#  'E2':lambda b:[f1(b,'eh'),h(b+1,G('eton')),h(b+1.5,G('wes')+'@.9@.5'),f1(b+2,'eg'),h(b+3,G('wind')),h(b+3.5,G('lon'))],
#  'S2':lambda b:[h(b,'ry'),h(b+.5,Ar),h(b+1,'ca2'),h(b+1.5,A_),h(b+2,M_),h(b+2.5,To),q(b+3,'ca'),q(b+3.25,'ry'),q(b+3.5,'eg2'),q(b+3.75,'eh')]}
# O_={'a':(['SW','SP','EN','NO'],'eg'),'b':(['NO','EN','SP','SW'],'lad2'),'c':(['SP','EN','SW','NO'],'ca2'),'d':(['EN','SP','E2','S2'],'ew')}[VER]
# E=[e for i,k in enumerate(O_[0]) for e in BK[k](i*4)]+[(16,3,'full',[O_[1]])]
# PE=[f1(0,'eg'),h(1,M_),h(1.5,G('wes')),f1(2,'lad2'),h(3,P_('pulpit')),h(3.5,'ca')] if PRE else []
