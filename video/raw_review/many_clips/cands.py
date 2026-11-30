# cands.py <out> <key:t,t,t ...> ... : full frames from review copies at given times, small, with rows marked in the 1920 scale (to choose a 16:9 window by hand)
import sys, cv2, numpy as np, os
S = os.getcwd()                         # run from the project folder
out = sys.argv[1]
tiles = []
for arg in sys.argv[2:]:
    key, ts = arg.split(':')
    cap = cv2.VideoCapture(f'{S}/proxy/{key}.mp4')
    fps = cap.get(cv2.CAP_PROP_FPS) or 15
    for t in ts.split(','):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(float(t) * fps))
        ok, fr = cap.read()
        if not ok:
            continue
        h, w = fr.shape[:2]
        if h > w:
            if abs(w / h - 0.75) < 0.03:      # glasses: show as the engine sees it (padded to 9:16)
                pic = cv2.resize(fr, (225, 300)); x = np.zeros((400, 225, 3), np.uint8); x[50:350] = pic
            else:
                x = cv2.resize(fr, (225, 400), interpolation=cv2.INTER_AREA)
            for row in (400, 800, 1200, 1600):
                y = int(row * 400 / 1920); cv2.line(x, (0, y), (12, y), (0, 255, 255), 1); cv2.putText(x, str(row), (14, y + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (0, 255, 255), 1)
        else:
            x = np.zeros((400, 225, 3), np.uint8); p = cv2.resize(fr, (225, 127), interpolation=cv2.INTER_AREA); x[136:263] = p
        lab = f"{key.split('__')[1][:10]} {t}"
        cv2.putText(x, lab, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 3); cv2.putText(x, lab, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 255, 0), 1)
        tiles.append(x)
per = 14
rows = []
for i in range(0, len(tiles), per):
    r = tiles[i:i + per]
    while len(r) < per: r.append(np.zeros_like(tiles[0]))
    rows.append(np.hstack(r))
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82]); print(out, len(tiles))
