"""tx.py <a16.wav> <out stem> [model=turbo] : whole-file transcript with word times, written line by line (jsonl) so it can be read along."""
import os, sys, json, time
os.environ.setdefault('HF_HUB_DISABLE_XET', '1'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
MODELS = {'turbo': 'mobiuslabsgmbh/faster-whisper-large-v3-turbo', 'medium': 'Systran/faster-whisper-medium.en', 'large': 'Systran/faster-whisper-large-v3'}
src, out = sys.argv[1], sys.argv[2]; name = sys.argv[3] if len(sys.argv) > 3 else 'turbo'
A, sr = sf.read(src, dtype='float32'); assert sr == 16000; dur = len(A) / sr
m = WhisperModel(MODELS[name], device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('THREADS', '4')))
segs, info = m.transcribe(A, word_timestamps=True, vad_filter=True, vad_parameters={'min_silence_duration_ms': 400}, beam_size=5, language='en',
                          condition_on_previous_text=False, no_repeat_ngram_size=4, temperature=[0.0, 0.2, 0.4])
t0 = time.time(); words = []
with open(out + '.jsonl', 'w') as f:
    for s in segs:
        ws = [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2), 'p': round(w.probability, 2)} for w in s.words]
        words += ws
        f.write(json.dumps({'s': round(s.start, 2), 'e': round(s.end, 2), 't': s.text.strip(), 'lp': round(s.avg_logprob, 2), 'ns': round(s.no_speech_prob, 2), 'w': ws}) + '\n'); f.flush()
        print(f'{s.end / dur * 100:5.1f}%  {s.end:7.1f}s  elapsed {time.time() - t0:6.0f}s', flush=True)
json.dump(words, open(out + '.words.json', 'w'))
print('DONE', len(words), 'words', round(time.time() - t0), 's', flush=True)
