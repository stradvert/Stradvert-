# window.py : place a hand-set window ('fy') on a vertical clip from measurements, and see it with every overlay before anything renders.
#
# His note on a final (3 Dec 2026): "The part you guys are gonna sell Millions is framed terribly it's a key part of video so fix it now".
# One take played in three places (the cold open, its chapter, a callback), each a 16:9 window of a vertical clip with the window top set
# by hand. The top had only ever been looked at on the first frames. By the key line, six seconds in, he had risen fifty rows and was cut
# off at the mouth, or had no head at all, and in the chapter the counter panel sat on the stranger's face. What makes a window wrong late
# in a take:
#   - the people move: read where the heads are on the last frames and on the line that matters, not only on the first frame
#   - letterbox bars take 132 px top and bottom, so 460 of the 608 rows show; a punch-in of 1.12 takes another tenth and crops the sides
#   - a steadied shot carries its own zoom on top of the push
#   - a panel in a top corner needs the heads to sit below it: a panel on a face is a framing fault as much as a cut-off head
#   - the stamp that pops in the middle of the frame lands on a head once the head is back in the frame (opts 'pop': (x, y) moves it)
#
# Run in the project folder, after `plan` and `track`. Frames are timeline frames, as in the cut list (f0).
#
#   python3 window.py ruler out.jpg f1,f2,...            source frames with a ruler of source rows (Y0=<first row shown>, default 380)
#   python3 window.py faces f0 f1 [step=6]               face boxes on the source frames f0..f1: x, top..bottom, width, score
#   python3 window.py try out.jpg k1,k2,... cand ...     frames k of a piece, drawn with captions, counter, slider, bars and type
#
# A candidate is  <piece id>:<top or ->[:flag ...]   with '-' for the window the build has now. Flags:
#   np        no punch-in                   nb        no letterbox bars
#   z1.07     the piece's zoom              push0.02  the slow push of a narrated shot
#   pan400-360   the top moves from a to b across the piece
# FULL=1 also writes each frame at full size next to the sheet (<out>_<row>_<k>.jpg): look at the key line at full size.
# Rows of the sheet are the candidates, columns are the frames, so two tops can be compared on the same frames.
import os, sys, json
B = os.getcwd()
sys.path.insert(0, B)
import numpy as np, cv2
import la


def source(f):
    """one source frame of the vertical timeline"""
    p = {'src': 'V', 'f0': f, 'n': 1, 'opts': None, 'kind': 'sync'}
    pr, size = la.reader(p, f, 1)
    raw = np.frombuffer(pr.stdout.read(size[0] * size[1] * 3), dtype=np.uint8).reshape(size[1], size[0], 3).copy()
    pr.wait()
    return raw


def label(im, s, xy, scale=0.7, col=(255, 255, 255)):
    cv2.putText(im, s, xy, cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 4)
    cv2.putText(im, s, xy, cv2.FONT_HERSHEY_SIMPLEX, scale, col, 2)


