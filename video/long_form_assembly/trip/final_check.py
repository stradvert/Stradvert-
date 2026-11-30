# final_check.py file.mp4 : run in the project folder, on the file being sent, not the working files. Transcribes all of it and
# searches for what must not be heard (ban.txt in the project folder, one word or name a line: never in this repo), looks for dark or
# frozen stretches, and measures loudness and peak. It found a swear in the natural sound under a silent-looking b-roll shot.
import sys, os, subprocess, re, json, numpy as np
os.environ['HF_HUB_DISABLE_XET'] = '1'
f = sys.argv[1]
r = subprocess.run(['ffmpeg', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('loudness', re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1], 'LUFS, true peak', re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', r)[-1], 'dBFS')
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'fps=2,scale=64:36,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 36, 64).astype(np.float32)
lum = fr.mean(axis=(1, 2))
dark = [i / 2 for i in range(len(lum)) if lum[i] < 14]
same = [i / 2 for i in range(1, len(fr)) if np.abs(fr[i] - fr[i - 1]).mean() < 0.15]
def runs(ts):
    out = []
    for t in ts:
        if out and t - out[-1][1] <= 0.5:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [(a, b) for a, b in out if b - a >= 1.0]
print('length', round(dur, 2), 's; dark stretches over a second:', runs(dark), '; frozen stretches over a second:', runs(same))
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32)
from faster_whisper import WhisperModel
M = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=4)
segs, _ = M.transcribe(x, language='en', beam_size=5, vad_filter=True, condition_on_previous_text=False, temperature=0)
txt = []
for s in segs:
    txt.append((s.start, s.text.strip()))
full = ' '.join(t for _, t in txt)
open(os.path.splitext(f)[0] + '_transcript.txt', 'w').write('\n'.join(f'{int(a // 60)}:{a % 60:04.1f}  {t}' for a, t in txt))
BAN = [w.strip().lower() for w in open('ban.txt') if w.strip()] if os.path.exists('ban.txt') else []      # the private list stays in the project folder
hits = [(b, [f'{int(a // 60)}:{a % 60:04.1f} {t}' for a, t in txt if b in t.lower()]) for b in BAN]
print('words searched:', len(BAN), '; found:', [(b, h) for b, h in hits if h])
print('words in the transcript:', len(full.split()))
