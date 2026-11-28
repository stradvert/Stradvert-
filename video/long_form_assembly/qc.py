# qc.py [model] [ids]: transcribe every sound piece of the assembled mix (run after build.py audio, in the project folder).
# A cut is right when the words printed here are the planned ones, with nothing clipped and nothing extra.
import os,sys,json,numpy as np,soundfile as sf
os.environ['HF_HUB_DISABLE_XET']='1'
from faster_whisper import WhisperModel
B=os.getcwd()
P=json.load(open(B+'/edl.json'));a,sr=sf.read(B+'/mix_raw.wav',dtype='float32')
import scipy.signal as ss
M=WhisperModel(sys.argv[1] if len(sys.argv)>1 else 'small.en',device='cpu',compute_type='int8',cpu_threads=4)
only=set(sys.argv[2:])
groups=[];cur=None
for p in P:
    if p['kind']!='sync':cur=None;continue
    b=p.get('base',p['id'])
    if cur and cur['base']==b:cur['n']+=p['n'];cur['parts']+=1
    else:
        cur={'base':b,'at':p['at'],'n':p['n'],'text':p['text'],'parts':1};groups.append(cur)
for g in groups:
    if only and g['base'] not in only:continue
    x=a[g['at']*1600:(g['at']+g['n'])*1600];x=x/(np.abs(x).max()+1e-9)*0.7
    x16=ss.resample_poly(x,1,3).astype(np.float32)
    x16=np.concatenate([np.zeros(4000,dtype=np.float32),x16,np.zeros(4000,dtype=np.float32)])
    segs,_=M.transcribe(x16,language='en',beam_size=5,vad_filter=False,condition_on_previous_text=False,temperature=0)
    t=' '.join(s.text.strip() for s in segs)
    print(f"{g['base']:6s} {g['n']/30:5.2f}s x{g['parts']} | {t}",flush=True)
