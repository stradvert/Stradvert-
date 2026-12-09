# eng.py : a spec-driven street interview reel (1080 x 1920).
# The cut is a list of pieces of the raw (sound first): his question, a stranger's answer, a look, a clip.
# The picture follows the sound. Every piece has its own window on the frame. Captions follow the words.
# A stamp (an X or a tick) lands on a word, a counter fills as the stamps land, graphics hang off words,
# and hook variants are different orders of the same pieces.
import os, sys, json, subprocess, math, re, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import al

C = al.C
CACHE = al.CACHE
FONTS = os.environ.get('REEL_FONTS') or C + '/fonts'
LOGO = C + '/assets/logo.png'
YUNET = os.environ.get('REEL_YUNET') or C + '/models/yunet.onnx'
FPS = 30
SIZES = {'v': (1080, 1920)}
YEL = (252, 239, 0)
WHITE = (255, 255, 255)
RED = (224, 58, 46)
GREEN = (38, 178, 84)
INK = (17, 17, 17)
F = {'m5': FONTS + '/montserrat-latin-500-normal.ttf', 'm6': FONTS + '/montserrat-latin-600-normal.ttf',
     'm7': FONTS + '/montserrat-latin-700-normal.ttf', 'm8': FONTS + '/montserrat-latin-800-normal.ttf',
     'si': FONTS + '/instrument-italic.ttf', 's': FONTS + '/instrument.ttf'}


# ---- small helpers ---------------------------------------------------------------------------------------------
def ease(p): p = min(1.0, max(0.0, p)); return p * p * (3 - 2 * p)
def eout(p): p = min(1.0, max(0.0, p)); return 1 - (1 - p) ** 3
def spring(p, k=1.55):
    p = min(1.0, max(0.0, p)); q = p - 1
    return 1 + (k + 1) * q ** 3 + k * q ** 2
def back(p, k=1.70158):
    p = min(1.0, max(0.0, p)) - 1
    return 1 + (k + 1) * p ** 3 + k * p ** 2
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
    """Text as an RGBA array with a soft shadow."""
    k = (s, int(size), fnt, fill, sh, blur, off, track)
    if k in _sc: return _sc[k]
    f = font(fnt, size)
    asc, desc = f.getmetrics()
    w = int(sum(f.getlength(ch) + track for ch in s)) + 2 if track else int(f.getlength(s)) + 2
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
    _sc[k] = (np.array(im), pad, w, asc)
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


def paste_scaled(fr, rgba, cx, cy, s, a=1.0):
    """An RGBA array drawn at scale s about its centre (for pops)."""
    h, w = rgba.shape[:2]
    if abs(s - 1) > 0.01:
        rgba = cv2.resize(rgba, (max(2, int(w * s)), max(2, int(h * s))), interpolation=cv2.INTER_LINEAR if s > 1 else cv2.INTER_AREA)
        h, w = rgba.shape[:2]
    paste(fr, rgba, cx - w / 2, cy - h / 2, a)


def text(fr, s, x, y, size, fnt='m8', fill=WHITE, a=1.0, anchor='l', sh=150, track=0, blur=7):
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
        ImageDraw.Draw(im2).rounded_rectangle([s, s, w * s - 1 - s, h * s - 1 - s], max(1, r * s - s), outline=255, width=int(s * 1.6))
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


