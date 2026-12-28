# "Nobody in Bali wants money": best lines of the beach raw over one continuous stretch of Ryan's own tune. The build runs under the cold open and the drop lands right after "We're already rich"
import re
src=open(__file__.replace('nobody_in_bali.py','mk2.py')).read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('key,out=')])
P0=P
from scipy.signal import butter,sosfilt
SR=48000; J='jps'; key,out=sys.argv[1:3]; prev=len(sys.argv)>3
def fz(z,l,t): return (z,min(1,max(0,l*z/(z-1))),min(1,max(0,t*z/(z-1))))
# tune: file, start of the build, drop, beat length, end of video in the track
TR=dict(funky=('crm/funky.mp3',122.51,131.24,60/110,174.45+.3),clouds=('crm/clouds.mp3',.06,10.165,60/95,48.05+.1))
mf,m0,md,bt,me=TR[key]; DROP=round((md-m0)*F); TOT=round((me-m0)*F); LG=key=='clouds'
rb=631.64; 
S=[(201.02,203.03,fz(1.6,.16,.27),[(["You don't like *money?*"],201.02),(['No'],202.42)]),
 (3.2,4.78,fz(1.3,.02,.2),[(['Can I borrow *$20*','for petrol?'],3.2)]),
 (26.33,27.6,fz(1.3,.2,.06),[(['Can I borrow *$20*','for petrol?'],26.3)]),
 (37.45,38.7,fz(1.42,.24,.12),[(["No, I *don't have*",'money, sorry'],37.45)]),
 ('R',rb,fz(1.15,.02,.05),([(['What if I told you',"there's a mobile game"],0),(['where you can *earn*','a little bit of money?'],628.86)] if LG else [(['You can *earn*','a little bit of money?'],0)])+[(["We're already *rich*"],630.72)])]
if LG: S[4][3][0]=(["If I told you there's",'a mobile game'],0)
B4=[(5.35,()),(88.55,()),(95.0,()),(229.95,())]
PP=[(633.2,635.62,fz(1.15,.02,.08),[(['I came to Bali,'],633.2),(["everyone's *too rich*",'here already'],634.36)]),
 (598.6,599.8,fz(1.3,.06,.14),[(["I don't need",'the money either'],598.6)]),
 (607.95,608.8,fz(1.3,.1,.14),[]),
 (610.05,612.32,(),[(["She has got",'*too much money*'],610.1),(['That was a *firm*','handshake'],611.3)]),
 (613.22,614.82,(),[(["That's how she's been",'making the *money*'],613.22)]),
 (228.3,229.95,fz(1.25,.1,.14),[(["I'm not trying to *sell*",'you anything, by the way'],228.3)]),
 (231.85,233.63,(),[(['I *was* trying to','sell something'],231.85)]),
 (236.08,'H2',fz(1.45,.3,.22),[(['Listen, *wallahi*,',"I don't speak English"],236.1),(['*Wallahi, wallahi*'],237.5),([],238.45)]),
 (240.85,244.05,(),[(["*Wallahi*, I don't",'speak English'],240.95),(['Well, it *sounded*','like it, mate'],242.95)]),
 (795.1,797.46,fz(1.5,.04,.28),[(['Why not?'],795.1),(["I don't know"],795.72),(['No *time* for it'],796.68)]),
 (808.45,810.86,(),[(["Everyone's got",'*no time*, bruv'],808.45),(["You're walking on",'the f###ing beach'],809.6)]),
 (812.2,814.1,(),[(['Doing f### all, mate'],812.2),(["Of course you've",'got *time*'],813.14)]),
 (986.35,988.95,fz(1.2,.1,.1),[(['Can I have *$20?*'],986.35),(["I don't have money"],987.9)]),
 (999.9,1003.62,fz(1.4,.16,.24),[(["There's a game where",'you play mobile games'],999.9),(['and you can earn','*real money*'],1002.12)]),
 (1100.62,1101.92,fz(1.45,.12,.26),[(['You gonna *post*','this one?'],1100.62)]),
 (1102.85,1105.75,fz(1.45,.12,.26),[(["It's an *advert*",'for the company'],1102.82),(['Is that OK?'],1103.94),(["Yeah, it's *OK*"],1105.08)]),
 (1136.5,None,fz(1.35,.15,.22),[])]
MUTE=[(810.21,810.37),(812.5,812.68)]; QUIET=(1136.5,)
def star(s): return s.replace('f###','f•••')
seg=[];T=[];au=[];q=0;pos=[]
def cap(caps,a,q,n):
    for i,(l,t) in enumerate(caps):
        t=max(t,a)
        if l: T.append((text([star(x) for x in l],104,1450),q+round((t-a)*F),q+(round((caps[i+1][1]-a)*F) if i+1<len(caps) else n)))
pre=sum(round((b-a)*F) for a,b,_,_ in S[:4])
for a,b,fr,caps in S:
    n=DROP-pre if a=='R' else round((b-a)*F); a=b-n/F if a=='R' else a
    seg.append((J,a,*fr)); pos.append((q,n)); au.append((a,q,n)); cap(caps,a,q,n); q+=n