def ruler(out, frames):
    y0 = int(os.environ.get('Y0', 380))
    y1 = y0 + 840
    tiles = []
    for f in frames:
        im = source(f)[y0:y1].copy()
        for y in range((y0 // 50 + 1) * 50, y1, 50):
            cv2.line(im, (0, y - y0), (1080, y - y0), (0, 255, 255) if y % 100 == 0 else (255, 255, 255), 1)
            label(im, str(y), (4, y - y0 - 4), col=(0, 255, 255))
        label(im, f'f{f}', (700, 40), 1.0)
        tiles.append(cv2.resize(im, (540, 420), interpolation=cv2.INTER_AREA))
    cols = 4
    sh = np.zeros((((len(tiles) + cols - 1) // cols) * 420, cols * 540, 3), np.uint8)
    for i, t in enumerate(tiles):
        sh[(i // cols) * 420:(i // cols + 1) * 420, (i % cols) * 540:(i % cols + 1) * 540] = t
    cv2.imwrite(out, sh, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(out, sh.shape)


def faces(f0, f1, step):
    import reframe
    p = {'src': 'V', 'f0': f0, 'n': f1 - f0, 'opts': None, 'kind': 'sync'}
    pr, size = la.reader(p, f0, f1 - f0)
    nb = size[0] * size[1] * 3
    for k in range(f1 - f0):
        buf = pr.stdout.read(nb)
        if len(buf) < nb:
            break
        if k % step:
            continue
        raw = np.frombuffer(buf, dtype=np.uint8).reshape(size[1], size[0], 3)
        fs = [b for b in sorted(reframe.faces(raw), key=lambda b: b[0]) if b[4] > 0.6 and b[2] > 70]
        print(f0 + k, 'k', k, ' | '.join(f'x{round(b[0])} y{round(b[1])}..{round(b[1] + b[3])} w{round(b[2])} s{b[4]:.2f}' for b in fs))
    pr.stdout.close()
    pr.wait()


def frame(TL, TR, punch0, pid, k, top, flags):
    p = dict(next(q for q in TL.P if q['id'] == pid))
    n = p['n']
    k = min(k, n - 1)
    keep = TR[pid]
    pan = [f for f in flags if f.startswith('pan')]
    if pan:
        a, b = [float(x) for x in pan[0][3:].split('-')]
        TR[pid] = [a + (b - a) * j / max(1, n - 1) for j in range(n)]
    elif top is not None:
        TR[pid] = [float(top)] * n
    bs = p.get('base')                                   # narrated shots have no base, and no punch-in
    if bs:
        TL.punch[bs] = [] if 'np' in flags else punch0.get(bs, [])
    for f in flags:
        if f.startswith('push'):
            p['opts'] = dict(p.get('opts') or {}, push=float(f[4:]))
        elif f.startswith('z'):
            p['z'] = float(f[1:])
    if 'nb' in flags:
        p['bars'] = None
    pr, size = la.reader(p, p['f0'] + k, 1)
    raw = np.frombuffer(pr.stdout.read(size[0] * size[1] * 3), dtype=np.uint8).reshape(size[1], size[0], 3)
    pr.wait()
    fr = la.picture(p, k, raw, TR, TL)
    TL.draw(fr, (p['at'] + k) / la.FPS, p)
    TR[pid] = keep
    if bs:
        TL.punch[bs] = punch0.get(bs, [])
    return fr


def tries(out, ks, cands):
    la.TL = la.Timeline()
    la.TR = json.load(open(B + '/tracks.json'))
    TL, TR = la.TL, la.TR
    punch0 = {k: list(v) for k, v in TL.punch.items()}
    tw, th = 800, 450
    sh = np.zeros((len(cands) * th, len(ks) * tw, 3), np.uint8)
    for r, c in enumerate(cands):
        parts = c.split(':')
        pid, top, flags = parts[0], (None if len(parts) < 2 or parts[1] in ('', '-') else float(parts[1])), parts[2:]
        for j, k in enumerate(ks):
            fr = frame(TL, TR, punch0, pid, k, top, flags)
            if os.environ.get('FULL'):
                cv2.imwrite(f"{out[:-4]}_{r}_{k}.jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, 90])
            im = cv2.resize(fr, (tw, th), interpolation=cv2.INTER_AREA)
            label(im, f'{c} k{k}', (10, 26))
            sh[r * th:(r + 1) * th, j * tw:(j + 1) * tw] = im
    cv2.imwrite(out, sh, [cv2.IMWRITE_JPEG_QUALITY, 86])
    print(out, sh.shape)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'ruler':
        ruler(sys.argv[2], [int(x) for x in sys.argv[3].split(',')])
    elif cmd == 'faces':
        faces(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 6)
    elif cmd == 'try':
        tries(sys.argv[2], [int(x) for x in sys.argv[3].split(',')], sys.argv[4:])
    else:
        sys.exit('ruler | faces | try')
