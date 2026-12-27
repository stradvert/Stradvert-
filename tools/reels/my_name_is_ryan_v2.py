import subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P='/tmp/claude-0/s/309832187677/scratchpad/'; R=P+'sam/raw/'; K=P+'nm/k/'
W,H,F=1080,1920,30; FD='/usr/share/fonts/opentype/inter/'; YE=(249,237,30); WH=(255,255,255)
T0=2.223; N=391
A=dict(jps=R+'big_jpstreet.mp4',hty=R+'big_honeytry.mp4',h3=R+'big_honey3.mp4',pan=R+'big_panda.mp4',su1=R+'big_suavs1.mp4',su2=R+'big_suavs2.mp4',lm5=R+'L_m5.mp4',noi=R+'x_noise.mp4',dan=R+'fun_DanceyBroll_miA.mp4',cam=K+'camden.mp4',brd=K+'brum_beard.mp4',br1=K+'ryan_brum1.mp4',br2=K+'ryan_brum2.mp4',br3=K+'ryan_brum3.mp4',shed=K+'ryan_shed.mp4',bh2=P+'bh/2.mp4',e1=P+'la/r/1p.mov',e3=P+'la/r/3p.mov')
import glob,os
A.update({os.path.basename(f)[:-4]:f for f in glob.glob(K+'*.mov')})
# beat grid measured from Ryan's sound: big hit on "Ryan" at 2.71 s, then a beat every 0.6875 s
def g(k): return round(81.3+20.625*k)
FL=[round(g(8)+(g(11)-g(8))*i/12) for i in range(12)]
B=[0,38,67,81]+[g(k) for k in range(2,8)]+FL+[g(11),g(13),N]
z=1.3
V={
'close':dict(hook=['He let a stranger','*do this*'],hy=1440,nz=1420,
 lines=[(['We talk to','*strangers*'],1420),(['about','*your product*'],1420),(['and turn it into','*ads*'],1420)],ey=400,
 seg=[('eyepics_340',22.6),('eyepics_340',39.95),('adforme_506',3.9),('adforme_506',4.62,1.35,.55,.35),
  ('eyepics_490',73.95),('ryanraws_1850',48,z,.95,.3),('honey4_962',31,z,.9,.35),('eyepics_611',12.2),('raws2_158',15.7),('ryanraws_1300',56.6,z,.9,.35),
  ('eyepics_52',6.2),('raws2_0',1.2),('honey4_464',38,z,.7,.6),('eyepics_490',9.7),('ryanraws_1104',8.3,z,.7,.3),('honey4_962',74.8,z,.8,.3),('eyepics_340',14.2),('raws2_101',17.5),('ryanraws_1238',6,z,.4,.3),('eyepics_490',62),('honey4_128',8),('ryanraws_1464',8,z,.7,.3),
  ('eyepics_490',76.15),('eyepics_490',90.1)]),
'head':dict(hook=['Your new','*head of marketing*'],hy=1440,nz=1420,
 lines=[(['We stop people','*mid walk*'],1420),(['hand them','*your product*'],1420),(['and film','*what happens*'],1420)],ey=1420,
 seg=[('honey4_464',29.2,z,.7,.6),('honey4_464',33.0,1.45,.85,.58),('honey4_276',6.83),('honey4_276',7.3,1.25,.85,.35),
  ('honey4_584',.4),('ryanraws_1850',4,z,.5,.4),('honey4_962',6.2,z,.7,.35),('honey4_962',9.1,z,.8,.35),('raws2_158',16.6),('ryanraws_1300',49.4,z,.6,.35),
  ('raws2_101',13),('eyepics_128',15),('ryanraws_66',22,z,.3,.3),('adforme_466',3,1.6,.4,.6),('eyepics_490',10.6),('ryanraws_1850',83,z,.95,.3),('honey4_128',33),('ryanraws_854',10,z,.5,.3),('eyepics_490',75.2),('ryanraws_1300',92,z,.3,.35),('raws2_20',3),('adforme_60',3,1.4,.6,.6),
  ('ryanraws_1300',121.9),('honey4_962',87.8)]),
'nine':dict(hook=['This is our','*9 to 5*'],hy=1440,nz=1420,
 lines=[(["Some days it's",'*Bali*'],1420),(["Some days it's",'*Birmingham*'],1420),(['Either way, we get','people *talking*'],1420)],ey=1440,
 seg=[('adforme_466',6),('adforme_466',1,1.7,.5,.66),('adforme_198',20.15,1.4,.95,.75),('adforme_14',4.4,1.2,.7,.4),
  ('adforme_198',14.2),('adforme_60',5,1.3,.5,.6),('ryanraws_40',1),('ryanraws_66',8,1.2,.5,.4),('ryanraws_1850',62,z,.95,.3),('honey4_464',9,z,.7,.5),
  ('ryanraws_1104',12,z,.7,.3),('ryanraws_1238',20,z,.4,.3),('eyepics_208',4),('raws2_66',6),('eyepics_490',45.6),('honey4_962',15.5,z,.8,.35),('ryanraws_1464',20,z,.7,.3),('eyepics_340',8),('honey4_516',20,z,.6,.5),('adforme_14',10.5),('ryanraws_854',8,z,.5,.3),('eyepics_128',9),
  ('eyepics_490',38),('raws2_158',17.35)])}
