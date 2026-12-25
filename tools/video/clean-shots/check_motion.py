import subprocess,numpy as np,cv2,sys,glob
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
def one(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-an','-vf','scale=270:480,crop=270:310:0:0','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout; A=np.frombuffer(r,np.uint8).reshape(-1,310,270); X=[];Z=[]
    for k in range(len(A)-1):
        p=cv2.goodFeaturesToTrack(A[k],150,.01,8)
        if p is None: continue
        q,st,_=cv2.calcOpticalFlowPyrLK(A[k],A[k+1],p,None); ok=st[:,0]==1
        if ok.sum()<8: continue
        M,_=cv2.estimateAffinePartial2D(p[ok],q[ok],method=cv2.RANSAC)
        if M is None: continue
        c=M@np.array([135,240,1]); X.append((c[0]-135,c[1]-240)); Z.append(np.hypot(M[0,0],M[1,0])-1)
    X=np.array(X); n=len(A); s=X.sum(0)/n*30/np.array([2.7,4.8]); return f[-6:-4],n,s.round(1).tolist(),round(sum(Z)/n*3000,1)
if __name__=='__main__':
    L=sorted(glob.glob(sys.argv[1]+'/*.mp4'))
    with ProcessPoolExecutor(4) as e: R=list(e.map(one,L))
    print('still (<2%/s):',sum(max(map(abs,r[2]))<2 for r in R),'of',len(R)); print('moving:',[r for r in R if max(map(abs,r[2]))>=2 or abs(r[3])>3])
