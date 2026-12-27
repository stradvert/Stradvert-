# laptop flex posts: python3 lp.py <lead|reach> out.mp4 [prev]
src=open('mk2.py').read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('def build(')])
k,out=sys.argv[1:3]; AS,D=.36,7.1; N=round(D*F)
J=dict(lead=(R+'ist_5844.mp4',4.2,(1240,2204,300,1190),"curves=master='0/0.01 0.12/0.2 0.35/0.5 0.7/0.82 1/1'",
             ['Some brands have a','winning ad and *10 more*','ready for when it dies'],1330,['Run a brand? DM STREET','for a free concept'],5.3),
       reach=(R+'ist_5840.mp4',.4,(810,1440,250,236),"curves=master='0/0 0.25/0.24 0.75/0.78 1/1'",
             ['Some founders have a','profitable business and','*8 hours of sleep*'],1385,None,0))
f0,s0,(cw,ch,cx,cy0),gr,l1,ty,l2,t2=J[k]
T=[text(l1,74,ty)]; T2=T+([text(l2,46,ty+192)] if l2 else [])
def put(f,t):
    f=f.astype(np.float32)
    for y,a,ia in (T2 if t>=t2 else T): f[y:y+len(a)]=f[y:y+len(a)]*ia+a
    return f.clip(0,255).astype(np.uint8)
vf=f"fps={F},crop={cw}:{ch}:{cx}:{cy0},scale={W}:{H}:flags=lanczos,{gr}"
def dec(ss,n): return subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','3','-ss',f'{ss:.3f}','-i',f0,'-an','-frames:v',str(n),'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
rd=lambda p: np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
if len(sys.argv)>3:
    Image.fromarray(np.hstack([put(rd(dec(s0+t,1)),t) for t in (0,3.9,6.8)])).resize((1620,960)).save(out); sys.exit()
r=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',str(AS),'-t',str(D),'-i','ref27/src.wav','-map','0:v','-map','1:a','-af',f'afade=t=in:d=0.02,afade=t=out:st={D-.08}:d=0.08,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-c:v','libx264','-preset','medium','-crf','16','-maxrate','25M','-bufsize','50M','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',f'{N/F:.3f}','-movflags','+faststart',out],stdin=subprocess.PIPE)
v=dec(s0,N)
for i in range(N): r.stdin.write(put(rd(v),i/F).tobytes())
r.stdin.close(); assert r.wait()==0; print(k,N)
