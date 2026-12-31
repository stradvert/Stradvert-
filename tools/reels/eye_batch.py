# Eye reels from interviews that have never gone out. Run in the scratchpad: python3 eye_batch.py <key> out.mp4
# Needs raw2/{e10,e4,e8,e1314,e9}.mp4 and eyesrc/e3.mp4. Segments are (start,end,[(caption,from,to)],zoom).
# Hook tags tease only: the payoff is always the last thing said.
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/s/309832187677/scratchpad/'; F,W,H,SR=30,1080,1920,48000
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def card(txt,y,size=66):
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
def snd(src,a,d,n,level=.16):
    out=np.zeros(round(n*SR/F),np.float32)
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(d),'-i',src,'-vn','-ac','1','-ar',str(SR),'-af','highpass=f=95','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(p,np.float32).copy()[:len(out)]
    r=np.abs(x); g=min(6,level/(np.sqrt((x[r>r.max()*.1]**2).mean())+1e-9)); x*=g
    w=int(.015*SR); x[:w]*=np.linspace(0,1,w); x[-w:]*=np.linspace(1,0,w); out[:len(x)]=x
    return out
# key: (source, hook tag, running tag, centre x, centre y, segments, quiet tail (start,length))
R={
'rainbow':('raw2/e10','He thinks his eyes\nare *mostly brown*','What colour are\n*his* eyes?',.5,.44,[
 (39.48,40.62,[('What colour eyes do\nyou think you\'ve got?',39.48,40.62)],1.25),
 (42.02,48.02,[('Like mixed between\nbrown and green, I guess',42.02,46.10),('Let\'s find out',46.10,46.80),('*Mostly brown* though',47.14,48.02)],1.5),
 (53.56,55.34,[('Open up as wide as you can',53.56,55.34)],1.35),
 (100.64,103.92,[('This is your *epic Eye Pic*',100.64,102.30),('See the transformation\nright now',102.42,103.92)],1.2),
 (119.46,122.70,[('*Wow*',119.46,119.90),('That\'s you, mate',121.04,121.75),('Yeah, that\'s *crazy*',122.06,122.70)],1.45),
 (125.88,128.94,[('A few *extra colours*',125.98,127.00),('I can see the green\nyou were talking about',127.36,128.94)],1.3),
 (132.14,132.94,[('Man, you\'ve got the\n*whole rainbow*',132.14,132.94)],1.55)],(104.2,3.2)),
'genuine':('raw2/e4','Wait till he sees\n*his own eye*','He\'s never seen it\n*this close*',.5,.45,[
 (9.78,12.52,[('You just need to open your\neyelid *quite wide*',9.78,12.52)],1.02),
 (23.28,25.34,[('That\'s it, that\'s the one mate',23.28,24.64),('Look at me',24.64,25.34)],1.55),
 (83.66,85.30,[('There we go',83.66,83.95),('So here is your *Eye Pic*',84.32,85.30)],1.2),
 (87.76,93.90,[('That\'s actually *crazy*',87.76,88.70),('Yeah, that is',89.18,90.74),('You see all the details\nand everything',91.48,93.14),('*Wow*',93.70,93.90)],1.45),
 (95.16,99.70,[('That\'s impressive',95.16,95.70),('That\'s your *true natural*\neye colour',96.38,99.00),('Yeah man, that\'s *crazy*',99.00,99.70)],1.3)],(25.4,2.65)),
'identity':('raw2/e8','He thinks we\'re taking\n*his identity*','Wait till he\n*sees it*',.5,.45,[
 (46.30,48.48,[('Do you trust me?',46.30,47.16),('Let\'s do it',47.16,48.48)],1.3),
 (49.08,51.76,[('Just get it as wide as you can,\nlook at me',49.08,51.76)],1.55),
 (63.90,66.40,[('Feel like you\'re taking\non *my identity*',64.18,65.66),('It\'s cool though',65.66,66.40)],1.35),
 (88.98,90.20,[('So here\'s your *epic Eye Pic*',88.98,90.20)],1.2),
 (96.66,99.66,[('That\'s *wild*',96.68,97.35),('Keep this, bro',98.22,98.90),('Come on',99.12,99.66)],1.45),
 (100.66,102.76,[('Check this out',100.66,101.16),('So this is his *epic Eye Pic*',101.30,102.76)],1.2),
 (105.14,107.28,[('No, that\'s *hard*',105.16,105.80),('That\'s what I was saying',105.90,106.62),('*That\'s tough*',106.90,107.28)],1.5)],(93.3,3.3)),
'blue':('raw2/e1314','She won\'t be getting\n*blue eyes*','Watch what she gets\n*instead*',.5,.45,[
 (82.50,88.42,[('They\'re not gonna become\nblue like yours',82.50,84.56),('Am I?',85.20,85.45),('Oh yeah, *blue*, yeah',85.45,86.50),('Yeah, they\'re not\ngonna be blue',86.50,88.42)],1.35),
 (77.20,79.60,[('Trust me, it\'s gonna look\na lot *more beautiful*',77.24,79.60)],1.6),
 (90.48,93.00,[('You ready?',90.52,90.80),('So this is your *epic Eye Pic*',90.80,93.00)],1.25),
 (98.56,102.42,[('That\'s really cool actually',98.58,100.00),('*Wow*, that\'s so pretty',100.86,102.42)],1.5)],(95.1,3.4)),
'colours':('raw2/e9','Are his eyes\n*really blue?*','What\'s really\n*in there?*',.5,.45,[
 (52.00,57.62,[('Depends on the day',52.00,53.20),('For me too, depends on the sun',53.45,54.64),('*Mostly blue*, sometimes\na bit greenish',55.04,56.92),('That\'s it man',57.08,57.62)],1.35),
 (145.06,149.20,[('It takes a picture of your eye',145.06,146.90),('and you find out your\n*true eye colour*',146.90,149.20)],1.55),
 (168.70,170.95,[('Your *epic Eye Pic* video',168.72,170.38),('Here you go',170.38,170.95)],1.2),
 (177.30,178.76,[('You like that?',177.34,177.90),('It looks *amazing*',178.18,178.76)],1.5),
 (180.44,185.24,[('So yeah look at that man',180.46,181.72),('You\'ve got all sorts of\n*colours* there',181.72,182.98),('You\'ve got blue, a little bit\nof *yellow*',182.98,184.26),('A little bit of yellow, yeah',184.26,185.24)],1.35)],(171.0,2.75)),
'coasters':('eyesrc/e3','Does her eye colour\nmatch her *personality?*','Wait for her\n*reaction*',.5,.45,[
 (24.90,27.26,[('So does your eye colour\nmatch your *personality?*',24.92,27.26)],1.3),
 (30.30,34.00,[('How so?',30.34,30.70),('I don\'t know',31.26,31.90),('*Fiery*',33.06,33.40),('Yeah?',33.84,34.00)],1.55),
 (49.34,55.48,[('What colour would you say\nyour eye is at the moment?',49.36,51.20),('Green, hazel',51.96,52.72),('It\'s got a bit of everything\ngoing on',53.60,55.48)],1.35),
 (117.08,121.34,[('So here is your *epic Eye Pic*',117.10,119.22),('Oh, that\'s *cool*',120.22,121.34)],1.2),
 (122.98,124.04,[('You\'ve got a bit of\n*everything* in there',123.00,124.04)],1.45),
 (128.10,132.24,[('Send me that picture, please',128.12,129.25),('That looks *fabulous*',129.44,130.05),('That would make\nwonderful *coasters*',130.80,132.24)],1.35)],(121.36,0.75)),
}
key,out=sys.argv[1:3]; src,hook,tag,cx,cy,segs,tail=R[key]; src=S+src+'.mp4'
def stack(a,b): return (a[0]*(1-b[1])+b[0]*b[1], np.maximum(a[1],b[1]))
first=stack(card(hook,230,72),card('*Wait for the reaction*',430,50)); run=card(tag,240,66)
cta=stack(card('We filmed this as an ad\nfor a *mobile app*',1220,66),card('Want the same for yours?\nDM *STREET*',1420,72))
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out+'.v.mp4'],stdin=subprocess.PIPE)
au=[]
def emit(a,d,z,caps,title,level):
    n=round(d*F); au.append(snd(src,a,d,n,level)); cc=[(s-a,e-a,card(t,1370)) for t,s,e in caps]
    for i,fr in enumerate(vid(src,a,n,crop(z,cx,cy))):
        t=i/F; layers=[c for s,e,c in cc if s<=t<e]+[title]
        g=fr.astype(np.float32)
        for rgb,al in layers: g=g*(1-al)+rgb*al
        enc.stdin.write(g.astype(np.uint8).tobytes())
for i,(a,b,caps,z) in enumerate(segs): emit(a,b-a,z,caps,first if i==0 else run,.16)
a,d=tail; n=round(3.3*F); au.append(snd(src,a,min(d,3.3),n,.03))
for fr in vid(src,a,n,crop(1.2,cx,cy)):
    g=fr.astype(np.float32)
    for rgb,al in (run,cta): g=g*(1-al)+rgb*al
    enc.stdin.write(g.astype(np.uint8).tobytes())
enc.stdin.close(); assert enc.wait()==0
np.tanh(np.concatenate(au)*1.05).astype(np.float32).tofile(out+'.f32')
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',out+'.v.mp4','-f','f32le','-ar',str(SR),'-ac','1','-i',out+'.f32','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True)
os.remove(out+'.v.mp4'); os.remove(out+'.f32'); print('done',key)
