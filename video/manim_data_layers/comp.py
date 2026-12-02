# Compositor: graded picture square -> Manim back layer (with glow and the speaker's shadow) -> speaker cut-out -> captions.
# usage: python3 comp.py still <frame> <back.png> <caps.png> <out.jpg>   |   python3 comp.py full <back_dir> <caps_dir> <out.mp4>
import sys, os, glob, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
sys.path.insert(1, os.path.join(HERE, "..", "square_trailer_edit"))
from shots import SHOTS, NF
try:
    from grade import grade                 # the looks tuned for this footage live in ../square_trailer_edit/grade.py
except ImportError:
    def grade(img, look="day"):
        """Fallback when grade.py is not on the path: a gentle contrast curve and a touch of saturation."""
        x = np.clip(0.45 + (img - 0.45) * 1.12, 0, 1)
        l = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
        return np.clip(l + (x - l) * 1.08, 0, 1)
SQ0 = 480
XS = np.arange(1080, dtype=np.float32)


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


SCRIM = {"A": 1 - 0.50 * (1 - sstep(XS, 190, 640)), "B": 1 - 0.60 * (1 - sstep(XS, 190, 640)), "C": 1 - 0.60 * (1 - sstep(XS, 190, 640))}
YS = np.arange(1080, dtype=np.float32)
CAPSCRIM = (1 - 0.55 * sstep(YS, 850, 1060))[:, None, None]


def shot_of(f):
    for key, a, b, sc, x0, look in SHOTS:
        if a <= f < b:
            return sc, look
    raise ValueError(f)


def rgba(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        return np.zeros((1920, 1080, 4), np.float32)
    im = im.astype(np.float32) / 255
    return np.dstack([im[..., 2], im[..., 1], im[..., 0], im[..., 3]])


def frame(f, back_png, caps_png):
    sc, look = shot_of(f)
    sq = cv2.cvtColor(cv2.imread(f"sq/{f+1:05d}.png"), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    a = cv2.imread(f"al/{f+1:05d}.png", cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    a = sstep(a, 0.10, 0.90)
    g = np.clip(grade(sq, look), 0, 1).astype(np.float32)
    canvas = np.zeros((1920, 1080, 3), np.float32) + np.array([5, 5, 6], np.float32) / 255
    bg = g * SCRIM[sc][None, :, None]
    canvas[SQ0:SQ0 + 1080] = bg
    B = rgba(back_png)
    # the speaker throws a soft shadow onto the graphics behind him
    sh = cv2.GaussianBlur(a, (0, 0), 22)
    sh = np.roll(sh, (-16, 8), axis=(1, 0))
    B[SQ0:SQ0 + 1080, :, :3] *= (1 - 0.42 * sh)[..., None]
    pm = B[..., :3] * B[..., 3:4]
    glow = cv2.GaussianBlur(pm, (0, 0), 18) * 0.42 + cv2.GaussianBlur(pm, (0, 0), 5) * 0.18
    canvas = np.clip(canvas + glow, 0, 1)
    canvas = pm + canvas * (1 - B[..., 3:4])
    sqv = canvas[SQ0:SQ0 + 1080]
    sqv[:] = g * a[..., None] + sqv * (1 - a[..., None])
    sqv *= CAPSCRIM
    C = rgba(caps_png)
    ca = C[..., 3]
    shd = np.clip(cv2.GaussianBlur(ca, (0, 0), 7) * 1.5 + cv2.GaussianBlur(np.roll(ca, 3, axis=0), (0, 0), 2) * 0.8, 0, 1)
    canvas *= (1 - 0.78 * shd)[..., None]
    canvas = C[..., :3] * C[..., 3:4] + canvas * (1 - C[..., 3:4])
    canvas += np.random.default_rng(f).normal(0, 0.006, canvas.shape).astype(np.float32)
    return (np.clip(canvas, 0, 1) * 255 + 0.5).astype(np.uint8)


def _job(a):
    return frame(*a)


if __name__ == "__main__":
    if sys.argv[1] == "still":
        f = int(sys.argv[2])
        cv2.imwrite(sys.argv[5], cv2.cvtColor(frame(f, sys.argv[3], sys.argv[4]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        import re
        from multiprocessing import Pool
        bd, cd, out = sys.argv[2:5]
        num = lambda d: sorted(f for f in glob.glob(d + "/*.png") if re.search(r"\d{4,}\.png$", f))
        bs, cs = num(bd), num(cd)
        print("back frames", len(bs), "caps frames", len(cs), flush=True)
        assert len(bs) == NF and len(cs) == NF, "each layer needs exactly one numbered PNG per frame"   # a single still must never pass for a sequence
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                              "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for f, im in enumerate(pool.imap(_job, [(f, bs[f], cs[f]) for f in range(NF)], chunksize=4)):
                p.stdin.write(im.tobytes())
                if f % 100 == 0:
                    print("frame", f, flush=True)
        p.stdin.close(); p.wait()
