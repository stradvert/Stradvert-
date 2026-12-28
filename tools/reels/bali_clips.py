# food pictures for the calorie quiz (Pexels, free licence, square crops saved as food/<name>.png)
#   salad: https://images.pexels.com/photos/1277481/pexels-photo-1277481.jpeg
#   pizza: https://images.pexels.com/photos/2918532/pexels-photo-2918532.jpeg
#   cola: https://images.pexels.com/photos/104509/pexels-photo-104509.jpeg
#   granola: https://images.pexels.com/photos/2920928/pexels-photo-2920928.jpeg
#   muffin: https://images.pexels.com/photos/90607/pexels-photo-90607.png
#   pasta: https://images.pexels.com/photos/41320/beef-cheese-cuisine-delicious-41320.jpeg
#   sushi: https://images.pexels.com/photos/1199987/pexels-photo-1199987.jpeg
# Short joke reels from the sling-era beach raws and one call. One continuous stretch of Ryan's own tune per reel, drop placed on a punchline
src=open(__file__.replace('bali_clips.py','mk2.py')).read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('key,out=')])
P0=P; import os
from scipy.signal import butter,sosfilt
SR=48000; key,out=sys.argv[1:3]; prev=len(sys.argv)>3; D='/dev/shm/arm/'
def fz(z,l,t): return (z,min(1,max(0,l*z/(z-1))),min(1,max(0,t*z/(z-1))))
OFF=dict(a_oz=455,a_mb=1348,a_cal=1018,c_1=626,c_2=688,c_3=876,sling60=0,b_1=0,b_2=164,b_3=914,b_4=0,b_5=194,b_6=124,src_mbs=0,src_cal=0); 
A={k:D+k+'.mp4' for k in OFF}
for k,f in dict(a_oz='src_oz',a_mb='src_mbs',a_cal='src_cal',sling60='src_sling',b_1='src_oz',b_2='src_oz',b_3='src_oz',b_5='src_mbs',b_4='src_mbs',b_6='src_mbs').items():
    if not os.path.exists(A[k]): A[k]=D+f+'.mp4'; OFF[k]=0
