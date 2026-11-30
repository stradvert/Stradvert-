# qc2.py <base id> [...] : a second listen to chosen pieces with the large model, from the speech bus, with word times
import os, sys, json, numpy as np, soundfile as sf
os.environ['HF_HUB_DISABLE_XET'] = '1'
from faster_whisper import WhisperModel
import scipy.signal as ss
B = os.getcwd()
P = json.load(open(B + '/edl.json'))
a, sr = sf.read(B + '/mix_raw.wav', dtype='float32')
M = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=4)
for b in sys.argv[1:]:
    ps = [p for p in P if p.get('base') == b or p['id'] == b]
    at, n = ps[0]['at'], sum(p['n'] for p in ps)
    x = a[at * 1600:(at + n) * 1600]
    x = x / (np.abs(x).max() + 1e-9) * 0.7
    x16 = np.concatenate([np.zeros(4000, np.float32), ss.resample_poly(x, 1, 3).astype(np.float32), np.zeros(4000, np.float32)])
    segs, _ = M.transcribe(x16, language='en', beam_size=5, vad_filter=False, condition_on_previous_text=False, temperature=0, word_timestamps=True)
    ws = [w for s in segs for w in s.words]
    print(f"{b:6s} {n / 30:5.2f}s | " + ' '.join(f"{w.word.strip()}@{w.start - 0.25:.1f}" for w in ws), flush=True)
