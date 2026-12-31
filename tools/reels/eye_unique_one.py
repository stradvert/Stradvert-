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
top=card('What colour are\n*his* eyes?',250,80)
# source, start, length, picture filter, sound (src,start,length), captions in source time, top text on
SEG=[
 (E,123.30,3.86,crop(1.28,.50,.54),(E,123.30,3.86),[(123.34,125.80,'You got some *orange* in there'),(125.80,127.16,"I don't think I've ever\nseen *that one* before")],True),
 (E,44.60,7.45,crop(1.22,.55,.55),(E,44.60,7.45),[(44.62,46.15,'What colour would you\nsay your eyes are?'),(46.18,46.72,"I don't know"),(46.74,49.30,'I feel like they *change*\nin certain lights'),(49.80,52.05,'Like a very *light brown*')],True),
 (E,67.15,1.87,crop(1.40,.55,.57),(E,67.15,1.87),[(67.15,68.15,'Proper *wide*, mate'),(68.15,69.02,'just look at me')],True),
 (S+'e4v/phone.mov',0,1.35,f'scale={W}:{H}',(E,69.20,1.35),[],True),
 (S+'e4v/app.mp4',0,4.85,f'scale={W}:{W}:flags=lanczos,pad={W}:{H}:0:420:black',(E,119.00,4.15),[(120.25,121.75,'This is your *epic eye pick*'),(122.30,123.15,"Oh, that's *cool*")],False),
 (E,131.40,5.20,crop(1.36,.62,.61),(E,131.40,1.25),[(131.42,132.65,"That's actually *really mad*"),(132.70,134.60,'This was us filming an ad\nfor a *mobile app*'),(134.60,137.0,'Want the same for yours?\nDM *STREET*')],False),
]
out=sys.argv[1]; au=[]; enc=None
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out+'.v.mp4'],stdin=subprocess.PIPE)
for src,a,d,vf,(asrc,aa,ad),caps,showtop in SEG:
    n=round(d*F); au.append(snd(asrc,aa,ad,n))
    base=aa if asrc else a
    cc=[(s,e,card(t,1370 if src!=S+'e4v/app.mp4' else 1520,66)) for s,e,t in caps]
    for i,fr in enumerate(vid(src,a,n,vf)):
        t=base+i/F; layers=[c for s,e,c in cc if s<=t<e]+([top] if showtop else [])
        if src.endswith('app.mp4'): layers.append(card('*His* eye',230,96))
        if layers:
            g=fr.astype(np.float32)
            for rgb,al in layers: g=g*(1-al)+rgb*al
            fr=g.astype(np.uint8)
        enc.stdin.write(fr.tobytes())
enc.stdin.close(); assert enc.wait()==0
np.tanh(np.concatenate(au)*1.05).astype(np.float32).tofile(out+'.f32')
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',out+'.v.mp4','-f','f32le','-ar',str(SR),'-ac','1','-i',out+'.f32','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
import os; os.remove(out+'.v.mp4'); os.remove(out+'.f32'); print('done')