G=fz(1.5,.14,.24); M=fz(1.15,.02,.05); C=fz(1.2,.08,.05); Z=(1.02,.42,.5); IT=fz(1.2,.09,0); WK=fz(1.08,.05,0); WK2=fz(1.18,0,.01); Y=fz(1.75,.15,.3); Y2=fz(1.75,.24,.3)
# (clip,start,end,framing,[(caption,time)],loudness boost). end 'D' = runs up to the drop, 'B' = one beat with no speech, 'E' = to the end with no speech
V=dict(
arm=dict(song=('crm/ausgang.mp3',217.4,228.84,60/125.88,255.53+.45),hook=(['Everyone asks','about my *arm*'],0,'D',1),
 seg=[('a_oz',480.5,481.78,G,[(['What happened','to your hand?'],480.5)],1),('a_mb',1353.48,1355.6,M,[(['What was happening','to your arm?'],1353.5)],4),
  ('sling60',21.76,23.42,Z,[(['What have you *done?*'],21.76)],1),
  ('sling60',10.73,13.7,Z,[(['I have got','*two arms*'],10.73),(["but I'm in a sling"],11.62)],1),
  ('a_oz','D',486.55,G,[(['Fighting for',"*women's rights*"],0),(['Oh, I like that'],484.6)],1),
  ('a_mb',1381,'B',fz(1.35,.26,.04),[],1),('a_oz',474,'B',fz(1.9,.1,.32),[],1),('a_cal',1018.6,'B',fz(1.3,.0,.06),[],1),('sling60',37,'B',Z,[],1),
  ('sling60',24.3,25.97,Z,[(['Just a little *scrape*'],24.3)],1),
  ('a_cal',1021.76,1025.75,C,[(['Oh my *god*'],1021.76),(["You've been",'*deadlifting?*'],1022.6),(["That's *proper*"],1025)],1),
  ('a_cal',1027.17,1028.57,C,[(["I've got nothing",'at the moment'],1027.28)],1),('a_cal',1029.46,1030.5,C,[(["I'm *blaming*",'the injury'],1029.4)],1),
  ('a_mb',1365.5,1367.8,M,[(['Driving a *scooter*,','unfortunately'],1365.58)],1),
  ('a_cal',1031.55,1032.93,C,[(['I broke my','*collarbone*'],1031.55)],1),
  ('a_mb',1393.66,1395.7,M,[(['It snapped in','*four* different places'],1393.66)],1),
  ('a_mb',1402.42,1404.78,M,[(["So I've got like *screws*",'in it to hold it together'],1402.42)],1),('a_mb',1406.15,1408.28,M,[(["I'm gonna get a",'pretty cool *scar*'],1406.15)],1),
  ('a_cal',1039.35,1042.9,C,[(['What time is it?'],1039.35),(['I need to go to','*hospital* at 7'],1040.25),(["OK, we've got *time*"],1042.05)],1),
  ('a_mb',1409.2,'E',M,[],1)],
 deep=[('sling60',21.76,23.3)],label=(['The *truth*:'],13,17,1235),cta=[(['3 shoots','*One arm*'],.42),(['Run a brand?','DM *STREET*'],1)],up=[(5,8)]),
passion=dict(song=('crm/defects.mp3',122.78,130.96,60/88,147.98+.4),hook=(["What's your",'*passion* in life?'],0,'D'),
 seg=[('b_1',1.62,2.78,(1.2,.5,.8),[],1),('b_1',5.6,6.62,(1.2,.5,.8),[(['Having *freedom*'],5.6)],1),('b_4',8.05,9.83,fz(1.2,.1,.2),[(['I want to *travel*','everywhere'],8.05)],1),
  ('b_2',171.03,172.78,fz(1.45,.37,.24),[(['To make a *difference*'],171.05),(['I know that sounds','pretty *cheesy*'],171.68)],3),('b_6','D',129.45,fz(1.3,.28,.17),[(["What's your passion?"],0),(["I'm *selling*",'something'],128.15)],4),
  ('b_6',131,'B',fz(1.4,.25,.27),[],1),('b_4',14,'B',fz(1.2,.1,.2),[],1),('b_3',931.5,'B',fz(1.5,.12,.3),[],1),('b_5',200.5,'B',fz(1.5,.3,.3),[],1),
  ('b_3',923.03,923.98,fz(1.5,.25,.3),[(['My passion?'],923.03)],1),('b_3',925.5,928.56,fz(1.5,.2,.3),[(['What do *you* think?'],925.5),(["I don't know, how","would *I* know?"],927.12)],1),
  ('b_3',930.85,932.95,fz(1.5,.12,.3),[(['*Gym*'],930.85),(['Something to do','with *gym*'],931.38)],1),
  ('a_oz',459.67,467.45,G,[(['Meeting *new people*,','I guess'],459.67),(['I just met one','*right now*'],461.42),(['Hello!'],462.72),(['*Passion*','accomplished'],463.32),(['To *live life*'],466.0)],2),('a_oz',467.45,'E',G,[],1)],
 deep=[],cta=[],up=[(5,8)]),
italian=dict(song=('crm/carrie.mp3',0,25.208,60/87,0),hook=(['Which has','*more calories?*'],0,0),hooky=1085,
 pics=[('pizza',0,884.44,893.67,None,'450',893.02),('cola',2,885.08,893.67,None,'',0),('salad',1,885.76,893.67,886.5,'800',891.88),('muffin',0,912.36,917.86,None,'',0),('granola',1,913.28,917.86,916.7,'',0),('pasta',0,929.92,942.58,None,'450',941.74),('sushi',1,932.7,942.58,934.6,'700',940.3)],tight=(946.54,),dropat=9,
 seg=[('src_cal',870.0,872.51,(),[(['I *will* know it'],870.6),(['You will?'],871.74),(['Yeah'],872.12)],1),
  ('src_cal',884.3,886.35,(),[(['*Pizza* and a coke or','a *Caesar salad?*'],884.3)],1),('src_cal',886.35,889.95,IT,[(['Caesar *salad*'],886.45),(['and I can tell you why'],887.1),(['Go on, tell me why'],888.1),(['Because of the *sauce*'],888.85)],1),
  ('src_cal',889.95,893.67,(),[([],889.95),(["Salad's got","*800* calories"],890.6),(["the pizza's","*450* calories"],892.5)],1),
  ('src_cal',912.2,915.9,(),[(['Muffin or the *granola*'],912.3),(['with the yogurt,','honey and berries?'],913.95)],1),('src_cal',915.9,917.86,IT,[(['Yeah'],916.0),(['*Granola* and yogurt'],916.5)],1),
  ('src_cal',922.17,924.8,(),[(["You're the *most*",'*confident* person'],922.17),(["we've had"],924.05)],1),('src_cal',924.8,926.17,IT,[(['And if you get','this one right'],925.08)],1),('src_cal',926.17,928.62,(),[(["you're gonna be",'the *first* person'],926.17),(["that's got them",'*all right*'],927.1),([],928.3)],1),
  ('src_cal',928.62,929.8,IT,[(["I'm *Italian*"],928.66)],1),
  ('src_cal',929.8,933.4,(),[(['Pasta with','tomato sauce'],929.9),(['and *sushi?*'],932.6)],1),('src_cal',933.4,938.4,IT,[(['Um...'],933.45),(["No, it's the *sushi*"],934.3),(['because this one','is *fried*'],935.15),(["so it's the *sushi*"],936.5)],1),
  ('src_cal',938.4,939.72,IT,[],1),('src_cal',939.72,942.58,(),[(["Sushi's got","*700* calories"],939.72),(["Spaghetti's got","*450* calories"],941.1)],1),
  ('src_cal',942.58,944.93,IT,[(["I feel *sad*, I haven't",'got a prize now'],942.8)],1),('src_cal',944.93,946.54,(),[(['I feel like you','*deserve* a prize'],944.95)],1)],
 deep=[],cta=[],up=[(12,12)]),
walk=dict(song=('crm/houston.mp3',0,130.965,60/88,0),hook=(['He did *what*','last year?'],0,'D'),dropat=6,
 seg=[('src_mbs',291.0,293.95,WK,[(['Yeah, last year','I *walked*'],291.0)],1),('src_mbs',293.95,296.85,WK2,[(['from *Munich*'],293.95),(['to *Venice*'],295.04)],1),
  ('src_mbs',298.48,299.76,WK,[(['How *far* is that?'],298.5)],1),('src_mbs',299.76,302.25,WK2,[(['*500* kilometres'],300.1)],1),
  ('src_mbs',302.25,303.3,WK,[(['How *long* did it take?'],302.35)],1),('src_mbs',303.3,304.44,WK2,[(['Um...'],303.35)],1),
  ('src_mbs',304.44,305.26,WK2,[(['*16 days*'],304.44)],1),('src_mbs',305.26,306.1,WK,[(['*16 days?*'],305.3)],1),('src_mbs',306.1,308.95,WK2,[(['Yeah, I was','*really* fast'],306.2)],1),
  ('src_mbs',232.2,'B',WK,[],1),('src_mbs',251.4,'B',WK2,[],1),('src_mbs',318.4,'B',WK,[],1),
  ('src_mbs',336.85,337.95,WK,[(['What was the','*hardest?*'],336.95)],1),
  ('src_mbs',341.72,343.3,WK2,[(['I go with my','*best friend*'],341.75)],1),('src_mbs',343.3,345.6,WK,[(['and we *sleep*'],343.3)],1),('src_mbs',345.6,347.4,WK2,[(['every day','in a *tent*'],345.85)],1),
  ('src_mbs',356.5,359.58,WK,[(['One night was','*so* blowing'],356.7)],1),('src_mbs',359.58,362.49,WK2,[(['and this was','*not so nice*'],359.9)],1),
  ('src_mbs',365.1,368.6,WK,[(['Thank you very much'],365.45)],1)],
 deep=[],cta=[],up=[(9,11)]))
