import subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P='/tmp/claude-0/s/309832187677/scratchpad/'; R=P+'sam/raw/'; K=P+'nm/k/'
W,H,F=1080,1920,30; FD='/usr/share/fonts/opentype/inter/'; YE=(249,237,30); WH=(255,255,255)
T0=2.223; N=391
A=dict(jps=R+'big_jpstreet.mp4',hty=R+'big_honeytry.mp4',h3=R+'big_honey3.mp4',pan=R+'big_panda.mp4',su1=R+'big_suavs1.mp4',su2=R+'big_suavs2.mp4',lm5=R+'L_m5.mp4',noi=R+'x_noise.mp4',dan=R+'fun_DanceyBroll_miA.mp4',cam=K+'camden.mp4',brd=K+'brum_beard.mp4',br1=K+'ryan_brum1.mp4',br2=K+'ryan_brum2.mp4',br3=K+'ryan_brum3.mp4',shed=K+'ryan_shed.mp4',bh2=P+'bh/2.mp4',e1=P+'la/r/1p.mov',e3=P+'la/r/3p.mov')
import glob,os
A.update({os.path.basename(f)[:-4]:f for f in glob.glob(K+'*.mov')})
# (source, start, zoom, centre x, centre y)
B=[0,54,109,149,179,209,269]+[269+5*i for i in range(1,12)]+[329,N]
V={
'focus':dict(hook=['Meet your new','*focus group*'],hy=1330,end=['DM me','*your brand*'],ey=1290,seg=[('cam',25.18),('cam',4.55),('cam',9.75),('h3',343.7),('bh2',37.0),('cam',1.3),
  ('jps',1197.4),('su2',96.8),('pan',32.9),('hty',556.5),('bh2',48.6),('su1',340.5),('lm5',29.8),('br3',5.55),('pan',603.9),('jps',573),('brd',3.4),('hty',432.7),('cam',37.4)]),
'meeting':dict(hook=['This is what a','*marketing meeting*','looks like'],hy=1290,end=["That's",'*street ads*'],ey=300,seg=[('dan',1.5,1.45,.5,.36),('jps',1198.15,1.25,.5,.62),('pan',20.05),('jps',1042.0,1.3,.6,.62),('e1',1.25),('lm5',31.3,1.2,.55,.4),
  ('cam',6.0),('h3',186.6),('br2',3.0),('su2',62.7),('pan',47.1),('hty',681.5),('bh2',35.6),('shed',29.1),('su1',154.5),('jps',354.1),('cam',17.2),('pan',122.9),('jps',764.4)]),
'beatbox':dict(hook=["You're about to hire",'*a beatboxer*'],hy=1290,end=['Follow for','*street ads*'],ey=330,seg=[('noi',14.95,1.2,.5,.42),('br3',11.1),('brd',2.6,1.25,.6,.5),('hty',929.8),('e3',2.72),('cam',28.7),
  ('cam',10.55),('jps',197.7),('su2',37.1),('pan',131.3),('lm5',24.4),('jps',103.85),('hty',333.3),('cam',12.6),('su1',210.5),('bh2',66.7),('h3',95.8),('jps',729.5),('shed',31.3)]),
'close':dict(hook=['She let a stranger','*do this*'],hy=420,end=['DM me','*your brand*'],ey=420,seg=[('eyepics_490',76.4),('adforme_506',4.4),('ryanraws_66',2.4),('adforme_198',14.2),('raws2_101',24.5),('ryanraws_1850',60),
  ('eyepics_52',6.2),('raws2_0',1.2),('honey4_516',8),('ryanraws_1104',8.3),('honey4_962',74.6),('eyepics_340',15.7),('adforme_60',3),('ryanraws_1238',6),('raws2_158',6.2),('honey4_464',6),('ryanraws_1300',55.4),('ryanraws_1464',8),('eyepics_490',89.5)]),
'head':dict(hook=['Your new','*head of marketing*'],hy=1290,end=["That's",'*street ads*'],ey=1560,seg=[('honey4_464',29.5,1.3,.75,.6),('honey4_276',7.3),('honey4_584',.6),('adforme_198',26.0),('raws2_158',10.6),('eyepics_611',9),
  ('raws2_101',13),('eyepics_128',15),('ryanraws_66',20),('honey4_962',34.5),('adforme_466',3),('eyepics_340',39.7),('ryanraws_1850',85),('honey4_128',7.6),('ryanraws_854',4),('eyepics_490',75),('ryanraws_1300',92),('raws2_20',3),('ryanraws_1300',122.0)]),
'nine':dict(hook=['This is my','*9 to 5*'],hy=1290,end=['Follow for','*street ads*'],ey=1500,seg=[('adforme_466',6),('adforme_14',4.1),('honey4_464',1.2),('ryanraws_40',.9),('honey4_128',10.3),('eyepics_128',3),
  ('ryanraws_1104',12),('ryanraws_1238',20),('eyepics_208',18-14.0),('raws2_66',6),('ryanraws_1850',40),('eyepics_490',45.5),('honey4_962',9.9),('ryanraws_1464',20),('eyepics_340',23.5),('honey4_516',20),('adforme_14',10.5),('ryanraws_854',8),('raws2_158',16.2)])}
