import sys,os,glob,time
import onnxruntime as ort,numpy as np
from PIL import Image
so=ort.SessionOptions(); so.intra_op_num_threads=1; so.inter_op_num_threads=1
s=ort.InferenceSession('../box/models/rvm_resnet50.onnx',so,providers=['CPUExecutionProvider']); t0=time.time(); c=0
for d in sys.argv[1:]:
    o=d.replace('fr/','ma/'); os.makedirs(o,exist_ok=True); rec=[np.zeros([1,1,1,1],np.float32)]*4
    F=sorted(glob.glob(d+'/*.jpg'))
    # warm up on the first frame so the recurrent state settles
    for i,f in enumerate([F[0]]*4+F):
        im=np.asarray(Image.open(f).convert('RGB').resize((720,1280),Image.BOX))
        _,p,*rec=s.run(None,{'src':(im.astype(np.float32)/255).transpose(2,0,1)[None],'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':np.array([.4],np.float32)})
        if i<4: continue
        a=np.clip((p[0,0]-.12)/.76,0,1); out=np.zeros((1280,720,4),np.uint8); out[...,3]=a*255
        Image.fromarray(out).save(o+'/'+os.path.basename(f)[:-4]+'.png',compress_level=1); c+=1
        if c%50==0: print(c,round(time.time()-t0),flush=True)
print('done',c)
