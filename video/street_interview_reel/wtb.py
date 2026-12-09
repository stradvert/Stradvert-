"""wtb.py <wav> <out prefix> <models, comma> t0 t1 [t0 t1 ...] : words of many short windows, each model loaded once."""
import os, sys, subprocess, json
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
import numpy as np
from faster_whisper import WhisperModel
MODELS = {'turbo': 'mobiuslabsgmbh/faster-whisper-large-v3-turbo', 'medium': 'Systran/faster-whisper-medium.en',
          'small': 'Systran/faster-whisper-small', 'smallen': 'Systran/faster-whisper-small.en'}
path, pref, names = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
a = [float(x) for x in sys.argv[4:]]
wins = list(zip(a[0::2], a[1::2]))
cuts = {}
for t0, t1 in wins:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
    cuts[(t0, t1)] = np.frombuffer(r.stdout, np.float32)
for n in names:
    m = WhisperModel(MODELS[n], device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
    with open(f'{pref}.{n}.txt', 'w') as f:
        for (t0, t1), x in cuts.items():
            segs, info = m.transcribe(x, word_timestamps=True, beam_size=5, condition_on_previous_text=False, language='en', vad_filter=False)
            out = []
            for s in segs:
                for w in s.words: out.append(f"{w.word.strip()}@{t0 + w.start:.2f}")
            line = f"[{t0}-{t1}] " + ' '.join(out)
            f.write(line + '\n'); f.flush(); print(n, line); sys.stdout.flush()
    del m
