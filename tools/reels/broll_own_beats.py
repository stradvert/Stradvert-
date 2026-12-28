# B-roll lines over one of Ryan's own tunes. python3 nm/broll_own_beats.py <arm|ads|six> out.mp4 | out.jpg p
# One unbroken piece of the song: its own build runs under the setup, its own drop lands on the turn, every cut sits on a beat
import os
src=open(__file__.replace('broll_own_beats.py','mk2.py')).read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('key,out=')])
SR=48000; key,out=sys.argv[1:3]; prev=len(sys.argv)>3; D='/dev/shm/arm/'
A.update(cal=D+'src_cal.mp4',mbs=D+'src_mbs.mp4',lap=R+'ist_5843.mp4')
z=1.3
# song: file, drop time, bpm. seg: (clip,start,beats,zoom,cx,cy) from the first frame. txt: (lines,first beat,last beat). lead: beats before the drop
V=dict(
arm=dict(song=('crm/iq.mp3',137.563,84),lead=8,
 seg=[('mbs',59.25,3,1.15,.6,.3),('mbs',88.45,2,1.2,.5,.6),('mbs',123.4,3,1.35,.35,.6),
  ('cal',256.6,1,1.5,.4,.6),('mbs',66.2,1,1.4,.6,.7),('cal',604,1,1.25,.6,.12),('mbs',145.8,1,1.4,.4,.6),('cal',690.6,.5,1.35,.6,.5),('cal',486,.5,1.6,.6,.65),('mbs',222.6,.5,1.3,.5,.4),('cal',133.5,.5,1.2,.6,.3),
  ('cal',820.5,1,1.2,.5,.15),('cal',915,1,1.2,.5,.15),('mbs',384.2,4,1.5,.5,.55)],
 txt=[(['I broke my','*collarbone*'],0,3),(['in *four* places'],3,5),(['so I took some','*time off*'],5,8),(['I lasted','*two weeks*'],8,14),(['Turns out the mic','only needs *one arm*'],14,20)]),
ads=dict(song=('crm/loveme.mp3',93.227,88),lead=8,
 seg=[('adforme_198',5.6,4),('adforme_198',7.75,4,1.3,.4,.6),
  ('adforme_398',.2,2,1.25,.2,.75),('adforme_398',11.75,2,1.25,.55,.8),('adforme_466',9.6,2,1.5,.35,.75),('adforme_60',1.2,2,1.35,.15,.8),
  ('adforme_14',4.6,.5),('adforme_60',6.6,.5,1.6,.2,.6),('raws2_384',1,.5),('adforme_466',12.5,.5,1.7,.45,.7),('pan',138,.5,1.2,.8,.5),('adforme_506',22.4,.5),('honey4_962',58,.5,z,.8,.35),('adforme_14',12.2,.5),
  ('adforme_466',2,4,1.6,.5,.72),('adforme_14',.9,6)],
 txt=[(['Your ads','*sound like ads*'],0,4),(['so people','*skip them*'],4,8),(['We find a','*stranger*'],8,10),(['We *sit down*'],10,12),(['and let *them*','do the talking'],12,16),(["That's *your ad*"],20,24),(['Run a brand?','DM *STREET*','for a free concept'],24,30)]),
six=dict(song=('crm/blue.mp3',104.155,83),lead=8,
 seg=[('lap',1.0,5,1.7,.5,.62),('lap',12.6,3,2.1,.55,.55),
  ('jps',1145.75,2),('jps',757,2),('hty',730.2,2,1.45,.35,.6),('pan',140.2,2),('honey4_962',74.9,1,1.15,.7,.4),('ryanraws_1850',30,1,z,.4,.35),('raws2_101',29,1,1.2,.6,.4),
  ('ryanraws_1464',28,1,z,.6,.3),('raws2_158',22,.5),('ryanraws_1300',15,.5,z,.4,.35),('honey4_962',60,.5,z,.8,.35),('ryanraws_1238',12,.5,z,.5,.35),('pan',143.5,.5,1.3,.9,.6),('ryanraws_1104',35,.5,z,.5,.35),('eyepics_128',21.4,1),
  ('jps',1157.2,6)],
 txt=[(['Meeting number *six*','about *one* video'],0,5),(['Still *no* video'],5,8),(['We just','go *outside*'],8,12),(['One *day*','of filming'],12,16),(['20 to 40','*ad variants*'],16,24),(['Run a brand?','DM *STREET*','for a free concept'],24,30)]))
v=V[key]; mf,md,bpm=v['song']; bt=60/bpm; ld=v['lead']; LAP="curves=master='0/0.01 0.12/0.2 0.35/0.5 0.7/0.82 1/1'"
g=lambda b:round(b*bt*F); seg=[];pos=[];b=0
for s in v['seg']: seg.append((s[0],s[1],*s[3:])); pos.append((g(b),g(b+s[2])-g(b))); b+=s[2]
TOT=g(b); DR=g(ld); T=[(text(l,(118 if len(l)>2 else 128) if a else 140,1440),g(a),g(c)) for l,a,c in v['txt']]
print(key,'total',round(TOT/F,2),'drop',round(DR/F,2),'song from',round(md-ld*bt,2))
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
m=dec(P+mf,md-ld*bt,TOT/F); d=sm(DR); m*=.17/rms(m[d:d+SR*6]); pre=rms(m[:d])
gn=np.full(len(m),1.,np.float32); gn[:d]=min(1.8,max(1,.085/pre)); w=int(.12*SR); gn[d-w:d]=np.linspace(gn[0],1,w); m*=gn[:,None]; m[:2400]*=np.linspace(0,1,2400)[:,None]; L+=m[:len(L)]
print('lead level against drop',round(20*np.log10(rms(m[:d])/rms(m[d:d+SR*6])),1),'dB')
L[-int(.6*SR):]*=np.linspace(1,0,int(.6*SR))[:,None]; L=np.clip(L,-.98,.98); wav=out+'.f32'; L.astype(np.float32).tofile(wav)
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE)
for s,(st_,n) in zip(seg,pos):
    for i,f in enumerate(fs(s,n)): e.stdin.write(paint(f,st_+i).tobytes())
e.stdin.close(); assert e.wait()==0; os.remove(wav); print('done')
