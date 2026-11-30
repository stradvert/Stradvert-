# transcribe.py : follows the wav folder and writes a transcript with word times for each file. Stops when the ingest is done and nothing is left.
import os, sys, json, time, glob
os.environ['HF_HUB_DISABLE_XET'] = '1'
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
S = os.getcwd()
os.makedirs(S + '/tr', exist_ok=True)
m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=3)
while True:
    todo = [w for w in sorted(glob.glob(S + '/wav/*.wav'), key=os.path.getsize) if not w.endswith('.part.wav') and not os.path.exists(S + '/tr/' + os.path.basename(w)[:-4] + '.json')]
    if not todo:
        if os.path.exists(S + '/INGEST_DONE'):
            break
        time.sleep(20)
        continue
    w = todo[0]
    k = os.path.basename(w)[:-4]
    t0 = time.time()
    x, sr = sf.read(w, dtype='float32')
    seg, info = m.transcribe(x, beam_size=3, condition_on_previous_text=False, vad_filter=True, vad_parameters=dict(min_silence_duration_ms=600), word_timestamps=True, language='en')
    out = [{'s': round(s.start, 2), 'e': round(s.end, 2), 't': s.text.strip(), 'w': [[wd.word.strip(), round(wd.start, 2), round(wd.end, 2), round(wd.probability, 2)] for wd in (s.words or [])]} for s in seg]
    json.dump(out, open(S + '/tr/' + k + '.json', 'w'))
    print(f'{k}: {len(x) / sr:.0f}s of sound, {len(out)} lines, {time.time() - t0:.0f}s', flush=True)
open(S + '/TRANSCRIBE_DONE', 'w').write('done')
print('TRANSCRIBE_DONE', flush=True)
