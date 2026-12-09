"""strip.py path t0 t1 step [cols] [tw] : frames of a local clip with their times, as one sheet (to pick b-roll seconds)."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng, numpy as np
from PIL import Image, ImageDraw, ImageFont
path, t0, t1, step = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 8; tw = int(sys.argv[6]) if len(sys.argv) > 6 else 225
vi = eng.vinfo(path); th = int(tw * vi['h'] / vi['w']) // 2 * 2
ts = list(np.arange(t0, t1 + 1e-6, step)); ims = []
fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
for t in ts:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    if len(r) < tw * th * 3: continue
    im = Image.fromarray(np.frombuffer(r, np.uint8).reshape(th, tw, 3))
    ImageDraw.Draw(im).text((5, 3), f'{t:.1f}', fill=(255, 255, 0), font=fnt, stroke_width=2, stroke_fill=(0, 0, 0)); ims.append(im)
rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (cols * tw, rows * th))
for k, im in enumerate(ims): sh.paste(im, ((k % cols) * tw, (k // cols) * th))
o = eng.C + f'/out/st/strip_{os.path.basename(path)[:18]}_{int(t0)}.jpg'; sh.save(o, quality=84); print(o, len(ims))