v=V[key]; mf,m0,md,bt,me=v['song']; c0=None
if 'dropat' in v:   # the drop lands on the start of this clip, the song runs up to it from wherever that puts it
    DROP=sum(round((s[2]-s[1])*F) for s in v['seg'][:v['dropat']]); m0=md-DROP/F; TOT=None
else: DROP=round((md-m0)*F); TOT=round((me-m0)*F)
seg=[];T=[];au=[];q=0;pos=[];nb=0; fx=[s for s in v['seg']]; di=v.get('dropat',next((i for i,s in enumerate(fx) if s[1]=='D'),0))
for i,(k,a,b,fr,caps,bo) in enumerate(fx):
    if a=='D': n=DROP-q; a=b-n/F
    elif b=='B': nb=int(np.ceil((q-DROP)/F/bt+.55)) if 'dropat' in v else nb+1; n=DROP+round(nb*bt*F)-q
    elif b=='E': n=TOT-q; c0=q
    else: n=round((b-a)*F)
    seg.append((k,a-OFF[k],*fr)); pos.append((q,n))
    if b not in ('B','E'):
        if au and au[-1][0]==k and abs(au[-1][1]+au[-1][3]/F-a)<.03 and au[-1][2]+au[-1][3]==q: au[-1]=(*au[-1][:3],au[-1][3]+n,bo)   # same sentence, new framing: the sound is never cut
        else: au.append((k,a,q,n,bo))
    for j,(l,t) in enumerate(caps): t=max(t,a); l and T.append((text(l,104,1450),q+round((t-a)*F),q+(round((caps[j+1][1]-a)*F) if j+1<len(caps) else n)))
    if i==di: print('drop line starts',round(a,2))
    q+=n
