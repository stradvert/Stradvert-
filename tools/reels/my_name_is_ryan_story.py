# "My name is Ryan" with a story: sound intro on the beat, a real interview with its own audio, music stops for the punchline, beat returns for the CTA
import re
src=open(__file__.replace('my_name_is_ryan_story.py','my_name_is_ryan_v2.py')).read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('key,out=')])
from scipy.signal import butter,sosfilt,resample_poly
SR=48000
def g(k): return round(81.3+20.625*k)
def zc(z,fx,fy,ox=.5,oy=.38):  # static punch-in that puts source point (fx,fy) at (ox,oy) of the frame
    return (z,min(1,max(0,(fx*z-ox)/(z-1))),min(1,max(0,(fy*z-oy)/(z-1))))
def aud(f,a,d,ch=1):
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(d+.05),'-i',f,'-vn','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(b,np.float32).reshape(-1,ch); n=round(d*SR); return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n].copy()
b66='ryanraws_66'; b13='ryanraws_1300'; b18='ryanraws_1850'
two=zc(1.38,.45,.30); gst=zc(1.75,.27,.27); hst=zc(1.75,.66,.27)
q2=zc(1.4,.47,.42); qg=zc(1.7,.28,.40); qh=zc(1.7,.62,.36)
s2=zc(1.3,.52,.34); s3=zc(1.6,.70,.25); q3=zc(1.3,.36,.42); sg=zc(1.75,.70,.34)
# story line: (clip, start, end, framing, [(caption, start)...], flag, label, label_from)
V={
'dad':dict(hook=['Wait for what he says','about his *dad*'],hs=[(b66,22.95,*gst),(b66,25.05,*gst)],
 name=[('adforme_506',3.9),('adforme_506',4.62,1.35,.55,.35)],br=[('eyepics_490',73.95),('honey4_962',31,1.3,.9,.35)],bl=['We ask strangers','*anything*'],
 story=[(b66,1.98,4.97,two,[(['What do you think about'],1.98),(['the current state','of *officiating*'],2.78),(['in the *Premier League?*'],4.1)]),
  (b66,5.48,7.06,gst,[(['I know *nothing*','about football'],5.48),(["Mate, I'm sorry"],6.5)]),
  (b66,22.9,24.76,two,[(["You're *lying* to me,","aren't you?"],22.9),(['No, I swear to *God*'],23.97)]),
  (b66,24.92,25.74,hst,[(["No, you're *lying*",'to me'],24.92)]),
  (b66,25.74,28.09,gst,[(["No, I'm the biggest",'*disappointment*'],25.74),(['to my *dad*','in the world'],26.95)],'stop'),
  (b66,28.12,29.03,gst,[(['Like, he *loves* football'],28.12)]),
  (b66,32.52,34.2,two,[(['Well, I hope you can'],32.52),(['make him *proud*','one day'],33.06)])],
 cta=[(b66,34.2,*two),('honey4_962',87.6)],ey=1430),
'prize':dict(hook=["He thinks he's",'*won a prize*'],hs=[(b13,104.0,*qg),(b13,111.4,*qg)],
 name=[('honey4_276',6.83),('honey4_276',7.3,1.25,.85,.35)],br=[('raws2_158',16.6),('eyepics_611',12.2)],bl=['We talk to','*strangers*'],
 story=[(b13,23.04,23.9,q2,[(['What country is it?'],23.04)],'et'),
  (b13,24.0,25.26,qg,[(['Oh, *Ethiopia*'],24.0)],'et'),
  (b13,26.62,28.22,q2,[(["Come on, I've got",'*ball knowledge*'],26.62),(['*Mexico*'],27.62)],('et',27.62,'mx')),
  (b13,30.12,30.66,qg,[(['*Kenya*'],30.12)],'ke'),
  (b13,32.86,33.76,q2,[(['*Ivory Coast*'],32.86)],'ci'),
  (b13,38.08,38.68,qg,[(["That one's *Italy*"],38.08)],'it'),
  (b13,39.92,40.94,q2,[(['*South Africa*'],39.92)],'za'),
  (b13,90.68,92.36,qg,[(['*Seychelles?*','Or seashells?'],90.68)],'sc'),
  (b13,102.16,103.36,q3,[(["I'm a bit of a",'*flag man*'],102.16)],'sc'),
  (b13,105.84,106.9,qg,[(["I'll get it right"],105.84),(['What do I *win?*'],106.34)],'stop'),
  (b13,107.56,109.2,q3,[(['*Nothing*, mate'],107.56),(['No, absolutely','*nothing*'],108.34)])],
 cta=[(b13,121.4),],ey=1430),
'flags':dict(hook=['Wait for his','*last answer*'],hs=[(b18,81.6,*sg),(b18,84.6,*sg)],
 name=[('adforme_198',20.15,1.4,.95,.75),('adforme_14',4.4,1.2,.7,.4)],br=[('honey4_464',33.0,1.45,.85,.58),('eyepics_340',22.6)],bl=['We put strangers','*on the spot*'],
 story=[(b18,56.34,56.8,s2,[(['What about this one?'],56.34)],'mx'),
  (b18,57.9,58.7,sg,[(["It's like *Portugal*"],57.9)],('mx','Mexico')),
  (b18,59.98,60.72,s2,[(['You *sure?*'],59.98)],('mx','Mexico')),
  (b18,61.86,62.58,sg,[(['Not sure, but...'],61.86)],('mx','Mexico')),
  (b18,67.7,68.94,zc(1.6,.68,.27),[(['*Republic of Ireland?*'],67.7)],('ci','Ivory Coast')),
  (b18,76.84,79.12,s3,[(['*Ghana* or something'],76.84),(['*Senegal* or something','like that'],77.84)],('za','South Africa')),
  (b18,83.7,84.56,s2,[(['What about this one?'],83.7)],('q','One flag left')),
  (b18,85.3,86.66,sg,[(['Oh no, that\'s','a *new one*'],85.3)],('q','One flag left')),
  (b18,86.92,87.3,s2,[(['New one?'],86.92)],'stop'),
  (b18,87.86,91.05,sg,[(["That's a new country"],87.86),(["that *Trump's* made"],88.84)])],
 cta=[(b18,91.05,*s2)],ey=1430)}
