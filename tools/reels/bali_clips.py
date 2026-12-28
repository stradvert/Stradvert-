# Short joke reels from the sling-era beach raws and one call. One continuous stretch of Ryan's own tune per reel, drop placed on a punchline
src=open(__file__.replace('bali_clips.py','mk2.py')).read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('key,out=')])
P0=P; import os
from scipy.signal import butter,sosfilt
SR=48000; key,out=sys.argv[1:3]; prev=len(sys.argv)>3; D='/dev/shm/arm/'
def fz(z,l,t): return (z,min(1,max(0,l*z/(z-1))),min(1,max(0,t*z/(z-1))))
OFF=dict(a_oz=455,a_mb=1348,a_cal=1018,c_1=626,c_2=688,c_3=876,sling60=0,b_1=0,b_2=164,b_3=914,b_4=0,b_5=194,b_6=124,src_mbs=0); 
A={k:D+k+'.mp4' for k in OFF}
G=fz(1.5,.14,.24); M=fz(1.15,.02,.05); C=fz(1.2,.08,.05); Z=(1.02,.42,.5); WK=fz(1.08,.05,0); WK2=fz(1.18,0,.01); Y=fz(1.75,.15,.3); Y2=fz(1.75,.24,.3)
# (clip,start,end,framing,[(caption,time)],loudness boost). end 'D' = runs up to the drop, 'B' = one beat with no speech, 'E' = to the end with no speech
V=dict(
arm=dict(song=('crm/ausgang.mp3',217.4,228.84,60/125.88,255.53+.45),hook=(['Everyone asks','about my *arm*'],0,'D',1),
 seg=[('a_oz',480.5,481.78,G,[(['What happened','to your hand?'],480.5)],1),('a_mb',1353.5,1355.45,M,[(['What was happening','to your arm?'],1353.5)],4),
  ('sling60',21.76,23.3,Z,[(['What have you *done?*'],21.76)],1),
  ('sling60',10.55,13.75,Z,[(['I have got','*two arms*'],10.55),(["but I'm in a sling"],11.62)],1),
  ('a_oz','D',486.35,G,[(['Fighting for',"*women's rights*"],0),(['Oh, I like that'],484.6)],1),
  ('a_mb',1381,'B',fz(1.35,.26,.04),[],1),('a_oz',474,'B',fz(1.9,.1,.32),[],1),('a_cal',1018.6,'B',fz(1.3,.0,.06),[],1),('sling60',37,'B',Z,[],1),
  ('sling60',24.3,25.97,Z,[(['Just a little *scrape*'],24.3)],1),
  ('a_cal',1021.76,1025.75,C,[(['Oh my *god*'],1021.76),(["You've been",'*deadlifting?*'],1022.6),(["That's *proper*"],1025)],1),
  ('a_cal',1027.28,1028.4,C,[(["I've got nothing",'at the moment'],1027.28)],1),('a_cal',1029.4,1030.45,C,[(["I'm *blaming*",'the injury'],1029.4)],1),
  ('a_mb',1365.92,1367.8,M,[(['Driving a *scooter*,','unfortunately'],1365.92)],1),
  ('a_cal',1031.55,1032.93,C,[(['I broke my','*collarbone*'],1031.55)],1),
  ('a_mb',1393.66,1395.7,M,[(['It snapped in','*four* different places'],1393.66)],1),
  ('a_mb',1402.42,1404.78,M,[(["So I've got like *screws*",'in it to hold it together'],1402.42)],1),('a_mb',1406.15,1408.28,M,[(["I'm gonna get a",'pretty cool *scar*'],1406.15)],1),
  ('a_cal',1039.35,1042.9,C,[(['What time is it?'],1039.35),(['I need to go to','*hospital* at 7'],1040.25),(["OK, we've got *time*"],1042.05)],1),
  ('a_mb',1409.2,'E',M,[],1)],
 deep=[('sling60',21.76,23.3)],label=(['The *truth*:'],13,17,1235),cta=[(['3 shoots','*One arm*'],.42),(['Run a brand?','DM *STREET*'],1)],up=[(5,8)]),
passion=dict(song=('crm/defects.mp3',122.78,130.96,60/88,147.98+.4),hook=(["What's your",'*passion* in life?'],0,'D'),
 seg=[('b_1',1.62,2.78,(1.2,.5,.8),[],1),('b_1',5.6,6.62,(1.2,.5,.8),[(['Having *freedom*'],5.6)],1),('b_4',8.05,9.86,fz(1.2,.1,.2),[(['I want to *travel*','everywhere'],8.05)],1),
  ('b_2',171.05,172.8,fz(1.45,.37,.24),[(['To make a *difference*'],171.05),(['I know that sounds','pretty *cheesy*'],171.68)],3),('b_6','D',129.45,fz(1.3,.28,.17),[(["What's your passion?"],0),(["I'm *selling*",'something'],128.15)],4),
  ('b_6',131,'B',fz(1.4,.25,.27),[],1),('b_4',14,'B',fz(1.2,.1,.2),[],1),('b_3',931.5,'B',fz(1.5,.12,.3),[],1),('b_5',200.5,'B',fz(1.5,.3,.3),[],1),
  ('b_3',923.03,923.98,fz(1.5,.25,.3),[(['My passion?'],923.03)],1),('b_3',925.5,928.56,fz(1.5,.2,.3),[(['What do *you* think?'],925.5),(["I don't know, how","would *I* know?"],927.12)],1),
  ('b_3',930.85,932.95,fz(1.5,.12,.3),[(['*Gym*'],930.85),(['Something to do','with *gym*'],931.38)],1),
  ('a_oz',459.52,467.38,G,[(['Meeting *new people*,','I guess'],459.52),(['I just met one','*right now*'],461.42),(['Hello!'],462.72),(['*Passion*','accomplished'],463.32),(['To *live life*'],466.0)],2),('a_oz',467.38,'E',G,[],1)],
 deep=[],cta=[],up=[(5,8)]),
walk=dict(song=('crm/funky.mp3',17.782-9.9,17.782,60/110,17.782+60/110*32.4),hook=(['He did *what*','last year?'],0,'D'),
 seg=[('src_mbs',291.33,293.74,WK,[(['Last year I *walked*'],291.33)],1),('src_mbs',294.02,295.2,WK2,[(['from *Munich*'],294.02)],1),('src_mbs',295.24,296.52,WK,[(['to *Venice*'],295.24)],1),
  ('src_mbs',298.66,299.58,WK2,[(['How *far* is that?'],298.66)],1),('src_mbs',300.02,301.4,WK2,[(['*500* kilometres'],300.02)],1),
  ('src_mbs',302.3,303.24,WK,[(['How *long* did it take?'],302.3)],1),('src_mbs','D',305.12,WK2,[(['*16 days*'],0)],1),
  ('src_mbs',232.2,'B',WK,[],1),('src_mbs',251.4,'B',WK2,[],1),('src_mbs',299.3,'B',WK,[],1),('src_mbs',318.4,'B',WK2,[],1),
  ('src_mbs',306.2,308.75,WK2,[(['I was *really* fast'],306.2)],1),
  ('src_mbs',336.95,337.78,WK,[(['What was the','*hardest?*'],336.95)],1),
  ('src_mbs',341.85,343.45,WK2,[(['I go with my','*best friend*'],341.85)],1),('src_mbs',343.55,344.42,WK,[(['and we *sleep*'],343.55)],1),('src_mbs',345.8,348.0,WK2,[(['every day','in a *tent*'],345.88)],1),
  ('src_mbs',354.92,355.62,WK,[(['One *night*'],354.92)],1),('src_mbs',356.58,359.02,WK,[(['was *so* blowing'],356.58)],1),('src_mbs',360.0,362.45,WK2,[(['and this was','*not so nice*'],360.0)],1),('src_mbs',366.0,'E',WK,[],1)],
 deep=[],cta=[],up=[(7,10)]))
