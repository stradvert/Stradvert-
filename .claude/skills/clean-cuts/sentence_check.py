#!/usr/bin/env python3
"""Check that cuts fall between sentences, not inside them.

sentence_check.py raw.mp4:12.5:18.2 [more cuts]   what is said before, inside and after each cut
sentence_check.py --final video.mp4 [more files]  what a viewer hears in the finished file, plus loudness and silences
"""
import re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

NAME = 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'
try: model = WhisperModel(NAME, device='cpu', compute_type='int8', cpu_threads=2, local_files_only=True)
except Exception: model = WhisperModel(NAME, device='cpu', compute_type='int8', cpu_threads=2)

def sound(f, a=0, d=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)

def hear(x, words=False):
    return model.transcribe(x, language='en', beam_size=5, word_timestamps=words, condition_on_previous_text=False)[0]

args = sys.argv[1:]
if not args: sys.exit(__doc__)
if args[0] == '--final':
    for f in args[1:]:
        log = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', f, '-vn', '-af', 'ebur128,silencedetect=n=-45dB:d=0.35', '-f', 'null', '-'], capture_output=True, text=True).stderr
        lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', log)
        print(f'## {f}  loudness {lufs[-1] if lufs else "?"}  silences {log.count("silence_start")}')
        for s in hear(sound(f)): print('  ', s.text.strip(), flush=True)
else:
    for cut in args:
        f, a, b = cut.rsplit(':', 2); a, b = float(a), float(b); s = max(0, a - 4)
        w = [(s + (q.start + q.end) / 2, q.word.strip()) for g in hear(sound(f, s, b + 4 - s), True) for q in g.words]
        say = lambda t: ' '.join(x for _, x in t)
        print(f'## {f} {a} to {b}\n   BEFORE  {say([x for x in w if x[0] < a][-9:])}\n   INSIDE  {say([x for x in w if a <= x[0] <= b])}\n   AFTER   {say([x for x in w if x[0] > b][:9])}', flush=True)
