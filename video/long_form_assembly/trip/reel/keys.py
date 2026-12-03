# keys.py : the box that hides a print on a moving T-shirt, followed through a shot from one or more boxes keyed by hand.
#   python3 keys.py out.jpg clip t0 t1 tk:x,y,w,h [tk:x,y,w,h ...] [step=3] [pad=0.06]
# Boxes are on the 1080 x 1920 source frame. Between two keys the forward track of the first and the backward track of the second are
# blended, so both keys are met exactly. Prints the keys for the spec (clip seconds, x, y, w, h) and writes a strip with the box drawn
# on every third frame. Look at the strip: where the box slips, add a key there and run again.
import sys, os, json, subprocess
import numpy as np, cv2
B = os.getcwd()                    # run from the long form's build folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}
FPS = 30


def frames(clip, t0, n):
    s = SL[clip]
    vf = {'p': 'fps=30,crop=608:1080:656:0,scale=540:960'}.get(s['kind'], 'fps=30,scale=540:960')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-i', s['path'], '-frames:v', str(n), '-vf', vf + ',format=bgr24', '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    m = len(a) // (540 * 960 * 3)
    return a[:m * 540 * 960 * 3].reshape(m, 960, 540, 3)


def step_box(g0, g1, b):
    x, y, w, h = [v / 2 for v in b]
    mask = np.zeros(g0.shape, np.uint8)
    x0, y0, x1, y1 = int(max(0, x + 0.08 * w)), int(max(0, y + 0.08 * h)), int(min(540, x + 0.92 * w)), int(min(960, y + 0.92 * h))
    if x1 - x0 < 6 or y1 - y0 < 6:
        return b, 0
    mask[y0:y1, x0:x1] = 255
    pts = cv2.goodFeaturesToTrack(g0, 90, 0.01, 3, mask=mask)
    if pts is None or len(pts) < 6:
        return b, 0
    lk = dict(winSize=(25, 25), maxLevel=3, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))
    nxt, st, _ = cv2.calcOpticalFlowPyrLK(g0, g1, pts, None, **lk)
    bck, st2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, nxt, None, **lk)
    good = (st.ravel() == 1) & (st2.ravel() == 1) & (np.abs(pts - bck).reshape(-1, 2).max(axis=1) < 1.0)
    if good.sum() < 5:
        return b, int(good.sum())
    p0, p1 = pts.reshape(-1, 2)[good], nxt.reshape(-1, 2)[good]
    d = np.median(p1 - p0, axis=0) * 2
    s0, s1 = np.linalg.norm(p0 - p0.mean(0), axis=1).mean(), np.linalg.norm(p1 - p1.mean(0), axis=1).mean()
    sc = float(np.clip(s1 / max(s0, 1e-3), 0.95, 1.05))
    cx, cy = b[0] + b[2] / 2 + d[0], b[1] + b[3] / 2 + d[1]
    return (cx - b[2] * sc / 2, cy - b[3] * sc / 2, b[2] * sc, b[3] * sc), int(good.sum())


def follow(G, i0, box, direction):
    out, b, i = {i0: tuple(box)}, tuple(box), i0
    while 0 <= i + direction < len(G):
        b, _ = step_box(G[i], G[i + direction], b)
        i += direction
        out[i] = b
    return out


if __name__ == '__main__':
    out, clip, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    kw = dict(a.split('=') for a in sys.argv[5:] if '=' in a)
    keys = []
    for a in sys.argv[5:]:
        if ':' in a:
            tk, bx = a.split(':')
            keys.append((float(tk), [float(v) for v in bx.split(',')]))
    keys.sort()
    step, pad = int(kw.get('step', 3)), float(kw.get('pad', 0.06))
    n = int(round((t1 - t0) * FPS)) + 1
    F = frames(clip, t0, n)
    G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]
    n = len(G)
    idx = [int(np.clip(round((tk - t0) * FPS), 0, n - 1)) for tk, _ in keys]
    fw = [follow(G, i, b, +1) for i, (_, b) in zip(idx, keys)]
    bw = [follow(G, i, b, -1) for i, (_, b) in zip(idx, keys)]
    boxes = []
    for k in range(n):
        if k <= idx[0]:
            b = bw[0][k]
        elif k >= idx[-1]:
            b = fw[-1][k]
        else:
            j = max(q for q in range(len(idx)) if idx[q] <= k)
            if idx[j] == k or j + 1 >= len(idx):
                b = fw[j][k]
            else:
                w = (k - idx[j]) / (idx[j + 1] - idx[j])
                b = tuple((1 - w) * np.array(fw[j][k]) + w * np.array(bw[j + 1][k]))
        boxes.append(b)
    grow = lambda b: (b[0] - b[2] * pad, b[1] - b[3] * pad, b[2] * (1 + 2 * pad), b[3] * (1 + 2 * pad))
    boxes = [grow(b) for b in boxes]
    ks = sorted(set(list(range(0, n, step)) + [n - 1]))
    print('mos=[' + ', '.join(f"({t0 + k / FPS:.2f}, {boxes[k][0]:.0f}, {boxes[k][1]:.0f}, {boxes[k][2]:.0f}, {boxes[k][3]:.0f})" for k in ks) + ']')
    tiles = []
    for k in sorted(set(list(range(0, n, 3)) + [n - 1])):
        im = F[k].copy()
        x, y, w, h = [int(round(v / 2)) for v in boxes[k]]
        cv2.rectangle(im, (x, y), (x + w, y + h), (0, 255, 255), 2)
        im = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f'{t0 + k / FPS:.2f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
        cv2.putText(im, f'{t0 + k / FPS:.2f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        tiles.append(im)
    per = 14
    rows = [np.hstack(tiles[i:i + per] + [np.zeros_like(tiles[0])] * (per - len(tiles[i:i + per]))) for i in range(0, len(tiles), per)]
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 84])
    print(out, n, 'frames')
