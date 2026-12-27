import cv2,numpy as np
v=np.load('walk.npy',mmap_mode='r'); T=int(round((228.1-226.5)*30)); g=lambda f:cv2.resize(cv2.cvtColor(f,cv2.COLOR_RGB2GRAY),(540,960))
o=cv2.SIFT_create(3000)
m=np.zeros((960,540),np.uint8); m[:]=255
def kd(f): return o.detectAndCompute(g(f),m)
k0,d0=kd(v[T]); M=[]
for i in range(len(v)):
    k,d=kd(v[i]); mm=[a for a,b in cv2.BFMatcher().knnMatch(d,d0,k=2) if a.distance<.7*b.distance]
    A,inl=cv2.estimateAffinePartial2D(np.float32([k[a.queryIdx].pt for a in mm]),np.float32([k0[a.trainIdx].pt for a in mm]),method=cv2.RANSAC,ransacReprojThreshold=2)
    A=A.copy(); A[:,2]*=2; M.append(A)
    if i%6==0: print(i,len(mm),int(inl.sum()),'s %.3f dx %.0f dy %.0f'%(np.hypot(A[0,0],A[1,0]),A[0,0]*540+A[0,1]*960+A[0,2]-540,A[1,0]*540+A[1,1]*960+A[1,2]-960))
np.save('walkM.npy',np.array(M))
