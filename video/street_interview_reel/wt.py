"""wt.py <wav or video> t0 t1 [t0 t1 ...] : words of a stretch of a file with times, from a speech model (WMODEL to change).
The stretch is cut out first, so times do not drift across a long file. Only cached models: large-v3-turbo (default) and medium.en."""
import os, sys, subprocess
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
import numpy as np
from faster_whisper import WhisperModel
MODELS = {'turbo': 'mobiuslabsgmbh/faster-whisper-large-v3-turbo', 'medium': 'Systran/faster-whisper-medium.en'}
name = MODELS.get(os.environ.get('WMODEL', 'turbo'), os.environ.get('WMODEL'))
m = WhisperModel(name, device='cpu', compute_type='int8', cpu_threads=4)
path = sys.argv[1]; a = [float(x) for x in sys.argv[2:]]
for t0, t1 in zip(a[0::2], a[1::2]):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32)
    g = float(os.environ.get('GAIN', '1')); x = np.clip(x * g, -1, 1)
    segs, info = m.transcribe(x, word_timestamps=True, beam_size=5, condition_on_previous_text=False, language='en', vad_filter=False)
    out = []
    for s in segs:
        for w in s.words: out.append(f"{w.word.strip()}@{t0 + w.start:.2f}-{t0 + w.end:.2f}")
    print(f"[{t0}-{t1}]", ' '.join(out)); sys.stdout.flush()
