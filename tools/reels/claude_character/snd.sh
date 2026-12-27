python3 - <<'P'
import json,numpy as np,librosa,soundfile as sf,scipy.signal as ss
y,sr=librosa.load('call.wav',sr=48000); TL=json.load(open('anim.json'))['tl']; FR=json.load(open('anim.json'))['fr']; OFF=326
am=y[int((350.1-OFF)*sr):int((351.2-OFF)*sr)]; am=np.concatenate([am,am[::-1]]*4); out=[]
bp=ss.butter(3,[140,7500],'band',fs=sr,output='sos')
for i,(k,v,a,b,au) in enumerate(TL):
    n=sum(f['clip']==i for f in FR)*sr//15
    s=(y[int((a-OFF)*sr):int((a-OFF)*sr)+n] if au=='src' else am[:n]).copy()
    if k=='bot':
        s=ss.sosfilt(bp,s); g=np.full(n,3.4,np.float32)
        t=a+np.arange(n)/sr
        if au=='src': g[((t>347.82)&(t<348.2))|((t>392.78)&(t<393.5))]=1.0
        g=np.convolve(np.pad(g,(480,480),'edge'),np.ones(961)/961,'valid')[:n]; s=s*(g if au=='src' else 3.4*.6)
    f=int(.012*sr); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); out.append(s)
sf.write('mix.wav',np.concatenate(out),sr)
P
ffmpeg -v error -y -i mix.wav -af "afftdn=nr=10:nf=-42,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=3,loudnorm=I=-15:TP=-1.5:LRA=8" -ar 48000 -ac 2 mix2.wav
