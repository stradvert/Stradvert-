"""Europe compilation: everyone says their country over the organ, then four kicks per country. python3 eu.py aud | plan | people | i,j,k"""
import sys,os; sys.path.insert(0,'/dev/shm/old'); os.chdir('/dev/shm/old'); from lib import *; import lib
SR='/dev/shm/src/'; X='/dev/shm/eu/'; os.makedirs(X+'F',exist_ok=True)
# voice: file, in, out, beats, talking crop (centre x, top y, width) in 1080 wide pixels
VO=[('bcn_scot',10.17,13.24,8,(530,330,1000)),('bcn_fra',9.06,9.96,2.5,(560,285,960)),('bcn_swe',7.82,8.87,3,(540,590,800)),('bcn_ita',8.68,10.40,4.5,(620,330,860)),
    ('mia_eng',4.97,5.88,2.5,(560,280,1000)),('la_swi',8.32,10.25,5,(560,420,1080)),('bali_spain',17.32,18.92,4,(560,470,1040))]
D=sum(v[3] for v in VO)*B; END=D+13.4
# people after the drop: file, time, centre x, top y, width, speed
P={'lads':('bcn_scot',12.2,520,380,900,.5),'ryan':('bcn_scot',12.75,730,340,560,.4),'fra':('bcn_fra',9.2,560,285,960,.5),'fra2':('bcn_fra',9.5,330,300,520,.4),'swe':('bcn_swe',8.6,330,640,520,.4),'swe2':('bcn_swe',9.5,300,640,480,.45),
   'ita':('bcn_ita',9.9,760,390,520,.4),'ita2':('bcn_ita',10.6,620,330,860,.5),'eng':('mia_eng',5.4,820,310,560,.4),'eng2':('mia_eng',6.3,300,330,560,.4),'girls':('bali_eng',11.3,470,440,1000,.5),
   'swi':('la_swi',9.0,890,440,520,.4),'panda':('la_swi',10.4,700,760,560,.5),'swi2':('la_swi',13.0,560,430,1080,.5),'swi2b':('la_swi',16.0,860,440,620,.45),'spa':('bali_spain',17.9,560,560,560,.45),'spa2':('bali_spain',18.4,560,470,1040,.4),'spa3':('bali_spain',20.6,560,470,1040,.5)}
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
    o=[]; T=0.
    for v in VO: o.append(('t',v,round(T*FPS),round((T+v[3]*B)*FPS))); T+=v[3]*B
    for e in globals().get('E',[]): o.append(('e',e,round((D+e[0]*B)*FPS),round((D+(e[0]+e[1])*B)*FPS)))
    return o
def big(fr,q,t):
    p=Image.fromarray(fr); d=ImageDraw.Draw(p); F='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
    for s,z,y,c in ((q,42,318,150),(t,118,372,255)):
        if s: f=ImageFont.truetype(F,z); d.text(((W-d.textlength(s,font=f))/2,y),s,font=f,fill=(c,)*3)
    return np.array(p)
def hook(t):      # big from frame one, works with the sound off
    return '', '“You’re English?”' if t<1.28 else '“Scotland.”' if t<2.52 else '“Close enough.”'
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
            fr=np.zeros((H,W,3),'u1'); fr[PY:PY+PH]=O[i]
            if q==0: fr=big(fr,*hook(i/FPS))
            if k=='e' and (a+i)/FPS>=D+26*B: fr=words(fr,mk.ENDT,50)
            cv2.imwrite(X+f'F/{a+i:04d}.jpg',fr[...,::-1],[1,97])
        print(q,k,a,b,flush=True)
