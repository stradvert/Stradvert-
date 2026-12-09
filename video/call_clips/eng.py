# eng.py : a spec-driven edit of call clips in three shapes (square, vertical, wide).
# The cut is a list of pieces of the call (sound first). The picture follows the sound, the framing follows his face,
# b-roll and graphics hang off words, and hook variants are different orders of the same pieces.
import os, sys, json, subprocess, math, re, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import al

C = al.C
SRC = os.environ.get('CALLS_SRC') or C + '/dl/call.mp4'       # the recording
CACHE = al.CACHE
FONTS = C + '/fonts'
LOGO = C + '/assets/logo.png'
FPS = 30
SIZES = {'sq': (1080, 1080), 'v': (1080, 1920), 'w': (1920, 1080)}
YEL = (252, 239, 0)
WHITE = (255, 255, 255)
F = {'m5': FONTS + '/montserrat-latin-500-normal.ttf', 'm6': FONTS + '/montserrat-latin-600-normal.ttf',
     'm7': FONTS + '/montserrat-latin-700-normal.ttf', 'm8': FONTS + '/montserrat-latin-800-normal.ttf',
     'si': FONTS + '/instrument-italic.ttf', 's': FONTS + '/instrument.ttf'}

# ---- the camera set-ups in the recording: where to frame him in each shape -------------------------------------
# rng: seconds of the recording the set-up covers. win: height of the window in source rows. off: window centre
# minus face centre (source px). grade: per set-up fix. punch: the zoom on every second piece.
# One default set-up for the whole file. A spec carries the real ones as spec['setups'] (see setups.example.py).
SETUPS = {
    'A': dict(rng=(0, 1e9), win={'sq': 900, 'v': 1080, 'w': 1000}, off={'sq': (0, 20), 'v': (0, 80), 'w': (200, 80)},
              grade=dict(black=6, white=250, gamma=1.0, sat=1.04, temp=0)),
}


def use_setups(spec):
    global SETUPS
    if spec.get('setups'): SETUPS = spec['setups']


def setup_of(t):
    for k, s in SETUPS.items():
        if s['rng'][0] <= t < s['rng'][1]: return k
    return list(SETUPS)[-1]


# ---- small helpers ---------------------------------------------------------------------------------------------
def ease(p): p = min(1.0, max(0.0, p)); return p * p * (3 - 2 * p)
def eout(p): p = min(1.0, max(0.0, p)); return 1 - (1 - p) ** 3
def spring(p, k=1.55):
    p = min(1.0, max(0.0, p)); q = p - 1
    return 1 + (k + 1) * q ** 3 + k * q ** 2
def fade(t, t0, t1, din=0.22, dout=0.18):
    if t < t0 or t > t1: return 0.0
    return min(1.0, (t - t0) / max(1e-6, din), (t1 - t) / max(1e-6, dout))


_fc = {}
def font(name, size):
    k = (name, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(F[name], int(size))
    return _fc[k]


_sc = {}
def tsprite(s, size, fnt='m8', fill=WHITE, sh=150, blur=7, off=3, track=0):
    """Text as an RGBA array with a soft shadow. Returns (array, baseline offset from top)."""
    k = (s, int(size), fnt, fill, sh, blur, off, track)
    if k in _sc: return _sc[k]
    f = font(fnt, size)
    asc, desc = f.getmetrics()
    if track:
        w = int(sum(f.getlength(ch) + track for ch in s)) + 2
    else:
        w = int(f.getlength(s)) + 2
    pad = blur * 2 + abs(off) + 4
    Wd, Hd = w + pad * 2, asc + desc + pad * 2
    def draw(dr, xy, col):
        if track:
            x = xy[0]
            for ch in s:
                dr.text((x, xy[1]), ch, font=f, fill=col); x += f.getlength(ch) + track
        else:
            dr.text(xy, s, font=f, fill=col)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    if sh:
        shd = Image.new('L', (Wd, Hd), 0); draw(ImageDraw.Draw(shd), (pad, pad + off), sh)
        shd = shd.filter(ImageFilter.GaussianBlur(blur))
        im.putalpha(shd)
    top = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); draw(ImageDraw.Draw(top), (pad, pad), fill + (255,))
    im = Image.alpha_composite(im, top)
    arr = np.array(im)
    _sc[k] = (arr, pad, w, asc)
    return _sc[k]


def paste(fr, rgba, x, y, a=1.0):
    """Alpha-composite an RGBA array with its top-left at (x, y)."""
    x = int(round(x)); y = int(round(y)); h, w = rgba.shape[:2]; H, W = fr.shape[:2]
    x0 = max(0, x); y0 = max(0, y); x1 = min(W, x + w); y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    al_ = src[:, :, 3:4].astype(np.float32) * (a / 255.0)
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = (reg * (1 - al_) + src[:, :, :3].astype(np.float32) * al_ + 0.5).astype(np.uint8)


def text(fr, s, x, y, size, fnt='m8', fill=WHITE, a=1.0, anchor='l', sh=150, track=0, blur=7):
    """Draw text with its left/centre/right at x and its top (cap line area) at y."""
    arr, pad, w, asc = tsprite(s, size, fnt, fill, sh, blur, 3, track)
    if anchor == 'c': x = x - w / 2
    elif anchor == 'r': x = x - w
    paste(fr, arr, x - pad, y - pad, a)
    return w


def twidth(s, size, fnt='m8', track=0):
    f = font(fnt, size)
    return (sum(f.getlength(ch) + track for ch in s) if track else f.getlength(s))


