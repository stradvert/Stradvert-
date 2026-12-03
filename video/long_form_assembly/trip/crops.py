# crops.py out.jpg clip:t:fy:n ... : the 16:9 window of a vertical clip at the first and last frame of each shot (what the viewer sees, before the grade)
import os, sys, json, subprocess
import numpy as np, cv2
B = os.getcwd()                    # run from the long form's build folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}


def crop(s, t, fy, w=480, h=270):
    vf = f'scale=1080:1920,crop=1080:608:0:{int(fy)},scale={w}:{h}'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', s['path'], '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    if len(r.stdout) < w * h * 3:
        return np.zeros((h, w, 3), np.uint8)
    return np.frombuffer(r.stdout, np.uint8).reshape(h, w, 3).copy()


def put(im, txt, y=18, col=(0, 255, 255)):
    cv2.putText(im, txt, (5, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
    cv2.putText(im, txt, (5, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 1)


out = sys.argv[1]
cells = []
for k, a in enumerate(sys.argv[2:]):
    c, t, fy, n = a.split(':')
    t, fy, n = float(t), float(fy), int(n)
    a0, a1 = crop(SL[c], t, fy), crop(SL[c], t + (n - 1) / 30, fy)
    put(a0, f'{k + 1} {c} {t:.2f} fy{int(fy)}')
    put(a1, f'+{n}f')
    cells.append(np.hstack([a0, a1]))
per = 2
rows = []
for i in range(0, len(cells), per):
    r = cells[i:i + per]
    while len(r) < per:
        r.append(np.zeros_like(cells[0]))
    rows.append(np.hstack(r))
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
print(out, len(cells))
