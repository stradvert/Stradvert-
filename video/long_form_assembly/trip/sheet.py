# sheet.py out.jpg cols clip:t,t,t clip:a-b/n ... : full frames from the clips on the timeline, each tagged with clip and seconds
import sys, json, os, subprocess, numpy as np, cv2
B = os.getcwd()
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}


def frame(name, t):
    s = SL[name]
    vf = {'p': 'crop=608:1080:656:0,scale=270:480', 'v': 'scale=270:480', 'g': 'scale=270:360,pad=270:480:0:60', 'w': 'scale=480:270'}[s['kind']]
    size = (480, 270) if s['kind'] == 'w' else (270, 480)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', s['path'], '-frames:v', '1', '-vf', vf + ',format=bgr24', '-f', 'rawvideo', '-'], capture_output=True)
    if len(r.stdout) < size[0] * size[1] * 3:
        return np.zeros((size[1], size[0], 3), np.uint8)
    return np.frombuffer(r.stdout, np.uint8).reshape(size[1], size[0], 3).copy()


out, cols = sys.argv[1], int(sys.argv[2])
tiles = []
for a in sys.argv[3:]:
    name, ts = a.split(':')
    if '/' in ts:
        rng, n = ts.split('/')
        t0, t1 = [float(x) for x in rng.split('-')]
        tl = [t0 + (t1 - t0) * (i + 0.5) / int(n) for i in range(int(n))]
    else:
        tl = [float(x) for x in ts.split(',')]
    for t in tl:
        im = frame(name, t)
        lab = f'{name} {t:.1f}'
        cv2.putText(im, lab, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 0, 0), 4)
        cv2.putText(im, lab, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 255, 255), 2)
        tiles.append(im)
h, w = tiles[0].shape[:2]
rows = []
for i in range(0, len(tiles), cols):
    r = [cv2.resize(x, (w, h)) if x.shape[:2] != (h, w) else x for x in tiles[i:i + cols]]
    while len(r) < cols:
        r.append(np.zeros_like(tiles[0]))
    rows.append(np.hstack(r))
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
print(out, len(tiles))
