# rb.py : read back finished sound (wav or mp4). usage: python3 -I rb.py file [file ...]   prints the words heard.
import os, sys, subprocess, json
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
m = WhisperModel(os.environ.get('WMODEL', 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'), device='cpu', compute_type='int8', cpu_threads=4)
for f in sys.argv[1:]:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
    A = np.frombuffer(r.stdout, np.float32)
    segs, info = m.transcribe(A, word_timestamps=True, beam_size=5, condition_on_previous_text=False, language='en', vad_filter=False)
    out = []
    for s in segs:
        out.append(f'[{s.start:5.1f}] ' + s.text.strip())
    print('==', os.path.basename(f), f'{len(A)/16000:.1f}s'); print('\n'.join(out)); sys.stdout.flush()
    open(f + '.rb.txt', 'w').write('\n'.join(out) + '\n')
