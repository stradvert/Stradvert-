"""Painted reel: full-screen paintings, a straight cut on the spoken word, movement inside every scene, karaoke captions.

  python ads/engine/painted.py matte <ad_dir> [--force]             cut the main object out of each painting that asks for it
  python ads/engine/painted.py build <ad_dir> [name] [--draft] [--jobs 4]   -> out/<name>_share.mp4
  python ads/engine/painted.py sound <ad_dir> [name]                only the sound again, over out/picture.mp4
  python ads/engine/painted.py still <ad_dir> <seconds> <out.jpg>   one frame, for a look
  python ads/engine/painted.py strip <ad_dir> <t0> <t1> <n> <out.jpg>   n frames side by side: how a cut or a move reads
  python ads/engine/painted.py grid  <painting.png> <out.jpg> [quad json]   a labelled grid, to read corners off by eye
  python ads/engine/painted.py quad  <painting.png> [debug.jpg]     find a blank white area (canvas, phone screen)
  python ads/engine/painted.py morph <ad_dir>                       only for keys that ask for "in": {"type": "morph"}. Off by default

What Ryan has ruled on (18 Dec 2026), and what the engine does about it:
  no post header   "It looks like an ad inside an ad." The tweet-style card on top of the reference works for a faceless
                   quote page. With a brand logo and a URL in it, it reads as a sponsored link card. So the picture is
                   full screen. The two-line text overlay we put on the hook instead went as well ("take off the
                   text overlay in the hook"): no "title" unless he asks.
  transitions      Version one dissolved ("the transitions were really shit"). Version two morphed, pushed and whip panned
                   ("the transitions are even worse just make them simple"). So the default is a straight cut, on the
                   word the narrator says. No effect at all. The morph, push and whip code is still here, but a reel
                   only gets one if a key asks for it by name, and nobody should without Ryan asking first.
  movement inside  Every painting is split into the main object and the plate behind it (IS-Net and depth), so the camera
                   has real parallax and the object can move on its own (a hand lifts, balloons rise, a curtain opens).
                   Skies drift, gold glints, lights pulse, dust and blown sand cross the frame. This stays.
  proof that moves Real screenshots arrive when the narrator gets to them, tile by tile, the site scrolls inside the
                   phone, and the number being said gets ringed. They are unedited crops, never painted, never run
                   through a model. A page inside a phone is on from the first frame after the cut ("on": -0.4).

script.json (on top of what vo.py reads):
  "root": ".."                                                      where keys/, assets/ and out/cache live, if not in this folder.
                                                                    variants.py sets it: one body, three hooks, one set of paintings
  "title": {"text": ["line", "(line)"], "until": "name"}            optional text overlay for the hook. Ryan took it off: leave it out
  "keys":  [{"id": "k02", "img": "keys/k02.png", "p": "what the painting shows",
             "line": "hook1", "word": "and", "nth": 1,              when it arrives: the start of a line, or a word inside it
             "cam": {"from": [.5, .52, 1.04], "to": [.5, .47, 1.16]},   centre x, centre y (fractions of the painting), zoom
                                                                     (1 = the painting's height fills the frame)
             "fg": {"sal": .5, "depth": .55, "fill": false, "box": [x0, y0, x1, y1], "par": 1.4, "grow": 15,
                    "anim": {"move": {"from": [0, .03], "to": [0, 0], "ease": "out"}, "sway": {"deg": .8, "period": 3, "pivot": [.5, .9]}}},
             "sky": {"v": 14, "thr": .05, "below": .6},             the sky drifts, working pixels a second
             "glints": 10, "sand": true, "glow": [{"at": [.3, .1], "r": .1, "rgb": [255, 236, 170], "amp": .2}],
             "in": {"type": "cut"},                                 the default. "morph" | "push" | "whip" exist, Ryan rejected them
             "paste": [{"img": "assets/x.jpg", "quad": [[x, y] * 4], "fit": "contain", "bg": [255, 255, 255],
                        "on": {"word": "few"} | 0.4, "appear": "fade" | "pop" | "wipe",
                        "scroll": {"from": 0, "to": .3, "t": [.3, 2.2]}, "head": {"img": "assets/top.png", "rows": 195},
                        "ring": [{"box": [x0, y0, x1, y1], "on": {"word": "euros"}}]}]}]
           ring box = fractions of the real image (after crop), not of the painting. head = rows of an image that stay put
           at the top while the page scrolls (a site's own sticky bar).
           quad = corners (top-left, top-right, bottom-right, bottom-left) as fractions of the painting, read off
           `painted.py grid`. paste extras as before: crop, anchor "top", shade, keep, inset, and "gen": "tv".
  "music": {"file": "ads/music/x.mp3", "start": 20, "gain": -25, "lift": {"line": "reveal", "db": 7}, "duck": 7}

Models, all open and all run on this machine (ads/setup.sh fetches them): Depth Anything V2 small (Apache 2.0),
IS-Net general use (Apache 2.0), Real-ESRGAN general x4v3 (BSD 3), SDXL Lightning 2 step int8 (openrail++).
Anything that has to be believed is a real image pasted into the painting, never painted, and never run through a model.
"""
import hashlib, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get('AD_MODELS', os.path.expanduser('~/.cache/ad-models'))
FONTS = os.environ.get('AD_FONTS', os.path.expanduser('~/.cache/ad-fonts'))
W, H, FPS = 1080, 1920, 30
HI = (221, 240, 28)                 # the caption highlight, measured from the reference
RED = (229, 52, 42)                 # the marker that rings a number
AZ, AT = .6, .7                     # how much harder near things grow on a push-in, and slide on a pan, than far ones
MW, MH = 704, 1280                  # the size the in-between paintings are made at (the painter needs both sides to divide by 32)
MT = (.18, .36, .48, .56, .66, .82)  # where between painting a and painting b each in-between sits
STYLE = 'surrealist oil painting, 1970s science fiction paperback cover illustration, hazy desert, muted ochre and dusty teal palette, matte oil on canvas'
CAP_Y = .70                         # captions sit here (fraction of the frame height): low enough to leave the middle for the proof


def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), int(size))
def smooth(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def norm(w): return w.strip(',.:;?!').lower()


# ---- the models ----------------------------------------------------------------------------------------------------
_M = {}


def net(rel):
    import onnxruntime as ort
    if rel not in _M:
        so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('AD_THREADS', '0'))
        _M[rel] = ort.InferenceSession(os.path.join(MODELS, rel), so, providers=['CPUExecutionProvider'])
    return _M[rel]


