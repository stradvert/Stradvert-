# story_reel.py : a reel told in lines over several shots, with no voice and no music laid in.
# The opening shot comes back at the end, the last picture is held with a slow push, and the last line is the first half of
# a sentence that the opening line finishes, so the reel loops with a reason. Shots in the middle can be cropped, go black
# and white, or get a darker top for the type.
#   python3 -I story_reel.py spec.json plan
#   python3 -I story_reel.py spec.json stills out_dir [t ...]
#   python3 -I story_reel.py spec.json render out.mp4
# A shot plays one source frame for each reel frame: half speed from a 60 frames a second clip, real speed from 30.
# The spec is described in the README, with an example in story_spec.example.json.
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SPEC = json.load(open(sys.argv[1])); MODE = sys.argv[2]
W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
OUT = 0.14                   # a line fades out over this
SHOTS = SPEC['shots']
_fc = {}

# ---- the timeline
k = 0
for sh in SHOTS:
    sh['start'] = k; sh['len'] = sh['n'] + sh.get('hold', 0); k += sh['len']
N = k
BY = {sh['id']: sh for sh in SHOTS}

def when(a):                 # None, seconds, or [shot id, seconds after its start] ('hold' in third place: after its hold starts)
    if a is None or isinstance(a, (int, float)): return a
    sh = BY[a[0]]; base = sh['start'] + (sh['n'] if len(a) > 2 and a[2] == 'hold' else 0)
    return base / float(FPS) + a[1]

def font(weight, px):
    key = (weight, px)
    if key not in _fc: _fc[key] = ImageFont.truetype(FONT % weight, px)
    return _fc[key]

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
        self.text, self.y, self.cx, self.tin, self.tout = text, y, cx, when(tin), when(tout)
        self.box = [round(cx - self.w / 2.0), y, round(cx + self.w / 2.0), round(y + self.h)]
    def draw(self, fr, t):
        if self.tin is None: s, op, rise = 1.0, 1.0, 0.0
        elif t < self.tin - 1e-6: return
        else: s, op, rise = tpop(t - self.tin)
        if self.tout is not None: op *= 1 - ramp(t, self.tout, OUT)
        if op <= 0.003: return
        over_c(fr, self.sp, self.cx, self.y + self.h / 2.0 + rise, s, op)

# ---- pictures
def read(sh, k_first, n):
    """n frames of a shot from its frame k_first, upright, 1080 x 1920, full range rgb"""
    kk = sh['k0'] + k_first
    if sh.get('range') == 'rgb': vf = 'scale=%d:%d:flags=lanczos' % (W, H)
    else: vf = 'scale=%d:%d:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=pc' % (W, H)
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.5f' % max(0.0, (kk - 0.5) / sh['fps']), '-i', sh['path'], '-frames:v', str(n), '-vf', vf,
           '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    got = 0
    while got < n:
        b = pr.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        got += 1
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pr.stdout.close(); pr.wait()
    assert got == n, '%s: read %d of %d frames' % (sh['id'], got, n)

def view(im, z, cx, top):
    w, h = W / z, H / z
    x0 = float(np.clip(cx - w / 2.0, 0, W - w)); y0 = float(np.clip((H - h) / 2.0 if top is None else top, 0, H - h))
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

_gr = {}
def top_ramp(a, y1=860.0):   # darker at the top, where the type sits
    key = (a, y1)
    if key not in _gr:
        u = np.clip(np.arange(H, dtype=np.float32) / y1, 0, 1); _gr[key] = (1 - a * (1 - u * u * (3 - 2 * u)))[:, None, None]
    return _gr[key]

def grade(im, sh):
    bw, sat, warm, grad, con = sh.get('bw'), sh.get('sat', 1.0), sh.get('warm', 0.0), sh.get('grad', 0.0), sh.get('con', 0.0)
    if not (bw or sat != 1.0 or warm or grad or con): return im
    f = im.astype(np.float32) / 255.0
    y = (f @ np.float32([0.2126, 0.7152, 0.0722]))[:, :, None]
    if bw: f = np.repeat(y, 3, 2)
    elif sat != 1.0: f = y + (f - y) * sat
    if warm: f = f * np.float32([1 + warm, 1.0, 1 - warm])
    if con: f = np.clip(f, 0, 1); f = f + con * (f * f * (3 - 2 * f) - f)          # a little more contrast, ends held
    if grad: f = f * top_ramp(grad)
    return np.clip(f * 255.0 + 0.5, 0, 255).astype(np.uint8)

