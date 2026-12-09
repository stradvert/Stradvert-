"""strip.py <clip> t0 t1 step [cols=8] [tw=225] [out.jpg] : frames of a local clip with their times on one sheet (one decode pass)."""
import sys, os, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
path, t0, t1, step = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 8; tw = int(sys.argv[6]) if len(sys.argv) > 6 else 225
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation:stream_tags=rotate', '-of', 'json', path], capture_output=True, text=True).stdout)['streams'][0]
W, H = j['width'], j['height']
rot = 0
for sd in j.get('side_data_list', []) or []:
    if 'rotation' in sd: rot = int(sd['rotation'])
if abs(rot) in (90, 270): W, H = H, W
th = int(tw * H / W) // 2 * 2
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0 + step:.3f}', '-i', path, '-vf', f'fps=1/{step}:start_time=0:round=down,scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, th, tw, 3)
fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
rows = (len(fr) + cols - 1) // cols
sh = Image.new('RGB', (cols * tw, rows * th))
for k, f in enumerate(fr):
    im = Image.fromarray(f); t = t0 + k * step
    ImageDraw.Draw(im).text((5, 3), f'{t:.1f}', fill=(255, 255, 0), font=fnt, stroke_width=2, stroke_fill=(0, 0, 0))
    sh.paste(im, ((k % cols) * tw, (k // cols) * th))
JOB = os.environ.get('REEL_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = sys.argv[7] if len(sys.argv) > 7 else JOB + '/out/st/strip_%s_%d.jpg' % (os.path.basename(path)[:14].replace(' ', '_'), int(t0))
sh.save(o, quality=84); print(o, len(fr), 'frames', sh.size)
