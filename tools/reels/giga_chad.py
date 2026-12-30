"""Giga Chad drop, widescreen plus Chad flag version (current). Part 1: mask and grade (look.py). Part 2: cut list and picture (build4.py). Part 3: green screen style flag for the second chat (flag.py). Part 4: sound (aud4.py).
On the drop the picture shuts to a 16:9 strip on black: black and white, slow motion, no text. Faces are only graded or cut out, never altered.
154 BPM song from the reference Ryan sent (kept out of git). Run each segment group as its own process."""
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
import sys; sys.path.insert(0,'/dev/shm/gc')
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

# ===== aud4.py =====
import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
sr=48000; G='/dev/shm/gc/'; P='/tmp/claude-0/s/309832187677/scratchpad/'
subprocess.run(f'ffmpeg -v error -y -i {P}eyesrc/e6.mp4 -t 70 -ar {sr} -ac 2 {G}v.wav; cp /dev/shm/ref/a1.wav {G}h.wav',shell=True)
v,_=sf.read(G+'v.wav'); h,_=sf.read(G+'h.wav'); B=.3889; DR1=2.7273; BK=DR1+16*B; DR2=BK+4.0909; END=DR2+20*B; n=int(END*sr); t=np.arange(n)/sr
import sys; sys.argv=['x']; sys.path.insert(0,G)
D1=[(55.36,.48),(55.84,.90),(56.74,.72),(57.46,.6273)]; D2=[(58.84,.41),(59.80,.58),(60.66,1.48),(62.88,.70),(63.74,.9209)]
vo=np.zeros((n,2)); fd=int(.012*sr)
for D,o in ((D1,0),(D2,BK)):
    for s,l in D:
        a=v[int(s*sr):int(s*sr)+int(l*sr)].copy(); r=np.linspace(0,1,fd)[:,None]; g=10**(-19/20)/np.sqrt((a.mean(1)**2).mean()); a=np.tanh(a*g*1.2)/1.2; a[:fd]*=r; a[-fd:]*=r[::-1]; i=int(o*sr); a=a[:n-i]; vo[i:i+len(a)]+=a; o+=l
vo=sosfilt(butter(4,110,'hp',fs=sr,output='sos'),vo,axis=0)
act=np.abs(vo).max(1); lv=np.sqrt((vo[act>.05]**2).mean()); vo=np.clip(vo,-.95,.95)
sf.write(G+'voice4.wav',vo,sr)
T0=8.61                                             # the drop in the recording
def at(o): i=int(round(o*sr)); z=np.zeros((n,2)); p=max(-i,0); q=h[max(i,0):][:n-p]; z[p:p+len(q)]=q; return z
m1=at(T0-DR1); m2=at(T0-DR2); lo=sosfiltfilt(butter(3,350,'lp',fs=sr,output='sos'),m1,axis=0)
def ramp(pts): return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])[:,None]
S2=DR2-(T0-5.06)                                    # the quiet build comes round again under the second chat
g1=ramp([(0,.3),(1.4,.3),(DR1-.3,.42),(DR1-.03,1),(BK-.02,1),(BK+.04,0),(END,0)]); gl=ramp([(0,0),(BK-.02,0),(BK+.04,.2),(S2,.16),(S2+.5,0),(END,0)])
g2=ramp([(0,0),(S2,0),(S2+.3,.26),(S2+1.2,.28),(DR2-.3,.42),(DR2-.03,1),(END-.6,1),(END,0)])
k=(t>=DR1)&(t<BK); m0=10**(-13/20)/np.sqrt((m1[k]**2).mean()); mu=(m1*g1+lo*gl+m2*g2)*m0
x=vo+mu; pk=np.abs(x).max(); 
sf.write(G+'mix4.wav',x*.5,sr); print('peak',pk)
