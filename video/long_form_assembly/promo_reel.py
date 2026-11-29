# promo_reel.py: a vertical promo reel (1080 x 1920) cut from a finished long form, in the same look. It teases and does not
# resolve: a real ask as a cold open, his recorded lines as type, a few asks with their X, one yes, the question with the answer
# held back behind a censor tone, the count, the winner hidden, and a card that sends people to the full video.
# The cut lives in reel_spec.py in the project folder (see reel_spec.example.py). Run from the project folder:
#   python3 promo_reel.py stills      one frame from every piece, as a sheet (reel/sheet.jpg)
#   python3 promo_reel.py audio       the mix, about -14 LUFS, with the speech and music levels printed
#   python3 promo_reel.py render      picture, then mux with the mix
# The vertical raw is used full frame. Captions and type stay inside the middle of the frame: the apps cover the bottom fifth
# and the right edge. The first frame is the cover, so open on a face. Nothing on screen but the site as a link.
import sys, os, json, wave, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

B = os.getcwd()
R = B + '/reel'
sys.path.insert(0, B)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'counter_reel'))
import project
A = project.AUDIO
import retro as fx
fx.W, fx.H = 1080, 1920                     # the drawing helpers read these when they run
import synth as sy
import ring
import tension
from vomap import VOMAP

W, H, FPS, SR = 1080, 1920, 30, 48000
SPF = SR // FPS
SRC = dict(project.SRC)                     # 'V' is the vertical raw. The spec can add sources (a posted video, say)
VOW = json.load(open(B + '/vo_words.json'))
VOL = json.load(open(B + '/vo_lines.json'))
KINDS = []                                  # the result of every ask of the count, in order ('no', 'yes', 'name')
OUT = B + '/reel/promo_reel.mp4'
MUSIC = {'hook': ('hook.mp3', 1.0), 'reveal': ('reveal.mp3', 0.8)}       # files in music/, and a level for each
HOLD_LINES = ('HIS ANSWER IS IN', 'THE FULL', 'VIDEO')
TITLE_LINES = ('THE TITLE', 'OF THE VIDEO')
BRAND_WORD = 'BRAND'
CTA = 'FULL VIDEO ON YOUTUBE'               # words only, never a platform's logo
SITE = 'stradvert.org'
CHANNEL = None                              # dict(name, handle, avatar, thumb, title=(line, line)): the end card shows his channel

# ------------------------------------------------------------------------------------------------ the cut
P, VO, CAPS = [], [], []
_t = 0


def add(**p):
    global _t
    p['at'] = _t
    p['i'] = len(P)
    P.append(p)
    _t += p['n']
    return p


