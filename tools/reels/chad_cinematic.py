import subprocess,sys,os,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1)
src=open('chad_creatives.py').read(); exec(src[:src.index("G,T,Q=")])   # paths
A.update(frw=R+'la_IMG5899_JRq.mp4',lax=R+'la_IMG5897_4bI.mp4',wng=R+'la_IMG5893_fDn.mp4',hol=R+'la_IMG6055_QS0.mp4',sun=R+'la_IMG6053_SpS.mp4',plm=R+'la_IMG6018_KN8.mp4',bev=R+'la_IMG6168_apo.mp4',sgp=R+'x_broll.mp4',osm=R+'big_osmo.mp4',ist=R+'x_morebroll.mp4')
W,H=1920,804; PW=634; DROP=108
G,T,Q,HH,H2=(3,3,6),(6,6),(3,3,3,3),(12,),(24,)
TRI='tri'
# shot = (clip, time, zoom, x, y, speed)
V=lambda *a:a
B=[
('all',('scr',2.64,1,.5,.36),('cam',1.6,1.5,.86,.42),('lau',3.25,1,.5,.36)),(G,('e1',2.3,1,.5,.5),('frw',2.2),('e3',3.3,1,.5,.45)),(T,('cam',26.5,1,.5,.27),('lax',6)),(G,('bh4',34,1,.5,.36),('cam',4.6,1,.5,.37),('b4',2.35,1,.5,.42)),
(TRI,('su2',154.15,1,.5,.5),('su2',154.65,1,.5,.42),('su2',155.05,1,.5,.42)),(T,('su2',85,1,.5,.36),('wng',8.7)),(G,('su2',96.8,1,.5,.27),('cam',17.2,1,.5,.37),('su2',45,1,.5,.27)),(T,('cam',6.7,1,.5,.37),('osm',236.7)),
(H2,('san',2.9,1,.5,.36,.5)),(G,('lau',3.45,1,.5,.32),('cam',1.6,1,.5,.34),('pan',414.7,1,.5,.44)),(TRI,('bh3',40.9,1,.5,.4),('bh4',33.2,1,.5,.4),('bh2',37.4,1,.5,.4)),
(HH,('hol',4.6)),(G,('h3',187.25,1,.5,.225),('hty',315.2,1,.5,.48),('shed',29.1,1,.5,.48)),(T,('jps',1042,1,.5,.5),('sun',10.2)),(G,('cam',25.6,1,.5,.27),('brd',2.6,1,.5,.4),('scr',3.3,1,.5,.35)),
(TRI,('pan',424.5,1.35,.6,.6),('pan',686.5,1.35,.6,.6),('h3',255,1.2,.5,.5)),(G,('hty',874.35,1,.5,.33),('pan',21.1,1,.5,.5),('jps',570,1,.5,.36)),(T,('plm',2.4),('hty',320.9,1,.5,.47)),(G,('pan',33.2,1,.5,.46),('alt',1.5,1,.5,.4),('pan',598.6,1,.5,.5)),
(HH,('noi',16.9,1,.5,.26)),(G,('la3',40,1,.5,.33),('hty',437,1,.5,.4),('cam',10.4,1,.5,.35)),(TRI,('e1',2.4,1,.5,.5),('b4',2.4,1,.5,.4),('e3',2.9,1,.5,.5)),(T,('h3',343.7,1,.5,.29),('sgp',.9)),
(T,('su1',340.6,1,.5,.4),('bev',4.4)),(G,('jps',641,1,.5,.39),('hty',929.8,1,.5,.4),('h3',160,1,.5,.35)),(T,('ist',178.5),('cam',28.8,1,.5,.33)),(Q,('e1',1.7,1,.5,.52),('scr',2.8,1,.5,.31),('cam',2.6,1,.5,.34),('lau',2.95,1,.5,.32)),
('flip',('la2',36.45,1.25,.45,.34),('la2',36.95,1.25,.45,.36),('la2',37.6,1.25,.42,.68)),((12,),None),
((48,),('cam',37.5,1,.5,.41))]
# colour path through the drop: night blue, violet, red, orange, gold, then teal and orange. (shadow tint, highlight tint)
P=[((-.05,.00,.09),(-.02,.03,.08)),((.02,-.04,.11),(.05,-.02,.07)),((.03,-.04,.05),(.10,-.02,.01)),((.01,-.02,.03),(.12,.03,-.07)),((-.01,.00,.03),(.11,.05,-.08)),((-.05,.015,.06),(.09,.03,-.06)),((-.06,.02,.07),(.08,.025,-.05)),((-.06,.02,.07),(.08,.025,-.05))]
S=[(0,41,('jps',197.42,1,.5,.54),W,0,P[6]),(41,26,('jps',200.14,1.25,.58,.54),W,0,P[6]),(67,31,('hty',97.56,1,.5,.40),W,0,P[4])]
f0=DROP
for b,row in enumerate(B):
    beat=(f0-DROP)//12; q=min(beat/4,7); i=int(q); u=q-i; j=min(i+1,7); pal=tuple(tuple((1-u)*a+u*c for a,c in zip(P[i][k],P[j][k])) for k in(0,1))
    if row[0]==TRI:
        for k,s in enumerate(row[1:]): S.append((f0+3*k,12-3*k,s,PW,k*(PW+9),pal))
        f0+=12
    elif row[0]=='all':
        for k,s in enumerate(row[1:]): S.append((f0,12,s,PW,k*(PW+9),pal))
        f0+=12
    elif row[0]=='flip':
        for k,s in enumerate(row[1:]): S.append((f0+12*k,36-12*k,s,PW,k*(PW+9),pal))
        f0+=36
    else:
        for n,s in zip(row[0],row[1:]):
            if s: S.append((f0,n,s,W,0,pal))
            f0+=n
