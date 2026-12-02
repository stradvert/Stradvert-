# steady.py : how the camera moves in every clip on the timeline, and the steadiest stretch of a clip for a shot of a given length.
# He asked for b-roll that is "always smooth sweeps or nothing": a shot is either locked off or one even move. This finds those stretches.
#   python3 steady.py scan [clip ...]             measure clips (all of them with no names). Writes mot/<clip>.npy: per frame (dx, dy, sharp, luma)
#   python3 steady.py best <clip> <seconds> [speed] [a b]    the calmest starts for a shot of that length (speed 0.5 = slow motion), within a..b
#   python3 steady.py show <clip> <a> <b>         the move between a and b, in tenths of a second
# Motion is in pixels a frame of the finished 1920 wide picture, measured on the part of the frame the shot shows (fy for a vertical clip).
import os, sys, json, subprocess
import numpy as np, cv2
B = os.getcwd()                    # the project folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}
MOT = B + '/mot'
FPS = 30


def frames(s, a=0.0, b=None):
    """grey frames of a clip at 30 a second, small: vertical 270 x 480, wide 480 x 270"""
    k = s['kind']
    if k == 'p':
        vf, size = 'fps=30,crop=608:1080:656:0,scale=270:480', (270, 480)
    elif k in ('v', 'g'):
        vf, size = 'fps=30,scale=270:480', (270, 480)
    else:
        vf, size = 'fps=30,scale=480:270', (480, 270)
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', s['path']] + (['-t', f'{b - a:.3f}'] if b else []) + ['-vf', vf + ',format=gray', '-f', 'rawvideo', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 7)
    n = size[0] * size[1]
    while True:
        buf = pr.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, dtype=np.uint8).reshape(size[1], size[0])
    pr.wait()


def scan(name):
    s = SL[name]
    out, prev = [], None
    win = None
    for fr in frames(s):
        f = fr.astype(np.float32)
        if win is None:
            win = cv2.createHanningWindow((f.shape[1], f.shape[0]), cv2.CV_32F)
        if prev is None:
            d = (0.0, 0.0)
        else:
            (dx, dy), _ = cv2.phaseCorrelate(prev, f, win)
            d = (dx, dy)
        out.append((d[0], d[1], cv2.Laplacian(fr, cv2.CV_32F).var(), float(f.mean())))
        prev = f
    a = np.array(out, dtype=np.float32)
    k = 1920 / (480.0 if s['kind'] == 'w' else 270.0)           # a vertical clip is shown 1080 source pixels wide across 1920
    a[:, :2] *= k
    os.makedirs(MOT, exist_ok=True)
    np.save(f'{MOT}/{name}.npy', a)
    return a


def scan_range(name, a, b):
    """the same measure for one stretch of a clip (a few seconds to decode, against minutes for a long clip)"""
    s = SL[name]
    out, prev, win = [], None, None
    for fr in frames(s, a, b):
        f = fr.astype(np.float32)
        if win is None:
            win = cv2.createHanningWindow((f.shape[1], f.shape[0]), cv2.CV_32F)
        d = (0.0, 0.0) if prev is None else cv2.phaseCorrelate(prev, f, win)[0]
        out.append((d[0], d[1], cv2.Laplacian(fr, cv2.CV_32F).var(), float(f.mean())))
        prev = f
    m = np.array(out, dtype=np.float32).reshape(-1, 4)
    m[:, :2] *= 1920 / (480.0 if s['kind'] == 'w' else 270.0)
    return m


_part = {}


def load(name, a=None, b=None):
    """the whole clip if it has been scanned; else just the stretch asked for, padded with zeros in front so times still index it"""
    f = f'{MOT}/{name}.npy'
    if os.path.exists(f):
        return np.load(f)
    if a is None:
        return scan(name)
    a, b = max(0.0, a), min(SL[name]['dur'], b)
    k = (name, round(a, 2), round(b, 2))
    if k not in _part:
        m = scan_range(name, a, b)
        _part[k] = np.concatenate([np.zeros((int(round(a * FPS)), 4), np.float32), m])
    return _part[k]


