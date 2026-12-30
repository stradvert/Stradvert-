"""Giga Chad, two different drops (version 6, current): street background until the music comes back, then the flag. Split on the ===== markers into separate files in one folder.
look.py and build4.py: mask, crop, key and text helpers. flag.py: waving Chad flag and cut-out. hero.py: black and white him over the flag or over a background plate.
strips.py <names>: renders each speed-ramped shot (name_e = epic black and white plate, no flag). plan.py: the timeline. mk.py hook|edit|edit2|end1|end2: frames. aud5.py: sound.
Plates: Mixkit 47947 lightning, 4396 snow mountains, 50951 and 1962 smoke. Song (from the reference Ryan sent) and footage stay out of git."""

# ===== look.py =====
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

# ===== build4.py =====
"""Giga Chad drop: colour interview -> black and white studio montage on the drop, twice. The montage is a 16:9 strip on black, 154 BPM."""
import sys; sys.path.insert(0,'/dev/shm/g5')
from look import *
import subprocess,os
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
SRC='/tmp/claude-0/s/309832187677/scratchpad/eyesrc/e6.mp4'; B=.3889; FPS=30; O='/dev/shm/gc/fw'; os.makedirs(O,exist_ok=True)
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
# montage: source in, beats, speed, zoom, cx, cy, bw, id (for the clean-up tables), strip centre in the 1920 frame
G1=[(28.42,4,.5,1.0,.5,.5,1,4,745),(125.45,2,.5,1.0,.5,.5,1,5,1120),(85.95,4,.5,2.6,.2,.3,1,6,520),(174.5,2,.6,2.7,.62,.83,1,7,1040),(235.72,4,.5,1.75,.34,.33,1,8,965)]
G2=[(121.95,4,.28,1.0,.5,.5,1,9,960),(126.2,2,.5,1.0,.5,.5,1,19,1040),(70.65,4,.45,2.9,.25,.25,1,18,850),(175.7,2,.7,1.15,.5,.5,1,20,930),(29.1,2,.22,1.35,.6,.4,1,21,780),(127.66,6,.16,1.0,.5,.5,1,22,1235)]
segs=[]; t=0; ID=[]; CY=[]
for block,beats in ((D1,0),(G1,1),(D2,0),(G2,1)):
    for s in block:
        L=s[1]*B if beats else s[1]; segs.append((t,t+L)+(s[0],)+s[2:7]); ID.append(s[7] if beats else -1); CY.append(s[8] if beats else 960); t+=L
    if block is D1: DR1=t
    if block is G1: BK=t
    if block is D2: DR2=t
END=t; SH=608; OC=880      # strip height, strip centre on screen
rs=np.random.default_rng(7); haze=sum(cv2.resize(rs.random((n,n)).astype('float32'),(1600,1600),interpolation=cv2.INTER_CUBIC)*w for n,w in ((5,.5),(10,.3),(20,.2))); haze=(haze-haze.min())/(haze.max()-haze.min())
def grade2(rgb,m,cy,T,cx):
    """previous studio grade, plus a soft hazy backlight behind him so dark hair separates from the black"""
    f=rgb.astype('float32'); L=(.42*f[...,0]+.42*f[...,1]+.16*f[...,2]).clip(0,255).astype('uint8'); L=(.55*L+.45*clahe.apply(L))/255.
    x=np.clip((L-.06)/.80,0,1)**1.3; x=x*x*(3-2*x)*.8+x*.2
    m2=np.clip((m-.35)/.6,0,1); gl=np.exp(-(((xx-cx)/430.)**2+((yy-cy+40)/330.)**2)); hz=np.roll(haze,(int(-T*22),int(T*30)),(0,1))[:1080,:1080]; hz=cv2.resize(hz,(1080,1920))
    bg=np.clip(L,0,1)**1.6*.05+.012+gl*(.10+.22*hz)
    v=np.clip(1.1-.55*(((xx-540)/720.)**2+((yy-cy)/520.)**2),.25,1)
    o=x*m2+bg*(1-m2); o=o*v; h=cv2.GaussianBlur(np.clip(o-.72,0,1).astype('float32'),(0,0),16)*.35; o=o+h+rng.normal(0,.016,o.shape); return (np.clip(o,0,1)*255).astype('uint8')
