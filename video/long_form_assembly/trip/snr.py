# snr.py <tag> : speech against music in every spoken piece, in the band a phone plays (300 to 3400 Hz), in 0.3 s windows.
# Prints each piece's median and worst margin over the windows where someone is talking.
import sys, json, numpy as np, soundfile as sf, scipy.signal as ss
X = sys.argv[1]
P = json.load(open(f'edl_{X}.json'))
sp, sr = sf.read(f'speech_{X}.wav', dtype='float32')
mu, _ = sf.read(f'music_{X}.wav', dtype='float32')
sos = ss.butter(4, [300, 3400], 'bp', fs=sr, output='sos')
f = lambda x: ss.sosfilt(sos, x.mean(axis=1) if x.ndim > 1 else x)
sp, mu = f(sp), f(mu)
n = min(len(sp), len(mu))
w = int(0.3 * sr)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
rows = {}
for p in P:
    if p['kind'] not in ('sync', 'voice') and not (p['kind'] == 'vo' and p.get('snd')):
        continue
    a, b = int(p['at'] / 30 * sr), min(n, int((p['at'] + p['n']) / 30 * sr))
    k = p.get('base') or p.get('vo') or p['id']
    r = rows.setdefault(k, [])
    for i in range(a, b - w + 1, w // 2):
        s, m = db(sp[i:i + w]), db(mu[i:i + w])
        if s > -45:
            r.append((s - m, s, m, i / sr))
bad = 0
for k, r in rows.items():
    if not r:
        continue
    d = sorted(x[0] for x in r)
    worst = min(r)
    flag = '  <-- LOW' if d[len(d) // 4] < 6 else ''
    bad += bool(flag)
    print(f"{k:8s} windows {len(r):3d}  median {np.median(d):5.1f} dB  lower quarter {d[len(d) // 4]:5.1f}  worst {worst[0]:5.1f} at {worst[3]:6.2f}s (speech {worst[1]:.0f}, music {worst[2]:.0f}){flag}")
print('pieces flagged', bad)
