"""grab.py <out.jpg> <tile_w> <cols> <file>@<t>[,<t>...] [...] : frames from finished files on one sheet (seeks half a frame early)."""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
def frame(p, t, tw):
    j = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')
    W, H = int(j[0]), int(j[1]); th = int(round(tw * H / W / 2)) * 2
    ss = max(0.0, t - 1 / 60)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.4f}', '-i', p, '-frames:v', '1', '-vf', f'scale={tw}:{th}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(th, tw, 3)), th
def main(out, tw, cols, specs):
    tiles = []
    for s in specs:
        p, ts = s.split('@')
        for t in ts.split(','):
            im, th = frame(p, float(t), tw)
            d = ImageDraw.Draw(im); lab = f"{os.path.basename(p)[:-4]} {float(t):.2f}"
            d.rectangle([0, 0, 8 + 7 * len(lab), 16], fill=(0, 0, 0)); d.text((3, 2), lab, fill=(255, 255, 0))
            tiles.append(im)
    hmax = max(t.size[1] for t in tiles); rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (cols * tw, rows * hmax), (20, 20, 20))
    for i, t in enumerate(tiles): sh.paste(t, ((i % cols) * tw, (i // cols) * hmax))
    sh.save(out, quality=85); print(out, sh.size)
if __name__ == '__main__':
    a = sys.argv[1:]; main(a[0], int(a[1]), int(a[2]), a[3:])
