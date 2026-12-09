"""cutpairs.py <mp4> <out prefix> t1 t2 ... : the frames either side of every cut of a finished file, as sheets.

For each cut time (output seconds, the "pic to" values of the plan) it pulls frames n-2, n-1, n, n+1 with n = round(t * fps).
The red line sits before frame n. A cut can land one frame either side of it: what matters is that no frame of another shot
sits between the two pictures (a piece of an inserted clip that starts before the clip's own shot change shows up here)."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw

p, pre = sys.argv[1], sys.argv[2]; ts = [float(x) for x in sys.argv[3:]]
r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', p],
                   capture_output=True, text=True).stdout.strip().split('/')
fps = float(r[0]) / float(r[1]) if len(r) == 2 else float(r[0])
W, H = 216, 384
want = sorted({n + k for t in ts for n in [round(t * fps)] for k in (-2, -1, 0, 1) if n + k >= 0})
sel = '+'.join(f'eq(n\\,{n})' for n in want)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f"select='{sel}',scale={W}:{H}", '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); idx = {n: i for i, n in enumerate(want)}
per = 4                                                  # cuts a sheet
for s in range(0, len(ts), per):
    grp = ts[s:s + per]; im = Image.new('RGB', (W * 4, H * len(grp)), (20, 20, 20)); d = ImageDraw.Draw(im)
    for row, t in enumerate(grp):
        n = round(t * fps)
        for c, k in enumerate([n - 2, n - 1, n, n + 1]):
            if k not in idx or idx[k] >= len(fr): continue
            im.paste(Image.fromarray(fr[idx[k]]), (c * W, row * H))
            d.rectangle([c * W, row * H, c * W + 74, row * H + 14], fill=(0, 0, 0)); d.text((c * W + 3, row * H + 1), f"{t:.2f} f{k}", fill=(255, 255, 0))
        d.line([2 * W, row * H, 2 * W, row * H + H], fill=(255, 0, 0), width=2)
    out = f"{pre}_{s // per:02d}.jpg"; im.save(out, quality=88); print(out)
