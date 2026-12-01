# readback.py [mix.wav] : every spoken piece of the finished mix, transcribed and read against its caption.
# Prints the share of the caption's words that are heard, lowest first, so the weak ones get a second listen (qc2.py).
import os, sys, json, re, numpy as np, soundfile as sf, scipy.signal as ss
os.environ['HF_HUB_DISABLE_XET'] = '1'
from faster_whisper import WhisperModel
B = os.getcwd()
P = json.load(open(B + '/edl.json'))
a, sr = sf.read(sys.argv[1] if len(sys.argv) > 1 else B + '/mix.wav', dtype='float32')
a = a.mean(axis=1) if a.ndim > 1 else a
M = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=3)
norm = lambda s: [w for w in re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('’', "'")).split() if w and not set(w) <= set("*'")]
groups = {}
for p in P:
    if p['kind'] == 'sync' or (p['kind'] == 'vo' and p.get('snd')):
        groups.setdefault(p.get('base') or p.get('vo') or p['id'], []).append(p)
rows = []
for k, ps in groups.items():
    at, n = ps[0]['at'], sum(p['n'] for p in ps)
    x = a[int(at / 30 * sr):int((at + n) / 30 * sr)]
    x = x / (np.abs(x).max() + 1e-9) * 0.7
    x16 = np.concatenate([np.zeros(4000, np.float32), ss.resample_poly(x, 1, sr // 16000).astype(np.float32), np.zeros(4000, np.float32)])
    segs, _ = M.transcribe(x16, language='en', beam_size=5, vad_filter=False, condition_on_previous_text=False, temperature=0)
    heard = ' '.join(s.text.strip() for s in segs)
    cap = ps[0].get('cap') or ps[0].get('text') or ''
    cw, hw = norm(cap), norm(heard)
    left = list(hw)
    hit = 0
    for w in cw:
        if w in left:
            left.remove(w)
            hit += 1
    rows.append((hit / max(1, len(cw)), k, at / 30, cap, heard))
rows.sort()
for r in rows:
    flag = '  <--' if r[0] < 0.7 else ''
    print(f"{r[0]:.2f} {r[1]:6s} {int(r[2] // 60)}:{r[2] % 60:04.1f}{flag}\n     cap:   {r[3]}\n     heard: {r[4]}")
print('pieces', len(rows), 'under 0.7:', sum(r[0] < 0.7 for r in rows))
