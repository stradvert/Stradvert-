# Blur one face across a run of frames (someone who only said no, or who did not agree to be in the ad). The face is followed by hand:
# a few keyframes, straight lines between them.
# usage: python3 blur.py frames <first file number> <count> "<offset,x,y;offset,x,y;...>" [rx ry]
#   offset is frames from the first file, x and y are the face centre in source pixels. Look at the result on stills before the full render.
import sys,cv2,numpy as np
D,f0,n,kf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),[tuple(float(v) for v in k.split(',')) for k in sys.argv[4].split(';')]
rx,ry=(float(sys.argv[5]),float(sys.argv[6])) if len(sys.argv)>6 else (128.0,146.0)
im0=cv2.imread(f'{D}/{f0:05d}.jpg');H,W=im0.shape[:2];yy,xx=np.mgrid[0:H,0:W]
for j in range(n):
    cx=np.interp(j,[k[0] for k in kf],[k[1] for k in kf]);cy=np.interp(j,[k[0] for k in kf],[k[2] for k in kf])
    p=f'{D}/{f0+j:05d}.jpg';im=cv2.imread(p);bl=cv2.GaussianBlur(im,(0,0),30)
    d=np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2);m=np.clip((1.12-d)/0.24,0,1)[...,None]
    cv2.imwrite(p,(im*(1-m)+bl*m).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96])
print('blurred',n,'frames from',f0)
