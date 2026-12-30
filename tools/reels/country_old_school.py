"""Old school country edit (Nordic answer on Ryan's own remix). 4:3 on pure black, near-still black and white shots, archive photos, a new picture on every kick of the drop. sync.py proves it kick by kick.
Split on the ===== markers into one folder. lib.py: picture, grade, slow motion, captions. mk.py VERSION aud|plan|parts: timeline and frames. hist.py: versions with archive photos.
Photos: Library of Congress, Detroit Publishing / Keystone / Bain, 1890s to 1912. Song, reel and photos stay out of git."""

# ===== lib.py =====
"""Old school country edit: 4:3 picture on pure black, colour until the drop, black and white after it, hard cuts on the beat grid."""
import subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
V='/dev/shm/euro/v/'; a_,b_,w_=V+'DghTJOth-vS.mp4',V+'DgsXwhhMCSI.mp4',V+'Dgek2qYBrlw.mp4'
FPS=30; W,H=1080,1920; PW,PH=1080,810; PY=(H-PH)//2; B=.4; DROP=15.651; FN='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
# name: file, in, focus x, focus y, width (720p pixels), speed
SH={'cam':(a_,20.0,385,415,430,.3),'cam2':(a_,20.2,385,395,300,.25),'point':(a_,16.4,360,440,520,.45),'open':(a_,21.4,430,420,420,.35),'look':(a_,22.9,420,400,330,.3),'say':(a_,24.6,420,410,420,.35),
 'drink':(a_,32.9,385,440,400,.4),'drink2':(a_,33.3,390,470,560,.4),'hand':(b_,11.2,410,410,360,.35),'smoke':(b_,12.3,410,420,420,.35),'chin':(b_,15.0,370,410,430,.35),'trio':(b_,9.5,360,470,700,.4),'laugh':(b_,17.7,330,460,640,.4),'grin':(a_,19.3,250,430,560,.4),
 'buck':(a_,41.2,340,440,460,.35),'down':(a_,43.4,330,410,360,.3),'walk':(w_,1.5,420,500,700,.45),'turn':(w_,3.0,400,470,640,.4),'wait':(a_,23.6,425,400,360,.3)}
def crop(cx,cy,w,ow,oh):
    h=w*oh/ow
    if h>584: h=584; w=h*ow/oh
    w=min(w,720); h=w*oh/ow; x=np.clip(cx-w/2,0,720-w); y=np.clip(cy-h/2,278,862-h); return [int(v)//2*2 for v in (w,h,x,y)]
def grab(f,t,n,c,ow,oh):
    w,h,x,y=c; o=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',str(t),'-i',f,'-frames:v',str(n),'-vf',f'fps=30,crop={w}:{h}:{x}:{y},scale={ow}:{oh}:flags=lanczos:in_color_matrix=bt709,unsharp=5:5:.5','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(o,'u1').reshape(-1,oh,ow,3)
rng=np.random.default_rng(3); GR=[cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(405,540)).astype('f4'),(0,0),.7),(PW,PH)) for _ in range(9)]
def bw(im,i=0,red=.62):
    f=im.astype('f4')/255; g=f[...,0]*red+f[...,1]*(.92-red)+f[...,2]*.08; lo,hi=np.percentile(g[::6,::6],(2,99)); g=np.clip((g-lo)/max(hi-lo,.2),0,1)**.88; g=g+.42*(g-.5)*(1-np.abs(2*g-1)); h,w=g.shape
    g=g+GR[i%9][:h,:w]*.045; return np.repeat((np.clip(g*.97+.012,0,1)*255).astype('u1')[...,None],3,2)
