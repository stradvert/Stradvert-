import subprocess,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P='/tmp/claude-0/s/309832187677/scratchpad/'; R=P+'sam/raw/'; K=P+'nm/k/'; W,H=1080,1920; FD='/usr/share/fonts/opentype/inter/'; YE=(249,237,30)
A=dict(jps=R+'big_jpstreet.mp4',hty=R+'big_honeytry.mp4',h3=R+'big_honey3.mp4',pan=R+'big_panda.mp4',su1=R+'big_suavs1.mp4',su2=R+'big_suavs2.mp4',lm5=R+'L_m5.mp4',noi=R+'x_noise.mp4',dan=R+'fun_DanceyBroll_miA.mp4',alt=R+'fun_Alternativeintro_cdw.mp4',hi=R+'fun_Highfive_Dv5.mp4',san=R+'sup_Santarunstomeeta_Prh.mp4',sac=R+'sup_IMG0551_sKl.mp4',scr=R+'pov_D0325555118D4E9A_B93.mp4',lau=R+'pov_D5B8E925FC3D4237_b6b.mp4',cam=K+'camden.mp4',brd=K+'brum_beard.mp4',br1=K+'ryan_brum1.mp4',br3=K+'ryan_brum3.mp4',shed=K+'ryan_shed.mp4',bh2=P+'bh/2.mp4',bh3=P+'bh/3.mp4',bh4=P+'bh/4.mp4',e1=P+'la/r/1p.mov',e3=P+'la/r/3p.mov',b4=P+'la/r/b4p.mov',la1=P+'la/1.mp4',la2=P+'la/2.mp4',la3=P+'la/3.mp4')
G,T,Q=(3,3,6),(6,6),(3,3,3,3)
B=[ # one row per beat
(T,('scr',2.52),('cam',26.5)),(G,('lau',3.25),('pan',424.5,1.6,.72,.45),('su1',341.2)),(G,('cam',1.6,1.45,.62,.5),('b4',2.4),('cam',6.7)),(T,('pan',21.1,1.6,.62,.5),('brd',2.6,1.5,.58,.5)),
(G,('e1',1.35),('bh3',30.1),('e1',2.3)),(G,('bh4',34.0),('e3',2.7),('e3',3.3)),(G,('bh2',37.4),('lm5',29.8,1.6,.62,.42),('bh3',40.9)),(T,('bh2',66.7),('scr',3.9)),
(G,('cam',4.6),('jps',1197.4,1.5,.45,.5),('br3',5.6)),(G,('h3',187.25),('noi',16.9,1.35,.5,.42),('hty',315.2)),(G,('shed',29.1),('jps',766.9,1.3,.5,.5),('hty',874.35,1.3,.6,.42)),(T,('su2',45,1.5,.55,.52),('cam',17.2,1.3,.55,.5)),
(G,('pan',33.2),('dan',1.5,1.45,.5,.5),('sac',8.8)),(G,('alt',1.5,1.6,.6,.45),('pan',279.0,1.4,.45,.5),('pan',598.6,1.5,.5,.6)),(G,('pan',414.9,1.4,.5,.5),('dan',3.5,1.7,.7,.45),('pan',701,1.5,.6,.55)),(Q,('e1',2.55),('cam',25.6),('scr',2.95),('e3',3.45)),
((12,),('su2',154.15)),(G,('su2',85,1.4,.55,.5),('hty',320.9,1.4,.5,.5),('su2',96.8,1.4,.5,.5)),(G,('pan',686.5,1.5,.6,.55),('h3',255,1.4,.5,.5),('san',1.3)),(T,('jps',1042,1.35,.55,.6),('h3',343.7,1.2,.5,.4)),
(G,('la3',40,1.5,.45,.5),('hty',437,1.5,.55,.55),('cam',10.4,1.3,.55,.5)),(G,('h3',160,1.35,.55,.5),('jps',641,1.5,.55,.52),('hty',929.8,1.5,.5,.52)),(G,('la1',90,1.2,.5,.5),('su1',155,1.2,.5,.45),('pan',131,1.4,.6,.55)),(T,('su1',333.3,1.6,.45,.45),('hty',345,1.4,.5,.5)),
(G,('san',3.2),('pan',512,1.4,.6,.5),('su1',340.6)),(G,('la2',45,1.4,.45,.5),('jps',570,1.4,.5,.5),('bh4',24)),(G,('cam',28.8,1.3,.5,.45),('lau',3.6),('su2',155.05)),(Q,('noi',30,1.4,.5,.45),('h3',346,1.4,.4,.45),('br1',.6,1.3,.5,.5),('su2',156.3,1.3,.5,.5)),
((6,3,3),('la2',36.85,1.35,.45,.35),('cam',25.2),('e1',1.7)),((12,),('la2',37.15,1.35,.45,.4)),((6,3,3),('la2',37.85,1.35,.42,.6),('cam',2.6,1.45,.62,.5),('lau',2.95)),
((48,),('cam',37.5))]
IN=156
seg=[('jps',197.42,41,1.7,.48,.55),('jps',200.14,26,2.1,.57,.52),('hty',95.6,IN-67,1.25,.5,.6)]; S=[]; f0=0
for k,t,n,z,x,y in seg: S.append((f0,n,k,t,z,x,y,False)); f0+=n
for b,row in enumerate(B):
    assert sum(row[0]) in(12,48),b; assert len(row[0])==len(row)-1,b
    for n,s in zip(row[0],row[1:]): S.append((f0,n,s[0],s[1],*(s[2:] if len(s)>2 else (1,.5,.5)),b<16)); f0+=n
