import json,cv2,numpy as np,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
D='./'; A=json.load(open('anim.json')); CJ=json.load(open('corn.json')); TL=A['tl']; FR=A['fr']; FPS=15; OFF=326
only=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else None
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; ft=ImageFont.truetype(F,58)
CAP=[(343.2,345.0,"Haha, I'd love to, but I'm a bit limited"),(345.0,346.7,"by the fact that I"),(346.7,348.2,"don't have a physical *body*."),(351.3,352.45,"I'm an *AI*, mate."),(352.45,355.2,"I'm just a bunch of code and weights running on a server."),
(359.7,361.85,"Haha, you're taking the piss now."),(361.85,363.95,"You know exactly what AI is, mate."),(363.95,366.1,"I'm the one you've been chatting with this *whole time*."),(372.1,373.1,"Fair point."),(373.1,374.55,"I'm a bit shy"),(374.55,376.67,"and also, you know, lacking a *face*."),(376.85,378.05,"I'll let you get back to the *beach*."),
(388.2,389.5,"Ha ha, fair enough."),(389.5,390.65,"I'll get out of your *hair*.")]
def cap(s,v='wide'):
    im=Image.new('RGBA',(1920,1080)); d=ImageDraw.Draw(im); sh=Image.new('L',(1920,1080)); ds=ImageDraw.Draw(sh)
    lines=[[]]; y0={'wide':960,'close':1003,'med':0}[v]; mw=590 if v=='med' else 1700; hot=False; sp=d.textlength(' ',font=ft)
    for w in s.split(' '):
        y=w.startswith('*') or hot; hot=y and not w.rstrip('.,').endswith('*'); t=w.replace('*',''); tail=t[-1] if y and t[-1] in '.,' else ''
        W=d.textlength(t,font=ft)
        if lines[-1] and sum(a[2]+sp for a in lines[-1])+W>mw: lines.append([])
        lines[-1].append((t[:-1] if tail else t,tail,W,y))
    if v=='med': y0=940-34*len(lines)
    for k,L in enumerate(lines):
        x=1300 if v=='med' else (1920-sum(a[2]+sp for a in L)+sp)/2; Y=y0+k*68
        for t,tail,W,y in L:
            ds.text((x,Y+2),t+tail,font=ft,fill=255,stroke_width=5); d.text((x,Y),t,font=ft,fill=(255,214,10,255) if y else (255,255,255,255),stroke_width=3,stroke_fill=(20,20,20,255))
            if tail: d.text((x+d.textlength(t,font=ft),Y),tail,font=ft,fill=(255,255,255,255),stroke_width=3,stroke_fill=(20,20,20,255))
            x+=W+sp
    s2=cv2.GaussianBlur(np.array(sh),(0,0),9); a=np.array(im).astype(np.float32); return a[...,:3][...,::-1],a[...,3:]/255,s2.astype(np.float32)[...,None]/255*.5
