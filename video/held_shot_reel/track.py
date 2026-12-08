# Where the camera points in every frame of a handheld clip, measured on the far background.
#   python3 -I track.py clip.mov out.json t_ref t_start t_end
# Frames are read upright at half size (1080 x 1920 for a vertical 4K clip). For each frame: the rotation
# (and a little zoom) that carries the reference frame's far background onto this frame.
import sys, json, subprocess, numpy as np, cv2
from scipy.optimize import least_squares
p, out, tr, ta, tb = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
W, H = 1080, 1920; F = 1450.0
FPS = 60000 / 1001.0
Y0, Y1 = int(sys.argv[6]) if len(sys.argv) > 6 else 860, int(sys.argv[7]) if len(sys.argv) > 7 else 1160   # the band of far rooftops and skyline
cx, cy = W / 2.0, H / 2.0
K = np.array([[F, 0, cx], [0, F, cy], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
def hom(par):
    R, _ = cv2.Rodrigues(np.array(par[:3], np.float64)); S = np.diag([np.exp(par[3]), np.exp(par[3]), 1.0])
    return K @ S @ R @ Ki
def proj(Hm, pts):
    q = np.c_[pts, np.ones(len(pts))] @ Hm.T
    return q[:, :2] / q[:, 2:3]
def read(t0, n):
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.4f' % t0, '-i', p, '-frames:v', str(n), '-vf', 'scale=%d:%d:flags=area' % (W, H), '-pix_fmt', 'gray', '-f', 'rawvideo', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    while True:
        b = pr.stdout.read(W * H)
        if len(b) < W * H: break
        yield np.frombuffer(b, np.uint8).reshape(H, W)
    pr.stdout.close(); pr.wait()
mask = np.zeros((H, W), np.uint8); mask[Y0:Y1, :] = 255
sift = cv2.SIFT_create(6000, contrastThreshold=0.015)
bf = cv2.BFMatcher(cv2.NORM_L2)
ir = int(round(tr * FPS)); ia = int(round(ta * FPS)); ib = int(round(tb * FPS))
g0 = next(read(ir / FPS, 1))
k0, d0 = sift.detectAndCompute(g0, mask)
print('reference frame', ir, 'features', len(k0), flush=True)
res = {}; prev = np.zeros(4)
for j, g in enumerate(read(ia / FPS, ib - ia + 1)):
    i = ia + j
    kp, des = sift.detectAndCompute(g, mask)
    if des is None or len(kp) < 12: res[i] = None; continue
    mm = bf.knnMatch(d0, des, k=2)
    good = [a for a, b in mm if a.distance < 0.72 * b.distance]
    if len(good) < 12: res[i] = None; print(i, 'few matches', len(good), flush=True); continue
    src = np.float64([k0[m.queryIdx].pt for m in good]); dst = np.float64([kp[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(src.astype(np.float32), dst.astype(np.float32), method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=5000, confidence=0.999)
    inl = inl.ravel().astype(bool); s_, d_ = src[inl], dst[inl]
    best = None
    for x0 in (prev, np.zeros(4)):
        r = least_squares(lambda q: (proj(hom(q), s_) - d_).ravel(), x0, loss='soft_l1', f_scale=1.0)
        if best is None or r.cost < best.cost: best = r
    par = best.x; e = np.hypot(*(proj(hom(par), s_) - d_).T)
    keep = e < 1.5
    if keep.sum() >= 12:
        s2, d2 = s_[keep], d_[keep]
        par = least_squares(lambda q: (proj(hom(q), s2) - d2).ravel(), par).x; e = np.hypot(*(proj(hom(par), s2) - d2).T)
    prev = par
    c = proj(hom(par), np.array([[cx, 1000.0]]))[0]
    res[i] = {'par': par.tolist(), 'rms': float(np.sqrt((e ** 2).mean())), 'n': int(len(e)), 'c': [float(c[0] - cx), float(c[1] - 1000.0)]}
    if j % 12 == 0:
        print('%6.2fs frame %d  n %4d rms %.2f  centre dx %7.1f dy %7.1f  roll %.2f deg  scale %.4f' % (i / FPS, i, len(e), res[i]['rms'], c[0] - cx, c[1] - 1000, np.degrees(par[2]), np.exp(par[3])), flush=True)
json.dump({'fps': FPS, 'W': W, 'H': H, 'F': F, 'ir': ir, 'ia': ia, 'ib': ib, 'frames': {str(k): v for k, v in res.items()}}, open(out, 'w'))
print('done', len([v for v in res.values() if v]), 'of', len(res))
