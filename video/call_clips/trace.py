"""trace.py t0 t1 [step_ms=10] : level of the recording in small steps (full band, and above 3.5 kHz)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al, numpy as np
from scipy.signal import butter, sosfilt
t0, t1 = float(sys.argv[1]), float(sys.argv[2]); st = float(sys.argv[3]) / 1000 if len(sys.argv) > 3 else 0.01
x, sr = al.rd(al.A48, t0, t1); x = np.asarray(x, np.float32)
if x.ndim > 1: x = x.mean(1)
hi = sosfilt(butter(4, 3500, 'hp', fs=sr, output='sos'), x)
n = int(sr * st); out = []
for k in range(0, len(x) - n + 1, n):
    a = 20 * np.log10(np.sqrt(np.mean(x[k:k+n] ** 2)) + 1e-9); b = 20 * np.log10(np.sqrt(np.mean(hi[k:k+n] ** 2)) + 1e-9)
    out.append(f"{t0 + k / sr:.2f}:{a:.0f}/{b:.0f}")
for i in range(0, len(out), 10): print('  '.join(out[i:i+10]))
