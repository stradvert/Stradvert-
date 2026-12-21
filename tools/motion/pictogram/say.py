import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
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
