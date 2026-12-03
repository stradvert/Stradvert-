# tee.py : find the print on a black T-shirt in a frame, so it can be pixelated shot by shot (the offer is held back in a promo).
# The print is whatever is white or strong yellow inside the dark shape of the shirt. The shirt is the dark blob under a seed point
# that the shot gives (a point on his shirt), followed from frame to frame.
#   box(frame_bgr, seed) -> (x, y, w, h) on the frame, or None when no print shows, and the next seed
import numpy as np, cv2

SC = 4          # work at a quarter size


def shirt(fr_small, seed):
    """the dark blob at or nearest the seed. returns (mask, centroid) or (None, seed)"""
    hsv = cv2.cvtColor(fr_small, cv2.COLOR_BGR2HSV)
    v = cv2.GaussianBlur(hsv[..., 2], (0, 0), 1.2)
    dark = ((v < 62) | ((v < 85) & (hsv[..., 1] < 70))).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(dark, 8)
    if n < 2:
        return None, seed, hsv
    sx, sy = int(seed[0] / SC), int(seed[1] / SC)
    h, w = dark.shape
    sx, sy = min(w - 1, max(0, sx)), min(h - 1, max(0, sy))
    k = lab[sy, sx]
    if k == 0 or st[k, cv2.CC_STAT_AREA] < 500:
        best, bd = 0, 1e9
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < 900:
                continue
            ys, xs = np.nonzero(lab == i)
            d = np.min((xs - sx) ** 2 + (ys - sy) ** 2)
            if d < bd:
                best, bd = i, d
        if best == 0 or bd > (70 / SC * 4) ** 2:
            return None, seed, hsv
        k = best
    m = (lab == k).astype(np.uint8)
    return m, (cen[k][0] * SC, cen[k][1] * SC), hsv


def box(fr, seed, grow=1.0):
    small = cv2.resize(fr, (fr.shape[1] // SC, fr.shape[0] // SC), interpolation=cv2.INTER_AREA)
    m, nseed, hsv = shirt(small, seed)
    if m is None:
        return None, seed
    x, y, w, h = cv2.boundingRect(m)
    ks = max(9, int(w * 0.42) | 1)
    closed = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ks, ks)))
    inner = cv2.erode(closed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    H_, S_, V_ = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    white = (V_ > 150) & (S_ < 70)
    yellow = (H_ >= 14) & (H_ <= 34) & (S_ > 150) & (V_ > 150)
    pr = ((white | yellow) & (inner > 0) & (m == 0)).astype(np.uint8)
    pr = cv2.morphologyEx(pr, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    if pr.sum() < 14:
        return None, nseed
    # keep the print pixels that hang together (text lines and the coin), drop stray specks far from the main mass
    ys, xs = np.nonzero(pr)
    cx, cy = np.median(xs), np.median(ys)
    keep = (np.abs(xs - cx) < w * 0.45) & (np.abs(ys - cy) < h * 0.40)
    xs, ys = xs[keep], ys[keep]
    if len(xs) < 12:
        return None, nseed
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    pw, ph = x1 - x0 + 1, y1 - y0 + 1
    mx, my = max(5, pw * 0.22 * grow), max(5, ph * 0.22 * grow)
    X0, Y0 = max(0, (x0 - mx) * SC), max(0, (y0 - my) * SC)
    X1, Y1 = min(fr.shape[1], (x1 + 1 + mx) * SC), min(fr.shape[0], (y1 + 1 + my) * SC)
    return (int(X0), int(Y0), int(X1 - X0), int(Y1 - Y0)), nseed


if __name__ == '__main__':
    import sys
    sys.path.insert(0, '.')
    import vf
    out = sys.argv[1]
    ims = []
    for a in sys.argv[2:]:
        name, t, sx, sy = a.split(':')
        fr = vf.grab(name, float(t))
        b, ns = box(fr, (float(sx), float(sy)))
        m, _, _ = shirt(cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA), (float(sx), float(sy)))
        im = fr.copy()
        if m is not None:
            mm = cv2.resize(m, (1080, 1920), interpolation=cv2.INTER_NEAREST)
            im[mm > 0] = (im[mm > 0] * 0.5 + np.array([120, 0, 0]) * 0.5).astype(np.uint8)
        if b:
            cv2.rectangle(im, (b[0], b[1]), (b[0] + b[2], b[1] + b[3]), (0, 255, 255), 6)
        cv2.circle(im, (int(float(sx)), int(float(sy))), 14, (0, 0, 255), -1)
        im = cv2.resize(im, (324, 576))
        cv2.putText(im, f'{name} {t} {b}', (4, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
        ims.append(im)
    per = 6
    rows = [np.hstack(ims[i:i + per] + [np.zeros_like(ims[0])] * (per - len(ims[i:i + per]))) for i in range(0, len(ims), per)]
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(out)
