# A set of three reels on one held shot (a balcony at sunset), made only from the footage of that trip.
#   value : 18 s. The client's two messages and the dashboard crop land on the beat, a highlight on each,
#           then three takeaways on frosted glass. Loops with no join.
#   loop  : 6 s. His line over the sunset, nothing else. Loops with no join.
#   mont  : 9.6 s. His line stays up and a bracket line changes with each shot (balcony, cobbles, terrace,
#           tower, him), then back to the balcony. Loops with no join.
#   python3 -I reel_set.py <workdir> <jobdir> value|loop|mont plan|stills [t ...]|render out.mp4
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, sys.argv[1])
import plate as P, cards as C
import flex_reel as R1
S = sys.argv[2]; WHICH = sys.argv[3]; MODE = sys.argv[4]
FPS = 30; BEAT = 18
FONT = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
YEL = (252, 239, 0)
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
    x, y = int(round(x)), int(round(y)); h, w = rgba.shape[:2]; H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or op <= 0.003: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = src[:, :, 3:4] / 255.0 * op
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = np.clip(reg * (1 - a) + src[:, :, :3] * a + 0.5, 0, 255).astype(np.uint8)


def over_c(dst, rgba, cx, cy, s=1.0, op=1.0):
    """centred, scaled"""
    if abs(s - 1) > 1e-4:
        nw, nh = max(2, int(round(rgba.shape[1] * s))), max(2, int(round(rgba.shape[0] * s)))
        rgba = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    over(dst, rgba, cx - rgba.shape[1] / 2.0, cy - rgba.shape[0] / 2.0, op)


_gm = {}


def _rmask(w, h, r):
    k = (w, h, r)
    if k not in _gm:
        im = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(im).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], max(0, r * 2), fill=255)
        _gm[k] = (np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255.0)[:, :, None]
        if len(_gm) > 600: _gm.clear()
    return _gm[k]


