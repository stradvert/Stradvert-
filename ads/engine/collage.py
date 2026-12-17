"""Paper-collage parts: parchment, torn colour sheets, cut-outs with a white paper margin, polaroids, ink stamps,
typed slips, ransom letters. Everything returns a PIL RGBA image (a "sprite") that render.py moves around.

Look: flat colour papers and printed pieces on a parchment table, lit from the top left. Nothing here is a photo of a
product: real footage and real screenshots come in through polaroid() and clipping().
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from scipy import ndimage as ndi

FONTS = os.environ.get('AD_FONTS', os.path.expanduser('~/.cache/ad-fonts'))
PAL = dict(paper=(236, 223, 194), card=(246, 238, 219), ink=(34, 28, 23), ochre=(198, 95, 58), teal=(47, 127, 122),
           mustard=(225, 171, 59), sky=(157, 183, 196), red=(200, 70, 63), blue=(47, 93, 140), coal=(38, 34, 31),
           yellow=(255, 229, 0), white=(250, 247, 240), grey=(150, 143, 130), green=(70, 130, 90))
FACE = dict(type='Special_Elite.ttf', typeb='Courier_Prime_wght_700.ttf', serif='Playfair_Display_wght_900.ttf',
            fell='IM_Fell_English_SC.ttf', felli='IM_Fell_English_ital_1.ttf', poster='Anton.ttf', fat='Abril_Fatface.ttf',
            bebas='Bebas_Neue.ttf', dm='DM_Serif_Display.ttf')
_fc = {}


def font(face, size):
    k = (face, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FONTS, FACE[face]), int(size))
    return _fc[k]


def fbm(h, w, seed=0, scales=(2, 7, 22, 70), weights=(.15, .25, .3, .3)):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for s, wt in zip(scales, weights):
        # noise at a lower resolution, then enlarged: same look as a wide blur, far cheaper
        k = max(1, int(s // 2)); n = r.standard_normal((h // k + 2, w // k + 2)).astype(np.float32)
        n = ndi.gaussian_filter(n, 1.4); n = ndi.zoom(n, k, order=1)[:h, :w]
        out += wt * n / (n.std() + 1e-9)
    return out / (out.std() + 1e-9)


def paper(w, h, color='paper', seed=1, mottle=.035, fibres=None):
    """A sheet of paper as an RGB array: flat colour, soft mottling, grain, a few fibres."""
    c = np.array(PAL.get(color, color), np.float32)
    t = 1 + mottle * fbm(h, w, seed) + .012 * np.random.default_rng(seed + 3).standard_normal((h, w)).astype(np.float32)
    img = Image.new('L', (w, h), 128); d = ImageDraw.Draw(img); r = np.random.default_rng(seed + 5)
    for _ in range(int(w * h / 2600) if fibres is None else fibres):
        x, y, a, L = r.uniform(0, w), r.uniform(0, h), r.uniform(0, math.pi), r.uniform(6, 24)
        d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=int(r.choice([104, 150, 158])), width=1)
    t += .05 * (np.asarray(img.filter(ImageFilter.GaussianBlur(.6)), np.float32) - 128) / 128
    return np.clip(c[None, None] * t[..., None], 0, 255).astype(np.uint8)


def rough(alpha, amp=3.0, seed=0, scale=5):
    """Displace the edge of a mask with noise, so a cut looks hand-made and a tear looks torn."""
    a = np.asarray(alpha, np.float32) / 255; h, w = a.shape
    n = fbm(h, w, seed, scales=(scale, scale * 3), weights=(.6, .4))
    d = ndi.distance_transform_edt(a > .5) - ndi.distance_transform_edt(a <= .5)
    return Image.fromarray((np.clip((d + n * amp) * 1.2 + .5, 0, 1) * 255).astype(np.uint8))


def shade(rgba, seed=0, k=.05):
    """Multiply paper grain into a sprite's colour so nothing looks like a flat vector."""
    a = np.asarray(rgba).copy(); h, w = a.shape[:2]
    t = 1 + k * fbm(h, w, seed, scales=(1.2, 9), weights=(.5, .5))
    a[..., :3] = np.clip(a[..., :3] * t[..., None], 0, 255); return Image.fromarray(a)


