# lv.py : the level of the speech and of the music in windows of a reel's mix (the louder half of each), to see a quiet reply against the line before it.
#   python3 lv.py <variant folder> t0:t1[:label] ...
import sys, wave, numpy as np
R = sys.argv[1]
def rd(n):
    w = wave.open(f'{R}/{n}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2).mean(axis=1) / 32768; return x
sp, mu = rd('speech'), rd('music')
def lh(x, blk=1200):
    if len(x) < blk: return float(np.sqrt((x ** 2).mean() + 1e-12))
    bl = np.sqrt((x[:len(x) // blk * blk].reshape(-1, blk) ** 2).mean(axis=1))
    return float(np.sqrt((np.sort(bl)[len(bl) // 2:] ** 2).mean()))
db = lambda v: 20 * np.log10(v + 1e-9)
for a in sys.argv[2:]:
    q = a.split(':')
    t0, t1 = float(q[0]), float(q[1])
    s, m = sp[int(t0 * 48000):int(t1 * 48000)], mu[int(t0 * 48000):int(t1 * 48000)]
    print(f"{t0:6.2f}-{t1:6.2f} {q[2] if len(q) > 2 else '':14s} speech {db(lh(s)):6.1f}  music {db(np.sqrt((m ** 2).mean())):6.1f}  speech over music {db(lh(s)) - db(np.sqrt((m ** 2).mean())):5.1f} dB")
