"""Painted reel: a fixed post header, one continuous shot of paintings that melt into each other, karaoke captions.

  python ads/engine/painted.py build <ad_dir> [name] [--from 12.0 --to 20.0] [--draft]   -> out/<name>_share.mp4
  python ads/engine/painted.py sound <ad_dir> [name]                 only the sound again (new music level), over out/picture.mp4
  python ads/engine/painted.py quad  <painting.png> [debug.jpg]     find the blank white area (canvas, phone screen)
  python ads/engine/painted.py still <ad_dir> <seconds> <out.jpg>   one frame, for a look
  python ads/engine/painted.py grid  <painting.png> <out.jpg> [quad json]   a labelled grid, to read corners off by eye

The look is measured from the reference reel (see ads/PAINTED_STYLE.md):
  header    top 17.5% of the frame (336 of 1920 rows), black, a post card: avatar, name, handle, two lines of text.
            It never changes. It is the Context beat of the hook: it says what the video is about from frame 0.
  picture   1080x1584 underneath. One painting per clause, each a literal picture of the words being said.
            Never a hard cut: a painting drifts for 1.5 to 3 seconds (a 2.5D camera move from a depth map), then
            melts into the next one over about 0.7 seconds.
  captions  centred at 63% of the frame height, heavy sans capitals, 1 to 4 words a card, the word being spoken
            in yellow-green (#DDF01C), dark outline.
  sound     a calm narrator, clean (no radio effect), and a quiet real music bed that lifts when the product arrives.

script.json (on top of what vo.py reads):
  "header": {"avatar": "assets/logo.png", "name": "Stradvert", "handle": "stradvert.org", "text": ["line", "line"]}
  "keys":   [{"id": "k01", "img": "keys/k01.png", "line": "hook1", "word": "lie", "nth": 1, "move": "in",
              "paste": [{"img": "assets/x.jpg", "quad": [[x, y] * 4], "fit": "contain", "bg": [255, 255, 255]}]}]
            line/word = when the painting arrives (the start of a line, or a word inside it).
            move = in, out, left, right, up, down. quad = corners (top-left, top-right, bottom-right, bottom-left)
            as fractions of the painting, from `painted.py quad` (blank white areas) or read off `painted.py grid`.
            paste extras: crop [x0, y0, x1, y1] in pixels of the image, anchor "top", shade (0 = flat like a lit
            screen, .55 = takes the painted light), keep [x0, y0, x1, y1] (a finger over the screen stays on top),
            and no "img" at all = a plain fill of "bg" (a blank canvas to mount strips on).
  "music":  {"file": "ads/music/x.mp3", "start": 20, "gain": -25, "lift": {"line": "reveal", "db": 7}, "duck": 7}
            gain = dB against the voice. lift = it comes up from that line on. duck = dB it dips while the voice speaks.

Paintings come from ads/engine/paint.py (an open model run locally). Anything that has to be believed (a dashboard,
the website, a frame from a street ad) is a real image pasted into the painting, never painted.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get('AD_MODELS', os.path.expanduser('~/.cache/ad-models'))
FONTS = os.environ.get('AD_FONTS', os.path.expanduser('~/.cache/ad-fonts'))
W, H, FPS = 1080, 1920, 30
HEAD = 336                    # the header band: 17.5% of the frame
PW, PH = W, H - HEAD          # the picture
S = 1.22                      # paintings are kept this much larger than the picture, so the camera has room to move
HI = (221, 240, 28)           # the caption highlight, measured from the reference


def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), int(size))
def smooth(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


# ---- header --------------------------------------------------------------------------------------------------------
def header(cfg, ad):
    """The post card across the top. Our own name and site: no borrowed account, no verified tick."""
    h = cfg['header']; im = Image.new('RGB', (W, HEAD), (0, 0, 0)); d = ImageDraw.Draw(im)
    av = Image.open(os.path.join(ad, h['avatar'])).convert('RGB'); z = float(h.get('avatar_zoom', 1.0)); cw = int(av.width / z); o = (av.width - cw) // 2
    av = av.crop((o, o, o + cw, o + cw)).resize((96, 96), Image.LANCZOS)
    m = Image.new('L', (96 * 4, 96 * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, 96 * 4 - 1, 96 * 4 - 1], fill=255); im.paste(av, (24, 82), m.resize((96, 96), Image.LANCZOS))
    d.text((140, 92), h['name'], font=font('Inter_wght_700.ttf', 28), fill=(231, 233, 234))
    d.text((140, 132), h['handle'], font=font('Inter_wght_400.ttf', 25), fill=(113, 118, 123))
    f = font('Inter_wght_400.ttf', 44)
    for i, line in enumerate(h['text'][:2]): d.text((24, 204 + i * 60), line, font=f, fill=(231, 233, 234))
    return np.asarray(im)


# ---- depth ---------------------------------------------------------------------------------------------------------
_D = {}


def depth(rgb):
    """Near = 1, far = 0, from Depth Anything V2 small (Apache 2.0), run locally. Drives the 2.5D camera."""
    import cv2, onnxruntime as ort
    if 'm' not in _D: _D['m'] = ort.InferenceSession(os.path.join(MODELS, 'depth-anything-v2-small', 'model.onnx'), providers=['CPUExecutionProvider'])
    x = cv2.resize(rgb, (518, 756), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = _D['m'].run(None, {_D['m'].get_inputs()[0].name: x})[0][0]
    lo, hi = np.percentile(d, 1), np.percentile(d, 99); return np.clip((d - lo) / (hi - lo + 1e-6), 0, 1).astype(np.float32)


# ---- real images inside the painting ---------------------------------------------------------------------------------
def find_quad(rgb, debug=None):
    """The blank white area a painting leaves for a real image (a canvas, a phone screen): its four corners as
    fractions of the picture, top-left first, clockwise."""
    import cv2
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); m = ((hsv[..., 2] > 205) & (hsv[..., 1] < 45)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    if n < 2: return None
    hh, ww = m.shape; best = max(range(1, n), key=lambda i: st[i, cv2.CC_STAT_AREA] * (1 - .6 * abs(cen[i][0] / ww - .5)))
    cnt = max(cv2.findContours((lab == best).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea); hull = cv2.convexHull(cnt)
    q = None
    for eps in np.linspace(.01, .12, 23):
        a = cv2.approxPolyDP(hull, eps * cv2.arcLength(hull, True), True)
        if len(a) == 4: q = a[:, 0, :].astype(np.float32); break
    if q is None: q = cv2.boxPoints(cv2.minAreaRect(hull)).astype(np.float32)
    c = q.mean(0); q = np.array(sorted(q, key=lambda p: np.arctan2(p[1] - c[1], p[0] - c[0])))      # clockwise from the top-left
    q = np.roll(q, -int(np.argmin(q.sum(1))), 0)
    if debug:
        v = rgb.copy(); cv2.polylines(v, [q.astype(np.int32)], True, (255, 0, 80), 5)
        for i, p in enumerate(q): cv2.putText(v, str(i), tuple(int(x) for x in p), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 90, 255), 4)
        Image.fromarray(v).save(debug, quality=88)
    return [[round(float(x) / ww, 4), round(float(y) / hh, 4)] for x, y in q]


def paste(base, src, quad, fit='contain', bg=(255, 255, 255), inset=.012, shade=.55, anchor='center', keep=None):
    """A real image laid into the painting, in perspective, keeping some of the painted light so it sits in the scene.
    keep = a box (fractions) where painted skin stays on top: a finger that crosses the screen is not covered."""
    import cv2
    hh, ww = base.shape[:2]; q = np.array(quad, np.float32) * [ww, hh]; c = q.mean(0); q = (c + (q - c) * (1 - inset)).astype(np.float32)
    tw = int(max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3]))); th = int(max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])))
    s = Image.fromarray(src); k = (max if fit == 'cover' else min)(tw / s.width, th / s.height); s = s.resize((max(1, int(s.width * k)), max(1, int(s.height * k))), Image.LANCZOS)
    card = Image.new('RGB', (tw, th), tuple(bg))
    card.paste(s, ((tw - s.width) // 2, 0 if anchor == 'top' else (th - s.height) // 2))                             # cover: the overflow is cut. contain: bg shows
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [tw, 0], [tw, th], [0, th]]), q)
    warped = cv2.warpPerspective(np.asarray(card), M, (ww, hh), flags=cv2.INTER_LINEAR); mask = cv2.warpPerspective(np.full((th, tw), 255, np.uint8), M, (ww, hh))
    mask = cv2.GaussianBlur(mask, (0, 0), 1.2).astype(np.float32)[..., None] / 255
    if keep:
        x0, y0, x1, y1 = (np.array(keep) * [ww, hh, ww, hh]).astype(int); reg = base[y0:y1, x0:x1].astype(np.int32)
        skin = cv2.morphologyEx((((reg[..., 0] - reg[..., 1]) > 38) & (reg[..., 0] > 110)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(skin, 8)
        if n > 1: skin = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)          # the finger is the one big piece: specks are not skin
        skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
        mask[y0:y1, x0:x1, 0] *= 1 - cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 1.6)
    lum = cv2.GaussianBlur(cv2.cvtColor(base, cv2.COLOR_RGB2GRAY), (0, 0), 6).astype(np.float32); inside = mask[..., 0] > .5
    light = np.clip(lum / (np.percentile(lum[inside], 90) + 1e-6), .72, 1.04)[..., None] if inside.any() else 1.0
    out = warped.astype(np.float32) * (1 - shade + shade * light)
    return np.clip(base * (1 - mask) + out * mask, 0, 255).astype(np.uint8), (mask[..., 0] > .5)


# ---- one painting and its camera -------------------------------------------------------------------------------------
MOVES = dict(inn=(1.07, 1.19, 0, 0, 0, 0), out=(1.19, 1.08, 0, 0, 0, 0), left=(1.10, 1.15, 34, 0, -34, 0), right=(1.10, 1.15, -34, 0, 34, 0),
             up=(1.10, 1.15, 0, 30, 0, -30), down=(1.10, 1.15, 0, -30, 0, 30))


class Key:
    def __init__(s, ad, k, draft=False):
        import cv2
        s.id = k['id']; im = Image.open(os.path.join(ad, k['img'])).convert('RGB'); a = PW / PH
        if im.width / im.height > a: cw = int(im.height * a); im = im.crop(((im.width - cw) // 2, 0, (im.width - cw) // 2 + cw, im.height))
        else: ch = int(im.width / a); im = im.crop((0, (im.height - ch) // 2, im.width, (im.height - ch) // 2 + ch))
        s.sw, s.sh = int(PW * S), int(PH * S); raw = np.asarray(im); big = np.asarray(im.resize((s.sw, s.sh), Image.LANCZOS))
        big = cv2.addWeighted(big, 1.35, cv2.GaussianBlur(big, (0, 0), 2.0), -.35, 0)                  # a little bite back after the enlargement
        d = cv2.resize(depth(raw), (s.sw, s.sh), interpolation=cv2.INTER_CUBIC)
        for p in k.get('paste', []):
            src = np.asarray(Image.open(os.path.join(ad, p['img'])).convert('RGB')) if p.get('img') else np.full((8, 8, 3), p.get('bg', (255, 255, 255)), np.uint8)   # no img: a plain fill
            if p.get('crop'): x0, y0, x1, y1 = p['crop']; src = src[y0:y1, x0:x1]
            big, m = paste(big, src, p['quad'], p.get('fit', 'contain' if p.get('img') else 'cover'), p.get('bg', (255, 255, 255)), p.get('inset', .012), p.get('shade', .55), p.get('anchor', 'center'), p.get('keep'))
            d[m] = float(np.median(d[m]))                                                                # a real image stays flat: it moves as one piece
        s.img = big; s.depth = cv2.GaussianBlur(d, (0, 0), 9); s.move = MOVES['inn' if k.get('move', 'in') == 'in' else k['move']]; s.par = float(k.get('parallax', 1.0))
        yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32); s.gx = xx - PW / 2; s.gy = yy - PH / 2

    def view(s, u, t=0.0):
        """The picture at progress u (0 = the painting arrives, 1 = it has gone). Near things move more than far ones:
        they grow faster on a push-in and slide further on a pan, as they would past a real camera."""
        import cv2
        u = float(u); z0, z1, ax, ay, bx, by = s.move; e = u * u * (3 - 2 * u) * .3 + u * .7                           # mostly steady, eased a touch at the ends
        z = z0 + (z1 - z0) * e; ox = ax + (bx - ax) * e; oy = ay + (by - ay) * e; cx = s.sw / 2 + ox; cy = s.sh / 2 + oy
        mx = cx + s.gx * (S / z); my = cy + s.gy * (S / z)
        u = float(u); dv = (cv2.remap(s.depth, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - .5) * s.par
        k = 1 + 1.7 * dv * (z / ((z0 + z1) / 2) - 1)                                                       # no distortion at the middle of the move
        mx = cx + (mx - cx) / k + dv * 1.5 * (bx - ax) * (e - .5); my = cy + (my - cy) / k + dv * 1.5 * (by - ay) * (e - .5)
        mx = mx + 1.5 * np.sin(s.gy * .011 + t * 1.3); my = my + 1.5 * np.sin(s.gx * .009 + t * 1.1 + 1.7)   # the paint breathes
        return cv2.remap(s.img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def noise(seed, cells=5, ch=1):
    """Smooth random field over the picture, 0 to 1."""
    import cv2
    r = np.random.default_rng(seed); out = [cv2.resize(r.random((int(cells * PH / PW) + 2, cells + 2)).astype(np.float32), (PW, PH), interpolation=cv2.INTER_CUBIC) for _ in range(ch)]
    return np.clip(out[0], 0, 1) if ch == 1 else np.stack(out, -1)


_F = {}


def melt(a, b, w, seed, push=70.0):
    """Painting a becomes painting b: both are pulled along the same slow current while b soaks through in patches."""
    import cv2
    if seed not in _F:
        if len(_F) > 3: _F.clear()
        _F[seed] = ((noise(seed, 4, 2) - .5) * 2, noise(seed + 99, 6))
    F, N = _F[seed]; yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32); w = float(w); e = float(smooth(w)); push = np.float32(push)
    a2 = cv2.remap(a, (xx + F[..., 0] * push * e).astype(np.float32), (yy + F[..., 1] * push * e).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    b2 = cv2.remap(b, (xx - F[..., 0] * push * (1 - e)).astype(np.float32), (yy - F[..., 1] * push * (1 - e)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    band = .5; al = smooth((w - N * (1 - band)) / band)[..., None]
    return (a2 * (1 - al) + b2 * al).astype(np.uint8)


# ---- captions --------------------------------------------------------------------------------------------------------
def cards(cfg, words, lead):
    """1 to 3 words a card, breaking at punctuation. Each word knows when it is spoken."""
    out = []; k = 0
    for L in cfg['lines']:
        n = len(L['show'].split()); ws = words[k:k + n]; k += n; cur = []
        for i, w in enumerate(ws):
            cur.append(w); txt = ' '.join(x['w'] for x in cur); nxt = ws[i + 1]['w'] if i + 1 < n else None
            if nxt is None or w['w'][-1] in ',.:;?!' or len(cur) >= 3 or len(txt) + 1 + len(nxt) > 16:
                out.append(dict(words=cur, t0=cur[0]['t0'] + lead, t1=cur[-1]['t1'] + lead + .35, last=nxt is None)); cur = []
    for a, b in zip(out, out[1:]): a['t1'] = min(a['t1'], b['t0'])
    return out


_C = {}


def caption(card, t, lead):
    """The card as an RGBA strip with the word being spoken in yellow-green."""
    ws = card['words']; act = -1 if card.get('all') else max([i for i, w in enumerate(ws) if w['t0'] + lead <= t + .02] or [0]); key = (id(card), act)
    if key in _C: return _C[key]
    toks = [w['w'].strip(',.:;!').upper() for w in ws]; size = 66; f = font('Montserrat_wght_800.ttf', size)
    while sum(f.getlength(x) for x in toks) + f.getlength(' ') * (len(toks) - 1) > W - 110: size -= 3; f = font('Montserrat_wght_800.ttf', size)
    sp = f.getlength(' '); tot = sum(f.getlength(x) for x in toks) + sp * (len(toks) - 1); hh = int(size * 1.9)
    sh = Image.new('L', (W, hh), 0); ds = ImageDraw.Draw(sh); im = Image.new('RGBA', (W, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = (W - tot) / 2; y = hh * .2
    for i, tok in enumerate(toks):
        ds.text((x, y + 5), tok, font=f, fill=200, stroke_width=9, stroke_fill=200)
        d.text((x, y), tok, font=f, fill=HI + (255,) if i == act or act < 0 else (255, 255, 255, 255), stroke_width=6, stroke_fill=(12, 12, 12, 255)); x += f.getlength(tok) + sp
    sh = sh.filter(ImageFilter.GaussianBlur(7)); back = Image.new('RGBA', (W, hh), (0, 0, 0, 0)); back.putalpha(sh.point(lambda v: int(v * .62))); out = np.asarray(Image.alpha_composite(back, im)).astype(np.float32)
    if len(_C) > 60: _C.clear()
    _C[key] = (out[..., :3], out[..., 3:] / 255); return _C[key]


# ---- the reel ----------------------------------------------------------------------------------------------------------
class Reel:
    def __init__(s, ad, draft=False):
        s.ad = ad; s.cfg = json.load(open(os.path.join(ad, 'script.json'))); vo = json.load(open(os.path.join(ad, 'vo', 'words.json')))
        s.lead = float(s.cfg.get('lead', .12)); s.dur = vo['duration'] + s.lead + float(s.cfg.get('tail', 1.3)); s.words = vo['words']; s.lines = {l['id']: l for l in vo['lines']}
        idx = {}; k = 0
        for L in s.cfg['lines']: n = len(L['show'].split()); idx[L['id']] = s.words[k:k + n]; k += n
        s.keys = []; s.t = []
        for kc in s.cfg['keys']:
            if kc.get('word'):
                hits = [w for w in idx[kc['line']] if w['w'].strip(',.:;?!').lower() == kc['word'].lower()]; t = hits[kc.get('nth', 1) - 1]['t0']
            else: t = s.lines[kc['line']]['t0']
            s.t.append(max(0.0, t + s.lead + float(kc.get('shift', -.1)))); s.keys.append(kc)
        s.t[0] = 0.0; s.K = [None] * len(s.keys); s.draft = draft
        s.d = [0.0] + [min(float(s.cfg.get('melt', .7)), .62 * min(s.t[i] - s.t[i - 1], (s.t[i + 1] if i + 1 < len(s.t) else s.dur) - s.t[i])) for i in range(1, len(s.t))]   # melt lengths
        s.head = header(s.cfg, ad); s.cards = cards(s.cfg, s.words, s.lead)
        if s.cfg.get('endcard'):                                                                          # the address stays up after the last word
            t = s.cards[-1]['t1'] = s.words[-1]['t1'] + s.lead + .15; s.cards.append(dict(words=[dict(w=x, t0=-9, t1=-9) for x in s.cfg['endcard'].split()], t0=t, t1=s.dur, last=True, all=True))
        r = np.random.default_rng(3); s.motes = r.random((46, 5)).astype(np.float32)

    def key(s, i):
        if s.K[i] is None:
            s.K[i] = Key(s.ad, s.keys[i], s.draft)
            for j in range(len(s.K)):
                if abs(j - i) > 2: s.K[j] = None                                                         # keep three paintings in memory, not thirty
        return s.K[i]

    def span(s, i):
        """When painting i is on screen: from the start of its melt in to the end of its melt out."""
        a = s.t[i] - s.d[i] / 2; b = (s.t[i + 1] + s.d[i + 1] / 2) if i + 1 < len(s.t) else s.dur
        return a, b

    def picture(s, t):
        i = max(j for j in range(len(s.t)) if s.t[j] - s.d[j] / 2 <= t)
        a, b = s.span(i); cur = s.key(i).view((t - a) / (b - a), t)
        if i > 0 and t < s.t[i] + s.d[i] / 2:                                                            # still arriving
            a0, b0 = s.span(i - 1); w = (t - (s.t[i] - s.d[i] / 2)) / s.d[i]
            return melt(s.key(i - 1).view((t - a0) / (b0 - a0), t), cur, w, 100 + i - 1)
        return cur

    def dust(s, pic, t):
        """A few motes drifting in the light, so even a still moment has life in it."""
        import cv2
        lay = np.zeros((PH // 4, PW // 4), np.float32)
        for x, y, r, v, ph in s.motes:
            px = (x * PW + 26 * np.sin(t * .5 + ph * 6.3)) % PW; py = (y * PH - t * (9 + 22 * v)) % PH
            cv2.circle(lay, (int(px / 4), int(py / 4)), 1 + int(r * 2), float(.5 + .5 * np.sin(t * 1.7 + ph * 9)) * .9, -1)
        lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.6), (PW, PH), interpolation=cv2.INTER_LINEAR)[..., None]
        return np.clip(pic + lay * np.float32([58, 54, 40]), 0, 255)

    def frame(s, t):
        f = np.zeros((H, W, 3), np.uint8); f[:HEAD] = s.head; pic = s.dust(s.picture(t).astype(np.float32), t)
        fade = min(1.0, (s.dur - t) / .35)                                                                # the last third of a second dips to black
        f[HEAD:] = (pic * fade).astype(np.uint8)
        for c in s.cards:
            if c['t0'] <= t < c['t1']:
                rgb, al = caption(c, t, s.lead); hh = rgb.shape[0]; y = int(H * .63 - hh * .52); reg = f[y:y + hh].astype(np.float32); f[y:y + hh] = (reg * (1 - al) + rgb * al).astype(np.uint8); break
        return f

    def render(s, out, t0=0.0, t1=None, crf=17):
        t1 = s.dur if t1 is None else min(t1, s.dur); n = int(round((t1 - t0) * FPS)); os.makedirs(os.path.dirname(out), exist_ok=True)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                              '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(s.frame(t0 + i / FPS).tobytes())
            if i % 150 == 0: print(f'  frame {i}/{n}', flush=True)
        p.stdin.close(); p.wait(); return out

    def marks(s):
        sc = {k['id']: round(min(s.dur - .5, s.t[i] + max(.25, ((s.t[i + 1] if i + 1 < len(s.t) else s.dur) - s.t[i]) * .55)), 2) for i, k in enumerate(s.keys)}
        json.dump(dict(lead=s.lead, duration=round(s.dur, 3), scenes=sc, keys=[dict(id=k['id'], t=round(t, 3), melt=round(d, 3)) for k, t, d in zip(s.keys, s.t, s.d)]),
                  open(os.path.join(s.ad, 'out', 'marks.json'), 'w'), indent=1)


# ---- sound -------------------------------------------------------------------------------------------------------------
def sound(reel, picture, out):
    """The narrator as recorded, a quiet real music bed underneath that lifts when the product arrives, mastered near -14 LUFS."""
    import soundfile as sf
    from scipy.signal import resample_poly
    SR = 48000; n = int(reel.dur * SR); v, sr = sf.read(os.path.join(reel.ad, 'vo', 'vo.wav'), dtype='float32'); v = resample_poly(v, SR, sr).astype(np.float32)
    voice = np.zeros(n, np.float32); a = int(reel.lead * SR); voice[a:a + len(v)] = v[:n - a]; mix = np.stack([voice, voice], 1)
    m = reel.cfg.get('music')
    if m:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(m.get('start', 0)), '-i', m['file'], '-t', str(reel.dur + 1), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
        mu = np.frombuffer(raw, np.float32).reshape(-1, 2)[:n]; mu = np.pad(mu, ((0, n - len(mu)), (0, 0))); mu = mu / (np.sqrt(np.mean(mu ** 2)) + 1e-9) * np.sqrt(np.mean(v[np.abs(v) > .01] ** 2))
        t = np.arange(n) / SR; g = np.full(n, float(m.get('gain', -25)), np.float32)
        if m.get('lift'): g += float(m['lift']['db']) * smooth((t - (reel.lines[m['lift']['line']]['t0'] + reel.lead - .6)) / 1.6)
        g += float(m.get('end', 5)) * smooth((t - (reel.dur - 1.6)) / .5)                               # it comes up as the voice finishes
        if m.get('duck'):                                                                               # the bed dips under the voice and comes back in the pauses
            from scipy.ndimage import maximum_filter1d, uniform_filter1d
            on = (maximum_filter1d(np.abs(voice), int(.12 * SR)) > .02).astype(np.float32); g -= float(m['duck']) * uniform_filter1d(on, int(.22 * SR))
        env = 10 ** (g / 20) * smooth(t / .8) * smooth((reel.dur - t) / .9); mix = mix + mu * env[:, None]
    tmp = out + '.wav'; sf.write(tmp, mix, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', picture, '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-movflags', '+faststart', '-shortest', out], check=True); os.remove(tmp); return out


def arg(flag, default=None): return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


def main():
    mode = sys.argv[1]
    if mode == 'grid':
        im = Image.open(sys.argv[2]).convert('RGB'); k = 1100 / max(im.size); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); d = ImageDraw.Draw(im)
        for i in range(21):
            v = i / 20; d.line([v * im.width, 0, v * im.width, im.height], fill=(255, 0, 255)); d.line([0, v * im.height, im.width, v * im.height], fill=(0, 255, 255))
            d.text((v * im.width + 2, 2), f'{v:.2f}', fill=(255, 255, 0)); d.text((2, v * im.height + 2), f'{v:.2f}', fill=(255, 255, 0))
        for q in (json.loads(sys.argv[4]) if len(sys.argv) > 4 else []):
            pts = [(x * im.width, y * im.height) for x, y in q]; d.line(pts + [pts[0]], fill=(255, 0, 0), width=3)
        im.save(sys.argv[3], quality=88); return
    if mode == 'quad':
        q = find_quad(np.asarray(Image.open(sys.argv[2]).convert('RGB')), sys.argv[3] if len(sys.argv) > 3 else None); print(json.dumps(q)); return
    ad = sys.argv[2]; reel = Reel(ad, '--draft' in sys.argv)
    if mode == 'still': Image.fromarray(reel.frame(float(sys.argv[3]))).save(sys.argv[4], quality=90); return
    name = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else os.path.basename(os.path.normpath(ad)).replace('-', '_')
    out = os.path.join(ad, 'out'); os.makedirs(out, exist_ok=True); reel.marks()
    for k, t, d in zip(reel.keys, reel.t, reel.d): print(f"  {k['id']:5s} {t:6.2f}s  melt {d:.2f}s  {k.get('line')} {k.get('word') or ''}")
    if arg('--from') is not None:
        reel.render(os.path.join(out, 'part.mp4'), float(arg('--from')), float(arg('--to', reel.dur)), crf=20); print('wrote', os.path.join(out, 'part.mp4')); return
    pic = os.path.join(out, 'picture.mp4')
    if mode != 'sound': reel.render(pic)                                                                 # `sound` re-mixes over the picture already rendered
    final = sound(reel, pic, os.path.join(out, name + '_share.mp4'))
    print('wrote', final, f'{reel.dur:.2f}s')


if __name__ == '__main__':
    main()
