# kb.example.py (copy to kb.py and fill SHOTS) : every hidden-print shot of a reel in one go. For each shot: boxes keyed by hand at a few times, followed between the keys
# with optical flow (keys.py), saved to mos.json for the spec, and a sheet of crops with the big pixels applied to look at.
#   python3 kb.py [name ...]        all shots, or only the ones named
import sys, os, json
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import keys as K
FPS = 30
SHOTS = {
    # name: (clip, from, to, [(clip seconds, x, y, w, h), ...])   boxes on the 1080 x 1920 source frame, keyed by hand with ks.py
    'ask1': ('jobB1', 42.95, 45.50, [(42.95, 470, 845, 230, 368), (43.55, 540, 802, 150, 340), (45.50, 600, 790, 120, 330)]),
    'back': ('jobB2', 1.90, 3.40, [(1.90, 400, 800, 260, 130), (3.40, 260, 756, 504, 238)]),
}
PAD = 0.12


def track(clip, t0, t1, keys):
    n = int(round((t1 - t0) * FPS)) + 1
    F = K.frames(clip, t0, n)
    G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]
    n = len(G)
    idx = [int(np.clip(round((tk - t0) * FPS), 0, n - 1)) for tk, *_ in keys]
    bx = [tuple(float(v) for v in k[1:]) for k in keys]
    fw = [K.follow(G, i, b, +1) for i, b in zip(idx, bx)]
    bw = [K.follow(G, i, b, -1) for i, b in zip(idx, bx)]
    out = []
    for k in range(n):
        if k <= idx[0]:
            b = bw[0][k]
        elif k >= idx[-1]:
            b = fw[-1][k]
        else:
            j = max(q for q in range(len(idx)) if idx[q] <= k)
            if idx[j] == k:
                b = bx[j]
            else:
                w = (k - idx[j]) / (idx[j + 1] - idx[j])
                b = tuple((1 - w) * np.array(fw[j][k]) + w * np.array(bw[j + 1][k]))
        g = (b[0] - b[2] * PAD - 6, b[1] - b[3] * PAD - 6, b[2] * (1 + 2 * PAD) + 12, b[3] * (1 + 2 * PAD) + 12) if b[2] >= 10 else b
        out.append(g)
    return F, out


def mosaic(reg, blk):
    h, w = reg.shape[:2]
    s = cv2.resize(reg, (max(1, w // blk), max(1, h // blk)), interpolation=cv2.INTER_AREA)
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_NEAREST)


if __name__ == '__main__':
    names = sys.argv[1:] or list(SHOTS)
    mp = HERE + '/mos.json'
    MOS = json.load(open(mp)) if os.path.exists(mp) else {}
    tiles = []
    for nm in names:
        clip, t0, t1, keys = SHOTS[nm]
        F, B = track(clip, t0, t1, keys)
        MOS[nm] = [[round(t0 + k / FPS, 3)] + [round(float(v), 1) for v in B[k]] for k in range(len(B))]
        for k in sorted(set(list(range(0, len(B), 3)) + [len(B) - 1])):
            im = cv2.resize(F[k], (1080, 1920), interpolation=cv2.INTER_LINEAR)       # the tracker's half-size frame: enough to see a letter peek out
            x, y, w, h = [int(round(v)) for v in B[k]]
            x0, y0, x1, y1 = max(0, x), max(0, y), min(1080, x + w), min(1920, y + h)
            if x1 - x0 >= 10 and y1 - y0 >= 10:
                im[y0:y1, x0:x1] = mosaic(im[y0:y1, x0:x1], int(np.clip((x1 - x0) / 6.5, 26, 76)))
            big = [b for b in B if b[2] >= 10]
            cxs, cys = np.mean([b[0] + b[2] / 2 for b in big]), np.mean([b[1] + b[3] / 2 for b in big])
            win = int(max(420, 2.0 * max(max(b[2] for b in big), max(b[3] for b in big))))
            wx0, wy0 = int(np.clip(cxs - win / 2, 0, 1080 - min(win, 1080))), int(np.clip(cys - win / 2, 0, 1920 - win))
            c = cv2.resize(im[wy0:wy0 + win, wx0:wx0 + min(win, 1080)], (200, 200), interpolation=cv2.INTER_AREA)
            lab = f'{nm[:6]} {t0 + k / FPS:.2f}'
            cv2.putText(c, lab, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 3)
            cv2.putText(c, lab, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
            tiles.append(c)
        print(nm, clip, len(B), 'frames')
    json.dump(MOS, open(mp, 'w'))
    per = 13
    rows = [np.hstack(tiles[i:i + per] + [np.zeros_like(tiles[0])] * (per - len(tiles[i:i + per]))) for i in range(0, len(tiles), per)]
    for j in range(0, len(rows), 6):
        cv2.imwrite(f'{HERE}/kb{j // 6}.jpg', np.vstack(rows[j:j + 6]), [cv2.IMWRITE_JPEG_QUALITY, 86])
    print('sheets', (len(rows) + 5) // 6, 'tiles', len(tiles))
