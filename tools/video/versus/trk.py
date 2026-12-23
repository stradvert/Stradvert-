import cv2,glob,json,os,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as g
v=sys.argv[1];cv2.setNumThreads(1)
d=cv2.FaceDetectorYN.create('../mg/yunet.onnx','',(270,480),.45);out={}
for s in sorted(os.listdir('fr/'+v)):
    F=sorted(glob.glob(f'fr/{v}/{s}/*.jpg'));P=[]
    for i in range(0,len(F),2):
        im=cv2.resize(cv2.imread(F[i]),(270,480));_,f=d.detect(im)
        if f is not None:
            b=max(f,key=lambda r:r[2]*r[3]*r[-1]);P.append((i,(b[0]+b[2]/2)*4,(b[1]+b[3]/2)*4,b[1]*4,b[2]*4))
    n=len(F)
    if len(P)<2: print(v,s,'NOFACE',len(P),n); out[s]=[dict(x=540,y=900,top=700,w=400)]*n; continue
    P=np.array(P);R=[g(np.interp(range(n),P[:,0],P[:,k]),6,mode='nearest') for k in(1,2,3,4)]
    out[s]=[dict(x=round(a),y=round(b),top=round(c),w=round(w)) for a,b,c,w in zip(*R)]
    print(v,s,n,len(P)*2,'x',int(R[0].min()),int(R[0].max()),'y',int(R[1].min()),int(R[1].max()),'top',int(R[2].min()),'w',int(R[3].mean()))
json.dump(out,open(v+'_trk.json','w'))
