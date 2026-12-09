# sg.py : graphics that hang off words. Each is fn(frame, u, pic, item): u has t (seconds in), d, p (0..1), m (mark times), T, n.
import numpy as np, cv2
from PIL import Image
import eng
from eng import glass, text, twidth, paste, card, spring, ease, eout, fade, back, mosaic, YEL, WHITE


def _a(u, din=0.2, dout=0.2):
    return max(0.0, min(1.0, u['t'] / din, (u['d'] - u['t']) / dout))


def _mk(u, k, default=None):
    return u['m'][k] if k is not None and k < len(u['m']) and u['m'][k] is not None else default


def tag(fr, u, pic, it):
    """A small glass chip. it: text, at=(cx, y top), size, dot (yellow dot before the text)."""
    H, W = fr.shape[:2]
    size = it.get('size', 30); tx = it['text']; tr = it.get('track', 3)
    w = twidth(tx, size, 'm7', tr) + 56 + (22 if it.get('dot', True) else 0); h = int(size * 2.1)
    cx, y = it.get('at', (W / 2, 300))
    a = _a(u, 0.18, 0.18); s = 0.94 + 0.06 * spring(min(1, u['t'] / 0.4))
    x0 = cx - w * s / 2; yy = y + (1 - a) * 10
    glass(fr, x0, yy, x0 + w * s, yy + h * s, r=int(h * s / 2), dim=it.get('dim', 0.52), a=a)
    x = x0 + 28
    if it.get('dot', True):
        if a > 0.6: cv2.circle(fr, (int(x + 6), int(yy + h * s / 2)), 6, YEL, -1, cv2.LINE_AA)
        x += 22
    text(fr, tx, x, yy + h * s / 2 - size * 0.62, size, 'm7', it.get('fill', WHITE), a, sh=0, track=tr)


def big(fr, u, pic, it):
    """Big type on glass: parts appear on their marks. it: parts=[(text, accent bool)], y, size, sub."""
    H, W = fr.shape[:2]
    size = it.get('size', 96)
    parts = it['parts']; sp = size * 0.3
    ws = [twidth(p[0], size, 'm8') for p in parts]
    tot = sum(ws) + sp * (len(parts) - 1)
    if tot > 940: size = int(size * 940 / tot); sp = size * 0.3; ws = [twidth(p[0], size, 'm8') for p in parts]; tot = sum(ws) + sp * (len(parts) - 1)
    y = it.get('y', 330)
    aa = _a(u, 0.18, 0.25)
    pad = 46; h = int(size * 1.55)
    glass(fr, (W - tot) / 2 - pad, y, (W + tot) / 2 + pad, y + h, r=36, dim=0.52, a=aa)
    x = (W - tot) / 2
    for k, (tx, acc) in enumerate(parts):
        mt = _mk(u, k, 0.0)
        if u['t'] >= mt - 0.02:
            pr = min(1.0, (u['t'] - mt) / 0.3)
            text(fr, tx, x, y + h / 2 - size * 0.63 + (1 - spring(pr)) * 14, size, 'm8', YEL if acc else WHITE, aa * min(1.0, pr * 3), sh=0)
        x += ws[k] + sp
    if it.get('sub'):
        text(fr, it['sub'], W / 2, y + h + 14, int(size * 0.36), 'm6', (235, 235, 235), aa, anchor='c', sh=180)


