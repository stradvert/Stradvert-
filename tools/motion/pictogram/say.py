# python3 say.py VOICE SPEED OUTPREFIX lines.json   (model files from AD_MODELS, default ~/.cache/ad-models, as ads/setup.sh puts them)
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M=os.environ.get('AD_MODELS', os.path.expanduser('~/.cache/ad-models'))
k=Kokoro(os.path.join(M,"kokoro-v1.0.onnx"),os.path.join(M,"voices-v1.0.bin"))
voice=sys.argv[1]; speed=float(sys.argv[2]); out=sys.argv[3]
lines=json.load(open(sys.argv[4]))
meta=[]
for i,l in enumerate(lines):
    s,sr=k.create(l,voice=voice,speed=speed,lang="en-gb")
    # trim silence
    a=np.abs(s); th=0.01; idx=np.where(a>th)[0]
    s=s[max(0,idx[0]-int(.02*sr)):min(len(s),idx[-1]+int(.06*sr))]
    sf.write(f"{out}_{i:02d}.wav",s,sr); meta.append({"i":i,"text":l,"dur":len(s)/sr,"sr":sr})
    print(i,round(len(s)/sr,2),l)
json.dump(meta,open(out+"_meta.json","w"),indent=1)
