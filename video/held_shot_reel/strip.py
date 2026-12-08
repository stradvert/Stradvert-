# One frame every so often from a clip, labelled, with a 9:16 window drawn on it.
import sys, cv2, numpy as np
clip, out, t0, t1, dt = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
x0 = int(sys.argv[6]) if len(sys.argv) > 6 else None
cap = cv2.VideoCapture(clip); fps = cap.get(cv2.CAP_PROP_FPS)
want = [int(round(t * fps)) for t in np.arange(t0, t1 + 1e-6, dt)]
n = 0; tiles = []
while True:
    ok, f = cap.read()
    if not ok or n > want[-1]: break
    if n in want:
        h, w = f.shape[:2]
        if x0 is not None: cv2.rectangle(f, (x0, 0), (x0 + int(h * 9 / 16), h - 1), (0, 255, 255), 6)
        r = cv2.resize(f, (int(w * 400 / h), 400), interpolation=cv2.INTER_AREA)
        cv2.putText(r, '%.1f' % (n / fps), (6, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        tiles.append(r)
    n += 1
cols = 8; rows = []
for i in range(0, len(tiles), cols):
    row = tiles[i:i + cols]; row += [np.zeros_like(tiles[0])] * (cols - len(row)); rows.append(np.concatenate(row, 1))
cv2.imwrite(out, np.concatenate(rows, 0), [cv2.IMWRITE_JPEG_QUALITY, 85])
print('wrote', out, len(tiles), 'frames', 'source', w, h)
