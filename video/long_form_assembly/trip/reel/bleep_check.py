# bleep_check.py : is anything but the censor tone inside each bleep, and what is heard in the 100 ms before it?
#   VARIANT=A python3 bleep_check.py      (from the long form's build folder)
# For each bleep in the cut: the level of the tone, the level of what is left once the 1 kHz tone is taken out (speech stem and
# finished mix), and the level of the stem in 10 ms steps over the 100 ms before the tone starts.
import sys, os, subprocess
sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import soundfile as sf
import trip_reel as E

def db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-9)

def detone(x, sr, f=1000.0):
    t = np.arange(len(x)) / sr
    A = np.stack([np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)], axis=1)
    c, *_ = np.linalg.lstsq(A, x, rcond=None)
    return x - A @ c

sp, sr = sf.read(E.R + '/speech.wav')
sp = sp.mean(axis=1) if sp.ndim > 1 else sp
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', E.R + '/reel.mp4', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
mx = np.frombuffer(pcm, np.float32).astype(np.float64)
for p in E.P:
    for b0, b1 in p.get('bleep') or []:
        t0 = p['at'] / E.FPS + (b0 - p['t0'])
        t1 = p['at'] / E.FPS + (b1 - p['t0'])
        i0, i1 = int((t0 + 0.012) * sr), int((t1 - 0.012) * sr)
        tone, rest = db(sp[i0:i1]), db(detone(sp[i0:i1], sr))
        mrest = db(detone(mx[i0:i1], sr))
        pre = [db(sp[int((t0 - 0.10 + k * 0.01) * sr):int((t0 - 0.09 + k * 0.01) * sr)]) for k in range(10)]
        word = db(sp[int((t0 - 0.45) * sr):int((t0 - 0.05) * sr)])
        print(f"{E.VARIANT} piece {p['i']:2d} bleep {t0:6.2f}-{t1:6.2f} s  tone {tone:6.1f} dB  stem without tone {rest:6.1f} dB  mix without tone {mrest:6.1f} dB (music)")
        print(f"      his words before it {word:6.1f} dB; the 100 ms before the tone, 10 ms steps: " + ' '.join(f'{v:5.1f}' for v in pre))
