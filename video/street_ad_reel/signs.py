# Paint a shop sign's wordmark out of the background (dark letters and a red logo on a light fascia), so a third party's brand does not sit in the ad.
# usage: python3 signs.py frames <first> <last> [test]   (file numbers, inclusive; "test" writes side by side crops instead of changing frames)
# Letters are found as compact dark blobs ringed by the light fascia, in the top 30 percent and right of 35 percent of the width. Look at the test crops first.
import sys,cv2,numpy as np
D,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);TEST=len(sys.argv)>4
def mask_of(im):
    H,W=im.shape[:2];R=int(0.30*H);roi=im[:R].astype(np.int16);mx=roi.max(2);mn=roi.min(2)
    light=((mn>100)&(mx-mn<75)).astype(np.uint8);dark=(mx<90).astype(np.uint8)
    il=cv2.integral(light);m=np.zeros((R,W),np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(dark,8)
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if not(45<=h<=200 and 18<=w<=240 and ar>=1200 and ar/(w*h)>=0.22):continue
        if x+w/2<0.35*W:continue
        P=28;x0,y0,x1,y1=max(0,x-P),max(0,y-P),min(W,x+w+P),min(R,y+h+P)
        tot=(x1-x0)*(y1-y0)-w*h;lit=(il[y1,x1]-il[y0,x1]-il[y1,x0]+il[y0,x0])-(il[y+h,x+w]-il[y,x+w]-il[y+h,x]+il[y,x])
        if tot>0 and lit/tot>0.55:m[lab==i]=1
    b_,g_,r_=roi[...,0],roi[...,1],roi[...,2];red=((r_>95)&(g_<85)&(b_<85)&(r_-g_>45)).astype(np.uint8);red_all=red.copy()
    if m.sum():
        ys,xs=np.where(m);bx0,bx1,by0,by1=xs.min(),xs.max(),ys.min(),ys.max()
        red[:max(0,by0-30)]=0;red[min(R,by1+30):]=0;red[:,:max(0,bx0-40)]=0;red[:,min(W,bx1+260):]=0
        if red.sum()>120:
            ry,rx=np.where(red);m[max(0,ry.min()-8):ry.max()+9,max(0,rx.min()-8):rx.max()+9]=1     # the logo beside the letters, with its white inner shapes
    n2,lab2,st2,_=cv2.connectedComponentsWithStats(cv2.dilate(red_all,np.ones((5,5),np.uint8)),8)
    for i in range(1,n2):                                # a small round wall sign with the same logo
        x,y,w,h,ar=st2[i]
        if 14<=w<=110 and 14<=h<=110 and ar>=120:m[max(0,y-14):y+h+14,max(0,x-14):x+w+14]=1
    if m.sum()==0:return None
    m=cv2.dilate(m,np.ones((15,15),np.uint8))
    full=np.zeros((H,W),np.uint8);full[:R]=m*255;return full
for f in range(a,b+1):
    p=f'{D}/{f:05d}.jpg';im=cv2.imread(p);m=mask_of(im)
    if m is None:
        if TEST:print(f,'no sign found')
        continue
    out=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA)
    if TEST:
        H,W=im.shape[:2];cv2.imwrite(f'sign_{f:05d}.jpg',np.hstack([im[:int(.34*H)],out[:int(.34*H)],cv2.cvtColor(m[:int(.34*H)],cv2.COLOR_GRAY2BGR)])[::2,::2]);print(f,'mask px',int(m.sum()//255))
    else:cv2.imwrite(p,out,[cv2.IMWRITE_JPEG_QUALITY,96])