def rd(t): return int(round(t*FPS))
TX=[(0,2.1,text(["Asked him","*where he's from*"],96,1150)),(.48,1.38,text(['Mixed'],78,1440)),(1.38,2.1,text(['Mixed *with?*'],78,1440)),(2.32,DR1,text(['*Chad.*'],150,1300))]   # montage plays with no text (Ryan, 30 Dec)
def sub(s,off,l): return (s,s+off,text([l],78,1300))
o=BK
for a,b,l in ((0,.41,'*Chad?*'),(.41,.99,"What's *that?*"),(.99,2.47,"It's in the *middle of Africa*"),(2.47,3.17,'Oh, *Chad*'),(3.17,4.085,'Yes. *Chad.*')): TX.append((o+a,o+b,text([l],78 if len(l)<24 else 70,1300)))
# no follow line (Ryan, 30 Dec): the ask goes in the caption
LOW={4:.55,5:2,6:.44,7:0,8:.70,9:.72,10:.52,16:.62,17:.62,18:.55,19:2,20:.6,21:.6,22:.72}   # below this the key is off (clothes)
RECT={4:(0,.44,.28,1),8:(.43,.83,.40,.74)}      # face / sleeve areas the key must not touch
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
        if bw:
            mk=key(f,m,ID[i]); 
            if k==0: r=mk[max(CY[i]-300,0):CY[i]+100]; gx0=float((r.sum(0)*np.arange(1080)).sum()/max(r.sum(),1))
            g=grade2(f,mk,CY[i],n0/FPS+k/FPS,gx0); h=SH
            if abs(a-DR1)<.01 or abs(a-DR2)<.01: h=int(SH+(1920-SH)*[.75,.38,.14,.04][k]) if k<4 else SH      # the bars slam shut on the drop
            o=np.zeros((1920,1080),'uint8'); u=max(-h//2,-OC,-CY[i]); w2=min(h//2,1920-OC,1920-CY[i]); o[OC+u:OC+w2]=g[CY[i]+u:CY[i]+w2]; f=np.dstack([o]*3)
        T=(n0+k)/FPS
        if 9<=i<=13:                      # second chat: green screen style, waving Chad flag behind them
            import flag as fg
            if k==0: AL=[fg.tidy(q,fg.alpha(q,mask(q),i+2),i+2) for q in C[:N]]
            al=AL[k] if i>=12 else .5*AL[k]+.25*AL[max(k-1,0)]+.25*AL[min(k+1,N-1)]; f=fg.comp(f,al,T,(1.6,.55,.37) if i==12 else None)
        if bw and (abs(a-DR1)<.01 or abs(a-DR2)<.01) and k<3: q=[.8,.4,.15][k]; f[OC+u:OC+w2]=(f[OC+u:OC+w2]*(1-q)+255*q).astype('uint8')
        for ta,tb,im in TX:
            if ta-.02<=T<tb-.02 and not (bw and abs(a-DR2)<.01): al=im[...,3:]/255.; f=(f*(1-al)+im[...,:3]*al).astype('uint8')
        cv2.imwrite(f'{O}/{n0+k:04d}.jpg',np.ascontiguousarray(f[...,::-1]),[cv2.IMWRITE_JPEG_QUALITY,96])
    return i,n0,n1
if __name__=='__main__':
    print('drop1 %.3f back %.3f drop2 %.3f end %.3f'%(DR1,BK,DR2,END)); cv2.setNumThreads(1)
    for r in map(job,[int(q) for q in sys.argv[1:]] or range(len(segs))): pass
    print(len(os.listdir(O)),rd(END))

# ===== flag.py =====
"""second chat: cut them out in colour and put a waving Chad flag behind (green screen style)"""
from look import *
W,H=1080,1920
def flag(T):
    y,x=np.mgrid[0:H:2,0:W:2].astype('float32')
    ph=x/W*7.5+y/H*1.6-T*3.2; ph2=x/W*3.1-y/H*2.6-T*2.1
    d=16*np.sin(ph)+22*np.sin(ph2); u=(x+d)/W; sh=1+.13*np.cos(ph)+.12*np.cos(ph2)+.05*np.cos(x/W*17-T*4+y/H*3)
    cols=np.array([[0,38,120],[254,203,0],[206,16,44]],'float32')      # blue, yellow, red
    e=.0025; a=np.clip((u-1/3)/e*.5+.5,0,1)[...,None]; b=np.clip((u-2/3)/e*.5+.5,0,1)[...,None]
    c=cols[0]*(1-a)+cols[1]*a*(1-b)+cols[2]*b
    return cv2.resize(np.clip(c*sh[...,None]*.93,0,255),(W,H),interpolation=cv2.INTER_LINEAR)
NECK={11:.235,12:.235,13:.36,14:.235,15:.42}
yy1=np.arange(H,dtype='float32')[:,None]
def alpha(f,m,i):
    L=f.astype('float32').mean(2); sky=np.clip((L-105)/60,0,1)*np.clip((f[...,2].astype('float32')-f[...,0]+22)/18,0,1)*np.clip((NECK[i]*H-yy1)/70,0,1)
    core=cv2.erode((m>.6).astype('uint8'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(91,91)),borderValue=1).astype('float32'); core=cv2.GaussianBlur(core,(0,0),10)
    m=np.clip((m-.3)/.55,0,1); return np.clip(m*(1-cv2.GaussianBlur(sky,(0,0),.8)*(1-core)),0,1).astype('float32')
def runs(b,mn):
    """first start and last end of a run of at least mn true pixels, per row"""
    k=cv2.erode(b.astype('uint8'),np.ones((1,mn)),anchor=(0,0),borderValue=0); any_=k.any(1); return np.where(any_,k.argmax(1),-1),np.where(any_,k.shape[1]-1-k[:,::-1].argmax(1)+mn,-1)
def smooth(v,n=61,p=50):
    ok=v>=0
    if ok.sum()<5: return None
    r=np.arange(len(v)); v=np.interp(r,r[ok],v[ok]).astype('float32'); from scipy.ndimage import percentile_filter,gaussian_filter1d; return gaussian_filter1d(percentile_filter(v,p,n,mode='nearest'),6,mode='nearest')
xg=np.arange(W,dtype='float32')[None]
def tidy(f,a,i):
    """take out passers-by and plants that came along with the cut-out"""
    F=cv2.GaussianBlur(f,(0,0),1.5).astype('float32'); r,g,b=F[...,0],F[...,1],F[...,2]; L=F.mean(2); a=a.copy()
    grass=cv2.dilate(((g>r+6)&(g>b+14)).astype('uint8'),np.ones((9,9))).astype('float32'); a*=1-cv2.GaussianBlur(grass,(0,0),2)
    if i in (11,12,14):          # Ryan: nothing left of his jumper or neck counts
        y0,y1,y2=int(.392*H),int(.455*H),int(.655*H); x0=np.full(H,-1.)
        x0[y1:y2]=runs(((r-b)>48)&(r>85)&(a>.5),28)[0][y1:y2]
        v2=smooth(x0[y1:y2],71,22); e=int(v2[-1]) if v2 is not None else int(.33*W); moved=e>.37*W; y0=int(.383*H) if moved else y0
        x0[y0:y1]=runs(((r-b)>(14 if moved else 7))&(L>(62 if moved else 50))&(a>.5),30)[0][y0:y1]; v1=smooth(x0[y0:y1],25,30)
        for v,p,q in ((v1,y0,y1),(v2,y1,y2)):
            if v is not None: a[p:q]*=np.clip((xg-v[:,None]+3)/4,0,1)
        z=np.zeros_like(a); z[int(.63*H):int(.72*H),int((.30 if moved else .2)*W):(e-4 if moved else int(.335*W))]=1
        skin=((r-b)>36)&((r-g)>16); navy=(L<64)&(b>=r-4); X=np.arange(W)[None]
        bad=((z>0)&~skin&~navy)|(((r-g)>7)&((b-g)>(14 if moved else 5))&(X<.33*W)&(np.arange(H)[:,None]>.6*H)&(np.arange(H)[:,None]<.73*H)); q=np.zeros_like(bad); q[int(.57*H):int(.66*H)]=True; bad|=q&(X<.1*W)&(L<115); a*=1-cv2.GaussianBlur(cv2.dilate(bad.astype('uint8'),np.ones((5,5))).astype('float32'),(0,0),1.5)
        if i==14: a[int(.60*H):int(.75*H)]*=np.clip((xg-(e-10))/5,0,1)      # this shot is punched in, so hands stay out of it
        y=int(.955*H); on=a[y-8]>.5
        if on.any(): l,rr=np.where(on)[0][[0,-1]]; a[y:,l+4:rr-4]=1
        if on.any(): a[int(.88*H):y,int((.445 if moved else .37)*W):rr-14]=1
        hole=np.pad((a<.5).astype('uint8'),((1,0),(1,1)),constant_values=1); n,lb,st,_=cv2.connectedComponentsWithStats(hole,connectivity=4); inn=(hole>0)&(lb!=lb[0,0]); inn=inn[1:,1:-1]; inn[:int(.70*H)]=False; a[cv2.dilate(inn.astype('uint8'),np.ones((9,9)))>0]=1
    else:                        # him: nothing right of his pink sleeve counts
        y0=int(.635*H) if i==13 else int(.70*H); xr=np.full(H,-1.); xr[y0:]=runs(((r-g)>16)&((b-g)>3)&(a>.4),18)[1][y0:]; v=smooth(xr[y0:],161,30)
        if v is not None: a[y0:]*=np.clip((v[:,None]+5-xg)/4,0,1)
    if i in (11,12,14):          # close small bites in the face and chin outline
        p,q=int(.24*H),int(.44*H); c=cv2.morphologyEx((a[p-60:q+60]>.5).astype('uint8'),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))[60:-60].astype('float32')
        warm=((r-b)[p:q]>10)&(L[p:q]>45); a[p:q]=np.maximum(a[p:q],cv2.GaussianBlur(c*warm,(0,0),1.5))
    n,l,st,_=cv2.connectedComponentsWithStats((a>.35).astype('uint8'))
    if n>2:
        for q in range(1,n):
            if st[q,4]<9000: a[l==q]*=0
    return a
