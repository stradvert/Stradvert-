# ks.py : rows of crops round a moving subject, with a labelled grid in source coordinates, for keying a box by hand.
#   python3 ks.py out.jpg clip:t0:t1:cx:cy[:win] ...      one row a shot, eight tiles from t0 to t1; win is the window width in source pixels
import sys, os, json, subprocess
import numpy as np, cv2
B = os.getcwd()                    # run from the long form's build folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}


def grab(name, t):
    s = SL[name]
    vf = {'p': 'crop=608:1080:656:0,scale=1080:1920'}.get(s['kind'], 'scale=1080:1920')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', s['path'], '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    if len(r.stdout) < 1080 * 1920 * 3:
        return np.zeros((1920, 1080, 3), np.uint8)
    return np.frombuffer(r.stdout, np.uint8).reshape(1920, 1080, 3).copy()


def tile(im, cx, cy, win, label, tw=320, th=384):
    wh = int(win * th / tw)
    x0 = int(np.clip(cx - win / 2, 0, 1080 - win)); y0 = int(np.clip(cy - wh / 2, 0, 1920 - wh))
    c = cv2.resize(im[y0:y0 + wh, x0:x0 + win], (tw, th), interpolation=cv2.INTER_AREA)
    k = tw / win
    for x in range((x0 // 60 + 1) * 60, x0 + win, 60):
        big = x % 120 == 0
        cv2.line(c, (int((x - x0) * k), 0), (int((x - x0) * k), th), (0, 255, 255) if big else (0, 150, 150), 1)
        if big:
            cv2.putText(c, str(x), (int((x - x0) * k) + 2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (0, 255, 255), 1)
    for y in range((y0 // 60 + 1) * 60, y0 + wh, 60):
        big = y % 120 == 0
        cv2.line(c, (0, int((y - y0) * k)), (tw, int((y - y0) * k)), (0, 255, 255) if big else (0, 150, 150), 1)
        if big:
            cv2.putText(c, str(y), (2, int((y - y0) * k) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (0, 255, 255), 1)
    cv2.putText(c, label, (4, th - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 4)
    cv2.putText(c, label, (4, th - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
    return c


if __name__ == '__main__':
    out = sys.argv[1]
    rows = []
    for a in sys.argv[2:]:
        p = a.split(':')
        clip, t0, t1, cx, cy = p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4])
        win = int(p[5]) if len(p) > 5 else 640
        ts = [t0] if t1 <= t0 else list(np.linspace(t0, t1, 8))
        r = [tile(grab(clip, t), cx, cy, win, f'{clip} {t:.2f}') for t in ts]
        while len(r) < 8:
            r.append(np.zeros_like(r[0]))
        rows.append(np.hstack(r))
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 86])
    print(out, len(rows))