def mosaic(img, block=30):
    h, w = img.shape[:2]
    sm = cv2.resize(img, (max(1, w // block), max(1, h // block)), interpolation=cv2.INTER_AREA)
    return cv2.resize(sm, (w, h), interpolation=cv2.INTER_NEAREST)


# ---- reading pictures ------------------------------------------------------------------------------------------
_vi = {}
def vinfo(path):
    if path in _vi: return _vi[path]
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate,avg_frame_rate,color_transfer,start_time:stream_side_data=rotation:format=duration', '-of', 'json', path],
                       capture_output=True, text=True)
    j = json.loads(r.stdout); s = j['streams'][0]
    w, h = s['width'], s['height']
    rot = 0
    for sd in s.get('side_data_list', []):
        if 'rotation' in sd: rot = int(sd['rotation'])
    if abs(rot) in (90, 270): w, h = h, w
    n, d = (s.get('avg_frame_rate') or s['r_frame_rate']).split('/')
    _vi[path] = dict(w=w, h=h, dur=float(j['format']['duration']), fps=float(n) / max(1.0, float(d)), trc=s.get('color_transfer', ''),
                     start=float(s.get('start_time', 0) or 0))
    return _vi[path]


HDR_PRE = 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p'


class Reader:
    """Frames of a file from t0 on, at 30 a second (or slowed), as RGB arrays of (w, h)."""
    def __init__(self, path, t0, size=None, speed=1.0):
        vi = vinfo(path)
        self.w, self.h = size or (vi['w'], vi['h'])
        vf = []
        if vi['trc'] in ('arib-std-b67', 'smpte2084'): vf.append(HDR_PRE)       # a phone's HDR clip: bring it to normal range first
        if speed != 1.0: vf.append(f'setpts=PTS/{speed}')
        vf += [f'fps={FPS}', f'scale={self.w}:{self.h}:flags=bicubic:in_color_matrix=bt709:in_range=tv:out_range=pc', 'format=rgb24']
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{max(0, t0 * speed):.4f}', '-i', path, '-an', '-sn', '-vf', ','.join(vf),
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


# ---- faces (to check framing and to keep things off heads) --------------------------------------------------------
_det = {}
def faces_at(path, t, maxside=960):
    """Every face in one frame: [(cx, cy, h)] in display px of the file, largest first."""
    vi = vinfo(path); sc = maxside / max(vi['w'], vi['h'])
    w = int(vi['w'] * sc) // 2 * 2; h = int(vi['h'] * sc) // 2 * 2
    if 'd' not in _det:
        _det['d'] = cv2.FaceDetectorYN.create(YUNET, '', (w, h), 0.6, 0.3, 50)
    d = _det['d']; d.setInputSize((w, h))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', path, '-frames:v', '1', '-vf', f'scale={w}:{h}',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    if len(r) < w * h * 3: return []
    im = np.frombuffer(r, np.uint8).reshape(h, w, 3)
    _, fs = d.detect(im)
    out = []
    if fs is not None:
        for f in fs:
            x, y, fw, fh = f[:4]
            out.append((round(float((x + fw / 2) / sc), 1), round(float((y + fh / 2) / sc), 1), round(float(fh / sc), 1)))
    return sorted(out, key=lambda q: -q[2])


# ---- the look ---------------------------------------------------------------------------------------------------
_lk = {}
def lut3(black=0, white=255, gamma=1.0, temp=0, scurve=0.10):
    k = (black, white, gamma, temp, scurve)
    if k in _lk: return _lk[k]
    x = np.arange(256, dtype=np.float32)
    v = np.clip((x - black) / max(1, white - black), 0, 1) ** gamma
    v = np.clip(v + scurve * np.sin(2 * math.pi * (v - 0.5) / 2) * 0.12 + scurve * (v - 0.5) * (1 - np.abs(2 * v - 1)), 0, 1)
    ch = []
    for i, tsh in enumerate((temp, 0, -temp)):
        c = np.clip(v * 255 + tsh * (v * (1 - v) * 4), 0, 255)
        ch.append(c.astype(np.uint8))
    _lk[k] = np.stack(ch, axis=-1).reshape(256, 1, 3)
    return _lk[k]


_vg = {}
def look(img, g, grain_seed=0):
    """Per-source fix, then the shared finish: a little contrast, a soft vignette, fine grain."""
    H, W = img.shape[:2]
    out = cv2.LUT(img, lut3(g.get('black', 0), g.get('white', 255), g.get('gamma', 1.0), g.get('temp', 0), g.get('scurve', 0.10)))
    sat = g.get('sat', 1.0)
    bw = g.get('bw', 0.0)
    if bw > 0 or abs(sat - 1) > 0.005:
        gray = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY); gray3 = cv2.merge([gray, gray, gray])
        s_ = sat * (1 - bw)
        out = cv2.addWeighted(out, s_, gray3, 1 - s_, 0)
    vig = g.get('vig', 0.14); grain = g.get('grain', 0.05)
    k = (W, H, vig)
    if k not in _vg:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        m = np.clip(1 - vig * r ** 2.4 * 2.2, 0, 1)
        _vg[k] = cv2.merge([(m * 255).astype(np.uint8)] * 3)
    if ('n', W, H) not in _vg:
        rs = np.random.RandomState(7)
        _vg[('n', W, H)] = [cv2.merge([np.clip(rs.normal(128, 26, (H, W)), 0, 255).astype(np.uint8)] * 3) for _ in range(4)]
    if vig: out = cv2.multiply(out, _vg[k], scale=1 / 255.0)
    if grain:
        n = _vg[('n', W, H)][grain_seed % 4]
        if (grain_seed // 4) % 2: n = n[:, ::-1]
        out = cv2.addWeighted(out, 1.0, np.ascontiguousarray(n), grain, -128 * grain)
    return out


# ---- the plan: pieces, their words, where things sit in output time ---------------------------------------------
def clean(d):
    return d.strip().lower().strip('.,?!:;"\'()')


def _find(toks, key, start=0):
    if isinstance(key, int): return key
    occ = 1
    if '#' in key: key, occ = key.split('#'); occ = int(occ)
    for i in range(start, len(toks)):
        d = toks[i]['disp'] or ' '.join(toks[i]['sp'])
        if clean(d).startswith(clean(key)):
            occ -= 1
            if occ == 0: return i
    raise KeyError(f'word {key!r} not found')


def make_plan(spec, hook, log=None):
    hk = spec['hooks'][hook]
    for name, path in spec['src'].items():
        if name not in al.SRCS: al.add_src(name, path)
    pcs = []
    for sid in hk['order']:
        sg = dict(spec['segs'][sid]); sg['id'] = sid; sg.setdefault('src', 'raw'); sg.setdefault('who', 'r')
        sg.update(hk.get('seg', {}).get(sid, {}))                    # a hook can change a piece (its window, its trim)
        if sg.get('text'):
            toks = al.align(sg['t0'], sg['t1'], sg['text'], sg['src'])
            a, b, la, lb, pk = al.edges(toks[0]['s'], toks[-1]['e'], lead=sg.get('lead', 0.22), tail=sg.get('tail', 0.45),
                                        force=(sg.get('fa'), sg.get('fb')), src=sg['src'])
        else:                                                       # a piece with no words: a look, a laugh, a walk-up
            toks = []; a, b = sg.get('fa', sg['t0']), sg.get('fb', sg['t1']); la = lb = pk = 0.0
        sg.update(a=a, b=b, la=la, lb=lb, pk=pk, toks=[dict(t) for t in toks])
        if sid in hk.get('gap', {}): sg['gap'] = hk['gap'][sid]
        pcs.append(sg)
    t = hk.get('lead_in', 0.0)
    for i, p in enumerate(pcs):
        p['o0'] = t; p['o1'] = t + (p['b'] - p['a'])
        for tk in p['toks']:
            tk['os'] = p['o0'] + tk['s'] - p['a']; tk['oe'] = p['o0'] + tk['e'] - p['a']
        t = p['o1'] + p.get('gap', spec.get('gap', 0.06))
    body_end = pcs[-1]['o1']
    end_len = hk.get('end_len', spec.get('end_len', 0.0))
    hold = hk.get('hold', spec.get('hold', 0.35))
    total = body_end + hold + end_len
    for i, p in enumerate(pcs):
        p['pic_end'] = pcs[i + 1]['o0'] if i + 1 < len(pcs) else body_end + hold
        zs = []
        for st in p.get('steps', []):                               # reframe inside a piece, on a word or at seconds from its start
            w = st['w']
            ts = p['o0'] + w if isinstance(w, float) else p['toks'][_find(p['toks'], w)]['os'] - st.get('lead', 0.05)
            zs.append(dict(st, t=ts))
        zs.sort(key=lambda q: q['t'])
        for k, st in enumerate(zs): st['t1'] = zs[k + 1]['t'] if k + 1 < len(zs) else p['pic_end']
        p['zsteps'] = zs
    plan = dict(pieces=pcs, total=total, body_end=body_end, end_t0=body_end + hold, end_len=end_len, hook=hook, hk=hk, spec=spec)

    def piece(sid, occ=0):
        ps = [p for p in pcs if p['id'] == sid]
        return (ps[occ] if len(ps) > occ else ps[0]) if ps else None

    def at(p, w, lead=0.0):
        """Output time of a word of a piece, or of seconds from its start (a float), or its start (None)."""
        if w is None: return p['o0']
        if isinstance(w, float): return p['o0'] + w
        return p['toks'][_find(p['toks'], w)]['os'] - lead

    def when(it):
        p = piece(it['seg'], it.get('occ', 0))
        if p is None: return None
        shown = p['toks']
        w = it.get('w')
        if w is None: t0, t1 = p['o0'], p['pic_end']
        else:
            if isinstance(w[0], float): i0 = 0; t0 = p['o0'] + w[0]
            else: i0 = _find(shown, w[0]); t0 = shown[i0]['os'] - it.get('lead', 0.06)
            if isinstance(w[1], float): t1 = t0 + w[1]
            elif w[1] is None: t1 = p['pic_end']
            else:
                i1 = _find(shown, w[1], i0); t1 = shown[i1]['oe'] + it.get('trail', 0.12)
        if it.get('until'):                      # the item runs on into a later piece: until=(piece id, word or None)
            q = piece(it['until'][0])
            if q is not None:
                t1 = q['pic_end'] if it['until'][1] is None else q['toks'][_find(q['toks'], it['until'][1])]['oe'] + it.get('trail', 0.12)
        t1 += it.get('over', 0.0)
        marks = []
        for mk in it.get('marks', []):
            if mk is None: marks.append(None); continue
            if isinstance(mk, float): marks.append(mk); continue
            try:
                if isinstance(mk, tuple):
                    q = piece(mk[0]); marks.append(at(q, mk[1]) - t0 if q is not None else None)
                else: marks.append(shown[_find(shown, mk)]['os'] - t0)
            except KeyError: marks.append(None)
        return t0, t1, marks, p

    for name in ('broll', 'gfx'):
        lst = []
        for it in spec.get(name, []) + hk.get(name, []):
            if it.get('hooks') and hook not in it['hooks']: continue
            if it.get('time') is not None:               # absolute seconds of the cut (negative: from the end)
                t0, t1 = it['time']; t0 = t0 if t0 >= 0 else total + t0; t1 = t1 if t1 > 0 else total + t1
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

    # stamps: an X or a tick that lands on a word. Each one that counts fills its own box of the counter.
    sts = []
    for st in spec.get('stamps', []) + hk.get('stamps', []):
        if st.get('hooks') and hook not in st['hooks']: continue
        p = piece(st['seg'])
        if p is None: continue
        try: ts = at(p, st.get('w'), st.get('lead', 0.0)) + st.get('off', 0.0)
        except KeyError as e: raise KeyError(f"stamp on piece {st['seg']}: {e}")
        j = dict(st); j.update(t=ts, t1=p['pic_end'] if st.get('until') is None else piece(st['until'])['pic_end'], piece=p['id'])
        sts.append(j)
    sts.sort(key=lambda q: q['t'])
    plan['stamps'] = sts
    ctr = spec.get('counter')
    if ctr or hk.get('counter'):
        c = dict(ctr or {}); c.update(hk.get('counter') or {})
        if not c.get('off'):
            counted = [s for s in sts if s.get('count', True)]
            n = c.get('total') or len(counted)
            on = c.get('on'); off = c.get('end')
            c['t0'] = 0.0 if on is None else (on if isinstance(on, float) else at(piece(on[0]), on[1]))
            c['t1'] = plan['end_t0'] + 0.01 if off is None else (off if isinstance(off, float) else at(piece(off[0]), off[1]))
            c['n'] = n; c['counted'] = counted
            for k, s in enumerate(counted):
                s.setdefault('pos', k)
                s['stay'] = s.get('stay', c.get('stay', 0.5)); s['fly'] = s.get('fly', c.get('fly', 0.24))
                room = s['t1'] - s['t']                                 # a cut soon after the word: the stamp leaves for its box before the cut
                if room < s['stay'] + s['fly']: s['stay'] = max(0.14, room - s['fly'])
                s['fill'] = s['t'] + s['stay'] + s['fly']
            plan['counter'] = c
    subs = []
    for q in spec.get('sub_steps', []) + hk.get('sub_steps', []):      # the bracket line under the title changes on a word
        if q.get('hooks') and hook not in q['hooks']: continue
        pp = piece(q['seg'])
        if pp is None: continue
        subs.append(dict(t=at(pp, q.get('w')) + q.get('off', 0.0), text=q['text']))
    plan['subs'] = sorted(subs, key=lambda q: q['t'])
    # sound cues: one for each stamp, and any listed by hand
    cues = []
    for s in sts:
        if s.get('fx', True): cues.append(dict(t=s['t'], fx='thud' if s['kind'] == 'no' else 'ding', gain=s.get('fxgain', spec.get('fxgain', -15.0))))
    for cu in spec.get('cues', []) + hk.get('cues', []):
        if cu.get('hooks') and hook not in cu['hooks']: continue
        if cu.get('sync') is not None:                              # a clip heard in the source (a phone playing it): lay the clean sound over it, piece by piece
            import soundfile as _sf
            clen = _sf.info(al.SRCS[cu['src']]['a48']).duration
            for p in pcs:
                if p['src'] != cu.get('of', 'raw') or (cu.get('segs') and p['id'] not in cu['segs']): continue
                ca = p['a'] - cu['sync']; cb = p['b'] - cu['sync']            # clip seconds heard during this piece
                if cb <= 0.05 or ca >= clen - 0.05: continue
                a_ = max(0.0, ca); b_ = min(clen, cb + (p['pic_end'] - p['o1']))
                cues.append(dict(cu, t=p['o0'] + (a_ - ca), a=a_, b=b_))
            continue
        p = piece(cu['seg']) if cu.get('seg') else None
        if cu.get('seg') and p is None: continue
        cues.append(dict(cu, t=(at(p, cu.get('w')) if p is not None else cu['t']) + cu.get('off', 0.0)))
    plan['cues'] = cues
    if log:
        log(f"== {spec['name']} hook {hook}: {total:.2f}s ({len(pcs)} pieces)")
        for p in pcs:
            lo = min([tk['conf'] for tk in p['toks']] or [1.0])
            log(f"  {p['id']:8s} {p['who']} {p['src']:4s} src {p['a']:8.2f}-{p['b']:8.2f} out {p['o0']:6.2f}-{p['o1']:6.2f} (pic to {p['pic_end']:6.2f}) "
                f"edge levels {p['la']:.0f}/{p['lb']:.0f} dB (peak {p['pk']:.0f}) lowest word conf {lo}")
        for name in ('broll', 'gfx'):
            for it in plan[name]:
                log(f"  {name} {it.get('clip', it.get('name', it.get('fn').__name__ if it.get('fn') else '?'))} {it['o0']:.2f}-{it['o1']:.2f} ({it['o1'] - it['o0']:.2f}s)")
        for s in sts: log(f"  stamp {s['kind']} on {s['piece']} at {s['t']:.2f}" + (f" box {s['pos']}" if 'pos' in s else ''))
    return plan


def build_audio(plan, out_wav, log=print):
    spec = plan['spec']; hk = plan['hk']
    pcs = [dict(id=p['id'], src=p['src'], a=p['a'], b=p['b'], who=p['who'], gap=(p['pic_end'] - p['o1']), gain=p.get('gain', 0.0),
                lift=p.get('lift', []), mute=p.get('mute', False), fin=p.get('fin', 0.012), fout=p.get('fout', 0.030), gmax=p.get('gmax'),
                wordless=not p['toks'])
           for p in plan['pieces']]
    extras = []
    for cu in plan['cues']:
        if cu.get('fx'): x = al.FX[cu['fx']]()
        else:                                                       # a stretch of a source's own sound (a clip that plays in a card)
            x, _ = al.rd(al.SRCS[cu['src']]['a48'], cu['a'], cu['b']); x = np.asarray(x, np.float32).copy()
            k = min(len(x) // 2, int(0.02 * 48000))
            if k: x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
            pk = np.abs(x).max() if len(x) else 0
            if pk > 0: x = x / pk * 0.5
        extras.append(dict(t=cu['t'], x=x, gain=cu.get('gain', -12.0)))
    tl, total = al.build(pcs, out_wav, tail=plan['total'] - plan['body_end'] + 0.2, denoise=spec.get('denoise', 0.5),
                         tone_range=spec.get('tone_range'), tone_src=spec.get('tone_src', plan['pieces'][0]['src']), extras=extras, lead_in=hk.get('lead_in', 0.0),
                         target_rms=spec.get('target_rms', 0.07), log=log)
    return total


# ---- captions ---------------------------------------------------------------------------------------------------
CAP = dict(size=78, y=1240, maxc=16, maxw=3, lh=94, wmax=760)


def phrases(p, spec):
    c = dict(CAP); c.update(spec.get('cap', {})); c.update(p.get('cap', {}))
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
        t1 = min(t1, p['pic_end'] - 0.02)                 # a caption ends with its own picture
        res.append(dict(t0=t0, t1=t1, toks=ph))
    return res, c


def draw_caption(fr, ph, c, t, yoff=0):
    W = fr.shape[1]
    words = [tk['disp'].rstrip(',.;:') if tk['disp'][-1] in ',.;:' else tk['disp'] for tk in ph['toks']]
    size = c['size']; sp = size * 0.27
    ws = [twidth(w, size) for w in words]
    tot = sum(ws) + sp * (len(ws) - 1)
    if tot <= c['wmax'] or len(words) < 2: lines = [list(range(len(words)))]
    else:
        best = None
        for k in range(1, len(words)):
            a_ = sum(ws[:k]) + sp * (k - 1); b_ = sum(ws[k:]) + sp * (len(ws) - k - 1)
            sc = abs(a_ - b_) + (0 if a_ >= b_ * 0.7 else 40)
            if best is None or sc < best[0]: best = (sc, k)
        lines = [list(range(best[1])), list(range(best[1], len(words)))]
    a = 1.0 if ph['t0'] < 0.3 else min(1.0, (t - ph['t0']) / 0.07 + 0.25)
    y = c['y'] + yoff - (len(lines) - 1) * c['lh'] / 2
    act = -1
    for i, tk in enumerate(ph['toks']):
        if t >= tk['os'] - 0.03: act = i
    for ln in lines:
        lw = sum(ws[i] for i in ln) + sp * (len(ln) - 1); x = (W - lw) / 2
        if lw > c.get('hard', 980):                       # never wider than the frame: shrink the line
            k = c.get('hard', 980) / lw
            x = (W - lw * k) / 2
            for i in ln:
                text(fr, words[i], x, y, size * k, 'm8', YEL if i == act else WHITE, a, sh=190, blur=8); x += (ws[i] + sp) * k
        else:
            for i in ln:
                text(fr, words[i], x, y, size, 'm8', YEL if i == act else WHITE, a, sh=190, blur=8)
                x += ws[i] + sp
        y += c['lh']


# ---- the top panel: what the video is, in his words, a bracket line under it, and a row of boxes that fills -------
TOP = dict(size=56, size2=38, y=262, lh=68, w=900, box=(56, 48), bgap=12, padx=44, pady=26, dim=0.46)   # inside the centre 3:4 of the cover


def _when(plan, v):
    """Seconds of the cut, or (piece id, seconds from its start), or (piece id, word[, seconds after the word starts])."""
    if isinstance(v, (tuple, list)):
        pp = [p for p in plan['pieces'] if p['id'] == v[0]]
        if not pp: return plan['end_t0']
        if isinstance(v[1], str):
            return pp[0]['toks'][_find(pp[0]['toks'], v[1])]['os'] + (v[2] if len(v) > 2 else 0.0)
        return pp[0]['o0'] + (v[1] or 0.0)
    return v


def top_layout(plan):
    if 'top' in plan: return plan['top']
    spec, hk = plan['spec'], plan['hk']
    tl = hk.get('title', spec.get('title'))
    c = dict(TOP); c.update(spec.get('topc', {})); c.update(hk.get('topc', {}))
    ctr = plan.get('counter')
    if ctr is not None and ctr.get('style', 'row') != 'row': ctr = None
    if not tl and ctr is None:
        plan['top'] = None; return None
    W = SIZES['v'][0]
    size = c['size']; sp = size * 0.26
    lines = []
    if tl:
        words = []
        for w in tl[0].split():
            brk = w.startswith('|'); w = w.lstrip('|')
            acc = '*' in w; w = w.replace('*', '')
            words.append((w, twidth(w, size, 'm8'), acc, brk))
        lines = [[]]; cw = 0
        for wd in words:
            add = wd[1] + (sp if lines[-1] else 0)
            if lines[-1] and (cw + add > c['w'] or wd[3]): lines.append([]); cw = 0; add = wd[1]
            lines[-1].append(wd); cw += add
    lws = [sum(w[1] for w in ln) + sp * (len(ln) - 1) for ln in lines]
    subs = [(-1.0, tl[1] if tl and tl[1] else '')] + [(q['t'], q['text']) for q in plan.get('subs', [])]
    has_sub = any(tx for _, tx in subs)
    w2 = max([twidth(tx, c['size2'], 'm6') for _, tx in subs if tx] or [0])
    n = ctr['n'] if ctr else 0
    bw_, bh_ = c['box']; roww = n * bw_ + max(0, n - 1) * c['bgap']
    pw = max(lws + [w2, roww]) + 2 * c['padx']
    y0 = c['y']; y = y0 + c['pady']
    ys = []
    for _ in lines: ys.append(y); y += c['lh']
    sub_y = None
    if has_sub: sub_y = y + 2; y += c['size2'] + 22
    boxes = []
    if n:
        y += 8
        x = (W - roww) / 2
        for k in range(n): boxes.append((x + bw_ / 2 + k * (bw_ + c['bgap']), y + bh_ / 2))
        y += bh_
    y1 = y + c['pady'] - 2
    plan['top'] = dict(rect=((W - pw) / 2, y0, (W + pw) / 2, y1), lines=lines, lws=lws, ys=ys, sub_y=sub_y, subs=subs, boxes=boxes, c=c, sp=sp,
                       wins=[tuple(_when(plan, v) for v in w) for w in
                             (hk.get('title_wins', spec.get('title_wins')) or [hk.get('title_t', spec.get('title_t', (0.0, plan['end_t0'] + 0.01)))])])   # when the panel is up: one window, or several (off while heads sit under it)
    return plan['top']


_bx = {}
def box_img(kind, w, h):
    k = (kind, w, h)
    if k not in _bx:
        s = 3; im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if kind:
            d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], 11 * s, fill=KCOL[kind] + (255,))
            _mark(d, kind, w * s / 2, h * s / 2, h * 0.2 * s, max(5, h // 8) * s)
        else:
            d.rounded_rectangle([s, s, w * s - 1 - s, h * s - 1 - s], 11 * s, outline=(255, 255, 255, 92), width=2 * s)
        _bx[k] = np.array(im.resize((w, h), Image.LANCZOS))
    return _bx[k]


def draw_top(fr, plan, t, p):
    L = top_layout(plan)
    if L is None or p.get('top') is False: return
    c = L['c']; a = 0.0
    for (t0, t1) in L['wins']:
        ak = fade(t, t0, t1, 0.01 if t0 == 0 else 0.25, 0.3)
        if t0 == 0 and t < 0.05: ak = 1.0                 # the first frame is the cover: the panel is on it
        a = max(a, ak)
    if a <= 0: return
    W = fr.shape[1]
    dy = p.get('topy', 0)
    x0, y0, x1, y1 = L['rect']
    glass(fr, x0, y0 + dy, x1, y1 + dy, r=36, dim=c['dim'], a=a)
    for ln, lw_, y in zip(L['lines'], L['lws'], L['ys']):
        x = (W - lw_) / 2
        for (wd, ww, acc, _) in ln:
            text(fr, wd, x, y + dy, c['size'], 'm8', YEL if acc else WHITE, a, sh=0)
            x += ww + L['sp']
    if L['sub_y'] is not None:
        cur = L['subs'][0]; nxt = None
        for k, q in enumerate(L['subs']):
            if t >= q[0]: cur = q; nxt = L['subs'][k + 1] if k + 1 < len(L['subs']) else None
        sa = min(1.0, max(0.0, (t - cur[0]) / 0.16)) if cur[0] > 0 else 1.0
        if nxt is not None: sa = min(sa, max(0.0, (nxt[0] - t) / 0.12))
        if cur[1]: text(fr, cur[1], W / 2, L['sub_y'] + dy, c['size2'], 'm6', (232, 232, 232), a * sa, anchor='c', sh=0)
    ctr = plan.get('counter')
    if L['boxes'] and ctr:
        bw_, bh_ = c['box']
        kinds = [None] * len(L['boxes']); when = [None] * len(L['boxes'])
        for s in ctr['counted']:
            if t >= s['fill']: kinds[min(len(kinds) - 1, s['pos'])] = s['kind']; when[min(len(kinds) - 1, s['pos'])] = s['fill']
        for k, (bx, by) in enumerate(L['boxes']):
            sc = 1.0 if when[k] is None else 1 + 0.28 * (1 - ease((t - when[k]) / 0.22))
            paste_scaled(fr, box_img(kinds[k], bw_, bh_), bx, by + dy, sc, a)


# ---- stamps and the counter ----------------------------------------------------------------------------------------
_st = {}
def _mark(d, kind, cx, cy, r, width, col=(255, 255, 255, 255)):
    if kind == 'no':
        d.line([cx - r, cy - r, cx + r, cy + r], fill=col, width=width)
        d.line([cx - r, cy + r, cx + r, cy - r], fill=col, width=width)
    elif kind == 'yes':
        d.line([cx - r * 1.15, cy + r * 0.05, cx - r * 0.3, cy + r * 0.85, cx + r * 1.2, cy - r * 0.8], fill=col, width=width, joint='curve')
    else:
        d.line([cx - r, cy, cx + r, cy], fill=col, width=width)


KCOL = {'no': RED, 'yes': GREEN, 'maybe': (140, 140, 140)}


def stamp_img(kind, size=260):
    k = ('stamp', kind, size)
    if k not in _st:
        s = 3; pad = 34
        lay = Image.new('RGBA', ((size + pad * 2) * s, (size + pad * 2) * s), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.ellipse([pad * s, pad * s, (pad + size) * s, (pad + size) * s], fill=KCOL[kind] + (255,), outline=(255, 255, 255, 255), width=max(4, size // 22) * s)
        _mark(d, kind, (pad + size / 2) * s, (pad + size / 2) * s, size * 0.2 * s, max(6, size // 8) * s)
        lay = lay.resize((size + pad * 2, size + pad * 2), Image.LANCZOS)
        a = lay.split()[3]
        sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 128), (0, 9), a)
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        _st[k] = np.array(Image.alpha_composite(sh, lay))
    return _st[k]


def draw_stamps(fr, plan, t, spec, p=None):
    L = plan.get('top'); ctr = plan.get('counter')
    for s in plan['stamps']:
        if not s.get('show', True) or t < s['t']: continue
        dt = t - s['t']
        size = s.get('size', spec.get('stamp_size', 250))
        im = stamp_img(s['kind'], size)
        x, y = s.get('at', spec.get('stamp_at', (540, 700)))           # between or above the heads: both faces stay clear
        if s.get('fill') is not None and L and L['boxes'] and 'pos' in s:
            stay = s['stay']; fly = s['fly']
            if dt >= stay + fly: continue                              # it has landed in its box
            if dt < stay:
                paste_scaled(fr, im, x, y, max(0.25, back(dt / 0.2)), min(1.0, dt / 0.06))
            else:
                k = ease((dt - stay) / fly)
                bx, by = L['boxes'][min(len(L['boxes']) - 1, s['pos'])]
                by += (p or {}).get('topy', 0)
                sc = 1 + (L['c']['box'][1] / size - 1) * k
                paste_scaled(fr, im, x + (bx - x) * k, y + (by - y) * k, sc, 1.0)
        elif t < s['t1']:
            hold = s.get('hold')
            a = min(1.0, dt / 0.06)
            if hold is not None: a *= 1 - ease((dt - hold) / 0.18)
            paste_scaled(fr, im, x, y, max(0.25, back(dt / 0.2)), a)


CTR = dict(w=760, h=236, at=(540, 330), s=1.0)


_ci = {}
def counter_img(kinds, title, c):
    """A run of asks as one glass card: the question, how many asked, how many yes, one box an ask."""
    k = (tuple(kinds), title, c['w'], c['h'], c.get('labels', ('ASKED', 'YES')))
    if k in _ci: return _ci[k]
    Wc, Hc = c['w'], c['h']; s = 2
    im = Image.new('RGBA', (Wc * s, Hc * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(F['m8'], 27 * s); fl = ImageFont.truetype(F['m7'], 23 * s); fn = ImageFont.truetype(F['m8'], 74 * s)
    la, ly = c.get('labels', ('ASKED', 'YES'))
    if title: d.text((34 * s, 24 * s), title.upper(), font=ft, fill=YEL + (255,))
    asked = sum(1 for x in kinds if x); yes = sum(1 for x in kinds if x == 'yes')
    y = (64 if title else 26) * s
    d.text((34 * s, y + 44 * s), la, font=fl, fill=(190, 190, 190, 255))
    x1 = 34 * s + d.textlength(la, font=fl) + 16 * s
    d.text((x1, y), str(asked), font=fn, fill=(255, 255, 255, 255))
    x2 = Wc * s * 0.54
    d.text((x2, y + 44 * s), ly, font=fl, fill=(190, 190, 190, 255))
    nx = x2 + d.textlength(ly, font=fl) + 18 * s
    tw = d.textlength(str(yes), font=fn)
    if yes:
        d.rounded_rectangle([nx - 14 * s, y + 12 * s, nx + tw + 14 * s, y + 94 * s], 14 * s, fill=YEL + (255,))
    d.text((nx, y), str(yes), font=fn, fill=(INK if yes else (255, 255, 255)) + (255,))
    n = len(kinds); gap = 10 * s
    bw = min(46 * s, (Wc * s - 68 * s - (n - 1) * gap) // max(1, n)); bh = 38 * s
    by = Hc * s - 26 * s - bh
    for i in range(n):
        x = 34 * s + i * (bw + gap)
        if kinds[i]:
            d.rounded_rectangle([x, by, x + bw, by + bh], 9 * s, fill=KCOL[kinds[i]] + (255,))
            _mark(d, kinds[i], x + bw / 2, by + bh / 2, 8 * s, 6 * s)
        else:
            d.rounded_rectangle([x, by, x + bw, by + bh], 9 * s, outline=(255, 255, 255, 84), width=2 * s)
    _ci[k] = np.array(im.resize((Wc, Hc), Image.LANCZOS))
    return _ci[k]


def draw_counter(fr, plan, t, i_piece):
    c0 = plan.get('counter')
    if not c0 or c0.get('style', 'row') != 'card': return
    p = plan['pieces'][i_piece]
    if p.get('noctr'): return
    c = dict(CTR); c.update(c0); c.update(p.get('ctr', {}))        # a piece can move the card (off a head) or hide it
    if not (c['t0'] <= t < c['t1']): return
    kinds = [None] * c['n']
    last = None
    for s in c['counted']:
        if t >= s['t'] + 0.2:
            kinds[min(c['n'] - 1, s['pos'])] = s['kind']; last = s
    a = fade(t, c['t0'], c['t1'], 0.01 if c['t0'] == 0 else 0.25, 0.2)
    if c['t0'] == 0 and t < 0.05: a = 1.0
    sc = c['s']
    if last is not None: sc *= 1 + 0.035 * (1 - ease((t - last['t'] - 0.2) / 0.25))     # a small breath as a box fills
    im = counter_img(kinds, c.get('title', ''), c)
    cx, cy = c['at']
    w, h = c['w'] * sc, c['h'] * sc
    glass(fr, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, r=int(34 * sc), dim=c.get('dim', 0.5), a=a)
    paste_scaled(fr, im, cx, cy, sc, a)


# ---- end card: the logo and the site, nothing else (only if the spec asks for one) ------------------------------------
_lg = {}
def draw_end(fr, t, plan):
    if plan['end_len'] <= 0: return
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
    """Makes frame n of a plan. Readers are kept open while frames are asked for in order."""
    def __init__(self, plan, fmt='v'):
        self.plan = plan; self.fmt = fmt; self.W, self.H = SIZES[fmt]; self.spec = plan['spec']
        self.rd = {}; self.caps = {}
        for i, p in enumerate(plan['pieces']):
            self.caps[i] = phrases(p, self.spec)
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
            return r[2]                                  # the same source frame again (a held frame)
        if r is None or r[1] != want:
            if r: r[0].close()
            r = [Reader(path, ts, size, speed), want, None]
        fr = r[0].read(); r[1] = want + 1; r[2] = fr; self.rd[key] = r
        return fr

    def path_of(self, src):
        return al.SRCS[src]['path'] if src in al.SRCS else src

    def window(self, p, t):
        """Zoom and focus of a piece at output time t: a slow push over the piece, or over the step it is in."""
        a, b = p['o0'], p['pic_end']; z = p.get('z', self.spec.get('z', (1.0, 1.035))); fo = p.get('focus', (0.5, 0.5))
        for st in p.get('zsteps', []):
            if t >= st['t']: a, b = st['t'], st['t1']; z = st.get('z', z); fo = st.get('focus', fo)
        pr = min(1.0, max(0.0, (t - a) / max(0.3, b - a)))
        zz = z[0] + (z[1] - z[0]) * pr
        if isinstance(fo[0], (tuple, list)): fo = (fo[0][0] + (fo[1][0] - fo[0][0]) * pr, fo[0][1] + (fo[1][1] - fo[0][1]) * pr)
        return zz, fo

    def piece_frame(self, i, t):
        p = self.plan['pieces'][i]; path = self.path_of(p['src']); vi = vinfo(path)
        sp_ = p.get('speed', 1.0)
        ts = p['a'] + p.get('pshift', 0.0) + (t - p['o0']) * sp_
        if p.get('freeze') and t >= p['o1']: ts = p['a'] + p.get('pshift', 0.0) + (p['o1'] - p['o0'] - 1.5 / FPS) * sp_   # hold the last frame through the gap
        if p.get('still') is not None: ts = p['still']                 # one frame for the whole piece
        ts = max(0.0, min(ts, vi['dur'] - 0.05))
        zs = [p.get('z', self.spec.get('z', (1.0, 1.035)))] + [st['z'] for st in p.get('zsteps', []) if st.get('z')]
        zmax = max(max(z) for z in zs)
        base = min(vi['w'] / self.W, vi['h'] / self.H)                 # source px per output px at zoom 1 (cover)
        sc = min(1.0, zmax / base * 1.02)
        dw = int(vi['w'] * sc) // 2 * 2; dh = int(vi['h'] * sc) // 2 * 2
        if sp_ == 1.0: img = self._reader(('p', i), path, ts, (dw, dh))
        else: img = self._reader(('p', i), path, ts / sp_, (dw, dh), sp_)
        if img is None: return np.zeros((self.H, self.W, 3), np.uint8), {}
        z, fo = self.window(p, t)
        hw = (min(dw / self.W, dh / self.H) * self.H) / z
        ww = hw * self.W / self.H
        cx = min(max(fo[0] * dw, ww / 2), dw - ww / 2); cy = min(max(fo[1] * dh, hw / 2), dh - hw / 2)
        out = view(img, cx, cy, hw, self.W, self.H)
        if self.H / hw > 1.25:                                         # a deep crop: a touch of sharpening
            bl = cv2.GaussianBlur(out, (0, 0), 1.3); out = cv2.addWeighted(out, 1.32, bl, -0.32, 0)
        g = dict(self.spec.get('grade', {})); g.update(self.spec.get('grades', {}).get(p['src'], {})); g.update(p.get('grade', {}))
        return out, g

    def broll_frame(self, it, t):
        cl = dict(self.clips.get(it['clip'], {})) if isinstance(it['clip'], str) and it['clip'] in self.clips else dict(src=it['clip'])
        path = cl.get('path') or self.path_of(cl.get('src', it['clip'])); vi = vinfo(path)
        sp_ = it.get('speed', cl.get('speed', 1.0))
        t_in = it.get('t0', cl.get('t0', 0.0))
        f_ = it.get('focus', cl.get('focus', (0.5, 0.5)))
        z_ = it.get('zoom', cl.get('zoom', (1.0, 1.05)))
        base = min(vi['w'] / self.W, vi['h'] / self.H)
        sc = min(1.0, max(z_) / base * 1.02)
        dw = int(vi['w'] * sc) // 2 * 2; dh = int(vi['h'] * sc) // 2 * 2
        img = self._reader(('b', id(it)), path, (t_in + (t - it['o0'])) if sp_ == 1.0 else t_in / sp_ + (t - it['o0']), (dw, dh), sp_)
        if img is None: return np.zeros((self.H, self.W, 3), np.uint8), {}
        d = max(0.3, it['o1'] - it['o0']); pr = (t - it['o0']) / d
        z = z_[0] + (z_[1] - z_[0]) * pr
        hw = (min(dw / self.W, dh / self.H) * self.H) / z
        ww = hw * self.W / self.H
        f0 = f_ if not isinstance(f_[0], (tuple, list)) else (f_[0][0] + (f_[1][0] - f_[0][0]) * pr, f_[0][1] + (f_[1][1] - f_[0][1]) * pr)
        cx = min(max(f0[0] * dw, ww / 2), dw - ww / 2); cy = min(max(f0[1] * dh, hw / 2), dh - hw / 2)
        out = view(img, cx, cy, hw, self.W, self.H)
        g = dict(self.spec.get('grade', {})); g.update(cl.get('grade', {})); g.update(it.get('grade', {}))
        return out, g

    def frame(self, n, clean=False):
        t = n / FPS; plan = self.plan; spec = self.spec
        i = self.piece_at(t); p = plan['pieces'][i]
        br = [b for b in plan['broll'] if b['o0'] <= t < b['o1']]
        if br and not br[-1].get('fn'):
            base, g = self.broll_frame(br[-1], t)
        else:
            base, g = self.piece_frame(i, t)
        # a no drains the colour from the rest of its shot
        for s in plan['stamps']:
            if s.get('bw', spec.get('bw_on_no', False) and s['kind'] == 'no') and s['piece'] == p['id'] and s['t'] <= t < s['t1'] and not br:
                g = dict(g); g['bw'] = max(g.get('bw', 0.0), ease((t - s['t']) / 0.10) * s.get('bw_amt', 1.0))
        if p.get('bw'): g = dict(g); g['bw'] = 1.0
        fr = np.ascontiguousarray(look(base, g, n))
        if p.get('dim'): fr = (fr.astype(np.float32) * (1 - p['dim'])).astype(np.uint8)
        if clean: return fr
        sh = spec.get('shake', 0)
        if sh:
            for s in plan['stamps']:
                if s['kind'] == 'no' and 0 <= t - s['t'] < 0.12:
                    r_ = np.random.RandomState(int(s['t'] * 1000) + n)
                    fr = np.roll(np.roll(fr, int(r_.randint(-sh, sh + 1)), axis=1), int(r_.randint(-sh, sh + 1)), axis=0)
        nocap = False
        for it in plan['broll'] + plan['gfx']:
            if it.get('fn') and it['o0'] <= t < it['o1']:
                it['fn'](fr, dict(t=t - it['o0'], d=it['o1'] - it['o0'], p=(t - it['o0']) / max(1e-3, it['o1'] - it['o0']), m=it['m'], T=t, n=n), self, it)
                nocap = nocap or it.get('nocap', False)
        if t < plan['end_t0'] + 0.1:
            draw_counter(fr, plan, t, i)
            if not nocap and not p.get('nocap'):
                phs, c = self.caps[i]
                for ph in phs:
                    if ph['t0'] <= t < ph['t1']:
                        draw_caption(fr, ph, c, t, p.get('capy', 0)); break
            draw_top(fr, plan, t, p)
            draw_stamps(fr, plan, t, spec, p)
        draw_end(fr, t, plan)
        return fr

    def close(self):
        for r in self.rd.values(): r[0].close()
        self.rd = {}


def encode(pic, out_mp4, wav, crf=17, preset='medium', log=print):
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


def sheet(pic, times, out_jpg, cols=6, tw=300):
    W, H = pic.W, pic.H
    th = int(tw * H / W)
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
