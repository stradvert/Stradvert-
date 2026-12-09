"""trace.py <wav or video> t0 t1 [step_ms=10] : level in small steps (full band / above 3.5 kHz), to place a cut by hand."""
import sys, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
p, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); st = float(sys.argv[4]) / 1000 if len(sys.argv) > 4 else 0.01
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', p, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); sr = 48000
hi = sosfilt(butter(4, 3500, 'hp', fs=sr, output='sos'), x)
n = int(sr * st); out = []
for k in range(0, len(x) - n + 1, n):
    a = 20 * np.log10(np.sqrt(np.mean(x[k:k+n] ** 2)) + 1e-9); b = 20 * np.log10(np.sqrt(np.mean(hi[k:k+n] ** 2)) + 1e-9)
    out.append(f"{t0 + k / sr:.2f}:{a:.0f}/{b:.0f}")
for i in range(0, len(out), 10): print('  '.join(out[i:i+10]))