key,out=sys.argv[1:3]; v=V[key]; prev=len(sys.argv)>3
FC={c:np.asarray(Image.open(P+f'nm/fl/{c}.png').resize((340,255),Image.LANCZOS)).astype(np.float32) for c in ['et','mx','ke','ci','it','za','sc','q']}
seg=[]; T=[]; G=[]; au=[]   # (seg,n), captions, flags, audio
def add(s,n): seg.append((s,n)); return n
q=0; hs=v['hs']
q+=add(hs[0],38); q+=add(hs[1],29); q+=add(v['name'][0],14); q+=add(v['name'][1],g(2)-81); q+=add(v['br'][0],20); q+=add(v['br'][1],g(4)-g(2)-20)
MN=['My','name','is']; cy=1400
T+=[(text(v['hook'],112,cy),0,67),(build(MN,150,cy,1),67,71),(build(MN,150,cy,2),71,77),(build(MN,150,cy,3),77,81),(text(['*Ryan*'],250,cy),81,g(2)),(text(v['bl'],122,cy),g(2),g(4))]
stop=None
for s in v['story']:
    k,a,b,fr,caps=s[:5]; ex=s[5] if len(s)>5 else None; n=round((b-a)*F); add((k,a,*fr),n); au.append((k,a,q,n))
    for i,(l,t) in enumerate(caps):
        st=q+round((t-a)*F); en=q+(round((caps[i+1][1]-a)*F) if i+1<len(caps) else n); T.append((text(l,104,cy),st,en))
    if ex=='stop': stop=q+(8 if key=='dad' else 0)
    elif isinstance(ex,str): G.append((ex,None,q,q+n))
    elif ex and len(ex)==3: m=q+round((ex[1]-a)*F); G+=[(ex[0],None,q,m),(ex[2],None,m,q+n)]
    elif ex: G.append((ex[0],ex[1],q,q+n))
    q+=n
