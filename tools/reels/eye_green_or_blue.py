# Eye colour argument, unused pier interview. Run in the scratchpad: python3 eye_green_or_blue.py out.mp4
# Needs la/1.mp4, la/r/1p.mov (phone) and la/r/1v.mp4 (app video), all numbered 1 in the same Drive folder.
import sys, os, subprocess, numpy as np
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'eye_unique_one.py')).read(); exec(src[:src.index("APP=S+")])
E=S+'la/1.mp4'; T='/dev/shm/eyegb'
def both(a,b): return (a[0]*(1-b[1])+b[0]*b[1], np.maximum(a[1],b[1]))
def say(a,d,n,level=.16):
    out=np.zeros(round(n*SR/F),np.float32)
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(d),'-i',E,'-vn','-ac','1','-ar',str(SR),'-af','highpass=f=95','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(p,np.float32).copy()[:len(out)]; r=np.abs(x); x*=min(6,level/(np.sqrt((x[r>r.max()*.1]**2).mean())+1e-9))
    w=int(.012*SR); x[:w]*=np.linspace(0,1,w); x[-w:]*=np.linspace(1,0,w); out[:len(x)]=x; return out
hook=both(card('Are her eyes\n*green* or *blue?*',220,76),card('*Wait for the picture at the end*',432,48)); run=card('*Green* or *blue?*',250,80); eye=card('*Her* eye',230,96)
SQ=f'scale={W}:{W}:flags=lanczos,pad={W}:{H}:0:420:black'
cta=both(card('We filmed this as an ad\nfor a *mobile app*',1530,62),card('Want the same for yours?\nDM *STREET*',1700,66))
# (picture, start, length, filter, [(sound start, length, level)], [(caption from, to, text, y)], title)
SEG=[
 (E,74.13,3.83,crop(1.18,.53,.48),[(74.13,3.83,.16)],[(0,.74,'Let me double check',1370),(.74,2.14,"They're *not green* though,\nthey're like *blue*",1370),(2.17,3.83,"Well, we'll see.\nWe're about to *find out*",1370)],hook),
 (E,58.74,2.30,crop(1.0,.5,.5),[(58.74,2.30,.16)],[(0,2.30,"So what colour eyes would\nyou say you've got?",1370)],run),
 (E,61.12,1.84,crop(1.12,.56,.48),[(61.12,1.84,.16)],[(0,1.84,'It *depends on the light*',1370)],run),
 (E,62.96,1.14,crop(1.70,.76,.49),[(62.96,1.14,.16)],[(0,1.14,'Blue, green, *grey*',1370)],run),
 (E,40.93,2.01,crop(1.05,.5,.48),[(40.93,2.01,.16)],[(0,2.01,"You've got to open your eyes\n*wide* as you can",1370)],run),
 (S+'la/r/1p.mov',1.30,1.72,f'scale={W}:{H}',[(46.71,1.72,.16)],[(0,.9,'So *look at me*',1370),(1.16,1.72,'Oh *wow*',1370)],run),
 (E,94.74,2.40,crop(1.14,.50,.50),[(94.74,2.40,.16)],[(0,2.40,'This is your *beautiful*\nepic Eye Pic',1370)],run),
 (S+'la/r/1v.mp4',1.50,6.50,SQ,[(104.2,.70,.02),(107.56,2.32,.16),(103.7,3.48,.02)],[(.74,1.76,"There's a *lot of brown* in there",1540),(1.78,3.02,"Yeah, there's *all sorts* of colours",1540)],eye)]
out=sys.argv[1]; au=[]
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',T+'.v.mp4'],stdin=subprocess.PIPE)
for k,(s,a,d,vf,sounds,caps,title) in enumerate(SEG):
    n=round(d*F); x=np.concatenate([say(p,q,round(q*F),l) for p,q,l in sounds]); b=np.zeros(round(n*SR/F),np.float32); m=min(len(x),len(b)); b[:m]=x[:m]; au.append(b)
    cc=[(p,q,card(t,y,64)) for p,q,t,y in caps]
    for i,fr in enumerate(vid(s,a,n,vf)):
        t=i/F; g=fr.astype(np.float32)
        for rgb,al in [c for p,q,c in cc if p<=t<q]+[title]+([cta] if k==len(SEG)-1 and t>=3.05 else []): g=g*(1-al)+rgb*al
        enc.stdin.write(g.astype(np.uint8).tobytes())
enc.stdin.close(); assert enc.wait()==0
np.tanh(np.concatenate(au)*1.05).astype(np.float32).tofile(T+'.f32')
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',T+'.v.mp4','-f','f32le','-ar',str(SR),'-ac','1','-i',T+'.f32','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
os.remove(T+'.v.mp4'); os.remove(T+'.f32'); print('done')