def prep(sh, im, kl):
    """a source frame of a shot -> the picture under the type"""
    z = sh.get('zoom', 1.0)
    if z != 1.0 or sh.get('cx') is not None or sh.get('top') is not None: im = view(im, z, sh.get('cx', W / 2.0), sh.get('top'))
    return grade(im, sh)

def push(im, sh, kh):        # the held picture moves in slowly
    u = (kh + 1) / float(sh['hold']); z = 1 + sh.get('push', 0.03) * smooth(u); c = sh.get('push_c', [540.0, 960.0])
    M = np.float32([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def compose(kf, bg, G):
    fr = bg.copy(); t = kf / float(FPS)
    for ln in G: ln.draw(fr, t)
    return fr

def shot_of(kf):
    for sh in SHOTS:
        if sh['start'] <= kf < sh['start'] + sh['len']: return sh
    return SHOTS[-1]

def picture(kf):             # one frame of the reel, without the type (for stills)
    sh = shot_of(kf); kl = kf - sh['start']
    if kl < sh['n']: return prep(sh, next(read(sh, kl, 1)), kl)
    return push(prep(sh, next(read(sh, sh['n'] - 1, 1)), sh['n'] - 1), sh, kl - sh['n'])

def guides(im):
    g = im.copy()
    cv2.rectangle(g, (0, 285), (1079, 1635), (0, 255, 255), 2)          # centre 4:5
    cv2.rectangle(g, (60, 220), (960, 1500), (255, 0, 255), 1)          # clear of the app's buttons
    return g

G = [Line(*a) for a in SPEC['lines']]
if MODE == 'plan':
    print('%d frames, %.3f s' % (N, N / float(FPS)))
    for sh in SHOTS:
        print('  %-3s %6.3f to %6.3f s  %3d frames%s  source frames %d to %d (%.2f to %.2f s)  %s' % (
            sh['id'], sh['start'] / FPS, (sh['start'] + sh['len']) / FPS, sh['n'], (' + %d held' % sh['hold']) if sh.get('hold') else '',
            sh['k0'], sh['k0'] + sh['n'] - 1, sh['k0'] / sh['fps'], (sh['k0'] + sh['n'] - 1) / sh['fps'], os.path.basename(sh['path'])))
    for ln in G:
        print('  %-42s in %s  out %s  box %s' % (ln.text, 'start' if ln.tin is None else '%.2f' % ln.tin, 'end' if ln.tout is None else '%.2f' % (ln.tout + OUT), ln.box))
elif MODE == 'stills':
    out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    ts = [float(x) for x in sys.argv[4:]]
    if not ts:
        for sh in SHOTS:
            a, b = sh['start'] / FPS, (sh['start'] + sh['len'] - 1) / FPS
            ts += [a, (a + b) / 2.0, b] if sh['len'] > 20 else [a, b]
        ts += [ln.tin + 0.4 for ln in G if ln.tin is not None]
        ts = sorted(set(round(t, 3) for t in ts))
    cells = []
    for t in ts:
        kf = min(int(round(t * FPS)), N - 1)
        fr = compose(kf, picture(kf), G)
        cv2.imwrite(os.path.join(out, 'st_%05.2f.jpg' % t), cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
        sm = cv2.resize(cv2.cvtColor(guides(fr), cv2.COLOR_RGB2BGR), (270, 480), interpolation=cv2.INTER_AREA)
        cv2.putText(sm, '%.2f %s' % (t, shot_of(kf)['id']), (6, 472), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
        cv2.putText(sm, '%.2f %s' % (t, shot_of(kf)['id']), (6, 472), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        cells.append(sm)
    per = 8; rows = []
    for i in range(0, len(cells), per):
        r = cells[i:i + per]
        while len(r) < per: r.append(np.zeros_like(cells[0]))
        rows.append(np.hstack(r))
    cv2.imwrite(os.path.join(out, 'sheet.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(out, len(cells), 'stills')
elif MODE == 'render':
    out = sys.argv[3]
    enc = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
           '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '%.4f' % (N / float(FPS)),
           '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
           '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', '-map_metadata', '-1', '-map_chapters', '-1', out]
    pe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    kf = 0
    for sh in SHOTS:
        last = None
        for kl, im in enumerate(read(sh, 0, sh['n'])):
            last = prep(sh, im, kl)
            pe.stdin.write(compose(kf, last, G).tobytes()); kf += 1
        for kh in range(sh.get('hold', 0)):
            pe.stdin.write(compose(kf, push(last, sh, kh), G).tobytes()); kf += 1
    assert kf == N, 'wrote %d of %d frames' % (kf, N)
    pe.stdin.close(); pe.wait(); print('wrote', out, N, 'frames')
