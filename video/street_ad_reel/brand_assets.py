# Brand assets for the reveal card and the end card, made from the brand's own public store listing: the app icon and one screenshot
# that shows a phone drawn with a dark outline on a light panel.
# usage: python3 brand_assets.py <icon.png> <screenshot.png> <out dir> [x0,y0,x1,y1 ...]
#   Each box is painted with the panel colour first: use it for small numbers on the screen that nobody says in the video.
# Writes mark_white.png (white tile, mark in the brand colour, for use on the brand colour), icon.png (the icon with round corners) and phone.png
# (the phone cut out along its outline, open at the bottom). Prints the brand colour read from the icon.
import sys,os,numpy as np
from PIL import Image,ImageDraw
IC,SHOT,AD=sys.argv[1:4];os.makedirs(AD,exist_ok=True)
im=Image.open(SHOT).convert('RGB');d=ImageDraw.Draw(im);panel=im.getpixel((20,20))
for box in sys.argv[4:]:d.rectangle([int(v) for v in box.split(',')],fill=panel)
a=np.asarray(im).astype(int);dark=a.sum(2)<150;W,H=im.size;cx=W//2
ytop=int(0.18*H)+int(np.where(dark[int(0.18*H):int(0.33*H),cx])[0][0])          # top of the phone outline on the centre column
row=ytop+300;xl=int(np.where(dark[row,:W//3])[0][0]);xr=int(np.where(dark[row,2*W//3:])[0][-1])+2*W//3
R=0
for y in range(ytop,ytop+260):
    xs=np.where(dark[y,:W//3])[0]
    if len(xs) and xs[0]<=xl+2:R=y-ytop;break
print('phone outline: top',ytop,'left',xl,'right',xr,'corner radius',R)
m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle([xl,ytop,xr,H+R+40],radius=R,fill=255)
ph=im.copy();ph.putalpha(m);ph.crop((xl,ytop,xr+1,H)).save(os.path.join(AD,'phone.png'))
ic=Image.open(IC).convert('RGB');ia=np.asarray(ic).astype(int);brand=tuple(int(v) for v in ia[20,20]);print('brand colour #%02x%02x%02x'%brand)
M=Image.fromarray(((ia.sum(2)>600)*255).astype('uint8')).resize((512,512),Image.LANCZOS)          # a white mark on a coloured icon
sq=Image.new('L',(512,512),0);ImageDraw.Draw(sq).rounded_rectangle([0,0,511,511],radius=118,fill=255)
mk=Image.composite(Image.new('RGB',(512,512),brand),Image.new('RGB',(512,512),(255,255,255)),M);mk.putalpha(sq);mk.save(os.path.join(AD,'mark_white.png'))
ii=ic.resize((256,256),Image.LANCZOS);s2=Image.new('L',(256,256),0);ImageDraw.Draw(s2).rounded_rectangle([0,0,255,255],radius=58,fill=255);ii.putalpha(s2);ii.save(os.path.join(AD,'icon.png'))
