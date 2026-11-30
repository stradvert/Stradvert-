# strip.py <key> <frames> [tile px] [from] [to] [per row] : a grid of frames from one review copy, each with its time, for a closer look
# at a clip the sheet made look interesting or risky (a screen, a receipt, a sign, who is in shot). Writes close/<key>_<from>_<to>.jpg
import sys, cv2, numpy as np, os
S = os.getcwd()                         # run from the project folder, like the other tools
k = sys.argv[1]; n = int(sys.argv[2]); T = int(sys.argv[3]) if len(sys.argv) > 3 else 300
cap = cv2.VideoCapture(f'{S}/proxy/{k}.mp4')
fps = cap.get(cv2.CAP_PROP_FPS) or 15; tot = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
a = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
b = float(sys.argv[5]) if len(sys.argv) > 5 else tot / fps
tiles = []
for j in range(n):
    t = a + (b - a) * (j + 0.5) / n
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
    ok, fr = cap.read()
    if not ok:
        continue
    h, w = fr.shape[:2]; s = T / max(h, w)
    x = cv2.resize(fr, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    lab = f'{int(t // 60)}:{t % 60:04.1f}'
    cv2.putText(x, lab, (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4); cv2.putText(x, lab, (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    tiles.append(x)
per = int(sys.argv[6]) if len(sys.argv) > 6 else 6
rows = []
for i in range(0, len(tiles), per):
    r = tiles[i:i + per]
    while len(r) < per:
        r.append(np.zeros_like(tiles[0]))
    rows.append(np.hstack(r))
os.makedirs(f'{S}/close', exist_ok=True)
out = f'{S}/close/{k}_{int(a)}_{int(b)}.jpg'
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(out)