def aud():
    import soundfile as sf; from scipy.signal import butter,sosfilt,fftconvolve
    R=48000; n=int(END*R); SP=np.zeros((n,2),'f4'); T=0.
    dec=lambda f,s,d,af='anull': np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',f,'-af',af,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
    for f,s,e,b,_ in VO:
        y=dec(SR+f+'.mp4',s-.6,e-s+.7,'highpass=f=120,afftdn=nr=9:nf=-34,equalizer=f=3000:t=q:w=1:g=4')[int(.6*R):int((.6+e-s)*R)]; y=np.repeat(y.mean(1,keepdims=True),2,1); a=np.abs(y); y*=.2/np.sqrt(np.mean(y[a>np.percentile(a,55)]**2))*1.15
        k=int(.012*R); y[:k]*=np.linspace(0,1,k)[:,None]; k=int(.03*R); y[-k:]*=np.linspace(1,0,k)[:,None]; i=int(T*R); SP[i:i+len(y)]+=y[:n-i]*(1.25 if f in ('bali_spain','bcn_ita') else 1.); T+=b*B
    g=np.random.default_rng(1); t=np.arange(int(2.4*R))/R; ir=g.normal(0,1,(len(t),2))*np.exp(-t*3.0)[:,None]; ir=sosfilt(butter(2,[250,3800],'band',fs=R,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); pre=int(.028*R); tt=np.arange(n)/R
    wet=np.stack([fftconvolve(SP[:,c],ir[:,c])[:n] for c in (0,1)],1); wet=np.vstack([np.zeros((pre,2)),wet])[:n]; wet*=np.interp(tt,[0,D-.05,D],[1,1,0])[:,None]
    V=np.tanh((SP+wet*.14)*1.7)/1.25
    x=dec(mk.SONG,0,60,f'aresample=48000,asetrate={round(48000*mk.RATE)},aresample=48000'); i0=int(mk.DROPS/mk.RATE*R); dr=x[i0:i0+int(12.86*R)].copy(); k=int(.35*R); dr[-k:]*=np.linspace(1,0,k)[:,None]**2
    o=dec(mk.ORG,0,13.3,'atempo=1.07175'); od=13.74/1.07175; j=int(round((od-D)*R)); o=o[j:] if j>=0 else np.vstack([np.zeros((-j,2),'f4'),o]); o=np.pad(o,((0,max(0,n-len(o))),(0,0)))[:n]
    A=.42/np.sqrt((dr**2).mean()); Go=.13/np.sqrt((o[int(1*R):int((D-1)*R)]**2).mean()); ow=np.stack([fftconvolve(o[:,c],ir[:,c])[:n] for c in (0,1)],1)*.55; o=(o+ow)*Go
    mu=o*np.interp(tt,[0,.1,D*.5,D-1.7,D-.30,D-.05,D-.005,END],[.30,.33,.36,.36,.42,.9,0,0])[:,None]; q=int(round(D*R)); m=min(len(dr),n-q); mu[q:q+m]+=dr[:m]*A      # organ climbs under the voices
    tl=np.stack([fftconvolve(dr[:,c],ir[:,c])[:n-q] for c in (0,1)],1); w=np.interp(np.arange(len(tl))/R,[0,12.4,12.8,14],[0,0,1,.6]); mu[q:]+=tl*w[:,None]*A*.5
    sf.write(X+'mix.wav',np.clip((V*.74+mu)*.62,-1,1),R,subtype='FLOAT'); sf.write(X+'dry.wav',V[:int(D*R)],R); print('drop',D,'end',END,'organ starts',od-D)
if __name__=='__main__':
    k=sys.argv[1]
    if k=='aud': aud()
    elif k=='plan': print(D); [print(i,p[0],p[2],p[3],str(p[1])[:90]) for i,p in enumerate(parts())]
    elif k=='people':
        nm=sys.argv[2].split(','); [cv2.imwrite(X+f'p_{n}.png',cv2.resize(mk.it(n,3)[1],(400,300),interpolation=3)[...,::-1]) for n in nm]
    else: run([int(i) for i in k.split(',')])

# ---- drop.py: the 32 kicks
# # four kicks a country, same order as they said it
# E=[f1(0,G('pip')),f1(1,'lads'),f1(2,G('katrine')),f1(3,'ryan'),
#  f1(4,'fra2'),f1(5,G('eiffel')),f1(6,'fra'),f1(7,G('arc')),
#  cols(8,['swe',P_('skansen'),'swe2',P_('kung')]),
#  f1(12,G('vesu')+'@.5@.2'),f1(13,'ita'),f1(14,G('ven')),f1(15,'ita2'),
#  f1(16,'eng'),f1(17,G('wes')),f1(18,'girls'),f1(19,G('lon')),
#  f1(20,G('mat')),f1(21,'swi'),f1(22,G('swg')),f1(23,'swi2'),
#  f1(24,G('tur2')),f1(25,'panda'),f1(26,G('tur')),f1(27,'swi2b'),
#  f1(28,'spa'),f1(29,G('mata')+'@.5@.12'),f1(30,G('alh')+'@.5@.6'),(31,2.5,'full',['spa2'])]
# ---- pics.py: photo crops (Library of Congress and Met Open Access, all before 1930)
# import cv2,os
# d='/dev/shm/pic/'; os.makedirs(d+'g',exist_ok=True)
# C={'pip':('l/pip',.02,.02,.98,.80),'katrine':('m/katrine',.02,.05,.98,.97),'sc':('m/sc2',.03,.10,.97,.95),'eiffel':('m/eiffel',.02,.01,.98,.97),'arc':('m/arc',.13,.17,.74,.76),'notre':('m/notre2',.19,.18,.83,.74),
#  'vesu':('l/vesu',.04,.05,.96,.95),'ven':('l/ven2',.04,.04,.96,.93),'wes':('l/wes2',.03,.05,.97,.90),'lon':('m/london285839',.02,.02,.98,.98),'mat':('l/mat2',.03,.03,.97,.96),'mat3':('l/mat',.03,.02,.97,.75),'swg':('l/swg',.085,.09,.49,.90),
#  'tur':('l/tur',.04,.04,.96,.93),'tur2':('l/tur2',.04,.04,.96,.92),'tur3':('l/tur3',.04,.05,.96,.95),'alh':('l/alh',.10,.08,.90,.86),'mata':('m/matador',.30,.24,.70,.80)}
# for n,(f,a,b,c,e) in C.items():
#     im=cv2.imread(d+f+'.jpg'); h,w=im.shape[:2]; im=im[int(b*h):int(e*h),int(a*w):int(c*w)]; k=1800/max(im.shape[:2]); im=cv2.resize(im,None,fx=min(k,1),fy=min(k,1),interpolation=3) if k<1 else im; cv2.imwrite(d+f'g/{n}.jpg',im,[1,95])
# ---- source seconds in the clean raws (no captions)
# bcn_scot: more raws limewire 2nd batch from 2468 | bcn_fra: same file from 3034 | bcn_swe: honey raws 4 from 20 | bcn_ita: honey raws 4 from 460
# bali_spain: limewire raws (Sep 2025, 4K) from 448 | bali_eng: same file from 588 | la_swi: raws panda la from 438 | mia_eng: Miami e10 from 80
