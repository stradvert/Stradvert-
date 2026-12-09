"""sync.py <clip wav or video> <source wav or video> t0 t1 : find where a clip's sound plays inside a stretch of a source
(a phone playing the clip on camera). Prints the best start time in the source, from two measures, and how sure each is."""
import sys, subprocess
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt, stft
clip, src, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
SR = 16000


def rd(p, a=None, b=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}'] if a is not None else []) + ['-i', p, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).astype(np.float64)


x = rd(clip); y = rd(src, t0, t1)
bp = butter(4, [300, 3400], 'bp', fs=SR, output='sos')
xb, yb = sosfilt(bp, x), sosfilt(bp, y)


def best(c, hop_s, label, lead=0.0):
    k = int(np.argmax(c)); pk = c[k]
    w = max(1, int(0.5 / hop_s)); c2 = c.copy(); c2[max(0, k - w):k + w] = -1e9
    second = c2.max()
    z = (pk - np.median(c)) / (np.std(c) + 1e-12)
    print(f'  {label}: clip starts at {t0 + k * hop_s - lead:.3f} s in the source   peak z {z:.1f}   peak over next best {pk / (abs(second) + 1e-12):.2f}')
    return t0 + k * hop_s - lead


# 1) waveform cross-correlation with whitening (GCC-PHAT style on the whole stretch)
n = len(yb) + len(xb)
N = 1 << int(np.ceil(np.log2(n)))
X = np.fft.rfft(xb, N); Y = np.fft.rfft(yb, N)
G = Y * np.conj(X); G /= (np.abs(G) + 1e-9)
cc = np.fft.irfft(G, N)[:len(yb)]
a = best(cc, 1 / SR, 'waveform (phase)')
# 2) envelope correlation in bands (robust to a phone speaker and open air)
def env(sig):
    f, tt, Z = stft(sig, fs=SR, nperseg=512, noverlap=512 - 160)
    M = np.abs(Z)
    bands = [(300, 700), (700, 1400), (1400, 2400), (2400, 3800)]
    E = np.stack([np.log(M[(f >= lo) & (f < hi)].mean(0) + 1e-6) for lo, hi in bands])
    D = np.maximum(0, np.diff(E, axis=1))
    return D - D.mean(1, keepdims=True)
ex, ey = env(xb), env(yb)
c = sum(fftconvolve(ey[i], ex[i][::-1], mode='valid') for i in range(ex.shape[0])) if ey.shape[1] >= ex.shape[1] else np.zeros(1)
b = best(c, 160 / SR, 'onsets in four bands')
print('  the two agree to %.0f ms' % (abs(a - b) * 1000))