def lines(fr, u, pic, it):
    """Two or three lines on one glass panel (a held moment). it: rows=[(text, size, accent)], cy, dim (darken the frame behind)."""
    H, W = fr.shape[:2]
    aa = _a(u, it.get('din', 0.12), it.get('dout', 0.15))
    if it.get('dim'):
        fr[:] = (fr.astype(np.float32) * (1 - it['dim'] * aa)).astype(np.uint8)
    rows = it['rows']; gap = it.get('gap', 16)
    hs = [int(r[1] * 1.22) for r in rows]; ws = [twidth(r[0], r[1], 'm8' if len(r) < 4 else r[3]) for r in rows]
    bw = max(ws) + 96; bh = sum(hs) + gap * (len(rows) - 1) + 64
    cy = it.get('cy', 960); s = 0.95 + 0.05 * spring(min(1, u['t'] / 0.4))
    glass(fr, (W - bw * s) / 2, cy - bh * s / 2, (W + bw * s) / 2, cy + bh * s / 2, r=38, dim=0.56, a=aa)
    y = cy - bh / 2 + 32
    for (r, h_, w_) in zip(rows, hs, ws):
        text(fr, r[0], W / 2, y + (h_ - r[1] * 1.22) / 2, r[1], 'm8' if len(r) < 4 else r[3], YEL if (len(r) > 2 and r[2]) else WHITE, aa, anchor='c', sh=0)
        y += h_ + gap