def judge(v):
    """a stretch of per-frame motion -> (kind, score, facts). kind: 'still', 'sweep' or 'rough'. lower score is cleaner"""
    v = np.asarray(v, dtype=np.float64)
    if len(v) < 4:
        return 'rough', 99.0, {}
    sp = np.hypot(v[:, 0], v[:, 1])
    mean = v.mean(axis=0)
    m = float(np.hypot(*mean))
    res = v - mean
    jit = float(np.sqrt((res ** 2).sum(axis=1).mean()))
    drift = float(np.abs(np.cumsum(v, axis=0)).max())
    facts = dict(speed=round(m, 2), jitter=round(jit, 2), drift=round(drift, 1), p90=round(float(np.percentile(sp, 90)), 2))
    if np.percentile(sp, 90) < 1.6 and drift < 60:
        return 'still', jit + drift / 60.0, facts
    if m >= 1.2:
        along = (v @ (mean / m))                               # speed along the move
        stops = float((along < 0.35 * m).mean())
        back = float((along < 0).mean())
        var = float(np.std(along) / m)
        facts.update(stops=round(stops, 2), back=round(back, 2), var=round(var, 2))
        if stops < 0.06 and var < 0.45:
            return 'sweep', 2.0 + var * 4 + jit / max(m, 1) + stops * 20, facts
        return 'rough', 6.0 + var * 4 + stops * 20 + back * 20, facts
    return 'rough', 6.0 + jit + drift / 40.0, facts


def best(name, secs, speed=1.0, a=None, b=None, step=0.1, avoid=()):
    m = load(name, a, b)
    n = int(round(secs * speed * FPS))
    lo = int((a or 0.0) * FPS) + 1
    hi = min(len(m), int((b if b is not None else 1e9) * FPS)) - n
    rows = []
    for i in range(lo, max(lo, hi), max(1, int(step * FPS))):
        if any(i < y * FPS and i + n > x * FPS for x, y in avoid):
            continue
        k, sc, f = judge(m[i:i + n, :2] * speed)          # slow motion: each finished frame moves less
        sh = float(np.median(m[i:i + n, 2]))
        rows.append((sc, i / FPS, k, f, round(sh), round(float(m[i:i + n, 3].mean()))))
    rows.sort(key=lambda r: r[0])
    return rows


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'scan':
        for name in (sys.argv[2:] or list(SL)):
            if os.path.exists(f'{MOT}/{name}.npy') and len(sys.argv) < 3:
                continue
            a = scan(name)
            print(f"{name:9s} {len(a) / FPS:7.1f} s  median move {np.median(np.hypot(a[:, 0], a[:, 1])):5.2f} px a frame", flush=True)
    elif cmd == 'best':
        name, secs = sys.argv[2], float(sys.argv[3])
        speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
        a, b = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (None, None)
        seen = []
        for sc, t, k, f, sh, lu in best(name, secs, speed, a, b):
            if any(abs(t - u) < secs * speed * 0.6 for u in seen):
                continue
            seen.append(t)
            print(f"{name} {t:7.2f}  {k:5s} score {sc:5.2f}  sharp {sh:5d} luma {lu:3d}  {f}")
            if len(seen) >= 8:
                break
    elif cmd == 'show':
        name, a, b = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
        m = load(name, a, b)
        for i in range(int(a * FPS), min(len(m), int(b * FPS)), 3):
            v = m[i:i + 3, :2].mean(axis=0)
            print(f"{i / FPS:7.2f}  dx {v[0]:7.2f} dy {v[1]:7.2f}  |v| {np.hypot(*v):6.2f}  sharp {m[i:i + 3, 2].mean():6.0f}")


def window(name, a, b, speed=1.0):
    """judge one stretch a..b of a clip (b - a is source seconds)"""
    m = load(name, max(0, a - 0.5), b + 0.5)
    v = m[int(round(a * FPS)) + 1:int(round(b * FPS)), :2] * speed
    k, sc, f = judge(v)
    return k, round(sc, 2), f, int(np.median(m[int(a * FPS):int(b * FPS), 2]))


if __name__ == '__main__' and sys.argv[1] == 'win':
    args = sys.argv[2:]
    i = 0
    while i < len(args):
        name, a, b = args[i], float(args[i + 1]), float(args[i + 2])
        sp = 1.0
        i += 3
        if i < len(args) and args[i].startswith('x'):
            sp = float(args[i][1:])
            i += 1
        print(f"{name:8s} {a:7.2f}-{b:7.2f} x{sp}", *window(name, a, b, sp))
