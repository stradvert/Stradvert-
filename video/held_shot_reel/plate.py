# The balcony shot as a plate: the camera's rotation taken out (derot.py), a window of the frame shown at a
# chosen zoom, and the phone's wide-gamut colour converted to standard colour.
import json, subprocess, numpy as np, cv2
OW, OH = 1080, 1920
P3_TO_709 = np.array([[1.2249401, -0.2249404, 0.0], [-0.0420569, 1.0420571, 0.0], [-0.0196376, -0.0786361, 1.0982735]], np.float32)
def eotf(v):   # BT.709 curve to linear
    v = np.asarray(v, np.float32)
    return np.where(v < 0.081, v / 4.5, np.power((v + 0.099) / 1.099, 1 / 0.45))
def oetf(l):
    l = np.clip(l, 0, 1)
    return np.where(l < 0.018, 4.5 * l, 1.099 * np.power(l, 0.45) - 0.099)
LUT = eotf(np.arange(65536, dtype=np.float32) / 65535.0).astype(np.float32)
def to709(img16):
    """uint16 RGB in the phone's P3 colour -> float32 RGB 0..1 in standard (709) colour."""
    lin = LUT[img16]
    out = lin @ P3_TO_709.T
    return oetf(out).astype(np.float32)
class Derot:
    def __init__(self, path, smooth=0):
        d = json.load(open(path)); self.fps = d['fps']; self.W, self.H_ = d['W'], d['H']; self.F = d['F']
        fr = {int(k): v for k, v in d['frames'].items() if v}
        self.idx = sorted(fr)
        par = np.array([fr[i]['par'] for i in self.idx])
        if smooth:
            from scipy.signal import savgol_filter
            par = savgol_filter(par, smooth, 2, axis=0)
        self.par = dict(zip(self.idx, par)); self.near = {i: fr[i]['near'] for i in self.idx}
        cx, cy = self.W / 2.0, self.H_ / 2.0
        self.K = np.array([[self.F, 0, cx], [0, self.F, cy], [0, 0, 1.0]]); self.Ki = np.linalg.inv(self.K)
    def Hm(self, i):
        p = self.par[i]; R, _ = cv2.Rodrigues(np.array(p[:3], np.float64)); S = np.diag([np.exp(p[3])] * 2 + [1.0])
        return self.K @ S @ R @ self.Ki
def view(z, a_ref, a_out):
    """output pixel -> reference pixel: the reference point a_ref sits at output point a_out, at zoom z."""
    return np.array([[1 / z, 0, a_ref[0] - a_out[0] / z], [0, 1 / z, a_ref[1] - a_out[1] / z], [0, 0, 1.0]])
def corners_ok(M, W, H_):
    pts = np.array([[0, 0, 1], [OW - 1, 0, 1], [0, OH - 1, 1], [OW - 1, OH - 1, 1]], np.float64) @ M.T
    pts = pts[:, :2] / pts[:, 2:3]
    return pts, (pts[:, 0].min(), W - 1 - pts[:, 0].max(), pts[:, 1].min(), H_ - 1 - pts[:, 1].max())
def warp(img16, M):
    return cv2.warpPerspective(img16, M, (OW, OH), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def frames(src, n_first, n_last, W=1440, H_=1920):
    """Yield (index, uint16 RGB frame) for decoded frames n_first..n_last, read in order from the start."""
    cmd = ['ffmpeg', '-v', 'error', '-i', src, '-frames:v', str(n_last + 1), '-vf',
           'scale=in_color_matrix=bt601:in_range=pc:out_range=pc:flags=bicubic+accurate_rnd+full_chroma_int',
           '-pix_fmt', 'rgb48le', '-f', 'rawvideo', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    n = W * H_ * 6; i = 0
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        if i >= n_first: yield i, np.frombuffer(b, np.uint16).reshape(H_, W, 3)
        i += 1
    p.stdout.close(); p.wait()
def dither8(f, rng):
    return np.clip(f * 255.0 + (rng.random(f.shape, dtype=np.float32) - rng.random(f.shape, dtype=np.float32)) * 0.5 + 0.5, 0, 255).astype(np.uint8)
