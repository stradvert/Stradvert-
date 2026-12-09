"""wt.py t0 t1 [t0 t1 ...] : words of a stretch of the recording with times, from the large speech model (WMODEL to change).
The stretch is cut out first, so times do not drift across a long file."""
import os, sys
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, al
from faster_whisper import WhisperModel
m = WhisperModel(os.environ.get('WMODEL', 'Systran/faster-whisper-medium.en'), device='cpu', compute_type='int8', cpu_threads=4)
a = [float(x) for x in sys.argv[1:]]
for t0, t1 in zip(a[0::2], a[1::2]):
    x, sr = al.rd(al.A16, t0, t1); x = np.asarray(x, np.float32)
    g = float(os.environ.get('GAIN', '1'));  x = np.clip(x * g, -1, 1)
    segs, info = m.transcribe(x, word_timestamps=True, beam_size=5, condition_on_previous_text=False, language='en' if not os.environ.get('WMODEL','medium.en').endswith('.en') and 'medium.en' not in os.environ.get('WMODEL','medium.en') else None, vad_filter=False)
    out = []
    for s in segs:
        for w in s.words: out.append(f"{w.word.strip()}@{t0 + w.start:.2f}-{t0 + w.end:.2f}")
    print(f"[{t0}-{t1}]", ' '.join(out)); sys.stdout.flush()
