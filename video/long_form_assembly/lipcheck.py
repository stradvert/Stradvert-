# lipcheck.py video t0 nframes x,y,w,h out.jpg audio_a [audio_b]: which sound track fits the picture?
# Every frame of a mouth crop with its time, and a 10 ms loudness strip of each track printed underneath.
# Pick a word that starts with b, p or m after a pause: the lips are shut for the frames just before the sound starts.
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

V = sys.argv[1]
t0 = float(sys.argv[2])
n = int(sys.argv[3])
x, y, w, h = [int(v) for v in sys.argv[4].split(',')]
out = sys.argv[5]
tracks = sys.argv[6:]
f0 = round(t0 * 30)
cw = 300
chh = int(cw * h / w)
p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{f0 / 30:.4f}', '-i', V, '-frames:v', str(n), '-an', '-vf',
                    f'crop={w}:{h}:{x}:{y},scale={cw}:{chh}:flags=lanczos,eq=brightness=0.08:contrast=1.5:gamma=1.25', '-pix_fmt', 'rgb24',
                    '-f', 'rawvideo', '-'], capture_output=True)
a = np.frombuffer(p.stdout, dtype=np.uint8)
k = len(a) // (cw * chh * 3)
F = a[:k * cw * chh * 3].reshape(k, chh, cw, 3)
cols = 12
sh = Image.new('RGB', (cols * cw, ((k + cols - 1) // cols) * (chh + 20)), (0, 0, 0))
d = ImageDraw.Draw(sh)
for i in range(k):
    X, Y = (i % cols) * cw, (i // cols) * (chh + 20)
    sh.paste(Image.fromarray(F[i]), (X, Y + 20))
    d.text((X + 4, Y + 4), f't={(f0 + i) / 30:.3f}', fill=(255, 255, 0))
sh.save(out, quality=90)
for f in tracks:
    q = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{f0 / 30:.4f}', '-i', f, '-t', f'{n / 30:.4f}', '-vn', '-ac', '1', '-ar', '16000',
                        '-f', 's16le', '-'], capture_output=True)
    s = np.frombuffer(q.stdout, dtype=np.int16).astype(np.float32)
    m = len(s) // 160
    e = np.sqrt((s[:m * 160].reshape(m, 160) ** 2).mean(axis=1))
    bar = ''.join(' .:-=+*#%@'[min(9, max(0, int((np.log10(max(v, 30)) - 1.5) * 4.0)))] for v in e)
    for i in range(0, len(bar), 100):
        print(f'{f0 / 30 + i / 100:8.2f} |{bar[i:i + 100]}|  {f[-24:]}')
print(out, sh.size)
