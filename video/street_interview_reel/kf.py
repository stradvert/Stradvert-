"""kf.py <raw> [t0 t1] [every=1] [cols=12] [tw=180] : sheets of the raw's keyframes with their times (decodes keyframes only, so a
long 4K raw is read in a minute or two). For finding every walk-up before any exact frame is pulled."""
import sys, os, subprocess, json, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]
path = a[0]
t0 = float(a[1]) if len(a) > 2 else 0.0; t1 = float(a[2]) if len(a) > 2 else None
rest = a[3:] if len(a) > 2 else a[1:]
every = int(rest[0]) if len(rest) > 0 else 1; cols = int(rest[1]) if len(rest) > 1 else 12; tw = int(rest[2]) if len(rest) > 2 else 180
JOB = os.environ.get('REEL_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation', '-of', 'json', path], capture_output=True, text=True).stdout)['streams'][0]
W, H = j['width'], j['height']
for sd in j.get('side_data_list', []) or []:
    if 'rotation' in sd and abs(int(sd['rotation'])) in (90, 270): W, H = H, W
th = int(tw * H / W) // 2 * 2
T0 = time.time()
seek = ['-ss', f'{t0:.3f}'] if t0 > 0 else []
dur = ['-t', f'{t1 - t0:.3f}'] if t1 is not None else []
# keyframe times (packet flags, no decode)
pk = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0'] +
                    (['-read_intervals', f'{t0}%{t1}'] if t1 is not None else []) + [path], capture_output=True, text=True).stdout
kts = sorted(float(l.split(',')[0]) for l in pk.splitlines() if l and 'K' in l.split(',')[-1] and l.split(',')[0] not in ('N/A', ''))
kts = [t for t in kts if t >= t0 - 0.01 and (t1 is None or t <= t1 + 0.01)]
raw = subprocess.Popen(['ffmpeg', '-v', 'error', '-skip_frame', 'nokey'] + seek + ['-i', path] + dur + ['-an', '-vsync', '0', '-vf', f'scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       stdout=subprocess.PIPE)
fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
per = cols * 6; tiles = []; n = 0; sheets = []; base = os.path.basename(path)[:12].replace(' ', '_')
os.makedirs(JOB + '/out/kf', exist_ok=True)


def flush():
    global tiles
    if not tiles: return
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (cols * tw, rows * th), (20, 20, 20))
    for k, im in enumerate(tiles): sh.paste(im, ((k % cols) * tw, (k // cols) * th))
    o = JOB + f'/out/kf/{base}_{len(sheets):03d}.jpg'; sh.save(o, quality=80); sheets.append(o); tiles = []


while True:
    b = raw.stdout.read(tw * th * 3)
    if len(b) < tw * th * 3: break
    t = kts[n] if n < len(kts) else -1
    if n % every == 0:
        im = Image.fromarray(np.frombuffer(b, np.uint8).reshape(th, tw, 3))
        ImageDraw.Draw(im).text((4, 2), f'{t:.1f}', fill=(255, 255, 0), font=fnt, stroke_width=2, stroke_fill=(0, 0, 0))
        tiles.append(im)
        if len(tiles) == per: flush()
    n += 1
flush()
print(f'{n} keyframes ({len(kts)} by packet flags) in {time.time() - T0:.0f}s, {len(sheets)} sheets:'); print(*sheets, sep='\n')
