"""hl.py <out.jpg> <mp4>@<t,t,...> [...] : the band under the headline panel, from finished files (one row per file).
Vertical: rows 440 to 780. Square: rows 190 to 450. Half size."""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
def frame(p, t):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True)
    w, h = [int(x) for x in r.stdout.strip().split(',')[:2]]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t - 1 / 60):.4f}', '-i', p, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(h, w, 3))
rows = []
for a in sys.argv[2:]:
    p, ts = a.split('@'); ts = [float(x) for x in ts.split(',')]
    ims = []
    for t in ts:
        im = frame(p, t)
        band = (440, 780) if im.height > im.width else (190, 450)
        c = im.crop((0, band[0], im.width, band[1])); c = c.resize((c.width // 2, c.height // 2))
        d = ImageDraw.Draw(c); d.rectangle((0, 0, 150, 14), fill=(0, 0, 0)); d.text((3, 1), f"{p.split('/')[-1][:-4]} {t:.1f}", fill=(255, 255, 0))
        ims.append(c)
    rows.append(ims)
W = max(sum(i.width for i in r) for r in rows); H = sum(r[0].height for r in rows)
m = Image.new('RGB', (W, H), (20, 20, 20)); y = 0
for r in rows:
    x = 0
    for i in r: m.paste(i, (x, y)); x += i.width
    y += r[0].height
m.save(sys.argv[1], quality=90); print(sys.argv[1], m.size)