def comp(f,a,T,punch=None):
    f=f.astype('float32'); k=(a>.96).astype('float32'); k=cv2.erode(k,np.ones((5,5)))     # edge pixels take their colour from just inside him, so no sky halo
    n=cv2.GaussianBlur(f*k[...,None],(0,0),9); w=cv2.GaussianBlur(k,(0,0),9)[...,None]; ins=n/np.maximum(w,1e-3); q=np.clip((1-a)*1.6,0,1)[...,None]*(w>.02)
    fg=f*(1-q)+np.minimum(ins,f+12)*q
    if punch:                    # tighter on head and shoulders
        z,cx,cy=punch; M=np.float32([[z,0,W/2-z*cx*W],[0,z,H/2-z*cy*H]]); fg=cv2.warpAffine(fg.astype('float32'),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=np.clip(cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),0,1)
    A=a[...,None]; return (fg*A+flag(T)*(1-A)).clip(0,255).astype('uint8')
if __name__=='__main__':
    import build4 as b
    c=cv2.VideoCapture(b.SRC); R=[]
    for i in range(9,14):
        a,e,s,sp,z,x,y,bw=b.segs[i]
        for q in (.1,.85):
            c.set(cv2.CAP_PROP_POS_MSEC,(s+(e-a)*q)*1000); f=crop(c.read()[1][...,::-1],z,x,y); al=tidy(f,alpha(f,mask(f),i+2),i+2); g=comp(f,al,s); R.append(cv2.resize(g,(432,768),interpolation=cv2.INTER_AREA)[...,::-1])
    cv2.imwrite('/dev/shm/gc/f.jpg',np.vstack([np.hstack(R[:5]),np.hstack(R[5:])]))

