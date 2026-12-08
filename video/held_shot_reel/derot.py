# Hold a handheld shot still on its far background by taking out the camera's rotation, frame by frame.
# The sideways sway of the camera stays in as natural parallax on the near objects.
#   python3 derot.py clip.mov out.json t_ref t_start t_end [focal_px]
# out.json: per frame the homography H (reference pixel -> this frame's pixel), the fit error, and how far the
# near objects sit from where they are in the reference frame (a measure of where the camera is in its sway).
import sys, json, cv2, numpy as np
from scipy.optimize import least_squares
p, out, tr, ta, tb = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
F = float(sys.argv[6]) if len(sys.argv) > 6 else 1450.0
cap = cv2.VideoCapture(p); fps = cap.get(cv2.CAP_PROP_FPS)
W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H_ = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
cx, cy = W / 2.0, H_ / 2.0
K = np.array([[F, 0, cx], [0, F, cy], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
def hom(par):
    R, _ = cv2.Rodrigues(np.array(par[:3], np.float64))
    S = np.diag([np.exp(par[3]), np.exp(par[3]), 1.0])
    return K @ S @ R @ Ki
def proj(Hm, pts):
    q = np.c_[pts, np.ones(len(pts))] @ Hm.T
    return q[:, :2] / q[:, 2:3]
def mk(y0, y1, holes=()):
    m = np.zeros((H_, W), np.uint8); m[y0:y1, :] = 255
    for a, b in holes: m[:, a:b] = 0
    return m
bars = [(60, 160), (530, 620), (885, 970), (1165, 1245), (1405, 1440)]
m_sky = mk(560, 1010, bars); m_near = mk(1380, 1900)
sift = cv2.SIFT_create(5000, contrastThreshold=0.02)
bf = cv2.BFMatcher(cv2.NORM_L2)
ir, ia, ib = int(round(tr * fps)), int(round(ta * fps)), int(round(tb * fps))
cap.set(cv2.CAP_PROP_POS_FRAMES, ir); ok, ref = cap.read()
g0 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
k0s, d0s = sift.detectAndCompute(g0, m_sky); k0n, d0n = sift.detectAndCompute(g0, m_near)
print('ref features sky', len(k0s), 'near', len(k0n), 'fps', fps, 'size', W, H_)
def match(k0, d0, g, m):
    kp, des = sift.detectAndCompute(g, m)
    if des is None or len(kp) < 8: return None, None
    mm = bf.knnMatch(d0, des, k=2)
    good = [a for a, b in mm if a.distance < 0.75 * b.distance]
    if len(good) < 8: return None, None
    return np.float64([k0[m_.queryIdx].pt for m_ in good]), np.float64([kp[m_.trainIdx].pt for m_ in good])
res = {}
cap.set(cv2.CAP_PROP_POS_FRAMES, ia)
prev = np.zeros(4)
for i in range(ia, ib + 1):
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    src, dst = match(k0s, d0s, g, m_sky)
    if src is None: res[i] = None; continue
    M, inl = cv2.estimateAffinePartial2D(src.astype(np.float32), dst.astype(np.float32), method=cv2.RANSAC, ransacReprojThreshold=4.0, maxIters=5000, confidence=0.999)
    inl = inl.ravel().astype(bool); s_, d_ = src[inl], dst[inl]
    def fun(par): return (proj(hom(par), s_) - d_).ravel()
    best = None
    for x0 in (prev, np.zeros(4)):
        r = least_squares(fun, x0, loss='soft_l1', f_scale=1.0)
        if best is None or r.cost < best.cost: best = r
    par = best.x; prev = par
    e = np.hypot(*(proj(hom(par), s_) - d_).T)
    keep = e < 2.0
    if keep.sum() >= 12:
        s2, d2 = s_[keep], d_[keep]
        r = least_squares(lambda q: (proj(hom(q), s2) - d2).ravel(), par)
        par = r.x; e = np.hypot(*(proj(hom(par), s2) - d2).T)
    Hm = hom(par)
    near = None
    sn, dn = match(k0n, d0n, g, m_near)
    if sn is not None:
        dd = dn - proj(Hm, sn)                      # where the near objects are, against the far background
        med = np.median(dd, 0); ok_ = np.hypot(*(dd - med).T) < 25
        if ok_.sum() >= 8: near = [float(np.median(dd[ok_, 0])), float(np.median(dd[ok_, 1])), int(ok_.sum())]
    res[i] = {'H': Hm.tolist(), 'par': par.tolist(), 'rms': float(np.sqrt((e ** 2).mean())), 'n': int(len(e)), 'near': near}
    if (i - ia) % 15 == 0:
        c = proj(Hm, np.array([[cx, 900.0]]))[0]
        print('%6.2fs  n %3d rms %.2f  centre dx %6.1f dy %6.1f  yaw %.3f pitch %.3f roll %.3f deg  scale %.4f  near %s' % (
            i / fps, len(e), res[i]['rms'], c[0] - cx, c[1] - 900, np.degrees(par[1]), np.degrees(par[0]), np.degrees(par[2]), np.exp(par[3]),
            ('%6.1f %6.1f (%d)' % tuple(near)) if near else 'none'))
json.dump({'fps': fps, 'W': W, 'H': H_, 'F': F, 'ir': ir, 'ia': ia, 'ib': ib, 'frames': {str(k): v for k, v in res.items()}}, open(out, 'w'))