if key=='prize':  # last flag stays up until he asks
    pass
C0=q; cl=N-g(11); c=v['cta']; 
if len(c)==1: q+=add(c[0],cl)
else: q+=add(c[0],g(13)-g(11)-5); q+=add(c[1],cl-(g(13)-g(11)-5))
T.append((text(['Run a brand?','DM *STREET*','for a free concept'],116,v['ey']),C0,q)); TOT=q
print(key,'story',g(4),'stop',stop,'cta',C0,'total',TOT,round(TOT/F,2),'s')
# ---- audio
M=aud(P+'nm/src/rec.mp4',T0,N/F,2); sm=lambda f:round(f*SR/F); L=np.zeros((sm(TOT),2),np.float32)
i0=sm(g(4)); L[:i0]=M[:i0]
lp=M[sm(g(2)):sm(g(10))]; off=sm(g(4))-sm(g(2)); need=sm(stop)-i0; bed=np.concatenate([lp]*8)[off:off+need].copy()
D=.15; dn=int(.12*SR); env=np.full(need,D,np.float32); env[:dn]=np.linspace(1,D,dn); fo=int(.05*SR); env[-fo:]*=np.linspace(1,0,fo); L[i0:i0+need]=bed*env[:,None]
sp=np.zeros(len(L),np.float32); hp=butter(3,95,'hp',fs=SR,output='sos')
for k,a,st,n in au:
    x=sosfilt(hp,aud(A[k],a,n/F)[:,0]).astype(np.float32); f=x[:len(x)//960*960].reshape(-1,960); r=np.sqrt((f**2).mean(1)); r=np.sqrt((r[r>r.max()*.25]**2).mean()); x*=min(6,.17/r)
    w=int(.008*SR); x[:w]*=np.linspace(0,1,w); x[-w:]*=np.linspace(1,0,w); sp[sm(st):sm(st)+len(x)]+=x
sp=np.tanh(sp*1.05)/1.05*.95; L+=sp[:,None]
m=M[sm(g(11)):sm(g(11))+sm(TOT)-sm(C0)]; L[sm(C0):sm(C0)+len(m)]+=m; L[-960:]*=np.linspace(1,0,960)[:,None]; L=np.clip(L,-.97,.97)
wav=out+'.f32'; L.astype(np.float32).tofile(wav)
def paint(fr,q):   # only the rows under text or flags are touched
    fr=np.array(fr,np.uint8)
    def lay(y,x,c,ia):
        p=fr[y:y+c.shape[0],x:x+c.shape[1]]; p[:]=np.clip(p.astype(np.float32)*ia+c,0,255).astype(np.uint8)
    for (y0,c,ia),a,b in T:
        if a<=q<b: lay(y0,0,c,ia)
    for c,l,a,b in G:
        if a<=q<b:
            im=FC[c]; al=im[...,3:]/255; lay(930,(W-340)//2,im[...,:3]*al,1-al)
            if l: y0,cc,ia=LB[l]; lay(y0,0,cc,ia)
    return fr
LB={l:text([l],60,1232) for _,l,_,_ in G if l}
if prev:
    pts=sorted({(a+b)//2 for _,a,b in T}); S=[];q=0
    for s,n in seg:
        for p in [p for p in pts if q<=p<q+n]: S.append(Image.fromarray(paint(frames((s[0],s[1]+(p-q)/F,*s[2:]),1)[0],p)).resize((180,320)))
        q+=n
    c=11; O=Image.new('RGB',(c*180,-(-len(S)//c)*320)); [O.paste(x,(i%c*180,i//c*320)) for i,x in enumerate(S)]; O.save(out); sys.exit()
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE)
q=0
for s,n in seg:
    for fr in frames(s,n): e.stdin.write(paint(fr,q).tobytes()); q+=1
e.stdin.close(); assert e.wait()==0; os.remove(wav); print('done',key,q)
