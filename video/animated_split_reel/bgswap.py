# Background replacement and grade for the head-and-shoulders panel (1080x1020).
# Robust Video Matting pulls the speaker off the room (alpha + spill-free foreground colour), the foreground gets a
# skin-friendly grade, and it is composited over two backgrounds:
#   sky:    the LA skyline at sunset from his own b-roll (brolls osmo.mp4, Griffith Observatory), shallow-focus blur,
#           sunset light wrapped onto his edges
#   studio: a white seamless cyclorama built in code, soft key falloff, a soft shadow behind him, fine grain
# usage: python3 bgswap.py test <f,f,f> <outdir>   |   python3 bgswap.py full
import sys, os, json, subprocess
import numpy as np, cv2, onnxruntime as ort

W, H, FPS = 1080, 1020, 30
SEGS = json.load(open("segs.json"))["segs"]
NF = SEGS[-1]["f0"] + SEGS[-1]["n"]
so = ort.SessionOptions(); so.intra_op_num_threads = 4
RVM = ort.InferenceSession("models/rvm_resnet50_fp32.onnx", so, providers=["CPUExecutionProvider"])
DR = np.array([0.4], np.float32)


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---- backgrounds ---------------------------------------------------------------------------------------------
plate = cv2.cvtColor(cv2.imread("bg/plate_242.png", cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB)
plate = plate.astype(np.float32) / (65535.0 if plate.dtype == np.uint16 else 255.0)
PH_, PW_ = plate.shape[:2]


def sky_at(f):
    # crop the sunset so the horizon sits just under eye level, a slow push-in over the whole video
    z = 1.25 + 0.04 * f / max(1, NF)
    ch = PH_ / z; cw = ch * W / H
    x0 = (PW_ - cw) / 2 + 40; y0 = (PH_ - ch) * 0.72
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    img = cv2.warpAffine(plate, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    img = cv2.GaussianBlur(img, (0, 0), 3.2)                       # shallow focus: the city sits far behind him
    # lift the city lights a touch so they bloom like out-of-focus bokeh
    lum = img.mean(2, keepdims=True); glow = cv2.GaussianBlur(np.clip(lum - 0.35, 0, 1) * img, (0, 0), 9)
    return np.clip(img * 1.04 + glow * 0.6, 0, 1)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx - 540) / 620) ** 2 + ((yy - 360) / 760) ** 2)
STUDIO = (0.985 - 0.13 * sstep(_r, 0.25, 1.25))[..., None] * np.array([1.0, 0.998, 0.99], np.float32)


def studio_at(f, a):
    bg = STUDIO.copy()
    # soft key shadow cast on the seamless, down and to the right of him
    sh = cv2.GaussianBlur(a, (0, 0), 26)
    sh = np.pad(sh, ((22, 0), (34, 0)))[:H, :W]
    bg *= (1 - 0.16 * sh)[..., None]
    bg += np.random.default_rng(f).normal(0, 0.004, bg.shape).astype(np.float32)
    return np.clip(bg, 0, 1)


# ---- the subject grade ---------------------------------------------------------------------------------------
def grade(x, look):
    # neutral-warm balance with a touch less magenta, mids lifted, gentle contrast, clean whites, local contrast
    x = x * np.array([1.012, 1.008, 0.985], np.float32)
    x = np.clip(x, 0, 1) ** 0.92
    x = 0.46 + (x - 0.46) * 1.06
    hi = x > 0.9; x = np.where(hi, 0.9 + 0.1 * np.tanh((x - 0.9) / 0.1), x)
    l = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    loc = l - cv2.GaussianBlur(l[..., 0], (0, 0), 14)[..., None]
    x = x + loc * 0.22
    # pull the red/magenta in the skin back a little: reduce saturation where red leads green the most
    rg = np.clip((x[..., 0:1] - x[..., 1:2]) * 4, 0, 1)
    x = l + (x - l) * (1.04 - 0.12 * rg)
    if look == "sky":
        # sunset grade: warm the key slightly, cool the deepest shadows, settle exposure to the dusk plate
        x = x * np.array([1.015, 0.995, 0.975], np.float32) * 0.97
        x += (1 - sstep(l, 0.0, 0.35)) * np.array([-0.012, 0.0, 0.018], np.float32)
    else:
        x = x * 1.03
    return np.clip(x, 0, 1)