N=f0
def dec(s,n,w):
    k,t,z,x,y,sp=(list(s)+[1,.5,.5,1][len(s)-2:])[:6]
    # largest w:H window inside the frame, divided by zoom, centred on x,y
    ar=w/H; cw=f"min(iw,ih*{ar})/{z}"; ch=f"min(ih,iw/{ar})/{z}"
    vf=(f"setpts=PTS/{sp}," if sp!=1 else '')+f"fps=30,crop='{cw}':'{ch}':'clip({x}*iw-ow/2,0,iw-ow)':'clip({y}*ih-oh/2,0,ih-oh)',scale={w}:{H}:flags=lanczos,unsharp=5:5:.45:3:3:0"
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(t),'-i',A[k],'-an','-frames:v',str(n),'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    a=np.frombuffer(r.stdout,np.uint8).reshape(-1,H,w,3); assert len(a)==n,(s,len(a),r.stderr[-300:]); return a
NIGHT={'frw','lax','wng','hol','sun','osm'}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.42*np.clip((((xx/W-.5)*2)**2*.75+((yy/H-.5)*2)**2*.45),0,1)**1.4)[...,None]
rng=np.random.default_rng(4); GR=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None]*.030 for _ in range(10)]
LW=np.array([.299,.587,.114],np.float32)
def grade(a,pal,k):
    f=a.astype(np.float32)/255; l0=f[0,::6,::6]@LW; lo,hi=np.percentile(l0,[1.5,98.5])
    if k in NIGHT: lo,hi=min(lo,.05),max(hi,.62)
    else: hi=max(hi,lo+.45)
    f=(f-lo)/(hi-lo)*.95; f=np.clip(f,0,1.15); med=float(np.median((f[0,::6,::6]@LW))); g=1. if k in NIGHT else float(np.clip(np.log(.40)/np.log(np.clip(med,.12,.85)),.8,1.55)); f=np.power(f,g)
    sh,hl=np.array(pal[0],np.float32),np.array(pal[1],np.float32)*(.45 if k in NIGHT else 1)
    for i in range(len(f)):
        x=f[i]; l=(x@LW)[...,None]; x=x*(1+(0 if k in NIGHT else .75)*np.exp(-l*5.5)); l=(x@LW)[...,None]; x=l+(x-l)*(1.12-.35*np.clip(l-.6,0,1)); c=np.clip(x,0,1); c=c*c*(3-2*c)*.5+c*.5              # contrast
        l=(c@LW)[...,None]; c=c+sh*(1-l)**2*1.15+hl*(l**1.1)*1.05
        sm=cv2.resize(c,(c.shape[1]//4,H//4),interpolation=cv2.INTER_AREA); hm=np.clip((sm@LW)-.68,0,1)[...,None]*sm; b=cv2.GaussianBlur(hm,(0,0),16)+.6*cv2.GaussianBlur(hm,(0,0),5); b=cv2.resize(b,(c.shape[1],H))
        c=c+b*np.array([.55,.26,.16],np.float32)                                                                                      # warm glow round bright areas
        f[i]=.018+.965*(1-np.exp(-2.3*np.clip(c,0,None)))/(1-np.exp(-2.3))*.42+.965*np.clip(c,0,1)*.58-.018*0
    return f
def label(t,e,size=120,y=0):
    EM=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109); fn=ImageFont.truetype(FD+'InterDisplay-Bold.otf',size); g=Image.new('RGBA',(136,128)); ImageDraw.Draw(g).text((0,0),e,font=EM,embedded_color=True); s=int(size*.9); g=g.crop(g.getbbox()).resize((s,s),Image.LANCZOS)
    w=fn.getlength(t); x=int((W-(w+28+s))/2); h=size+130; im=Image.new('RGBA',(W,h)); m=Image.new('L',im.size); ImageDraw.Draw(im).text((x,50),t,font=fn,fill=(255,)*4); im.alpha_composite(g,(int(x+w+28),50+int(size*.17))); ImageDraw.Draw(m).text((x,53),t,font=fn,fill=255)
    return comp(im,m,y-h//2)
def comp(im,m,y):
    b=Image.new('RGBA',im.size); b.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(min(255,v*1.2)*.75))); b.alpha_composite(im); a=np.asarray(b).astype(np.float32)/255; return y,a[...,:3]*a[...,3:],1-a[...,3:]