# ===== hero.py =====
"""hero look: him in black and white, the flag in full colour behind"""
import build4 as b
from look import *
import flag as fg
def bw(f,k=1.0):
    f=f.astype('float32'); L=(.42*f[...,0]+.42*f[...,1]+.16*f[...,2]).clip(0,255).astype('uint8'); L=(.55*L+.45*clahe.apply(L))/255.
    x=np.clip((L-.06)/.80,0,1)**1.3; return x*x*(3-2*x)*.8+x*.2
def solid(a): return np.clip((a-.35)/.55,0,1)
def hero(f,a,T,cy,epic=None):
    a=solid(a).astype('float32'); g=bw(f).astype('float32'); k=cv2.erode((a>.96).astype('float32'),np.ones((5,5))); n=cv2.GaussianBlur(g*k,(0,0),9); w=cv2.GaussianBlur(k,(0,0),9); ins=n/np.maximum(w,1e-3); q=np.clip((1-a)*1.6,0,1)*(w>.02); g=g*(1-q)+np.minimum(ins,g+.05)*q
    F=fg.flag(T).astype('float32')/255 if epic is None else epic; sh=cv2.GaussianBlur(a,(0,0),38)[...,None]; F=F*(1-.45*sh) if epic is None else np.clip(F+.20*sh*(1-F),0,1)          # soft shadow so he sits off the flag
    v=np.clip(1.12-.5*(((xx-540)/760.)**2+((yy-cy)/520.)**2),.35,1)[...,None]
    o=(g[...,None]*a[...,None]*1.04+F*(1-a[...,None]))*v; o+=rng.normal(0,.014,o.shape[:2])[...,None]; return (np.clip(o,0,1)*255).astype('uint8')

