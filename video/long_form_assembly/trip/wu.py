# wu.py : frame strips to find walk-ups (him and a stranger both in frame) across every raw.
#   python3 wu.py contact out.jpg clip[:a-b] ... [step=2.0]     one frame every `step` seconds of each clip, labelled with clip and second
#   python3 wu.py strip out.jpg clip:t[:before:after] ... [step=0.25] [fy=...]   a row of frames around each time
# A yellow box on a strip frame is the 16:9 window at the fy given (fy=auto leaves it off).
import sys, os, json, subprocess
import numpy as np, cv2
B = os.getcwd()                    # run from the long form's build folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}


def grab(s, t, w=135, h=240):
    k = s['kind']
    if k == 'p':
        vf, size = f'crop=608:1080:656:0,scale={w}:{h}', (w, h)
    elif k == 'v':
        vf, size = f'scale={w}:{h}', (w, h)
    elif k == 'g':
        vf, size = f'scale={w}:{int(h * 0.75)},pad={w}:{h}:0:{int(h * 0.125)}:black', (w, h)
    else:
        vf, size = f'scale={h}:{w}', (h, w)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', s['path'], '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       capture_output=True)
    if len(r.stdout) < size[0] * size[1] * 3:
        return np.zeros((size[1], size[0], 3), np.uint8)
    return np.frombuffer(r.stdout, np.uint8).reshape(size[1], size[0], 3).copy()


def put(im, txt, y=14, col=(0, 255, 255), sc=0.42):
    cv2.putText(im, txt, (3, y), cv2.FONT_HERSHEY_SIMPLEX, sc, (0, 0, 0), 3)
    cv2.putText(im, txt, (3, y), cv2.FONT_HERSHEY_SIMPLEX, sc, col, 1)


def save(out, rows):
    w = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 78])
    print(out, len(rows), 'rows')


if __name__ == '__main__':
    cmd, out = sys.argv[1], sys.argv[2]
    args = [a for a in sys.argv[3:] if '=' not in a]
    kw = dict(a.split('=') for a in sys.argv[3:] if '=' in a)
    if cmd == 'contact':
        step = float(kw.get('step', 2.0))
        per = int(kw.get('per', 15))
        w, h = int(kw.get('w', 135)), int(kw.get('h', 240))
        ims = []
        for a in args:
            p = a.split(':')
            s = SL[p[0]]
            t0, t1 = (0.0, s['dur']) if len(p) < 2 else [float(x) for x in p[1].split('-')]
            t = t0
            while t < t1 - 0.05:
                im = grab(s, t, w, h)
                put(im, f'{p[0]} {t:.0f}')
                ims.append(im)
                t += step
        rows = []
        for i in range(0, len(ims), per):
            r = ims[i:i + per]
            while len(r) < per:
                r.append(np.zeros_like(ims[0]))
            rows.append(np.hstack(r))
        save(out, rows)
    else:
        step = float(kw.get('step', 0.25))
        fy = kw.get('fy')
        rows = []
        for a in args:
            p = a.split(':')
            s, t = SL[p[0]], float(p[1])
            bef, aft = (float(p[2]), float(p[3])) if len(p) > 3 else (2.5, 1.0)
            f = int(p[4]) if len(p) > 4 else (int(fy) if fy else None)
            ims, u = [], t - bef
            while u <= t + aft + 1e-6:
                im = grab(s, u)
                if f is not None and s['kind'] != 'w':
                    y = int(f / 8)
                    cv2.rectangle(im, (0, y), (134, y + 76), (0, 255, 255), 1)
                put(im, f'{u:.2f}')
                ims.append(im)
                u += step
            r = np.hstack(ims)
            put(r, f'{p[0]} {t}', 234, (0, 255, 0), 0.5)
            rows.append(r)
        save(out, rows)
