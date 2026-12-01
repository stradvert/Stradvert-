# first_minute.py file.mp4 [seconds] : what a viewer gets in the opening of a finished video. Cuts in each ten seconds, every word with
# its time, and a sheet with a frame every three seconds. Use it on the last video before building the next one's first minute: when
# is a person first on screen, when does a stranger first answer, how many teases come before a payoff.
import sys, os, subprocess, numpy as np, cv2
os.environ['HF_HUB_DISABLE_XET'] = '1'
f = sys.argv[1]; N = float(sys.argv[2]) if len(sys.argv) > 2 else 120.0
tag = os.path.splitext(os.path.basename(f))[0]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-t', str(N), '-i', f, '-vf', 'fps=10,scale=96:54,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96).astype(np.float32)
d = np.abs(fr[1:] - fr[:-1]).mean(axis=(1, 2))
cuts = [(i + 1) / 10 for i in range(len(d)) if d[i] > 14 and (i == 0 or d[i] > 2.2 * d[i - 1])]
cc = []
for c in cuts:
    if not cc or c - cc[-1] > 0.25:
        cc.append(c)
print(tag, 'cuts in the first', N, 's:', len(cc))
for a in range(0, int(N), 10):
    n = sum(1 for c in cc if a <= c < a + 10)
    print(f'  {a:3d} to {a + 10:3d} s: {n:2d} cuts', '#' * n)
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-t', str(N), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32)
from faster_whisper import WhisperModel
M = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=4)
segs, _ = M.transcribe(x, language='en', beam_size=5, vad_filter=True, condition_on_previous_text=False, temperature=0)
for s in segs:
    print(f'  {s.start:5.1f} to {s.end:5.1f}  {s.text.strip()}')
tiles = []
for t in np.arange(0, N, 3.0):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=384:216,format=bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    if len(r) < 384 * 216 * 3:
        continue
    im = np.frombuffer(r, np.uint8).reshape(216, 384, 3).copy()
    cv2.putText(im, f'{int(t // 60)}:{int(t % 60):02d}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 4); cv2.putText(im, f'{int(t // 60)}:{int(t % 60):02d}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)
    tiles.append(im)
rows = []
for i in range(0, len(tiles), 8):
    r = tiles[i:i + 8]
    while len(r) < 8:
        r.append(np.zeros_like(tiles[0]))
    rows.append(np.hstack(r))
cv2.imwrite(tag + '_open.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
print(tag + '_open.jpg')