# ===== strips.py =====
"""renders each hero shot once as 1080x608 widescreen strips (black and white him, colour flag). Speed ramps: fast on the cut, then slow."""
import sys,os; from hero import *
FPS=30; B=.3889
# name: source in, beats, fast, slow, zoom, cx, cy, clean-up id, strip centre
SH={'salute':(28.30,4,1.5,.35,1.0,.5,.5,4,745),'eye':(125.35,2,1.6,.45,1.0,.5,.5,5,1120),'profile':(235.62,2,1.6,.45,1.75,.34,.33,8,965),
 'stare':(121.95,3,1.5,.3,1.0,.5,.5,9,960),'collar':(85.85,2,1.6,.5,2.6,.2,.3,6,520),'look':(70.55,2,1.6,.5,2.9,.25,.25,18,850),
 'mouth':(175.6,2,1.5,.5,1.15,.5,.5,20,930),'laugh':(193.55,2,1.4,.5,2.9,.2,.24,31,900),'talk':(200.0,2,1.5,.5,2.6,.27,.25,33,900),
 'down':(228.1,2,1.4,.5,1.6,.28,.32,37,850),'brow':(126.1,2,1.4,.4,1.0,.5,.5,19,1040),'last':(127.62,7,.9,.12,1.0,.5,.5,22,1235),'chin':(161.1,2,1.4,.5,1.1,.45,.5,35,1000)}
BG={'salute':(47947,.97,1.),'stare':(50951,14,.8),'profile':(4396,5,1.),'look':(50951,1,.8),'collar':(1962,6,.8),'mouth':(4396,11,1.),'talk':(1962,8.6,.8),'laugh':(50951,9,.8)}
FL={'down','chin','laugh','profile','salute','stare','last'}
def back(n,N):
    i,t,sp=BG[n]; import subprocess; m=int(N*sp)+3
    o=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f'/dev/shm/bg/{i}.mp4','-frames:v',str(m),'-vf','fps=30,'+('scale=1700:956:flags=lanczos,crop=1080:608:620:230' if n=='salute' else 'scale=1080:608:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:608'),'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    F=np.frombuffer(o,'u1').reshape(-1,608,1080).astype('float32')/255; lo,hi=np.percentile(F[::4,::8,::8],(1,99.5)); F=np.clip((F-lo)/max(hi-lo,.15),0,1)
    return [np.clip(.05+.80*F[min(int(q*sp),len(F)-1)]**.9,0,1) for q in range(N)]
