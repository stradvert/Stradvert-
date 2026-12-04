# trip_reel.py : a vertical promo reel (1080 x 1920) for a long form cut from a trip in many clips, in that video's look.
# It teases and resolves nothing: real asks with their sound, his recorded lines as big type, an X or a tick on each answer,
# the counter, what he offered hidden (the word bleeped, the print on his T-shirt in big pixels), and a card that sends people
# to the full video. Run from the long form's build folder (project.py, skin.py, snd.py, vomap.py, an/, vo/, music/):
#   VARIANT=A python3 trip_reel.py stills      one frame from every picture cut, as a sheet (<variant>/sheet.jpg)
#   VARIANT=A python3 trip_reel.py check       every hidden-print shot as a strip of crops, to see nothing peeks out
#   VARIANT=A python3 trip_reel.py audio       the mix, about -14 LUFS, with speech against music printed for every piece
#   VARIANT=A python3 trip_reel.py render      picture, then mux with the mix
# The cut lives in reel_spec.py beside this file and branches on VARIANT.
import sys, os, json, wave, subprocess, re
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

B = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
VARIANT = os.environ.get('VARIANT', 'A')
R = f'{HERE}/{VARIANT}'
sys.path.insert(0, B)
import project
import skin as fx
fx.W, fx.H = 1080, 1920                     # the drawing helpers read these when they run
import snd as lfx                           # the long form's effect sounds
import synth as sy
import tension
from vomap import VOMAP

W, H, FPS, SR = 1080, 1920, 30, 48000
SPF = SR // FPS
SL = {s['name']: s for s in project.SLOTS}
VOW = json.load(open(B + '/vo_words.json'))
VOL = json.load(open(B + '/vo_lines.json'))
OUT = f'{R}/reel.mp4'

# ------------------------------------------------------------------------------------------------ what the spec can set
CHAOS = False                               # the fast cut: a punch on every cut, a flash on some, a shake when an X lands
PUNCH = 0.10
CARD_SPEED = 1.0                            # below 1 the end card builds faster
LIMIT = 0.79                                # the limiter's ceiling. Lower it, and raise ABR, when the encoded sound's true peak comes out near full scale
ABR = '192k'                                # the bitrate of the encoded sound: a hard music entry after a dry line overshot at 192k and not at 256k
STAMP_AT = (540, 470)                       # where an X or a tick lands unless a piece says otherwise: above the heads
HOLD_LINES = ('What I offered', 'IS IN THE', 'FULL VIDEO')
CTA = 'FULL VIDEO ON YOUTUBE'               # words only, never a platform's logo
CHANNEL = None                              # dict(name, handle, avatar, thumb, title=(line, line))
COMMENT_WORD = None                         # 'LINK': he has to answer it, so ask him for the word
COMMENT_LINE = "and I'll send you the video"
MUSIC = []                                  # dict(file, off, s, e, gain, fi, fo): seconds of the reel
HITS = []                                   # (seconds, gain): a low hit (a hard entry of the music, the card)
CAP_Y, CAP_SIZE, TYPE_SIZE = 1300, 60, 90
SPEECH_REF = 2600.0

# ------------------------------------------------------------------------------------------------ the cut
P, VO, CAPS, CTRS = [], [], [], []
_t = 0
HOLD = CARD = None


def add(**p):
    global _t
    p['at'] = _t
    p['i'] = len(P)
    P.append(p)
    _t += p['n']
    return p


def now():
    return _t / FPS


def sync(clip, a, b, words=(), groups=None, hit=None, bleep=None, crop=None, subs=None, stamp=None, lift=None, mos=None, rate=None, **o):
    """a stretch with its own sound. words: (text, clip seconds). hit: (clip seconds, 'no' or 'yes'). bleep: [(from, to)].
    crop: (zoom, centre x, centre y) on the 1080 x 1920 source. mos: keys (clip seconds, x, y, w, h) of the box in big pixels.
    subs: the picture cuts to other shots while this sound runs, as (frames or None for the rest, clip, seconds, crop, mos):
    his question, heard once, over several approaches. rate: (value, clip seconds): the slider runs up to a score said on camera"""
    f0, f1 = int(np.floor(a * FPS + 1e-6)), int(np.ceil(b * FPS - 1e-6))
    p = add(kind='shot', mode='sync', clip=clip, t0=f0 / FPS, n=f1 - f0, tin=a, tout=b, bleep=bleep or [], crop=crop, mos=mos, **o)
    if subs:
        left_n, out = p['n'], []
        for sb in subs:                                 # (frames, clip, seconds, crop, mos[, options: speed, bw])
            m, c, tp, cr, mk = sb[:5]
            m = left_n if m is None else m
            out.append(dict(dict(sb[5]) if len(sb) > 5 else {}, m=m, clip=c, t=tp, crop=cr, mos=mk))
            left_n -= m
        assert left_n == 0 and all(s_['m'] > 0 for s_ in out), (left_n, out)
        p['subs'] = out
    if hit:
        p['hit'] = (hit[0] - p['t0'], hit[1])
    if stamp:
        p['stamp'] = stamp
    if lift:
        p['lift'] = lift
    if rate:
        p['rate'] = (rate[0], rate[1] - p['t0'])
    gid, left = len(CAPS) * 100, list(groups or [len(words)])
    for j, (w, s) in enumerate(words):                 # groups: how many words on each caption line
        if left[0] == 0:
            left.pop(0)
            gid += 1
        left[0] -= 1
        e = (words[j + 1][1] - 0.03) if j + 1 < len(words) else min(b - 0.02, s + 0.45)
        CAPS.append([w, p['at'] / FPS + (s - p['t0']), p['at'] / FPS + (e - p['t0']), gid, (p['at'] + p['n']) / FPS])
    return p