GR=(1-.97*np.clip((np.arange(1080)-850)/110,0,1)**1.2).astype(np.float32)[:,None,None]
caps=[(a,b,{v:cap(s,v) for v in('wide','med','close')}) for a,b,s in CAP]
S=2000  # face canvas px per unit
def face(img,f,c):
    W,H=int(.8*S),int(.54*S); m=np.zeros((H,W),np.uint8); cx,cy=W/2,H/2
    def rr(x,z,w,h,rad,ang=0):
        k=np.zeros((H,W),np.uint8); X,Y=cx+x*S,cy-z*S; w,h=max(w,.012)*S,max(h,.012)*S; r=min(rad*S,w/2,h/2)
        cv2.rectangle(k,(int(X-w/2+r),int(Y-h/2)),(int(X+w/2-r),int(Y+h/2)),255,-1); cv2.rectangle(k,(int(X-w/2),int(Y-h/2+r)),(int(X+w/2),int(Y+h/2-r)),255,-1)
        for a in(-1,1):
            for b in(-1,1): cv2.circle(k,(int(X+a*(w/2-r)),int(Y+b*(h/2-r))),int(r),255,-1)
        if ang: k=cv2.warpAffine(k,cv2.getRotationMatrix2D((X,Y),ang,1),(W,H))
        np.maximum(m,k,out=m)
    g=f.get; lid=g('lid',1); ex,ez=g('ex',0)*.075,g('ez',0)*.045; o=g('mo',0)
    for s in(-1,1):
        rr(s*.17+ex,.065+ez-(1-lid)*.02,.092,.17*lid,.046); rr(s*.17+ex*.8,.205+g('br',0)*.022+ez*.6,.13,.024,.012,-s*np.degrees(g('an',0))*-1)
    rr(ex*.6,-.135,g('mw',.085)*2*(1-.15*o),.022+.115*o,.05)
    src=np.float32([(0,0),(W,0),(W,H),(0,H)]); Hm=cv2.getPerspectiveTransform(src,np.float32(c)*2)
    k=cv2.warpPerspective(m,Hm,(3840,2160),flags=cv2.INTER_AREA); k=cv2.resize(k,(1920,1080),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    gl=cv2.GaussianBlur(k,(0,0),16)[...,None]; k=k[...,None]; col=np.float32([222,246,255])
    return img*(1-k)+col*k*.98+gl*(1-k)*np.float32([120,130,90])*.55
PL={v:cv2.imread(f'R/plate_{v}.jpg').astype(np.float32) for v in('wide','med','close') if os.path.exists(f'R/plate_{v}.jpg')}
BORD={'med':(.17,.72,0,.98),'close':(.08,.92,0,1),'wide':(.33,.76,.05,.95)}; cache={}
def base(key,v):
    if key not in cache:
        cache.clear(); im=cv2.imread(f'R/{key}.jpg').astype(np.float32); a=BORD[v]; m=np.zeros((1080,1920),np.float32); p=7
        x0,x1,y0,y1=[int(q) for q in(a[0]*1920,a[1]*1920,(1-a[3])*1080,(1-a[2])*1080)]; m[max(0,y0+(p if y0>2 else -99)):(y1-p if y1<1078 else 1080),x0+p:x1-p]=1; m=cv2.GaussianBlur(m,(0,0),2)
        k=np.zeros_like(m); k[y0+(3 if y0>2 else 0):y1-(3 if y1<1078 else 0),x0+3:x1-3]=1; m=(m*k)[...,None]; cache[key]=im*m+PL[v]*(1-m)
    return cache[key]
# Ryan crops: zoom, centre x, centre y (fraction)
CR=dict(a=(1.0,.5,.5),b=(1.4,.47,.58),c=(1.25,.46,.6),d=(1.3,.47,.5),e=(1.15,.45,.56))
def rd(a,b,z,cx,cy):
    w,h=int(1920/z)//2*2,int(1080/z)//2*2; x=int(min(max(cx*1920-w/2,0),1920-w)); y=int(min(max(cy*1080-h/2,0),1080-h))
    n=round((b-a)*30); p=subprocess.run(['ffmpeg','-v','error','-ss',f'{a-OFF:.3f}','-i','call_cut.mov','-frames:v',str(n),'-vf',f'crop={w}:{h}:{x}:{y},scale=1920:1080:flags=lanczos,eq=contrast=1.05:saturation=1.08','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    q=np.frombuffer(p,np.uint8).reshape(-1,1080,1920,3); return q
if __name__=='__main__':
    if only is not None:
        for i in only:
            f=FR[i]; b=face(base(f['key'],f['v']),f['face'],CJ[f['key']]) if f['on'] else base(f['key'],f['v']); cv2.imwrite(f'c_{i}.jpg',np.clip(b,0,255).astype(np.uint8))
        sys.exit()
    out=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p v.mp4'.split(),stdin=subprocess.PIPE)
    for i,(kind,v,a,b,au) in enumerate(TL):
        fs=[f for f in FR if f['clip']==i]
        if kind=='ryan':
            q=rd(a,b,*CR[v]); N=len(fs)*2
            for j in range(N): out.stdin.write(q[min(j,len(q)-1)].tobytes())
        else:
            for f in fs:
                im=base(f['key'],f['v']); im=face(im,f['face'],CJ[f['key']]) if f['on'] else im
                if f['v']=='close': im=im*GR
                if au=='src' or i in(9,):
                    t=f['t'] if au=='src' else 376.6
                    for ca,cb,cc in caps:
                        if ca<=t<cb: rgb,al,sh=cc[f['v']]; im=im*(1-sh); im=im*(1-al)+rgb*al
                o=np.clip(im,0,255).astype(np.uint8).tobytes(); out.stdin.write(o); out.stdin.write(o)
    out.stdin.close(); out.wait()
