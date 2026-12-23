import json,sys,subprocess,numpy as np,soundfile as sf
from edl import V
SR=48000;FPS=30
SRC={k:sf.read(k+'.wav',dtype='float32')[0].mean(1) for k in 'ABCD'}
def ff(x,af,tag):
    sf.write(f't_{tag}.wav',x,SR); subprocess.run(['ffmpeg','-v','error','-y','-i',f't_{tag}.wav','-af',af,'-ar',str(SR),f'o_{tag}.wav'],check=True)
    y=sf.read(f'o_{tag}.wav',dtype='float32')[0]; y=y if y.ndim==1 else y.mean(1); return np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]
for v,segs in V.items():
    f=0;out=[];place=[]
    for id,s,a,b,who,gap in segs:
        f+=round(gap*FPS); n=round((b-a)*FPS); out.append(dict(id=id,src=s,a=a,b=b,who=who,f0=f,f1=f+n)); f+=n
    buf=np.zeros(int((f/FPS+.5)*SR),np.float32); cl=np.zeros_like(buf)
    for o in out:
        if o['who'] not in 'rc': continue
        P=int(.25*SR); i=int(o['a']*SR); x=SRC[o['src']][max(0,i-P):int(o['b']*SR)+P].copy()
        if o['who']=='c': x=ff(x,'afftdn=nr=10:nf=-44,rubberband=pitch=0.74:formant=shifted,highpass=f=80,equalizer=f=2600:t=q:w=1:g=4,lowpass=f=7000',v)
        else: x=ff(x,'afftdn=nr=8:nf=-50,highpass=f=80',v)
        x=x[P:len(x)-P]; w=int(.03*SR); e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')); act=e>max(e.max()*.18,1e-5)
        g=min((0.115 if o['who']=='r' else 0.12)/np.sqrt((x[act]**2).mean()),40 if o['who']=='c' else 12)
        k=int(.012*SR); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k)
        j=int(o['f0']/FPS*SR); (cl if o['who']=='c' else buf)[j:j+len(x)]+=x*g; o['g']=round(float(g),1)
    json.dump(dict(end=f,segs=out),open(v+'_edl.json','w')); sf.write(v+'_ryan.wav',buf,SR); sf.write(v+'_client.wav',cl,SR)
    m=np.tanh((buf+cl)*1.2); sf.write(v+'_speech.wav',m/abs(m).max()*.9,SR); print(v,f,round(f/FPS,1),[(o['id'],o['f0'],o['g']) for o in out if 'g' in o])
