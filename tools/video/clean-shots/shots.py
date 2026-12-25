# clean shot engine: face-placed framing, tripod-steady, no drift, one warp per frame
import subprocess,json,numpy as np,cv2,os
cv2.setNumThreads(1); W,H=1080,1920; os.environ['OPENCV_LOG_LEVEL']='ERROR'
_i={}
def info(p):
    if p not in _i:
        o=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:stream_side_data=rotation:format=duration','-of','json',p],capture_output=True,text=True).stdout); s=o['streams'][0]; r=next((abs(int(x['rotation'])) for x in s.get('side_data_list',[]) if 'rotation' in x),0); w,h=s['width'],s['height']; _i[p]=((h,w) if r in(90,270) else (w,h))+(float(o['format']['duration']),)
    return _i[p]
def raw(p,s,n,sp=1):
    w,h,D=info(p); f=1; 
    if max(w,h)>2600: f=.75 if min(w,h)>1500 else 1
    w2,h2=int(w*f/2)*2,int(h*f/2)*2
    b=subprocess.run(['ffmpeg','-v','error','-ss',f'{s:.3f}','-t',f'{n/30*sp+.3:.3f}','-i',p,'-an','-vf',f'setpts=(PTS-STARTPTS)/{sp},fps=30,scale={w2}:{h2}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    a=np.frombuffer(b,np.uint8).reshape(-1,h2,w2,3)
    if len(a)<n: print('SHORT',p,s,len(a),n,flush=True); a=np.concatenate([a]+[a[-1:]]*(n-len(a)))
    return a
_d={}
def faces(f):
    h,w=f.shape[:2]; k=960/max(h,w); g=cv2.resize(f,(int(w*k),int(h*k)),interpolation=cv2.INTER_AREA); key=g.shape
    if key not in _d: _d[key]=cv2.FaceDetectorYN_create('../mg/yunet.onnx','',(g.shape[1],g.shape[0]),.55)
    _,b=_d[key].detect(g)
    return [] if b is None else [((x[4]+x[6])/2/g.shape[1],(x[5]+x[7])/2/g.shape[0],x[2]/g.shape[1]) for x in b]   # eye midpoint, face width
def near(f,x,y,r=.13):
    c=[(np.hypot(q[0]-x,(q[1]-y)*1.2),q) for q in faces(f)]; c=[q for q in c if q[0]<r and q[1][2]>.03]
    return min(c)[1] if c else None
def track(A,tg):       # follow a target face through the shot
    out=[]; x,y=tg
    for k in range(0,len(A),4):
        q=near(A[k],x,y,.12)
        if q: out.append(q); x,y=q[:2]
    return np.median(np.array(out),0) if out else np.array([tg[0],tg[1],0])
def motion(A):
    h,w=A.shape[1:3]; k=300/w; G=[cv2.cvtColor(cv2.resize(f,(300,int(h*k)),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for f in A]; C=[np.eye(3)]
    for a,b in zip(G,G[1:]):
        M=None; p=cv2.goodFeaturesToTrack(a,220,.008,7)
        if p is not None and len(p)>10:
            q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(25,25),maxLevel=4); ok=st[:,0]==1
            if ok.sum()>10: M,_=cv2.estimateAffinePartial2D(p[ok],q[ok],method=cv2.RANSAC,ransacReprojThreshold=1.2)
        M=np.eye(2,3) if M is None or abs(np.hypot(M[0,0],M[1,0])-1)>.08 else M; C.append(np.vstack([M,[0,0,1]])@C[-1])
    P=[]
    for M in C: # position of frame centre, angle, log scale
        c=M@np.array([150,h*k/2,1]); P.append((c[0]/k,c[1]/k,np.arctan2(M[1,0],M[0,0]),np.log(np.hypot(M[0,0],M[1,0]))))
    return np.array(P)
def low(P,s):
    n=len(P); r=max(1,int(s*3)); g=np.exp(-.5*(np.arange(-r,r+1)/s)**2); g/=g.sum(); Q=np.pad(P,((r,r),(0,0)),'reflect',reflect_type='odd') if n>r else None
    if Q is None: # short shot: straight line
        t=np.arange(n); return np.stack([np.polyval(np.polyfit(t,P[:,i],1),t) for i in range(4)],1)
    return np.stack([np.convolve(Q[:,i],g,'valid') for i in range(4)],1)
def grade(f,g): 
    f=f.astype(np.float32)*g; m=f.mean(2,keepdims=True); f=m+(f-m)*1.08; f=(f-118)*1.05+118; f[...,2]*=1.012; f[...,0]*=.985; return np.clip(f,0,255).astype(np.uint8)
def shot(p,s,n,z=1.06,tg=((.5,.4),),py=.36,size=None,out=(W,H),px=.5,steady=True,sp=1,fixed=False,raw_=None):
    A=raw(p,s,n,sp) if raw_ is None else raw_; h,w=A.shape[1:3]; ow,oh=out
    T=np.array([track(A,t) if not fixed else np.array([*t,0]) for t in tg]); c=T[:,:2].mean(0)
    base=max(ow/w,oh/h); k=base*z
    if size and T[0,2]>0: k=min(max(base*1.0,size*ow/(T[0,2]*w)),base*3)
    P=motion(A) if steady and n>2 else np.zeros((n,4))+[w/2,h/2,0,0]; med=np.median(P,0)
    # wanted source centre
    cx=c[0]*w+(.5-px)*ow/k; cy=c[1]*h+(.5-py)*oh/k
    best=None
    for zz in (1,1.04,1.08,1.12):
        kk=k*zz if not size else k; hw,hh=ow/kk/2,oh/kk/2
        for al in (0,.15,.3,.5,.75,1):
            L=low(P,12) if n>8 else P; Q=med+(L-med)*al; D=P-Q
            X=np.clip(cx,hw,w-hw)+D[:,0]; Y=np.clip(cy,hh,h-hh)+D[:,1]
            room=np.abs(D[:,2])*hh+np.abs(D[:,3])*hh
            lo=max((hw+room-X).max(),(X+hw+room-w).max()); lv=max((hh+room*.6-Y).max(),(Y+hh+room*.6-h).max()); bad=max(lo,lv,0)
            sc=bad+al*22+(zz-1)*160
            if best is None or sc<best[0]: best=(sc,kk,Q,bad,al)
    _,kk,Q,bad,al=best; hw,hh=ow/kk/2,oh/kk/2; D=P-Q; X0,Y0=np.clip(cx,hw,w-hw),np.clip(cy,hh,h-hh)
    lum=A[len(A)//2][::8,::8].mean(); g=float(np.clip((112/max(lum,1))**.35,.94,1.16)); o=[]
    for i in range(n):
        a,ls=D[i,2],D[i,3]; r=np.exp(ls)/kk; x=np.clip(X0+D[i,0],hw,w-hw); y=np.clip(Y0+D[i,1],hh,h-hh); co,si=np.cos(a)*r,np.sin(a)*r
        M=np.float64([[co,-si,x-co*ow/2+si*oh/2],[si,co,y-si*ow/2-co*oh/2]])
        f=cv2.warpAffine(A[i],M,(ow,oh),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT101)
        if kk>1.15: b=cv2.GaussianBlur(f,(0,0),1.6); f=cv2.addWeighted(f,1.35,b,-.35,0)
        o.append(grade(f,g))
    return np.stack(o),dict(k=round(kk,2),follow=al,over=round(float(bad),1),face=T.round(2).tolist())
def writer(p): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','13','-preset','veryfast','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads','2',p],stdin=subprocess.PIPE)
