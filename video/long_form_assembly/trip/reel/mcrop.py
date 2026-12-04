# mcrop.py : parts of source frames at full size with the big pixels applied, to see that nothing of a hidden print peeks out.
#   VARIANT=H python3 mcrop.py out.jpg key:clip:t0:t1:n[:win]      (run from the build folder; key is a name in mos.json, or - for none)
import sys, os, json
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import trip_reel as E
MOS = json.load(open(E.HERE + '/mos.json'))
rows = []
for a in ARGS[1:]:
    q = a.split(':')
    key, clip, t0, t1, n = q[0], q[1], float(q[2]), float(q[3]), int(q[4])
    win = int(q[5]) if len(q) > 5 else 520
    tiles = []
    for t in np.linspace(t0, t1, n):
        pr = E.reader(clip, float(t), 1)
        raw = np.frombuffer(pr.stdout.read(E.W * E.H * 3), dtype=np.uint8).reshape(E.H, E.W, 3).copy()
        pr.stdout.close(); pr.wait()
        if key != '-':
            x, y, w, h = E.mos_box(MOS[key], float(t))
            E.apply_mos(raw, MOS[key], float(t))
            cx, cy = int(x + w / 2), int(y + h / 2)
        else:
            cx, cy = 540, 900
        x0, y0 = int(np.clip(cx - win // 2, 0, E.W - win)), int(np.clip(cy - win // 2, 0, E.H - win))
        c = raw[y0:y0 + win, x0:x0 + win].copy()
        cv2.putText(c, f'{clip} {t:.2f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
        cv2.putText(c, f'{clip} {t:.2f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
        tiles.append(c)
    rows.append(np.hstack(tiles))
wmax = max(r.shape[1] for r in rows)
rows = [np.hstack([r, np.zeros((r.shape[0], wmax - r.shape[1], 3), np.uint8)]) for r in rows]
cv2.imwrite(ARGS[0], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
print(ARGS[0], len(rows))
