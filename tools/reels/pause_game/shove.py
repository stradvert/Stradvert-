# Pause game on the shove clip, own sound only. python3 pg2.py out.mp4   or   python3 pg2.py out.jpg
import sys,cv2,numpy as np,subprocess,glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
P='/tmp/claude-0/s/309832187677/scratchpad/'; W,H,F=1080,1920,30; S0=17.4; A,T,Z=12,58,77
v=np.load('push.npy',mmap_mode='r')
G=[(585,566),(625,552),(662,560),(704,571),(744,592),(780,632),(802,676),(826,720),(858,772),(892,828),(930,884),(964,932),(982,988),(998,1044),(1016,1100),(1022,1168),(1027,1248),(1018,1318),(1004,1352),(992,1384),(962,1432),(946,1488),(950,1530),(1000,1552),(1100,1606),(1100,1735),(1048,1682),(1000,1640),(944,1606),(926,1622),(924,1680),(946,1736),(984,1808),(1016,1888),(1022,1960),(925,1960),(876,1856),(848,1792),(824,1744),(792,1680),(787,1616),(795,1536),(803,1472),(807,1408),(805,1330),(815,1290),(800,1230),(785,1168),(762,1135),(708,1106),(699,1062),(720,1012),(736,964),(740,932),(712,896),(756,866),(772,836),(764,812),(728,768),(690,712),(640,648),(604,622),(578,596)]
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(G)],1); m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),7)>.46).astype(np.uint8)
c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); a=np.zeros((H*2,W*2),np.uint8); cv2.drawContours(a,[x*2 for x in c],-1,255,26); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
sh=cv2.GaussianBlur(a[...,0],(0,0),5)[...,None]*.45
# hide the named email on the shop sign, tracked with the sign
o=cv2.SIFT_create(2500); g=lambda i:cv2.resize(cv2.cvtColor(np.array(v[i]),cv2.COLOR_RGB2GRAY),(540,960)); K,D=o.detectAndCompute(g(T),None); BX=np.float32([[128,1262],[530,1262],[530,1326],[128,1326]])
def box(i):
    k,d=o.detectAndCompute(g(i),None); mm=[x for x,y in cv2.BFMatcher().knnMatch(D,d,k=2) if x.distance<.7*y.distance]
    h,_=cv2.findHomography(np.float32([K[x.queryIdx].pt for x in mm])*2,np.float32([k[x.trainIdx].pt for x in mm])*2,cv2.RANSAC,4); return cv2.perspectiveTransform(BX[None],h)[0]
with ThreadPoolExecutor(4) as e: BB=dict(zip(range(A,Z),e.map(box,range(A,Z))))
B=glob.glob('/usr/share/fonts/opentype/inter/InterDisplay-Bold*')[0]
def layer(rows):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for cy,s,parts,st in rows:
        ft=ImageFont.truetype(B,s); w=sum(d.textlength(t,font=ft) for t,_ in parts); x=(W-w)/2
        for t,col in parts: d.text((x,cy),t,font=ft,fill=col,anchor='lm',stroke_width=st,stroke_fill=(0,0,0,255)); x+=d.textlength(t,font=ft)
    q=np.asarray(im,np.float32); return q[...,:3],q[...,3:]/255
w,y=(255,255,255,255),(255,221,0,255)
TOP=layer([(215,84,[("Bet you can't ",w),('pause',y)],7),(307,84,[('at the right time',w)],7)])
WIN=layer([(225,140,[('YOU DID IT!',y)],10),(345,68,[('Run a brand? DM me',w)],7),(423,68,[('this for a free ad idea',w)],7)])
MS={k:layer([(215,116,[('SO CLOSE',w)],9),(318,76,[(f'{k} frame{"s" if k>1 else ""} off',y)],7)]) for k in (1,2,3)}
LUT=(255*(np.arange(256)/255)**.86).clip(0,255).astype(np.uint8)
def comp(i):
    f=np.array(v[i]); b=cv2.GaussianBlur(f,(0,0),16); q=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(q,BB[i].astype(np.int32),1)
    hs=cv2.cvtColor(f,cv2.COLOR_RGB2HSV); teal=((hs[...,0]>70)&(hs[...,0]<112)&(hs[...,1]>45)&(hs[...,2]>45)).astype(np.uint8); teal=cv2.erode(cv2.dilate(teal,np.ones((25,25))),np.ones((13,13)))
    al=cv2.GaussianBlur((q*teal).astype(np.float32),(0,0),4)[...,None]; r=f*(1-al)+b*al
    r=LUT[r.clip(0,255).astype(np.uint8)].astype(np.float32); r=r*(1-sh); r=r*(1-a)+np.array([235,20,30],np.float32)*a
    k=T-i if i<T else max(0,i-T-1); L=WIN if k==0 else MS[k] if k<=3 else TOP
    return (r*(1-L[1])+L[0]*L[1]).clip(0,255).astype(np.uint8)
if sys.argv[1].endswith('.jpg'): Image.fromarray(np.hstack([cv2.resize(comp(i),(400,711),interpolation=cv2.INTER_AREA) for i in (A,45,T-2,T,Z-1)])).save(sys.argv[1]); sys.exit()
with ThreadPoolExecutor(4) as e: L=[x.tobytes() for x in e.map(comp,range(A,Z))]
n=2*len(L); d=len(L)/F
r=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',f'{S0+A/F:.4f}','-t',f'{d:.4f}','-i','raw/d27/push.mov','-filter_complex',f'[1:a]aresample=48000,afade=t=in:d=0.02,afade=t=out:st={d-.02:.3f}:d=0.02,asplit[p][q];[p][q]concat=n=2:v=0:a=1,highpass=f=70,volume=6dB,alimiter=limit=0.8:level=false,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a];[0:v]scale=out_color_matrix=bt709:out_range=tv[v]','-map','[v]','-map','[a]','-c:v','libx264','-preset','slow','-crf','14','-g','1','-maxrate','60M','-bufsize','60M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',f'{n/F:.3f}','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
for x in L+L: r.stdin.write(x)
r.stdin.close(); assert r.wait()==0; print(n,n/F)
