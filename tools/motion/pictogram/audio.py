# Mix for a pictogram explainer: python3 audio.py VOICE WORKDIR   (or set PICTO_DIR instead of WORKDIR)
# WORKDIR holds h3_48.wav (the footage audio, 48 kHz mono), tts/VOICE_NN.wav (say.py output) and gets mix.wav.
# PER JOB: DUR, the footage segments, VO (narration start times) and every cue time below are from the cruise job of
# 21 Dec 2026. Set them from the job's own cut before running; they are examples, not defaults.
import numpy as np, soundfile as sf, librosa, sys, os
SR=48000; DUR=44.3; N=int(DUR*SR)
voice=sys.argv[1] if len(sys.argv)>1 else "george"
D=os.path.join(os.environ.get('PICTO_DIR') or (sys.argv[2] if len(sys.argv)>2 else '.'), '')
mix=np.zeros(N,np.float32)
def put(sig,t,g=1.0):
    i=int(t*SR); 
    if i>=N or i<0: return
    sig=sig[:N-i]; mix[i:i+len(sig)]+=sig.astype(np.float32)*g
def env(n,a=.005,r=.05):
    e=np.ones(n); na=int(a*SR); nr=int(r*SR); e[:na]=np.linspace(0,1,na); e[-nr:]=np.linspace(1,0,nr); return e
rng=np.random.default_rng(7)
# ---- footage audio
src,sr=sf.read(D+"h3_48.wav"); assert sr==SR
def seg(s0,dur): 
    a=src[int(s0*SR):int((s0+dur)*SR)].copy(); f=int(.012*SR); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f); return a
foot=np.zeros(N,np.float32)
def putf(a,t):
    i=int(t*SR); a=a[:N-i]; foot[i:i+len(a)]+=a
putf(seg(3.8,2.2),0.0)
for (t0,t1,s0) in [(2.2,12.9,20.74),(12.9,16.48,10.4),(16.48,17.8,16.5),(17.8,20.1,4.8),(20.1,22.1,31.6)]:
    putf(seg(s0,t1-t0),t0)
tt=np.arange(N)/SR
g=np.interp(tt,[0,2.2,2.25,3.4,3.8,21.5,22.1,DUR],[1.15,1.15,.75,.75,.14,.12,0,0])
mix+=foot*g
# ---- VO
VO=[3.50,7.95,12.91,16.48,22.21,27.22,33.91,39.28]
vo=np.zeros(N,np.float32)
for i,t in enumerate(VO):
    s,sr=sf.read(D+f"tts/{voice}_{i:02d}.wav"); s=librosa.resample(s.astype(np.float32),orig_sr=sr,target_sr=SR)
    j=int(t*SR); s=s[:N-j]; vo[j:j+len(s)]+=s
vo*=0.95/np.abs(vo).max()
mix+=vo*0.9
# ---- pad
def pad():
    t=np.arange(int((DUR-3.2)*SR))/SR; out=np.zeros_like(t)
    for f,a in [(55,.5),(82.4,.28),(110.3,.22),(164.8,.12),(220.4,.05)]:
        out+=a*np.sin(2*np.pi*f*t+rng.uniform(0,6))*(1+.25*np.sin(2*np.pi*.11*t+f))
    out*=np.interp(t,[0,1.2,len(t)/SR-1.5,len(t)/SR],[0,1,1,0]); return out
put(pad(),3.2,.055)
# ---- sfx
def blip(f,d=.09,a=1,sweep=1.0):
    t=np.arange(int(d*SR))/SR; fr=f*np.linspace(1,sweep,len(t)); ph=2*np.pi*np.cumsum(fr)/SR; return a*np.sin(ph)*np.exp(-t/(d*.3))*env(len(t),.002,.01)
def tick(a=1,f=2400): 
    t=np.arange(int(.018*SR))/SR; return a*(np.sin(2*np.pi*f*t)*np.exp(-t/.004)+.3*rng.standard_normal(len(t))*np.exp(-t/.002))
def noise_sweep(d,lo,hi,a=1):
    n=int(d*SR); x=rng.standard_normal(n); X=np.fft.rfft(x); fr=np.fft.rfftfreq(n,1/SR); X*=np.exp(-((np.log(fr+1)-np.log((lo*hi)**.5))**2)/(2*.6**2)); y=np.fft.irfft(X,n); y/=np.abs(y).max()
    e=np.sin(np.linspace(0,np.pi,n))**2; return a*y*e
def thump(a=1,f=52,d=.6):
    t=np.arange(int(d*SR))/SR; fr=f*(1+1.6*np.exp(-t/.03)); ph=2*np.pi*np.cumsum(fr)/SR; return a*np.sin(ph)*np.exp(-t/.16)
def ding(a=1,f=1320):
    t=np.arange(int(.5*SR))/SR; return a*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t))*np.exp(-t/.11)*env(len(t),.002,.02)
put(thump(1),3.5,.55); put(noise_sweep(.5,300,5000),3.3,.10)
for t in [7.85,12.8,22.1,27.1,33.8,39.15]: put(noise_sweep(.45,400,6000),t-.25,.075); put(thump(1,45,.4),t+.02,.16)
for t in [5.15,6.55,7.98,12.95,22.3,27.3,32.4,33.95,35.95,39.3,8.5,10.75,14.75,23.4,31.2,40.5]: put(blip(620,.12,1,1.5),t,.085)
for i in range(10): put(blip(900+i*40,.05),3.9+i*.16,.03)
def run(t0,t1,n,f0=2200,f1=2200,a=.05):
    for k in range(n):
        u=k/(n-1); tt_=t0+(t1-t0)*(1-(1-u)**2)  # ease-out density
        put(tick(1,f0+(f1-f0)*u),tt_,a)
run(3.62,5.05,26); run(8.6,9.65,16); run(10.8,11.55,14); run(28.3,30.55,44,1800,3200,.055)
for t in [17.2,19.3,21.2]: put(ding(),t,.075)
for t in [24.72,25.22,25.87]: put(ding(1,1560),t,.05)
put(ding(1,1320),38.05,.08); put(ding(1,1760),38.17,.05)
for k in range(19): put(tick(1,1500+rng.uniform(-200,200)),23.75+k*.9/19,.045)
for k in range(19): put(tick(1,1500+rng.uniform(-200,200)),40.9+k*1.35/19,.045)
for t in [10.9,10.98]: put(blip(240,.14,1,.6),t,.10)
k=0; t=33.9
while t<37.25: put(noise_sweep(.12,900,3000),t,.035); t+=.187
put(thump(1,48,.7),37.3,.38); put(noise_sweep(.7,200,3000),36.75,.07)
put(thump(1,50,.6),30.75,.30); put(ding(1,990),30.78,.05)
put(thump(1,46,.8),39.25,.40)
put(blip(520,.2,1,1.8),42.3,.08)
mix=np.tanh(mix*1.1)*.92
sf.write(D+"mix.wav",mix,SR); print("ok",np.abs(mix).max())