MID=[(['My'],57,64),(['name'],64,72),(['is'],72,84),(['*Ryan*'],84,109),(['I stop *strangers*'],109,149),(['*anywhere*'],149,179),(['this *close*'],179,209)]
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
    s=sh.filter(ImageFilter.GaussianBlur(12)).point(lambda v:min(255,int(v*1.15))); base=Image.new('RGBA',im.size,(0,0,0,0)); base.putalpha(s.point(lambda v:int(v*.8))); base.alpha_composite(im)
    a=np.asarray(base).astype(np.float32); al=a[...,3:]/255; y0=int(cy-h/2-60); return y0,a[...,:3]*al,1-al
def frames(s,n):
    k,t=s[:2]; z,cx,cy=(s[2:] if len(s)>2 else (1,.5,.5)); f=A[k]
    vf=f"fps={F},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    if z!=1: vf=f"fps={F},scale={int(W*z/2)*2}:{int(H*z/2)*2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})*{cy}"
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(t),'-i',f,'-an','-frames:v',str(n),'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    a=np.frombuffer(b.stdout,np.uint8).reshape(-1,H,W,3); assert len(a)==n,(s,len(a),n,b.stderr[-200:]); return a
key,out=sys.argv[1:3]; v=V[key]
T=[(text(v['hook'],112 if len(v['hook'])<3 else 104,v['hy']),0,54)]+[(text(l,150 if b<109 else 118,1290),a,b) for l,a,b in MID]+[(text(['and get them talking','about *your brand*'],104,300 if key=='meeting' else 1330),209,269),(text(v['end'],138,v['ey']),329,N)]
if len(sys.argv)>3:   # preview sheet
    S=Image.new('RGB',(19*103,184*1)); 
    for i,s in enumerate(v['seg']):
        n=B[i+1]-B[i]; fr=frames(s,n)[n//2].astype(np.float32).copy(); g=B[i]+n-2
        for (y0,c,ia),a,b in T:
            if a<=g<b: fr[y0:y0+c.shape[0]]=fr[y0:y0+c.shape[0]]*ia+c
        S.paste(Image.fromarray(fr.astype(np.uint8)).resize((103,184)),(i*103,0))
    S.save(out); sys.exit()
e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',str(T0),'-t',str(N/F),'-i',P+'nm/src/rec.mp4','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af',f'afade=t=in:d=0.01,afade=t=out:st={N/F-.02}:d=0.02,aresample=48000','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE)
g=0
for i,s in enumerate(v['seg']):
    for fr in frames(s,B[i+1]-B[i]):
        fr=fr.copy()
        for (y0,c,ia),a,b in T:
            if a<=g<b: r=fr[y0:y0+c.shape[0]].astype(np.float32); fr[y0:y0+c.shape[0]]=(r*ia+c).astype(np.uint8)
        e.stdin.write(fr.tobytes()); g+=1
e.stdin.close(); e.wait(); print(key,g)
