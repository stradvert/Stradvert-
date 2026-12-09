# gfxlib.py : graphics that hang off words. Each is fn(frame, u, pic, item): u has t (seconds in), d, p (0..1), m (mark times).
import numpy as np, cv2
from PIL import Image
import eng
from eng import glass, text, twidth, paste, card, spring, ease, eout, fade, YEL, WHITE


def _a(u, din=0.2, dout=0.2):
    return max(0.0, min(1.0, u['t'] / din, (u['d'] - u['t']) / dout))


def tiles(fr, u, pic, it):
    """A row of small glass tiles, each arriving on its word. it: labels=[...], y={'sq':..}, done=index of the mark that closes it."""
    H, W = fr.shape[:2]; fmt = pic.fmt
    labels = it['labels']; n = len(labels)
    size = it.get('size', {'sq': 40, 'v': 44, 'w': 38})[fmt]
    gap = 18; padx = 36; h = int(size * 2.2)
    ws = [twidth(l, size, 'm7', 2) + padx * 2 for l in labels]
    tot = sum(ws) + gap * (n - 1); x = (W - tot) / 2
    y = it.get('y', {'sq': 96, 'v': 330, 'w': 80})[fmt]
    aa = _a(u, 0.15, 0.25)
    dn = u['m'][it['done']] if it.get('done') is not None and len(u['m']) > it['done'] and u['m'][it['done']] is not None else None
    for k, l in enumerate(labels):
        mt = u['m'][k] if k < len(u['m']) and u['m'][k] is not None else 0.0
        if u['t'] < mt - 0.02: x += ws[k] + gap; continue
        pr = min(1.0, (u['t'] - mt) / 0.38); s = spring(pr); a = min(1.0, pr * 3) * aa
        yy = y + (1 - s) * 18
        glass(fr, x, yy, x + ws[k], yy + h, r=h // 2, dim=0.5, a=a)
        on = dn is not None and u['t'] >= dn
        text(fr, l, x + padx, yy + h / 2 - size * 0.62, size, 'm7', YEL if on else WHITE, a, sh=0, track=2)
        x += ws[k] + gap


def big(fr, u, pic, it):
    """Big type on glass: parts appear on their marks. it: parts=[(text, accent bool)], y."""
    H, W = fr.shape[:2]; fmt = pic.fmt
    size = it.get('size', {'sq': 92, 'v': 104, 'w': 92})[fmt]
    parts = it['parts']; sp = size * 0.3
    ws = [twidth(p[0], size, 'm8') for p in parts]
    tot = sum(ws) + sp * (len(parts) - 1)
    y = it.get('y', {'sq': 96, 'v': 330, 'w': 90})[fmt]
    aa = _a(u, 0.18, 0.25)
    pad = 46; h = int(size * 1.55)
    glass(fr, (W - tot) / 2 - pad, y, (W + tot) / 2 + pad, y + h, r=36, dim=0.52, a=aa)
    x = (W - tot) / 2
    for k, (tx, acc) in enumerate(parts):
        mt = u['m'][k] if k < len(u['m']) and u['m'][k] is not None else 0.0
        if u['t'] >= mt - 0.02:
            pr = min(1.0, (u['t'] - mt) / 0.3)
            text(fr, tx, x, y + h / 2 - size * 0.63 + (1 - spring(pr)) * 14, size, 'm8', YEL if acc else WHITE, aa * min(1.0, pr * 3), sh=0)
        x += ws[k] + sp
    if it.get('sub'):
        text(fr, it['sub'], W / 2, y + h + 14, int(size * 0.34), 'm6', (235, 235, 235), aa, anchor='c', sh=160)


def label(fr, u, pic, it):
    """A small glass tag. it: text, pos={'sq': (x, y)} top-left, or corner."""
    fmt = pic.fmt; H, W = fr.shape[:2]
    size = it.get('size', 24); tx = it['text']; w = twidth(tx, size, 'm7', 3) + 44; h = int(size * 2.1)
    x, y = it.get('pos', {'sq': (40, 40), 'v': (60, 300), 'w': (48, 44)})[fmt]
    if x < 0: x = W + x - w
    a = _a(u, 0.2, 0.2)
    glass(fr, x, y, x + w, y + h, r=h // 2, dim=0.5, a=a)
    text(fr, tx, x + 22, y + h / 2 - size * 0.62, size, 'm7', WHITE, a, sh=0, track=3)


_pc = {}
def proof(fr, u, pic, it):
    """A real screenshot as a card over the blurred picture (a static push-in). A highlighter lands on each mark.
    it: img, parts=[crop boxes, stacked top to bottom], hl=[(part, x0, y0, x1, y1)] in screenshot px, one per mark."""
    H, W = fr.shape[:2]; fmt = pic.fmt
    a = _a(u, 0.22, 0.18)
    sm = cv2.resize(fr, (W // 8, H // 8), interpolation=cv2.INTER_AREA); sm = cv2.GaussianBlur(sm, (0, 0), 5)
    bl = cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.40
    fr[:] = (fr.astype(np.float32) * (1 - a) + bl * a + 0.5).astype(np.uint8)
    cw = it.get('width', {'sq': 960, 'v': 980, 'w': 1120})[fmt]
    key = (it['img'], cw, tuple(it['parts']))
    if key not in _pc:
        src = Image.open(it['img']).convert('RGB')
        pad = 34; gapv = 22; inner = cw - 2 * pad
        s = inner / max(b[2] - b[0] for b in it['parts'])
        ims = []; boxes = []; y = pad
        for b in it['parts']:
            im = src.crop(b); im = im.resize((int(round(im.width * s)), int(round(im.height * s))), Image.LANCZOS)
            boxes.append((pad, y, s, b)); ims.append(im); y += im.height + gapv
        cardim = Image.new('RGB', (cw, y - gapv + pad), (255, 255, 255))
        for im, bx in zip(ims, boxes): cardim.paste(im, (bx[0], bx[1]))
        _pc[key] = (np.array(cardim), boxes)
    base, boxes = _pc[key]
    img = base.copy()
    for k, (pi, x0, y0, x1, y1) in enumerate(it.get('hl', [])):
        mt = u['m'][k] if k < len(u['m']) and u['m'][k] is not None else None
        if mt is None or u['t'] < mt: continue
        pr = eout(min(1.0, (u['t'] - mt) / 0.24))
        px, py, s, b = boxes[pi]
        X0 = int(px + (x0 - b[0]) * s); X1 = int(px + (x1 - b[0]) * s); Y0 = int(py + (y0 - b[1]) * s); Y1 = int(py + (y1 - b[1]) * s)
        X1 = int(X0 + (X1 - X0) * pr)
        if X1 > X0 + 2:
            reg = img[Y0:Y1, X0:X1].astype(np.float32) * (np.array((255, 232, 40), np.float32) / 255.0)
            img[Y0:Y1, X0:X1] = reg.astype(np.uint8)
    k = spring(min(1.0, u['t'] / 0.45)); z = (0.94 + 0.06 * k) * (1.0 + 0.035 * u['p'])
    cy = it.get('cy', {'sq': 480, 'v': 820, 'w': 440})[fmt]
    if isinstance(cy, dict): cy = cy[fmt]
    w2 = int(img.shape[1] * z) // 4 * 4; h2 = int(round(w2 * img.shape[0] / img.shape[1])) // 2 * 2
    card(fr, img, (W - w2) / 2, cy - h2 / 2, w2, h2, r=28, a=a, shadow=0.5, edge=0.0)


def _cells(fr, s, cx, y, size, fnt, fill, a):
    """A number with every digit in a cell of the same width, centred on cx, so a count does not shake."""
    dw = max(twidth(d, size, fnt) for d in '0123456789')
    ws = [dw if ch.isdigit() else twidth(ch, size, fnt) for ch in s]
    x = cx - sum(ws) / 2
    for ch, w in zip(s, ws):
        text(fr, ch, x + (w - twidth(ch, size, fnt)) / 2, y, size, fnt, fill, a, sh=0)
        x += w
    return sum(ws)


def _money(cents, cur):
    return f"{cur}{cents // 100:,}.{cents % 100:02d}"


def result(fr, u, pic, it):
    """The real crop with its highlights (as proof), then the sum of two of its cells on glass under it: each term arrives
    with its cell, the total counts up and lands on a mark, a small line follows. Every figure is one on the crop, or the
    exact sum of two of them.
    it: img, parts, hl, width, cy as proof; sum=dict(terms=(cents, cents), cur, terms_at=(mark, mark), land=mark index,
    sub=text or None, y={'sq':..}, size={'sq':..})."""
    H, W = fr.shape[:2]; fmt = pic.fmt
    proof(fr, u, pic, it)
    sm = it['sum']; m = u['m']; t = u['t']
    def mk(i): return m[i] if i < len(m) and m[i] is not None else None
    ta, tb = mk(sm['terms_at'][0]), mk(sm['terms_at'][1])
    if ta is None or t < ta - 0.02: return
    tb = ta + 0.12 if tb is None else tb
    aa = min(_a(u, 0.22, 0.18), max(0.0, (t - ta) / 0.2))
    size = sm.get('size', {'sq': 104, 'v': 118, 'w': 104})[fmt]
    s1 = int(size * 0.35); s3 = int(size * 0.31)
    cur = sm.get('cur', '')
    a_, b_ = sm['terms']; tot = a_ + b_
    la, lb, lt = _money(a_, cur), _money(b_, cur), _money(tot, cur)
    dw = max(twidth(d, size, 'm8') for d in '0123456789')
    wt = sum(dw if ch.isdigit() else twidth(ch, size, 'm8') for ch in lt)
    plus = '+'; gp = s1 * 0.55
    w1 = twidth(la, s1, 'm6') + gp + twidth(plus, s1, 'm6') + gp + twidth(lb, s1, 'm6')
    w3 = twidth(sm['sub'], s3, 'm6') if sm.get('sub') else 0
    pad = 50; pw = max(wt, w1, w3) + 2 * pad
    y = sm.get('y', {'sq': 548, 'v': 900, 'w': 548})[fmt]
    h1 = int(s1 * 1.75); h2 = int(size * 1.16); h3 = int(s3 * 1.9) if sm.get('sub') else 0
    ph = 24 + h1 + h2 + h3 + 20
    rise = (1 - spring(min(1.0, (t - ta) / 0.4))) * 16
    glass(fr, (W - pw) / 2, y + rise, (W + pw) / 2, y + rise + ph, r=36, dim=0.56, a=aa)
    # the two terms, each with its cell
    x = (W - w1) / 2; yy = y + rise + 24
    pa = min(1.0, (t - ta) / 0.25)
    text(fr, la, x, yy + (1 - spring(pa)) * 8, s1, 'm6', (236, 236, 236), aa * min(1.0, pa * 3), sh=0)
    x += twidth(la, s1, 'm6') + gp
    if t >= tb:
        pb = min(1.0, (t - tb) / 0.25)
        text(fr, plus, x, yy, s1, 'm6', (190, 190, 190), aa * min(1.0, pb * 3), sh=0)
        x += twidth(plus, s1, 'm6') + gp
        text(fr, lb, x, yy + (1 - spring(pb)) * 8, s1, 'm6', (236, 236, 236), aa * min(1.0, pb * 3), sh=0)
    # the total: counts up from the second term's arrival, lands on its mark
    t0 = tb + 0.14
    tl = mk(sm['land']); tl = t0 + 0.9 if tl is None else max(tl, t0 + 0.55)
    if t >= t0:
        yt = yy + h1
        if t < tl:
            p = (t - t0) / (tl - t0); f = 1 - (1 - p) ** 2.4
            _cells(fr, _money(int(tot * f), cur), W / 2, yt, size, 'm8', WHITE, aa * min(1.0, (t - t0) / 0.15))
        else:
            k = spring(min(1.0, (t - tl) / 0.4))
            _cells(fr, lt, W / 2, yt + (1 - k) * 12, size, 'm8', YEL, aa)
            if sm.get('sub'):
                ps = (t - tl - 0.3) / 0.3
                if ps > 0: text(fr, sm['sub'], W / 2, yt + h2, s3, 'm6', (226, 226, 226), aa * min(1.0, ps), anchor='c', sh=0)


_ph = {}
def _photo(pc, cw):
    """One photo as an RGBA sprite: a white border, rounded corners, a tilt and a soft shadow, at card width cw."""
    key = (pc['img'], tuple(pc.get('crop') or ()), cw, pc.get('rot', 0))
    if key not in _ph:
        im = Image.open(pc['img']).convert('RGB')
        if pc.get('crop'): im = im.crop(pc['crop'])
        b = max(8, int(cw * 0.026)); iw = cw - 2 * b; ih = int(round(iw * im.height / im.width))
        up = iw / im.width
        im = im.resize((iw, ih), Image.LANCZOS)
        if up > 1.05:
            from PIL import ImageFilter
            im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=int(min(90, 45 * up)), threshold=2))
        S = 2
        base = Image.new('RGBA', (cw * S, (ih + 2 * b) * S), (0, 0, 0, 0))
        from PIL import ImageDraw, ImageFilter
        m = Image.new('L', base.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, base.width - 1, base.height - 1], int(cw * 0.05) * S, fill=255)
        white = Image.new('RGBA', base.size, (250, 250, 248, 255)); base.paste(white, (0, 0), m)
        ph = im.resize((iw * S, ih * S), Image.LANCZOS)
        pm = Image.new('L', ph.size, 0); ImageDraw.Draw(pm).rounded_rectangle([0, 0, ph.width - 1, ph.height - 1], int(cw * 0.032) * S, fill=255)
        base.paste(ph, (b * S, b * S), pm)
        rot = base.rotate(pc.get('rot', 0), resample=Image.BICUBIC, expand=True)
        rot = rot.resize((rot.width // S, rot.height // S), Image.LANCZOS)
        pad = 46
        can = Image.new('RGBA', (rot.width + 2 * pad, rot.height + 2 * pad), (0, 0, 0, 0))
        sh = Image.new('L', can.size, 0); sh.paste(rot.split()[3], (pad, pad + 14)); sh = sh.filter(ImageFilter.GaussianBlur(17))
        shadow = Image.new('RGBA', can.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: int(v * 0.55)))
        can = Image.alpha_composite(can, shadow); can.alpha_composite(rot, (pad, pad))
        _ph[key] = np.array(can)
    return _ph[key]


def photos(fr, u, pic, it):
    """Old photos laid over the dimmed picture, each landing on its mark. it: pics=[dict(img, crop, rot)], width, gap, cy, dim."""
    H, W = fr.shape[:2]; fmt = pic.fmt
    a = _a(u, 0.2, 0.18)
    sm = cv2.resize(fr, (W // 6, H // 6), interpolation=cv2.INTER_AREA); sm = cv2.GaussianBlur(sm, (0, 0), 3.5)
    bl = cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * it.get('dim', 0.42)
    fr[:] = (fr.astype(np.float32) * (1 - a) + bl * a + 0.5).astype(np.uint8)
    pics = it['pics']; n = len(pics)
    dflt = {1: {'sq': 400, 'v': 560, 'w': 400}, 2: {'sq': 400, 'v': 452, 'w': 390}, 3: {'sq': 320, 'v': 330, 'w': 380}}[min(3, n)]
    cw = it.get('width', dflt); cw = cw[fmt] if isinstance(cw, dict) else cw
    gap = it.get('gap', 46)
    cy = it.get('cy', {'sq': 578, 'v': 890, 'w': 560}); cy = cy[fmt] if isinstance(cy, dict) else cy
    tot = n * cw + (n - 1) * gap; x = (W - tot) / 2 + cw / 2
    for k, pc in enumerate(pics):
        mt = u['m'][k] if k < len(u['m']) and u['m'][k] is not None else 0.0
        if u['t'] >= mt - 0.001:
            pr = min(1.0, (u['t'] - mt) / 0.42)
            z = (0.9 + 0.1 * spring(pr)) * (1.0 + 0.03 * u['p'])
            sp = _photo(pc, cw)
            w2 = max(8, int(sp.shape[1] * z) // 2 * 2); h2 = max(8, int(round(w2 * sp.shape[0] / sp.shape[1])))
            rs = cv2.resize(sp, (w2, h2), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
            dy = pc.get('dy', 0) + (1 - spring(pr)) * 26
            paste(fr, rs, x - w2 / 2, cy + dy - h2 / 2, min(1.0, pr * 4) * a)
            if pc.get('cap'):                               # a small tag under the card
                cs = it.get('cap_size', {'sq': 24, 'v': 28, 'w': 24})[fmt]
                tw_ = twidth(pc['cap'], cs, 'm7', 3) + 44; th_ = int(cs * 2.1)
                ty = (cy + dy + h2 / 2 - 46 * z + 16) if it.get('cap_under') else (cy + dy + h2 / 2 - 46 * z - th_ - 24 * z)
                glass(fr, x - tw_ / 2, ty, x + tw_ / 2, ty + th_, r=th_ // 2, dim=0.5, a=min(1.0, pr * 4) * a)
                text(fr, pc['cap'], x - tw_ / 2 + 22, ty + th_ / 2 - cs * 0.62, cs, 'm7', WHITE, min(1.0, pr * 4) * a, sh=0, track=3)
        x += cw + gap


def _rr(img, x0, y0, x1, y1, r, col):
    """A filled rounded rectangle, anti-aliased."""
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)); r = int(max(1, min(r, (x1 - x0) // 2, (y1 - y0) // 2)))
    cv2.rectangle(img, (x0 + r, y0), (x1 - r, y1), col, -1, cv2.LINE_AA); cv2.rectangle(img, (x0, y0 + r), (x1, y1 - r), col, -1, cv2.LINE_AA)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(img, (cx, cy), r, col, -1, cv2.LINE_AA)


def swapnum(fr, u, pic, it):
    """A number and a word on glass. On the second mark the number is swapped for another one (it: a, b, word),
    or, with no b, a line is drawn through the whole thing."""
    H, W = fr.shape[:2]; fmt = pic.fmt
    m0 = u['m'][0] if u['m'] and u['m'][0] is not None else 0.0
    m1 = u['m'][1] if len(u['m']) > 1 and u['m'][1] is not None else None
    if u['t'] < m0 - 0.12: return
    size = it.get('size', {'sq': 84, 'v': 96, 'w': 84})[fmt]
    a_, b_, word = it['a'], it.get('b'), it['word']; sp = size * 0.3
    wa = twidth(a_, size, 'm8'); wb = twidth(b_, size, 'm8') if b_ else 0; ww = twidth(word, size, 'm8')
    wn = max(wa, wb); tot = wn + sp + ww
    y = it.get('y', {'sq': 96, 'v': 330, 'w': 90})[fmt]
    aa = min(_a(u, 0.18, 0.25), max(0.0, (u['t'] - (m0 - 0.12)) / 0.15)); pad = 46; h = int(size * 1.55)
    x0 = (W - tot) / 2
    glass(fr, x0 - pad, y, x0 + tot + pad, y + h, r=36, dim=0.52, a=aa)
    ty = y + h / 2 - size * 0.63
    pin = min(1.0, max(0.0, (u['t'] - m0) / 0.3)); up = (1 - spring(pin)) * 14
    sw = 0.0 if m1 is None else min(1.0, max(0.0, (u['t'] - m1) / 0.34))
    dimk = 1.0 - (0.4 * sw if not b_ else 0.0)
    text(fr, word, x0 + wn + sp, ty + up, size, 'm8', WHITE, aa * min(1.0, pin * 3) * dimk, sh=0)
    if b_:
        ao = max(0.0, 1.0 - sw * 2.4)
        if ao > 0: text(fr, a_, x0 + wn - wa, ty + up - 26 * ease(sw), size, 'm8', WHITE, aa * min(1.0, pin * 3) * ao, sh=0)
        an = min(1.0, max(0.0, (sw - 0.22) / 0.45))
        if an > 0: text(fr, b_, x0 + wn - wb, ty + (1 - spring(min(1.0, sw * 1.15))) * 22, size, 'm8', YEL, aa * an, sh=0)
    else:
        text(fr, a_, x0 + wn - wa, ty + up, size, 'm8', WHITE, aa * min(1.0, pin * 3) * dimk, sh=0)
        if sw > 0:
            ov = fr.copy(); yl = int(y + h / 2 + 3); x1 = x0 - 10 + (tot + 20) * ease(sw)
            cv2.line(ov, (int(x0 - 10), yl), (int(x1), yl), YEL, max(6, int(size * 0.085)), cv2.LINE_AA)
            cv2.addWeighted(ov, aa, fr, 1 - aa, 0, fr)


def stacks(fr, u, pic, it):
    """One glass panel with n blocks in a row (the concepts), then three thin bars under each block on the second mark
    (the variations inside each). it: n, title."""
    H, W = fr.shape[:2]; fmt = pic.fmt
    m0 = u['m'][0] if u['m'] and u['m'][0] is not None else 0.0
    m1 = u['m'][1] if len(u['m']) > 1 and u['m'][1] is not None else None
    n = it.get('n', 4); k_ = {'sq': 1.0, 'v': 1.14, 'w': 1.0}[fmt]
    cw = int(118 * k_); cg = int(34 * k_); bh = int(42 * k_); th = int(12 * k_); tg = int(9 * k_); pad = int(42 * k_)
    title = it.get('title'); ts = int(22 * k_)
    tot = n * cw + (n - 1) * cg
    top = pad * 0.72 + ((ts + 20 * k_) if title else 0)
    hh = top + bh + tg + 3 * (th + tg) + pad * 0.5
    y = it.get('y', {'sq': 56, 'v': 316, 'w': 56})[fmt]
    aa = _a(u, 0.18, 0.25); x0 = (W - tot) / 2
    glass(fr, x0 - pad, y, x0 + tot + pad, y + hh, r=34, dim=0.52, a=aa)
    if title: text(fr, title, W / 2, y + pad * 0.72 - 3, ts, 'm7', (228, 228, 228), aa, anchor='c', sh=0, track=4)
    ov = fr.copy(); yy = y + top
    for c in range(n):
        x = x0 + c * (cw + cg); t0 = m0 + c * 0.07
        if u['t'] >= t0:
            s = spring(min(1.0, (u['t'] - t0) / 0.3))
            _rr(ov, x, yy + (1 - s) * 12, x + cw, yy + (1 - s) * 12 + bh, 12 * k_, YEL)
        if m1 is not None:
            for r in range(3):
                t1 = m1 + c * 0.05 + r * 0.1
                if u['t'] >= t1:
                    s = spring(min(1.0, (u['t'] - t1) / 0.26)); by = yy + bh + tg + r * (th + tg) + (1 - s) * 9
                    _rr(ov, x, by, x + cw, by + th, th / 2, (240, 240, 240))
    cv2.addWeighted(ov, aa, fr, 1 - aa, 0, fr)
