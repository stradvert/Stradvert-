# sheets.py <group> [frames per clip] : a strip of frames for every clip of a group, from the review copies, in shooting order
import sys, json, glob, os, cv2, numpy as np
g = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
T = 190
rows = sorted([json.load(open(f)) for f in glob.glob(f'info/{g}__*.json')], key=lambda r: (r.get('made') or 'z', r['key']))
rows = [r for r in rows if r.get('kind') == 'video']
out = []
for r in rows:
    cap = cv2.VideoCapture(f"proxy/{r['key']}.mp4")
    tot = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    tiles = []
    for j in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(tot * (j + 0.5) / n))
        ok, fr = cap.read()
        tile = np.zeros((T, T, 3), np.uint8)
        if ok:
            h, w = fr.shape[:2]
            s = T / max(h, w)
            x = cv2.resize(fr, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
            y0, x0 = (T - x.shape[0]) // 2, (T - x.shape[1]) // 2
            tile[y0:y0 + x.shape[0], x0:x0 + x.shape[1]] = x
        tiles.append(tile)
    row = np.hstack(tiles)
    lab = f"{r['key'].split('__')[1][:26]} {r['dur']:.0f}s {(r.get('made') or '')[5:16]}"
    cv2.putText(row, lab, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 3); cv2.putText(row, lab, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
    out.append(row)
os.makedirs('sheets', exist_ok=True)
per = 10
for p in range(0, len(out), per):
    cv2.imwrite(f'sheets/{g}_{p // per}.jpg', np.vstack(out[p:p + per]), [cv2.IMWRITE_JPEG_QUALITY, 84])
print(g, len(out), 'clips', (len(out) + per - 1) // per, 'sheets')
