# retro.py: the graphics of the meme layer (meme.py). Old-software look (window counter, download pop-ups, the real 2000s window as a scene),
# big typography for the voiceover lines, the player window, stamps. Everything is drawn with Pillow and cached.
import os, sys, re, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

B = os.getcwd()
sys.path.insert(0, B)
try:
    import project
except ImportError:
    project = None
FONTS = getattr(project, 'FONTS', B + '/fonts')        # Montserrat, Instrument Serif Italic, DejaVu Sans as ttf
ASSETS = getattr(project, 'RETRO_ASSETS', B + '/web')  # the brand's old icon and a free-licence screenshot of its old window
TITLE = getattr(project, 'COUNTER_TITLE', 'Search')    # title bar of the counter window
QUERY = getattr(project, 'QUERY', 'do you remember it?')
LABELS = getattr(project, 'COUNTER_LABELS', ('ASKED', 'REMEMBERED'))
POST_IMAGE = getattr(project, 'POST_IMAGE', B + '/ext/post.png')     # his own screenshot of the post that won
POST_CROPS = getattr(project, 'POST_CROPS', {'head': (0.122, 0.178, 0.60), 'counts': (0.918, 0.968, 0.80)})   # top, bottom, right edge as fractions
W, H = 1920, 1080
LIME = (190, 240, 0)          # the yellow-green of the lime in the old logo
GREEN = (0, 147, 75)
DKGREEN = (8, 58, 28)
INK = (17, 17, 17)
BEIGE = (236, 233, 216)       # the grey-beige of a 2000s desktop window
RED = (224, 58, 46)
_fonts = {}
_cache = {}


def F(name, size):
    k = (name, size)
    if k not in _fonts:
        path = {'m5': 'montserrat-latin-500-normal.ttf', 'm6': 'montserrat-latin-600-normal.ttf', 'm7': 'montserrat-latin-700-normal.ttf',
                'm8': 'montserrat-latin-800-normal.ttf', 'serif': 'instrument-italic.ttf', 'ui': 'DejaVuSans.ttf', 'uib': 'DejaVuSans-Bold.ttf',
                'px': 'vt323.ttf', 'black': 'archivo-black.ttf'}[name]
        _fonts[k] = ImageFont.truetype(f'{FONTS}/{path}', size)
    return _fonts[k]


def shadowed(layer, radius=10, alpha=0.5, dy=5):
    a = layer.split()[3]
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, int(255 * alpha)), (0, dy), a)
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    return Image.alpha_composite(sh, layer)


def to_np(im):
    a = np.asarray(im.convert('RGBA'), dtype=np.float32)
    return a[..., [2, 1, 0]].copy(), (a[..., 3:4] / 255.0).copy()


def blend(fr, ov, x, y, op=1.0):
    rgb, a = ov
    h, w = rgb.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(fr.shape[1], x + w), min(fr.shape[0], y + h)
    if x1 <= x0 or y1 <= y0 or op <= 0.003:
        return
    r = rgb[y0 - y:y1 - y, x0 - x:x1 - x]
    al = a[y0 - y:y1 - y, x0 - x:x1 - x] * min(1.0, op)
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = (reg * (1 - al) + r * al).astype(np.uint8)


def blend_scaled(fr, ov, cx, cy, s, op=1.0):
    """an overlay drawn at scale s about its centre (for pops)"""
    rgb, a = ov
    h, w = rgb.shape[:2]
    if abs(s - 1) < 0.01:
        return blend(fr, ov, cx - w / 2, cy - h / 2, op)
    nw, nh = max(2, int(w * s)), max(2, int(h * s))
    r2 = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LINEAR)
    a2 = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_LINEAR)[..., None]
    blend(fr, (r2, a2), cx - nw / 2, cy - nh / 2, op)


def ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def back(u, k=1.70158):
    """ease out with a small overshoot"""
    u = min(1.0, max(0.0, u)) - 1
    return 1 + (k + 1) * u ** 3 + k * u ** 2


# ------------------------------------------------------------------------------------------------ the lime icon and window chrome
def brand_icon(size):
    k = ('icon', size)
    if k not in _cache:
        _cache[k] = Image.open(f'{ASSETS}/icon.png').convert('RGBA').resize((size, size), Image.LANCZOS)
    return _cache[k]


