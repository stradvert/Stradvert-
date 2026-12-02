# lvl_check.py : for every spoken stretch, the voice level and the music level in the band a phone plays, and the gap between them
import json, wave, numpy as np, scipy.signal as ss
sr = 48000
def rd(f):
    w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768.0
    return x.mean(axis=1)
P = json.load(open('edl.json'))
sp, mu = rd('speech.wav'), rd('music.wav')
sos = ss.butter(4, [300, 3400], 'bp', fs=sr, output='sos')
spb, mub = ss.sosfilt(sos, sp), ss.sosfilt(sos, mu)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
groups = {}
for p in P:
    if p['kind'] in ('sync', 'voice') or (p['kind'] == 'vo' and (p.get('snd') or p.get('va'))):
        groups.setdefault((p.get('base') or p.get('vo') or p['id'], p['kind'] == 'vo' and bool(p.get('va'))), []).append(p)
rows = []
for (key, isvo), ps in groups.items():
    a, b = ps[0]['at'] * 1600, min(len(sp), (ps[-1]['at'] + ps[-1]['n']) * 1600)
    w = int(0.3 * sr)
    v = [db(spb[i:i + w]) for i in range(a, b - w, w // 2)]
    v = [x for x in v if x > -45]
    if len(v) < 2:
        continue
    loud = float(np.median(v))
    m = db(mub[a:b])
    rows.append((ps[0]['at'] / 30, key, isvo, loud, m, loud - m))
vo = [r for r in rows if r[2]]; sy = [r for r in rows if not r[2]]
print('voiceover lines', len(vo), 'median voice %.1f dB' % np.median([r[3] for r in vo]), 'range %.1f to %.1f' % (min(r[3] for r in vo), max(r[3] for r in vo)))
print('on-camera stretches', len(sy), 'median voice %.1f dB' % np.median([r[3] for r in sy]), 'range %.1f to %.1f' % (min(r[3] for r in sy), max(r[3] for r in sy)))
print('\nvoiceover lines: time, id, voice dB, music dB, gap')
for r in vo:
    print('%6.1f %-8s %6.1f %6.1f %5.1f %s' % (r[0], r[1], r[3], r[4], r[5], '  <-- music close' if r[5] < 9 and r[4] > -70 else ''))
print('\non-camera stretches with music closer than 9 dB:')
for r in sy:
    if r[5] < 9 and r[4] > -70:
        print('%6.1f %-8s %6.1f %6.1f %5.1f' % (r[0], r[1], r[3], r[4], r[5]))
