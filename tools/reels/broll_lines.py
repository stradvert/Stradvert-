# nine b-roll text posts. python3 br.py <B1..D3> out.mp4 [prev]
src=open('mk2.py').read(); exec(src[:src.index('# beat grid')]); exec(src[src.index('def text('):src.index('def build(')])
import librosa
A.update(koa=R+'big_koala.mp4',car=K+'ryan_car.mp4',hol=R+'la_IMG5980_2ns.mp4',sun=R+'ist_5855.mp4')
# clip, start, seconds, line, bracket, text centre y, track, track start
J=dict(
 B1=(('hol',2.9),7.4,['Media buyers in *week three*','of the same creative'],'(send help, or a stranger)',285,'476',20),
 B2=(('br2',0.0),6.0,['Me telling the founder the','*ugly ad* is the one winning'],'(it was filmed on a pavement)',345,'166',4),
 B3=(('car',9.0),7.6,['When the creator sends another','*ring light* testimonial'],'(the ad account has seen enough)',280,'299',15),
 C1=(('pan',137.0),7.5,['Some media buyers will','fight for the *weird ad*'],'(send this to yours)',330,'868',20),
 C2=(('honey4_962',73.0),7.5,['Some founders let the','*customer* do the talking'],'(they tend to win)',1390,'337',15),
 C3=(('jps',891.6),7.5,['Some clients send','the *dashboard* without','being asked'],'(keep those ones)',385,'262',15),
 D1=(('ryanraws_66',0.2),9.0,["Twenty no's for *one yes*"],'(that one yes is the ad)',1420,'192',15),
 D2=(('hty',728.2),9.0,['*Stranger* by stranger'],"(that's how the account gets built)",330,'192',62),
 D3=(('su2',6.75),7.2,['Ask *better questions*'],'(get better ads)',300,'323',35))
k,out=sys.argv[1:3]; J['B1b']=J['B1'][:5]+('518',20)
J['D3a']=J['D3'][:5]+('869',30); J['D3b']=J['D3'][:5]+('22',54); J['D3c']=J['D3'][:5]+('412',30)
J['D3e']=J['D3'][:5]+('592',84); J['E1']=(('sun',5.72),7.0,["Some founders never hear","that they're *doing well*"],'(send this to one)',330,'592',54)
sp={'E1':.7}.get(k,1); s,d,l1,l2,cy,mu,ms=J[k]; n=round(d*F)
S1=92 if len(l1)==1 else 80; h1=int(S1*1.08)*len(l1)
T=[text(l1,S1,cy-34),text([l2],54,cy-34+h1/2+58)]
def put(f):
    f=f.astype(np.float32)
    for y,a,ia in T: f[y:y+len(a)]=f[y:y+len(a)]*ia+a
    return f.clip(0,255).astype(np.uint8)
if len(sys.argv)>3:
    B=[put(frames(s,1)[0])]+[put(frames((s[0],s[1]+t*sp),1)[0]) for t in (d*.5,d-.1)]
    Image.fromarray(np.hstack(B)).resize((810,480)).save(out); sys.exit()
y,_=librosa.load(P+f'mxk/{mu}.mp3',sr=22050,offset=ms,duration=d+4); on=librosa.onset.onset_strength(y=y,sr=22050); _,b=librosa.beat.beat_track(onset_envelope=on,sr=22050,units='frames'); b=[x for x in b if x*512/22050<3.4]
q=ms+(librosa.frames_to_time(max(b,key=lambda x:on[x]),sr=22050)-.02 if b else 0)
r=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',f'{q:.3f}','-t',f'{n/F:.3f}','-i',P+f'mxk/{mu}.mp3','-map','0:v','-map','1:a','-af',f'afade=t=in:d=0.03,afade=t=out:st={n/F-.25:.3f}:d=0.25,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000','-c:v','libx264','-preset','medium','-crf','16','-maxrate','25M','-bufsize','50M','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',f'{n/F:.3f}','-movflags','+faststart',out],stdin=subprocess.PIPE)
v=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(s[1]),'-i',A[s[0]],'-an','-frames:v',str(n),'-vf',f"setpts=PTS/{sp},fps={F},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
for i in range(n): r.stdin.write(put(np.frombuffer(v.stdout.read(W*H*3),np.uint8).reshape(H,W,3)).tobytes())
r.stdin.close(); assert r.wait()==0; print(k,n,round(q,2))
