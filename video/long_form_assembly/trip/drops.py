# drops.py track [track ...] : where a track steps up (a drop or an entry) and how much of it a phone can play.
# For each: the three biggest sustained steps in level (seconds, dB before and after, full band and below 150 Hz), and the share above 170 Hz after the step.
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt
SR = 22050
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    lo = sosfiltfilt(butter(4, 150, 'low', fs=SR, output='sos'), x)
    hi = sosfiltfilt(butter(4, 170, 'high', fs=SR, output='sos'), x)
    hop = int(0.05 * SR)
    n = len(x) // hop
    e = lambda y: np.array([np.mean(y[i * hop:(i + 1) * hop] ** 2) for i in range(n)]) + 1e-12
    ef, el, eh = e(x), e(lo), e(hi)
    db = lambda v: 10 * np.log10(np.mean(v))
    c = np.cumsum(np.concatenate([[0], ef])); cl = np.cumsum(np.concatenate([[0], el]))
    m = lambda cc, a, b: (cc[b] - cc[a]) / max(1, b - a)
    sc = np.full(n, -99.0)
    for i in range(int(6 / 0.05), n - int(22 / 0.05)):
        a4, b6 = i - 80, i + 120
        sc[i] = 10 * np.log10(m(c, i, b6) / m(c, a4, i)) + 0.6 * 10 * np.log10(m(cl, i, b6) / m(cl, a4, i))
    out, s2 = [], sc.copy()
    for _ in range(3):
        i = int(np.argmax(s2))
        if s2[i] < 2:
            break
        out.append(i)
        s2[max(0, i - 200):i + 200] = -99
    print(f"{f.split('/')[-1]:26s} {len(x) / SR:5.0f} s  overall {db(ef):6.1f} dB")
    for i in sorted(out):
        t = i * 0.05
        print(f"    step at {t:6.2f} s  full {db(ef[i - 80:i]):6.1f} -> {db(ef[i:i + 120]):6.1f}  low {db(el[i - 80:i]):6.1f} -> {db(el[i:i + 120]):6.1f}  "
              f"above 170 Hz after: {100 * np.sum(eh[i:i + 400]) / np.sum(ef[i:i + 400]):3.0f}%  loud for {np.sum(ef[i:i + 600] > 0.25 * np.mean(ef[i:i + 120])) * 0.05:4.0f} of 30 s")