def vo_shots(vid, shots, lead=0.10, tail=0.15, **o):
    """a recorded line over silent pictures: the pictures last as long as he takes to say it"""
    n = round((VOL[vid]['dur'] + lead + tail) * FPS)
    VO.append((vid, _t / FPS + lead, o.get('cy', 1290)))
    per = [n // len(shots)] * len(shots)
    per[-1] += n - sum(per)
    for (src, t0, extra), m in zip(shots, per):
        add(kind='shot', mode='vo', src=src, t0=t0, n=m, **dict(o, **extra))


def sync(a, b, words, hit=None, groups=None):
    """a stretch with its own sound. words: (text, start, end) on the source. hit: (source time, 'no' or 'yes')"""
    f0, f1 = int(np.floor(a * FPS)), int(np.ceil(b * FPS))
    p = add(kind='shot', mode='sync', src='V', t0=f0 / FPS, n=f1 - f0, tin=a, tout=b, nat=1.0)
    if hit:
        p['hit'] = (hit[0] - p['t0'], hit[1])
    gid, left = len(CAPS) * 100, list(groups or [len(words)])
    for w, s, e in words:                              # groups: how many words on each caption line
        if left[0] == 0:
            left.pop(0)
            gid += 1
        left[0] -= 1
        CAPS.append([w, p['at'] / FPS + (s - p['t0']), p['at'] / FPS + (e - p['t0']), gid])
    return p


exec(open(B + '/reel_spec.py').read())      # the cut: calls sync(), vo_shots() and add(), and sets HOLD and CARD
TOTAL = _t


# ------------------------------------------------------------------------------------------------ captions and type
def cap_groups():
    """two to four words on one line, in the groups given with each stretch"""
    out = []
    for w in CAPS:
        if out and out[-1][-1][3] == w[3]:
            out[-1].append(w)
        else:
            out.append([w])
    G = [dict(s=g[0][1] - 0.06, e=g[-1][2] + 0.22, words=[(w[0], w[1], w[2]) for w in g]) for g in out]
    for a, b in zip(G, G[1:]):
        a['e'] = min(a['e'], b['s'])
    return G


def phrases():
    """each recorded line as big type in his own words, each word arriving as he says it"""
    out = []
    for vid, at, cy in VO:
        ty = VOMAP[vid]['ty']
        ph = [x.strip().lstrip('!') for x in ty.split(' / ')]
        ws = VOW[vid]
        k = 0
        starts = []
        for x in ph:
            n = len(fx.parse_phrase(x))
            starts.append((x, [w[1] for w in ws[k:k + n]]))
            k += n
        for j, (x, tm) in enumerate(starts):
            s = at + tm[0] - 0.06
            e = (at + starts[j + 1][1][0] - 0.08) if j + 1 < len(starts) else at + VOL[vid]['dur'] + 0.2
            out.append(dict(s=s, e=e, text=x, times=[at + q - s for q in tm], cy=cy))
    return out


GROUPS = cap_groups()
PHR = phrases()


# ------------------------------------------------------------------------------------------------ cards
def hold_card():
    lay = Image.new('RGBA', (1000, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx = 500
    d.ellipse([cx - 70, 16, cx + 70, 156], fill=fx.LIME + (255,))
    d.rounded_rectangle([cx - 34, 52, cx - 11, 120], 6, fill=fx.INK + (255,))
    d.rounded_rectangle([cx + 11, 52, cx + 34, 120], 6, fill=fx.INK + (255,))
    f2, f = fx.F('m7', 58), fx.F('m8', 112)
    for text, font, y, col in ((HOLD_LINES[0], f2, 196, fx.LIME + (255,)), (HOLD_LINES[1], f, 270, (255, 255, 255, 255)), (HOLD_LINES[2], f, 392, (255, 255, 255, 255))):
        d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=col)
    return fx.to_np(fx.shadowed(lay, 16, 0.6, 8))


def end_card():
    if CHANNEL:
        return channel_card()
    """the last card: what the video is and where it is. No platform logo, the only link is the site"""
    bg = Image.new('RGB', (W, H), (8, 14, 9))
    glow = Image.new('RGB', (W, H), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([140, 180, 940, 980], fill=(52, 96, 18))
    bg = Image.blend(bg, Image.eval(glow.filter(ImageFilter.GaussianBlur(190)), lambda v: min(255, int(v * 1.25))), 0.75)
    base = cv2.cvtColor(np.asarray(bg), cv2.COLOR_RGB2BGR)
    parts = []
    icon = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    icon.alpha_composite(fx.brand_icon(240), (30, 30))
    parts.append((fx.to_np(fx.shadowed(icon, 18, 0.5, 8)), 540, 470, 0.10, True))
    f = fx.F('m8', 80)
    y = 690
    for k, text in enumerate(TITLE_LINES):
        lay = Image.new('RGBA', (1060, 130), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.text((530 - d.textlength(text, font=f) / 2, 14), text, font=f, fill=(255, 255, 255, 255))
        parts.append((fx.to_np(fx.shadowed(lay, 10, 0.5, 5)), 540, y, 0.32 + 0.12 * k, False))
        y += 104
    lay = Image.new('RGBA', (700, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tw = d.textlength(BRAND_WORD, font=f)
    d.rounded_rectangle([350 - tw / 2 - 26, 16, 350 + tw / 2 + 26, 136], 18, fill=fx.LIME + (255,))
    d.text((350 - tw / 2, 28), BRAND_WORD, font=f, fill=fx.INK + (255,))
    parts.append((fx.to_np(fx.shadowed(lay, 12, 0.5, 6)), 540, y + 12, 0.70, False))
    f3 = fx.F('m8', 52)
    lay = Image.new('RGBA', (980, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    text = CTA
    tw = d.textlength(text, font=f3)
    x0 = 490 - (tw + 74) / 2
    d.rounded_rectangle([x0 - 40, 30, x0 + tw + 74 + 40, 150], 60, fill=(255, 255, 255, 255))
    d.polygon([(x0, 62), (x0, 118), (x0 + 46, 90)], fill=fx.INK + (255,))
    d.text((x0 + 74, 58), text, font=f3, fill=fx.INK + (255,))
    parts.append((fx.to_np(fx.shadowed(lay, 16, 0.55, 8)), 540, 1270, 1.05, True))
    f4 = fx.F('m6', 42)
    lay = Image.new('RGBA', (700, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((350 - d.textlength(SITE, font=f4) / 2, 18), SITE, font=f4, fill=(255, 255, 255, 215))
    parts.append((fx.to_np(lay), 540, 1420, 1.45, False))
    return base, parts


def channel_card():
    """the last card as his channel and the video itself, built from his own screenshot of the channel page: the avatar and the
    thumbnail are cut from it, the words are set fresh. No platform logo, no view or subscriber counts, no other videos,
    no owner buttons, no phone status bar. He asked for "that screen at end" once the video was up"""
    bg = Image.new('RGB', (W, H), (15, 15, 15))
    glow = Image.new('RGB', (W, H), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([190, 40, 890, 640], fill=(44, 84, 14))
    bg = Image.blend(bg, glow.filter(ImageFilter.GaussianBlur(200)), 0.55)
    base = cv2.cvtColor(np.asarray(bg), cv2.COLOR_RGB2BGR)
    parts = []
    f3 = fx.F('m8', 52)
    lay = Image.new('RGBA', (980, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tw = d.textlength(CTA, font=f3)
    x0 = 490 - (tw + 74) / 2
    d.rounded_rectangle([x0 - 40, 30, x0 + tw + 74 + 40, 150], 60, fill=(255, 255, 255, 255))
    d.polygon([(x0, 62), (x0, 118), (x0 + 46, 90)], fill=fx.INK + (255,))
    d.text((x0 + 74, 58), CTA, font=f3, fill=fx.INK + (255,))
    parts.append((fx.to_np(fx.shadowed(lay, 16, 0.55, 8)), 540, 350, 0.10, True))
    th = Image.open(B + '/' + CHANNEL['thumb']).convert('RGB')
    tw_, th_ = 900, round(900 * th.height / th.width)
    th = th.resize((tw_, th_), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    mask = Image.new('L', (tw_, th_), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw_ - 1, th_ - 1], 34, fill=255)
    lay = Image.new('RGBA', (tw_ + 80, th_ + 80), (0, 0, 0, 0))
    lay.paste(th, (40, 40), mask)
    parts.append((fx.to_np(fx.shadowed(lay, 24, 0.6, 12)), 540, 730, 0.32, False))
    f = fx.F('m7', 42)
    y = 1040
    for k, text in enumerate(CHANNEL['title']):
        lay = Image.new('RGBA', (1060, 90), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.text((530 - d.textlength(text, font=f) / 2, 14), text, font=f, fill=(255, 255, 255, 255))
        parts.append((fx.to_np(lay), 540, y, 0.62 + 0.08 * k, False))
        y += 62
    lay = Image.new('RGBA', (980, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 20, 970, 236], 54, fill=(36, 36, 36, 255))
    av = Image.open(B + '/' + CHANNEL['avatar']).convert('RGB').resize((176, 176), Image.LANCZOS)
    m = Image.new('L', (176, 176), 0)
    ImageDraw.Draw(m).ellipse([5, 5, 170, 170], fill=255)
    lay.paste(av, (40, 40), m)
    d.text((250, 62), CHANNEL['name'], font=fx.F('m8', 68), fill=(255, 255, 255, 255))
    d.text((252, 150), CHANNEL['handle'], font=fx.F('m6', 40), fill=(175, 175, 175, 255))
    parts.append((fx.to_np(fx.shadowed(lay, 16, 0.5, 8)), 540, 1290, 0.95, True))
    f4 = fx.F('m6', 40)
    lay = Image.new('RGBA', (700, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((350 - d.textlength(SITE, font=f4) / 2, 18), SITE, font=f4, fill=(255, 255, 255, 205))
    parts.append((fx.to_np(lay), 540, 1462, 1.40, False))
    return base, parts


_cards = {}


# ------------------------------------------------------------------------------------------------ pictures
def reader(p, count=None):
    n = p['n'] if count is None else count
    if p['src'] != 'V':                              # anything that is not the vertical raw is scaled to fill
        vf = 'scale=1080:1920:flags=lanczos:in_range=tv:out_range=pc,format=bgr24'
    else:
        vf = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24'
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{p['t0']:.4f}", '-i', SRC[p['src']], '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', '-'],
                            stdout=subprocess.PIPE, bufsize=10 ** 8)


def push(fr, z):
    if z <= 1.001:
        return fr
    w, h = int(W / z), int(H / z)
    x, y = (W - w) // 2, int((H - h) * 0.42)
    return cv2.resize(fr[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LINEAR)


def frame(p, k, raw):
    t = (p['at'] + k) / FPS
    u = k / FPS
    if p['kind'] == 'card':
        if 'end' not in _cards:
            _cards['end'] = end_card()
        base, parts = _cards['end']
        fr = base.copy()
        for ov, cx, cy, at, pop in parts:
            a = (u - at) / 0.22
            if a > 0:
                fx.blend_scaled(fr, ov, cx, cy + (1 - fx.ease(a)) * 26, max(0.3, fx.back(a)) if pop else 1.0, min(1.0, a * 1.4))
        return fr
    fr = push(raw.copy(), 1.0 + 0.05 * (k / max(1, p['n'] - 1)) if p['kind'] == 'shot' else 1.06 + 0.05 * fx.ease(u / 2.4))
    if p.get('mosaic'):
        fr = fx.mosaic(fr, 64)
        fr = (fr.astype(np.float32) * 0.62).astype(np.uint8)
    if p['mode'] == 'vo' and not p.get('mosaic'):
        fr = cv2.LUT(fr, fx.lut_cine())
    if p.get('dark'):
        fr = (fr.astype(np.float32) * (1 - p['dark'])).astype(np.uint8)
    if p.get('hit'):
        ht, kind = p['hit']
        if u >= ht:
            if kind == 'no':
                fr = fx.bw_grain(fr, fx.ease((u - ht) / 0.08), p['i'] * 1000 + k, grain=0)
            st = fx.stamp_img(kind, 330)
            fx.blend_scaled(fr, st, 540, 800, max(0.25, fx.back((u - ht) / 0.2)), min(1.0, (u - ht) / 0.06))
    if p['mode'] == 'vo':
        fx.vignette(fr, 0.3)
    if p.get('counter'):
        n = int(np.clip((u - 0.45) / 1.75 * len(KINDS), 0, len(KINDS)))
        ov = fx.counter_img(KINDS[:n])
        fx.blend_scaled(fr, ov, 540, 760, 1.27 * max(0.4, fx.back(u / 0.3)), min(1.0, u / 0.15))
    if p['kind'] == 'freeze':
        fr = (fr.astype(np.float32) * (1 - 0.5 * fx.ease(u / 0.15))).astype(np.uint8)
        if 'hold' not in _cards:
            _cards['hold'] = hold_card()
        fx.blend_scaled(fr, _cards['hold'], 540, 880, max(0.3, fx.back((u - 0.05) / 0.22)), min(1.0, max(0.0, (u - 0.05) / 0.08)))
    for gi, c in enumerate(GROUPS):                      # captions on the real sound
        if c['s'] <= t < c['e']:
            ki = 0
            for i, wd in enumerate(c['words']):
                if t >= wd[1] - 0.04:
                    ki = i
            ov = fx.cap_img(('reel', gi), ki, c['words'], size=60)
            a = fx.ease((t - c['s']) / 0.10)
            fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, 1300 + (1 - a) * 14, 0.35 + 0.65 * a)
            break
    for nx in PHR:                                       # his line as type
        if nx['s'] <= t < nx['e']:
            fx.draw_phrase(fr, nx['text'], t - nx['s'], nx['e'] - nx['s'], cy=nx['cy'], size=90, cx=540, maxw=880, times=nx['times'])
            break
    return fr


def frames_of(p):
    """every finished frame of a piece"""
    if p['kind'] == 'card':
        for k in range(p['n']):
            yield frame(p, k, None)
        return
    pr = reader(p, 1 if p['kind'] == 'freeze' else None)
    nb = W * H * 3
    last = None
    for k in range(p['n']):
        if p['kind'] == 'freeze' and last is not None:
            raw = last
        else:
            buf = pr.stdout.read(nb)
            raw = last if len(buf) < nb else np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
            last = raw
        yield frame(p, k, raw)
    pr.stdout.close()
    pr.wait()


def stills():
    os.makedirs(R, exist_ok=True)
    tiles = []
    for p in P:
        k0 = p['n'] // 2
        if p.get('hit'):
            k0 = min(p['n'] - 1, int((p['hit'][0] + 0.3) * FPS))
        if p['kind'] in ('card', 'freeze'):
            k0 = p['n'] - 8
        if p.get('counter'):
            k0 = p['n'] - 30
        for k, fr in enumerate(frames_of(p)):
            if k == k0:
                im = cv2.resize(fr, (270, 480))
                cv2.putText(im, f"{p['i']} {p['at'] / FPS:.1f}s", (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                tiles.append(im)
                break
    rows = [np.hstack(tiles[i:i + 9] + [np.zeros_like(tiles[0])] * (9 - len(tiles[i:i + 9]))) for i in range(0, len(tiles), 9)]
    cv2.imwrite(R + '/sheet.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('pieces', len(P), 'seconds', round(TOTAL / FPS, 2), R + '/sheet.jpg')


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


def audio():
    os.makedirs(R, exist_ok=True)
    raw = np.memmap(A + 'master48.wav', dtype=np.int16, mode='r', offset=44)
    dn = np.memmap(A + 'master48_dn.wav', dtype=np.int16, mode='r', offset=44)
    n = TOTAL * SPF
    sp = np.zeros(n, dtype=np.float32)
    for p in P:
        if p['kind'] != 'shot' or p['src'] != 'V' or not p.get('nat'):
            continue
        a = int(round(p['t0'] * SR))
        m = p['n'] * SPF
        x = 0.4 * raw[a:a + m].astype(np.float32) + 0.6 * dn[a + 480:a + m + 480].astype(np.float32)
        g = np.ones(m, dtype=np.float32)
        if p['mode'] == 'sync':
            i0 = max(0, int(round(p['tin'] * SR)) - a)
            i1 = min(m, int(round(p['tout'] * SR)) - a)
            fi, fo = int(0.008 * SR), int(0.014 * SR)
            g[:i0] = 0
            g[i0:i0 + fi] = np.linspace(0, 1, fi)
            g[i1:] = 0
            g[i1 - fo:i1] = np.linspace(1, 0, fo)
            s_ = x[i0:i1]
            bl = np.sqrt((s_[:len(s_) // 2400 * 2400].reshape(-1, 2400) ** 2).mean(axis=1))
            ref = np.sqrt((np.sort(bl)[len(bl) // 2:] ** 2).mean())
            x = x * float(np.clip(2600.0 / (ref + 1e-6), 0.4, 9.0))
        else:
            f = int(0.05 * SR)
            g[:f] = np.linspace(0, 1, f)
            g[-f:] = np.linspace(1, 0, f)
            x = x * p['nat']
        sp[p['at'] * SPF:p['at'] * SPF + m] += x * g
    for vid, at, _ in VO:
        x = rd(f'{B}/vo/lines/{vid}.wav')
        i = int(at * SR)
        sp[i:i + len(x)] += x[:n - i]
    sp = np.stack([sp, sp], axis=1).astype(np.float64) / 32768.0 * 1.88        # the voice sits where it does in the long form's mix
    # music: the hook track until the pause, the reveal track from the count to the card
    level = np.zeros(n)
    for p in P:
        a, b = p['at'] * SPF, (p['at'] + p['n']) * SPF
        level[a:b] = {'vo': 0.39, 'sync': 0.27, 'freeze': 0.0, 'card': 0.0}[p['mode']]
    k = int(0.25 * SR)
    c = np.cumsum(np.pad(level, (k // 2 + 1, k // 2), mode='edge'))
    level = ((c[k:] - c[:-k]) / k)[:n]
    mus = np.zeros((n, 2))
    t_hold, t_count, t_card = HOLD['at'] / FPS, [p for p in P if p.get('counter')][0]['at'] / FPS, CARD['at'] / FPS

    def lay(x, t0, fade_in=0.05, fade_out=0.04):
        m = len(x)
        env = np.ones(m)
        fi, fo = int(fade_in * SR), int(fade_out * SR)
        env[:fi] = np.linspace(0, 1, fi)
        env[-fo:] *= np.linspace(1, 0, fo)
        i = int(t0 * SR)
        m = min(m, n - i)
        mus[i:i + m] += x[:m] * env[:m, None]
    lay(music(MUSIC['hook'][0], 0, t_hold - 0.25) * MUSIC['hook'][1], 0.25)
    lay(music(MUSIC['reveal'][0], 0, t_card - t_count) * MUSIC['reveal'][1], t_count, fade_out=0.05)     # a track that grows is held back so it stays under him
    mus *= level[:, None]
    hit = sy.bq(sy.bq(tension.impact(3.4), 'hp', 30), 'lp', 7000)
    hit *= 0.1 / (np.sqrt((hit ** 2).mean()) + 1e-9)
    sy.add(mus, hit, t_card + 0.03, 1.15)
    # effects: a blip on each X, the jingle on the yes, the censor tone on the held answer
    fxb = np.zeros((n, 2))
    for p in P:
        if p.get('hit'):
            ht, kind = p['hit']
            sy.add(fxb, ring.no_blip() if kind == 'no' else ring.yes_jingle(), p['at'] / FPS + ht, (0.7 if kind == 'no' else 1.0) * 0.62)
    m = int(0.62 * SR)
    tone = np.sin(2 * np.pi * 1000 * np.arange(m) / SR)
    r_ = int(0.006 * SR)
    tone[:r_] *= np.linspace(0, 1, r_)
    tone[-r_:] *= np.linspace(1, 0, r_)
    sy.add(fxb, np.stack([tone, tone], axis=1) * 0.11, t_hold, 0.62)
    mix = sp + mus + fxb
    for name, arr in (('premix', mix), ('music', mus), ('speech', sp)):
        w = wave.open(f'{R}/{name}.wav', 'wb')
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes())
        w.close()
    import re
    r = subprocess.run(['ffmpeg', '-nostats', '-i', R + '/premix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', R + '/premix.wav', '-af', f'volume={-14.0 - I:.2f}dB,alimiter=limit=0.87:level=false:attack=3:release=60,aresample=48000',
                    '-c:a', 'pcm_s16le', R + '/mix.wav'], check=True)
    r2 = subprocess.run(['ffmpeg', '-nostats', '-i', R + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print('mix', re.findall(r'I:\s+(-?[0-9.]+) LUFS', r2)[-1], 'LUFS, peak', re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', r2)[-1], 'dBFS,', round(n / SR, 2), 's')
    db = lambda v: round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9), 1)
    for name, a, b in (('first ten seconds', 0.2, 10.0), ('count', t_count, t_count + 7), ('last stretch', t_card - 8, t_card)):
        print(f'   {name}: speech {db(sp[int(a * SR):int(b * SR)])} music {db(mus[int(a * SR):int(b * SR)])}')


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
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', R + '/video.mp4', '-i', R + '/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                    '-shortest', OUT], check=True)
    print(OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')


if __name__ == '__main__':
    {'stills': stills, 'audio': audio, 'render': render}[sys.argv[1]]()