def pip(fr, u, pic, it):
    """A clip playing in a rounded card. it: clip (a source name), t0 (clip seconds when the card arrives), at=(cx, cy), cw (card width),
    ar (height / width of the card), pixel (block size in card px: the picture is hidden in big pixels), unpix (mark index: the pixels clear),
    label (a chip inside the card, top left), under=(line, sub line) below the card, grow (mark index: the card grows to fill the frame),
    still (clip seconds: one frame, no motion), speed, sync (source seconds at which the clip starts playing in the shot: the card then
    follows the source through every cut)."""
    H, W = fr.shape[:2]
    path = pic.path_of(it['clip']); vi = eng.vinfo(path)
    ar = it.get('ar', vi['h'] / vi['w'])
    w = it.get('cw', 420); h = w * ar
    cx, cy = it.get('at', (W / 2, 620))
    a = _a(u, it.get('din', 0.16), it.get('dout', 0.001 if it.get('grow') is not None else 0.16))
    s = 0.9 + 0.1 * spring(min(1.0, u['t'] / 0.42))
    gm = _mk(u, it.get('grow'))
    g = ease((u['t'] - gm) / it.get('grow_d', 0.4)) if gm is not None else 0.0
    # the card's box: from its place to the whole frame
    bw = w * s + (W - w * s) * g; bh = h * s + (H - h * s) * g
    bx = (cx - w * s / 2) * (1 - g); by = (cy - h * s / 2) * (1 - g)
    ts = it['still'] if it.get('still') is not None else it.get('t0', 0.0) + (u['t'] - it.get('hold_in', 0.0) if u['t'] > it.get('hold_in', 0.0) else 0.0) * it.get('speed', 1.0)
    if it.get('sync') is not None:                                  # the clip follows the source: it is playing on a phone in the shot
        q = pic.plan['pieces'][pic.piece_at(u['T'])]
        ts = q['a'] + q.get('pshift', 0.0) + (min(u['T'], q['o1']) - q['o0']) * q.get('speed', 1.0) - it['sync']
    ts = max(0.0, min(ts, vi['dur'] - 0.06))
    dw = int(min(vi['w'], max(bw, 360) * 1.05)) // 2 * 2; dh = int(dw * vi['h'] / vi['w']) // 2 * 2
    if g > 0: dw, dh = (min(vi['w'], 1080) // 2 * 2, int(min(vi['w'], 1080) * vi['h'] / vi['w']) // 2 * 2)
    img = pic._reader(('g', id(it), dw), path, ts, (dw, dh))
    if img is None: return
    px = it.get('pixel')
    if px:
        um = _mk(u, it.get('unpix'))
        k = 1.0 if um is None else 1 - ease((u['t'] - um) / 0.35)
        if k > 0.02:
            blk = max(2, int(px * k * dw / max(1.0, w)))
            img = mosaic(img, blk)
    card(fr, img, bx, by, bw, bh, r=int(30 * (1 - g)) + 1, a=a, shadow=0.5 * (1 - g), edge=0.24 * (1 - g))
    if it.get('label') and g < 0.5:
        size = it.get('label_size', 24); tx = it['label']
        lw = twidth(tx, size, 'm7', 3) + 40; lh = int(size * 2.0)
        la = a * (1 - g * 2)
        glass(fr, bx + 16, by + 16, bx + 16 + lw, by + 16 + lh, r=lh // 2, dim=0.6, a=la)
        text(fr, tx, bx + 36, by + 16 + lh / 2 - size * 0.62, size, 'm7', WHITE, la, sh=0, track=3)
    if it.get('under') and g < 0.5:
        l1, l2 = it['under']; la = a * (1 - g * 2)
        s1 = it.get('under_size', 40)
        y = by + bh + 20
        text(fr, l1, cx, y, s1, 'm8', WHITE, la, anchor='c', sh=200, blur=9)
        if l2: text(fr, l2, cx, y + s1 * 1.28, int(s1 * 0.74), 'm6', (235, 235, 235), la, anchor='c', sh=200, blur=9)


def region_pixels(fr, u, pic, it):
    """Big pixels over a box of the finished frame (something that must not be read). it: box=(x0, y0, x1, y1), block."""
    x0, y0, x1, y1 = [int(v) for v in it['box']]
    reg = fr[y0:y1, x0:x1]
    if reg.size: fr[y0:y1, x0:x1] = mosaic(reg, it.get('block', 36))


def pixels(fr, u, pic, it):
    """Big pixels over the frame, or a box of it, that change size while the item is up. it: block (one size, or (from, to)),
    box=(x0, y0, x1, y1), over (seconds the change takes: the whole item if left out)."""
    H, W = fr.shape[:2]
    x0, y0, x1, y1 = [int(v) for v in it.get('box', (0, 0, W, H))]
    b = it.get('block', 48)
    if isinstance(b, (tuple, list)):
        k = ease(u['t'] / it['over']) if it.get('over') else ease(u['p'])
        b = b[0] + (b[1] - b[0]) * k
    b = int(round(b))
    if b >= 2: fr[y0:y1, x0:x1] = mosaic(fr[y0:y1, x0:x1], b)


def loadbar(fr, u, pic, it):
    """A loading bar on glass that fills to a number said in the video. it: pct=(from, to), label, at=(cx, y top), bw (width), fill_d."""
    H, W = fr.shape[:2]
    a = _a(u, 0.12, 0.12)
    cx, y = it.get('at', (W / 2, 900)); w = it.get('bw', 760); h = it.get('h', 168)
    p0, p1 = it['pct']
    pct = p0 + (p1 - p0) * eout(u['t'] / it.get('fill_d', 0.55))
    s = 0.95 + 0.05 * spring(min(1.0, u['t'] / 0.4))
    x0 = cx - w * s / 2; x1 = cx + w * s / 2
    glass(fr, x0, y, x1, y + h * s, r=38, dim=0.58, a=a)
    text(fr, it.get('label', 'AI VIDEO'), x0 + 40, y + 34 * s, 30, 'm7', WHITE, a, sh=0, track=3)
    text(fr, f"{int(round(pct))}%", x1 - 40, y + 14 * s, 62, 'm8', YEL, a, anchor='r', sh=0)
    bx0 = int(x0 + 40); bx1 = int(x1 - 40); bh = 18; by = int(y + h * s - 44 * s)
    bw_ = bx1 - bx0
    m, _ = eng.rmask(bw_, bh, bh // 2)
    reg = fr[by:by + bh, bx0:bx1].astype(np.float32)
    mm = m[:, :, None] * a
    out = reg * (1 - mm * 0.30) + 255.0 * mm * 0.30
    fw = int(bw_ * pct / 100.0)
    if fw > 2:
        fm = mm.copy(); fm[:, fw:] = 0
        out = out * (1 - fm) + np.array(YEL, np.float32) * fm
    fr[by:by + bh, bx0:bx1] = (out + 0.5).astype(np.uint8)