def sheet(w, h, color, seed=0, tear=7.0, edges='lrtb'):
    """A torn sheet of colour paper with a white fibre fringe. edges: which sides are torn (others run off-frame)."""
    m = Image.new('L', (w, h), 0); pad = 18
    box = [pad if 'l' in edges else -40, pad if 't' in edges else -40, w - pad if 'r' in edges else w + 40, h - pad if 'b' in edges else h + 40]
    ImageDraw.Draw(m).rectangle(box, fill=255)
    inner = rough(m, tear, seed, 6); outer = rough(m.filter(ImageFilter.MaxFilter(9)), tear * .8, seed + 1, 4)
    col = paper(w, h, color, seed + 2); out = np.zeros((h, w, 4), np.uint8)
    ia = np.asarray(inner, np.float32)[..., None] / 255
    out[..., :3] = (col * ia + np.array(PAL['white'], np.float32) * (1 - ia)).astype(np.uint8)
    out[..., 3] = np.maximum(np.asarray(inner), np.asarray(outer)); return Image.fromarray(out)


def cutout(img, margin=9, seed=0, grain=True):
    """Give a drawn or photographed piece its white paper margin, like something cut out of a magazine."""
    a = img.split()[3]; pad = margin + 8
    big = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0)); big.paste(img, (pad, pad))
    ba = Image.new('L', big.size, 0); ba.paste(a, (pad, pad))
    m = rough(ba.filter(ImageFilter.MaxFilter(2 * (margin // 2) * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else 0), 1.6, seed, 4)
    base = Image.fromarray(np.dstack([paper(big.width, big.height, 'white', seed + 9, .02), np.asarray(m)]))
    base.alpha_composite(shade(big, seed) if grain else big); return base


def clipping(photo, w, seed=0, border=10, color='white'):
    """A real screenshot or photo as a clipped piece of paper: resized, with a thin paper border and a hand-cut edge."""
    ph = photo.convert('RGB'); ph = ph.resize((w, round(ph.height * w / ph.width)), Image.LANCZOS)
    W, H = ph.width + 2 * border, ph.height + 2 * border
    m = Image.new('L', (W + 12, H + 12), 0); ImageDraw.Draw(m).rectangle([6, 6, W + 5, H + 5], fill=255)
    out = Image.fromarray(np.dstack([paper(W + 12, H + 12, color, seed, .02), np.asarray(rough(m, 1.3, seed, 5))]))
    out.paste(ph, (6 + border, 6 + border)); return out


def polaroid(photo, w, caption=None, seed=0, crop=None):
    """A torn-edge photo frame: the photo on a cream card with a wide bottom lip and an optional typed caption."""
    ph = photo.convert('RGB').crop(crop) if crop else photo.convert('RGB')
    b = round(w * .055); pw = w - 2 * b; ph = ph.resize((pw, round(ph.height * pw / ph.width)), Image.LANCZOS)
    lip = round(w * .17) if caption else b; H = ph.height + b + lip
    m = Image.new('L', (w + 12, H + 12), 0); ImageDraw.Draw(m).rectangle([6, 6, w + 5, H + 5], fill=255)
    out = Image.fromarray(np.dstack([paper(w + 12, H + 12, 'card', seed, .03), np.asarray(rough(m, 1.6, seed, 5))]))
    out.paste(ph, (6 + b, 6 + b)); d = ImageDraw.Draw(out)
    d.rectangle([6 + b, 6 + b, 6 + b + pw - 1, 6 + b + ph.height - 1], outline=(60, 52, 44), width=1)
    if caption:
        f = font('type', w * .062); tw = d.textlength(caption, font=f)
        d.text((6 + (w - tw) / 2, 6 + b + ph.height + lip * .28), caption, font=f, fill=PAL['ink'])
    return out


def _distress(a, seed, k=.55):
    n = fbm(a.shape[0], a.shape[1], seed, scales=(1.0, 3.5), weights=(.55, .45))
    return (a * np.clip(1.15 - k * (n > .55) - .25 * (n > 1.2), 0, 1)).astype(np.uint8)


def stamp(text, color='ochre', size=92, seed=0, face='poster', sub=None, round_=False, pad=None):
    """An ink stamp: a word in a double rule, worn where the ink did not take."""
    f = font(face, size); fs = font('typeb', size * .3) if sub else None
    tmp = ImageDraw.Draw(Image.new('L', (8, 8)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f); tw, th = r - l, b - t
    sw = tmp.textlength(sub, font=fs) if sub else 0
    pad = pad if pad is not None else round(size * .32); W = int(max(tw, sw) + 2 * pad + 16); H = int(th + (size * .42 if sub else 0) + 2 * pad + 16)
    if round_: W = H = max(W, H)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); lw = max(4, size // 14)
    if round_:
        d.ellipse([8, 8, W - 8, H - 8], outline=255, width=lw); d.ellipse([8 + lw * 2.2, 8 + lw * 2.2, W - 8 - lw * 2.2, H - 8 - lw * 2.2], outline=255, width=max(2, lw // 2))
    else:
        d.rounded_rectangle([8, 8, W - 8, H - 8], radius=size * .14, outline=255, width=lw)
        d.rounded_rectangle([8 + lw * 2, 8 + lw * 2, W - 8 - lw * 2, H - 8 - lw * 2], radius=size * .09, outline=255, width=max(2, lw // 2))
    ty = (H - th - (size * .42 if sub else 0)) / 2 - t
    d.text(((W - tw) / 2 - l, ty), text, font=f, fill=255)
    if sub: d.text(((W - sw) / 2, ty + t + th + size * .14), sub, font=fs, fill=255)
    a = _distress(np.asarray(m.filter(ImageFilter.GaussianBlur(.7)), np.float32), seed)
    c = PAL.get(color, color); return Image.fromarray(np.dstack([np.full((H, W, 3), c, np.uint8), (a * .92).astype(np.uint8)]))


def slip(text, face='type', size=44, paper_='card', ink='ink', pad=(26, 16), seed=0, hi=None, hi_color='yellow', width=None, align='left', spacing=1.22):
    """Words printed on their own strip of paper. text may hold newlines. hi = a (start, end) character range to run a
    highlighter pen under. Returns the sprite; slip_metrics() gives the character boxes for typing it out."""
    f = font(face, size); lines = text.split('\n'); tmp = ImageDraw.Draw(Image.new('L', (8, 8)))
    asc, desc = f.getmetrics(); lh = round((asc + desc) * spacing)
    ws = [tmp.textlength(s, font=f) for s in lines]; tw = int(width or max(ws)); W, H = tw + 2 * pad[0] + 12, lh * len(lines) + 2 * pad[1] + 12
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([6, 6, W - 7, H - 7], fill=255)
    out = Image.fromarray(np.dstack([paper(W, H, paper_, seed, .025), np.asarray(rough(m, 1.3, seed, 5))])); d = ImageDraw.Draw(out)
    n = 0
    for i, s in enumerate(lines):
        x = 6 + pad[0] + (0 if align == 'left' else (tw - ws[i]) / 2); y = 6 + pad[1] + i * lh + (lh - asc - desc) / 2
        if hi:
            a, b = max(hi[0] - n, 0), min(hi[1] - n, len(s))
            if a < b:
                x0, x1 = x + tmp.textlength(s[:a], font=f), x + tmp.textlength(s[:b], font=f)
                d.rounded_rectangle([x0 - 7, y + asc * .12, x1 + 7, y + asc + desc * .55], radius=6, fill=PAL.get(hi_color, hi_color))
        d.text((x, y), s, font=f, fill=PAL.get(ink, ink)); n += len(s) + 1
    return out


def ransom(text, size=150, seed=0, gap=6):
    """A word in ransom letters: one slip per character, rotating faces, papers and inks. Returns [(sprite, dx, dy, rot)],
    dx/dy relative to the word's centre."""
    r = np.random.default_rng(seed); faces = ['poster', 'fat', 'serif', 'bebas', 'dm']
    looks = [('card', 'ink'), ('ink', 'card'), ('mustard', 'ink'), ('ochre', 'white'), ('white', 'ink'), ('teal', 'white'), ('yellow', 'ink')]
    parts = []; x = 0
    for i, ch in enumerate(text):
        if ch == ' ': x += size * .38; continue
        fc = faces[(i + seed) % len(faces)]; pp, ik = looks[(i * 3 + seed) % len(looks)]
        s = slip(ch, fc, size * float(r.uniform(.9, 1.08)), pp, ik, pad=(round(size * .16), round(size * .04)), seed=seed * 31 + i, spacing=1.0)
        parts.append([s, x + s.width / 2, float(r.uniform(-size * .05, size * .05)), float(r.uniform(-6, 6))]); x += s.width - 12 + gap
    return [(s, cx - x / 2, dy, rot) for s, cx, dy, rot in parts]


def canvas(w, h, ss=3):
    """A transparent drawing surface at ss times the size; finish() scales it down (smooth edges) and returns the sprite."""
    im = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), ss


def finish(im, ss=3, margin=9, seed=0):
    return cutout(im.resize((im.width // ss, im.height // ss), Image.LANCZOS), margin, seed)


def hatch(im, box, ss, step=9, color=(34, 28, 23, 70), width=1):
    """Engraver's diagonal lines over an area, clipped to what is already drawn there."""
    x0, y0, x1, y1 = [int(v * ss) for v in box]; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(-(y1 - y0), x1 - x0, step * ss): d.line([(x0 + k, y1), (x0 + k + (y1 - y0), y0)], fill=color, width=width * ss)
    lay.putalpha(ImageChops.multiply(lay.split()[3], im.split()[3])); im.alpha_composite(lay)