def run(n):
    s,bt,fa,sl,z,x,y,i,cy=SH[n]; N=int(round(bt*B*FPS)); os.makedirs(f'S/{n}',exist_ok=True); os.makedirs(f'S/{n}_e',exist_ok=True); BK=back(n,N) if n in BG else None; k=np.arange(N); v=sl+(fa-sl)*np.exp(-k/3.2); p=np.concatenate([[0],np.cumsum(v)[:-1]]); need=int(p[-1])+3
    c=cv2.VideoCapture(b.SRC); c.set(cv2.CAP_PROP_POS_FRAMES,int(round(s*FPS))); C=[b.crop(c.read()[1][...,::-1],z,x,y) for _ in range(need)]; M=[b.key(f,mask(f),i) for f in C]
    if n=="salute":
        U=int(np.clip(cy-304,0,1312))
        for q,m in enumerate(M):
            if q>=7:                                       # his hand only half arrives in this window: follow the hairline instead of it
                e=np.interp(np.arange(1920)-U,(0,215,265,315,350,400,608),(300,303,312,330,345,356,364)); m*=np.clip((np.arange(1080)[None]-e[:,None])/9,0,1).astype(m.dtype) if m.dtype.kind=='f' else 1
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gy,gx=np.mgrid[0:1920,0:1080].astype('float32'); fl={}; u=int(np.clip(cy-304,0,1312)); T0=s%7
    W=lambda im,fw,s: cv2.remap(im,gx-fw[...,0]*s,gy-fw[...,1]*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    for q in range(int(os.environ.get("A",0)),min(N,int(os.environ.get("Z",N)))):
        j=int(p[q]); w=float(p[q]-j)
        if w<.03: f,m=C[j],M[j]
        else:
            if j not in fl:
                g=[cv2.cvtColor(cv2.resize(C[r],(540,960)),cv2.COLOR_RGB2GRAY) for r in (j,j+1)]; fl[j]=[cv2.resize(dis.calc(g[r],g[1-r],None),(1080,1920))*2 for r in (0,1)]
            ab,ba=fl[j]; w=float(w); f=(W(C[j],ab,w)*(1-w)+W(C[j+1],ba,1-w)*w).astype('uint8'); m=W(M[j],ab,w)*(1-w)+W(M[j+1],ba,1-w)*w
        
        for d,on in (('',n in FL),('_e',n not in FL or n in BG)):
            if not on: continue
            ep=None
            if d: ep=np.zeros((1920,1080),'float32'); ep[u:u+608]=BK[q] if BK else .1; ep=np.repeat(ep[...,None],3,2)
            h=hero(f,m,T0+q/FPS*1.5,cy,ep)[u:u+608]; cv2.imwrite(f'S/{n}{d}/{q:03d}.png',h[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
    print(n,N,flush=True)
if __name__=='__main__':
    cv2.setNumThreads(1)
    for n in sys.argv[1:]: run(n)

# ===== plan.py =====
"""Giga Chad v6: eye hook, two drops, flag only when the music comes back in. Song drop at 8.61 s in the recording."""
B=.3889; FPS=30
# talk: (source in, seconds, zoom, cx, cy, sound in or None = same as picture)
HOOK=[(125.45,.72,1.75,.60,.52,'cont'),(99.32,1.05,1.35,.60,.36,None),(121.98,1.13,1.0,.5,.5,101.42),(55.84,.42,2.0,.24,.17,None),(56.76,.68,1.75,.62,.17,None),(57.44,.50,2.25,.24,.16,None)]
BEATS=[('salute_e',2),('eye_e',1),('profile_e',2),('look_e',1),('collar_e',1),('mouth_e',.5),('talk_e',.5),('brow_e',.5),('laugh_e+8',.5),('stare_e',3)]
BEATS2=[('STACK',4),('last+20',2)]
FLAG=[(64.467,2*B,2.25,.24,.16,15)]                    # same stare carries on: the street turns into the flag on the drop
STACK=[('down',0),('chin',1),('laugh',2)]            # widescreen strips landing one per beat, then all three swap on beat 4
STACK2=['profile','salute','stare']
END=[(58.84,.41,1.75,.62,.17,11),(59.88,.44,1.75,.62,.17,12),(60.66,1.27,2.0,.24,.17,13),(62.92,1.54,2.25,.24,.16,15)]
DROP=sum(h[1] for h in HOOK); BACK=DROP+sum(q for _,q in BEATS)*B; DROP2=BACK+sum(e[1] for e in END); D3=DROP2+2*B; STOP=D3+sum(q for _,q in BEATS2)*B
if __name__=='__main__': print('drop %.2f back %.2f drop2 %.2f end %.2f'%(DROP,BACK,DROP2,STOP))

# ===== mk.py =====
import sys,os; import build4 as b; from plan import *; import cv2,numpy as np
W,H=1080,1920; OC=880; rd=lambda t:int(round(t*FPS)); os.makedirs('F',exist_ok=True)
def tx(l,s,y): return b.text(l,s,y)
# captions: start, end, picture
o=[0]; [o.append(o[-1]+q[1]) for q in HOOK]; e=[BACK]; [e.append(e[-1]+q[1]) for q in END]
TX=[(0,o[2],tx(['All I asked was','*his eye colour*'],98,1180)),(.02,o[2],tx(['"Mate, oh my days"'],74,1450)),(o[2],o[3],tx(['"That is *crazy*"'],98,1240)),
 (o[3],o[5]+.27,tx(["Guess *where he's from*"],84,1150)),(o[3]+.02,o[4],tx(['Mixed'],84,1330)),(o[4],o[5]+.05,tx(['Mixed with?'],84,1330)),(o[5]+.27,DROP,tx(['*CHAD*'],190,1300)),
 (e[0],e[1],tx(['*Chad?*'],100,1280)),(e[1],e[2],tx(["What's *that?*"],100,1280)),(e[2],e[3],tx(["It's in the *middle of Africa*"],72,1300)),(e[3],e[3]+.62,tx(['"Oh, *Chad*"'],84,1300)),(e[3]+.86,e[4],tx(['*Yes. Chad.*'],110,1280))]
def caps(f,T):
    for a,z,im in TX:
        if a-.017<=T<z-.017: al=im[...,3:]/255.; f=(f*(1-al)+im[...,:3]*al).astype('uint8')
    return f
def save(n,f): cv2.imwrite(f'F/{n:04d}.jpg',np.ascontiguousarray(f[...,::-1]),[cv2.IMWRITE_JPEG_QUALITY,96])
def slowmo(C,v):
    d=cv2.DISOpticalFlow_create(2); gy,gx=np.mgrid[0:H,0:W].astype('float32'); g=[cv2.cvtColor(cv2.resize(np.ascontiguousarray(c),(W//2,H//2)),cv2.COLOR_RGB2GRAY) for c in C[:int(len(C)*v)+3]]; fl={}; R=[]
    wp=lambda im,f,k: cv2.remap(np.ascontiguousarray(im),gx-f[...,0]*float(k),gy-f[...,1]*float(k),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('float32')
    for i in range(len(C)):
        p=i*v; j=int(p); q=p-j
        if q<.04: R.append(C[j]); continue
        if j not in fl: fl[j]=[cv2.resize(d.calc(g[a],g[b_],None),(W,H))*2 for a,b_ in ((j,j+1),(j+1,j))]
        R.append((wp(C[j],fl[j][0],q)*(1-q)+wp(C[j+1],fl[j][1],1-q)*q).clip(0,255).astype('uint8'))
    return R
def talk(L,t0,end):
    c=cv2.VideoCapture(b.SRC); t=t0
    for q in L:
        n0,n1=rd(t),rd(t+q[1]); c.set(cv2.CAP_PROP_POS_FRAMES,int(round(q[0]*FPS))); C=[b.crop(c.read()[1][...,::-1],*q[2:5]) for _ in range(n1-n0)]
        if end:
            C=slowmo(C,.4)
            import flag as fg; i=q[5]; A=[fg.tidy(f,fg.alpha(f,b.mask(f),i),i) for f in C]
            if i in (13,15): C=[np.clip((f.astype('float32')-30)*1.12,0,255).astype('uint8') for f in C]      # takes the haze off his hair
            if i==15:
                for a in A: a[:int(.36*H),int(.735*W):]=0
        for k,f in enumerate(C):
            if end:
                al=A[k] if i>=14 else .5*A[k]+.25*A[max(k-1,0)]+.25*A[min(k+1,len(C)-1)]; f=fg.comp(f,al,(n0+k)/FPS,(1.6,.55,.37) if i==14 else None); w=[.85,.45,.2,.07][k] if k<4 else 0; f=(f*(1-w)+255*w).astype('uint8')
            save(n0+k,caps(f,(n0+k)/FPS))
        t+=q[1]
def st(n,k):
    n,_,a=n.partition('+'); k+=int(a or 0)
    s=cv2.imread(f'S/{n}/{min(k,len(os.listdir("S/"+n))-1):03d}.png')[...,::-1]
    return cv2.resize(s[60:548,212:],(W,608),interpolation=cv2.INTER_LANCZOS4)[:, :] if n in('eye_e','brow_e') else s
def edit(BEATS=BEATS,t=DROP):
    D0=t
    for nm,bt in BEATS:
        n0,n1=rd(t),rd(t+bt*B)
        for n in range(n0,n1):
            k=n-n0; f=np.zeros((H,W,3),'uint8')
            if nm!='STACK':
                s=st(nm,k)
                if n0==rd(D0) and k<4:                         # the bars slam shut on the drop, white hit
                    h=[1500,980,720,630][k]; s=cv2.resize(s,(int(W*h/608),h),interpolation=cv2.INTER_CUBIC); x=(s.shape[1]-W)//2; s=s[:,x:x+W]; w=[.85,.45,.2,.07][k]; s=(s*(1-w)+255*w).astype('uint8')
                    y=max(OC-h//2,0); f[y:y+h]=s[:H-y]
                else: f[OC-304:OC+304]=s
            else:
                bk=k/(B*FPS)
                for r in range(3):
                    if bk<3:
                        nm2,at=STACK[r]
                        if bk<at: continue
                        q=int(k-round(at*B*FPS)); s=st(nm2,q)
                    else: q=int(k-round(3*B*FPS)); s=st(STACK2[r],q)
                    w=[.6,.25,.08][q] if 0<=q<3 else 0
                    if r==0 and q<4 and bk<1: w=[.85,.45,.2,.07][q]
                    if w: s=(s*(1-w)+255*w).astype('uint8')
                    y=48+r*612; f[y:y+608]=s
            save(n,f)
        t+=bt*B
for a in sys.argv[1:]:
    {'hook':lambda:talk(HOOK,0,0),'edit':edit,'edit2':lambda:edit(BEATS2,D3),'end1':lambda:talk(END,BACK,0),'end2':lambda:talk(FLAG,DROP2,1)}[a]()

# ===== aud5.py =====
import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfiltfilt,sosfilt
from plan import *
sr=48000; P='/tmp/claude-0/s/309832187677/scratchpad/'
subprocess.run(f'ffmpeg -v error -y -i {P}eyesrc/e6.mp4 -t 110 -ar {sr} -ac 2 v.wav',shell=True)
v,_=sf.read('v.wav'); h,_=sf.read('/dev/shm/ref/a1.wav'); n=int(STOP*sr); t=np.arange(n)/sr; vo=np.zeros((n,2)); fd=int(.012*sr)
def put(s,l,o,db=-18):
    a=v[int(s*sr):int(s*sr)+int(l*sr)].copy(); r=np.linspace(0,1,fd)[:,None]; e=a.mean(1); w=np.abs(e)>np.abs(e).max()*.12; g=10**(db/20)/np.sqrt((e[w]**2).mean()); a=np.tanh(a*min(g,14))
    a[:fd]*=r; a[-fd:]*=r[::-1]; i=int(o*sr); a=a[:n-i]; vo[i:i+len(a)]+=a
o=0
put(98.60,1.77,0,-15); o=1.77                                    # his reaction runs over the eye, then his face, in sync
put(101.42,.86,o+.04,-13); o+=1.13
for q in HOOK[3:]: put(q[0],q[1],o,{57.44:-11}.get(q[0],-14)); o+=q[1]
o=BACK
for q in END: put(q[0],q[1],o,-16); o+=q[1]       # stops before the next word starts
vo=sosfilt(butter(4,110,'hp',fs=sr,output='sos'),vo,axis=0); vo=np.clip(vo,-.95,.95); sf.write('voice5.wav',vo,sr)
T0=8.61; i=int(round((T0-DROP)*sr)); m=np.zeros((n,2)); q=h[max(i,0):][:n]; m[:len(q)]=q
k2=int(round(DROP2*sr)); w=h[int(T0*sr):int(T0*sr)+n-k2]; m2=np.zeros((n,2)); m2[k2:k2+len(w)]=w
def ramp(p): return np.interp(t,[a for a,_ in p],[b for _,b in p])[:,None]
lo=sosfiltfilt(butter(3,280,'lp',fs=sr,output='sos'),m,axis=0)      # after the edit the beat goes on behind a wall, never drops again
o1=2.90; S=1.77                                                              # nothing under his reaction, the build comes in with the eye
g=ramp([(0,0),(S-.05,0),(S+.2,.2),(o1,.22),(o1+.3,.4),(DROP-.42,.5),(DROP-.33,.05),(DROP-.03,.05),(DROP-.015,1),(BACK-.015,1),(BACK+.01,0),(STOP,0)])
gl=ramp([(0,0),(BACK+.75,0),(BACK+1.1,0),(DROP2-.30,0),(DROP2-.22,0),(STOP,0)])
g2=ramp([(0,0),(DROP2-.015,0),(DROP2,1),(STOP-.3,1),(STOP,0)])
k=(t>=DROP)&(t<BACK); m0=10**(-12/20)/np.sqrt((m[k]**2).mean()); x=vo+(m*g+lo*gl+m2*g2)*m0; print('peak',np.abs(x).max(),'raw drop at',T0,'i',i/sr)
sf.write('mix5.wav',x*.5,sr)
subprocess.run('ffmpeg -v error -y -i mix5.wav -af "loudnorm=I=-14.5:TP=-1.2:LRA=11" -ar 48000 mix5_n.wav',shell=True)

