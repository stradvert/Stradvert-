import sys; sys.argv=['x','no']
src=open('chad_creatives.py').read().split("if __name__=='__main__':")[0]
src=src.replace("IN=156","IN=96")
a=src.index("seg=[("); b=src.index("; S=[]",a)
src=src[:a]+"seg=[('jps',197.42,41,1.7,.48,.55),('jps',200.14,26,2.1,.57,.52),('hty',97.56,29,1.25,.5,.6)]"+src[b:]
a=src.index("X=[(text("); b=src.index("def put(",a); src=src[:a]+src[b:]
exec(src)
EM=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
def lab(t,e,y,size=118):
    fn=ImageFont.truetype(FD+'InterDisplay-Bold.otf',size); g=Image.new('RGBA',(136,128)); ImageDraw.Draw(g).text((0,0),e,font=EM,embedded_color=True); g=g.crop(g.getbbox()).resize((112,112),Image.LANCZOS)
    w=fn.getlength(t); T=w+26+112; x=int((W-T)/2); im=Image.new('RGBA',(W,220)); sh=Image.new('L',im.size); d=ImageDraw.Draw(im); m=ImageDraw.Draw(sh)
    m.text((x+2,45),t,font=fn,fill=255); d.text((x,40),t,font=fn,fill=(255,)*4); im.alpha_composite(g,(int(x+w+26),58)); m.rounded_rectangle((x+w+28,62,x+w+136,170),20,fill=140)
    bb=Image.new('RGBA',im.size); bb.putalpha(sh.filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(min(255,v*1.15)*.8))); bb.alpha_composite(im); a=np.asarray(bb).astype(np.float32); al=a[...,3:]/255
    return y,a[...,:3]*al,1-al
C1,C2=lab('Ad creatives','\u274c',1040),lab('Chad creatives','\u2705',1210)
X=[(C1,41,N),(C2,67,N),(text(['"What about if it','earned you money?"'],72,1560),2,41),(text(['"No, never."'],72,1560),42,67),(text(['"Let\'s try it."'],72,1560),68,96)]
X2=[(C1,0,N),(C2,0,N)]
def go(fr,g,XX):
    fr=fr.copy()
    for (y,c,i),a,b in XX:
        if a<=g<b: fr[y:y+len(c)]=(fr[y:y+len(c)]*i+c).astype(np.uint8)
    return fr.tobytes()
enc=lambda o:subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-maxrate','28M','-bufsize','40M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',o],stdin=subprocess.PIPE)
A_,B_=enc('fast.mp4'),enc('intro_v.mp4')
with ThreadPoolExecutor(3) as ex:
    for j in range(0,len(S),6):
        for s,a in zip(S[j:j+6],ex.map(get,S[j:j+6])):
            for i,fr in enumerate(a):
                g=s[0]+i; B_.stdin.write(go(fr,g,X))
                if g>=96: A_.stdin.write(go(fr,g,X2))
for e in(A_,B_): e.stdin.close(); e.wait()
print('done',N,N-96)
