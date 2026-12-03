# zoomc.py : parts of source frames at full size, to read a sign.  python3 zoomc.py out.jpg clip:t:x:y:w:h[:scale] ...   (run from the build folder)
import sys, os
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import trip_reel as E
tiles = []
for a in ARGS[1:]:
    p = a.split(':')
    clip, t = p[0], float(p[1])
    x, y, w, h = [int(v) for v in p[2:6]]
    sc = float(p[6]) if len(p) > 6 else 1.0
    pr = E.reader(clip, t, 1)
    raw = np.frombuffer(pr.stdout.read(E.W * E.H * 3), dtype=np.uint8).reshape(E.H, E.W, 3)
    pr.stdout.close(); pr.wait()
    im = raw[y:y + h, x:x + w].copy()
    if sc != 1.0:
        im = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
    cv2.putText(im, f'{clip} {t:.2f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
    cv2.putText(im, f'{clip} {t:.2f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
    tiles.append(im)
H = max(t.shape[0] for t in tiles)
tiles = [np.pad(t, ((0, H - t.shape[0]), (0, 0), (0, 0))) for t in tiles]
cv2.imwrite(ARGS[0], np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(ARGS[0], len(tiles))
