# Note onsets and tempo of a short recording of a song.
#   python3 -I onsets.py rec.wav
import sys, numpy as np, soundfile as sf
from scipy.signal import stft, find_peaks
x, sr = sf.read(sys.argv[1]); x = x.mean(1) if x.ndim > 1 else x
print('length %.3f s  rate %d  peak %.3f  rms %.4f' % (len(x) / sr, sr, np.abs(x).max(), np.sqrt((x ** 2).mean())))
hop = 256; n = 2048
f, t, Z = stft(x, sr, nperseg=n, noverlap=n - hop, boundary=None, padded=False)
M = np.log1p(200 * np.abs(Z))
t = t + 0.0
def flux(lo, hi):
    b = (f >= lo) & (f < hi)
    d = np.diff(M[b], axis=1); d[d < 0] = 0
    return np.r_[0, d.sum(0)]
fl = flux(60, 8000); fb = flux(40, 260); fm = flux(260, 2000); fh = flux(2000, 8000)
# level over time
lv = np.sqrt(np.convolve(x ** 2, np.ones(int(sr * 0.05)) / (sr * 0.05), 'same'))
first = np.argmax(lv > 0.02 * lv.max()) / sr
print('sound starts at about %.3f s; level in 1 s steps (dB):' % first, ' '.join('%.0f' % (20 * np.log10(np.sqrt((x[int(a * sr):int((a + 1) * sr)] ** 2).mean()) + 1e-9)) for a in range(int(len(x) / sr))))
pk, pr = find_peaks(fl, height=fl.max() * 0.12, distance=int(0.07 * sr / hop))
print('onsets (time s, strength, share of the strength below 260 Hz / 260 to 2k / above 2k):')
on = []
for p in pk:
    tot = fb[p] + fm[p] + fh[p] + 1e-9
    on.append((t[p], fl[p] / fl.max()))
    print('  %6.3f  %.2f   low %.2f mid %.2f high %.2f' % (t[p], fl[p] / fl.max(), fb[p] / tot, fm[p] / tot, fh[p] / tot))
on = np.array(on)
d = np.diff(on[:, 0])
print('gaps between onsets:', ' '.join('%.3f' % v for v in d))
# tempo by autocorrelation of the onset curve
env = fl - fl.mean(); ac = np.correlate(env, env, 'full')[len(env) - 1:]
lag = np.arange(len(ac)) * hop / sr
m = (lag > 0.15) & (lag < 3.0)
pk2, _ = find_peaks(ac[m], height=ac[m].max() * 0.25)
print('autocorrelation peaks (lag s, strength):', ' '.join('%.3f:%.2f' % (lag[m][p], ac[m][p] / ac[0]) for p in pk2[:16]))
np.save(sys.argv[1] + '.flux.npy', np.c_[t, fl, fb, fm, fh])