v=V[key]; mf,m0,md,bt,me=v['song']; DROP=round((md-m0)*F); TOT=round((me-m0)*F)
seg=[];T=[];au=[];q=0;pos=[];nb=0; fx=[s for s in v['seg']]; di=[i for i,s in enumerate(fx) if s[1]=='D'][0]
for i,(k,a,b,fr,caps,bo) in enumerate(fx):
    if a=='D': n=DROP-q; a=b-n/F
    elif b=='B': nb+=1; n=DROP+round(nb*bt*F)-q
    elif b=='E': n=TOT-q; c0=q
    else: n=round((b-a)*F)
    seg.append((k,a-OFF[k],*fr)); pos.append((q,n))
    if b not in ('B','E'): au.append((k,a,q,n,bo))
    for j,(l,t) in enumerate(caps): t=max(t,a); T.append((text(l,104,1450),q+round((t-a)*F),q+(round((caps[j+1][1]-a)*F) if j+1<len(caps) else n)))
    if i==di: print('drop line starts',round(a,2))
    q+=n
h=v['hook'][2]; he=DROP if h=='D' else pos[h][0]+pos[h][1]; hk=text(v['hook'][0],122,275)
if len(v['hook'])>3: k=pos[v['hook'][3]]; T+=[(hk,0,k[0]),(hk,k[0]+k[1],he)]   # hook hides on the shot where it would cover a face
else: T.append((hk,0,he))