def vo(vid, shots, a=0.0, b=None, lead=0.08, tail=0.12, cy=1290, frames=None, counter=None, **o):
    """a recorded line, or the part of it from a to b seconds, over silent pictures. shots: (clip, seconds, options).
    frames: how long each shot runs (a beat grid); otherwise they share the line evenly. counter: dict(kinds, title, total)"""
    b = VOL[vid]['dur'] if b is None else b
    n = sum(frames) if frames else round((b - a + lead + tail) * FPS)
    per = list(frames) if frames else [n // len(shots)] * len(shots)
    per[-1] += n - sum(per)
    assert len(per) == len(shots), (vid, len(per), len(shots))
    v = dict(vid=vid, at=_t / FPS + lead, a=a, b=b, cy=cy, end=(_t + n) / FPS)
    VO.append(v)
    if v['at'] + (b - a) > v['end'] + 1e-6:
        print('  !', vid, 'runs', round(v['at'] + b - a - v['end'], 2), 's past its pictures')
    out = []
    for (clip, t0, extra), m in zip(shots, per):
        out.append(add(kind='shot', mode='vo', clip=clip, t0=t0, n=m, **dict(o, **extra)))
    if counter:
        CTRS.append(dict(counter, s=out[0]['at'] / FPS, e=v['end']))
    return out


def hold(clip, t, n, **o):
    global HOLD
    HOLD = add(kind='freeze', mode='freeze', clip=clip, t0=t, n=n, **o)
    return HOLD


def card(n):
    global CARD
    CARD = add(kind='card', mode='card', n=n)
    return CARD


exec(open(HERE + '/reel_spec.py').read())      # the cut: calls sync(), vo(), hold() and card(), and sets MUSIC and HITS
TOTAL = _t


# ------------------------------------------------------------------------------------------------ captions and type
def cap_groups():
    out = []
    for w in CAPS:
        if out and out[-1][-1][3] == w[3]:
            out[-1].append(w)
        else:
            out.append([w])
    G = [dict(s=g[0][1] - 0.06, e=min(g[-1][2] + 0.22, g[-1][4]), words=[(w[0], w[1], w[2]) for w in g]) for g in out]       # it ends with its own picture
    for a, b in zip(G, G[1:]):
        a['e'] = min(a['e'], b['s'])
    return G


def phrases():
    """each recorded line as big type in his own words, each word arriving as he says it"""
    out = []
    for v in VO:
        ph = [x.strip().lstrip('!') for x in VOMAP[v['vid']]['ty'].split(' / ')]
        ws = VOW[v['vid']]
        k, items = 0, []
        for x in ph:
            n = len(fx.parse_phrase(x))
            if v['a'] - 0.05 <= ws[k][1] < v['b'] - 0.1:
                items.append((x, [w[1] - v['a'] for w in ws[k:k + n]]))
            k += n
        assert k == len(ws), (v['vid'], k, len(ws))
        for j, (x, tm) in enumerate(items):
            s = v['at'] + tm[0] - 0.06
            e = (v['at'] + items[j + 1][1][0] - 0.08) if j + 1 < len(items) else min(v['at'] + (v['b'] - v['a']) + 0.15, v['end'])
            out.append(dict(s=s, e=e, text=x, times=[v['at'] + q - s for q in tm], cy=v['cy']))
    return out


GROUPS = cap_groups()
PHR = phrases()


# ------------------------------------------------------------------------------------------------ cards
def hold_text():
    lay = Image.new('RGBA', (980, 470), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f1, f2 = fx.F('serif', 124), fx.F('m8', 88)
    y = 22
    for text, font, col, dy in ((HOLD_LINES[0], f1, fx.LIME + (255,), 150), (HOLD_LINES[1], f2, (255, 255, 255, 255), 108), (HOLD_LINES[2], f2, (255, 255, 255, 255), 108)):
        d.text((490 - d.textlength(text, font=font) / 2, y), text, font=font, fill=col)
        y += dy
    return fx.to_np(fx.shadowed(lay, 12, 0.55, 5))


def end_card():
    """the last card: where the full video is. His channel and the video: the avatar, the thumbnail, the words set fresh.
    No platform logo, no counts. The comment word in his yellow as an accent, never a plate"""
    base = fx.bg_dark()
    parts = []
    f3 = fx.F('m8', 46)
    lay = Image.new('RGBA', (980, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tw = d.textlength(CTA, font=f3)
    x0 = 490 - (tw + 66) / 2
    d.rounded_rectangle([x0 - 38, 40, x0 + tw + 66 + 38, 140], 50, fill=(255, 255, 255, 255))
    d.polygon([(x0, 66), (x0, 114), (x0 + 40, 90)], fill=fx.INK + (255,))
    d.text((x0 + 66, 62), CTA, font=f3, fill=fx.INK + (255,))
    parts.append((fx.to_np(fx.shadowed(lay, 16, 0.55, 8)), 540, 330, 0.10, True))
    th = Image.open(CHANNEL['thumb']).convert('RGB')
    tw_, th_ = 880, round(880 * th.height / th.width)
    th = th.resize((tw_, th_), Image.LANCZOS)
    mask = Image.new('L', (tw_, th_), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw_ - 1, th_ - 1], 36, fill=255)
    lay = Image.new('RGBA', (tw_ + 80, th_ + 80), (0, 0, 0, 0))
    lay.paste(th, (40, 40), mask)
    ImageDraw.Draw(lay).rounded_rectangle([40, 40, 40 + tw_ - 1, 40 + th_ - 1], 36, outline=(255, 255, 255, 60), width=2)
    parts.append((fx.to_np(fx.shadowed(lay, 24, 0.6, 12)), 540, 690, 0.30, False))
    f = fx.F('m7', 42)
    y = 990
    for k, text in enumerate(CHANNEL['title']):
        lay = Image.new('RGBA', (1060, 90), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.text((530 - d.textlength(text, font=f) / 2, 14), text, font=f, fill=(255, 255, 255, 255))
        parts.append((fx.to_np(lay), 540, y, 0.55 + 0.08 * k, False))
        y += 60
    lay = Image.new('RGBA', (980, 250), (0, 0, 0, 0))                      # the channel: his picture, his name, his handle
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 20, 970, 226], 52, fill=(255, 255, 255, 20), outline=(255, 255, 255, 56), width=2)
    av = Image.open(CHANNEL['avatar']).convert('RGB').resize((168, 168), Image.LANCZOS)
    m = Image.new('L', (168, 168), 0)
    ImageDraw.Draw(m).ellipse([5, 5, 162, 162], fill=255)
    lay.paste(av, (40, 39), m)
    d.text((244, 58), CHANNEL['name'], font=fx.F('m8', 66), fill=(255, 255, 255, 255))
    d.text((246, 142), CHANNEL['handle'], font=fx.F('m6', 38), fill=(175, 175, 175, 255))
    parts.append((fx.to_np(fx.shadowed(lay, 16, 0.5, 8)), 540, 1196, 0.85, True))
    if COMMENT_WORD:
        lay = Image.new('RGBA', (980, 250), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        fa, fb = fx.F('m8', 74), fx.F('m6', 38)
        ta, tb = 'COMMENT ', f'"{COMMENT_WORD}"'
        wa, wb = d.textlength(ta, font=fa), d.textlength(tb, font=fa)
        x = 490 - (wa + wb) / 2
        d.text((x, 34), ta, font=fa, fill=(255, 255, 255, 255))
        d.text((x + wa, 34), tb, font=fa, fill=fx.LIME + (255,))
        d.text((490 - d.textlength(COMMENT_LINE, font=fb) / 2, 146), COMMENT_LINE, font=fb, fill=(200, 200, 205, 255))
        parts.append((fx.to_np(fx.shadowed(lay, 14, 0.55, 6)), 540, 1420, 1.25, True))
    return base, parts


_cards = {}


def rating_at(fr, value, dt, x, y, s=1.3):
    """the long form's frosted slider, drawn at a place and size that suit a vertical frame. Only for a score said on camera"""
    if dt < 0 or dt > 3.0:
        return
    q = lambda v_: int(round(v_ * s))
    a = fx.ease(dt / 0.2) * (1 - fx.ease((dt - 2.7) / 0.3))
    w, h = q(600), q(132)
    y = y - int((1 - fx.ease(dt / 0.25)) * 24)
    fx.glass(fr, x, y, w, h, q(40), a)
    v = float(value)
    u = min(1.0, max(0.0, (dt - 0.12) / 0.55))
    over = v > 10
    shown = v * (1 - (1 - u) ** 3)
    label = (('%g' % v) if u >= 1 else str(int(shown)))
    lay = Image.new('RGBA', (w + 900, h), (0, 0, 0, 0))            # room on the right for a knob that leaves
    d = ImageDraw.Draw(lay)
    d.text((q(36), q(22)), 'RATING', font=fx.F('m7', q(22)), fill=(220, 220, 225, 255))
    ft, fs_ = fx.F('m8', q(54)), fx.F('m7', q(26))
    tw = d.textlength(label, font=ft)
    d.text((w - q(36) - q(52) - tw - q(8), q(10)), label, font=ft, fill=(255, 255, 255, 255))
    d.text((w - q(36) - q(52), q(37)), '/10', font=fs_, fill=(205, 205, 210, 255))
    tx0, tx1, ty = q(38), w - q(38), q(100)
    d.rounded_rectangle([tx0, ty - q(5), tx1, ty + q(5)], q(5), fill=(255, 255, 255, 64))
    if over:
        pos = tx0 + (tx1 - tx0) * min(1.0, u * 1.35) + max(0.0, dt - 0.53) ** 2 * 5200 * s          # reaches the end, then leaves the panel
        d.rounded_rectangle([tx0, ty - q(5), min(tx1, pos), ty + q(5)], q(5), fill=fx.LIME + (255,))
    else:
        pos = tx0 + (tx1 - tx0) * v / 10.0 * min(1.06, fx.back(u))
        d.rounded_rectangle([tx0, ty - q(5), max(tx0 + 6, pos), ty + q(5)], q(5), fill=(255, 255, 255, 236))
    d.ellipse([pos - q(17), ty - q(17), pos + q(17), ty + q(17)], fill=(255, 255, 255, 255))
    fx.blend(fr, fx.to_np(fx.shadowed(lay, 6, 0.3, 3)), x, y, a)


# ------------------------------------------------------------------------------------------------ pictures
def reader(clip, t0, n, speed=1.0):
    s = SL[clip]
    k = s['kind']
    if k == 'p':
        vf = 'fps=30,crop=608:1080:656:0,scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_range=pc,format=bgr24'
    elif k == 'g':
        vf = 'fps=30,scale=1080:1440:flags=lanczos:in_color_matrix=bt709:out_range=pc,pad=1080:1920:0:240:black,format=bgr24'
    else:
        assert k == 'v', (clip, k)
        vf = 'fps=30,scale=1080:1920:flags=bicubic:in_color_matrix=bt709:out_range=pc,format=bgr24'
    if speed != 1.0:                                   # slow motion: only from a clip shot at 60 frames a second
        vf = f'setpts=PTS/{speed},' + vf
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-i', s['path'], '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', '-'],
                            stdout=subprocess.PIPE, bufsize=10 ** 8)


def view(fr, z, crop):
    """zoom z on the picture. With a crop the window sits on its centre (kept inside the frame)"""
    if not crop:
        if z <= 1.001:
            return fr
        w, h = int(W / z), int(H / z)
        x, y = (W - w) // 2, int((H - h) * 0.42)
        return cv2.resize(fr[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LINEAR)
    z = z * crop[0]
    w, h = int(W / z), int(H / z)
    x, y = int(np.clip(crop[1] - w / 2, 0, W - w)), int(np.clip(crop[2] - h / 2, 0, H - h))
    return cv2.resize(fr[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_CUBIC)


def mos_box(keys, tc):
    if tc <= keys[0][0]:
        return keys[0][1:5]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= tc <= b[0]:
            f = (tc - a[0]) / max(1e-6, b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * f for i in (1, 2, 3, 4)]
    return keys[-1][1:5]


def apply_mos(raw, keys, tc):
    """what he offered, hidden: the print on his T-shirt in big pixels. The box is keyed on the source frame and moves with him"""
    x, y, w, h = [int(round(v)) for v in mos_box(keys, tc)]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 - x0 < 10 or y1 - y0 < 10:
        return None
    raw[y0:y1, x0:x1] = fx.mosaic(raw[y0:y1, x0:x1], int(np.clip((x1 - x0) / 6.5, 26, 76)))
    return x0, y0, x1, y1


def frame(p, k, raw, kk=None, sub=None, clean=False):
    t = (p['at'] + k) / FPS
    u = k / FPS
    kc = k if kk is None else kk                       # frames since the last picture cut
    if p['kind'] == 'card':
        if 'end' not in _cards:
            _cards['end'] = end_card()
        base, parts = _cards['end']
        fr = base.copy()
        for ov, cx, cy, at, pop in parts:
            a = (u - at * CARD_SPEED) / 0.2
            if a > 0:
                fx.blend_scaled(fr, ov, cx, cy + (1 - fx.ease(a)) * 26, max(0.3, fx.back(a)) if pop else 1.0, min(1.0, a * 1.4))
        return fr
    crop = (sub or p).get('crop')
    keys = (sub or p).get('mos')
    idx = p['i'] + (sub['j'] if sub else 0)
    raw = raw.copy()
    if keys:
        tc = (sub['t'] + kc / FPS * sub.get('speed', 1.0)) if sub else (p['t0'] + (0 if p['kind'] == 'freeze' else k / FPS))
        apply_mos(raw, keys, tc)
    if p['kind'] == 'shot':                            # a punch on every cut: it lands zoomed in and settles in four frames
        z = 1.0 + 0.045 * (k / max(1, p['n'] - 1)) + (PUNCH * (1 - fx.ease(kc / 4.0)) if CHAOS else 0.0)
    else:
        z = 1.04 + 0.05 * fx.ease(u / 2.2)
    fr = view(raw, z, crop)
    if clean:
        return fr
    if CHAOS and p['kind'] == 'shot' and idx % 3 == 1 and kc < 2:  # every third cut flashes
        fr = (fr.astype(np.float32) * (1 - (0.42 - 0.21 * kc)) + 255.0 * (0.42 - 0.21 * kc)).astype(np.uint8)
    if CHAOS and p.get('hit') and 0 <= u - p['hit'][0] < 0.13:     # the frame shakes when the X lands
        r_ = np.random.default_rng(p['i'] * 31 + k)
        fr = np.roll(np.roll(fr, int(r_.integers(-16, 17)), axis=1), int(r_.integers(-12, 13)), axis=0)
    if p.get('hit') and p['hit'][1] == 'no' and u >= p['hit'][0]:
        fr = fx.bw_grain(fr, fx.ease((u - p['hit'][0]) / 0.08), p['i'] * 1000 + k, grain=0)
    if p.get('bw') or (sub and sub.get('bw')):
        fr = fx.bw_grain(fr, 1.0, p['i'] * 1000 + k, grain=0)
    fr = fx.grade(fr, p['i'] * 7 + k)                  # the one film grade of the long form
    if p.get('dark'):
        fr = (fr.astype(np.float32) * (1 - p['dark'])).astype(np.uint8)
    if p.get('hit'):
        ht, kind = p['hit']
        if u >= ht:
            st = fx.stamp_img(kind, 300)
            sx, sy_ = p.get('stamp', STAMP_AT)                 # above the heads: both faces stay clear
            fx.blend_scaled(fr, st, sx, sy_, max(0.25, fx.back((u - ht) / 0.2)), min(1.0, (u - ht) / 0.06))
    if p.get('rate'):
        rx, ry = p.get('rate_at', (150, 300))
        rating_at(fr, p['rate'][0], u - p['rate'][1], rx, ry, p.get('rate_s', 1.3))
    for C in CTRS:                                     # the counter of the long form, as he says the count
        if C['s'] <= t < C['e']:
            dt = t - C['s']
            kinds = C['kinds']
            n = int(np.clip((dt - C.get('from', 0.3)) / C.get('over', 1.0) * len(kinds), 0, len(kinds)))
            ov = fx.counter_img(list(kinds[:n]) + [None] * (len(kinds) - n), C.get('title', ''), C.get('total', len(kinds)))
            s_ = C.get('scale', 1.27) * max(0.4, fx.back(dt / 0.3))
            a_ = min(1.0, dt / 0.12) * (1 - fx.ease((t - (C['e'] - 0.12)) / 0.12))
            cx, cy = C.get('at', (540, 600))
            fx.glass(fr, cx - fx.CW * s_ / 2, cy - fx.CH * s_ / 2, int(fx.CW * s_), int(fx.CH * s_), int(26 * fx.KS * s_), a_, edge=False)
            fx.blend_scaled(fr, ov, cx, cy, s_, a_)
    if p['kind'] == 'freeze':
        e_ = fx.ease(u / 0.15)
        fr = (fr.astype(np.float32) * (1 - 0.28 * e_)).astype(np.uint8)
        if 'hold' not in _cards:
            _cards['hold'] = hold_text()
        a_ = min(1.0, max(0.0, (u - 0.04) / 0.1))
        cy = p.get('cy', 1010)
        s_ = max(0.3, fx.back((u - 0.04) / 0.22)) * p.get('hs', 1.0)      # hs: a smaller panel, to sit under the heads
        if a_ > 0:
            pw, ph = int(940 * s_), int(450 * s_)
            fx.glass(fr, 540 - pw / 2, cy - ph / 2, pw, ph, int(58 * s_), a_)
            fx.blend_scaled(fr, _cards['hold'], 540, cy + 8, s_, a_)
    for gi, c in enumerate(GROUPS):                      # captions on the real sound
        if c['s'] <= t < c['e']:
            ki = 0
            for i, wd in enumerate(c['words']):
                if t >= wd[1] - 0.04:
                    ki = i
            ov = fx.cap_img(('reel', gi), ki, c['words'], size=CAP_SIZE)
            a = fx.ease((t - c['s']) / 0.10)
            fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, p.get('cap_y', CAP_Y) + (1 - a) * 14, 0.35 + 0.65 * a)
            break
    for nx in PHR:                                       # his line as type
        if nx['s'] <= t < nx['e']:
            fx.draw_phrase(fr, nx['text'], t - nx['s'], nx['e'] - nx['s'], cy=p.get('ty', nx['cy']), size=TYPE_SIZE, cx=540, maxw=900, times=nx['times'])
            break
    return fr


def frames_of(p, clean=False, raw_too=False):
    """every finished frame of a piece"""
    if p['kind'] == 'card':
        for k in range(p['n']):
            yield frame(p, k, None)
        return
    nb = W * H * 3
    if p.get('subs'):                                  # several pictures under one stretch of sound
        k = 0
        for j, s_ in enumerate(p['subs']):
            pr = reader(s_['clip'], s_['t'], s_['m'], s_.get('speed', 1.0))
            last = None
            for kk in range(s_['m']):
                buf = pr.stdout.read(nb)
                raw = last if len(buf) < nb else np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
                last = raw
                yield frame(p, k, raw, kk=kk, sub=dict(s_, j=j), clean=clean)
                k += 1
            pr.stdout.close()
            pr.wait()
        return
    pr = reader(p['clip'], p['t0'], 1 if p['kind'] == 'freeze' else p['n'])
    last = None
    for k in range(p['n']):
        if p['kind'] == 'freeze' and last is not None:
            raw = last
        else:
            buf = pr.stdout.read(nb)
            raw = last if len(buf) < nb else np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
            last = raw
        yield frame(p, k, raw, clean=clean)
    pr.stdout.close()
    pr.wait()


def stills():
    os.makedirs(R, exist_ok=True)
    only = [int(x) for x in sys.argv[2:]] if len(sys.argv) > 2 else None
    tiles = []
    for p in P:
        if only and p['i'] not in only:
            continue
        want = set()
        if p.get('subs'):
            off = 0
            for s_ in p['subs']:
                want.update({off + 1, off + s_['m'] // 2, off + s_['m'] - 1})
                off += s_['m']
        else:
            k0 = p['n'] // 2
            if p['kind'] in ('card', 'freeze'):
                k0 = p['n'] - 6
            want.update({0, k0, p['n'] - 1})
        if p.get('hit'):
            want.add(min(p['n'] - 1, int((p['hit'][0] + 0.3) * FPS)))
        if p.get('rate'):
            want.update({min(p['n'] - 1, int((p['rate'][1] + 0.5) * FPS)), min(p['n'] - 1, int((p['rate'][1] + 0.85) * FPS))})
        if p['i'] == 0:
            want.add(0)
        for k, fr in enumerate(frames_of(p)):
            if k in want:
                im = cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA)
                cv2.putText(im, f"{p['i']} {(p['at'] + k) / FPS:.2f}s", (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
                cv2.putText(im, f"{p['i']} {(p['at'] + k) / FPS:.2f}s", (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                tiles.append(im)
        for key in [key for key in fx._cache if key[0] in ('cap', 'phrase', 'counter')]:
            del fx._cache[key]
    per = 12
    rows = [np.hstack(tiles[i:i + per] + [np.zeros_like(tiles[0])] * (per - len(tiles[i:i + per]))) for i in range(0, len(tiles), per)]
    for j in range(0, len(rows), 3):
        cv2.imwrite(f'{R}/sheet{j // 3}.jpg', np.vstack(rows[j:j + 3]), [cv2.IMWRITE_JPEG_QUALITY, 86])
    print(VARIANT, 'pieces', len(P), 'seconds', round(TOTAL / FPS, 2), 'sheets', (len(rows) + 2) // 3, R)
    for p in P:
        print('  ', p['i'], p['mode'], p.get('clip', ''), f"{p['at'] / FPS:6.2f}", p['n'], [s_['m'] for s_ in p['subs']] if p.get('subs') else '')


def full():
    """chosen frames at full size, side by side at half size each: python3 trip_reel.py full out.jpg piece:frame [piece:frame ...]"""
    out, want = sys.argv[2], {}
    for a_ in sys.argv[3:]:
        i, k = a_.split(':')
        want.setdefault(int(i), set()).add(int(k))
    tiles = []
    for p in P:
        if p['i'] not in want:
            continue
        ks = {k if k >= 0 else p['n'] + k for k in want[p['i']]}
        for k, fr in enumerate(frames_of(p)):
            if k in ks:
                im = cv2.resize(fr, (540, 960), interpolation=cv2.INTER_AREA)
                cv2.putText(im, f"{p['i']}:{k} {(p['at'] + k) / FPS:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
                cv2.putText(im, f"{p['i']}:{k} {(p['at'] + k) / FPS:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                tiles.append(im)
    cv2.imwrite(out, np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(out, len(tiles))


def check():
    """every shot with a hidden print, as crops round the box (every third frame and the last), with the pixels applied:
    nothing of the print may peek out. A frame where the track gives no box is tagged, so a gap in the track shows"""
    os.makedirs(R, exist_ok=True)
    rows, T = [], 220
    for p in P:
        shots = [dict(s_, j=j) for j, s_ in enumerate(p['subs'])] if p.get('subs') else [None]
        if p['kind'] == 'card' or not any((s_ or p).get('mos') for s_ in shots):
            continue
        tiles = []
        nb = W * H * 3
        for s_ in shots:
            m = s_['m'] if s_ else (1 if p['kind'] == 'freeze' else p['n'])
            keys = (s_ or p).get('mos')
            if not keys:
                continue
            sp_ = s_.get('speed', 1.0) if s_ else 1.0
            pr = reader(s_['clip'] if s_ else p['clip'], s_['t'] if s_ else p['t0'], m, sp_)
            for kk in range(m):
                buf = pr.stdout.read(nb)
                if len(buf) < nb:
                    break
                if kk % 3 == 0 or kk == m - 1:
                    raw = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3).copy()
                    tc = (s_['t'] if s_ else p['t0']) + kk / FPS * sp_
                    x, y, w, h = mos_box(keys, tc)
                    done = apply_mos(raw, keys, tc)
                    half = int(max(w, h, 60) * 0.5 + 110)
                    cx, cy = int(x + w / 2), int(y + h / 2)
                    pad = cv2.copyMakeBorder(raw, half, half, half, half, cv2.BORDER_CONSTANT, value=(40, 40, 40))
                    im = cv2.resize(pad[cy:cy + 2 * half, cx:cx + 2 * half], (T, T), interpolation=cv2.INTER_AREA)
                    tag = f"{p['i']} {tc:.2f}" + ('' if done else ' NO BOX')
                    cv2.putText(im, tag, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 4)
                    cv2.putText(im, tag, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255) if done else (0, 0, 255), 1)
                    tiles.append(im)
            pr.stdout.close()
            pr.wait()
        for i in range(0, len(tiles), 16):
            rows.append(np.hstack(tiles[i:i + 16] + [np.zeros_like(tiles[0])] * (16 - len(tiles[i:i + 16]))))
    for j in range(0, len(rows), 6):
        cv2.imwrite(f'{R}/check{j // 6}.jpg', np.vstack(rows[j:j + 6]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(VARIANT, 'check sheets', (len(rows) + 5) // 6, 'rows', len(rows), R)


# ------------------------------------------------------------------------------------------------ sound
def rd(path):
    w = wave.open(path)
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)


def music(name, off, dur):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', f'{dur:.3f}', '-i', f'{B}/music/{name}', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64).reshape(-1, 2)
    x = sy.bq(sy.bq(x, 'hp', 110), 'lp', 11000)
    ref = np.sqrt((sy.bq(x, 'hp', 170) ** 2).mean()) + 1e-9
    return x * min(0.1 / ref, 0.2 / (np.sqrt((x ** 2).mean()) + 1e-9))


def loud_half(x, blk=2400):
    bl = np.sqrt((x[:len(x) // blk * blk].reshape(-1, blk) ** 2).mean(axis=1)) if len(x) >= blk else np.array([np.sqrt((x ** 2).mean() + 1e-9)])
    return float(np.sqrt((np.sort(bl)[len(bl) // 2:] ** 2).mean()))


def audio():
    os.makedirs(R, exist_ok=True)
    raw = np.memmap(project.AUDIO + 'master48.wav', dtype=np.int16, mode='r', offset=44)
    dn = np.memmap(project.AUDIO + 'master48_dn.wav', dtype=np.int16, mode='r', offset=44)
    n = TOTAL * SPF
    sp = np.zeros(n, dtype=np.float32)
    for p in P:
        if p['mode'] != 'sync':
            continue
        a = int(round((SL[p['clip']]['start'] + p['t0']) * SR))
        m = p['n'] * SPF
        x = 0.4 * raw[a:a + m].astype(np.float32) + 0.6 * dn[a + 480:a + m + 480].astype(np.float32)
        g = np.ones(m, dtype=np.float32)
        i0 = max(0, int(round((p['tin'] - p['t0']) * SR)))
        i1 = min(m, int(round((p['tout'] - p['t0']) * SR)))
        fi, fo = int(0.008 * SR), int(0.014 * SR)
        g[:i0] = 0
        g[i0:i0 + fi] = np.linspace(0, 1, fi)
        g[i1:] = 0
        g[i1 - fo:i1] = np.linspace(1, 0, fo)
        x = x * float(np.clip(SPEECH_REF / (loud_half(x[i0:i1]) + 1e-6), 0.4, 9.0)) * p.get('gain', 1.0)
        for l0, l1, lg in p.get('lift') or []:                 # a stranger's quiet line next to his loud one
            j0, j1 = max(0, int((l0 - p['t0']) * SR)), min(m, int((l1 - p['t0']) * SR))
            w = np.full(j1 - j0, lg, dtype=np.float32)
            r_ = int(0.02 * SR)
            w[:r_] = np.linspace(1, lg, r_)
            w[-r_:] = np.linspace(lg, 1, r_)
            x[j0:j1] = x[j0:j1] * w
        for b0, b1 in p['bleep']:                              # the word he offers, under a censor tone
            j0, j1 = max(0, int((b0 - p['t0']) * SR)), min(m, int((b1 - p['t0']) * SR))
            w = np.ones(j1 - j0)
            r_ = int(0.006 * SR)
            w[:r_] = np.linspace(0, 1, r_)
            w[-r_:] = np.linspace(1, 0, r_)
            x[j0:j1] = x[j0:j1] * (1 - w) + 1500.0 * np.sin(2 * np.pi * 1000 * np.arange(j1 - j0) / SR) * w
        sp[p['at'] * SPF:p['at'] * SPF + m] += x * g
    for v in VO:
        x = rd(f"{B}/vo/lines/{v['vid']}.wav")
        j0, j1 = int(v['a'] * SR), int(v['b'] * SR)
        x = x[j0:j1].copy()
        f = int(0.03 * SR)
        if v['a'] > 0:
            x[:f] *= np.linspace(0, 1, f)
        if v['b'] < VOL[v['vid']]['dur'] - 0.01:
            x[-f:] *= np.linspace(1, 0, f)
        i = int(v['at'] * SR)
        sp[i:i + len(x)] += x[:n - i]
    sp = np.stack([sp, sp], axis=1).astype(np.float64) / 32768.0 * 1.88
    level = np.zeros(n)
    for p in P:
        a, b = p['at'] * SPF, (p['at'] + p['n']) * SPF
        level[a:b] = p.get('mlev', {'vo': 0.40, 'sync': 0.29, 'freeze': 0.0, 'card': 0.0}[p['mode']])
        if p.get('mopen'):                                     # the music lands loud on the cut, then sits under the voice
            level[a:a + int(p['mopen'][0] * SR)] = p['mopen'][1]
    k = int(0.12 * SR)
    c = np.cumsum(np.pad(level, (k // 2 + 1, k // 2), mode='edge'))
    level = ((c[k:] - c[:-k]) / k)[:n]
    mus = np.zeros((n, 2))
    for M in MUSIC:
        x = music(M['file'], M['off'], M['e'] - M['s']) * M.get('gain', 1.0)
        m = len(x)
        env = np.ones(m)
        fi, fo = max(1, int(M.get('fi', 0.03) * SR)), max(1, int(M.get('fo', 0.04) * SR))
        env[:fi] = np.linspace(0, 1, fi)
        env[-fo:] *= np.linspace(1, 0, fo)
        i = int(M['s'] * SR)
        m = min(m, n - i)
        mus[i:i + m] += x[:m] * env[:m, None] * (level[i:i + m, None] if not M.get('flat') else M['flat'])
    hit = sy.bq(sy.bq(tension.impact(3.2), 'hp', 30), 'lp', 7000)
    hit *= 0.1 / (np.sqrt((hit ** 2).mean()) + 1e-9)
    for t_, g_ in HITS:
        sy.add(mus, hit, t_, g_)
    fxb = np.zeros((n, 2))
    for p in P:
        at = p['at'] / FPS
        if p.get('hit'):
            ht, kind = p['hit']
            x, g = lfx.effect({'k': 'ask_no' if kind == 'no' else 'ask_yes'})
            sy.add(fxb, x, at + ht, g * p.get('hitg', 0.62))
        if p.get('rate'):
            x, g = lfx.effect({'k': 'ask_yes'})
            sy.add(fxb, x, at + p['rate'][1] + 0.5, g * 0.62)
        if CHAOS and p['kind'] == 'shot' and p['i'] % 3 == 1 and p['mode'] == 'sync':
            x, g = lfx.effect({'k': 'whoosh'})
            sy.add(fxb, x, at - 0.08, g * 0.24)
        if p.get('subs'):
            off = 0
            for j, s_ in enumerate(p['subs']):
                if j:
                    x, g = lfx.effect({'k': 'cut'})
                    sy.add(fxb, x, at + off / FPS - 0.05, g * 0.30)
                off += s_['m']
    if CARD:
        x, g = lfx.effect({'k': 'riser', 'd': 0.9})
        sy.add(fxb, x, CARD['at'] / FPS - 0.9, g * 0.40)
    if HOLD:
        x, g = lfx.effect({'k': 'tick'})
        sy.add(fxb, x, HOLD['at'] / FPS, g * 0.5)
    mix = sp + mus + fxb
    for name, arr in (('premix', mix), ('music', mus), ('speech', sp)):
        w = wave.open(f'{R}/{name}.wav', 'wb')
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes())
        w.close()
    r = subprocess.run(['ffmpeg', '-nostats', '-i', R + '/premix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1])
    g = -14.0 - I
    for _ in range(3):                                     # the limiter takes a little off: measure the result and correct
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', R + '/premix.wav', '-af', f'volume={g:.2f}dB,alimiter=limit={LIMIT}:level=false:attack=3:release=60,aresample=48000',
                        '-c:a', 'pcm_s16le', R + '/mix.wav'], check=True)
        r2 = subprocess.run(['ffmpeg', '-nostats', '-i', R + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
        I2 = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r2)[-1])
        if abs(I2 + 14.0) <= 0.2:
            break
        g += -14.0 - I2
    print(VARIANT, 'mix', re.findall(r'I:\s+(-?[0-9.]+) LUFS', r2)[-1], 'LUFS, peak', re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', r2)[-1], 'dBFS,', round(n / SR, 2), 's')
    db = lambda v_: 20 * np.log10(v_ + 1e-9)
    for p in P:                                            # each piece: the voice (its louder half) against the music and the effects under it
        a, b = p['at'] * SPF, (p['at'] + p['n']) * SPF
        s_ = loud_half(sp[a:b, 0], 2400) if p['mode'] in ('sync', 'vo') else 0.0
        m_ = float(np.sqrt((mus[a:b] ** 2).mean()))
        f_ = float(np.sqrt((fxb[a:b] ** 2).mean()))
        print(f"  {p['i']:3d} {p['mode']:6s} {p['at'] / FPS:6.2f} {p['n'] / FPS:5.2f}s  voice {db(s_):6.1f}  music {db(m_):6.1f}  fx {db(f_):6.1f}  voice over music {db(s_) - db(m_):5.1f} dB")


def render():
    os.makedirs(R, exist_ok=True)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
                            '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-an', R + '/video.mp4'],
                           stdin=subprocess.PIPE)
    for p in P:
        for fr in frames_of(p):
            enc.stdin.write(fr.tobytes())
        for key in [key for key in fx._cache if key[0] in ('cap', 'phrase', 'counter')]:
            del fx._cache[key]
        print('piece', p['i'], 'of', len(P), flush=True)
    enc.stdin.close()
    enc.wait()
    mux()


def mux():
    """the rendered picture with the current mix: a new mix needs this step only, not a render"""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', R + '/video.mp4', '-i', R + '/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', ABR, '-aac_pns', '0',
                    '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', OUT], check=True)
    print(OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')


if __name__ == '__main__':
    {'stills': stills, 'check': check, 'audio': audio, 'render': render, 'mux': mux, 'full': full}[sys.argv[1]]()