assert q==DROP; print('long question from',round(a,2))
T.append((text(['Nobody in Bali','wants *money*'],128,275),0,DROP))
for i,(a,fr) in enumerate(B4):
    n=DROP+round((i+1)*bt*F)-q; seg.append((J,a,*fr)); pos.append((q,n)); q+=n
H2=DROP+round(32*bt*F) if key=='funky' else None
for a,b,fr,caps in PP:
    if b=='H2': n=H2-q if H2 and 3.3<=(H2-q)/F<3.6 else round(3.38*F); HS=q+n
    elif b is None: n=TOT-q; c0=q
    else: n=round((b-a)*F)
    seg.append((J,a,*fr)); pos.append((q,n)); au.append((a,q,n)); cap(caps,a,q,n); q+=n
T+=[(text(["There's a *reason*","I'm asking"],112,1450),DROP,DROP+round(4*bt*F)),(text(["So *that's* why",'I was asking'],112,1450),c0,c0+round((TOT-c0)*.45)),(text(['Want one for your brand?','DM *STREET*'],96,1450),c0+round((TOT-c0)*.45),TOT)]
print(key,'total',round(TOT/F,2),'drop',round(DROP/F,2),'second hook',H2 and round(H2/F,2),'cta',round(c0/F,2),'cta len',round((TOT-c0)/F,2)); print([round(p/F,2) for p,_ in pos])
def dec(f,a,d,ch):
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(d+.05),'-i',f,'-vn','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch); n=round(d*SR); return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n].copy()
sm=lambda f:round(f*SR/F); sp=np.zeros(sm(TOT),np.float32); hp=butter(3,120,'hp',fs=SR,output='sos')
for a,st,n in au:
    if a in QUIET: continue
    x=sosfilt(hp,dec(A[J],a,n/F,1)[:,0]).astype(np.float32); r=np.sqrt((x[:len(x)//960*960].reshape(-1,960)**2).mean(1))
    e=np.convolve(np.pad(r,9,'edge'),np.ones(19)/19,'valid'); g_=np.clip(.14/np.maximum(e,.035),.6,2.6); g_=np.convolve(np.pad(g_,6,'edge'),np.ones(13)/13,'valid'); x*=np.interp(np.arange(len(x)),np.arange(len(g_))*960+480,g_)
    for u,v in MUTE:
        if a<=u<a+n/F: i,j=round((u-a)*SR),round((v-a)*SR); x[i:j]=0; x[i-240:i]*=np.linspace(1,0,240); x[j:j+240]*=np.linspace(0,1,240)
    w=480; x[:w]*=np.linspace(0,1,w); x[-w:]*=np.linspace(1,0,w); sp[sm(st):sm(st)+len(x)]+=x
sp=np.tanh(sp*1.3)/1.3
m=dec(P0+mf,m0,TOT/F,2); ref=np.sqrt((m[sm(DROP):sm(DROP)+SR*8]**2).mean()); m*=.17/ref
# music sits under speech and comes up on the drop, the second hook and the end; it never stops
lv=np.full(sm(TOT),.40,np.float32); lv[:sm(DROP)]=.62
for a,b in [(DROP-6,DROP+round(4*bt*F)),(HS-2,HS+round(2*bt*F)),(c0-8,TOT)]: lv[sm(a):sm(b)]=1
k=7200; lv=np.convolve(np.pad(lv,k//2,'edge'),np.ones(k)/k,'valid')[:len(lv)]; m*=lv[:,None]; m[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
L=np.clip(m+sp[:,None],-.98,.98); wav=out+'.f32'; L.astype(np.float32).tofile(wav)
def paint(fr,q):
    fr=np.array(fr,np.uint8)
    for (y0,c,ia),a,b in T:
        if a<=q<b: p=fr[y0:y0+c.shape[0]]; p[:]=np.clip(p.astype(np.float32)*ia+c,0,255).astype(np.uint8)
    return fr
if prev:
    pts=sorted({x for _,a,b in T for x in ((a+b)//2,)}|{p+n//2 for p,n in pos}|{p+2 for p,n in pos}); I=[]
    for (s,(st,n)) in zip(seg,pos):
        for i in [p-st for p in pts if st<=p<st+n]: I.append(Image.fromarray(paint(frames((s[0],s[1]+i/F,*s[2:]),1)[0],i+st)).resize((198,352)))
    c=13; O=Image.new('RGB',(c*198,-(-len(I)//c)*352)); [O.paste(x,(i%c*198,i//c*352)) for i,x in enumerate(I)]; O.save(out); sys.exit()
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE)
for s,(st,n) in zip(seg,pos):
    for i,fr in enumerate(frames(s,n)): e.stdin.write(paint(fr,st+i).tobytes())
e.stdin.close(); assert e.wait()==0; os.remove(wav); print('done')