def window(w, h, title, body=BEIGE, bar=44, buttons=True, tfont=24):
    """a 2000s style window in the brand green. returns (RGBA image, body box)"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 12, fill=(20, 92, 40, 255))
    grad = Image.new('RGBA', (w - 6, bar), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(bar):
        u = y / (bar - 1)
        c = [int(a + (b - a) * (u ** 0.8)) for a, b in zip((96, 196, 64), (30, 122, 48))]
        gd.line([0, y, w - 6, y], fill=tuple(c) + (255,))
    gd.line([0, 0, w - 6, 0], fill=(170, 232, 130, 255))
    mask = Image.new('L', (w - 6, bar), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 7, bar + 12], 9, fill=255)
    im.paste(grad, (3, 3), mask)
    d.rectangle([3, 3 + bar, w - 4, h - 4], fill=body + (255,))
    ic = brand_icon(bar - 12)
    im.alpha_composite(ic, (12, 3 + 6))
    f = F('uib', tfont)
    d.text((12 + bar - 12 + 10 + 1, 3 + (bar - tfont) // 2 - 1), title, font=f, fill=(10, 60, 22, 255))
    d.text((12 + bar - 12 + 10, 3 + (bar - tfont) // 2 - 2), title, font=f, fill=(255, 255, 255, 255))
    if buttons:
        bs = bar - 14
        x = w - 10 - bs
        for kind in ('x', 'max', 'min'):
            col = (214, 72, 52) if kind == 'x' else (58, 150, 62)
            d.rounded_rectangle([x, 3 + 7, x + bs, 3 + 7 + bs], 5, fill=col + (255,), outline=(255, 255, 255, 230), width=2)
            c = (x + bs / 2, 3 + 7 + bs / 2)
            q = bs * 0.22
            if kind == 'x':
                d.line([c[0] - q, c[1] - q, c[0] + q, c[1] + q], fill=(255, 255, 255, 255), width=3)
                d.line([c[0] - q, c[1] + q, c[0] + q, c[1] - q], fill=(255, 255, 255, 255), width=3)
            elif kind == 'max':
                d.rectangle([c[0] - q, c[1] - q, c[0] + q, c[1] + q], outline=(255, 255, 255, 255), width=3)
            else:
                d.line([c[0] - q, c[1] + q, c[0] + q, c[1] + q], fill=(255, 255, 255, 255), width=3)
            x -= bs + 5
    return im, (3, 3 + bar, w - 4, h - 4)


def inset(d, box, fill=(255, 255, 255)):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=fill + (255,))
    d.line([x0, y0, x1, y0], fill=(113, 111, 100, 255), width=2)
    d.line([x0, y0, x0, y1], fill=(113, 111, 100, 255), width=2)
    d.line([x0, y1, x1, y1], fill=(255, 255, 255, 255), width=2)
    d.line([x1, y0, x1, y1], fill=(255, 255, 255, 255), width=2)


def mark(d, kind, cx, cy, r, width):
    """cross, tick or dash in white"""
    if kind == 'no':
        d.line([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), width=width)
        d.line([cx - r, cy + r, cx + r, cy - r], fill=(255, 255, 255, 255), width=width)
    elif kind == 'yes':
        d.line([cx - r * 1.15, cy + r * 0.05, cx - r * 0.3, cy + r * 0.85, cx + r * 1.2, cy - r * 0.8], fill=(255, 255, 255, 255), width=width, joint='curve')
    else:
        d.line([cx - r, cy, cx + r, cy], fill=(255, 255, 255, 255), width=width)


KCOL = {'no': RED, 'yes': (38, 178, 84), 'name': (140, 140, 140)}


# ------------------------------------------------------------------------------------------------ the counter window
CW, CH = 716, 250


def counter_img(kinds, title=TITLE):
    """kinds: the result of every ask so far, in order"""
    k = ('counter', tuple(kinds))
    if k in _cache:
        return _cache[k]
    im, (bx0, by0, bx1, by1) = window(CW, CH, title)
    d = ImageDraw.Draw(im)
    f = F('ui', 22)
    d.text((bx0 + 18, by0 + 17), 'Search:', font=f, fill=INK + (255,))
    inset(d, [bx0 + 112, by0 + 10, bx1 - 16, by0 + 50])
    d.text((bx0 + 124, by0 + 17), QUERY, font=f, fill=INK + (255,))
    asked, yes = len(kinds), sum(1 for x in kinds if x == 'yes')
    fl, fn = F('m8', 23), F('m8', 68)
    y = by0 + 64
    d.text((bx0 + 20, y + 30), LABELS[0], font=fl, fill=(70, 70, 60, 255))
    d.text((bx0 + 124, y - 4), str(asked), font=fn, fill=INK + (255,))
    x2 = bx0 + 300
    d.text((x2, y + 30), LABELS[1], font=fl, fill=(70, 70, 60, 255))
    nx = x2 + 190
    tw = d.textlength(str(yes), font=fn)
    if yes:
        d.rounded_rectangle([nx - 12, y + 2, nx + tw + 14, y + 76], 12, fill=LIME + (255,))
    d.text((nx, y - 4), str(yes), font=fn, fill=INK + (255,))
    # one block per ask, like the old progress bars
    y2 = by1 - 50
    inset(d, [bx0 + 14, y2, bx1 - 14, y2 + 38], fill=(255, 255, 255))
    for i, kd in enumerate(kinds):
        x = bx0 + 20 + i * 35
        d.rectangle([x, y2 + 5, x + 30, y2 + 33], fill=KCOL[kd] + (255,))
        mark(d, kd, x + 15, y2 + 19, 7, 4)
    _cache[k] = to_np(shadowed(_pad(im, 30), 14, 0.5, 8))
    return _cache[k]


def _pad(im, p):
    out = Image.new('RGBA', (im.size[0] + 2 * p, im.size[1] + 2 * p), (0, 0, 0, 0))
    out.alpha_composite(im, (p, p))
    return out


def chip_pos(i, x0, y0):
    """centre of block i of the counter, for a window drawn with its padded image at (x0, y0)"""
    return x0 + 30 + 3 + 20 + i * 35 + 15, y0 + 30 + CH - 4 - 50 + 19


def stamp_img(kind, size=200):
    k = ('stamp', kind, size)
    if k in _cache:
        return _cache[k]
    lay = Image.new('RGBA', (size + 60, size + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([30, 30, 30 + size, 30 + size], fill=KCOL[kind] + (255,), outline=(255, 255, 255, 255), width=max(4, size // 22))
    mark(d, kind, 30 + size / 2, 30 + size / 2, size * 0.2, max(6, size // 8))
    _cache[k] = to_np(shadowed(lay, 14, 0.5, 8))
    return _cache[k]


# ------------------------------------------------------------------------------------------------ download pop-up
TW_, TH_ = 700, 168


def toast_img(name, pct):
    pct = int(pct)
    k = ('toast', name, pct)
    if k in _cache:
        return _cache[k]
    im, (bx0, by0, bx1, by1) = window(TW_, TH_, 'Downloads', bar=38, tfont=21)
    d = ImageDraw.Draw(im)
    inset(d, [bx0 + 12, by0 + 10, bx1 - 12, by1 - 10])
    f, fb = F('ui', 20), F('uib', 19)
    hy = by0 + 12
    d.rectangle([bx0 + 14, hy, bx1 - 14, hy + 30], fill=BEIGE + (255,))
    d.line([bx0 + 14, hy + 30, bx1 - 14, hy + 30], fill=(172, 168, 153, 255), width=2)
    c1, c2 = bx0 + 26, bx0 + 410
    d.text((c1, hy + 4), 'Name', font=fb, fill=INK + (255,))
    d.text((c2, hy + 4), 'Status' if pct < 100 else 'Complete', font=fb, fill=INK + (255,))
    d.line([c2 - 12, hy + 3, c2 - 12, hy + 27], fill=(172, 168, 153, 255), width=2)
    ry = hy + 42
    ic = brand_icon(26)
    im.alpha_composite(ic, (c1, ry + 2))
    d.text((c1 + 34, ry + 2), name, font=f, fill=INK + (255,))
    # the block progress bar
    px0, px1 = c2, bx1 - 26
    inset(d, [px0, ry, px1, ry + 30], fill=(255, 255, 255))
    nb = (px1 - px0 - 8) // 14
    for i in range(int(round(nb * pct / 100.0))):
        d.rectangle([px0 + 5 + i * 14, ry + 5, px0 + 5 + i * 14 + 10, ry + 25], fill=(46, 184, 64, 255))
    _cache[k] = to_np(shadowed(_pad(im, 30), 14, 0.5, 8))
    return _cache[k]


# ------------------------------------------------------------------------------------------------ captions
def cap_img(gi, k, words, size=58, hi=LIME):
    key = ('cap', gi, k, size)
    if key in _cache:
        return _cache[key]
    f = F('m8', size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    ws = [w for w, _, _ in words]
    wid = [d0.textlength(w, font=f) for w in ws]
    padx, gap = 15, 3
    tw = sum(wid) + len(ws) * 2 * padx + (len(ws) - 1) * gap
    hh = int(size * 1.59)
    txt = Image.new('RGBA', (int(tw) + 60, hh + 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    x = 30
    for i, w in enumerate(ws):
        if i == k:
            d.rounded_rectangle([x, 20, x + wid[i] + 2 * padx, 20 + hh], 16, fill=hi + (255,))
            d.text((x + padx, 20 + int(size * 0.155)), w, font=f, fill=INK + (255,))
        else:
            d.text((x + padx, 20 + int(size * 0.155)), w, font=f, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 150))
        x += wid[i] + 2 * padx + gap
    _cache[key] = to_np(shadowed(txt, 9, 0.6, 4))
    return _cache[key]


def pill_img(key, text, font='m7', size=34, fg=INK, bg=(255, 255, 255), alpha=255, padx=30, pady=16, radius=40, chip=None, chipbg=LIME):
    if key in _cache:
        return _cache[key]
    f = F(font, size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = d0.textlength(text, font=f)
    cw = 0
    if chip:
        cf = F('m8', int(size * 0.62))
        cw = d0.textlength(chip, font=cf) + 22 + 14
    w = int(tw + cw + 2 * padx)
    h = int(size * 1.25 + 2 * pady)
    lay = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([30, 24, 30 + w, 24 + h], min(radius, h // 2), fill=bg + (alpha,))
    x = 30 + padx
    if chip:
        ch_h = int(size * 0.62 * 1.5)
        cy0 = 24 + (h - ch_h) // 2
        d.rounded_rectangle([x, cy0, x + cw - 14, cy0 + ch_h], 9, fill=chipbg + (255,))
        d.text((x + 11, cy0 + int(ch_h * 0.14)), chip, font=cf, fill=INK + (255,))
        x += cw
    d.text((x, 24 + pady + int(size * 0.02)), text, font=f, fill=fg + (255,))
    _cache[key] = to_np(shadowed(lay, 12, 0.35, 8))
    return _cache[key]


# ------------------------------------------------------------------------------------------------ big type for the voiceover lines
def parse_phrase(s):
    """'I flew to *the city*' -> [(word, accent)]"""
    out = []
    acc = False
    for part in re.split(r'(\*)', s):
        if part == '*':
            acc = not acc
            continue
        for w in part.split():
            out.append((w, acc))
    return out


def phrase_layout(s, size=108, maxw=1560, cx=W / 2):
    """words of one phrase laid out on one or two centred lines. returns [(overlay, x, y)] in frame coordinates, block centred on (W/2, 0)"""
    k = ('phrase', s, size, maxw, cx)
    if k in _cache:
        return _cache[k]
    toks = parse_phrase(s)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    while True:
        fs, fa = F('m8', size), F('serif', int(size * 1.34))
        sp = size * 0.30
        ws = []
        for w, acc in toks:
            txt = w if acc else w.upper()
            f = fa if acc else fs
            ws.append((txt, f, acc, d0.textlength(txt, font=f)))
        total = sum(x[3] for x in ws) + sp * (len(ws) - 1)
        lines = [ws]
        if total > maxw * 0.62 and len(ws) > 2:        # two lines, split where the halves are closest in width
            best = None
            for c in range(1, len(ws)):
                a = sum(x[3] for x in ws[:c]) + sp * (c - 1)
                b = sum(x[3] for x in ws[c:]) + sp * (len(ws) - c - 1)
                if best is None or abs(a - b) < best[0]:
                    best = (abs(a - b), c)
            lines = [ws[:best[1]], ws[best[1]:]]
        wmax = max(sum(x[3] for x in ln) + sp * (len(ln) - 1) for ln in lines)
        if wmax <= maxw or size <= 60:
            break
        size = int(size * 0.92)
    asc_s = fs.getmetrics()[0]
    lh = int(size * 1.20)
    out = []
    y0 = -lh * len(lines) / 2
    for li, ln in enumerate(lines):
        lw = sum(x[3] for x in ln) + sp * (len(ln) - 1)
        x = cx - lw / 2
        base = y0 + li * lh + asc_s * 0.98
        for txt, f, acc, tw in ln:
            asc = f.getmetrics()[0]
            pad = 34
            lay = Image.new('RGBA', (int(tw) + 2 * pad + 20, int(size * 1.9) + 2 * pad), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            d.text((pad, pad), txt, font=f, fill=(LIME if acc else (255, 255, 255)) + (255,))
            ov = to_np(shadowed(lay, 12, 0.62, 5))
            out.append((ov, x - pad, base - asc - pad))
            x += tw + sp
    _cache[k] = out
    return out


_band = {}


def type_band(fr, cy, amount):
    """a soft dark band behind the type so it reads on any picture: stronger when the picture there is bright"""
    k = int(cy)
    if k not in _band:
        y = np.arange(H, dtype=np.float32)
        _band[k] = np.exp(-((y - cy) / 230.0) ** 2)[:, None, None]
    lum = float(fr[max(0, k - 150):k + 150:8, 200:W - 200:8].mean())
    st = 0.42 + 0.34 * min(1.0, max(0.0, (lum - 80) / 110.0))
    fr[:] = (fr.astype(np.float32) * (1 - st * amount * _band[k])).astype(np.uint8)


def draw_phrase(fr, s, u, dur, cy=560, size=108, pace=0.30, cx=W / 2, maxw=1560, times=None):
    """u seconds into a phrase that lasts dur. words come in one by one at reading pace, the phrase leaves together"""
    lay = phrase_layout(s, size, maxw, cx)
    n = len(lay)
    step = min(pace, max(0.07, (dur - 0.55) / max(1, n)))
    out_u = ease((u - (dur - 0.14)) / 0.14)
    type_band(fr, cy, ease(u / 0.2) * (1 - out_u))
    for i, (ov, x, y) in enumerate(lay):
        a = ((u - (times[i] - 0.05)) / 0.14) if (times and i < len(times)) else (u - i * step) / 0.16
        if a <= 0:
            continue
        e = ease(a)
        blend(fr, ov, x, cy + y + (1 - e) * 26 - out_u * 14, e * (1 - out_u))
    return [i * step for i in range(n)]


# ------------------------------------------------------------------------------------------------ the real 2000s window as a scene
SHOT = None


def win_base():
    """the free-licence screenshot of the old program, with the promo, the status line and the third party button painted out"""
    global SHOT
    if SHOT is None:
        im = Image.open(f'{ASSETS}/window.png').convert('RGB')
        d = ImageDraw.Draw(im)
        d.rectangle([200, 117, 1005, 494], fill=(255, 255, 255))                 # results area: the old promo goes
        d.rectangle([280, 736, 780, 754], fill=BEIGE)                             # status line pitch
        d.rectangle([9, 702, 189, 726], fill=BEIGE)                               # third party link button
        d.rectangle([11, 246, 185, 270], fill=(255, 255, 255))                    # a wider filename field
        d.rectangle([11, 246, 185, 270], outline=(127, 157, 185))
        SHOT = im
    return SHOT


def win_frame(typed='', rows=(), downloads=(), status='', dialog=None, searching=False, sel=None, rsel=None):
    """the old window at twice its size (2040 x 1518), with our text in its own pixel type"""
    k = ('lw', typed, tuple(rows), tuple(downloads), status, dialog, searching, sel, rsel)
    if k in _cache:
        return _cache[k]
    im = win_base().copy()
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    f, fb = F('ui', 11), F('uib', 11)
    if typed:
        d.text((15, 251), typed, font=f, fill=(0, 0, 0))
    for i, (name, typ, size) in enumerate(rows):
        y = 118 + i * 17
        ink = (0, 0, 0)
        if i == rsel:
            d.rectangle([200, y, 1005, y + 16], fill=(49, 106, 197))
            ink = (255, 255, 255)
        elif i % 2 == 1:
            d.rectangle([200, y, 1005, y + 16], fill=(244, 246, 250))
        for sx in range(4):
            d.rectangle([212 + sx * 9, y + 4, 218 + sx * 9, y + 11], fill=(246, 196, 0))
        d.text((374, y + 2), name, font=f, fill=ink)
        d.text((650, y + 2), typ, font=f, fill=ink)
        d.text((712, y + 2), size, font=f, fill=ink)
    for i, (name, stat, pct) in enumerate(downloads):
        y = 613 + i * 17
        ink = (0, 0, 0)
        if i == sel:                                            # the selected row, the way a 2000s list shows it
            d.rectangle([200, y, 1005, y + 16], fill=(49, 106, 197))
            ink = (255, 255, 255)
        d.text((204, y + 2), name, font=f, fill=ink)
        d.text((540, y + 2), stat, font=f, fill=ink)
        d.rectangle([724, y + 2, 822, y + 14], outline=(127, 157, 185), fill=(255, 255, 255))
        for b_ in range(int(round(12 * pct / 100.0))):
            d.rectangle([726 + b_ * 8, y + 4, 731 + b_ * 8, y + 12], fill=(46, 184, 64))
    if status:
        tw = d.textlength(status, font=f)
        d.text((530 - tw / 2, 739), status, font=f, fill=(0, 0, 160))
    if searching:
        d.rectangle([14, 276, 76, 293], outline=(0, 60, 116))
    big = im.resize((2040, 1518), Image.NEAREST)
    arr = np.asarray(big)[..., ::-1].copy()
    _cache[k] = arr
    return arr


def win_camera(arr, cx, cy, zoom, bg=(58, 110, 165)):
    """a 1920 x 1080 view of the doubled window. cx, cy in screenshot pixels, zoom 1 shows it at twice its size"""
    vw, vh = W / zoom, H / zoom
    x0, y0 = cx * 2 - vw / 2, cy * 2 - vh / 2
    M = np.float32([[zoom, 0, -x0 * zoom], [0, zoom, -y0 * zoom]])
    return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR if abs(zoom - round(zoom)) > 0.01 else cv2.INTER_NEAREST,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=bg[::-1])


# ------------------------------------------------------------------------------------------------ the player window
PIC = (960, 720)


def player_chrome(title, pos):
    """window around a 960 x 720 picture. returns (overlay, (x, y) of the picture inside the overlay)"""
    k = ('player', title, int(pos * 200))
    if k in _cache:
        return _cache[k]
    bar, ctl = 40, 54
    w, h = PIC[0] + 7, 3 + bar + PIC[1] + ctl + 4
    im, (bx0, by0, bx1, by1) = window(w, h, title, body=(12, 12, 12), bar=bar, tfont=21)
    d = ImageDraw.Draw(im)
    cy = by1 - ctl // 2
    d.rectangle([bx0, by1 - ctl, bx1, by1], fill=BEIGE + (255,))
    for i, g in enumerate(('play', 'pause', 'stop')):
        x = bx0 + 18 + i * 44
        d.rounded_rectangle([x, cy - 16, x + 34, cy + 16], 5, fill=(250, 250, 244, 255), outline=(113, 111, 100, 255), width=2)
        if g == 'play':
            d.polygon([x + 12, cy - 9, x + 12, cy + 9, x + 25, cy], fill=(40, 150, 60, 255))
        elif g == 'pause':
            d.rectangle([x + 10, cy - 8, x + 15, cy + 8], fill=INK + (255,))
            d.rectangle([x + 20, cy - 8, x + 25, cy + 8], fill=INK + (255,))
        else:
            d.rectangle([x + 10, cy - 7, x + 24, cy + 7], fill=INK + (255,))
    sx0, sx1 = bx0 + 170, bx1 - 24
    inset(d, [sx0, cy - 6, sx1, cy + 6], fill=(255, 255, 255))
    d.rectangle([sx0 + 2, cy - 4, sx0 + 2 + (sx1 - sx0 - 4) * pos, cy + 4], fill=(46, 184, 64, 255))
    hx = sx0 + 2 + (sx1 - sx0 - 4) * pos
    d.rounded_rectangle([hx - 7, cy - 13, hx + 7, cy + 13], 4, fill=(250, 250, 244, 255), outline=(113, 111, 100, 255), width=2)
    _cache[k] = (to_np(shadowed(_pad(im, 30), 16, 0.55, 10)), (30 + bx0, 30 + by0))
    return _cache[k]


PICV = (540, 960)


def vplayer_chrome(title, pos):
    """window around a 540 x 960 vertical picture. returns (overlay, (x, y) of the picture inside the overlay)"""
    k = ('vplayer', title, int(pos * 200))
    if k in _cache:
        return _cache[k]
    bar, ctl = 40, 50
    w, h = PICV[0] + 7, 3 + bar + PICV[1] + ctl + 4
    im, (bx0, by0, bx1, by1) = window(w, h, title, body=(12, 12, 12), bar=bar, tfont=19)
    d = ImageDraw.Draw(im)
    cy = by1 - ctl // 2
    d.rectangle([bx0, by1 - ctl, bx1, by1], fill=BEIGE + (255,))
    x = bx0 + 12
    d.rounded_rectangle([x, cy - 15, x + 32, cy + 15], 5, fill=(250, 250, 244, 255), outline=(113, 111, 100, 255), width=2)
    d.polygon([x + 11, cy - 8, x + 11, cy + 8, x + 24, cy], fill=(40, 150, 60, 255))
    sx0, sx1 = bx0 + 58, bx1 - 16
    inset(d, [sx0, cy - 6, sx1, cy + 6], fill=(255, 255, 255))
    d.rectangle([sx0 + 2, cy - 4, sx0 + 2 + (sx1 - sx0 - 4) * pos, cy + 4], fill=(46, 184, 64, 255))
    _cache[k] = (to_np(shadowed(_pad(im, 30), 16, 0.55, 10)), (30 + bx0, 30 + by0))
    return _cache[k]


def post_strip(kind, width=1100):
    """a strip cut from his own screenshot of the post (the real pixels, never redrawn): 'head' = the account line, 'counts' = likes, comments, shares"""
    k = ('strip', kind, width)
    if k in _cache:
        return _cache[k]
    im = Image.open(POST_IMAGE).convert('RGB')
    w, h = im.size
    y0, y1, x1 = POST_CROPS[kind]
    c = im.crop((0, int(y0 * h), int(x1 * w), int(y1 * h)))
    c = c.resize((width, int(c.size[1] * width / c.size[0])), Image.LANCZOS)
    lay = Image.new('RGBA', (c.size[0] + 60, c.size[1] + 60), (0, 0, 0, 0))
    mask = Image.new('L', c.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, c.size[0], c.size[1]], 22, fill=255)
    lay.paste(c, (30, 30), mask)
    _cache[k] = to_np(shadowed(lay, 14, 0.55, 8))
    return _cache[k]


def coming_img(above='THE ANSWER IS'):
    """the pause card of a hook: something is held back, and it is coming up"""
    k = ('coming', above)
    if k in _cache:
        return _cache[k]
    f = F('m8', 150)
    f2 = F('m7', 56)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = d0.textlength('COMING UP', font=f)
    t2 = d0.textlength(above, font=f2)
    lay = Image.new('RGBA', (int(max(tw, t2)) + 120, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx = lay.size[0] // 2
    d.ellipse([cx - 62, 20, cx + 62, 144], fill=LIME + (255,))
    d.rounded_rectangle([cx - 30, 52, cx - 10, 112], 5, fill=INK + (255,))
    d.rounded_rectangle([cx + 10, 52, cx + 30, 112], 5, fill=INK + (255,))
    d.text((cx - t2 / 2, 172), above, font=f2, fill=LIME + (255,))
    d.text((cx - tw / 2, 236), 'COMING UP', font=f, fill=(255, 255, 255, 255))
    _cache[k] = to_np(shadowed(lay, 16, 0.6, 8))
    return _cache[k]


def mosaic(img, block=30):
    h, w = img.shape[:2]
    sm = cv2.resize(img, (max(1, w // block), max(1, h // block)), interpolation=cv2.INTER_AREA)
    return cv2.resize(sm, (w, h), interpolation=cv2.INTER_NEAREST)


def dialog_img(title, lines, kind='error'):
    k = ('dialog', title, tuple(lines), kind)
    if k in _cache:
        return _cache[k]
    f = F('ui', 34)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = max(d0.textlength(ln, font=f) for ln in lines)
    w, h = int(tw) + 230, 150 + 46 * len(lines) + 70
    im, (bx0, by0, bx1, by1) = window(w, h, title, bar=44)
    d = ImageDraw.Draw(im)
    cx, cy = bx0 + 78, by0 + 30 + 23 * len(lines) + 16
    col = RED if kind == 'error' else (38, 178, 84)
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=col + (255,), outline=(255, 255, 255, 255), width=4)
    mark(d, 'no' if kind == 'error' else 'yes', cx, cy, 15, 9)
    for j, ln in enumerate(lines):
        d.text((bx0 + 150, by0 + 34 + j * 46), ln, font=f, fill=INK + (255,))
    bw = 150
    x = (bx0 + bx1) // 2 - bw // 2
    d.rounded_rectangle([x, by1 - 66, x + bw, by1 - 18], 6, fill=(250, 250, 244, 255), outline=(60, 120, 60, 255), width=3)
    f2 = F('ui', 28)
    d.text((x + bw / 2 - d.textlength('OK', font=f2) / 2, by1 - 60), 'OK', font=f2, fill=INK + (255,))
    _cache[k] = to_np(shadowed(_pad(im, 40), 20, 0.6, 12))
    return _cache[k]


# ------------------------------------------------------------------------------------------------ picture effects
def lut_cine():
    k = ('lut',)
    if k not in _cache:
        x = np.arange(256, dtype=np.float32) / 255.0
        y = x + 0.10 * np.sin(2 * np.pi * (x - 0.5)) * -0.5      # a gentle S curve
        y = np.clip(y * 0.97 + 0.012, 0, 1)
        _cache[k] = (y * 255).astype(np.uint8)
    return _cache[k]


_vig = {}


def vignette(fr, amount=0.35):
    k = round(amount, 2)
    if k not in _vig:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
        _vig[k] = (1 - amount * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.8)[..., None]
    fr[:] = (fr.astype(np.float32) * _vig[k]).astype(np.uint8)


def zoom_blur(fr, amount):
    """amount 0..1: a few scaled copies averaged, for the cuts between chapters"""
    if amount <= 0.01:
        return fr
    acc = fr.astype(np.float32)
    n = 5
    for i in range(1, n + 1):
        s = 1 + amount * 0.22 * i / n
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        acc += cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    out = acc / (n + 1)
    return np.clip(out * (1 + 0.25 * amount), 0, 255).astype(np.uint8)


def glitch(fr, amount, seed):
    """a short digital tear for going in and out of the old desktop"""
    if amount <= 0.01:
        return fr
    r = np.random.default_rng(seed)
    out = fr.copy()
    sh = int(18 * amount)
    out[..., 2] = np.roll(fr[..., 2], sh, axis=1)
    out[..., 0] = np.roll(fr[..., 0], -sh, axis=1)
    for _ in range(int(5 * amount) + 1):
        y = int(r.integers(0, H - 60))
        h = int(r.integers(12, 70))
        out[y:y + h] = np.roll(out[y:y + h], int(r.integers(-90, 90) * amount), axis=1)
    return out


def bw_grain(fr, amount, seed, grain=9.0):
    """towards black and white with a little grain"""
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = np.clip((g - 128) * (1 + 0.25 * amount) + 128, 0, 255)
    out = fr.astype(np.float32) * (1 - amount) + g[..., None] * amount
    if grain > 0:
        r = np.random.default_rng(seed)
        nz = r.standard_normal((H // 2, W // 2)).astype(np.float32)
        nz = cv2.resize(nz, (W, H), interpolation=cv2.INTER_LINEAR)
        out += nz[..., None] * grain * amount
    return np.clip(out, 0, 255).astype(np.uint8)
