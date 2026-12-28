# "My name is" cut into one of Ryan's own tunes. python3 nm/my_name_is_own_beats.py <ads|arm|six> out.mp4 | out.jpg p
# Opening = the old "My name is" sound, or Ryan saying it himself on the beach. "Ryan" lands on the first beat of the tune, every cut after that sits on a beat
import os
src=open(__file__.replace('my_name_is_own_beats.py','mk2.py')).read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('key,out=')])
SR=48000; key,out=sys.argv[1:3]; prev=len(sys.argv)>3; D='/dev/shm/arm/'
A.update(cal=D+'src_cal.mp4',mbs=D+'src_mbs.mp4',lap=R+'ist_5843.mp4')
z=1.3
# seg: (clip,start,beats,zoom,cx,cy); beats may be a fraction. txt: (lines,first beat,last beat,size,y). pre: opening shots in frames
V=dict(
ads=dict(song=('crm/funky.mp3',78.872,60/110),rec=1,hook=(['Your ads','*sound like ads*'],1440),nz=1440,
 pre=[('adforme_198',5.6,38),('adforme_198',10.4,29),('adforme_506',11.6,14)],
 seg=[('adforme_506',8.1,1.5),('adforme_506',10.15,1.5),('adforme_398',.2,2,1.25,.2,.75),('adforme_398',4.3,2,1.25,.3,.75),('adforme_398',11.75,4,1.25,.55,.8),
  ('adforme_466',9.6,2,1.5,.35,.75),('adforme_60',1.2,2,1.35,.15,.8),
  ('adforme_14',4.6,.5),('adforme_60',6.6,.5,1.6,.2,.6),('raws2_384',1,.5),('adforme_466',12.5,.5,1.7,.45,.7),('pan',138,.5,1.2,.8,.5),('adforme_506',22.4,.5),('honey4_962',58,.5,z,.8,.35),('adforme_14',12.2,.5),
  ('adforme_466',2,4,1.6,.5,.72),('adforme_14',.9,6)],
 txt=[(['We find a','*stranger*'],3,7),(['We *sit down*'],7,11),(['and let *them*','do the talking'],11,15),(["That's *your ad*"],19,23),(['Run a brand?','DM *STREET*','for a free concept'],23,29)]),
arm=dict(song=('crm/defects.mp3',10.959,60/88),rec=0,nz=1440,
 say=[('cal',1010.32,1011.6),('cal',1012.95,1014.05)],tail=.38,caps=[(["What's your *name?*"],1010.32),(['You?'],1012.95),(['My name is'],1013.78)],fr=(1.45,.42,.35),
 seg=[('mbs',59.25,2,1.15,.6,.3),('mbs',107.2,2,1.2,.5,.6),('mbs',88.45,2,1.2,.5,.6),('mbs',123.4,4,1.35,.35,.6),
  ('cal',256.6,.5,1.5,.4,.6),('mbs',66.2,.5,1.4,.6,.7),('cal',604,.5,1.25,.6,.12),('mbs',145.8,.5,1.4,.4,.6),('cal',690.6,.5,1.35,.6,.5),('cal',486,.5,1.6,.6,.65),('mbs',222.6,.5,1.3,.5,.4),('cal',133.5,.5,1.2,.6,.3),
  ('cal',820.5,1,1.2,.5,.15),('cal',915,1,1.2,.5,.15),('mbs',384.2,3.6,1.5,.5,.55)],
 txt=[(['I broke my','*collarbone*'],2,4),(['in *four* places'],4,6),(['so I took some','*time off*'],6,10),(['I lasted','*two weeks*'],10,14),(['Turns out the mic','only needs *one arm*'],14,19.6)]),
six=dict(song=('crm/ausgang.mp3',106.835,60/125.88),rec=1,hook=(['Meeting number *six*','about *one* video'],1440),nz=1440,
 pre=[('lap',1.0,38,1.7,.5,.62),('lap',12.6,29,2.1,.55,.55),('jps',1144.6,14)],
 seg=[('jps',1145.75,4),('jps',757,2),('hty',730.2,2,1.15,.5,.6),('pan',140.2,2),('honey4_962',74.9,2,1.15,.7,.4),('ryanraws_1850',30,2,z,.4,.35),('raws2_101',29,2,1.2,.6,.4),
  ('ryanraws_1464',28,1,z,.6,.3),('raws2_158',22,1),('ryanraws_1300',15,1,z,.4,.35),('honey4_962',60,1,z,.8,.35),('ryanraws_1238',12,1,z,.5,.35),('pan',143.5,1,1.3,.9,.6),('ryanraws_1104',35,1,z,.5,.35),('eyepics_128',22,1),
  ('jps',1157.2,8)],
 txt=[(['We just','go *outside*'],4,8),(['One *day*','of filming'],8,12),(['20 to 40','*ad variants*'],12,24),(['Run a brand?','DM *STREET*','for a free concept'],24,32)]))
