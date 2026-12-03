# Compositor: talking head (pushed down by the cartoon panel when split) + real street b-roll in the phone screens +
# the canvas layer + the Manim layer (fix beat) -> frames. usage:
#   python3 compose.py still <layer dir> <f,f,f> <out dir>
#   python3 compose.py full <layer dir> <manim dir or -> <out.mp4>
import sys, os, json, glob, subprocess
import numpy as np, cv2

PH, W, H, FPS = 900, 1080, 1920, 30
SEGS = json.load(open("segs.json"))
NF = SEGS["nf"]
# real street interviews from 1130.mp4 (Drive), vertical phone clips inside a 1920x1080 frame
BROLL = [("src/d1130.mp4", 230.0), ("src/d1130.mp4", 232.0)]


def read_layout(d):
    L = {}
    for p in glob.glob(f"{d}/layout_*.json"):
        L.update({int(k): v for k, v in json.load(open(p)).items()})
    return L


def broll_frames(src, t0, n, w, h):
    """n frames from a vertical clip that sits pillarboxed in the 1920x1080 file, cropped to w x h."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-frames:v", str(n), "-vf",
                        f"fps={FPS},crop=608:1080:656:0,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    k = len(a) // (w * h * 3)
    return a[: k * w * h * 3].reshape(k, h, w, 3)


def base_iter(path="base.mov", h=H):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    while True:
        b = p.stdout.read(W * h * 3)
        if len(b) < W * h * 3:
            break
        last = np.frombuffer(b, np.uint8).reshape(h, W, 3)
        yield last
    while True:
        yield last


def over(dst, rgba):
    a = rgba[..., 3:4].astype(np.float32) / 255
    dst[:] = (rgba[..., :3].astype(np.float32) * a + dst.astype(np.float32) * (1 - a) + 0.5).astype(np.uint8)


_br = {}


def frame(f, base, layer_png, lay, manim_png=None, wide=None):
    out = np.zeros((H, W, 3), np.uint8)
    L = lay.get(f, {"k": 1, "cut": False, "screens": []})
    if not L["cut"]:
        dy = int(round(PH * L["k"]))
        if dy >= PH and wide is not None:
            out[PH:] = wide
        else:
            out[dy:] = base[: H - dy]
        for s in L["screens"]:
            x, y, w, h = int(s["x"]), int(round(s["y"])), int(s["w"]), int(s["h"])
            key = s["clip"]
            if key not in _br:
                src, t0 = BROLL[key]
                _br[key] = (f, broll_frames(src, t0, 200, w, h))
            f0, fr = _br[key]
            img = fr[min(len(fr) - 1, f - f0)]
            y0, y1 = max(0, y), min(H, y + h)
            if y1 > y0:
                out[y0:y1, x:x + w] = img[y0 - y:y1 - y]
    lay_img = cv2.imread(layer_png, cv2.IMREAD_UNCHANGED)
    if lay_img is not None:
        over(out, cv2.cvtColor(lay_img, cv2.COLOR_BGRA2RGBA))
    if manim_png and os.path.exists(manim_png):
        m = cv2.imread(manim_png, cv2.IMREAD_UNCHANGED)
        if m is not None and m.shape[2] == 4:
            over(out, cv2.cvtColor(m, cv2.COLOR_BGRA2RGBA))
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        ld, fs, od = sys.argv[2], [int(x) for x in sys.argv[3].split(",")], sys.argv[4]
        os.makedirs(od, exist_ok=True)
        lay = read_layout(ld)
        cap = cv2.VideoCapture("base.mov"); capw = cv2.VideoCapture(os.environ.get("WIDE", "wide.mov"))
        for f in fs:
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(f, NF - 1)); ok, bgr = cap.read()
            capw.set(cv2.CAP_PROP_POS_FRAMES, min(f, NF - 1)); ok, bgrw = capw.read()
            base = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB); wide = cv2.cvtColor(bgrw, cv2.COLOR_BGR2RGB)
            img = frame(f, base, f"{ld}/{f:05d}.png", lay, f"manim/{f:05d}.png" if os.path.isdir("manim") else None, wide)
            cv2.imwrite(f"{od}/s_{f:05d}.jpg", cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print("stills", len(fs))
    else:
        ld, md, outp = sys.argv[2], sys.argv[3], sys.argv[4]
        lay = read_layout(ld)
        total = len(glob.glob(f"{ld}/[0-9]*.png"))
        mp = {}
        if md != "-":
            for p in sorted(glob.glob(f"{md}/*.png")):
                mp[int(os.path.basename(p).split(".")[0])] = p
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
        bi = base_iter(); wi = base_iter(os.environ.get("WIDE", "wide.mov"), H - PH)
        for f in range(total):
            base = next(bi); wide = next(wi)
            enc.stdin.write(frame(f, base, f"{ld}/{f:05d}.png", lay, mp.get(f), wide).tobytes())
            if f % 300 == 0:
                print("frame", f, flush=True)
        enc.stdin.close(); enc.wait()
        print("done", total)