if 'label' in v: l,i,j,cy=v['label']; T.append((text(l,112,cy),pos[i][0],pos[j][0]+pos[j][1]))
x=c0
for l,p in v['cta']: e=c0+round((TOT-c0)*p); T.append((text(l,112,1450),x,e)); x=e
print(key,'total',round(TOT/F,2),'drop',round(DROP/F,2),'cta',round(c0/F,2),'cta len',round((TOT-c0)/F,2),[round(p/F,2) for p,_ in pos])
def dec(f,a,d,ch,af=None):
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(d+.05),'-i',f,'-vn']+(['-af',af] if af else [])+['-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch); n=round(d*SR); return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n].copy()
sm=lambda f:round(f*SR/F); sp=np.zeros(sm(TOT),np.float32); hp=butter(3,120,'hp',fs=SR,output='sos')
for k,a,st,n,bo in au:
    af='afftdn=nr=%d:nf=-35'%(14 if bo>1 else 8)
    if any(k==dk and abs(a-da)<.01 for dk,da,_ in v['deep']): af+=',asetrate=48000*0.82,aresample=48000,atempo=1.2195'   # caller's voice lowered so they stay anonymous
    x=sosfilt(hp,dec(A[k],a-OFF[k],n/F,1,af)[:,0]).astype(np.float32)*bo; r=np.sqrt((x[:len(x)//960*960].reshape(-1,960)**2).mean(1))
    e=np.convolve(np.pad(r,9,'edge'),np.ones(19)/19,'valid'); g_=np.clip(.14/np.maximum(e,.035),.6,3.2); g_=np.convolve(np.pad(g_,6,'edge'),np.ones(13)/13,'valid'); x*=np.interp(np.arange(len(x)),np.arange(len(g_))*960+480,g_)
    w=480; x[:w]*=np.linspace(0,1,w); x[-w:]*=np.linspace(1,0,w); sp[sm(st):sm(st)+len(x)]+=x
sp=np.tanh(sp*1.3)/1.3
m=dec(P0+mf,m0,TOT/F,2); ref=np.sqrt((m[sm(DROP):sm(DROP)+SR*8]**2).mean()); m*=.17/ref
lv=np.full(sm(TOT),.38,np.float32); lv[:sm(DROP)]=.55
for a,b in [(DROP-4,DROP+6)]+[(pos[i][0]-2,pos[j][0]+pos[j][1]) for i,j in v['up']]+[(c0-6,TOT)]: lv[sm(a):sm(b)]=1
k=7200; lv=np.convolve(np.pad(lv,k//2,'edge'),np.ones(k)/k,'valid')[:len(lv)]; m*=lv[:,None]; m[-int(.45*SR):]*=np.linspace(1,0,int(.45*SR))[:,None]
L=np.clip(m+sp[:,None],-.98,.98); wav=out+'.f32'; L.astype(np.float32).tofile(wav)
def paint(fr,q):
    fr=np.array(fr,np.uint8)
    for (y0,c,ia),a,b in T:
        if a<=q<b: p=fr[y0:y0+c.shape[0]]; p[:]=np.clip(p.astype(np.float32)*ia+c,0,255).astype(np.uint8)
    return fr
if prev:
    pts=sorted({(a+b)//2 for _,a,b in T}|{p+n//2 for p,n in pos}|{p+2 for p,n in pos}); I=[]
    for (s,(st,n)) in zip(seg,pos):
        for i in [p-st for p in pts if st<=p<st+n]: I.append(Image.fromarray(paint(frames((s[0],s[1]+i/F,*s[2:]),1)[0],i+st)).resize((198,352)))
    c=13; O=Image.new('RGB',(c*198,-(-len(I)//c)*352)); [O.paste(x,(i%c*198,i//c*352)) for i,x in enumerate(I)]; O.save(out); os.remove(wav); sys.exit()
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE)
for s,(st,n) in zip(seg,pos):
    for i,fr in enumerate(frames(s,n)): e.stdin.write(paint(fr,st+i).tobytes())
e.stdin.close(); assert e.wait()==0; os.remove(wav); print('done')
