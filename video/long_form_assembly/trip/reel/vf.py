# vf.py : full vertical frames of clips on the many-clip timeline, as one sheet, to pick first frames and key boxes.
#   python3 vf.py out.jpg clip:t [clip:t ...] [w=270] [grid=0] [per=8]
# grid=1 draws a 120 px grid (in 1080 x 1920 coordinates) with labels, for reading box positions.
import sys, os, json, subprocess
import numpy as np, cv2
B = os.getcwd()                    # run from the long form's build folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}


def grab(name, t, w=1080, h=1920):
    s = SL[name]
    k = s['kind']
    if k == 'p':
        vf = f'crop=608:1080:656:0,scale={w}:{h}'
    elif k in ('v', 'g'):
        vf = f'scale={w}:{h}'
    else:
        vf = f'crop=ih*9/16:ih,scale={w}:{h}'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', s['path'], '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       capture_output=True)
    if len(r.stdout) < w * h * 3:
        return np.zeros((h, w, 3), np.uint8)
    return np.frombuffer(r.stdout, np.uint8).reshape(h, w, 3).copy()


if __name__ == '__main__':
    out = sys.argv[1]
    args = [a for a in sys.argv[2:] if '=' not in a]
    kw = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
    w = int(kw.get('w', 270)); h = w * 16 // 9
    per = int(kw.get('per', 8)); grid = int(kw.get('grid', 0))
    ims = []
    for a in args:
        name, t = a.split(':')[0], float(a.split(':')[1])
        im = grab(name, t, w, h)
        if grid:
            k = w / 1080.0
            for x in range(120, 1080, 120):
                cv2.line(im, (int(x * k), 0), (int(x * k), h), (0, 255, 255), 1)
                cv2.putText(im, str(x), (int(x * k) + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1)
            for y in range(120, 1920, 120):
                cv2.line(im, (0, int(y * k)), (w, int(y * k)), (0, 255, 255), 1)
                cv2.putText(im, str(y), (2, int(y * k) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1)
        cv2.putText(im, f'{name} {t:.2f}', (4, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 4)
        cv2.putText(im, f'{name} {t:.2f}', (4, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        ims.append(im)
    rows = []
    for i in range(0, len(ims), per):
        r = ims[i:i + per]
        while len(r) < per:
            r.append(np.zeros_like(ims[0]))
        rows.append(np.hstack(r))
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
    print(out, len(ims))
