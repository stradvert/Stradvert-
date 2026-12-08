# One handheld shot at half speed, with lines that land on what he does in it: he walks in with his back to the
# camera, stands in front of the view, turns round and points. The last picture is held with a slow push so the
# last line can be read. No music is laid in: he adds a sound in the app.
#   python3 -I turn_reel.py clip.mov plan
#   python3 -I turn_reel.py clip.mov stills out_dir [t ...]
#   python3 -I turn_reel.py clip.mov render out.mp4
# The clip is 60 frames a second: one source frame for each reel frame is half speed with no made-up frames.
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

CLIP = sys.argv[1]; MODE = sys.argv[2]
W, H, FPS = 1080, 1920, 30
SRC_FPS = 60000 / 1001.0
K0, K1 = 463, 694            # source frames used, first and last
HOLD = 27                    # reel frames the last picture is held for
NM = K1 - K0 + 1; N = NM + HOLD
PUSH, PUSH_C = 0.03, (640.0, 800.0)      # how far the held picture pushes in, and about which point
FONT = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
T2, T3, T4 = 3.0, 5.3, 6.9   # his back is in the frame / he turns round / his arm is up
OUT = 0.14                   # a line fades out over this
LINES = [                    # text, size, weight, top y, centre x, in (None: there from the first frame), out (None: stays)
    ('I get rejected for a living.', 60, 'SemiBold', 330, 540, None, T2 - OUT),
    ('(I stop strangers in the street)', 44, 'Medium', 420, 540, 0.35, T2 - OUT),
    ('Most of them do this.', 60, 'SemiBold', 330, 540, T2, T3 - OUT),
    ('Then one turns round.', 60, 'SemiBold', 330, 540, T3, None),
    ("(that one's the ad)", 44, 'Medium', 420, 540, T4, None),
]
_fc = {}


def font(weight, px):
    k = (weight, px)
    if k not in _fc: _fc[k] = ImageFont.truetype(FONT % weight, px)
    return _fc[k]