N=f0
def get(s):
    g,n,k,t,z,x,y,bw=s; w,h=int(round(W*z/2)*2),int(round(H*z/2)*2); cx=int(np.clip(x*w-W/2,0,w-W)); cy=int(np.clip(y*h-H/2,0,h-H))
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(t),'-i',A[k],'-an','-frames:v',str(n),'-vf',f'fps=30,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:{cx}+(iw-{w})/2:{cy}+(ih-{h})/2','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    a=np.frombuffer(r.stdout,np.uint8).reshape(-1,H,W,3); assert len(a)==n,(s,len(a),r.stderr[-200:])
    if bw:
        l=(a@np.array([.35,.5,.15],np.float32))/255; lo,hi=np.percentile(l[0,::8,::8],[2,98]); l=np.clip((l-lo)/max(.35,hi-lo),0,1); l=l*l*(3-2*l)*.75+l*.25; a=np.repeat((l*255).astype(np.uint8)[...,None],3,3)
    return a
def text(L,size,cy):
    fn=ImageFont.truetype(FD+('InterDisplay-Bold.otf' if os.path.exists(FD+'InterDisplay-Bold.otf') else 'Inter-Bold.otf'),size); lh=int(size*1.08); h=lh*len(L); im=Image.new('RGBA',(W,h+120)); sh=Image.new('L',im.size); d=ImageDraw.Draw(im); e=ImageDraw.Draw(sh)
    for i,l in enumerate(L):
        p=[(q,j%2) for j,q in enumerate(l.split('*')) if q]; w=sum(fn.getlength(q) for q,_ in p); assert w<W-120,(l,w); x=(W-w)/2
        for q,c in p: e.text((x+2,65+i*lh),q,font=fn,fill=255); d.text((x,60+i*lh),q,font=fn,fill=(YE if c else (255,)*3)+(255,)); x+=fn.getlength(q)
    b=Image.new('RGBA',im.size); b.putalpha(sh.filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(min(255,v*1.15)*.8))); b.alpha_composite(im); a=np.asarray(b).astype(np.float32); al=a[...,3:]/255
    return int(cy-h/2-60),a[...,:3]*al,1-al
X=[(text(['Ad creatives'],130,1130),0,67),(text(['*No.*'],210,1300),45,67),(text(['Chad creatives'],130,1130),67,IN),(text(['*Yes.*'],210,1300),98,IN),
(text(['"What about if it','earned you money?"'],72,1560),2,41),(text(['"No, never."'],72,1560),45,67),(text(['"Would you be','down to try?"'],72,1560),68,95),(text(['"Yeah, okay,',"let's try it.\""],72,1560),98,IN),
(text(['Chad creatives'],130,1130),N-46,N),(text(['*Yes.*'],210,1300),N-36,N)]
def put(fr,g):
    fr=fr.copy()
    for (y,c,i),a,b in X:
        if a<=g<b: fr[y:y+len(c)]=(fr[y:y+len(c)]*i+c).astype(np.uint8)
    return fr
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex:
        if sys.argv[1]=='sheet':
            c=15; rows=(len(S)+c-1)//c; O=Image.new('RGB',(c*126,rows*224))
            for i,(s,a) in enumerate(zip(S,ex.map(lambda s:get(s)[-1],S))): O.paste(Image.fromarray(put(a,s[0]+s[1]-1)).resize((126,224)),(i%c*126,i//c*224))
            O.save(sys.argv[2],quality=88); print(len(S),N,N/30)
        else:
            e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','mixf.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-maxrate','28M','-bufsize','40M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-shortest','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
            for j in range(0,len(S),6):
                for s,a in zip(S[j:j+6],ex.map(get,S[j:j+6])):
                    for i,fr in enumerate(a): e.stdin.write(put(fr,s[0]+i).tobytes())
            e.stdin.close(); e.wait(); print('done',N)
