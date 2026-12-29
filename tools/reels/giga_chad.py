"""Giga Chad drop, part 1: masks and black and white studio grade (look.py). Part 2 below: cut list (build3.py). Part 3: sound (aud.py).
Only the grade and the background change. The face is never altered. Run each segment group as its own process: the mask model freezes in a shared pool."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/309832187677/scratchpad/nm/stub')
import cv2,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='/tmp/claude-0/s/309832187677/scratchpad/nm/seg.tflite'),output_confidence_masks=True))
def mask(rgb):
    s=cv2.resize(rgb,(540,960),interpolation=cv2.INTER_AREA); r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(s))).confidence_masks
    m=r[0].numpy_view().squeeze() if len(r)==1 else 1-r[0].numpy_view().squeeze()
    b=(m>.5).astype('uint8'); n,l,st,_=cv2.connectedComponentsWithStats(b)
    if n>1:
        k=1+np.argmax(st[1:,4]); m=m*cv2.dilate((l==k).astype('uint8'),np.ones((15,15)))
    m=cv2.resize(m.astype('float32'),(1080,1920),interpolation=cv2.INTER_CUBIC)
    g=cv2.resize(rgb,(1080,1920)).astype('float32').mean(2)/255
    return cv2.ximgproc.guidedFilter(g,m,24,1e-4) if hasattr(cv2,'ximgproc') else cv2.GaussianBlur(m,(0,0),4)
clahe=cv2.createCLAHE(2.0,(6,6)); rng=np.random.default_rng(4)
yy,xx=np.mgrid[0:1920,0:1080]; vig=np.clip(1.12-.62*(((xx-540)/760)**2+((yy-800)/1250)**2),.15,1).astype('float32')
def grade(rgb,m):
    f=rgb.astype('float32'); L=(.42*f[...,0]+.42*f[...,1]+.16*f[...,2]).clip(0,255).astype('uint8')
    L=(.55*L+.45*clahe.apply(L))/255.
    fg=L; med=np.median(fg[m>.8]) if (m>.8).any() else .4
    x=np.clip((fg-.06)/.80,0,1); x=x**1.25; x=x*x*(3-2*x)*.75+x*.25
    m2=np.clip((m-.35)/.6,0,1); bg=np.clip(L,0,1)**1.6*.10+.015
    o=x*m2+bg*(1-m2); o*=vig; o+=rng.normal(0,.018,o.shape); return (np.clip(o,0,1)*255).astype('uint8')
def crop(fr,z,cx,cy):
    h,w=fr.shape[:2]; cw,ch=w/z,h/z; x=int(np.clip(cx*w-cw/2,0,w-cw)); y=int(np.clip(cy*h-ch/2,0,h-ch)); return cv2.resize(fr[y:y+int(ch),x:x+int(cw)],(1080,1920),interpolation=cv2.INTER_LANCZOS4)
if __name__=='__main__':
    c=cv2.VideoCapture('/tmp/claude-0/s/309832187677/scratchpad/eyesrc/e6.mp4'); T=[(28.8,1.0,.5,.5),(29.1,1,.5,.5),(125.6,1,.5,.5),(86.1,2.6,.2,.3),(236.0,1.5,.3,.35),(122.3,1,.5,.5),(174.6,1.15,.5,.5),(174.6,3,.55,.85),(159.6,1.25,.5,.6),(127.8,1.15,.45,.6)]
    R=[]
    for t,z,x,y in T:
        c.set(cv2.CAP_PROP_POS_MSEC,t*1000); fr=c.read()[1][...,::-1]; f=crop(fr,z,x,y); R.append(cv2.resize(grade(f,mask(f)),(400,711),interpolation=cv2.INTER_AREA))
    cv2.imwrite('/dev/shm/gc/look.jpg',np.vstack([np.hstack(R[:5]),np.hstack(R[5:])]))

# ===== build3.py =====
"""Giga Chad drop: colour interview -> black and white studio montage on the drop, twice. Cut to Houston, 88 BPM."""
import sys; sys.path.insert(0,'/dev/shm/gc')
from look import *
import subprocess,os
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
SRC='/tmp/claude-0/s/309832187677/scratchpad/eyesrc/e6.mp4'; B=60/88; FPS=30; O='/dev/shm/gc/fr'; os.makedirs(O,exist_ok=True)
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
if not os.path.exists(F):
    import glob; F=glob.glob('/usr/share/fonts/**/InterDisplay-Bold*',recursive=True)[0]
EM='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def text(lines,size,y,emoji=None):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im); f=ImageFont.truetype(F,size)
    for i,l in enumerate(lines):
        parts=[(p,k%2) for k,p in enumerate(l.split('*')) if p]; w=sum(d.textlength(p,font=f) for p,_ in parts); e=emoji and i==len(lines)-1; ew=int(size*1.25) if e else 0
        x=540-(w+ew)/2; yy=y+i*size*1.18
        for p,k in parts:
            d.text((x,yy),p,font=f,fill=(255,220,40,255) if k else (255,255,255,255),stroke_width=max(4,size//14),stroke_fill=(0,0,0,255)); x+=d.textlength(p,font=f)
        if e:
            g=Image.new('RGBA',(150,150),(0,0,0,0)); ImageDraw.Draw(g).text((4,4),emoji,font=ImageFont.truetype(EM,109),embedded_color=True); g=g.crop(g.getbbox()); h=int(size*1.02); g=g.resize((int(g.width*h/g.height),h),Image.LANCZOS); im.alpha_composite(g,(int(x+size*.22),int(yy+size*.14)))
    return np.array(im)
# source in, length in beats or seconds, speed, zoom, cx, cy, bw
D1=[(55.36,.48,1,1.32,.42,.24,0),(55.84,.90,1,2.0,.24,.17,0),(56.74,.72,1,1.75,.62,.17,0),(57.46,.6273,1,2.25,.24,.16,0)]
D2=[(58.84,.41,1,1.75,.62,.17,0),(59.80,.58,1,1.75,.62,.17,0),(60.66,1.48,1,2.0,.24,.17,0),(62.88,.70,1,1.75,.62,.17,0),(63.74,.9209,1,2.25,.24,.16,0)]
G1=[(28.42,2,.6,1.0,.5,.5,1),(125.45,1,.6,1.0,.5,.5,1),(85.95,2,.6,2.6,.2,.3,1),(174.5,1,.6,2.7,.56,.83,1),(235.72,2,.55,1.75,.3,.33,1),(121.95,1,.65,1.0,.5,.5,1),(88.3,1,.6,2.9,.2,.27,1)]
G2=[(160.25,1,.6,1.25,.52,.6,1),(151.65,1,.6,2.3,.66,.53,1),(70.65,2,.5,2.9,.22,.25,1),(126.2,1,.6,1.0,.5,.5,1),(175.42,1,.6,1.15,.5,.5,1),(29.0,1,.6,1.35,.6,.4,1),(127.66,5,.16,1.0,.5,.5,1)]
segs=[]; t=0
for block,beats in ((D1,0),(G1,1),(D2,0),(G2,1)):
    for s in block:
        L=s[1]*B if beats else s[1]; segs.append((t,t+L)+(s[0],)+s[2:]); t+=L
END=t; DR1=4*B; BK=14*B; DR2=20*B
def rd(t): return int(round(t*FPS))
TX=[(0,2.1,text(["Asked him","*where he's from*"],96,1150)),(.48,1.38,text(['Mixed'],78,1440)),(1.38,2.1,text(['Mixed *with?*'],78,1440)),(2.32,DR1,text(['*Chad.*'],150,1300)),
    (DR1,DR1+5*B,text(['From *Chad*'],150,1430)),(DR1+5*B,BK,text(['Also a *Chad*'],140,1430,'\U0001F5FF'))]
def sub(s,off,l): return (s,s+off,text([l],78,1300))
o=BK
for a,b,l in ((0,.41,'*Chad?*'),(.41,.99,"What's *that?*"),(.99,2.47,"It's in the *middle of Africa*"),(2.47,3.17,'Oh, *Chad*'),(3.17,4.09,'Yes. *Chad.*')): TX.append((o+a,o+b,text([l],78 if len(l)<24 else 70,1300)))
TX.append((END-5*B,END,text(['*Follow* for more','*Chads*'],118,215,'\U0001F5FF')))
LOW={4:.55,5:2,6:.44,7:0,8:.70,9:.72,10:.52,16:.62,17:.62,18:.55,19:2,20:.6,21:.6,22:.72}   # below this the key is off (clothes)
RECT={4:(0,.44,.28,1),8:(.5,.9,.40,.74)}      # face / sleeve areas the key must not touch
TOP={6:(.13,60),10:(.16,60),17:(.36,60),18:(.235,60)}      # building behind the hair: brightness key above this line, feathered
yy1=np.arange(1920,dtype='float32')[:,None]
def key(rgb,m,i):
    r,g,b=[rgb[...,q].astype('float32') for q in range(3)]; L=(r+g+b)/3
    sky=np.clip((L-105)/50,0,1)*np.clip((b-r+14)/16,0,1); gate=np.clip((LOW.get(i,2)*1920-yy1)/80,0,1); sky=sky*gate
    core=cv2.erode((m>.6).astype('uint8'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(151,151)),borderValue=1).astype('float32'); core=cv2.GaussianBlur(core,(0,0),12)
    if i in TOP:
        g2=np.clip((TOP[i][0]*1920+TOP[i][1]-yy1)/(2*TOP[i][1]),0,1); br=np.clip((cv2.GaussianBlur(L,(0,0),2)-95)/35,0,1)*g2; sky=np.maximum(sky,br); core=core*(1-g2)
    if i in RECT:
        q=RECT[i]; e=np.ones(L.shape,'float32'); e[int(q[2]*1920):int(q[3]*1920),int(q[0]*1080):int(q[1]*1080)]=0; sky*=cv2.GaussianBlur(e,(0,0),14)
    return m*(1-cv2.GaussianBlur(sky.astype('float32'),(0,0),1.0)*(1-core))
def job(i):
    a,b,s,sp,z,x,y,bw=segs[i]; n0,n1=rd(a),rd(b); N=n1-n0; c=cv2.VideoCapture(SRC); st=int(round(s*FPS)); c.set(cv2.CAP_PROP_POS_FRAMES,st); buf=[]
    for _ in range(int(N*sp)+3): buf.append(c.read()[1][...,::-1])
    fl={}; dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gy,gx=np.mgrid[0:1920,0:1080].astype('float32')
    C=[crop(f,z,x,y) for f in buf]; M=[]
    if bw:
        M=[mask(f) for f in C]
    for k in range(N):
        p=k*sp; j=int(p); w=p-j
        if w<.02 or not bw: f=C[j]; m=M[j] if bw else None
        else:
            if j not in fl:
                q=[cv2.cvtColor(cv2.resize(C[u],(540,960)),cv2.COLOR_RGB2GRAY) for u in (j,j+1)]; fl[j]=[cv2.resize(dis.calc(q[u],q[1-u],None),(1080,1920))*2 for u in (0,1)]
            ab,ba=fl[j]; W=lambda im,fw,s: cv2.remap(im,gx-fw[...,0]*s,gy-fw[...,1]*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            f=(W(C[j],ab,w)*(1-w)+W(C[j+1],ba,1-w)*w).astype('uint8'); m=W(M[j],ab,w)*(1-w)+W(M[j+1],ba,1-w)*w
        if bw: g=grade(f,key(f,m,i)); f=np.dstack([g]*3)
        T=(n0+k)/FPS
        if bw and (abs(a-DR1)<.01 or abs(a-DR2)<.01) and k<3: f=(f*(1-[.85,.5,.2][k])+255*[.85,.5,.2][k]).astype('uint8')
        for ta,tb,im in TX:
            if ta-.001<=T<tb-.001: al=im[...,3:]/255.; f=(f*(1-al)+im[...,:3]*al).astype('uint8')
        cv2.imwrite(f'{O}/{n0+k:04d}.jpg',np.ascontiguousarray(f[...,::-1]),[cv2.IMWRITE_JPEG_QUALITY,96])
    return i,n0,n1
if __name__=='__main__':
    print('drop1 %.3f back %.3f drop2 %.3f end %.3f'%(DR1,BK,DR2,END)); cv2.setNumThreads(1)
    for r in map(job,[int(q) for q in sys.argv[1:]] or range(len(segs))): pass
    print(len(os.listdir(O)),rd(END))

# ===== aud.py =====
import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
sr=48000; G='/dev/shm/gc/'; P='/tmp/claude-0/s/309832187677/scratchpad/'
subprocess.run(f'ffmpeg -v error -y -i {P}eyesrc/e6.mp4 -t 70 -ar {sr} -ac 2 {G}v.wav; ffmpeg -v error -y -ss 60 -t 30 -i {P}crm/houston.mp3 -ar {sr} -ac 2 {G}h.wav',shell=True)
v,_=sf.read(G+'v.wav'); h,_=sf.read(G+'h.wav'); B=60/88; DR1,BK,DR2,END=4*B,14*B,20*B,32*B; n=int(END*sr); t=np.arange(n)/sr
import sys; sys.argv=['x']; sys.path.insert(0,G)
D1=[(55.36,.48),(55.84,.90),(56.74,.72),(57.46,.6273)]; D2=[(58.84,.41),(59.80,.58),(60.66,1.48),(62.88,.70),(63.74,.9209)]
vo=np.zeros((n,2)); fd=int(.012*sr)
for D,o in ((D1,0),(D2,BK)):
    for s,l in D:
        a=v[int(s*sr):int(s*sr)+int(l*sr)].copy(); r=np.linspace(0,1,fd)[:,None]; a[:fd]*=r; a[-fd:]*=r[::-1]; i=int(o*sr); a=a[:n-i]; vo[i:i+len(a)]+=a; o+=l
vo=sosfilt(butter(4,110,'hp',fs=sr,output='sos'),vo,axis=0)
act=np.abs(vo).max(1); lv=np.sqrt((vo[act>.05]**2).mean()); vo*=10**(-15/20)/lv; vo=np.tanh(vo*1.1)/1.1
sf.write(G+'voice.wav',vo,sr)
m=h[int((65.5104-60-DR1)*sr):][:n].copy()      # one continuous stretch, drop lands on DR1
low=sosfiltfilt(butter(3,420,'lp',fs=sr,output='sos'),m,axis=0)
def ramp(pts): return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])[:,None]
full=ramp([(0,.13),(DR1-.12,.13),(DR1-.02,1),(BK-.02,1),(BK+.05,0),(DR2-.03,0),(DR2,1),(END-.7,1),(END,.0)])
mf=ramp([(0,0),(BK-.02,0),(BK+.05,.26),(DR2-.03,.26),(DR2,0),(END,0)])
k=(t>=DR1)&(t<BK); m0=10**(-13.5/20)/np.sqrt((m[k]**2).mean())
mu=(m*full+low*mf)*m0
x=vo+mu; pk=np.abs(x).max(); 
sf.write(G+'mix.wav',x*.5,sr); print('peak',pk)