def sprite(text, size, weight='SemiBold', col=(255, 255, 255), ss=2, blur=8, op=0.85):
    """white type with a soft and a tight shadow -> (rgba, pad, w, h). The type's origin is at (pad, pad)."""
    f = font(weight, size * ss); pad = (blur * 3 + 6) * ss
    w = int(np.ceil(ImageDraw.Draw(Image.new('L', (8, 8))).textlength(text, font=f))); asc, desc = f.getmetrics(); h = asc + desc
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).text((pad, pad + 2 * ss), text, font=f, fill=255)
    soft = sh.filter(ImageFilter.GaussianBlur(blur * ss)).point(lambda v: int(min(255, v * op * 1.25)))
    tight = sh.filter(ImageFilter.GaussianBlur(2 * ss)).point(lambda v: int(min(255, v * 0.55)))
    black = Image.new('RGBA', im.size, (0, 0, 0, 255))
    im.paste(black, (0, 0), soft); im.paste(black, (0, 0), tight)
    ImageDraw.Draw(im).text((pad, pad), text, font=f, fill=col + (255,))
    return np.array(im.resize((im.size[0] // ss, im.size[1] // ss), Image.LANCZOS)), pad // ss, w / ss, h / ss


def over(dst, rgba, x, y, op=1.0):
    x, y = int(round(x)), int(round(y)); h, w = rgba.shape[:2]; HH, WW = dst.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, WW), min(y + h, HH)
    if x1 <= x0 or y1 <= y0 or op <= 0.003: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = src[:, :, 3:4] / 255.0 * op
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = np.clip(reg * (1 - a) + src[:, :, :3] * a + 0.5, 0, 255).astype(np.uint8)


def over_c(dst, rgba, cx, cy, s=1.0, op=1.0):
    if abs(s - 1) > 1e-4:
        nw, nh = max(2, int(round(rgba.shape[1] * s))), max(2, int(round(rgba.shape[0] * s)))
        rgba = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    over(dst, rgba, cx - rgba.shape[1] / 2.0, cy - rgba.shape[0] / 2.0, op)


def ramp(t, t0, d): return float(np.clip((t - t0) / d, 0.0, 1.0))
def smooth(u): return u * u * (3 - 2 * u)


def tpop(t):          # seconds since a line arrived -> (scale, opacity, rise)
    d = 0.26; u = min(max(t, 0) / d, 1.0)
    s = 1 - 0.12 * np.exp(-6.0 * u) * np.cos(7.0 * u) if u < 1 else 1.0
    return s, min(max(t, 0) / 0.07, 1.0), (1 - min(u * 1.8, 1.0)) ** 2 * 12


class Line:
    def __init__(self, text, size, weight, y, cx, tin, tout):
        self.sp, self.pad, self.w, self.h = sprite(text, size, weight)
        self.text, self.y, self.cx, self.tin, self.tout = text, y, cx, tin, tout
        self.box = [round(cx - self.w / 2.0), y, round(cx + self.w / 2.0), round(y + self.h)]

    def draw(self, fr, t):
        if self.tin is None: s, op, rise = 1.0, 1.0, 0.0
        elif t < self.tin: return
        else: s, op, rise = tpop(t - self.tin)
        if self.tout is not None: op *= 1 - ramp(t, self.tout, OUT)
        if op <= 0.003: return
        over_c(fr, self.sp, self.cx, self.y + self.h / 2.0 + rise, s, op)


def read(k0, n):
    """n source frames from frame k0, upright, 1080 x 1920, full range rgb"""
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.5f' % ((k0 - 0.5) / SRC_FPS), '-i', CLIP, '-frames:v', str(n), '-vf',
           'scale=%d:%d:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=pc' % (W, H),
           '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    while True:
        b = pr.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pr.stdout.close(); pr.wait()


def push(im, k):
    u = (k - NM + 1) / float(HOLD); z = 1 + PUSH * smooth(u); c = PUSH_C
    M = np.float32([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def compose(k, bg, G):
    fr = bg.copy(); t = k / float(FPS)
    for ln in G: ln.draw(fr, t)
    return fr


def guides(im):
    g = im.copy()
    cv2.rectangle(g, (0, 285), (1079, 1635), (0, 255, 255), 2)          # centre 4:5
    cv2.rectangle(g, (60, 220), (960, 1500), (255, 0, 255), 1)          # clear of the app's buttons
    return g


G = [Line(*a) for a in LINES]
if MODE == 'plan':
    print('%d frames, %.2f s: %d moving (source frames %d to %d, %.2f to %.2f s of the clip), %d held' % (N, N / FPS, NM, K0, K1, K0 / SRC_FPS, K1 / SRC_FPS, HOLD))
    for ln in G:
        print('  %-36s in %s out %s  box %s' % (ln.text, 'frame 0' if ln.tin is None else '%.2f s (clip %.2f s)' % (ln.tin, (K0 + ln.tin * FPS) / SRC_FPS), 'end' if ln.tout is None else '%.2f s' % (ln.tout + OUT), ln.box))
elif MODE == 'stills':
    out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    ts = [float(x) for x in sys.argv[4:]] or [0.0, 0.5, 1.5, 2.6, 3.1, 4.2, 5.0, 5.4, 6.0, 6.8, 7.2, 7.6, 8.0, N / FPS - 1.0 / FPS]
    tiles = []
    for t in ts:
        k = min(int(round(t * FPS)), N - 1); bg = next(read(K0 + min(k, NM - 1), 1))
        if k >= NM: bg = push(bg, k)
        fr = compose(k, bg, G)
        Image.fromarray(fr).save('%s/st_%05.2f.jpg' % (out, k / FPS), quality=93)
        tl = cv2.resize(guides(fr), (360, 640), interpolation=cv2.INTER_AREA)
        cv2.putText(tl, '%.2f' % (k / FPS), (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2, cv2.LINE_AA); tiles.append(tl)
    cols = 7; rows = [np.hstack(tiles[i:i + cols] + [np.zeros_like(tiles[0])] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    Image.fromarray(np.vstack(rows)).save(out + '/sheet.jpg', quality=88); print('sheet', out + '/sheet.jpg')
elif MODE == 'render':
    out = sys.argv[3]
    enc = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '%.4f' % (N / float(FPS)),
           '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
           '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', '-map_metadata', '-1', '-map_chapters', '-1', out]
    pe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    k = 0; last = None
    for bg in read(K0, NM):
        pe.stdin.write(compose(k, bg, G).tobytes()); last = bg; k += 1
    assert k == NM, 'read %d of %d source frames' % (k, NM)
    for k in range(NM, N): pe.stdin.write(compose(k, push(last, k), G).tobytes())
    pe.stdin.close(); pe.wait(); print('wrote', out, N, 'frames')