def depth(rgb):
    """Near = 1, far = 0, from Depth Anything V2 small. Drives the camera's parallax."""
    import cv2
    m = net('depth-anything-v2-small/model.onnx'); x = cv2.resize(rgb, (518, 756), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = m.run(None, {m.get_inputs()[0].name: x})[0][0]
    lo, hi = np.percentile(d, 1), np.percentile(d, 99); return np.clip((d - lo) / (hi - lo + 1e-6), 0, 1).astype(np.float32)


def salient(rgb):
    """What stands out in the picture, 0 to 1, from IS-Net."""
    import cv2
    m = net('isnet/isnet-general-use.onnx'); x = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 - .5
    o = m.run(None, {m.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]; o = (o - o.min()) / (o.max() - o.min() + 1e-6)
    return cv2.resize(o, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)


def spread(img, known):
    """Everything outside `known` filled with what is around it, smoothly: the picture blurred wider and wider until the gap is covered."""
    import cv2
    k = known.astype(np.float32); a = img.astype(np.float32) * k[..., None]; lv = [(a, k)]
    while min(lv[-1][1].shape) > 8:
        a, k = lv[-1]; sz = (max(1, a.shape[1] // 2), max(1, a.shape[0] // 2)); lv.append((cv2.resize(a, sz, interpolation=cv2.INTER_AREA), cv2.resize(k, sz, interpolation=cv2.INTER_AREA)))
    a, k = lv[-1]; cur = a / np.maximum(k, 1e-4)[..., None]
    for a, k in reversed(lv[:-1]):
        up = cv2.resize(cur, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR); w = np.clip(k * 4, 0, 1)[..., None]; cur = a / np.maximum(k, 1e-4)[..., None] * w + up * (1 - w)
    return cur


def enlarged(ad, rel):
    """The painting at twice its size with its edges kept sharp (Real-ESRGAN), so it can fill the screen. Kept in out/cache."""
    import cv2
    src = os.path.join(ad, rel); tag = hashlib.md5(open(src, 'rb').read()).hexdigest()[:10]; fn = os.path.join(ad, 'out', 'cache', f'x2_{tag}.png')
    if not os.path.exists(fn):
        rgb = np.asarray(Image.open(src).convert('RGB')); os.makedirs(os.path.dirname(fn), exist_ok=True)
        if os.path.exists(os.path.join(MODELS, 'realesr', 'realesr-general-x4v3.onnx')):
            m = net('realesr/realesr-general-x4v3.onnx'); o = m.run(None, {m.get_inputs()[0].name: rgb.astype(np.float32).transpose(2, 0, 1)[None] / 255})[0][0].transpose(1, 2, 0)
            o = cv2.resize(np.clip(o * 255, 0, 255).astype(np.uint8), (rgb.shape[1] * 2, rgb.shape[0] * 2), interpolation=cv2.INTER_AREA)
        else:
            o = cv2.resize(rgb, (rgb.shape[1] * 2, rgb.shape[0] * 2), interpolation=cv2.INTER_LANCZOS4); o = cv2.addWeighted(o, 1.35, cv2.GaussianBlur(o, (0, 0), 2.0), -.35, 0)
        Image.fromarray(o).save(fn)
    return np.asarray(Image.open(fn).convert('RGB'))


def matte(ad, k, force=False):
    """The main object of a painting as a soft cut-out, keys/<id>_fg.png: what stands out, plus what is near."""
    import cv2
    fn = os.path.join(ad, 'keys', k['id'] + '_fg.png'); sp = k['fg']
    if os.path.exists(fn) and not force: return fn
    rgb = np.asarray(Image.open(os.path.join(ad, k['img'])).convert('RGB')); hh, ww = rgb.shape[:2]; a = np.zeros((hh, ww), np.float32)
    if sp.get('sal') is not None: a = np.maximum(a, np.clip((salient(rgb) - sp['sal']) / .25 + .5, 0, 1))
    if sp.get('depth') is not None: a = np.maximum(a, np.clip((cv2.resize(depth(rgb), (ww, hh), interpolation=cv2.INTER_CUBIC) - sp['depth']) / .08 + .5, 0, 1))
    if sp.get('box'): x0, y0, x1, y1 = (np.array(sp['box']) * [ww, hh, ww, hh]).astype(int); m = np.zeros_like(a); m[y0:y1, x0:x1] = 1; a *= m
    for b in sp.get('cut', []): x0, y0, x1, y1 = (np.array(b) * [ww, hh, ww, hh]).astype(int); a[y0:y1, x0:x1] = 0
    hard = cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8); keep = np.zeros_like(hard)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > float(sp.get('min', .002)) * hh * ww: keep[lab == i] = 1                # specks are not the object
    if sp.get('fill'):                                                                                      # a frame keeps its canvas
        cs, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(keep, cs, -1, 1, -1); a = np.maximum(a, keep)
    a = a * cv2.dilate(keep, np.ones((7, 7), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 1.0)
    Image.fromarray((a * 255).astype(np.uint8)).save(fn); return fn


# ---- real images inside the painting ---------------------------------------------------------------------------------
def find_quad(rgb, debug=None):
    """The blank white area a painting leaves for a real image: its four corners as fractions, top-left first, clockwise."""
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
    c = q.mean(0); q = np.array(sorted(q, key=lambda p: np.arctan2(p[1] - c[1], p[0] - c[0]))); q = np.roll(q, -int(np.argmin(q.sum(1))), 0)
    if debug:
        v = rgb.copy(); cv2.polylines(v, [q.astype(np.int32)], True, (255, 0, 80), 5); Image.fromarray(v).save(debug, quality=88)
    return [[round(float(x) / ww, 4), round(float(y) / hh, 4)] for x, y in q]


class Paste:
    """A real image laid into the painting in perspective, keeping some of the painted light so it sits in the scene.
    It can arrive when a word is said, scroll, and have a number ringed. The pixels of the image are never altered."""

    def __init__(s, reel, ki, p, base, t_arr, t_out=None, hold=False):
        import cv2
        hh, ww = base.shape[:2]; q = np.array(p['quad'], np.float32) * [ww, hh]; c = q.mean(0); q = (c + (q - c) * (1 - p.get('inset', .012))).astype(np.float32); s.q = q
        s.tw = int(max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3]))); s.th = int(max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])))
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 4, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 4, [ww, hh]); s.box = (int(x0), int(y0), int(x1), int(y1))
        pad = 90 if p.get('ring') else 0; s.rbox = (max(0, int(x0) - pad), max(0, int(y0) - pad), min(ww, int(x1) + pad), min(hh, int(y1) + pad))   # a ring may run past the image
        s.M = cv2.getPerspectiveTransform(np.float32([[0, 0], [s.tw, 0], [s.tw, s.th], [0, s.th]]), (q - [x0, y0]).astype(np.float32)); bw, bh = int(x1 - x0), int(y1 - y0)
        m = cv2.GaussianBlur(cv2.warpPerspective(np.full((s.th, s.tw), 255, np.uint8), s.M, (bw, bh)), (0, 0), 1.6).astype(np.float32) / 255
        v = cv2.warpPerspective(np.tile(np.linspace(0, 1, s.th, dtype=np.float32)[:, None], (1, s.tw)), s.M, (bw, bh)); s.v = v[..., None]     # top to bottom, for a wipe
        reg = base[y0:y1, x0:x1]
        if p.get('keep'):                                                    # a finger that crosses the screen stays on top
            kx0, ky0, kx1, ky1 = (np.array(p['keep']) * [ww, hh, ww, hh]).astype(int) - [x0, y0, x0, y0]; r = reg[ky0:ky1, kx0:kx1].astype(np.int32)
            skin = cv2.morphologyEx((((r[..., 0] - r[..., 1]) > 38) & (r[..., 0] > 110)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((17, 17), np.uint8))
            n, lab, st, _ = cv2.connectedComponentsWithStats(skin, 8)
            if n > 1: skin = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
            skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)); m[ky0:ky1, kx0:kx1] *= 1 - cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 3.0)
        lum = cv2.GaussianBlur(cv2.cvtColor(reg, cv2.COLOR_RGB2GRAY), (0, 0), 12).astype(np.float32); inside = m > .5; sh = float(p.get('shade', .55))
        light = np.clip(lum / (np.percentile(lum[inside], 90) + 1e-6), .72, 1.04) if inside.any() else np.ones_like(lum)
        s.mask = m[..., None]; s.shade = (1 - sh + sh * light)[..., None].astype(np.float32); s.gen = p.get('gen'); s.alpha = float(p.get('alpha', 1.0))
        s.bg = tuple(p.get('bg', (255, 255, 255))); s.anchor = p.get('anchor', 'center'); s.fit = p.get('fit', 'contain' if p.get('img') else 'cover'); s.scroll = p.get('scroll')
        if p.get('img'):
            src = Image.open(os.path.join(reel.root, p['img'])).convert('RGB')
            if p.get('crop'): src = src.crop(tuple(p['crop']))
        else: src = Image.new('RGB', (8, 8), s.bg)
        if s.scroll:                                                         # as wide as the card: the rest runs off the bottom
            s.tall = np.asarray(src.resize((s.tw, max(s.th, int(src.height * s.tw / src.width))), Image.LANCZOS)); s.head = None; s.place = (0, 0, s.tw, s.tall.shape[0])
            if p.get('head'):                                                # the site's own top bar stays put while the page moves under it
                hd = Image.open(os.path.join(reel.root, p['head']['img'])).convert('RGB'); hd = hd.crop((0, 0, hd.width, int(p['head']['rows']))); s.head = np.asarray(hd.resize((s.tw, max(1, int(hd.height * s.tw / hd.width))), Image.LANCZOS))
        else:
            k = (max if s.fit == 'cover' else min)(s.tw / src.width, s.th / src.height); src = src.resize((max(1, int(src.width * k)), max(1, int(src.height * k))), Image.LANCZOS)
            ox, oy = (s.tw - src.width) // 2, 0 if s.anchor == 'top' else (s.th - src.height) // 2; s.place = (ox, oy, src.width, src.height)
            card = Image.new('RGB', (s.tw, s.th), s.bg); card.paste(src, (ox, oy)); s.flat = np.asarray(card)
        s.t_on = reel.when(p.get('on'), ki, t_arr + .02); s.dur = float(p.get('dur', .28)); s.appear = p.get('appear', 'fade'); s.t_arr = t_arr
        # A morph drags every pixel along with it, and a real number must never be seen bent. So a real image comes on once the
        # painting has landed, and is gone before the painting starts to change.
        if hold: s.t_on = max(s.t_on, t_arr)
        s.t_out = t_out
        s.rings = [dict(box=r['box'], t=reel.when(r.get('on'), ki, s.t_on + .4), rgb=tuple(r.get('rgb', RED))) for r in p.get('ring', [])]; s.state = None

    def card(s, off, vel):
        import cv2
        if not s.scroll: return s.flat
        c = s.tall[int(off):int(off) + s.th].copy()
        if vel > 5: c = cv2.blur(c, (1, int(min(vel * .4, 36)) | 1))           # a page that is moving smears a little along the way it moves
        if s.head is not None: c[:s.head.shape[0]] = s.head
        return c

    def offset(s, t):
        if not s.scroll: return 0.0
        sc = s.scroll; u = float(smooth((t - s.t_arr - sc['t'][0]) / (sc['t'][1] - sc['t'][0]))); return round((sc.get('from', 0) + (sc['to'] - sc.get('from', 0)) * u) * (s.tall.shape[0] - s.th))

    def apply(s, img, t):
        """Lay it into img (the layer it sits on) for time t."""
        import cv2
        a = float(smooth((t - s.t_on) / s.dur)); x0, y0, x1, y1 = s.box; o = 1.0 if s.t_out is None else float(smooth((s.t_out - t) / .22))
        if a <= 0 or o <= 0: return
        if s.gen == 'tv':                                                    # an old screen: snow and a rolling bar, added to what is painted
            rng = np.random.default_rng(int(t * FPS)); n = cv2.resize(rng.random((s.th // 7 + 1, s.tw // 7 + 1)).astype(np.float32), (s.tw, s.th), interpolation=cv2.INTER_NEAREST)
            yy = (np.arange(s.th, dtype=np.float32) / s.th)[:, None]; bar = np.exp(-((yy - (t * .42) % 1.3 + .15) ** 2) / (2 * .06 ** 2))
            lum = (.30 * n + .55 * bar + .10 * (np.sin(yy * s.th * .8) > 0)) * (.85 + .15 * math.sin(t * 23)); c = (lum[..., None] * np.float32([150, 235, 215])).astype(np.uint8)
            wp = cv2.warpPerspective(c, s.M, (x1 - x0, y1 - y0)).astype(np.float32); reg = img[y0:y1, x0:x1].astype(np.float32)
            img[y0:y1, x0:x1] = np.clip(reg + wp * s.mask * (a * s.alpha * o), 0, 255).astype(np.uint8); return
        off = s.offset(t); vel = abs(off - s.offset(t - 1 / FPS)); pop = round(a, 2) if s.appear == 'pop' and a < 1 else 1.0; st = (off, vel, pop); M = s.M
        if st != s.state:
            if pop < 1:                                                      # it lands a little small and settles
                g = .86 + .14 * (1 - (1 - pop) ** 3) + .05 * math.sin(pop * math.pi) * (1 - pop); cx, cy = s.tw / 2, s.th / 2; M = s.M @ np.float64([[g, 0, cx * (1 - g)], [0, g, cy * (1 - g)], [0, 0, 1]])
            s.warp = cv2.warpPerspective(s.card(off, vel), M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) * s.shade; s.state = st
        m = s.mask * (smooth((a * 1.3 - s.v) / .3) if s.appear == 'wipe' else a) * (s.alpha * o)
        img[y0:y1, x0:x1] = np.clip(img[y0:y1, x0:x1] * (1 - m) + s.warp * m, 0, 255).astype(np.uint8)
        if s.rings and o < 1: rx0, ry0, rx1, ry1 = s.rbox; under = img[ry0:ry1, rx0:rx1].astype(np.float32)
        for r in s.rings:                                                    # a marker ring, drawn round the number as it is said. It sits on top, so it may run past the image
            pr = float(np.clip((t - r['t']) / .38, 0, 1)) * (a > .6)
            if pr <= 0: continue
            ox, oy, iw, ih = s.place; bx0, by0, bx1, by1 = np.array(r['box']) * [iw, ih, iw, ih] + [ox, oy, ox, oy]; cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2 - off
            rx, ry = (bx1 - bx0) * .62 + 6, (by1 - by0) * .78 + 6; an = np.linspace(-2.4, -2.4 + 2 * np.pi * 1.07 * pr, max(3, int(80 * pr))); wob = 1 + .04 * np.sin(an * 2.3 + 1.1)
            pts = np.stack([cx + rx * wob * np.cos(an), cy + ry * wob * np.sin(an) + 3 * np.sin(an * .5)], 1).astype(np.float32)
            pts = cv2.perspectiveTransform(pts[None], s.M)[0] + [x0, y0]
            cv2.polylines(img, [pts.astype(np.int32)], False, r['rgb'], int(np.clip(min(s.tw, s.th) * .032, 6, 12)), cv2.LINE_AA)
        if s.rings and o < 1: img[ry0:ry1, rx0:rx1] = (under * (1 - o) + img[ry0:ry1, rx0:rx1] * o).astype(np.uint8)     # the rings leave with the image


# ---- one painting: a plate, the object in front of it, and a camera -----------------------------------------------------
_G = {}


def grid():
    if 'g' not in _G: yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); _G['g'] = (xx - W / 2, yy - H / 2)
    return _G['g']


def star(r):
    """A four-point glint."""
    if ('s', r) not in _G:
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); d2 = xx * xx + yy * yy
        k = np.exp(-d2 / (2 * (r * .13) ** 2)) + .7 * (np.exp(-np.abs(xx) / (r * .33)) * np.exp(-yy * yy / (2 * (r * .04) ** 2)) + np.exp(-np.abs(yy) / (r * .33)) * np.exp(-xx * xx / (2 * (r * .04) ** 2)))
        _G[('s', r)] = (np.clip(k, 0, 1)[..., None] * np.float32([255, 244, 205])).astype(np.float32)
    return _G[('s', r)]


class Key:
    def __init__(s, reel, i):
        import cv2
        k = reel.keys[i]; ad = reel.root; s.id = k['id']; s.k = k; s.i = i
        raw = np.asarray(Image.open(os.path.join(ad, k['img'])).convert('RGB')); h0, w0 = raw.shape[:2]; big = enlarged(ad, k['img']); s.Hw, s.Ww = big.shape[:2]
        d = cv2.resize(depth(raw), (w0, h0), interpolation=cv2.INTER_CUBIC); fgp = os.path.join(ad, 'keys', s.id + '_fg.png'); s.fg = None; dp = d; hole = np.zeros((h0, w0), np.uint8); sp = k.get('fg') or {}
        if sp and os.path.exists(fgp):                                       # the object comes off the plate, and the gap behind it is painted in
            g = int(sp.get('grow', 15)) | 1; a = np.asarray(Image.open(fgp).convert('L')).astype(np.float32) / 255; hole = cv2.dilate((a > .2).astype(np.uint8), np.ones((g, g), np.uint8))   # grow: how far past the cut-out the plate is repainted
            fill = cv2.inpaint(raw, hole, 5, cv2.INPAINT_TELEA); dp = cv2.inpaint((d * 255).astype(np.uint8), hole, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255
            hb = cv2.GaussianBlur(cv2.resize(hole.astype(np.float32), (s.Ww, s.Hw)), (0, 0), 3)[..., None]
            plate = (big * (1 - hb) + cv2.GaussianBlur(cv2.resize(fill, (s.Ww, s.Hw), interpolation=cv2.INTER_CUBIC), (0, 0), 2) * hb).astype(np.uint8)
            s.fga = (np.clip(cv2.GaussianBlur(cv2.resize(cv2.erode(a, np.ones((3, 3), np.uint8)), (s.Ww, s.Hw), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6), 0, 1) * 255).astype(np.uint8)
            s.fg = big; fd = float(np.median(d[a > .6])) if (a > .6).any() else .8
        else: plate = big
        d0 = float(np.median(dp)); par = float(k.get('parallax', 1.0))
        s.emap = cv2.GaussianBlur(cv2.resize((dp - d0) * par, (s.Ww // 4, s.Hw // 4), interpolation=cv2.INTER_AREA), (0, 0), 4)
        s.efg = max(.25, fd - d0) * par * float(sp.get('par', 1.0)) if s.fg is not None else 0.0; s.anim = sp.get('anim', {})
        s.plate = plate; s.sky = None
        if k.get('sky'):                                                     # the sky slides on its own, behind whatever stands in front of it
            sk = k['sky']; m = (dp < sk.get('thr', .05)).astype(np.uint8); m[int(sk.get('below', .6) * h0):] = 0
            m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
            if m.sum() > .03 * h0 * w0:                                      # the layer that slides is sky and nothing else: where something stood in front, sky is spread in behind it
                kn = cv2.erode(m * (1 - hole), np.ones((9, 9), np.uint8)); sf = np.clip(spread(raw, kn), 0, 255).astype(np.uint8); y1 = min(s.Hw, (int(np.where(m.any(1))[0].max()) + 40) * 2)
                kb = cv2.GaussianBlur(cv2.resize(kn.astype(np.float32), (s.Ww, s.Hw)), (0, 0), 3)[:y1, :, None]
                s.sky = dict(img=(big[:y1] * kb + cv2.resize(sf, (s.Ww, s.Hw), interpolation=cv2.INTER_CUBIC)[:y1] * (1 - kb)).astype(np.uint8),
                             m=cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (s.Ww, s.Hw)), (0, 0), 5)[:y1, :, None], v=float(sk.get('v', 12)), y1=y1)
        # timing: the move runs over the time the painting is on screen by itself
        s.t_arr = reel.t[i] + (reel.d[i] / 2 if reel.kind[i] == 'morph' else 0); s.t_end = (reel.t[i + 1] - (reel.d[i + 1] / 2 if reel.kind[i + 1] == 'morph' else 0)) if i + 1 < len(reel.t) else reel.dur
        c = k.get('cam') or MOVES[k.get('move', 'in')]; s.c0 = np.float32(c['from']); s.c1 = np.float32(c['to']); cm = (s.c0 + s.c1) / 2; s.zm = float(cm[2]); s.cm = (float(cm[0] * s.Ww), float(cm[1] * s.Hw)); s.ph = i * 1.7
        # real images, on the object if they sit on it, else on the plate
        s.pp = []; s.pf = []; hold = reel.kind[i] == 'morph'; t_out = s.t_end if i + 1 < len(reel.t) and reel.kind[i + 1] == 'morph' else None
        for p in k.get('paste', []):
            q = (np.array(p['quad']) * [w0, h0]).astype(np.int32); qm = np.zeros((h0, w0), np.uint8); cv2.fillPoly(qm, [q], 1); on_fg = s.fg is not None and float((hole * qm).sum()) > .5 * qm.sum()
            if on_fg: s.pf.append(Paste(reel, i, p, s.fg, s.t_arr, t_out, hold))
            else:
                s.pp.append(Paste(reel, i, p, plate, s.t_arr, t_out, hold)); em = cv2.resize(qm, (s.emap.shape[1], s.emap.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
                if em.any(): s.emap[em] = float(np.median(s.emap[em]))                                    # a real image stays flat: it moves as one piece
        s.work = plate.copy() if (s.sky or s.pp) else plate; s.fgw = s.fg.copy() if s.pf else s.fg
        # gold catches the light
        s.glints = []
        if k.get('glints'):
            hsv = cv2.cvtColor(raw, cv2.COLOR_RGB2HSV); gold = ((hsv[..., 0] > 11) & (hsv[..., 0] < 33) & (hsv[..., 1] > 85) & (hsv[..., 2] > 150)).astype(np.float32)
            sc = cv2.GaussianBlur(gold * hsv[..., 2], (0, 0), 3); pk = (sc == cv2.dilate(sc, np.ones((31, 31), np.uint8))) & (sc > 60); ys, xs = np.where(pk); rng = np.random.default_rng(i)
            for j in np.argsort(-sc[ys, xs])[:int(k['glints']) * 3][rng.permutation(min(len(ys), int(k['glints']) * 3))[:int(k['glints'])]]:
                s.glints.append(dict(p=(xs[j] * 2.0, ys[j] * 2.0), fg=bool(hole[ys[j], xs[j]]) and s.fg is not None, ph=rng.random() * 6.3, sp=2.2 + 2.4 * rng.random(), r=int(rng.choice([22, 30, 40]))))

    def camera(s, t):
        u = float(np.clip((t - s.t_arr) / max(.2, s.t_end - s.t_arr), -.3, 1.3)); cx, cy, z = s.c0 + (s.c1 - s.c0) * u
        cx += .0026 * math.sin(t * .83 + s.ph); cy += .0021 * math.sin(t * .67 + s.ph * 1.9)              # nobody holds a camera perfectly still
        zs = z * H / s.Hw; hw = W / 2 / zs + 26; hh = H / 2 / zs + 26
        return float(np.clip(cx * s.Ww, hw, s.Ww - hw)) if s.Ww > 2 * hw else s.Ww / 2, float(np.clip(cy * s.Hw, hh, s.Hw - hh)) if s.Hw > 2 * hh else s.Hw / 2, float(z), u

    def fgM(s, t, u, cx, cy, zs, L, tx, ty):
        """Where the object's card lands on screen: the camera, its extra parallax, and its own movement."""
        an = s.anim; ax = ay = 0.0; th = 0.0; g = 1.0; piv = (.5, .5)
        if an.get('move'):
            m = an['move']; a, b = m.get('t', [0, 1]); w = float(np.clip((u - a) / (b - a), 0, 1)); w = 1 - (1 - w) ** 3 if m.get('ease') == 'out' else (float(smooth(w)) if m.get('ease') == 'inout' else w)
            ax = (m['from'][0] + (m['to'][0] - m['from'][0]) * w) * s.Hw; ay = (m['from'][1] + (m['to'][1] - m['from'][1]) * w) * s.Hw
        if an.get('bob'): ay += an['bob']['amp'] * s.Hw * math.sin(t * 2 * math.pi / an['bob']['period'] + s.ph)
        if an.get('sway'): th += math.radians(an['sway']['deg']) * math.sin(t * 2 * math.pi / an['sway']['period'] + s.ph); piv = an['sway'].get('pivot', piv)
        if an.get('rot'): th += math.radians(an['rot']['from'] + (an['rot']['to'] - an['rot']['from']) * float(smooth(u))); piv = an['rot'].get('pivot', piv)
        if an.get('scale'): g = an['scale']['from'] + (an['scale']['to'] - an['scale']['from']) * float(np.clip(u, 0, 1))
        qx, qy = piv[0] * s.Ww, piv[1] * s.Hw; kf = zs * (1 + AZ * s.efg * L); c, sn = math.cos(th) * g, math.sin(th) * g
        bx = W / 2 + kf * (qx - (c * qx - sn * qy) + ax - cx) + s.efg * tx * zs; by = H / 2 + kf * (qy - (sn * qx + c * qy) + ay - cy) + s.efg * ty * zs
        return np.float32([[kf * c, -kf * sn, bx], [kf * sn, kf * c, by]])

    def view(s, t, pastes=True):
        """The picture at time t, as floats. Near things move more than far ones, as they would past a real camera."""
        import cv2
        cx, cy, z, u = s.camera(t); zs = z * H / s.Hw; L = math.log(z / s.zm); tx = AT * (s.cm[0] - cx); ty = AT * (s.cm[1] - cy); gx, gy = grid(); gx = gx / zs; gy = gy / zs
        plate = s.plate
        if s.sky or (pastes and s.pp):
            plate = s.work; ys = 0
            if s.sky:
                sk = s.sky; ys = sk['y1']; sh = cv2.warpAffine(sk['img'], np.float32([[1, 0, sk['v'] * (t - s.t_arr + 1.0)], [0, 1, 0]]), (s.Ww, ys), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                plate[:ys] = (s.plate[:ys] * (1 - sk['m']) + sh * sk['m']).astype(np.uint8)
            for p in s.pp: x0, y0, x1, y1 = p.rbox; ya = max(y0, ys); plate[ya:y1, x0:x1] = s.plate[ya:y1, x0:x1]      # clean first, all of them: their margins overlap
            for p in s.pp if pastes else (): p.apply(plate, t)
        e = cv2.remap(s.emap, ((cx + gx) * .25).astype(np.float32), ((cy + gy) * .25).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = 1 + AZ * e * L
        out = cv2.remap(plate, (cx + (gx - e * tx) / k).astype(np.float32), (cy + (gy - e * ty) / k).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        M = None
        if s.fg is not None:
            fg = s.fg
            if s.pf:
                fg = s.fgw
                for p in s.pf: x0, y0, x1, y1 = p.rbox; fg[y0:y1, x0:x1] = s.fg[y0:y1, x0:x1]
                for p in s.pf if pastes else (): p.apply(fg, t)
            M = s.fgM(t, u, cx, cy, zs, L, tx, ty)
            f = cv2.warpAffine(fg, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); a = cv2.warpAffine(s.fga, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0).astype(np.float32)[..., None] * (1 / 255)
            out += (f - out) * a

        def proj(p, fg=False):                                               # a point of the painting -> the screen
            if fg and M is not None: return M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2], M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2]
            ee = float(s.emap[min(s.emap.shape[0] - 1, int(p[1] / 4)), min(s.emap.shape[1] - 1, int(p[0] / 4))]); kk = 1 + AZ * ee * L
            return W / 2 + ((p[0] - cx) * kk + ee * tx) * zs, H / 2 + ((p[1] - cy) * kk + ee * ty) * zs
        for g in s.k.get('glow', []):                                        # a light that breathes
            x, y = proj((g['at'][0] * s.Ww, g['at'][1] * s.Hw), g.get('on') == 'fg'); R = g['r'] * H * z; amp = g.get('amp', .2) * (1 + g.get('pulse', .35) * math.sin(t * g.get('rate', 1.6) + s.ph))
            out += (np.exp(-((np.arange(H, dtype=np.float32) - y) / R) ** 2 / 2)[:, None] * np.exp(-((np.arange(W, dtype=np.float32) - x) / R) ** 2 / 2)[None, :])[..., None] * (np.float32(g.get('rgb', [255, 236, 170])) * amp)
        for g in s.glints:
            b = max(0.0, math.sin(t * g['sp'] + g['ph'])) ** 9
            if b < .04: continue
            x, y = proj(g['p'], g['fg']); x, y, r = int(x), int(y), g['r']
            if r <= x < W - r and r <= y < H - r: out[y - r:y + r + 1, x - r:x + r + 1] += star(r) * (b * .85)
        return out


MOVES = dict([('in', {'from': [.5, .5, 1.03], 'to': [.5, .5, 1.15]}), ('out', {'from': [.5, .5, 1.16], 'to': [.5, .5, 1.04]}), ('left', {'from': [.54, .5, 1.08], 'to': [.46, .5, 1.12]}),
              ('right', {'from': [.46, .5, 1.08], 'to': [.54, .5, 1.12]}), ('up', {'from': [.5, .53, 1.08], 'to': [.5, .47, 1.12]}), ('down', {'from': [.5, .47, 1.08], 'to': [.5, .53, 1.12]})])


# ---- one painting turns into the next -----------------------------------------------------------------------------------
def small(img): return np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((MW, MH), Image.LANCZOS))


class Morph:
    """Painting a becomes painting b through six pictures the painter made from a mix of the two, tweened along optical flow."""

    def __init__(s, reel, i):
        s.reel = reel; s.i = i; s.ta = reel.t[i] - reel.d[i] / 2; s.tb = reel.t[i] + reel.d[i] / 2; A, B = reel.key(i - 1), reel.key(i)
        s.a = np.clip(A.view(s.ta, False), 0, 255).astype(np.uint8); s.b = np.clip(B.view(s.tb, False), 0, 255).astype(np.uint8); s.sa = small(s.a); s.sb = small(s.b)
        s.tag = hashlib.md5(np.concatenate([np.asarray(Image.fromarray(x).resize((45, 80), Image.BILINEAR)) // 10 for x in (s.sa, s.sb)]).tobytes()).hexdigest()[:8]
        s.files = [os.path.join(reel.root, 'out', 'cache', 'morph', f'{A.id}_{B.id}_{s.tag}_{j}.jpg') for j in range(len(MT))]; s.seq = None; s.flow = {}

    def found(s):
        """The in-between paintings for this change. `hybrids` is strict about them being current; a render worker takes the set that is there."""
        import glob
        if all(os.path.exists(f) for f in s.files): return s.files
        A, B = s.reel.keys[s.i - 1]['id'], s.reel.keys[s.i]['id']
        fs = [sorted(glob.glob(os.path.join(os.path.dirname(s.files[0]), f'{A}_{B}_*_{j}.jpg'))) for j in range(len(MT))]
        return [f[-1] for f in fs] if all(fs) else None

    def load(s):
        import cv2
        files = s.found()
        if files:
            hy = []
            for f, tt in zip(files, MT):                                   # one repaint step greys the colour a little: put it back to the mix it came from
                h = cv2.cvtColor(np.asarray(Image.open(f).convert('RGB')), cv2.COLOR_RGB2LAB).astype(np.float32); ref = cv2.cvtColor((s.sa * (1 - tt) + s.sb * tt).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
                for c in range(3): h[..., c] = (h[..., c] - h[..., c].mean()) * min(1.6, (ref[..., c].std() + 4) / (h[..., c].std() + 1e-3)) + ref[..., c].mean()
                hy.append(cv2.resize(cv2.cvtColor(np.clip(h, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB), (W, H), interpolation=cv2.INTER_CUBIC))
            s.seq = [s.a] + hy + [s.b]; s.tau = [0.0] + list(MT) + [1.0]
        else:
            print(f'  no in-between paintings for {s.reel.keys[s.i - 1]["id"]} -> {s.reel.keys[s.i]["id"]}: run `painted.py morph`. Tweening straight across for now.', flush=True)
            s.seq = [s.a, s.b]; s.tau = [0.0, 1.0]

    def pair(s, j):
        import cv2
        if j not in s.flow:
            if len(s.flow) > 2: s.flow.clear()
            ga, gb = (cv2.cvtColor(cv2.resize(x, (W // 3, H // 3), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY) for x in (s.seq[j], s.seq[j + 1])); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
            fs = []
            for f in (dis.calc(ga, gb, None), dis.calc(gb, ga, None)):
                f = cv2.GaussianBlur(f, (0, 0), 6) * 3; mag = np.linalg.norm(f, axis=2, keepdims=True); f = f * np.minimum(1, 110 / (mag + 1e-3)); fs.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_LINEAR))
            s.flow[j] = fs
        return s.flow[j]

    def at(s, w, t):
        import cv2
        if s.seq is None: s.load()
        w = float(np.clip(w, 0, .9999)); j = max(n for n in range(len(s.tau) - 1) if s.tau[n] <= w); u = (w - s.tau[j]) / (s.tau[j + 1] - s.tau[j]); fa, fb = s.pair(j); gx, gy = grid()
        a = s.seq[j] if j > 0 else np.clip(s.reel.key(s.i - 1).view(t), 0, 255).astype(np.uint8)          # the ends keep moving, and keep their real images, right up to the change
        b = s.seq[j + 1] if j + 1 < len(s.seq) - 1 else np.clip(s.reel.key(s.i).view(t), 0, 255).astype(np.uint8)
        X = gx + W / 2; Y = gy + H / 2; e = float(smooth(u))
        wa = cv2.remap(a, X - u * fa[..., 0], Y - u * fa[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); wb = cv2.remap(b, X - (1 - u) * fb[..., 0], Y - (1 - u) * fb[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return wa.astype(np.float32) * (1 - e) + wb.astype(np.float32) * e


def hybrids(reel):
    """Paint the in-between pictures every morph is missing. Image to image, from a mix of the two paintings, on this machine."""
    import paint
    pipe = None; n = 0
    for i in range(1, len(reel.keys)):
        if reel.kind[i] != 'morph': continue
        m = Morph(reel, i); os.makedirs(os.path.dirname(m.files[0]), exist_ok=True)
        if all(os.path.exists(f) for f in m.files): continue
        import openvino as ov, openvino_genai as og, glob, time
        for old in glob.glob(os.path.join(os.path.dirname(m.files[0]), f'{reel.keys[i - 1]["id"]}_{reel.keys[i]["id"]}_*.jpg')): os.remove(old)
        if pipe is None: pipe = og.Image2ImagePipeline(paint.DIR, 'CPU')
        t0 = time.time()
        for f, tt in zip(m.files, MT):
            mix = (m.sa * (1 - tt) + m.sb * tt).astype(np.uint8); pr = (reel.keys[i - 1] if tt < .5 else reel.keys[i]).get('p', 'a desert landscape') + ', ' + STYLE
            for seed in (7, 8, 9):                                           # now and then a picture comes back black: paint it again
                o = np.array(pipe.generate(pr, ov.Tensor(mix[None]), num_inference_steps=4, strength=.5, guidance_scale=1.0, rng_seed=seed).data[0])
                if o.mean() > 12: break
            Image.fromarray(o).save(f, quality=93)
        n += 1; print(f'  {reel.keys[i - 1]["id"]} -> {reel.keys[i]["id"]}  {time.time() - t0:.0f}s', flush=True)
    print(f'painted the in-betweens for {n} transitions')


def zoomed(img, x, y, s0, s1, n=6):
    """The picture pushed toward a point, smeared along the push."""
    import cv2
    acc = np.zeros((H, W, 3), np.float32)
    for sc in np.geomspace(s0, s1, n): acc += cv2.warpAffine(img, np.float32([[sc, 0, x * (1 - sc)], [0, sc, y * (1 - sc)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / n


def push(a, b, w, at):
    """The camera drives into a and lands in b."""
    x, y = at[0] * W, at[1] * H; sa = 1 + 2.1 * w ** 2.2; sb = 1 + .5 * (1 - w) ** 2.2
    A = zoomed(a, x, y, sa, sa * (1 + .30 * w ** 1.4)) if w < .7 else None; B = zoomed(b, x, y, sb, sb * (1 + .24 * (1 - w) ** 1.4)) if w > .3 else None
    k = float(smooth((w - .36) / .28)); return A if B is None else (B if A is None else A * (1 - k) + B * k)


def whip(a, b, w, dr=1):
    """A fast pan off a and onto b, smeared along the pan, with the join between the two feathered so it never shows as a line."""
    import cv2
    e = float(smooth(smooth(w))); off = dr * W * e; v = int(40 + abs(math.sin(math.pi * w)) ** 1.2 * 240) | 1
    A = cv2.warpAffine(a, np.float32([[1, 0, -off], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    B = cv2.warpAffine(b, np.float32([[1, 0, dr * W - off], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    edge = W - off if dr > 0 else -off; k = np.clip((np.arange(W, dtype=np.float32) - edge) / 220 + .5, 0, 1); k = (k if dr > 0 else 1 - k)[None, :, None]
    env = float(smooth(w / .12) * smooth((1 - w) / .12)); v = max(1, int(v * env)) | 1                 # it starts and lands sharp
    fr = A * (1 - k) + B * k
    return cv2.blur(fr, (v, 1), borderType=cv2.BORDER_REPLICATE) if v > 2 else fr


# ---- words on the picture ---------------------------------------------------------------------------------------------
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
    toks = [w['w'].strip(',.:;!').upper() for w in ws]; size = 70; f = font('Montserrat_wght_800.ttf', size)
    while sum(f.getlength(x) for x in toks) + f.getlength(' ') * (len(toks) - 1) > W - 150: size -= 3; f = font('Montserrat_wght_800.ttf', size)
    sp = f.getlength(' '); tot = sum(f.getlength(x) for x in toks) + sp * (len(toks) - 1); hh = int(size * 1.9)
    sh = Image.new('L', (W, hh), 0); ds = ImageDraw.Draw(sh); im = Image.new('RGBA', (W, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = (W - tot) / 2; y = hh * .2
    for i, tok in enumerate(toks):
        ds.text((x, y + 5), tok, font=f, fill=200, stroke_width=9, stroke_fill=200)
        d.text((x, y), tok, font=f, fill=HI + (255,) if i == act or act < 0 else (255, 255, 255, 255), stroke_width=6, stroke_fill=(12, 12, 12, 255)); x += f.getlength(tok) + sp
    sh = sh.filter(ImageFilter.GaussianBlur(7)); back = Image.new('RGBA', (W, hh), (0, 0, 0, 0)); back.putalpha(sh.point(lambda v: int(v * .62))); out = np.asarray(Image.alpha_composite(back, im)).astype(np.float32)
    if len(_C) > 60: _C.clear()
    _C[key] = (out[..., :3], out[..., 3:] / 255); return _C[key]


def title(lines):
    """The context line for the hook: a statement, then a bracketed line under it. Plain text on the picture, no card."""
    out = []
    for i, txt in enumerate(lines[:2]):
        size = 54 if i == 0 else 42; f = font('Montserrat_wght_800.ttf' if i == 0 else 'Inter_wght_700.ttf', size)
        while f.getlength(txt) > W - 120: size -= 2; f = font('Montserrat_wght_800.ttf' if i == 0 else 'Inter_wght_700.ttf', size)
        hh = int(size * 1.7); sh = Image.new('L', (W, hh), 0); ImageDraw.Draw(sh).text(((W - f.getlength(txt)) / 2, hh * .16 + 4), txt, font=f, fill=255, stroke_width=8, stroke_fill=255)
        im = Image.new('RGBA', (W, hh), (0, 0, 0, 0)); ImageDraw.Draw(im).text(((W - f.getlength(txt)) / 2, hh * .16), txt, font=f, fill=(255, 255, 255, 255) if i == 0 else (236, 236, 228, 255), stroke_width=4, stroke_fill=(14, 14, 14, 255))
        back = Image.new('RGBA', (W, hh), (0, 0, 0, 0)); back.putalpha(sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .7))); a = np.asarray(Image.alpha_composite(back, im)).astype(np.float32); out.append((a[..., :3], a[..., 3:] / 255))
    return out


# ---- the reel ----------------------------------------------------------------------------------------------------------
class Reel:
    def __init__(s, ad):
        s.ad = ad; s.cfg = json.load(open(os.path.join(ad, 'script.json'))); s.root = os.path.normpath(os.path.join(ad, s.cfg.get('root', '.'))); vo = json.load(open(os.path.join(ad, 'vo', 'words.json')))
        s.lead = float(s.cfg.get('lead', .12)); s.dur = vo['duration'] + s.lead + float(s.cfg.get('tail', 1.3)); s.words = vo['words']; s.lines = {l['id']: l for l in vo['lines']}
        s.idx = {}; k = 0
        for L in s.cfg['lines']: n = len(L['show'].split()); s.idx[L['id']] = s.words[k:k + n]; k += n
        s.keys = s.cfg['keys']; s.t = [s.when({'word': kc['word'], 'nth': kc.get('nth', 1), 'shift': kc.get('shift', -.1)}, i, 0) if kc.get('word') else max(0.0, s.lines[kc['line']]['t0'] + s.lead + float(kc.get('shift', -.1)))
                                       for i, kc in enumerate(s.keys)]
        s.t[0] = 0.0; n = len(s.t); s.kind = ['cut'] + [kc.get('in', {}).get('type', s.cfg.get('change', 'cut')) for kc in s.keys[1:]]
        gap = lambda i: min(s.t[i] - s.t[i - 1], (s.t[i + 1] if i + 1 < n else s.dur) - s.t[i])
        s.d = [0.0] + [0.0 if s.kind[i] == 'cut' else min(float(s.keys[i].get('in', {}).get('dur', s.cfg.get('melt', .7) if s.kind[i] == 'morph' else .45)), .62 * gap(i)) for i in range(1, n)]
        s.K = [None] * n; s.M = {}; s.warned = False; s.cards = cards(s.cfg, s.words, s.lead)
        if s.cfg.get('endcard'):                                             # the address stays up after the last word
            t = s.cards[-1]['t1'] = s.words[-1]['t1'] + s.lead + .15; s.cards.append(dict(words=[dict(w=x, t0=-9, t1=-9) for x in s.cfg['endcard'].split()], t0=t, t1=s.dur, last=True, all=True))
        tt = s.cfg.get('title'); s.title = title(tt['text']) if tt else None; s.title_end = (s.lines[tt['until']]['t0'] + s.lead - .1) if tt and tt.get('until') else 5.0
        r = np.random.default_rng(3); s.motes = r.random((54, 5)).astype(np.float32); s.grains = np.random.default_rng(5).random((70, 6)).astype(np.float32)

    def when(s, spec, ki, default):
        """A time: a word being said ({"word": "few", "nth": 1, "line": "proof1"}), or seconds after `default`."""
        if spec is None: return default
        if isinstance(spec, (int, float)): return default + float(spec)
        hits = [w for w in s.idx[spec.get('line', s.keys[ki]['line'])] if norm(w['w']) == norm(spec['word'])]
        return max(0.0, hits[spec.get('nth', 1) - 1]['t0'] + s.lead + float(spec.get('shift', -.08)))

    def key(s, i):
        if s.K[i] is None:
            s.K[i] = Key(s, i)
            for j in range(len(s.K)):
                if abs(j - i) > 1: s.K[j] = None                                                         # two or three paintings in memory, not thirty
        return s.K[i]

    def morph(s, i):
        if i not in s.M: s.M = {i: Morph(s, i)}
        return s.M[i]

    def scene(s, t):
        """The picture at time t, before particles and words."""
        i = max(j for j in range(len(s.t)) if s.t[j] - s.d[j] / 2 <= t)
        if i > 0 and s.d[i] > 0 and t < s.t[i] + s.d[i] / 2:                                             # still arriving
            w = (t - (s.t[i] - s.d[i] / 2)) / s.d[i]; kc = s.keys[i].get('in', {})
            if s.kind[i] == 'morph': return s.morph(i).at(w, t)
            a = np.clip(s.key(i - 1).view(t), 0, 255).astype(np.uint8); b = np.clip(s.key(i).view(t), 0, 255).astype(np.uint8)
            return whip(a, b, w, kc.get('dir', 1)) if s.kind[i] == 'whip' else push(a, b, w, kc.get('at', [.5, .45]))
        return s.key(i).view(t)

    def air(s, pic, t):
        """Motes in the light everywhere, and sand on the wind where the painting asks for it. Even a held shot has life in it."""
        import cv2
        lay = np.zeros((H // 4, W // 4), np.float32)
        for x, y, r, v, ph in s.motes:
            px = (x * W + 30 * math.sin(t * .5 + ph * 6.3)) % W; py = (y * H - t * (10 + 26 * v)) % H
            cv2.circle(lay, (int(px / 4), int(py / 4)), 1 + int(r * 2), float(.5 + .5 * math.sin(t * 1.7 + ph * 9)) * .9, -1)
        pic += cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * np.float32([60, 56, 42])
        i = max(j for j in range(len(s.t)) if s.t[j] <= t); a = s.t[i] + s.d[i] / 2; b = (s.t[i + 1] - s.d[i + 1] / 2) if i + 1 < len(s.t) else s.dur
        env = float(smooth((t - a) / .3) * smooth((b - t) / .3)) * float(s.keys[i].get('sand', 0))
        if env > .01:
            lay = np.zeros((H // 4, W // 4), np.float32)
            for x, y, v, ln, al, ph in s.grains:
                px = (x * W * 1.5 + (260 + 380 * v) * t) % (W * 1.5) - W * .25; py = (.5 + .5 * y ** .7) * H + 14 * math.sin(t * 1.3 + ph * 6.3)
                cv2.line(lay, (int(px / 4), int(py / 4)), (int((px + 50 + 120 * ln) / 4), int((py - 5) / 4)), float(.25 + .55 * al), 1, cv2.LINE_AA)
            pic += cv2.resize(cv2.GaussianBlur(lay, (0, 0), sigmaX=3.0, sigmaY=1.1), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * (np.float32([120, 104, 78]) * env)
        return pic

    def frame(s, t):
        pic = s.air(s.scene(t), t); pic *= min(1.0, (s.dur - t) / .35); f = np.clip(pic, 0, 255).astype(np.uint8)       # the last third of a second dips to black
        if s.title is not None and t < s.title_end + .3:
            y = 250
            for i, (rgb, al) in enumerate(s.title):
                a = float(smooth((t - .12 - .42 * i) / .3) * smooth((s.title_end + .3 - t) / .3)); hh = rgb.shape[0]; dy = int(18 * (1 - smooth((t - .12 - .42 * i) / .3)))
                if a > 0: reg = f[y + dy:y + dy + hh].astype(np.float32); f[y + dy:y + dy + hh] = (reg * (1 - al * a) + rgb * al * a).astype(np.uint8)
                y += int(hh * .98)
        for c in s.cards:
            if c['t0'] <= t < c['t1']:
                rgb, al = caption(c, t, s.lead); hh = rgb.shape[0]; y = int(H * CAP_Y - hh * .52); reg = f[y:y + hh].astype(np.float32); f[y:y + hh] = (reg * (1 - al) + rgb * al).astype(np.uint8); break
        return f

    def render(s, out, n0=0, n1=None, crf=20):
        n1 = int(round(s.dur * FPS)) if n1 is None else n1; os.makedirs(os.path.dirname(out), exist_ok=True)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                              '-crf', str(crf), '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(n0, n1):
            p.stdin.write(s.frame(i / FPS).tobytes())
            if (i - n0) % 90 == 0: print(f'  frame {i} of {n0}..{n1}', flush=True)
        p.stdin.close(); p.wait(); return out

    def marks(s):
        sc = {k['id']: round(min(s.dur - .5, s.t[i] + max(.25, ((s.t[i + 1] if i + 1 < len(s.t) else s.dur) - s.t[i]) * .62)), 2) for i, k in enumerate(s.keys)}
        os.makedirs(os.path.join(s.ad, 'out'), exist_ok=True)
        json.dump(dict(lead=s.lead, duration=round(s.dur, 3), scenes=sc, keys=[dict(id=k['id'], t=round(t, 3), change=kd, length=round(d, 3)) for k, t, d, kd in zip(s.keys, s.t, s.d, s.kind)]),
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
    import cv2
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
    ad = sys.argv[2]
    if mode == 'matte':
        cfg = json.load(open(os.path.join(ad, 'script.json'))); root = os.path.normpath(os.path.join(ad, cfg.get('root', '.')))
        for k in cfg['keys'] + [k for h in cfg.get('hooks', {}).values() for k in h.get('keys', [])]:
            if k.get('fg'): print(matte(root, k, '--force' in sys.argv))
        return
    reel = Reel(ad)
    if mode == 'part':                                                       # one worker's share of the frames
        cv2.setNumThreads(1); os.environ.setdefault('AD_THREADS', '1'); reel.render(sys.argv[5], int(sys.argv[3]), int(sys.argv[4])); return
    if mode == 'morph': hybrids(reel); return
    if mode == 'still': Image.fromarray(reel.frame(float(sys.argv[3]))).save(sys.argv[4], quality=90); return
    if mode == 'strip':
        t0, t1, n = float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); fr = [np.asarray(Image.fromarray(reel.frame(t)).resize((270, 480), Image.LANCZOS)) for t in np.linspace(t0, t1, n)]
        Image.fromarray(np.concatenate(fr, 1)).save(sys.argv[6], quality=88); return
    name = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else os.path.basename(os.path.normpath(ad)).replace('-', '_')
    out = os.path.join(ad, 'out'); os.makedirs(out, exist_ok=True); reel.marks()
    for k, t, d, kd in zip(reel.keys, reel.t, reel.d, reel.kind): print(f"  {k['id']:5s} {t:6.2f}s  {kd} {d:.2f}s  {k.get('line')} {k.get('word') or ''}")
    pic = os.path.join(out, 'picture.mp4')
    if mode != 'sound':                                                      # `sound` re-mixes over the picture already rendered
        if '--draft' not in sys.argv: hybrids(reel)
        jobs = int(arg('--jobs', 4)); n = int(round(reel.dur * FPS)); cuts = [round(n * j / jobs) for j in range(jobs + 1)]; parts = [os.path.join(out, f'part_{j}.mp4') for j in range(jobs)]
        ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'part', ad, str(cuts[j]), str(cuts[j + 1]), parts[j]]) for j in range(jobs)]
        if any(p.wait() for p in ps): sys.exit('a render worker failed')
        lst = os.path.join(out, 'parts.txt'); open(lst, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', pic], check=True)
        for p in parts + [lst]: os.remove(p)
    final = sound(reel, pic, os.path.join(out, name + '_share.mp4'))
    print('wrote', final, f'{reel.dur:.2f}s')


if __name__ == '__main__':
    main()