TOT=TOT or q; c0=TOT if c0 is None else c0
import importlib.util as iu; sp_=iu.spec_from_file_location('edge',P0+'nm/word_edges.py'); ed=iu.module_from_spec(sp_); sp_.loader.exec_module(ed); bad=0
for k,a,st,n,bo in au: z=ed.ok(A[k],a-OFF[k],a-OFF[k]+n/F); print('voice',round(a,2),round(a+n/F,2),z); bad+=any(len(t)>2 for t in z)
print('clips that cut a word:',bad); assert bad<=len(v.get('tight',())) or prev or 'dropat' not in v   # tight: edges read by eye, word finished and the next one starts within a tenth of a second
h=v['hook'][2]; he=DROP if h=='D' else pos[int(str(h).strip('H'))][0]+pos[int(str(h).strip('H'))][1]; hk=text(v['hook'][0],122,v.get('hooky',275))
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
for a,b in [(DROP-4,DROP+6)]+[(pos[i][0]-2,pos[j][0]+pos[j][1]) for i,j in v['up']]+([(c0-6,TOT)] if c0<TOT else []): lv[sm(a):sm(b)]=1
k=7200; lv=np.convolve(np.pad(lv,k//2,'edge'),np.ones(k)/k,'valid')[:len(lv)]; m*=lv[:,None]; m[-int(.45*SR):]*=np.linspace(1,0,int(.45*SR))[:,None]
L=np.clip(m+sp[:,None],-.98,.98); wav=out+'.f32'; L.astype(np.float32).tofile(wav)
PC=[]
def at(t):   # source time to output frame
    for (k,a,b,*_),(p,n) in zip(fx,pos):
        if a-.001<=t<=b+.001: return p+round((t-a)*F)
def card(n,w,edge,num):   # rounded photo with a border, the number sits on the picture
    from PIL import ImageDraw,ImageFont
    k=2; B=(9 if edge else 7)*k; W_=w*k; I=Image.new('RGBA',(W_,W_),(0,0,0,0)); d=ImageDraw.Draw(I); d.rounded_rectangle((0,0,W_-1,W_-1),44*k,fill=(255,224,20,255) if edge else (255,255,255,255))
    f=Image.open(P0+f'food/{n}.png').convert('RGB').resize((W_-2*B,W_-2*B),3); m=Image.new('L',f.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,f.size[0]-1,f.size[1]-1),36*k,fill=255)
    if num: g=np.array(f,np.float32); y=np.linspace(0,1,len(g))[:,None,None]; g*=1-.8*np.clip((y-.45)/.4,0,1); f=Image.fromarray(g.astype(np.uint8)); ImageDraw.Draw(f).text((f.size[0]//2,f.size[1]-20*k),num,font=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',138*k),fill=(255,224,20) if edge else (255,255,255),anchor='ms')
    I.paste(f,(B,B),m); return I.resize((w,w),3)
for n,sl,a,b,h,num,tn in v.get('pics',()):
    w,x,y=[(440,80,880),(440,560,880),(188,346,818)][sl]; a,b=at(a),at(b); h=at(h) if h else 10**9; tn=at(tn) if num else 10**9
    PC.append((a,b,h,tn,x,y,w,{(e_,z):card(n,w,e_,num if z else '') for e_ in (0,1) for z in (0,1)}))
PC.sort(key=lambda c:c[6]<300)
def paint(fr,q):
    fr=np.array(fr,np.uint8)
    for a,b,h,tn,x,y,w,cs in PC:
        if a<=q<b:
            c=cs[(int(q>=h),int(q>=tn))]; u=min(1,(q-a+1)/5); u=1-(1-u)**3; z=max(8,round(w*(.55+.45*u))); c=c if z==w else c.resize((z,z),2); X,Y=x+(w-z)//2,y+(w-z)//2
            p=fr[Y:Y+z,X:X+z]; c=np.asarray(c,np.float32); al=c[...,3:]/255*min(1,u*1.3); p[:]=(p*(1-al)+c[...,:3]*al).astype(np.uint8)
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
