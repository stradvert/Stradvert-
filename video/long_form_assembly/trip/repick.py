# repick.py : for b-roll shots that cannot be steadied, the calmest other stretches of the same clip, shown as strips to choose from.
#   python3 repick.py out_prefix id[:clip][:a-b] [...]
# For each shot: the row on top is the shot as it is, then up to five candidates (start second, kind, score). A candidate never overlaps
# footage the cut already uses. ':clip' looks in another clip, ':a-b' keeps the search between two seconds of the clip.
# The yellow box on a vertical frame is the 16:9 window the engine would take (on the faces, or where the shot's fy puts it).
import sys, json, os, subprocess
import numpy as np, cv2
import steady
B = os.getcwd()                    # the project folder
P = json.load(open(B + '/edl.json'))
SL = steady.SL
FPS = 30
WIN = 607


def where(p):
    """(clip, seconds into it, seconds of source it covers) for a piece on the many-clip timeline"""
    t = p['f0'] / FPS
    for s in SL.values():
        if s['start'] - 0.5 <= t < s['start'] + s['dur'] + 1.5:
            sp = (p.get('opts') or {}).get('speed', 1.0)
            return s['name'], t - s['start'], p['n'] / FPS * sp
    return None, 0, 0


USED = {}
for p in P:
    if p['src'] in ('V', 'W'):
        c, a, d = where(p)
        if c:
            USED.setdefault(c, []).append((a, a + d, p['id']))


def grab(s, t, fy=None):
    k = s['kind']
    vf = {'p': 'crop=608:1080:656:0,scale=270:480', 'v': 'scale=270:480', 'g': 'scale=270:360,pad=270:480:0:60:black'}.get(k, 'scale=480:270')
    size = (480, 270) if k == 'w' else (270, 480)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', s['path'], '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       capture_output=True)
    if len(r.stdout) < size[0] * size[1] * 3:
        return np.zeros((size[1], size[0], 3), np.uint8)
    im = np.frombuffer(r.stdout, np.uint8).reshape(size[1], size[0], 3).copy()
    if k != 'w' and fy is not None:
        y = int(fy / 4)
        cv2.rectangle(im, (1, y), (268, y + WIN // 4), (0, 255, 255), 2)
    return im


def row(s, t0, dur, label, fy=None, n=4):
    ims = [grab(s, t0 + dur * (i + 0.5) / n, fy) for i in range(n)]
    r = np.hstack(ims)
    cv2.putText(r, label, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
    cv2.putText(r, label, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    return r


def sheet(arg):
    parts = arg.split(':')
    pid = parts[0]
    p = [q for q in P if q['id'] == pid][0]
    clip, at, dur = where(p)
    o = p.get('opts') or {}
    sp = o.get('speed', 1.0)
    look = parts[1] if len(parts) > 1 and parts[1] else clip
    a = b = None
    if len(parts) > 2 and parts[2]:
        a, b = [float(x) for x in parts[2].split('-')]
    s = SL[look]
    fy = o.get('fy')
    rows = [row(SL[clip], at, dur, f"{pid} NOW {clip} {at:.1f} ({dur:.1f}s x{sp})", fy)]
    avoid = [(x, y) for x, y, i in USED.get(look, []) if i != pid]
    seen = []
    for sc, t, kind, f, sh, lu in steady.best(look, p['n'] / FPS, sp, a, b, avoid=avoid):
        if any(abs(t - u) < max(1.0, dur * 0.7) for u in seen) or lu < 25:
            continue
        seen.append(t)
        rows.append(row(s, t, dur, f"{look} {t:.1f} {kind} {sc:.1f} v{f.get('speed', 0):.1f} sharp{sh}", fy))
        if len(seen) >= 5:
            break
    w = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]
    return np.vstack(rows)


if __name__ == '__main__':
    out = sys.argv[1]
    for k, arg in enumerate(sys.argv[2:]):
        im = sheet(arg)
        f = f"{out}_{arg.split(':')[0].replace('.', '_')}.jpg"
        cv2.imwrite(f, im, [cv2.IMWRITE_JPEG_QUALITY, 80])
        print(f, im.shape)