_mc = {}
def rmask(w, h, r):
    k = (w, h, r)
    if k not in _mc:
        s = 3
        im = Image.new('L', (w * s, h * s), 0)
        ImageDraw.Draw(im).rounded_rectangle([0, 0, w * s - 1, h * s - 1], r * s, fill=255)
        m = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255.0
        im2 = Image.new('L', (w * s, h * s), 0)
        ImageDraw.Draw(im2).rounded_rectangle([s, s, w * s - 1 - s, h * s - 1 - s], r * s - s, outline=255, width=int(s * 1.6))
        e = np.asarray(im2.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255.0
        _mc[k] = (m, e)
    return _mc[k]


def glass(fr, x0, y0, x1, y1, r=30, dim=0.46, a=1.0, tint=(12, 14, 18), edge=0.26, blur=2.6):
    """Frosted glass: the picture behind is blurred and dimmed, rounded corners, a hairline of light at the edge."""
    H, W = fr.shape[:2]
    x0 = int(round(x0)); y0 = int(round(y0)); x1 = int(round(x1)); y1 = int(round(y1))
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx1 - cx0 < 8 or cy1 - cy0 < 8 or a <= 0: return
    reg = fr[cy0:cy1, cx0:cx1]
    h, w = reg.shape[:2]
    sm = cv2.resize(reg, (max(2, w // 10), max(2, h // 10)), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), blur)
    bl = cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    bl = bl * (1 - dim) + np.array(tint, np.float32) * dim
    m, e = rmask(x1 - x0, y1 - y0, r)
    m = m[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0, None] * a
    e = e[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0, None] * (a * edge)
    out = reg.astype(np.float32) * (1 - m) + bl * m
    out = out * (1 - e) + 255.0 * e
    fr[cy0:cy1, cx0:cx1] = (out + 0.5).astype(np.uint8)


def card(fr, img, x0, y0, w, h, r=26, a=1.0, shadow=0.45, edge=0.22):
    """A picture as a rounded card with a soft shadow. img is RGB, any size (it is fitted to cover w x h)."""
    H, W = fr.shape[:2]
    x0 = int(round(x0)); y0 = int(round(y0)); w = int(round(w)); h = int(round(h))
    if w < 8 or h < 8 or a <= 0: return
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    rs = cv2.resize(img, (max(w, int(iw * s + 0.5)), max(h, int(ih * s + 0.5))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    oy = (rs.shape[0] - h) // 2; ox = (rs.shape[1] - w) // 2
    rs = rs[oy:oy + h, ox:ox + w]
    if shadow:
        pad = 40
        k = ('sh', w, h, r)
        if k not in _mc:
            im = Image.new('L', (w + pad * 2, h + pad * 2), 0)
            ImageDraw.Draw(im).rounded_rectangle([pad, pad + 10, pad + w, pad + h + 10], r, fill=255)
            _mc[k] = np.asarray(im.filter(ImageFilter.GaussianBlur(16))).astype(np.float32) / 255.0
        sm = _mc[k]
        sx0, sy0 = x0 - pad, y0 - pad
        a0x, a0y, a1x, a1y = max(0, sx0), max(0, sy0), min(W, sx0 + sm.shape[1]), min(H, sy0 + sm.shape[0])
        if a1x > a0x and a1y > a0y:
            mm = sm[a0y - sy0:a1y - sy0, a0x - sx0:a1x - sx0, None] * (shadow * a)
            fr[a0y:a1y, a0x:a1x] = (fr[a0y:a1y, a0x:a1x].astype(np.float32) * (1 - mm)).astype(np.uint8)
    m, e = rmask(w, h, r)
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if cx1 <= cx0 or cy1 <= cy0: return
    mm = m[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0, None] * a
    ee = e[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0, None] * (a * edge)
    reg = fr[cy0:cy1, cx0:cx1].astype(np.float32)
    out = reg * (1 - mm) + rs[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0].astype(np.float32) * mm
    out = out * (1 - ee) + 255.0 * ee
    fr[cy0:cy1, cx0:cx1] = (out + 0.5).astype(np.uint8)


# ---- reading pictures ------------------------------------------------------------------------------------------
_vi = {}
def vinfo(path):
    if path in _vi: return _vi[path]
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate:stream_side_data=rotation:format=duration', '-of', 'json', path],
                       capture_output=True, text=True)
    j = json.loads(r.stdout); s = j['streams'][0]
    w, h = s['width'], s['height']
    rot = 0
    for sd in s.get('side_data_list', []):
        if 'rotation' in sd: rot = int(sd['rotation'])
    if abs(rot) in (90, 270): w, h = h, w
    n, d = s['r_frame_rate'].split('/')
    _vi[path] = dict(w=w, h=h, dur=float(j['format']['duration']), fps=float(n) / float(d))
    return _vi[path]


class Reader:
    """Frames of a file from t0 on, at 30 a second (or slowed), as RGB arrays of (w, h)."""
    def __init__(self, path, t0, size=None, speed=1.0):
        vi = vinfo(path)
        self.w, self.h = size or (vi['w'], vi['h'])
        vf = []
        if speed != 1.0: vf.append(f'setpts=PTS/{speed}')
        vf += [f'fps={FPS}', f'scale={self.w}:{self.h}:flags=bicubic:in_color_matrix=bt709:in_range=tv:out_range=pc', 'format=rgb24']
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{max(0, t0):.4f}', '-i', path, '-an', '-sn', '-vf', ','.join(vf),
               '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10 ** 8)
        self.n = 0; self.last = None
    def read(self):
        b = self.p.stdout.read(self.w * self.h * 3)
        if len(b) == self.w * self.h * 3:
            self.last = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3)
        self.n += 1
        return self.last
    def close(self):
        try: self.p.stdout.close(); self.p.kill(); self.p.wait()
        except Exception: pass


def view(img, cx, cy, hw, W, H):
    """A window of img centred on (cx, cy), hw source rows high, as a W x H picture."""
    s = H / hw
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC if s >= 0.8 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)


# ---- his face through each piece (for the framing) -------------------------------------------------------------
_det = {}
def faces_in(path, t0, t1, fps=6, expect=None):
    """Largest face per sampled frame: [(t, cx, cy, h)] in display px of the file."""
    key = hashlib.md5(f'{path}|{t0:.2f}|{t1:.2f}|{fps}|{expect}'.encode()).hexdigest()[:16]
    cp = f'{CACHE}/fc_{key}.json'
    if os.path.exists(cp): return json.load(open(cp))
    vi = vinfo(path); sc = 640.0 / max(vi['w'], vi['h'])
    w = int(vi['w'] * sc) // 2 * 2; h = int(vi['h'] * sc) // 2 * 2
    if 'd' not in _det:
        _det['d'] = cv2.FaceDetectorYN.create(C + '/models/yunet.onnx', '', (w, h), 0.55, 0.3, 50)
    d = _det['d']; d.setInputSize((w, h))
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{max(0, t0):.3f}', '-t', f'{t1 - t0:.3f}', '-i', path, '-an', '-vf',
           f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10 ** 8)
    out = []; i = 0; prev = None
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        im = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        _, fs = d.detect(im)
        best = None
        if fs is not None:
            cands = []
            for f in fs:
                x, y, fw, fh = f[:4]; cx, cy = (x + fw / 2) / sc, (y + fh / 2) / sc
                ref = prev or expect
                dist = math.hypot(cx - ref[0], cy - ref[1]) if ref else 0
                cands.append((fh / sc - 0.6 * dist if ref else fh / sc, cx, cy, fh / sc))
            cands.sort(reverse=True); best = cands[0]
        if best:
            out.append((round(t0 + i / fps, 3), round(float(best[1]), 1), round(float(best[2]), 1), round(float(best[3]), 1))); prev = (float(best[1]), float(best[2]))
        i += 1
    p.wait()
    json.dump(out, open(cp, 'w'))
    return out


def face_path(path, t0, t1, expect=None, sigma=0.9):
    """Smoothed face centre as a function of time, and the median face height."""
    fs = faces_in(path, t0 - 0.5, t1 + 0.5, expect=expect)
    if len(fs) < 2:
        e = expect or (vinfo(path)['w'] / 2, vinfo(path)['h'] * 0.4)
        return (lambda t: e), 200.0, 0
    tt = np.array([f[0] for f in fs]); xs = np.array([f[1] for f in fs]); ys = np.array([f[2] for f in fs])
    hs = np.array([f[3] for f in fs])
    g = np.arange(t0 - 0.5, t1 + 0.5, 1 / 6.0)
    gx = np.interp(g, tt, xs); gy = np.interp(g, tt, ys)
    k = int(sigma * 6 * 3) | 1
    ker = np.exp(-0.5 * ((np.arange(k) - k // 2) / (sigma * 6)) ** 2); ker /= ker.sum()
    def sm(v):
        vp = np.concatenate([np.full(k // 2, v[0]), v, np.full(k // 2, v[-1])])
        return np.convolve(vp, ker, mode='valid')
    gx = sm(gx); gy = sm(gy)
    return (lambda t: (float(np.interp(t, g, gx)), float(np.interp(t, g, gy)))), float(np.median(hs)), len(fs)


# ---- the look ---------------------------------------------------------------------------------------------------
_lk = {}
def lut3(black=0, white=255, gamma=1.0, temp=0, scurve=0.10):
    k = (black, white, gamma, temp, scurve)
    if k in _lk: return _lk[k]
    x = np.arange(256, dtype=np.float32)
    v = np.clip((x - black) / max(1, white - black), 0, 1) ** gamma
    v = v + scurve * (v - 0.5) * (1 - np.abs(2 * v - 1)) * 2 * 0.5 + scurve * 0.5 * np.sin((v - 0.5) * math.pi) * 0.0
    v = np.clip(v + scurve * np.sin(2 * math.pi * (v - 0.5) / 2) * 0.12, 0, 1)
    ch = []
    for i, tsh in enumerate((temp, 0, -temp)):
        c = np.clip(v * 255 + tsh * (v * (1 - v) * 4), 0, 255)
        ch.append(c.astype(np.uint8))
    _lk[k] = np.stack(ch, axis=-1).reshape(256, 1, 3)
    return _lk[k]


_vg = {}
def look(img, g, grain_seed=0, vig=0.16, grain=0.07):
    """Per-source fix, then the shared finish: a little contrast, a soft vignette, fine grain."""
    H, W = img.shape[:2]
    out = cv2.LUT(img, lut3(g.get('black', 0), g.get('white', 255), g.get('gamma', 1.0), g.get('temp', 0), g.get('scurve', 0.10)))
    sat = g.get('sat', 1.0)
    if abs(sat - 1) > 0.005:
        gray = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY); gray3 = cv2.merge([gray, gray, gray])
        out = cv2.addWeighted(out, sat, gray3, 1 - sat, 0)
    if g.get('bw'):
        gray = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY); out = cv2.merge([gray, gray, gray])
    k = (W, H, vig)
    if k not in _vg:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        m = np.clip(1 - vig * r ** 2.4 * 2.2, 0, 1)
        _vg[k] = cv2.merge([(m * 255).astype(np.uint8)] * 3)
        rs = np.random.RandomState(7)
        _vg[('n', W, H)] = [cv2.merge([np.clip(rs.normal(128, 26, (H, W)), 0, 255).astype(np.uint8)] * 3) for _ in range(4)]
    out = cv2.multiply(out, _vg[k], scale=1 / 255.0)
    if grain:
        n = _vg[('n', W, H)][grain_seed % 4]
        if (grain_seed // 4) % 2: n = n[:, ::-1]
        out = cv2.addWeighted(out, 1.0, np.ascontiguousarray(n), grain, -128 * grain)
    return out


# ---- the plan: pieces, their words, where things sit in output time ---------------------------------------------
def clean(d):
    return d.strip().lower().strip('.,?!:;"\'()')


def make_plan(spec, hook, log=None):
    use_setups(spec)
    hk = spec['hooks'][hook]
    pcs = []
    for sid in hk['order']:
        sg = dict(spec['segs'][sid]); sg['id'] = sid
        toks = al.align(sg['t0'], sg['t1'], sg['text'])
        a, b, la, lb, pk = al.edges(toks[0]['s'], toks[-1]['e'], lead=sg.get('lead', 0.22), tail=sg.get('tail', 0.45),
                                    force=(sg.get('fa'), sg.get('fb')))
        sg.update(a=a, b=b, la=la, lb=lb, pk=pk, toks=[dict(t) for t in toks], who=sg.get('who', 'r'))
        if sid in hk.get('gap', {}): sg['gap'] = hk['gap'][sid]
        pcs.append(sg)
    t = hk.get('lead_in', 0.0)
    for i, p in enumerate(pcs):
        p['o0'] = t; p['o1'] = t + (p['b'] - p['a'])
        for tk in p['toks']:
            tk['os'] = p['o0'] + tk['s'] - p['a']; tk['oe'] = p['o0'] + tk['e'] - p['a']
        t = p['o1'] + p.get('gap', spec.get('gap', 0.06))
    body_end = pcs[-1]['o1']
    end_len = spec.get('end_len', 1.7)
    hold = hk.get('hold', spec.get('hold', 0.35))
    total = body_end + hold + end_len
    for i, p in enumerate(pcs):
        p['pic_end'] = pcs[i + 1]['o0'] if i + 1 < len(pcs) else body_end + hold
        p['setup'] = setup_of(p['a'])
    plan = dict(pieces=pcs, total=total, body_end=body_end, end_t0=body_end + hold, hook=hook, hk=hk, spec=spec)
    # things that hang off words
    def when(it):
        ps = [p for p in pcs if p['id'] == it['seg']]
        if not ps: return None
        p = ps[it.get('occ', 0)] if len(ps) > it.get('occ', 0) else ps[0]
        shown = p['toks']
        def find(key, start=0, shown=shown):
            if isinstance(key, int): return key
            occ = 1
            if '#' in key: key, occ = key.split('#'); occ = int(occ)
            for i in range(start, len(shown)):
                d = shown[i]['disp'] or ' '.join(shown[i]['sp'])
                if clean(d).startswith(clean(key)):
                    occ -= 1
                    if occ == 0: return i
            raise KeyError(f"word {key!r} not in piece {it['seg']}")
        def other(sid):
            q = [x for x in pcs if x['id'] == sid]
            return q[0] if q else None
        w = it.get('w')
        if w is None: t0, t1 = p['o0'], p['pic_end']
        else:
            i0 = find(w[0]); t0 = shown[i0]['os'] - it.get('lead', 0.06)
            if isinstance(w[1], float): t1 = t0 + w[1]
            else:
                i1 = find(w[1], i0); t1 = shown[i1]['oe'] + it.get('trail', 0.12)
        if it.get('until'):                      # the item runs on into a later piece: until=(piece id, word or None)
            q = other(it['until'][0])
            if q is not None:
                t1 = q['pic_end'] if it['until'][1] is None else q['toks'][find(it['until'][1], 0, q['toks'])]['oe'] + it.get('trail', 0.12)
        t1 += it.get('over', 0.0)                # stay up a little longer: a card that ends the video holds under the end card as it arrives
        marks = []
        for mk in it.get('marks', []):
            if mk is None: marks.append(None); continue
            if isinstance(mk, float): marks.append(mk); continue
            try:
                if isinstance(mk, tuple):
                    q = other(mk[0]); marks.append(q['toks'][find(mk[1], 0, q['toks'])]['os'] - t0 if q is not None else None)
                else: marks.append(shown[find(mk)]['os'] - t0)
            except KeyError: marks.append(None)
        return t0, t1, marks, p
    for name in ('broll', 'gfx'):
        lst = []
        for it in spec.get(name, []) + hk.get(name, []):
            if it.get('hooks') and hook not in it['hooks']: continue
            if it.get('at') is not None:
                t0, t1 = it['at']; t0 = t0 if t0 >= 0 else total + t0; t1 = t1 if t1 > 0 else total + t1
                j = dict(it); j.update(o0=t0, o1=t1, m=[]); lst.append(j); continue
            r = when(it)
            if r is None: continue
            if it.get('shots'):
                n = len(it['shots']); d = (r[1] - r[0]) / n
                for k, sh in enumerate(it['shots']):
                    j = dict(it); j.pop('shots'); j.update(sh if isinstance(sh, dict) else dict(clip=sh))
                    j.update(o0=r[0] + k * d, o1=r[0] + (k + 1) * d, m=[], piece=r[3]['id']); lst.append(j)
                continue
            j = dict(it); j.update(o0=r[0], o1=r[1], m=r[2], piece=r[3]['id']); lst.append(j)
        plan[name] = lst
    if log:
        log(f"== {spec['name']} hook {hook}: {total:.2f}s ({len(pcs)} pieces)")
        for p in pcs:
            lo = min(tk['conf'] for tk in p['toks'])
            log(f"  {p['id']:6s} {p['who']} src {p['a']:8.2f}-{p['b']:8.2f} out {p['o0']:6.2f}-{p['o1']:6.2f} set-up {p['setup']} "
                f"edge levels {p['la']:.0f}/{p['lb']:.0f} dB (peak {p['pk']:.0f}) lowest word conf {lo}")
        for name in ('broll', 'gfx'):
            for it in plan[name]:
                log(f"  {name} {it.get('clip', it.get('name', it.get('fn').__name__ if it.get('fn') else '?'))} {it['o0']:.2f}-{it['o1']:.2f} ({it['o1'] - it['o0']:.2f}s)")
    return plan


def build_audio(plan, out_wav, log=print):
    pcs = [dict(id=p['id'], a=p['a'], b=p['b'], who=p['who'], gap=(p['pic_end'] - p['o1']), gain=p.get('gain', 0.0)) for p in plan['pieces']]
    spec = plan['spec']
    li = plan['hk'].get('lead_in', 0.0)
    tl, total = al.build(pcs, out_wav, tail=plan['total'] - plan['body_end'] + 0.2, denoise=spec.get('denoise', 0.5),
                         tone_range=spec.get('tone_range'), log=log)
    if li > 0:
        import soundfile as sf
        x, sr = sf.read(out_wav, dtype='float32'); x = np.concatenate([np.zeros(int(li * sr), np.float32), x])
        sf.write(out_wav, x, sr, subtype='PCM_24')
    return total


# ---- captions ---------------------------------------------------------------------------------------------------
CAP = {'sq': dict(size=60, y=838, maxc=24, maxw=5, lh=74, wmax=900),
       'v': dict(size=80, y=1250, maxc=16, maxw=3, lh=96, wmax=900),
       'w': dict(size=58, y=900, maxc=34, maxw=7, lh=72, wmax=1500)}


def phrases(p, fmt, spec):
    c = dict(CAP[fmt]); c.update(spec.get('cap', {}).get(fmt, {}))
    out = []; cur = []
    def flush():
        if cur: out.append(list(cur)); cur.clear()
    for tk in p['toks']:
        if tk['disp'] is None:
            if cur and tk['oe'] - tk['os'] > 0.5: flush()
            continue
        if cur:
            last = cur[-1]; txt = ' '.join(x['disp'] for x in cur)
            if (tk.get('brk') or len(txt) + 1 + len(tk['disp']) > c['maxc'] or len(cur) >= c['maxw'] or tk['os'] - last['oe'] > 0.5
                    or last['disp'][-1] in '.?!' or (last['disp'][-1] == ',' and len(cur) >= 2 and len(txt) > c['maxc'] * 0.5)):
                flush()
        cur.append(tk)
    flush()
    res = []
    for i, ph in enumerate(out):
        t0 = ph[0]['os'] - 0.05
        if i + 1 < len(out) and out[i + 1][0]['os'] - ph[-1]['oe'] < 0.9: t1 = out[i + 1][0]['os'] - 0.05
        else: t1 = ph[-1]['oe'] + 0.32
        t1 = min(t1, p['pic_end'] - 0.02)
        res.append(dict(t0=t0, t1=t1, toks=ph))
    return res, c


def draw_caption(fr, ph, c, t, fmt, yoff=0):
    W = fr.shape[1]
    words = [tk['disp'].rstrip(',.;:') if tk['disp'][-1] in ',.;:' else tk['disp'] for tk in ph['toks']]
    size = c['size']; sp = size * 0.27
    ws = [twidth(w, size) for w in words]
    tot = sum(ws) + sp * (len(ws) - 1)
    lim = c['wmax'] if fmt != 'v' else 700
    if tot <= lim or len(words) < 2: lines = [list(range(len(words)))]
    else:
        best = None
        for k in range(1, len(words)):
            a_ = sum(ws[:k]) + sp * (k - 1); b_ = sum(ws[k:]) + sp * (len(ws) - k - 1)
            sc = abs(a_ - b_) + (0 if a_ >= b_ * 0.7 else 40)
            if best is None or sc < best[0]: best = (sc, k)
        lines = [list(range(best[1])), list(range(best[1], len(words)))]
    a = 1.0 if ph['t0'] < 0.3 else min(1.0, (t - ph['t0']) / 0.07 + 0.25)
    pop = 1.0
    y = c['y'] + yoff - (len(lines) - 1) * c['lh'] / 2
    act = -1
    for i, tk in enumerate(ph['toks']):
        if t >= tk['os'] - 0.03: act = i
    for ln in lines:
        lw = sum(ws[i] for i in ln) + sp * (len(ln) - 1); x = (W - lw) / 2
        for i in ln:
            text(fr, words[i], x, y, size, 'm8', YEL if i == act else WHITE, a, sh=190, blur=8)
            x += ws[i] + sp
        y += c['lh']


# ---- the other speaker's line, as a message on glass -------------------------------------------------------------
BUB = {'sq': dict(size=44, y=760, w=880, lh=58), 'v': dict(size=52, y=1150, w=900, lh=68), 'w': dict(size=42, y=820, w=1100, lh=56)}


def draw_bubble(fr, p, t, fmt, label, spec):
    c = dict(BUB[fmt]); c.update(spec.get('bub', {}).get(fmt, {}))
    W = fr.shape[1]
    toks = [tk for tk in p['toks'] if tk['disp']]
    size = c['size']; sp = size * 0.26
    lines = [[]]; cw = 0; inner = c['w'] - 88
    for i, tk in enumerate(toks):
        w = twidth(tk['disp'], size, 'm6'); add = w + (sp if lines[-1] else 0)
        if lines[-1] and cw + add > inner: lines.append([]); cw = 0; add = w
        lines[-1].append((i, w)); cw += add
    bw = min(c['w'], max(sum(w for _, w in ln) + sp * (len(ln) - 1) for ln in lines) + 88)
    bw = max(bw, twidth(label, 22, 'm7', 3) + 120)
    bh = 44 + 34 + len(lines) * c['lh'] + 26
    a = fade(t, p['o0'] - (0.6 if p['o0'] < 0.05 else 0.12), p['pic_end'] - 0.02, 0.2, 0.14)
    if a <= 0: return
    s = 0.94 + 0.06 * spring(min(1, (t - p['o0'] + 0.12) / 0.4))
    x0 = (W - bw * s) / 2; y0 = c['y'] - bh * s / 2 + (1 - a) * 14
    glass(fr, x0, y0, x0 + bw * s, y0 + bh * s, r=34, dim=0.52, a=a)
    lx = x0 + 44 * s; ly = y0 + 30 * s
    cv2.circle(fr, (int(lx + 7), int(ly + 12)), 6, YEL, -1, cv2.LINE_AA) if a > 0.6 else None
    text(fr, label, lx + 24, ly, 22, 'm7', (235, 235, 235), a, sh=0, track=3)
    y = ly + 44
    for ln in lines:
        x = lx
        for i, w in ln:
            tk = toks[i]
            on = t >= tk['os'] - 0.05
            text(fr, tk['disp'], x, y, size, 'm6', WHITE, a * (1.0 if on else 0.32), sh=0)
            x += w + sp
        y += c['lh']


# ---- the hook headline: a statement, a bracket line under it, on glass ----------------------------------------------
HEAD = {'sq': dict(size=52, size2=33, y=48, w=940, lh=62), 'v': dict(size=62, size2=38, y=296, w=940, lh=74), 'w': dict(size=54, size2=34, y=64, w=1200, lh=66)}


def draw_head(fr, hk, t, fmt, spec):
    if not hk.get('head'): return
    c = dict(HEAD[fmt]); c.update(spec.get('headc', {}).get(fmt, {})); c.update(hk.get('headc', {}).get(fmt, {}))
    t0, t1 = hk.get('head_t', (0.0, 4.2))
    a = fade(t, t0, t1, 0.01 if t0 == 0 else 0.25, 0.3)
    if t0 == 0 and t < 0.05: a = 1.0                      # the first frame is the cover: the headline is on it
    if a <= 0: return
    W = fr.shape[1]
    hd = hk['head']; hd = hd.get(fmt, hd.get('sq')) if isinstance(hd, dict) else hd   # head may differ by shape: {'sq': (..), 'v': (..)}
    l1, l2 = hd; chip = hk.get('chip', spec.get('chip', 'FROM A SALES CALL'))
    size = c['size']; sp = size * 0.26; inner = c['w'] - 96
    words = []
    for w in l1.split():
        brk = w.startswith('|'); w = w.lstrip('|')            # '|word' starts a new line by hand
        acc = w.startswith('*'); w = w.strip('*')
        fnt = 'si' if acc else 'm8'; sz = size * 1.2 if acc else size
        words.append((w, fnt, sz, twidth(w, sz, fnt), acc, brk))
    lines = [[]]; cw = 0
    for wd in words:
        add = wd[3] + (sp if lines[-1] else 0)
        if lines[-1] and (cw + add > inner or wd[5]): lines.append([]); cw = 0; add = wd[3]
        lines[-1].append(wd[:5]); cw += add
    lw = [sum(w[3] for w in ln) + sp * (len(ln) - 1) for ln in lines]
    w2 = twidth(l2, c['size2'], 'm6') if l2 else 0
    bw = min(c['w'], max(max(lw), w2, twidth(chip, 20, 'm7', 4) + 30) + 96)
    bh = 34 + (34 if chip else 0) + len(lines) * c['lh'] + (c['size2'] + 26 if l2 else 0) + 30
    k = spring(min(1, (t - t0) / 0.5)) if t0 > 0 else 1.0
    s = 0.95 + 0.05 * k
    x0 = (W - bw) / 2; y0 = c['y'] + (1 - a) * -10
    al_ = hk.get('head_align', 'c')
    glass(fr, x0, y0, x0 + bw, y0 + bh, r=36, dim=0.5, a=a)
    y = y0 + 32
    if chip:
        cwid = twidth(chip, 20, 'm7', 4)
        cx = (W - cwid) / 2 + 10
        cv2.circle(fr, (int(cx - 16), int(y + 12)), 5, YEL, -1, cv2.LINE_AA) if a > 0.6 else None
        text(fr, chip, cx, y, 20, 'm7', (225, 225, 225), a, sh=0, track=4)
        y += 38
    for ln, w_ in zip(lines, lw):
        x = (W - w_) / 2
        for (wd, fnt, sz, ww, acc) in ln:
            text(fr, wd, x, y - (sz - size) * 0.62, sz, fnt, YEL if acc else WHITE, a, sh=0)
            x += ww + sp
        y += c['lh']
    if l2:
        text(fr, l2, W / 2, y + 6, c['size2'], 'm6', (228, 228, 228), a * 0.95, anchor='c', sh=0)


# ---- end card: the logo and the site, nothing else ------------------------------------------------------------------
_lg = {}
def draw_end(fr, t, plan, fmt):
    t0 = plan['end_t0']
    if t < t0 - 0.02: return
    H, W = fr.shape[:2]
    a = ease((t - t0) / 0.35)
    sm = cv2.resize(fr, (W // 16, H // 16), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 3.0)
    bl = cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.30 + np.array((8, 9, 12), np.float32) * 0.70
    fr[:] = (fr.astype(np.float32) * (1 - a) + bl * a + 0.5).astype(np.uint8)
    lw = int(min(W, H) * 0.40)
    if lw not in _lg:
        im = Image.open(LOGO).convert('RGBA').crop((86, 79, 1413, 921))
        _lg[lw] = np.array(im.resize((lw, int(im.height * lw / im.width)), Image.LANCZOS))
    lg = _lg[lw]
    k = spring(min(1, (t - t0 - 0.08) / 0.55))
    a2 = ease((t - t0 - 0.08) / 0.3)
    y = H / 2 - lg.shape[0] / 2 - 40 + (1 - k) * 26
    paste(fr, lg, (W - lw) / 2, y, a2)
    text(fr, 'stradvert.org', W / 2, y + lg.shape[0] + 34, int(lw * 0.092), 'm6', (235, 235, 235), ease((t - t0 - 0.3) / 0.3), anchor='c', sh=0, track=2)


# ---- frames -------------------------------------------------------------------------------------------------------
class Picture:
    """Makes frame n of a plan in a shape. Readers are kept open while frames are asked for in order."""
    def __init__(self, plan, fmt):
        self.plan = plan; self.fmt = fmt; self.W, self.H = SIZES[fmt]; self.spec = plan['spec']
        self.rd = {}; self.caps = {}; self.paths = {}
        for i, p in enumerate(plan['pieces']):
            su = SETUPS[p['setup']]
            ex = self.spec.get('expect', {}).get(p['setup'])
            fp, fh, nf = face_path(SRC, p['a'], p['a'] + (p['pic_end'] - p['o0']), expect=ex)
            self.paths[i] = (fp, fh, nf)
            self.caps[i] = phrases(p, fmt, self.spec)
        self.clips = self.spec.get('clips', {})

    def piece_at(self, t):
        pcs = self.plan['pieces']
        for i, p in enumerate(pcs):
            if t < p['pic_end']: return i
        return len(pcs) - 1

    def _reader(self, key, path, ts, size=None, speed=1.0):
        r = self.rd.get(key)
        want = int(round(ts * FPS))
        if r is not None and r[1] - 1 == want and r[2] is not None:
            return r[2]                                  # the same source frame again (a slowed listener shot)
        if r is None or r[1] != want:
            if r: r[0].close()
            r = [Reader(path, ts, size, speed), want, None]
        fr = r[0].read(); r[1] = want + 1; r[2] = fr; self.rd[key] = r
        return fr

    def call_frame(self, i, t):
        p = self.plan['pieces'][i]; su = SETUPS[p['setup']]
        ts = p['a'] + (t - p['o0'])
        if p.get('pshift'):                              # a listener shot: start the picture later and ease back into sync by the end of the piece
            ts += p['pshift'] * max(0.0, 1.0 - (t - p['o0']) / max(0.5, p['pic_end'] - p['o0']))
        ts = max(0.0, ts)
        img = self._reader('call', SRC, ts)
        if img is None: return np.zeros((self.H, self.W, 3), np.uint8)
        fp, fh, nf = self.paths[i]
        fx, fy = fp(ts)
        fo = self.spec.get('frame', {}).get(p['setup'], {})
        hw = fo.get('win', su['win'])[self.fmt] if isinstance(fo.get('win', su['win']), dict) else su['win'][self.fmt]
        off = fo.get('off', su['off'])[self.fmt] if isinstance(fo.get('off', su['off']), dict) else su['off'][self.fmt]
        if p.get('win', {}).get(self.fmt): hw = p['win'][self.fmt]          # a piece can set its own window
        if p.get('off', {}).get(self.fmt): off = p['off'][self.fmt]
        punch = p.get('punch', 1.0 if i % 2 == 0 else self.spec.get('punch', su.get('punch', 1.1)))
        if self.fmt == 'v': punch = 1.0 + (punch - 1.0) * 0.6
        dur = max(0.5, p['pic_end'] - p['o0'])
        push = 1.0 + 0.035 * ((t - p['o0']) / dur)
        hw = hw / (punch * push)
        ww = hw * self.W / self.H
        if ww > 1920: hw = 1920 * self.H / self.W; ww = 1920
        hw = min(hw, 1080)
        cx = min(max(fx + off[0], ww / 2), 1920 - ww / 2); cy = min(max(fy + off[1], hw / 2), 1080 - hw / 2)
        out = view(img, cx, cy, hw, self.W, self.H)
        if self.H / hw > 1.25:
            bl = cv2.GaussianBlur(out, (0, 0), 1.3); out = cv2.addWeighted(out, 1.32, bl, -0.32, 0)
        g = dict(su['grade']); g.update(self.spec.get('grade', {}).get(p['setup'], {}))
        return out, g

    def broll_frame(self, it, t):
        cl = self.clips[it['clip']]; path = cl['path']; vi = vinfo(path)
        sp_ = it.get('speed', cl.get('speed', 1.0))
        ts = it.get('t0', cl.get('t0', 0.0)) + (t - it['o0']) * 1.0
        # decode near the size needed
        f_ = it.get('focus', cl.get('focus', (0.5, 0.5)))
        if isinstance(f_, dict): f_ = f_.get(self.fmt, f_.get('all', (0.5, 0.5)))
        z_ = it.get('zoom', cl.get('zoom', (1.0, 1.05)))
        if isinstance(z_, dict): z_ = z_.get(self.fmt, z_.get('all', (1.0, 1.05)))
        base = min(vi['w'] / self.W, vi['h'] / self.H)          # source px per output px at zoom 1 (cover)
        need = 1.0 / (base / max(z_))                               # scale that makes the tightest window 1:1
        sc = min(1.0, need * 1.0)
        dw = int(vi['w'] * sc) // 2 * 2; dh = int(vi['h'] * sc) // 2 * 2
        img = self._reader(('b', id(it)), path, ts if sp_ == 1.0 else it.get('t0', cl.get('t0', 0.0)) * 1.0 / sp_ + (t - it['o0']), (dw, dh), sp_)
        if img is None: return np.zeros((self.H, self.W, 3), np.uint8), {}
        d = max(0.3, it['o1'] - it['o0']); pr = (t - it['o0']) / d
        z = z_[0] + (z_[1] - z_[0]) * pr
        hw = dh * (base * sc * self.H / dh) / z if False else (min(dw / self.W, dh / self.H) * self.H) / z
        ww = hw * self.W / self.H
        f0 = f_ if not isinstance(f_[0], (tuple, list)) else (f_[0][0] + (f_[1][0] - f_[0][0]) * pr, f_[0][1] + (f_[1][1] - f_[0][1]) * pr)
        cx = min(max(f0[0] * dw, ww / 2), dw - ww / 2); cy = min(max(f0[1] * dh, hw / 2), dh - hw / 2)
        out = view(img, cx, cy, hw, self.W, self.H)
        g = dict(cl.get('grade', {})); g.update(it.get('grade', {}))
        return out, g

    def frame(self, n):
        t = n / FPS; plan = self.plan; fmt = self.fmt
        i = self.piece_at(t); p = plan['pieces'][i]
        br = [b for b in plan['broll'] if b['o0'] <= t < b['o1']]
        if br:
            b = br[-1]
            if b.get('fn'):
                base, g = self.call_frame(i, t)
                base = look(base, g, n)
                fr = np.ascontiguousarray(base)
                b['fn'](fr, dict(t=t - b['o0'], d=b['o1'] - b['o0'], p=(t - b['o0']) / max(1e-3, b['o1'] - b['o0']), m=b['m'], T=t, n=n), self, b)
            else:
                # keep the call reader in step so it does not reopen after the b-roll
                self.call_frame(i, t) if self.spec.get('keep_call', False) else None
                base, g = self.broll_frame(b, t)
                fr = np.ascontiguousarray(look(base, g, n))
        else:
            base, g = self.call_frame(i, t)
            fr = np.ascontiguousarray(look(base, g, n))
        nocap = False
        for it in plan['gfx']:
            if it['o0'] <= t < it['o1']:
                it['fn'](fr, dict(t=t - it['o0'], d=it['o1'] - it['o0'], p=(t - it['o0']) / max(1e-3, it['o1'] - it['o0']), m=it['m'], T=t, n=n), self, it)
                nocap = nocap or it.get('nocap', False)
        if t < plan['end_t0'] + 0.1:
            if p['who'] == 'o':
                draw_bubble(fr, p, t, fmt, self.spec.get('other_label', 'ON THE CALL'), self.spec)
            elif not nocap:
                phs, c = self.caps[i]
                yoff = 0
                for ph in phs:
                    if ph['t0'] <= t < ph['t1']:
                        draw_caption(fr, ph, c, t, fmt, yoff); break
            draw_head(fr, plan['hk'], t, fmt, self.spec)
        draw_end(fr, t, plan, fmt)
        return fr

    def close(self):
        for r in self.rd.values(): r[0].close()
        self.rd = {}


def encode(pic, out_mp4, wav, crf=18, preset='medium', log=print):
    W, H = pic.W, pic.H; N = int(round(pic.plan['total'] * FPS))
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', wav, '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
           '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-color_range', 'tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart',
           '-map_metadata', '-1', '-map_chapters', '-1', '-fflags', '+bitexact', out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    import time; t0 = time.time()
    for n in range(N):
        fr = pic.frame(n)
        p.stdin.write(fr.tobytes())
        if n % 150 == 0: log(f'  frame {n}/{N}  {time.time() - t0:.0f}s')
    p.stdin.close(); p.wait(); pic.close()
    log(f'  wrote {out_mp4}  {N} frames in {time.time() - t0:.0f}s')


def sheet(pic, times, out_jpg, cols=4, tw=None):
    W, H = pic.W, pic.H
    tw = tw or (360 if pic.fmt != 'w' else 480); th = int(tw * H / W)
    ims = []
    for t in times:
        fr = pic.frame(int(round(t * FPS)))
        im = Image.fromarray(fr).resize((tw, th), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 4), f'{t:.2f}', fill=(255, 255, 0), font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15), stroke_width=2, stroke_fill=(0, 0, 0))
        ims.append(im)
    rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0))
    for k, im in enumerate(ims): sh.paste(im, ((k % cols) * tw, (k // cols) * th))
    sh.save(out_jpg, quality=88); pic.close()
    return out_jpg
