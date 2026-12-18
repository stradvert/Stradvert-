# recut_joins.py <job ...>: the two frames either side of every join in a finished recut, one row a join, plus the first and last frame
import sys, os, subprocess, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recut
from PIL import Image, ImageDraw
F = recut.F
for job in sys.argv[1:]:
    with contextlib.redirect_stdout(io.StringIO()): src, fps, pcs = recut.plan(job)
    f = f'{F}/out/{job}.mp4'; n = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    joins = []; c = 0
    for (f0, f1, v0, v1) in pcs[:-1]: c += f1 - f0; joins.append(c)
    rows = [[0, 1, n - 2, n - 1]] + [[j - 2, j - 1, j, j + 1] for j in joins]
    W, H = 270, 480; S = Image.new('RGB', (4 * W, len(rows) * H)); d = ImageDraw.Draw(S)
    for r, fr in enumerate(rows):
        for k, x in enumerate(fr):
            p = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{max(0, (x - 0.5) / fps):.5f}', '-i', f, '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True)
            S.paste(Image.open(io.BytesIO(p.stdout)), (k * W, r * H)); d.rectangle((k * W, r * H, k * W + 110, r * H + 14), fill=(0, 0, 0)); d.text((k * W + 3, r * H + 1), f'f{x} {x / fps:.2f}s', fill=(255, 255, 0))
    os.makedirs(F + '/chk', exist_ok=True); S.save(f'{F}/chk/{job}_joins.jpg', quality=85); print(job, 'joins at', [f'{j / fps:.2f}' for j in joins], 'frames', n, 'plan', c + pcs[-1][1] - pcs[-1][0])