def sub(t):
    fn=ImageFont.truetype(FD+'InterDisplay-Bold.otf',50); im=Image.new('RGBA',(W,130)); m=Image.new('L',im.size); x=(W-fn.getlength(t))/2; ImageDraw.Draw(im).text((x,35),t,font=fn,fill=(255,)*4); ImageDraw.Draw(m).text((x,37),t,font=fn,fill=255); return comp(im,m,945)
X=[(label('Ad creatives','\u274c',104,y=575+138),0,N),(label('Chad creatives','\u2705',104,y=700+138),0,N)]
XB=[(sub('"What about if it earned you money?"'),1,41),(sub('"No, never."'),42,67),(sub('"Let\'s try it."'),68,98)]
def shot(s,last=False):
    f,n,c,w,x,pal=s; m=min(n,12) if c[0]=='la2' else n; a=dec(c,m,w); a=np.concatenate([a,np.repeat(a[-1:],n-m,0)]) if n>m else a; a=a[-1:] if last else a; return grade(a,pal,c[0])
def finish(fr,g):
    fr=fr*VG
    fr=fr+GR[g%10]*(.55+.45*(1-fr.mean(2,keepdims=True)))
    if g==DROP: fr=fr*.35+.65
    out=np.zeros((1080,W,3),np.float32); out[138:138+H]=fr
    for (y,c,i),a,b in X+XB:
        if a<=g<b: out[y:y+len(c)]=out[y:y+len(c)]*i+c
    return (np.clip(out,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex:
        if sys.argv[1]=='sheet':
            U=[];i=0
            while i<len(S):
                k=3 if S[i][3]==PW else 1; U.append(S[i:i+k]); i+=k
            def one(u):
                cv=np.zeros((H,W,3),np.float32)
                for s in u: cv[:,s[4]:s[4]+s[3]]=shot(s,True)[0]
                return Image.fromarray(finish(cv,u[0][0]+u[0][1]-1)).resize((480,270),Image.LANCZOS)
            c=5; O=Image.new('RGB',(c*484,((len(U)+c-1)//c)*274))
            for i,im in enumerate(ex.map(one,U)): O.paste(im,(i%c*484,i//c*274))
            O.save(sys.argv[2],quality=90); print(len(U),len(S),N,N/30)
        else:
            a0,a1=int(sys.argv[3]),int(sys.argv[4]); buf={}; fu={}
            e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','15','-maxrate','30M','-bufsize','45M','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',sys.argv[2]],stdin=subprocess.PIPE)
            todo=[s for s in S if s[0]<a1 and s[0]+s[1]>a0]; p=0
            for g in range(a0,a1):
                while p<len(todo) and todo[p][0]<=g+12 and len(fu)<4: fu[p]=ex.submit(shot,todo[p]); p+=1
                cv=np.zeros((H,W,3),np.float32)
                for i,s in enumerate(todo):
                    if s[0]<=g<s[0]+s[1]:
                        if i not in buf:
                            while p<=i: fu[p]=ex.submit(shot,todo[p]); p+=1
                            buf[i]=fu.pop(i).result()
                        cv[:,s[4]:s[4]+s[3]]=buf[i][g-s[0]]
                for i in [i for i in buf if todo[i][0]+todo[i][1]<=g+1]: del buf[i]
                e.stdin.write(finish(cv,g).tobytes())
            e.stdin.close(); e.wait(); print('ok',a0,a1)
