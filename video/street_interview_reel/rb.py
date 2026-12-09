# rb.py : read back finished sound (wav or mp4) and search it for words that must not be heard.
# usage: python3 -I rb.py [--words file] file [file ...]     WMODEL=turbo|medium|large   (the words file is private: one term a line)
import os, sys, subprocess, re
os.environ.setdefault('HF_HUB_DISABLE_XET', '1'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
import numpy as np
from faster_whisper import WhisperModel
MODELS = {'turbo': 'mobiuslabsgmbh/faster-whisper-large-v3-turbo', 'medium': 'Systran/faster-whisper-medium.en', 'large': 'Systran/faster-whisper-large-v3'}
a = sys.argv[1:]; words = []
if a and a[0] == '--words':
    words = [l.strip().lower() for l in open(a[1]) if l.strip() and not l.startswith('#')]; a = a[2:]
name = os.environ.get('WMODEL', 'turbo')
m = WhisperModel(MODELS[name], device='cpu', compute_type='int8', cpu_threads=4)
for f in a:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
    A = np.frombuffer(r.stdout, np.float32)
    segs, info = m.transcribe(A, word_timestamps=True, beam_size=5, condition_on_previous_text=False, language='en', vad_filter=False)
    out = [f'[{s.start:5.1f}] ' + s.text.strip() for s in segs]
    print('==', os.path.basename(f), f'{len(A)/16000:.1f}s', name); print('\n'.join(out))
    flat = re.sub(r'[^a-z0-9 ]', ' ', ' '.join(out).lower()); squashed = flat.replace(' ', '')
    hits = [w for w in words if re.sub(r'[^a-z0-9]', '', w) in squashed]
    if words: print('  must-not-hear search:', 'CLEAR (%d terms)' % len(words) if not hits else 'HIT %s' % hits)
    sys.stdout.flush()
    open(f + f'.rb.{name}.txt', 'w').write('\n'.join(out) + '\n')