def room_bg(x):
    b = grade(x, "studio") / 1.03
    l = b.mean(2, keepdims=True)
    b = np.where(l > 0.7, 0.7 + (b - 0.7) * 0.45, b)            # tame the blown-out window
    b = cv2.GaussianBlur(b, (0, 0), 2.2) * 0.86                    # a touch of shallow focus, a stop darker
    v = 1 - 0.28 * sstep(_r, 0.35, 1.3)[..., None]                 # soft vignette
    return np.clip(b * v, 0, 1)


def composite(fgr, a, bg, look):
    a3 = a[..., None]
    fg = grade(fgr, look)
    # light wrap: the background's light bleeds a few pixels onto his edges, the way real backlight does
    inner = np.clip(a - cv2.GaussianBlur(a, (0, 0), 7), 0, 1) * 2.2
    wrap = cv2.GaussianBlur(bg, (0, 0), 14)
    k = 0.55 if look == "sky" else 0.35 if look == "studio" else 0.0
    fg = np.clip(fg + (wrap - fg) * (np.clip(inner, 0, 1)[..., None] * k), 0, 1)
    return fg * a3 + bg * (1 - a3)


def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "wide.mov", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


starts = {s["f0"] for s in SEGS}


def run(test=None, outdir=None):
    rec = None
    outs = {}
    LOOKS = os.environ.get("LOOKS", "room").split(",")
    if test is None:
        for look in LOOKS:
            outs[look] = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                           "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", f"wide_{look}.mov"], stdin=subprocess.PIPE)
    want = set(test or [])
    last = max(want) if want else None
    for f, im in enumerate(frames()):
        if f in starts:
            rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
            src = (im.astype(np.float32) / 255).transpose(2, 0, 1)[None]
            for _ in range(2):           # warm the recurrent state on the first frame of each take
                _, _, *rec = RVM.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": DR})
        x = im.astype(np.float32) / 255
        fgr, pha, *rec = RVM.run(None, {"src": x.transpose(2, 0, 1)[None], "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": DR})
        a = np.clip(pha[0, 0], 0, 1); a = sstep(a, 0.04, 0.96)
        a[:28] = np.where(a[:28] > 0.85, a[:28], 0)       # the old ceiling must not leak in along the top edge
        fg = np.clip(fgr[0].transpose(1, 2, 0), 0, 1)
        if test is not None:
            if f in want:
                for look, bg in (("sky", sky_at(f)), ("studio", studio_at(f, a))):
                    out = composite(fg, a, bg, look)
                    cv2.imwrite(f"{outdir}/{look}_{f:05d}.jpg", cv2.cvtColor((out * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
                orig = grade(x, "studio")
                cv2.imwrite(f"{outdir}/orig_{f:05d}.jpg", cv2.cvtColor((x * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            if f >= last: break
            continue
        for look in LOOKS:
            bg = room_bg(x) if look == "room" else sky_at(f) if look == "sky" else studio_at(f, a)
            outs[look].stdin.write((composite(fg, a, bg, "studio" if look == "room" else look) * 255 + 0.5).astype(np.uint8).tobytes())
        if f % 150 == 0: print("frame", f, flush=True)
    for p in outs.values(): p.stdin.close(); p.wait()
    print("done")


if __name__ == "__main__":
    if sys.argv[1] == "test":
        os.makedirs(sys.argv[3], exist_ok=True)
        run([int(v) for v in sys.argv[2].split(",")], sys.argv[3])
    else:
        run()
