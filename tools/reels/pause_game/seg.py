import sys; sys.path.insert(0,'stub')
import cv2,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
v=np.load('walk.npy',mmap_mode='r'); M=np.load('walkM.npy')
s=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='seg.tflite'),output_confidence_masks=True))
def mask(f):
    # crop round the person so the small model has detail
    x0,x1,y0,y1=100,1000,200,1900
    c=np.ascontiguousarray(f[y0:y1,x0:x1]); r=s.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=c))
    bg=r.confidence_masks[0].numpy_view().squeeze(); m=np.zeros(f.shape[:2],np.float32); m[y0:y1,x0:x1]=1-cv2.resize(bg,(x1-x0,y1-y0)); return m
if __name__=='__main__':
    o=[]
    for i in (40,44,46,48,50,54):
        f=cv2.warpAffine(np.array(v[i]),M[i],(1080,1920)); m=(mask(f)>.5).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+st[1:,4].argmax()).astype(np.uint8)
        c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); g=f.copy(); cv2.drawContours(g,c,-1,(255,0,0),9); o.append(cv2.resize(g,(400,711)))
    cv2.imwrite('seg.jpg',cv2.cvtColor(np.hstack(o),cv2.COLOR_RGB2BGR))