v=V[key]; mf,md,bt=v['song']; LAP="curves=master='0/0.01 0.12/0.2 0.35/0.5 0.7/0.82 1/1'"
seg=[];pos=[];T=[];q=0
def add(s,n):
    global q
    seg.append(s); pos.append((q,n)); q+=n
if v['rec']:
    for s in v['pre']: add((s[0],s[1],*s[3:]),s[2])
    MN=['My','name','is']; T.append((text(v['hook'][0],118,v['hook'][1]),0,67)); T+=[(build(MN,150,v['nz'],i+1),a,b) for i,(a,b) in enumerate(((67,71),(71,77),(77,81)))]
else:
    for i,(k,a,b) in enumerate(v['say']): add((k,a,*v['fr']),round((b-a)*F))
    st=lambda t:next(pos[i][0]+round((t-a)*F) for i,(k,a,b) in enumerate(v['say']) if a<=t<b); C=v['caps']+[(0,None)]
    for (l,t),(_,u) in zip(C,C[1:]): T.append((text(l,122,1440),st(t),q if u is None else st(u)))
DR=q; g=lambda b:DR+round(b*bt*F); b=0
for s in v['seg']: add((s[0],s[1],*s[3:]),g(b+s[2])-g(b)); b+=s[2]
TOT=q; T.append((text(['*Ryan*'],250,v['nz']),DR,g(v['txt'][0][1])))
for l,a,c in v['txt']: T.append((text(l,118 if len(l)>2 else 128,1440),g(a),g(c)))
print(key,'total',round(TOT/F,2),'drop',round(DR/F,2))
def paint(fr,q):
    fr=np.array(fr,np.uint8)
    for (y0,c,ia),a,b in T:
        if a<=q<b: p=fr[y0:y0+c.shape[0]]; p[:]=np.clip(p.astype(np.float32)*ia+c,0,255).astype(np.uint8)
    return fr
lut=np.clip(np.interp(np.arange(256)/255,[0,.12,.35,.7,1],[.01,.2,.5,.82,1])*255,0,255).astype(np.uint8)
def fs(s,n): x=frames(s,n); return lut[x] if s[0]=='lap' else x
if prev:
    I=[]
    for s,(st_,n) in zip(seg,pos):
        for i in sorted({2,n-2} if n>12 else {n//2}): I.append(Image.fromarray(paint(fs((s[0],s[1]+i/F,*s[2:]),1)[0],i+st_)).resize((198,352)))
    c=13; O=Image.new('RGB',(c*198,-(-len(I)//c)*352)); [O.paste(x,(i%c*198,i//c*352)) for i,x in enumerate(I)]; O.save(out,quality=85); sys.exit()
def dec(f,a,d,af=None):
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{a:.4f}','-t',f'{d+.05:.4f}','-i',f,'-vn']+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2); n=round(d*SR); return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n].copy()
sm=lambda f:round(f*SR/F); L=np.zeros((sm(TOT),2),np.float32); rms=lambda x:np.sqrt((x**2).mean())
m=dec(P+mf,md,(TOT-DR)/F); m*=.17/rms(m[:SR*6]); L[sm(DR):sm(DR)+len(m)]+=m[:sm(TOT)-sm(DR)]
if v['rec']: x=dec(P+'nm/src/rec.mp4',T0,DR/F-.02); x*=.12/rms(x); x[:480]*=np.linspace(0,1,480)[:,None]; x[-480:]*=np.linspace(1,0,480)[:,None]; L[:len(x)]+=x
else:
    pr=dec(P+mf,md-DR/F,DR/F); pr*=.045/rms(pr); pr[:4800]*=np.linspace(0,1,4800)[:,None]; L[:len(pr)]+=pr[:sm(DR)]
    for (k,a,b_),(st_,n) in zip(v['say'],pos):
        x=dec(A[k],a,n/F,'highpass=f=110,afftdn=nr=10:nf=-35').mean(1); x*=.15/rms(x[np.abs(x)>.01]) if (np.abs(x)>.01).any() else 1; x=np.tanh(x*1.2)/1.2; x[:480]*=np.linspace(0,1,480); x[-480:]*=np.linspace(1,0,480); L[sm(st_):sm(st_)+len(x)]+=x[:,None]
if 'tail' in v:   # his own 'Ryan' lands on the drop
    k,a,b_=v['say'][-1]; y=dec(A[k],b_-1.1,1.1+v['tail'],'highpass=f=110,afftdn=nr=10:nf=-35').mean(1); y*=.2/rms(y[np.abs(y)>.01]); y=np.tanh(y*1.2)/1.2; y=y[round(1.1*SR)-240:]; y[:240]*=np.linspace(0,1,240); y[-1200:]*=np.linspace(1,0,1200); i=sm(DR)-240; L[i:i+len(y)]+=y[:,None]
L[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None]; L=np.clip(L,-.98,.98); wav=out+'.f32'; L.astype(np.float32).tofile(wav)
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE)
for s,(st_,n) in zip(seg,pos):
    for i,f in enumerate(fs(s,n)): e.stdin.write(paint(f,st_+i).tobytes())
e.stdin.close(); assert e.wait()==0; os.remove(wav); print('done')
