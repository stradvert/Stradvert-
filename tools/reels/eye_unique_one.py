# Eye colour variation from unused footage. Run in the scratchpad: python3 eye_unique_one.py out.mp4
# Needs eyesrc/e4.mp4 (Drive "eyepic 4 final"), e4v/phone.mov and e4v/app.mp4 ("Eyepic 4 phone" and "app video").
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/s/309832187677/scratchpad/'; E=S+'eyesrc/e4.mp4'; F,W,H,SR=30,1080,1920,48000
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def card(txt,y,size=72):
    f=ImageFont.truetype(FONT,size); im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); hi=False
    for line in txt.split('\n'):
        parts=[]
        for i,s in enumerate(line.split('*')):
            if i: hi=not hi
            if s: parts.append((s,hi))
        x=(W-sum(d.textlength(s,font=f) for s,_ in parts))/2
        for s,h in parts:
            d.text((x,y),s,font=f,fill=(255,222,40) if h else 'white',stroke_width=7,stroke_fill='black'); x+=d.textlength(s,font=f)
        y+=int(size*1.25)
    a=np.array(im).astype(np.float32); return a[...,:3], a[...,3:]/255
def crop(z,cx,cy):
    w,h=int(W/z)//2*2,int(H/z)//2*2
    x=min(W-w,max(0,int(cx*W-w/2))); y=min(H-h,max(0,int(cy*H-h/2)))
    return f'crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos'
def vid(src,a,n,vf):
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-i',src,'-vf',f'{vf},fps={F}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,H,W,3)
    return list(fr)+[fr[-1]]*(n-len(fr))
def snd(src,a,d,n):
    out=np.zeros(round(n*SR/F),np.float32)
    if src:
        p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(d),'-i',src,'-vn','-ac','1','-ar',str(SR),'-af','highpass=f=95','-f','f32le','-'],capture_output=True,check=True).stdout
        x=np.frombuffer(p,np.float32).copy()[:len(out)]
        r=np.abs(x); g=min(6,.16/(np.sqrt((x[r>r.max()*.1]**2).mean())+1e-9)); x*=(1.6 if a==69.20 else g)
        w=int(.012*SR); x[:w]*=np.linspace(0,1,w); x[-w:]*=np.linspace(1,0,w); out[:len(x)]=x
    return out
top=card('What colour are\n*his* eyes?',250,80); HOOK=card('The biggest transformation\nI\'ve ever seen',230,72); HIS=card('*His* eye',230,96); BEF=card('Just *brown?*',230,96)
APP=S+'e4v/app.mp4'; SQ=f'scale={W}:{W}:flags=lanczos,pad={W}:{H}:0:420:black'
# video source, start, length, filter, sounds [(start,length)], captions (time in the segment, caption y), title
def at(t0,l): return [(s-t0,e-t0,t,1370) for s,e,t in l]
SEG=[
 (APP,1.25,0.70,SQ,[(131.40,0.70)],[(0,0.7,"That's actually *really mad*",1520)],BEF),
 (APP,2.10,1.90,'setpts=(PTS-STARTPTS)/1.35,'+SQ,[(132.10,0.52),(128.36,1.38)],[(0,0.5,"That's actually *really mad*",1520),(0.55,1.9,"That's *so cool*",1520)],HOOK),
 (E,44.60,1.60,crop(1.22,.55,.55),[(44.60,1.60)],at(44.60,[(44.62,46.20,'What colour would you\nsay your eyes are?')]),top),
 (E,46.73,2.82,crop(1.22,.45,.55),[(46.73,2.82)],at(46.73,[(46.73,49.30,'I feel like they *change*\nin certain lights')]),top),
 (E,49.55,2.50,crop(1.70,.39,.40),[(49.55,2.50)],at(49.55,[(49.80,52.05,'Like a very *light brown*')]),top),
 (E,67.15,1.87,crop(1.40,.55,.57),[(67.15,1.87)],at(67.15,[(67.15,68.15,'Proper *wide*, mate'),(68.15,69.02,'just look at me')]),top),
 (S+'e4v/phone.mov',0,1.20,f'scale={W}:{H}',[(69.20,1.20)],[],top),
 (APP,1.20,3.65,SQ,[(120.22,2.95)],[(0,1.55,'This is your *epic eye pick*',1520),(2.05,2.95,"Oh, that's *cool*",1520)],HIS),
 (E,123.30,3.86,crop(1.28,.50,.54),[(123.30,3.86)],at(123.30,[(123.34,125.80,'You got some *orange* in there'),(125.80,127.16,"I don't think I've ever\nseen *that one* before")]),None),
 (E,139.74,4.00,crop(1.36,.55,.60),[(139.74,1.34)],[(0,1.34,'That might be the *most\nunique one* I\'ve got',1370),(1.34,2.6,'This was us filming an ad\nfor a *mobile app*',1370),(2.6,4.0,'Want the same for yours?\nDM *STREET*',1370)],None),
]
out=sys.argv[1]; au=[]; enc=None
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out+'.v.mp4'],stdin=subprocess.PIPE)
for src,a,d,vf,sounds,caps,title in SEG:
    n=round(d*F); parts=[snd(E,aa,ad,round(ad*F)) for aa,ad in sounds]; x=np.concatenate(parts); buf=np.zeros(round(n*SR/F),np.float32); m=min(len(x),len(buf)); buf[:m]=x[:m]
    if src.endswith('phone.mov'): buf*=.25
    au.append(buf)
    cc=[(s,e,card(t,y,66)) for s,e,t,y in caps]
    for i,fr in enumerate(vid(src,a,n,vf)):
        t=i/F; layers=[c for s,e,c in cc if s<=t<e]+([title] if title else [])
        if layers:
            g=fr.astype(np.float32)
            for rgb,al in layers: g=g*(1-al)+rgb*al
            fr=g.astype(np.uint8)
        enc.stdin.write(fr.tobytes())
enc.stdin.close(); assert enc.wait()==0
np.tanh(np.concatenate(au)*1.05).astype(np.float32).tofile(out+'.f32')
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',out+'.v.mp4','-f','f32le','-ar',str(SR),'-ac','1','-i',out+'.f32','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
import os; os.remove(out+'.v.mp4'); os.remove(out+'.f32'); print('done')