def glass(fr, x, y, w, h, r=28, a=1.0, tint=0.46):
    """a frosted panel: what is behind it blurred and dimmed, a hairline of light round the edge"""
    x, y, w, h, r = int(round(x)), int(round(y)), int(round(w)), int(round(h)), int(round(r))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(fr.shape[1], x + w), min(fr.shape[0], y + h)
    if x1 - x0 < 12 or y1 - y0 < 12 or a <= 0.01: return
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    sm = cv2.resize(reg, (max(2, (x1 - x0) // 10), max(2, (y1 - y0) // 10)), interpolation=cv2.INTER_AREA)
    bl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 2.6), (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
    bl = bl * (1 - tint) + 14.0 * tint + 8.0
    m = _rmask(w, h, r)[y0 - y:y1 - y, x0 - x:x1 - x] * float(min(1.0, a))
    fr[y0:y1, x0:x1] = np.clip(reg * (1 - m) + bl * m, 0, 255).astype(np.uint8)
    k = ('edge', w, h, r)
    if k not in _gm:
        im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle([1, 1, w * 2 - 2, h * 2 - 2], r * 2, outline=(255, 255, 255, 78), width=3)
        _gm[k] = np.array(im.resize((w, h), Image.LANCZOS))
    over(fr, _gm[k], x, y, a)


def ramp(t, t0, d):
    return float(np.clip((t - t0) / d, 0.0, 1.0))


def smooth(u):
    return u * u * (3 - 2 * u)


class Line:
    """one centred line of type at a top y"""
    def __init__(self, text, size, y, weight='SemiBold', col=(255, 255, 255)):
        self.sp, self.pad, self.w, self.h = sprite(text, size, weight, col)
        self.x = 540 - self.w / 2.0; self.y = y; self.text = text
        self.box = [round(self.x), y, round(self.x + self.w), round(y + self.h)]

    def draw(self, fr, op=1.0, dy=0.0, s=1.0):
        if op <= 0.003: return
        if abs(s - 1) > 1e-4: over_c(fr, self.sp, 540, self.y + self.h / 2.0 + dy, s, op)
        else: over(fr, self.sp, self.x - self.pad, self.y - self.pad + dy, op)


def tpop(t):          # seconds since a line arrived -> (scale, opacity, rise)
    d = 0.26; u = min(max(t, 0) / d, 1.0)
    s = 1 - 0.12 * np.exp(-6.0 * u) * np.cos(7.0 * u) if u < 1 else 1.0
    return s, min(max(t, 0) / 0.07, 1.0), (1 - min(u * 1.8, 1.0)) ** 2 * 12


def guides(im):
    g = im.copy()
    cv2.rectangle(g, (0, 285), (1079, 1635), (0, 255, 255), 2)          # centre 4:5
    cv2.rectangle(g, (60, 220), (960, 1500), (255, 0, 255), 1)          # clear of the app's buttons
    return g


# ---------------------------------------------------------------------------------------------- value
if WHICH == 'value':
    N = 18 * FPS
    Z0, DZ = 1.12, 0.05
    A_OUT = (540.0, 390.0); A_REF = (735.0, 36.0 + 390.0 / Z0)
    HOOK = ['A client messaged me', 'after Black Friday.']           # has to be true of every card under it: one crop covers a longer date range than the others, and shows its own range
    HEAD = ["What I'd take from that", 'if you run ads:']
    PILLS = [('1', "Don't kill old winners", '(check what still wins on cold audiences)'),
             ('2', 'Follow the spend', "(that's where the platform put the budget)"),
             ('3', 'Build a bench', '(it was all of them together, not one hero ad)')]
    T_CARD = (1.8, 3.0, 4.2); T_HL = (5.4, 6.6, 7.8); T_SWAP = 9.0
    T_PILL = (10.2, 11.4, 12.6); T_END = 16.2; T_BACK = 16.8
    PW, PH, PGAP, PTOP, PR = 820, 150, 22, 515, 38

    def zoom(k): return Z0 + DZ * (1 - np.cos(2 * np.pi * (k % N) / N)) / 2
    def phase(k): return k

    # the card sources before the tilt, so a highlight can be laid on the crop itself
    def sources():
        U = C.U
        wa = Image.open(U + C.FILES['msg_a']).convert('RGB'); box = (30, 0, 1035, 242); a = wa.crop(box)
        mA = C.bubble_mask(a, (400 - box[0], 30 - box[1])); ys, xs = np.where(mA > 0); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        A = a.crop(bb); mA = C.soft(mA[bb[1]:bb[3], bb[0]:bb[2]])
        m50 = Image.open(U + C.FILES['msg_c']).convert('RGB'); mC = C.bubble_mask(m50, (500, 30)); ys, xs = np.where(mC > 0)
        bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); Cc = m50.crop(bb); mC = C.soft(mC[bb[1]:bb[3], bb[0]:bb[2]])
        d = Image.open(U + C.FILES['dash']).convert('RGB'); tbl = d.crop((582, 852, 1110, 1064)); chip = d.crop((662, 97, 994, 149))
        B = Image.new('RGB', (tbl.width, chip.height + tbl.height), (255, 255, 255)); B.paste(chip, (2, 0)); B.paste(tbl, (0, chip.height))
        mB = Image.new('L', B.size, 0); ImageDraw.Draw(mB).rounded_rectangle((0, 0, B.width - 1, B.height - 1), radius=16, fill=255)
        return {'A': (A, mA, 720, 1.1), 'B': (B, np.array(mB), 820, -0.7), 'C': (Cc, mC, 720, 0.6)}

    # highlight boxes on each source crop (x0, y0, x1, y1, start, length as a share of the stroke) and how they mix
    # word edges measured on the crops (wordgaps.py), so a box never touches the word beside it
    HL = {'A': ('screen', [(278, 30, 531, 86, 0.0, 0.36), (791, 30, 925, 86, 0.36, 0.22), (30, 96, 296, 152, 0.58, 0.42)]),   # three phrases of the first message, one box each
          'B': ('mult', [(300, 127, 419, 158, 0.0, 1.0), (300, 208, 408, 239, 0.0, 1.0)]),        # the two purchase values
          'C': ('screen', [(402, 94, 956, 152, 0.0, 1.0)])}                                        # the total in the second message, with the words that say what the total is
    HL_LEN = {'A': 0.50, 'B': 0.26, 'C': 0.34}
    _cc = {}

    def card(key, prog, SRC):
        q = int(round(min(max(prog, 0), 1) * 24))
        if (key, q) in _cc: return _cc[(key, q)]
        im, m, w, tilt = SRC[key]
        if q > 0:
            mode, boxes = HL[key]; p = q / 24.0
            ss = 3; base = np.array(im).astype(np.float32)
            lay = Image.new('L', (im.width * ss, im.height * ss), 0); dr = ImageDraw.Draw(lay)
            for x0, y0, x1, y1, st, ln in boxes:
                u = float(np.clip((p - st) / ln, 0, 1)); u = 1 - (1 - u) ** 2
                if u <= 0: continue
                xe = x0 + (x1 - x0) * u
                if xe - x0 >= 3: dr.rounded_rectangle([x0 * ss, y0 * ss, xe * ss, y1 * ss], radius=int(min(10 * ss, (xe - x0) * ss / 2)), fill=255)
            a = (np.asarray(lay.resize(im.size, Image.LANCZOS)).astype(np.float32) / 255.0)[:, :, None]
            y = np.array(YEL, np.float32)
            if mode == 'mult': out = base * (1 - a * 0.80) + base * y / 255.0 * a * 0.80
            else: out = base * (1 - a * 0.30) + y * a * 0.30
            im = Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
        _cc[(key, q)] = C.card(im, m, w, tilt)
        return _cc[(key, q)]

    def pill_layers():
        out = []; ss = 2
        for num, title, sub in PILLS:
            im = Image.new('RGBA', (PW * ss, PH * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            fn, ft, fs = font('Bold', 58 * ss), font('SemiBold', 41 * ss), font('Medium', 27 * ss)
            nw = d.textlength(num, font=fn)
            d.text((60 * ss - nw / 2, 38 * ss), num, font=fn, fill=YEL + (255,))
            d.text((112 * ss, 27 * ss), title, font=ft, fill=(255, 255, 255, 255))
            d.text((112 * ss, 86 * ss), sub, font=fs, fill=(222, 222, 228, 255))
            wid = max(d.textlength(title, font=ft), d.textlength(sub, font=fs)) / ss
            assert 112 + wid < PW - 30, (title, wid)
            out.append(np.array(im.resize((PW, PH), Image.LANCZOS)))
        return out

    def setup():
        G = {}
        G['hook'] = [Line(t, 46, 280 + i * 56) for i, t in enumerate(HOOK)]
        G['head'] = [Line(t, 46, 280 + i * 56) for i, t in enumerate(HEAD)]
        G['src'] = sources(); G['pills'] = pill_layers()
        pos = {}; y = 404
        for k, xo in zip('ABC', (-8, 10, -4)):
            rgba, pad = card(k, 0, G['src']); h = rgba.shape[0] - 2 * pad
            pos[k] = (540 + xo, y + h / 2.0); y += h - 20
        G['pos'] = pos; G['cards_end'] = y + 20
        return G

    def plates_for(ks, D):
        R1.zoom = zoom; R1.A_REF = A_REF; R1.A_OUT = A_OUT
        return R1.plates(list(ks), D)

    def compose(k, bg, G):
        t = k / FPS; fr = bg.copy()
        for key, tin, thl, off in zip('ABC', T_CARD, T_HL, (0.06, 0.03, 0.0)):
            st = R1.pop(t - tin)
            if st is None: continue
            s, op, rise = st; s2, op2, r2 = R1.leave(t - T_SWAP - off); s *= s2; op *= op2; rise += r2
            if op <= 0.003: continue
            rgba, pad = card(key, (t - thl) / HL_LEN[key], G['src'])
            cx, cy = G['pos'][key]; over_c(fr, rgba, cx, cy + rise, s, op)
        for i, (lay, tin, off) in enumerate(zip(G['pills'], T_PILL, (0.06, 0.03, 0.0))):
            st = R1.pop(t - tin)
            if st is None: continue
            s, op, rise = st; s2, op2, r2 = R1.leave(t - T_END - off); s *= s2; op *= op2; rise += r2
            if op <= 0.003: continue
            cx, cy = 540, PTOP + i * (PH + PGAP) + PH / 2.0 + rise
            glass(fr, cx - PW * s / 2.0, cy - PH * s / 2.0, PW * s, PH * s, PR * s, op)
            over_c(fr, lay, cx, cy, s, op)
        a_hook = 1 - ramp(t, T_SWAP, 0.18) if t < 12 else smooth(ramp(t, T_BACK, 0.30))
        a_head = smooth(ramp(t, T_SWAP + 0.10, 0.24)) * (1 - ramp(t, T_END, 0.20))
        for ln in G['hook']: ln.draw(fr, a_hook, -6 * (1 - a_hook) if t < 12 else 8 * (1 - a_hook))
        for ln in G['head']: ln.draw(fr, a_head, 8 * (1 - smooth(ramp(t, T_SWAP + 0.10, 0.24))) - 6 * ramp(t, T_END, 0.20))
        return fr

    STILLS = [0.0, 1.9, 2.4, 3.1, 4.3, 5.2, 5.6, 6.8, 8.2, 9.1, 9.6, 10.3, 11.6, 13.0, 15.5, 16.3, 16.9, 17.97]

# ---------------------------------------------------------------------------------------------- loop
elif WHICH == 'loop':
    N = 6 * FPS
    Z0, DZ = 1.22, 0.05
    A_OUT = (540.0, 380.0); A_REF = (730.0, 36.0 + 380.0 / Z0)
    LINES = ['Apparently stopping strangers', 'on the street is a real job now.']
    T_TOP, T_LEAD, T_SIZE = 316, 61, 50

    def zoom(k): return Z0 + DZ * (1 - np.cos(2 * np.pi * (k % N) / N)) / 2
    def phase(k): return k

    def setup():
        return {'lines': [Line(t, T_SIZE, T_TOP + i * T_LEAD) for i, t in enumerate(LINES)]}

    def plates_for(ks, D):
        R1.zoom = zoom; R1.A_REF = A_REF; R1.A_OUT = A_OUT
        return R1.plates(list(ks), D)

    def compose(k, bg, G):
        fr = bg.copy()
        for ln in G['lines']: ln.draw(fr)
        return fr

    STILLS = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 5.97]

# ---------------------------------------------------------------------------------------------- mont
else:
    Z0, DZ = 1.22, 0.05
    A_OUT = (540.0, 380.0); A_REF = (730.0, 36.0 + 380.0 / Z0)
    LINES = ['Apparently stopping strangers', 'on the street is a real job now.']
    T_TOP, T_LEAD, T_SIZE = 286, 61, 50
    # name, file, start (s), source frames a reel frame (2: real speed, 1: half speed), frames, zoom from, to, point held still, top darkening, bracket line
    SHOTS = [('commute', 'IMG_5834.mov', 0.30, 2, 2 * BEAT, 1.00, 1.045, (540, 1100), 0.34, '(the commute)'),
             ('meetings', 'IMG_5855.MOV', 0.60, 2, 2 * BEAT, 1.00, 1.045, (500, 720), 0.16, '(the meetings)'),
             # these two push in about the top edge, so the spire and his hood move down and away from the type as the camera drifts up
             ('view', 'IMG_5856.MOV', 0.00, 1, 2 * BEAT, 1.04, 1.085, (590, 0), 0.0, '(the view)'),
             ('boss', 'IMG_5854.MOV', 7.90, 1, 2 * BEAT, 1.00, 1.09, (430, 0), 0.0, '(the boss)')]
    N_A = 5 * BEAT                      # the balcony opens: 3.0 s
    N_M = sum(s[4] for s in SHOTS)
    N_B = 3 * BEAT                      # and closes: 1.8 s, running on into the first frame
    N = N_A + N_M + N_B
    K_OFFICE = 3 * BEAT                 # '(the office)' lands on the balcony at 1.8 s

    def phase(k): return k if k < N_A else k - N          # the balcony's own clock: the closing stretch runs into frame 0
    def zoom(p): return Z0 + DZ * (p + N_B) / float(N_A - 1 + N_B)

    def setup():
        G = {'lines': [Line(t, T_SIZE, T_TOP + i * T_LEAD) for i, t in enumerate(LINES)]}
        yb = T_TOP + 2 * T_LEAD
        G['office'] = Line('(the office)', T_SIZE, yb, 'Medium')
        G['br'] = [Line(s[9], T_SIZE, yb, 'Medium') for s in SHOTS]
        G['clips'] = {}
        return G

    def plates_for(ks, D):
        R1.zoom = zoom; R1.A_REF = A_REF; R1.A_OUT = A_OUT
        ph = sorted({phase(k) for k in ks if k < N_A or k >= N_A + N_M})
        pl = R1.plates(ph, D) if ph else {}
        return {k: pl[phase(k)] for k in ks if k < N_A or k >= N_A + N_M}

    def where(k):
        if k < N_A: return ('bal', 0, k)
        j = k - N_A
        for i, s in enumerate(SHOTS):
            if j < s[4]: return ('clip', i, j)
            j -= s[4]
        return ('bal', 1, j)

    def clip(i, G):
        if i in G['clips']: return G['clips'][i]
        name, fn, t0, step, n, z0, z1, held, dark, _ = SHOTS[i]
        cmd = ['ffmpeg', '-v', 'error', '-ss', '%.4f' % t0, '-i', S + 'dl/' + fn, '-frames:v', str(n * step), '-vf',
               'scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=pc', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
        raw = subprocess.run(cmd, stdout=subprocess.PIPE).stdout
        a = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)[::step]
        assert len(a) == n, (name, len(a), n)
        yy = np.arange(1920, dtype=np.float32); u = np.clip((640.0 - yy) / 400.0, 0, 1); scr = (1 - dark * u * u * (3 - 2 * u))[:, None, None]
        out = []
        for j in range(n):
            z = z0 + (z1 - z0) * j / float(n - 1)
            M = np.float32([[z, 0, (1 - z) * held[0]], [0, z, (1 - z) * held[1]]])
            f = cv2.warpAffine(a[j], M, (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
            if dark > 0: f = np.clip(f.astype(np.float32) * scr + 0.5, 0, 255).astype(np.uint8)
            out.append(f)
        G['clips'][i] = out
        return out

    def compose(k, bg, G):
        kind, i, j = where(k)
        fr = bg.copy() if kind == 'bal' else clip(i, G)[j].copy()
        for ln in G['lines']: ln.draw(fr)
        if kind == 'bal' and i == 0 and k >= K_OFFICE:
            s, op, rise = tpop((k - K_OFFICE) / FPS); G['office'].draw(fr, op, rise, s)
        elif kind == 'clip':
            s, op, rise = tpop(j / FPS); G['br'][i].draw(fr, op, rise, s)
        return fr

    STILLS = [0.0, 1.7, 1.9, 2.9, 3.03, 3.6, 4.1, 4.23, 4.8, 5.3, 5.43, 6.0, 6.5, 6.63, 7.2, 7.7, 7.83, 9.57]


def margins(D):
    worst = [1e9] * 4
    for k in range(N):
        if WHICH == 'mont' and N_A <= k < N_A + N_M: continue
        p = phase(k)
        for i, w in R1.parts(p):
            pts, m = P.corners_ok(D.Hm(i) @ P.view(zoom(p), A_REF, A_OUT), D.W, D.H_)
            worst = [min(a, b) for a, b in zip(worst, m)]
    return [round(float(v), 1) for v in worst]


if __name__ == '__main__':
    D = P.Derot(S + 'work/derot_5868.json', 15)
    G = setup()
    if MODE == 'plan':
        print(WHICH, 'frames', N, 'seconds', N / FPS, 'margins left right top bottom', margins(D))
        for key in ('hook', 'head', 'lines', 'br'):
            for ln in G.get(key, []): print(' ', key, repr(ln.text), ln.box)
        if 'office' in G: print('  office', G['office'].box)
        if WHICH == 'value':
            print('  cards', {k: (round(v[0]), round(v[1])) for k, v in G['pos'].items()}, 'stack ends y', round(G['cards_end']),
                  '| pills y', [(PTOP + i * (PH + PGAP), PTOP + i * (PH + PGAP) + PH) for i in range(3)], 'x', (540 - PW // 2, 540 + PW // 2))
    elif MODE == 'stills':
        import os
        ts = [float(v) for v in sys.argv[5:]] or STILLS
        ks = [min(N - 1, int(round(t * FPS))) for t in ts]
        pl = plates_for(ks, D); os.makedirs(S + 'shots/r4', exist_ok=True); tiles = []
        for t, k in zip(ts, ks):
            fr = compose(k, pl.get(k, np.zeros((1920, 1080, 3), np.uint8)), G)
            Image.fromarray(fr).save(S + 'shots/r4/%s_%05.2f.jpg' % (WHICH, t), quality=93)
            g = guides(fr); cv2.putText(g, '%.2fs' % t, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0, 255, 0), 3)
            tiles.append(cv2.resize(g, (432, 768), interpolation=cv2.INTER_AREA))
        rows = [np.concatenate(tiles[i:i + 6] + [np.zeros_like(tiles[0])] * (6 - len(tiles[i:i + 6])), 1) for i in range(0, len(tiles), 6)]
        Image.fromarray(np.concatenate(rows, 0)).save(S + 'shots/r4/%s_sheet.jpg' % WHICH, quality=86)
        print('stills', len(ts))
    else:
        out = sys.argv[5]
        pl = plates_for(range(N), D)
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
               '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int', '-pix_fmt', 'yuv420p',
               '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
               '-color_range', 'tv', '-movflags', '+faststart', '-map_metadata', '-1', out]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for k in range(N):
            fr = compose(k, pl.get(k), G) if (WHICH != 'mont' or k in pl) else compose(k, None, G)
            enc.stdin.write(fr.tobytes())
        enc.stdin.close(); enc.wait(); print('wrote', out, 'frames', N)
