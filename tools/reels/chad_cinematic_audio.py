import subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
P='/tmp/claude-0/s/309832187677/scratchpad/'; SR=48000; D=3.6; LEN=D+14.4
def dec(f,s,t,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(s),'-t',str(t),'-i',f,'-vn','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(float)
R=150*.47244/60; s0=15.105-D*R
m=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(s0),'-t',str(LEN*R+1),'-i','mus/470.mp3','-af',f'aresample=48000,asetrate={48000*R},aresample=48000:resampler=swr:filter_size=64','-ac','2','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)[:int(LEN*SR)]
f=lambda x,fc,k: sosfilt(butter(4,fc,k,fs=SR,output='sos'),x,axis=0)
m/=np.abs(m).max(); d=int(D*SR); n=len(m)
low=f(m,170,'low'); dist=np.tanh(low*7); dist=f(dist,2600,'low')                       # distorted kick, hard dance style
ph=((np.arange(n)/SR-D-.012)%.4); env=np.exp(-ph/.11); lo2=f(m,150,'low'); hard=(m-lo2*(1-env)[:,None]*.6)*.8+dist*(.55*env+.04)[:,None]
pre=f(m,420,'low')*.55; x=np.zeros_like(m)
x[:d]=pre[:d]; 
g=np.ones(d); a=int((D-.33)*SR); g[a:]=0; b=int(.02*SR); g[a-b:a]=np.linspace(1,0,b); x[:d]*=g[:,None]   # short silence before the drop
x[d-48:]=hard[d-48:]
v=np.zeros((n,2)); C=[(P+'sam/raw/big_jpstreet.mp4',197.42,41/30,0.0),(P+'sam/raw/big_jpstreet.mp4',200.14,26/30,41/30),(P+'sam/raw/big_honeytry.mp4',97.56,30/30,67/30)]
for q,s,t,o in C:
    c=f(dec(q,s,t,1),110,'high')[:,0]; r=np.sqrt((c**2).mean()); c=c*(.13/r); c=np.tanh(c*1.5)/1.5; e=int(.012*SR); c[:e]*=np.linspace(0,1,e); c[-e:]*=np.linspace(1,0,e); i=int(o*SR); v[i:i+len(c)]+=c[:,None]
x=x*np.r_[np.full(d,.38),np.ones(n-d)][:,None]+v*1.15
e=int(.03*SR); x[-e:]*=np.linspace(1,0,e)[:,None]
sf.write('cmix.wav',(x/np.abs(x).max()*.89).astype(np.float32),SR)

vv=v*1.15; sf.write('cvo.wav',(vv/np.abs(vv).max()*.8).astype(np.float32),SR)
