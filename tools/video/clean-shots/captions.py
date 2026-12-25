import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
FT=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf',s)
def layout(txt,key,size,maxw=900):
    f=FT(size); sp=f.getlength(' ')*.95; ws=txt.split(); tot=sum(f.getlength(w) for w in ws)+sp*(len(ws)-1); L=[[]]
    lim=maxw if tot<=maxw else max(tot/ -(-tot//maxw)*1.16,max(f.getlength(w) for w in ws))
    for w in ws:
        if L[-1] and sum(f.getlength(x)+sp for x in L[-1])+f.getlength(w)>min(lim,maxw): L.append([])
        L[-1].append(w)
    out=[]; y=-len(L)*size*1.08/2
    for l in L:
        x=(W-sum(f.getlength(w) for w in l)-sp*(len(l)-1))/2
        for w in l: out.append((w,x,y,f.getlength(w),w==key or w.strip('?,.')==key)); x+=f.getlength(w)+sp
        y+=size*1.08
    return f,out
class Cap:
    def __init__(s,a,b,txt,key,size=88,cy=.70,times=None,hold=False):
        s.a,s.b,s.cy=a,b,cy; f,L=layout(txt,key,size); n=len(L); c=np.cumsum([0]+[len(w[0])+1.5 for w in L]); s.t=times or [a+(b-a)*.72*x/c[-1] for x in c[:-1]]; s.w=[]; p=60
        for w,x,y,l,k in L:
            im=Image.new('RGBA',(int(l)+2*p,int(size*1.3)+2*p),(0,0,0,0)); sh=Image.new('L',im.size,0)
            ImageDraw.Draw(sh).text((p,p+4),w,font=f,fill=255,stroke_width=4,stroke_fill=255); ImageDraw.Draw(im).text((p,p),w,font=f,fill='#FFD21F' if k else 'white')
            m=np.asarray(sh).astype(np.float32)/255; m=np.maximum(cv2.GaussianBlur(m,(0,0),4)*.62,cv2.GaussianBlur(m,(0,0),20)*.72); A=np.asarray(im).astype(np.float32); s.w.append((A[...,2::-1].copy(),A[...,3]/255,m,int(x)-p,y-p))
    def draw(s,f,t):
        if not s.a-.02<=t<s.b-.02: return
        P=[]
        for (c,al,m,x,y),t0 in zip(s.w,s.t):
            q=(t-t0+.034)/.15
            if q<=0: continue
            q=min(1,q); e=1-(1-q)**3; P.append((c,al,m,x,int(s.cy*H+y+(1-e)*26),e))
        for lay in (0,1):
            for c,al,m,x,y,e in P:
                h,w=al.shape; y0,y1,x0,x1=max(0,y),min(H,y+h),max(0,x),min(W,x+w); sl=np.s_[y0-y:y1-y,x0-x:x1-x]; r=f[y0:y1,x0:x1].astype(np.float32)
                if lay==0: r*=1-(m[sl]*e)[...,None]
                else:
                    a_=al if e>=1 else cv2.GaussianBlur(al,(0,0),.1+9*(1-e)); c_=np.broadcast_to(c[al>.5].mean(0) if (al>.5).any() else 255,c.shape); a_=(a_*e)[sl][...,None]; r=r*(1-a_)+c_[sl]*a_
                f[y0:y1,x0:x1]=np.clip(r,0,255)
