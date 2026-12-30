# Refuses any voice clip that starts or stops inside a word. ok(raw file, start, end) reads the raw audio around both edges.
# Command line: python3 tools/reels/word_edges.py raw.mp4:START:END [raw.mp4:START:END ...]  ('CUT' in a result means move that edge)
import numpy as np,subprocess
from scipy.signal import butter,sosfiltfilt
def lev(f,a,d):
    a=max(0,a); x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    y=sosfiltfilt(butter(4,[250,3800],'bp',fs=16000,output='sos'),x); h=160; n=len(y)//h; return 20*np.log10(np.sqrt((y[:n*h].reshape(n,h)**2).mean(1))+1e-6)
def ok(f,a,b):
    e=lev(f,a-.5,b-a+1); i=min(50,int(a*100)); j=i+round((b-a)*100); pk=np.percentile(e[i:j],90); q=pk-13; r=[]
    for n,k,w in (('start',i,e[max(0,i-1):i+4]),('end',j,e[j-7:j+1])):
        r.append((n,round(float(w.max()-pk)))); 
        if w.max()>q: r[-1]+=('CUT',)
    return r


if __name__=='__main__':
    import sys
    if len(sys.argv)<2: sys.exit('usage: word_edges.py FILE:START:END [FILE:START:END ...]')
    bad=0
    for arg in sys.argv[1:]:
        f,a,b=arg.rsplit(':',2); r=ok(f,float(a),float(b)); bad+=any('CUT' in x for x in r); print(arg,r)
    sys.exit(1 if bad else 0)
