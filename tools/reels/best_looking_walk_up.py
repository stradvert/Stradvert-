"""Europe compilation: everyone says their country over the organ, then four kicks per country. python3 eu.py aud | plan | people | i,j,k"""
import sys,os; sys.path.insert(0,'/dev/shm/old'); os.chdir('/dev/shm/old'); from lib import *; import lib
SR='/dev/shm/src/'; X='/dev/shm/lk/'; os.makedirs(X+'F',exist_ok=True)
# voice: file, in, out, beats, talking crop (centre x, top y, width) in 1080 wide pixels
VO=[('walk',0.,3.82,10,(540,435,1080)),('nord',4.44,5.62,3,(597,428,640)),('walk',10.62,12.08,4,(500,210,900)),('look_spain',18.68,21.58,7.5,(540,400,900)),
    ('look_spain',24.66,25.80,3,(400,440,620)),('look_eng',10.28,11.70,3.5,(520,440,940)),('look_swe',15.88,17.40,4,(570,440,860))]
TX=[[(0,['“Who’s got the most','attractive women?”']),(3.3,['“What country?”'])],[(0,['“Sweden, of course.”'])],[(0,['“It’s f***ing Sweden.”'])],[(0,['“The best looking men','in the world?”'])],[(0,['“I think Spain.”'])],[(0,['“England.”'])],[(0,['“Unfortunately','not England.”'])]]
D=sum(v[3] for v in VO)*B; END=D+13.4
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
    o=[]; T=0.
    for v in VO: o.append(('t',v,round(T*FPS),round((T+v[3]*B)*FPS))); T+=v[3]*B
    for e in globals().get('E',[]): o.append(('e',e,round((D+e[0]*B)*FPS),round((D+(e[0]+e[1])*B)*FPS)))
    return o
def big(fr,ls):
    p=Image.fromarray(fr); d=ImageDraw.Draw(p); f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',88); y=492-108*len(ls)
    for l in ls: d.text(((W-d.textlength(l,font=f))/2,y),l,font=f,fill=(255,)*3); y+=108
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
            fr=np.zeros((H,W,3),'u1'); fr[PY:PY+PH]=O[i]
            if k=='t': fr=big(fr,[l for t0,l in TX[q] if i/FPS>=t0][-1])
            if k=='e' and (a+i)/FPS>=D+26*B: fr=words(fr,mk.ENDT,50)
            cv2.imwrite(X+f'F/{a+i:04d}.jpg',fr[...,::-1],[1,97])
        print(q,k,a,b,flush=True)
def aud():
    import soundfile as sf; from scipy.signal import butter,sosfilt,fftconvolve
    R=48000; n=int(END*R); SP=np.zeros((n,2),'f4'); T=0.
    dec=lambda f,s,d,af='anull': np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',f,'-af',af,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
    for f,s,e,b,_ in VO:
        y=dec(SR+f+'.mp4',s-.6,e-s+.7,'highpass=f=120,afftdn=nr=9:nf=-34,equalizer=f=3000:t=q:w=1:g=4')[int(.6*R):int((.6+e-s)*R)]; y=np.repeat(y.mean(1,keepdims=True),2,1); a=np.abs(y); y*=.2/np.sqrt(np.mean(y[a>np.percentile(a,55)]**2))*1.15
        k=int(.012*R); y[:k]*=np.linspace(0,1,k)[:,None]; k=int(.03*R); y[-k:]*=np.linspace(1,0,k)[:,None]; i=int(T*R); SP[i:i+len(y)]+=y[:n-i]*(1.25 if f in ('look_swe',) else 1.); T+=b*B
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
# E=[f1(0,'lads'),f1(1,P_('opening')),f1(2,'lad2'),f1(3,P_('hurdle')),cols(4,['swe',P_('kung'),'swe2',P_('skansen')]),
#  f1(8,'ca'),f1(9,G('alh')+'@.5@.6'),f1(10,'ry'),f1(11,G('mata')+'@.5@.12'),f1(12,'ca2'),f1(13,G('pool')),f1(14,'caw'),f1(15,G('toledo')+'@.5@.7'),
#  f1(16,'eg'),f1(17,G('wes')),f1(18,'eh'),f1(19,G('lon')),f1(20,'ew'),f1(21,G('lamb')),f1(22,'eg2'),f1(23,G('wind')),
#  f1(24,'swe3'),f1(25,P_('expo')),f1(26,'wk'),f1(27,G('arch')+'@.5@.4'),f1(28,'ca'),f1(29,G('eton')),f1(30,'lad2'),(31,2.5,'full',['eg'])]
# ---- pics.py: photo crops (Met Open Access)
# import cv2,os
# d='/dev/shm/pic/'
# C={'pool':('e/granada711370',.03,.05,.97,.90),'arch':('e/granada263839',.05,.10,.95,.97),'toledo':('e/toledo266109',.03,.04,.97,.97),'lamb':('e/tower283082',.09,.13,.91,.86),'wind':('m/wind',.10,.10,.90,.88),'eton':('e/eton288265',.09,.14,.49,.86)}
# for n,(f,a,b,c,e) in C.items():
#     im=cv2.imread(d+f+'.jpg'); h,w=im.shape[:2]; im=im[int(b*h):int(e*h),int(a*w):int(c*w)]; k=1800/max(im.shape[:2]); im=cv2.resize(im,None,fx=k,fy=k,interpolation=3) if k<1 else im; cv2.imwrite(d+f'g/{n}.jpg',im,[1,95]); print(n,im.shape)
# ---- source seconds
# walk: posted reel Dgek2qYBrlw | nord: posted reel DghTJOth-vS (clean raws of that night still needed) | look_spain: more raws limewire 2nd batch from 2708
# look_swe: honey raws 4 from 165 | look_eng: marb.mp4 (Istanbul) from 444
