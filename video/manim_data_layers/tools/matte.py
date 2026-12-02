# Square crop (1080x1080) of every frame into sq/, and a Robust Video Matting alpha into al/ (recurrent state reset on each shot).
import sys, os, time, numpy as np, onnxruntime as ort
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import SHOTS
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession("models/rvm_resnet50_fp32.onnx", so, providers=["CPUExecutionProvider"])
os.makedirs("sq", exist_ok=True); os.makedirs("al", exist_ok=True)
dr = np.array([0.4], dtype=np.float32); t0 = time.time(); n = 0
for key, a, b, sc, x0, look in SHOTS:
    rec = [np.zeros([1, 1, 1, 1], dtype=np.float32)] * 4
    frames = list(range(a, b)); seq = [frames[0]] * 3 + frames
    for j, f in enumerate(seq):
        im = Image.open(f"fr/{f+1:05d}.jpg").convert("RGB").crop((x0, 0, x0 + 1080, 1080))
        src = (np.asarray(im, dtype=np.float32) / 255).transpose(2, 0, 1)[None]
        fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dr})
        if j >= 3:
            im.save(f"sq/{f+1:05d}.png", compress_level=1)
            Image.fromarray((np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8)).save(f"al/{f+1:05d}.png", compress_level=1); n += 1
    print(key, round(time.time() - t0, 1), "s", n, "frames", flush=True)
