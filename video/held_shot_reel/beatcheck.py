# beatcheck.py : where the hits of a cut score sit against a beat grid (ms early or late at every beat, low band and snare band).
#   python3 -I beatcheck.py score.wav beat_seconds n_beats
import sys, soundfile as sf, numpy as np
from scipy.signal import butter, sosfilt
x, sr = sf.read(sys.argv[1]); m = x.mean(1) if x.ndim > 1 else x
beat, nb = float(sys.argv[2]), int(sys.argv[3])
def onset(lo, hi):
    y = sosfilt(butter(4, [lo, hi], btype='band', fs=sr, output='sos'), m)
    hop = int(sr * 0.002); e = np.array([np.sqrt((y[i:i + hop * 3] ** 2).mean()) for i in range(0, len(y) - hop * 3, hop)])
    return np.maximum(0, np.diff(20 * np.log10(e + 1e-7))), hop
for name, (lo, hi) in dict(low=(40, 150), snare=(1500, 6000)).items():
    d, hop = onset(lo, hi); out = []; offs = []
    for b in range(nb):
        t = b * beat; i0 = max(0, int((t - 0.08) * sr / hop)); i1 = min(len(d), int((t + 0.10) * sr / hop))
        if i1 <= i0: break
        j = i0 + int(np.argmax(d[i0:i1])); o = (j * hop / sr - t) * 1000; out.append('%d:%+.0f(%.0f)' % (b, o, d[j]))
        if d[j] >= 9: offs.append(o)
    print('%-5s' % name, ' '.join(out), '| strong hits: mean %+.1f ms, spread %.1f ms' % (np.mean(offs), np.std(offs)) if offs else '')