def slow(name,N,ow=PW,oh=PH,wd=1.):
    """N black and white frames of a shot in slow motion, in-between frames by optical flow."""
    f,t,cx,cy,w,s=SH[name]; c=crop(cx,cy,w*wd,ow,oh); C=grab(f,t,int(N*s)+3,c,ow,oh); d=cv2.DISOpticalFlow_create(1); fl={}; gy,gx=np.mgrid[0:oh,0:ow].astype('f4'); R=[]
    wp=lambda im,fw,k: cv2.remap(im,gx-fw[...,0]*float(k),gy-fw[...,1]*float(k),1,borderMode=cv2.BORDER_REPLICATE)
    for i in range(N):
        p=i*s; j=min(int(p),len(C)-2); q=p-int(p)
        if q>.04:
            if j not in fl: g=[cv2.cvtColor(cv2.resize(C[r],(ow//2,oh//2)),7) for r in (j,j+1)]; fl[j]=[cv2.resize(d.calc(g[r],g[1-r],None),(ow,oh))*2 for r in (0,1)]
            im=(wp(C[j],fl[j][0],q)*(1-q)+wp(C[j+1],fl[j][1],1-q)*q).astype('u1')
        else: im=C[j]
        R.append(bw(im,i//2))
    return R
def words(fr,lines,size=50,y=PY+PH+46,a=1.):
    p=Image.fromarray(fr); d=ImageDraw.Draw(p); f=ImageFont.truetype(FN,size); c=int(238*a)
    for i,l in enumerate(lines): d.text(((W-d.textlength(l,font=f))/2,y+i*size*1.25),l,font=f,fill=(c,c,c))
    return np.array(p)

# ===== mk.py =====
"""python3 mk.py VERSION aud | plan | i,j,k (part numbers). Voice sits on the beat before the drop, pictures land on the beat after it."""
import sys,os; from lib import *
# voice: source, in, out, beats before the drop, caption
S1=(a_,4.44,5.62,'Sweden, of course.'); S2=(a_,5.63,6.84,'And then Norway.'); S3=(a_,6.84,7.62,'And then Denmark.'); S4=(a_,7.62,9.06,'And then not Finland.')
Q=(a_,2.46,4.34,"What country's got the most attractive women?"); WK=(w_,0.,3.75,'')
def talk(first,gaps,lead): k=sum(gaps); D=lead+k*B; o=[(first,0.)]; T=lead; [o.append((s,T:=T)) or (T:=T+g*B) for s,g in zip((S1,S2,S3,S4),gaps)]; return D,o
C={'1':talk(WK,(4,4,3,5),4.0),'2':talk(Q,(4,4,3,5),2.2),'3':talk(Q,(5,5,4,5),2.2)}
P=lambda n: 'pic/'+n+'.jpg'
# after the drop: beat, length, kind, items (shot name or picture path)
E={'2':[(0,3,'full',['cam']),(3,1,'full',['look']),(4,1,'full',['drink']),(5,1,'full',['open']),(6,.5,'full',['smoke']),(6.5,.5,'full',['say']),(7,1,'full',['cam2']),
 (8,4,'cols',['turn','look','drink','cam2'],(1,1.5,2)),(12,1,'full',['chin']),(13,1,'full',['buck']),(14,2,'swap',['walk','wait','hand','open'],(.5,1,1.5)),
 (16,4,'grid',['trio','drink','say','smoke','look','cam'],(.5,1,1.5,2,2.5)),(20,.5,'full',['point']),(20.5,.5,'full',['down']),(21,1,'full',['drink2']),(22,4.5,'end',['grin'])]}
if os.path.exists('hist.py'): exec(open('hist.py').read())
SONG='/dev/shm/m/drop2four.mp3'; ORG='/dev/shm/m/organold.mp3'; DROPS=15.651; RATE=150/149.489
ENDT=['Comment your country.','Next edit is yours.']
TXT={}
def parts(v):
    D,vo=C[v]; o=[('t',s,T,T+s[2]-s[1]) for s,T in vo]
    if v=='3' and 'LAND' in globals(): o+=[('l',LAND[i],T+s[2]-s[1],vo[i+1][1] if i+1<len(vo) else D-.5*B) for i,(s,T) in enumerate(vo) if i]
    o+=[('e',e,D+e[0]*B,D+(e[0]+e[1])*B) for e in E.get(v,[])]
    TXT[v]=round((D+26*B)*FPS)
    return [(k,x,round(a*FPS),round(b*FPS)) for k,x,a,b in o],D+max(e[0]+e[1] for e in E.get(v,[(0,1)]))*B
def pic(p,N,ow,oh,colour=False):
    q,fx,fy=(p.split('@')+['.5','.5'])[:3]; im=cv2.imread(q)[...,::-1]; h,w=im.shape[:2]; k=max(ow/w,oh/h); im=cv2.resize(im,(max(ow,round(w*k)),max(oh,round(h*k))),interpolation=3 if k<1 else 4); h,w=im.shape[:2]; x=int((w-ow)*float(fx)); y=int((h-oh)*float(fy)); im=im[y:y+oh,x:x+ow]
    return [im if colour else bw(im,i//2,.35) for i in range(N)]
def film(p,N,ow,oh):
    f,t,s=p[5:].split('@'); n=int(N*float(s))+2; o=subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',f,'-frames:v',str(n),'-vf',f'fps=30,crop=iw*.9:ih*.86,scale={ow}:{oh}:force_original_aspect_ratio=increase:flags=lanczos,crop={ow}:{oh}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    F=np.frombuffer(o,'u1').reshape(-1,oh,ow,3); return [bw(F[min(int(i*float(s)),len(F)-1)],i//2,.35) for i in range(N)]
def it(n,N,ow=PW,oh=PH,wd=1.): return film(n,N,ow,oh) if n.startswith('film:') else pic(n,N,ow,oh) if '/' in n else slow(n,N,ow,oh,wd)
def spot(im):
    y,x=np.mgrid[-1:1:PH*1j,-1:1:PW*1j]; m=np.clip(1.25-(x**2*1.15+y**2*.5),.05,1)[...,None]; f=im.astype('f4')/255; g=f.mean(2,keepdims=True); f=g+(f-g)*.62; return (np.clip(f**.86*m*1.02,0,1)*255).astype('u1')
def run(v,K):
    L,_=parts(v)
    for q in K:
        k,x,a,b=L[q]; N=b-a; O=[]
        if k=='t':
            f,s,e,c=x; big=f==w_ or (c==Q[3] and v=='3'); 
            if c==Q[3] and v=='2': O=[np.zeros((PH,PW,3),'u1')]*N
            else: F=grab(f,s,N,crop(360,560,720,PW,PH) if big else crop(398,420,440,PW,PH),PW,PH); O=[(F[min(i,len(F)-1)] if big else spot(F[min(i,len(F)-1)])) for i in range(N)]
        elif k=='l': O=[np.zeros((PH,PW,3),'u1')]*N if x is None else pic(x,N,PW,PH,True)
        else:
            kd,I=x[2],x[3]; at=[round(t*B*FPS) for t in (x[4] if len(x)>4 else ())]; O=[f.copy() for f in it(I[0],N)]
            if kd=='cols': bx=[(c*360,0,360,PH) for c in range(3)]
            elif kd=='grid': bx=[(0,405,540,405),(540,405,540,405),(540,0,540,405),(0,0,540,405),(250,115,580,580)]
            elif kd=='swap': bx=[(180,135,720,540)]*3
            else: bx=[]
            for n,s,(X,Y,w,h) in zip(I[1:],at,bx):
                R=it(n,N-s,w,h,.55 if kd=='cols' else .8 if kd=='grid' and w==580 else 1.)
                for i in range(N-s):
                    if w==580: m=np.zeros((h,w,1),'f4'); cv2.circle(m,(290,290),286,1.,-1,16); O[s+i][Y:Y+h,X:X+w]=(R[i]*m+O[s+i][Y:Y+h,X:X+w]*(1-m)).astype('u1')
                    else: O[s+i][Y:Y+h,X:X+w]=R[i]
        for i in range(N):
            fr=np.zeros((H,W,3),'u1'); fr[PY:PY+PH]=O[i]
            if k=='t' and f==w_: fr=words(fr,["Yes lads, who's got",'the most attractive women?'] if i<96 else ['What country?'],54,PY+PH+50)
            elif k=='t' and x[3]:
                tt=i/FPS; ls=["What country's got","the most attractive women?"] if x is Q else [x[3]] if x[3]!='*' else ['But then Dutch.'] if tt<.80 else ['All Nordic.']; fr=words(fr,ls,54,H//2-60 if v=='2' and x is Q else PY+PH+50)
            if k=='e' and a+i>=TXT[v]: fr=words(fr,ENDT,50)
            cv2.imwrite(f'F{v}/{a+i:04d}.jpg',fr[...,::-1],[1,97])
        print(v,q,k,a,b,flush=True)
def aud(v):
    import soundfile as sf; from scipy.signal import butter,sosfilt,fftconvolve
    R=48000; D,vo=C[v]; VL=vo[-1][0][2]-vo[-1][0][1]; _,EN=parts(v); n=int(EN*R); X=np.zeros((n,2),'f4')
    dec=lambda f,s,d,af='anull': np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',f,'-af',af,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
    SP=np.zeros((n,2),'f4')
    for (f,s,e,c),T in vo:
        ctx=.6 if s>.6 else 0; y=dec(f,s-ctx,e-s+ctx+.1,'highpass=f=130,afftdn=nr=14:nf=-28')[int(ctx*R):int((ctx+e-s)*R)]; y=np.repeat(y.mean(1,keepdims=True),2,1); y*=.2/np.sqrt(np.mean(y**2)); k=int(.01*R); y[:k]*=np.linspace(0,1,k)[:,None]; k=int(.022*R); y[-k:]*=np.linspace(1,0,k)[:,None]; i=int(T*R); (X if c in ('',Q[3]) else SP)[i:i+len(y)]+=y[:n-i]
    g=np.random.default_rng(1); t=np.arange(int(2.4*R))/R; ir=g.normal(0,1,(len(t),2))*np.exp(-t*3.0)[:,None]; ir=sosfilt(butter(2,[250,3800],'band',fs=R,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); pre=int(.028*R)
    wet=np.stack([fftconvolve(SP[:,c],ir[:,c])[:n] for c in (0,1)],1); wet=np.vstack([np.zeros((pre,2)),wet])[:n]; tt=np.arange(n)/R; wet*=np.interp(tt,[0,D-.10,D-.02],[1,1,0])[:,None]
    X=np.tanh((X+SP+wet*.42)*1.1)/1.1
    x=dec(SONG,0,60,f'aresample=48000,asetrate={round(48000*RATE)},aresample=48000'); i0=int(DROPS/RATE*R); dr=x[i0:i0+int(12.86*R)].copy(); k=int(.35*R); dr[-k:]*=np.linspace(1,0,k)[:,None]**2   # the drop, starting dead on its first kick
    o=dec(ORG,0,13.3,'atempo=1.07175'); od=13.74/1.07175; j=int(round((od-D)*R)); o=o[j:] if j>=0 else np.vstack([np.zeros((-j,2),'f4'),o]); o=np.pad(o,((0,max(0,n-len(o))),(0,0)))[:n]      # organ alone, its own drop time lined up with ours
    G=.42/np.sqrt((dr**2).mean()); Go=.13/np.sqrt((o[int(1*R):int((D-1)*R)]**2).mean()); ow=np.stack([fftconvolve(o[:,c],ir[:,c])[:n] for c in (0,1)],1)*.55; o=(o+ow)*Go
    ve=vo[-1][1]+VL; env=np.interp(tt,[0,.1,vo[1][1]-.1,vo[1][1]+.15,ve-.1,ve+.12,D-.05,D-.005,EN],[.7,1.05,1.05,.62,.62,1.15,1.15,0,0] if v!='4' else [.5,.62,.62,.62,.62,1.15,1.15,0,0]); mu=o*env[:,None]; q=int(round(D*R)); m=min(len(dr),n-q); mu[q:q+m]+=dr[:m]*G
    tl=np.stack([fftconvolve(dr[:,c],ir[:,c])[:n-q] for c in (0,1)],1); w=np.interp(np.arange(len(tl))/R,[0,12.4,12.8,14],[0,0,1,.6]); mu[q:]+=tl*w[:,None]*G*.5
    sf.write(f'mix{v}.wav',np.clip((X*.72+mu)*.62,-1,1),R,subtype='FLOAT')
if __name__=='__main__':
    v,k=sys.argv[1:3]
    if k=='aud': aud(v)
    elif k=='plan': L,e=parts(v); print(v,'drop %.2f end %.2f song in %.2f'%(C[v][0],e,DROP-C[v][0])); [print(i,p[0],p[2],p[3],str(p[1])[-60:]) for i,p in enumerate(L)]
    else: run(v,[int(i) for i in k.split(',')])

# ===== hist.py =====
S5=(a_,9.07,11.39,'*'); S5a=(a_,9.07,10.35,'*')
def talk(first,segs,lead):
    D=lead+sum(g for _,g in segs)*B; o=[(first,0.)]; T=lead
    for s,g in segs: o.append((s,T)); T+=g*B
    return D,o
C={'1':talk(WK,((S1,4),(S2,4),(S3,3),(S5,7)),10*B),'3':talk(Q,((S1,5),(S2,5),(S3,4),(S5a,4)),6*B)}
C['2']=talk(Q,((S1,5),(S2,5),(S3,4),(S5,7)),6*B)
C['4']=talk(S1,((S2,4),(S3,3),(S5,7)),4*B)      # no question: straight in on his answer, the hook is the text above him
LAND=[None,P('expo'),P('sisters'),P('square'),None]
f1=lambda b,x: (b,1,'full',[x])
def grid(b,I): return (b,6,'grid',I,(1,2,3,4,5))
def cols(b,I): return (b,4,'cols',I,(1,2,3))
def swap(b,I): return (b,4,'swap',I,(1,2,3))
# every beat of the drop changes the picture: a new shot, a new column, a new tile or a new centre photo
E={'1':[f1(0,'cam'),f1(1,P('ship')),f1(2,'look'),f1(3,P('window')+'@.7@.3'),f1(4,'drink'),f1(5,P('stave')),f1(6,'smoke'),f1(7,P('sisters')),cols(8,[P('fish'),'cam2',P('well')+'@.25@.5','say']),
 f1(12,P('hurdle')),f1(13,'open'),f1(14,P('pony')+'@.1@.3'),f1(15,'laugh'),grid(16,[P('merok'),P('hard')+'@.5@.05','drink2',P('feast'),'turn','cam']),f1(22,P('cape')),f1(23,'chin'),swap(24,[P('opening'),P('tivoli'),'hand',P('bergen2')]),
 f1(28,'trio'),f1(29,P('kung')),f1(30,'point'),(31,2.5,'full',['grin'])],
 '3':[f1(0,P('ship')),f1(1,'cam'),f1(2,P('cape')),f1(3,'drink'),f1(4,P('hard')+'@.5@.05'),f1(5,'smoke'),f1(6,P('hurdle')),f1(7,'look'),swap(8,[P('fish'),'cam2',P('window')+'@.7@.3','open']),
 f1(12,P('stave')),f1(13,'say'),f1(14,P('pulpit')),f1(15,'laugh'),cols(16,[P('merok'),P('well')+'@.25@.5','cam',P('pony')+'@.13@.5']),f1(20,P('cph')),f1(21,'chin'),grid(22,[P('tivoli'),P('stave'),'drink2',P('feast'),'turn',P('window')+'@.75@.3']),
 f1(28,'hand'),f1(29,P('opening')),f1(30,'point'),(31,2.5,'full',['trio'])]}
E['2']=[f1(0,'cam'),f1(1,'look'),f1(2,'drink'),f1(3,'open'),f1(4,'smoke'),f1(5,'say'),f1(6,'cam2'),f1(7,'laugh'),cols(8,['turn','look','drink','cam2']),
 f1(12,'chin'),f1(13,'buck'),f1(14,'hand'),f1(15,'drink2'),swap(16,['walk','wait','hand','open']),f1(20,'point'),f1(21,'down'),grid(22,['trio','drink','say','smoke','look','cam']),
 f1(28,'chin'),f1(29,'point'),f1(30,'laugh'),(31,2.5,'full',['grin'])]
E['4']=[f1(0,'cam2'),f1(1,P('skansen')),f1(2,'laugh'),f1(3,P('kung')),f1(4,'open'),f1(5,P('cape')),f1(6,'drink2'),f1(7,P('window')+'@.7@.3'),swap(8,[P('bergen'),'say',P('hard')+'@.5@.05','look']),
 f1(12,P('pony')+'@.1@.3'),f1(13,'smoke'),f1(14,P('ship')),f1(15,'chin'),cols(16,[P('cph'),'cam',P('well')+'@.25@.5','drink']),f1(20,P('pulpit')),f1(21,'hand'),f1(22,P('hurdle')),f1(23,'trio'),
 grid(24,[P('tivoli'),P('feast'),'open',P('stave'),'turn','look']),f1(30,P('opening')),(31,2.5,'full',['grin'])]

# ===== sync.py =====
import sys,subprocess,numpy as np
sys.path.insert(0,'/dev/shm/m'); from kick import kicks
f,D=sys.argv[1],float(sys.argv[2])
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','crop=1080:810:0:555,scale=96:72,format=gray','-f','rawvideo','-'],capture_output=True).stdout,'u1').reshape(-1,72,96).astype('f4')
d=np.r_[0,np.abs(np.diff(v,axis=0)).mean((1,2))]; K=[t for t,_ in kicks(f,D-.05,len(v)/30)]
print(f,'frames',len(v),'kicks',len(K),'first',K[0]); bad=[];off=[]
for t in K:
    w=[i for i in range(max(0,round(t*30)-3),min(len(v),round(t*30)+4))]; b=max(w,key=lambda i:d[i]); near=np.median(d[max(0,b-6):b+7])
    ok=d[b]>max(4,3*near); off.append((b/30-t)*1000 if ok else 0)
    if not ok: bad.append((round(t,2),round(float(d[b]),1)))
print('kicks with no picture change',bad); print('offset ms',[round(o) for o in off])

# ===== kick.py =====
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks
def kicks(f,a,b,sr=44100):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4')[int(a*sr):int(b*sr)]
    # attack of the kick: click energy 1.5k to 6k together with low end rising
    lo=sosfiltfilt(butter(3,[40,160],'bp',fs=sr,output='sos'),x); h=44
    e=np.array([np.sqrt(np.mean(lo[i:i+220]**2)) for i in range(0,len(lo)-220,h)]); e=np.log(e+.01); d=np.convolve(e,np.r_[np.ones(12),-np.ones(12)]/12,'same')
    p,_=find_peaks(d,height=.35,distance=int(.22*sr/h)); return [(a+q*h/sr,round(d[q],2)) for q in p]
if __name__=='__main__':
    f,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); K=kicks(f,a,b); t=np.array([k[0] for k in K]); print(f,len(K)); print(' '.join('%.3f'%v for v in t)); d=np.diff(t); print('gap median %.4f = %.2f BPM'%(np.median(d),60/np.median(d))); print('gaps',' '.join('%d'%(v*1e3) for v in d))

# ===== enc.sh =====
v=$1; o=$2; cd /dev/shm/old; OV=''; VF='-vf'; PRE=''; [ -f top$v.png ] && { OV="-i top$v.png"; VF='-filter_complex'; PRE='[0][2]overlay=format=auto,'; }
python3 - $v <<'P'
import sys,cv2,numpy as np,os; sys.argv=['x']+sys.argv[1:]; sys.path.insert(0,'.'); from mk import parts
v=sys.argv[1]; L,e=parts(v); cov=set()
for _,_,a,b in L: cov|=set(range(a,b))
n=round(e*30); z=np.zeros((1920,1080,3),'u1'); g=[i for i in range(n) if i not in cov]
for i in g: cv2.imwrite(f'F{v}/{i:04d}.jpg',z)
m=[i for i in range(n) if not os.path.exists(f'F{v}/{i:04d}.jpg')]; print('frames',n,'black',len(g),'missing',len(m),m[:5])
for f in os.listdir(f'F{v}'):
    if int(f[:4])>=n: os.remove(f'F{v}/'+f)
P
ffmpeg -v error -y -i mix$v.wav -af 'alimiter=limit=0.84:attack=2:release=60:level=disabled' -ar 48000 mn$v.wav
ffmpeg -v error -y -framerate 30 -i F$v/%04d.jpg -i mn$v.wav $OV -c:v libx264 -preset fast -threads 4 -crf 17 -maxrate 13M -bufsize 20M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 $VF "${PRE}scale=out_color_matrix=bt709:out_range=tv" -c:a aac -b:a 256k -shortest -movflags +faststart $o
ffmpeg -v info -i $o -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "I:|Peak:" | tail -2; ffprobe -v error -show_entries stream=width,height,duration -of csv=p=0 $o

