# "Bet you can't pause this": person walks into a fixed outline. python3 pg.py out.mp4 [prev.jpg]
import sys; sys.path.insert(0,'stub')
import cv2,numpy as np,subprocess
from seg import mask
from PIL import Image,ImageDraw,ImageFont
P='/tmp/claude-0/s/309832187677/scratchpad/'; W,H,F=1080,1920,30
v=np.load('walk.npy',mmap_mode='r'); M=np.load('walkM.npy'); A,T,Z=14,40,69
Q=np.array([[1.05,0,-.05*560],[0,1.05,-6]])           # small crop hides the stabiliser edges
def fr(i):
    m=Q@np.vstack([M[i],[0,0,1]]); return cv2.warpAffine(np.array(v[i]),m,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
f=cv2.warpAffine(np.array(v[T]),M[T],(W,H)); m=(mask(f)>.5).astype(np.uint8)
cv2.ellipse(m,(310,783),(41,48),-8,0,360,1,-1); cv2.line(m,(318,815),(352,905),1,34)
n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+st[1:,4].argmax()).astype(np.float32)
m=cv2.warpAffine(m,Q,(W,H)); m=(cv2.GaussianBlur(m,(0,0),7)>.42).astype(np.uint8)
c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); a=np.zeros((H*2,W*2),np.uint8); cv2.drawContours(a,[x*2 for x in c],-1,255,26); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
sh=cv2.GaussianBlur(a[...,0],(0,0),5)[...,None]*.45
B='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
import glob
B=(glob.glob('/usr/share/fonts/opentype/inter/InterDisplay-Bold*')or[B])[0]
def layer(rows):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for cy,s,parts,st in rows:
        ft=ImageFont.truetype(B,s); w=sum(d.textlength(t,font=ft) for t,_ in parts); x=(W-w)/2
        for t,col in parts: d.text((x,cy),t,font=ft,fill=col,anchor='lm',stroke_width=st,stroke_fill=(0,0,0,255)); x+=d.textlength(t,font=ft)
    q=np.asarray(im,np.float32); return q[...,:3],q[...,3:]/255
w,y=(255,255,255,255),(255,221,0,255)
TOP=layer([(160,82,[("Bet you can't ",w),('pause',y)],7),(248,82,[('at the right time',w)],7)])
WIN=layer([(1180,128,[('YOU DID IT!',y)],10),(1300,66,[('Run a brand? DM me',w)],7),(1376,66,[('this for a free ad idea',w)],7)])
def miss(k): return layer([(1200,104,[('SO CLOSE',w)],9),(1300,70,[(f'{k} frame{"s" if k>1 else ""} off',y)],7)])
MS={k:miss(k) for k in (1,2,3)}
def comp(i):
    g=fr(i).astype(np.float32); g=g*(1-sh); g=g*(1-a)+np.array([235,20,30],np.float32)*a
    L=[TOP]; k=T-i if i<T else max(0,i-T-1)
    if k==0: L.append(WIN)
    elif k<=3: L.append(MS[k])
    for q,al in L: g=g*(1-al)+q*al
    return g.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[-1].endswith('.jpg'): Image.fromarray(np.hstack([cv2.resize(comp(i),(400,711),interpolation=cv2.INTER_AREA) for i in (A,24,T-2,T,Z-1)])).save(sys.argv[2]); sys.exit()

import librosa
mu,ms=sys.argv[2:4] if len(sys.argv)>3 else ('403',18); ms=float(ms); n=2*(Z-A); d=n/F
y,_=librosa.load(P+f'mxk/{mu}.mp3',sr=22050,offset=ms,duration=6); on=librosa.onset.onset_strength(y=y,sr=22050); _,b=librosa.beat.beat_track(onset_envelope=on,sr=22050,units='frames'); b=[x for x in b if x*512/22050<2]
q=ms+(librosa.frames_to_time(max(b,key=lambda x:on[x]),sr=22050)-.02 if b else 0)
r=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',f'{q:.3f}','-t',f'{d:.3f}','-i',P+f'mxk/{mu}.mp3','-map','0:v','-map','1:a','-af','loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000','-c:v','libx264','-preset','slow','-crf','14','-g','1','-maxrate','60M','-bufsize','60M','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',f'{d:.3f}','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
L=[comp(i).tobytes() for i in range(A,Z)]
for x in L+L: r.stdin.write(x)
r.stdin.close(); assert r.wait()==0; print(n,round(d,2),round(q,2))