def text(lines,size,cy):
    fn=FD+('InterDisplay-Bold.otf' if __import__('os').path.exists(FD+'InterDisplay-Bold.otf') else 'Inter-Bold.otf')
    while max(ImageFont.truetype(fn,size).getlength(l.replace('*','')) for l in lines)>W-160: size-=2
    f=ImageFont.truetype(FD+'InterDisplay-Bold.otf',size) if __import__('os').path.exists(FD+'InterDisplay-Bold.otf') else ImageFont.truetype(FD+'Inter-Bold.otf',size)
    L=[]
    for l in lines:
        o=[];c=False
        for i,p in enumerate(l.split('*')):
            if p: o.append((p,i%2==1))
        L.append(o)
    lh=int(size*1.08); h=lh*len(L); im=Image.new('RGBA',(W,h+120),(0,0,0,0)); sh=Image.new('L',(W,h+120),0); d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh)
    for i,l in enumerate(L):
        w=sum(f.getlength(p) for p,_ in l); assert w<W-120,(l,w); x=(W-w)/2; y=60+i*lh
        for p,c in l:
            ds.text((x+2,y+5),p,font=f,fill=255); d.text((x,y),p,font=f,fill=(YE if c else WH)+(255,)); x+=f.getlength(p)
    s=sh.filter(ImageFilter.GaussianBlur(12)).point(lambda v:min(255,int(v*1.45))); base=Image.new('RGBA',im.size,(0,0,0,0)); base.putalpha(s.point(lambda v:int(v*.9))); base.alpha_composite(im)
    a=np.asarray(base).astype(np.float32); al=a[...,3:]/255; y0=int(cy-h/2-60); return y0,a[...,:3]*al,1-al
def frames(s,n):
    k,t=s[:2]; z,cx,cy=(s[2:] if len(s)>2 else (1,.5,.5)); f=A[k]
    vf=f"fps={F},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    if z!=1: vf=f"fps={F},scale={int(W*z/2)*2}:{int(H*z/2)*2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})*{cy}"
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(t),'-i',f,'-an','-frames:v',str(n),'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    a=np.frombuffer(b.stdout,np.uint8).reshape(-1,H,W,3); assert len(a)==n,(s,len(a),n,b.stderr[-200:]); return a
def build(words,size,cy,upto):   # one line whose words appear in place, one at a time
    y0,c,ia=text([' '.join(words)],size,cy); f=ImageFont.truetype(FD+'InterDisplay-Bold.otf',size); full=f.getlength(' '.join(words)); x=int((W-full)/2+f.getlength(' '.join(words[:upto]))+f.getlength(' ')/2)
    if upto<len(words): c=c.copy(); ia=ia.copy(); c[:,x:]=0; ia[:,x:]=1
    return y0,c,ia
key,out=sys.argv[1:3]; v=V[key]; MN=['My','name','is']
T=[(text(v['hook'],112,v['hy']),0,67),(build(MN,150,v['nz'],1),67,71),(build(MN,150,v['nz'],2),71,77),(build(MN,150,v['nz'],3),77,81),(text(['*Ryan*'],250,v['nz']),81,g(2))]
T+=[(text(l,122,y),g(2+2*i),g(4+2*i)) for i,(l,y) in enumerate(v['lines'])]
T+=[(text(['Run a brand?','DM *STREET*','for a free concept'],116,v['ey']),g(11),N)]
assert len(v['seg'])==len(B)-1
if len(sys.argv)>3:
    S=Image.new('RGB',(12*150,2*267))
    for i,s in enumerate(v['seg']):
        n=B[i+1]-B[i]; fr=frames(s,n)[n//2].astype(np.float32).copy(); q=B[i]+n//2
        for (y0,c,ia),a,b in T:
            if a<=q<b: fr[y0:y0+c.shape[0]]=fr[y0:y0+c.shape[0]]*ia+c
        S.paste(Image.fromarray(fr.astype(np.uint8)).resize((150,267)),(i%12*150,i//12*267))
    S.save(out); sys.exit()
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',str(T0),'-t',str(N/F),'-i',P+'nm/src/rec.mp4','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af',f'afade=t=in:d=0.01,afade=t=out:st={N/F-.02}:d=0.02,aresample=48000','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE)
q=0
for i,s in enumerate(v['seg']):
    for fr in frames(s,B[i+1]-B[i]):
        fr=fr.copy()
        for (y0,c,ia),a,b in T:
            if a<=q<b: r=fr[y0:y0+c.shape[0]].astype(np.float32); fr[y0:y0+c.shape[0]]=(r*ia+c).astype(np.uint8)
        e.stdin.write(fr.tobytes()); q+=1
e.stdin.close(); e.wait(); print(key,q)
