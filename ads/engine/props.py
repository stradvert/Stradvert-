"""Props drawn in code, as paper cut-outs: flat inks, a dark outline, a few engraver's lines, a white cut margin.
Generic objects only. No logos, no trade dress, no real person's likeness: brands are named on typed slips, not drawn.
"""
import math
from PIL import Image, ImageDraw
from .collage import PAL, canvas, finish, hatch, font, cutout, paper, rough
import numpy as np

INK = PAL['ink'] + (255,)


def _c(name, a=255): return tuple(PAL.get(name, name)) + (a,)


def radio(w=430, seed=1):
    """A 1930s cathedral radio."""
    h = int(w * 1.18); im, d, s = canvas(w, h); L = 7 * s
    d.rounded_rectangle([20 * s, h * s * .42, (w - 20) * s, (h - 14) * s], radius=18 * s, fill=_c((150, 96, 52)), outline=INK, width=L)
    d.pieslice([20 * s, 14 * s, (w - 20) * s, (h * .86) * s], 180, 360, fill=_c((150, 96, 52)), outline=INK, width=L)
    d.rectangle([20 * s + L, h * s * .40, (w - 20) * s - L, h * s * .47], fill=_c((150, 96, 52)))
    cx, cy, r = w * s / 2, h * s * .36, w * s * .27
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_c((222, 196, 140)), outline=INK, width=L)
    for k in range(-5, 6): d.line([(cx + k * r / 5.5, cy - math.sqrt(max(0, r * r - (k * r / 5.5) ** 2)) + L), (cx + k * r / 5.5, cy + math.sqrt(max(0, r * r - (k * r / 5.5) ** 2)) - L)], fill=INK, width=3 * s)
    d.rounded_rectangle([w * s * .27, h * s * .66, w * s * .73, h * s * .76], radius=8 * s, fill=_c('card'), outline=INK, width=5 * s)
    for k in range(9): d.line([(w * s * (.30 + k * .05), h * s * .68), (w * s * (.30 + k * .05), h * s * (.71 if k % 2 else .74))], fill=INK, width=2 * s)
    d.line([(w * s * .44, h * s * .665), (w * s * .47, h * s * .755)], fill=_c('ochre'), width=4 * s)
    for kx in (.25, .75):
        d.ellipse([w * s * kx - 26 * s, h * s * .84 - 26 * s, w * s * kx + 26 * s, h * s * .84 + 26 * s], fill=_c('ink'), outline=INK, width=4 * s)
        d.line([(w * s * kx, h * s * .84), (w * s * kx + 14 * s, h * s * .84 - 16 * s)], fill=_c('card'), width=4 * s)
    hatch(im, (24, h * .5, w * .42, h - 16), s, 11, (34, 28, 23, 60)); return finish(im, s, 10, seed)


def microphone(w=250, seed=2):
    """A 1930s spring-mounted ring microphone on a floor stand."""
    h = int(w * 2.5); im, d, s = canvas(w, h); cx = w * s / 2; R = w * s * .44; cy = R + 12 * s; L = 6 * s
    d.rectangle([cx - 9 * s, cy + R - 4 * s, cx + 9 * s, (h - 40) * s], fill=_c((70, 66, 62)), outline=INK, width=4 * s)
    d.polygon([(cx - w * s * .36, (h - 12) * s), (cx + w * s * .36, (h - 12) * s), (cx + 22 * s, (h - 46) * s), (cx - 22 * s, (h - 46) * s)], fill=_c((70, 66, 62)), outline=INK)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=INK, width=L + 6 * s)
    d.ellipse([cx - R + 5 * s, cy - R + 5 * s, cx + R - 5 * s, cy + R - 5 * s], outline=_c((176, 168, 152)), width=L)
    r = R * .56
    for a in range(0, 360, 45):
        x0, y0 = cx + math.cos(math.radians(a)) * (R - 8 * s), cy + math.sin(math.radians(a)) * (R - 8 * s)
        x1, y1 = cx + math.cos(math.radians(a)) * r, cy + math.sin(math.radians(a)) * r; n = 6
        pts = [(x0 + (x1 - x0) * k / n + (5 * s if k % 2 else -5 * s) * math.sin(math.radians(a)), y0 + (y1 - y0) * k / n - (5 * s if k % 2 else -5 * s) * math.cos(math.radians(a))) for k in range(n + 1)]
        d.line(pts, fill=INK, width=3 * s)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_c((196, 186, 166)), outline=INK, width=L)
    for gy in range(-3, 4):
        for gx in range(-3, 4):
            if gx * gx + gy * gy <= 10: d.ellipse([cx + gx * r * .24 - 4 * s, cy + gy * r * .24 - 4 * s, cx + gx * r * .24 + 4 * s, cy + gy * r * .24 + 4 * s], fill=INK)
    return finish(im, s, 9, seed)


def texas(w=460, seed=3, pin=(.80, .70)):
    """The outline of Texas, simplified by hand, with a pin on Houston (pin=(.69, .40) puts it on Dallas)."""
    pts = [(.33, .02), (.52, .02), (.52, .27), (.60, .30), (.70, .33), (.82, .34), (.93, .37), (.97, .46), (.98, .60), (.93, .66), (.84, .72), (.75, .80), (.69, .92), (.66, 1.0),
           (.58, .97), (.53, .86), (.47, .74), (.40, .66), (.33, .68), (.28, .74), (.20, .66), (.14, .56), (.03, .44), (.33, .44)]
    h = int(w * .98); im, d, s = canvas(w, h)
    P = [(12 * s + x * (w - 24) * s, 12 * s + y * (h - 24) * s) for x, y in pts]
    d.polygon(P, fill=_c('mustard')); d.line(P + [P[0]], fill=INK, width=6 * s, joint='curve')
    hatch(im, (0, 0, w, h), s, 13, (34, 28, 23, 46))
    hx, hy = 12 * s + pin[0] * (w - 24) * s, 12 * s + pin[1] * (h - 24) * s
    d.line([(hx, hy), (hx, hy - 70 * s)], fill=INK, width=5 * s); d.ellipse([hx - 24 * s, hy - 110 * s, hx + 24 * s, hy - 62 * s], fill=_c('red'), outline=INK, width=5 * s)
    d.ellipse([hx - 7 * s, hy - 7 * s, hx + 7 * s, hy + 7 * s], fill=INK); return finish(im, s, 10, seed)


def bust(color='coal', w=330, flip=False, seed=4, tie='ochre'):
    """A man in a 1930s hat, as a black-paper silhouette (nobody in particular)."""
    h = int(w * 1.22); im, d, s = canvas(w, h); cx = w * s / 2
    d.polygon([(8 * s, h * s), (26 * s, h * s * .66), (cx - 50 * s, h * s * .55), (cx + 50 * s, h * s * .55), ((w - 26) * s, h * s * .66), ((w - 8) * s, h * s)], fill=_c(color))
    d.ellipse([cx - 66 * s, h * s * .20, cx + 66 * s, h * s * .60], fill=_c(color))
    d.ellipse([cx - 128 * s, h * s * .215, cx + 128 * s, h * s * .30], fill=_c(color))
    d.rounded_rectangle([cx - 76 * s, h * s * .05, cx + 76 * s, h * s * .27], radius=30 * s, fill=_c(color))
    d.rectangle([cx - 76 * s, h * s * .20, cx + 76 * s, h * s * .235], fill=_c(tie))
    d.polygon([(cx - 16 * s, h * s * .60), (cx + 16 * s, h * s * .60), (cx + 22 * s, h * s * .86), (cx, h * s * .94), (cx - 22 * s, h * s * .86)], fill=_c(tie))
    d.polygon([(cx - 50 * s, h * s * .56), (cx, h * s * .70), (cx - 30 * s, h * s * .78)], fill=_c('card')); d.polygon([(cx + 50 * s, h * s * .56), (cx, h * s * .70), (cx + 30 * s, h * s * .78)], fill=_c('card'))
    out = finish(im, s, 8, seed); return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


def walker(color='teal', w=170, seed=5, bag=False, flip=False):
    """A passer-by in mid-stride, as a paper silhouette."""
    h = int(w * 2.5); im, d, s = canvas(w, h); cx = w * s * .5
    d.ellipse([cx - 30 * s, 8 * s, cx + 30 * s, 68 * s], fill=_c(color))
    d.polygon([(cx - 44 * s, 80 * s), (cx + 44 * s, 80 * s), (cx + 52 * s, h * s * .56), (cx - 52 * s, h * s * .56)], fill=_c(color))
    d.polygon([(cx - 50 * s, h * s * .54), (cx - 4 * s, h * s * .54), (cx - 40 * s, (h - 10) * s), (cx - 72 * s, (h - 10) * s)], fill=_c(color))
    d.polygon([(cx + 4 * s, h * s * .54), (cx + 50 * s, h * s * .54), (cx + 74 * s, (h - 10) * s), (cx + 42 * s, (h - 10) * s)], fill=_c(color))
    d.line([(cx + 40 * s, 92 * s), (cx + 70 * s, h * s * .44)], fill=_c(color), width=22 * s); d.line([(cx - 40 * s, 92 * s), (cx - 66 * s, h * s * .40)], fill=_c(color), width=22 * s)
    if bag:
        d.rectangle([cx + 46 * s, h * s * .46, cx + 82 * s, h * s * .64], fill=_c('card'), outline=INK, width=4 * s); d.arc([cx + 52 * s, h * s * .41, cx + 76 * s, h * s * .50], 180, 360, fill=INK, width=4 * s)
    out = finish(im, s, 7, seed); return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


def pavement(w=1120, h=190, seed=6):
    im, d, s = canvas(w, h, 2); d.rectangle([0, 0, w * s, h * s], fill=_c((168, 160, 146)))
    for k in range(0, w, 150):
        d.line([(k * s, 0), ((k - 60) * s, h * s)], fill=_c((96, 90, 80)), width=4 * s)
    d.line([(0, h * s * .5), (w * s, h * s * .5)], fill=_c((96, 90, 80)), width=4 * s); d.rectangle([0, 0, w * s, 10 * s], fill=_c((96, 90, 80)))
    hatch(im, (0, 0, w, h), s, 17, (34, 28, 23, 30)); return finish(im, s, 6, seed)


def bubble(text, color='card', size=64, seed=7, flip=False):
    f = font('serif', size); tmp = ImageDraw.Draw(Image.new('L', (8, 8))); tw = int(tmp.textlength(text, font=f)); w, h = tw + 90, int(size * 2.3)
    im, d, s = canvas(w, h + 46); d.rounded_rectangle([8 * s, 8 * s, (w - 8) * s, h * s], radius=h * s * .42, fill=_c(color), outline=INK, width=5 * s)
    tx = w * s * (.70 if flip else .30); d.polygon([(tx - 26 * s, h * s - 4 * s), (tx + 26 * s, h * s - 4 * s), (tx + (-34 if flip else 34) * s, (h + 40) * s)], fill=_c(color), outline=INK)
    d.rectangle([tx - 22 * s, h * s - 9 * s, tx + 22 * s, h * s - 1 * s], fill=_c(color))
    d.text((w * s / 2 - tw * s / 2, h * s * .5 - size * s * .62), text, font=font('serif', size * s), fill=INK); return finish(im, s, 7, seed)


def ruler(years, w=940, h=120, seed=8):
    """A timeline ruler: a strip of card with ticks and the years printed on it. Returns (sprite, {year: x offset from centre})."""
    im, d, s = canvas(w, h, 2); d.rectangle([0, 0, w * s, h * s], fill=_c('card'), outline=INK, width=4 * s)
    for k in range(0, 61):
        x = (30 + k * (w - 60) / 60) * s; d.line([(x, 4 * s), (x, (30 if k % 5 == 0 else 18) * s)], fill=INK, width=2 * s)
    f = font('typeb', 34 * s); pos = {}
    for i, y in enumerate(years):
        x = (70 + i * (w - 140) / (len(years) - 1)) * s; pos[y] = x / s - w / 2
        d.line([(x, 4 * s), (x, 46 * s)], fill=_c('ochre'), width=5 * s); tw = d.textlength(str(y), font=f); d.text((x - tw / 2, 58 * s), str(y), font=f, fill=INK)
    return finish(im, s, 6, seed), pos


def marker(seed=9, color='red'):
    im, d, s = canvas(70, 90); d.polygon([(35 * s, 86 * s), (6 * s, 30 * s), (64 * s, 30 * s)], fill=_c(color), outline=INK); d.ellipse([6 * s, 4 * s, 64 * s, 62 * s], fill=_c(color), outline=INK, width=5 * s)
    d.ellipse([24 * s, 22 * s, 46 * s, 44 * s], fill=_c('card')); return finish(im, s, 6, seed)


def camera(w=380, seed=10):
    """A 1970s broadcast film camera on a tripod head."""
    h = int(w * .95); im, d, s = canvas(w, h); L = 6 * s
    for cx_, r_ in ((w * .36, w * .17), (w * .66, w * .15)):
        d.ellipse([(cx_ - r_) * s, (w * .19 - r_) * s + 8 * s, (cx_ + r_) * s, (w * .19 + r_) * s + 8 * s], fill=_c((70, 66, 62)), outline=INK, width=L); d.ellipse([(cx_ - 14) * s, (w * .19 - 14) * s + 8 * s, (cx_ + 14) * s, (w * .19 + 14) * s + 8 * s], fill=_c('card'), outline=INK, width=4 * s)
    d.rounded_rectangle([w * s * .14, h * s * .34, w * s * .80, h * s * .74], radius=14 * s, fill=_c('blue'), outline=INK, width=L)
    d.polygon([(w * s * .80, h * s * .46), (w * s * .97, h * s * .38), (w * s * .97, h * s * .70), (w * s * .80, h * s * .62)], fill=_c((70, 66, 62)), outline=INK)
    d.ellipse([w * s * .22, h * s * .42, w * s * .36, h * s * .42 + w * s * .14], fill=_c('red'), outline=INK, width=4 * s)
    d.polygon([(w * s * .40, h * s * .74), (w * s * .54, h * s * .74), (w * s * .62, h * s * .98), (w * s * .32, h * s * .98)], fill=_c((70, 66, 62)), outline=INK)
    hatch(im, (w * .14, h * .34, w * .8, h * .74), s, 12, (20, 20, 30, 60)); return finish(im, s, 9, seed)


def cup(label='?', color='white', w=190, seed=11):
    """A paper cup with one letter on it (a blind taste test: no brand)."""
    h = int(w * 1.3); im, d, s = canvas(w, h)
    d.polygon([(14 * s, 26 * s), ((w - 14) * s, 26 * s), ((w - 36) * s, (h - 10) * s), (36 * s, (h - 10) * s)], fill=_c(color), outline=INK)
    d.line([(14 * s, 26 * s), ((w - 14) * s, 26 * s), ((w - 36) * s, (h - 10) * s), (36 * s, (h - 10) * s), (14 * s, 26 * s)], fill=INK, width=6 * s)
    d.rounded_rectangle([6 * s, 10 * s, (w - 6) * s, 40 * s], radius=12 * s, fill=_c(color), outline=INK, width=6 * s)
    d.ellipse([22 * s, 14 * s, (w - 22) * s, 36 * s], fill=_c((58, 34, 22)))
    f = font('poster', 96 * s); tw = d.textlength(label, font=f); d.text((w * s / 2 - tw / 2, h * s * .36), label, font=f, fill=INK)
    hatch(im, (w * .6, 40, w, h), s, 10, (34, 28, 23, 50)); return finish(im, s, 8, seed)


def recipe(title='THE RECIPE', sub='unchanged since 1886', w=470, seed=12, struck=False):
    """An index card with ruled lines. struck=True draws a red line through it."""
    h = int(w * .66); im, d, s = canvas(w, h, 2); d.rectangle([0, 0, w * s, h * s], fill=_c('card'), outline=INK, width=4 * s)
    d.line([(0, 84 * s), (w * s, 84 * s)], fill=_c('red'), width=3 * s)
    for k in range(5): d.line([(24 * s, (128 + k * 38) * s), ((w - 24) * s, (128 + k * 38) * s)], fill=_c((120, 150, 190)), width=2 * s)
    d.text((26 * s, 20 * s), title, font=font('poster', 50 * s), fill=INK); d.text((28 * s, 98 * s), sub, font=font('type', 28 * s), fill=INK)
    for k, n in enumerate((.82, .64, .74, .5)): d.line([(28 * s, (150 + k * 38) * s), (w * s * n, (150 + k * 38) * s)], fill=_c('ink', 150), width=5 * s)
    if struck: d.line([(18 * s, h * s * .86), ((w - 18) * s, h * s * .22)], fill=_c('red'), width=14 * s)
    return finish(im, s, 6, seed)


def phone(w=250, seed=13, screen='ochre', tag='AD'):
    """A phone showing a talking-head video: a generic face shape, a caption bar, nothing identifiable."""
    h = int(w * 2.0); im, d, s = canvas(w, h); d.rounded_rectangle([6 * s, 6 * s, (w - 6) * s, (h - 6) * s], radius=34 * s, fill=_c('ink'), outline=INK, width=4 * s)
    d.rounded_rectangle([20 * s, 26 * s, (w - 20) * s, (h - 26) * s], radius=22 * s, fill=_c(screen))
    cx = w * s / 2; d.ellipse([cx - 46 * s, h * s * .24, cx + 46 * s, h * s * .24 + 92 * s], fill=_c('card')); d.pieslice([cx - 92 * s, h * s * .46, cx + 92 * s, h * s * .86], 180, 360, fill=_c('card'))
    d.rounded_rectangle([34 * s, h * s * .70, (w - 34) * s, h * s * .78], radius=8 * s, fill=_c('yellow')); d.rounded_rectangle([54 * s, h * s * .80, (w - 54) * s, h * s * .85], radius=6 * s, fill=_c('card'))
    if tag:
        f = font('typeb', 26 * s); d.rounded_rectangle([30 * s, 40 * s, 30 * s + d.textlength(tag, font=f) + 20 * s, 76 * s], radius=6 * s, fill=_c('ink')); d.text((40 * s, 44 * s), tag, font=f, fill=_c('card'))
    return finish(im, s, 8, seed)


def ringlight(w=280, seed=14):
    h = int(w * 2.1); im, d, s = canvas(w, h); cx = w * s / 2; R = w * s * .44; cy = R + 14 * s
    d.line([(cx, cy + R), (cx, (h - 70) * s)], fill=INK, width=12 * s)
    for dx in (-.34, 0, .34): d.line([(cx, (h - 120) * s), (cx + dx * w * s, (h - 12) * s)], fill=INK, width=10 * s)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=_c((255, 244, 200)), outline=INK, width=6 * s); r = R * .68
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0, 0), outline=INK, width=6 * s)
    for a in range(0, 360, 30): d.line([(cx + math.cos(math.radians(a)) * (R + 10 * s), cy + math.sin(math.radians(a)) * (R + 10 * s)), (cx + math.cos(math.radians(a)) * (R + 30 * s), cy + math.sin(math.radians(a)) * (R + 30 * s))], fill=_c('mustard'), width=5 * s)
    return finish(im, s, 8, seed)


def coupon(code='SAVE20', w=460, seed=15):
    h = int(w * .46); im, d, s = canvas(w, h); d.rounded_rectangle([6 * s, 6 * s, (w - 6) * s, (h - 6) * s], radius=16 * s, fill=_c('mustard'), outline=INK, width=5 * s)
    for k in range(8, w - 8, 22): d.line([(k * s, 22 * s), ((k + 11) * s, 22 * s)], fill=INK, width=3 * s); d.line([(k * s, (h - 22) * s), ((k + 11) * s, (h - 22) * s)], fill=INK, width=3 * s)
    f = font('typeb', 30 * s); d.text((30 * s, 40 * s), 'DISCOUNT CODE', font=f, fill=INK); f2 = font('poster', 96 * s); tw = d.textlength(code, font=f2); d.text((w * s / 2 - tw / 2, h * s * .36), code, font=f2, fill=INK)
    return finish(im, s, 7, seed)


def stopsign(w=300, seed=16):
    im, d, s = canvas(w, w); c = w * s / 2; R = w * s * .47; P = [(c + R * math.cos(math.radians(22.5 + 45 * k)), c + R * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.polygon(P, fill=_c('red')); d.line(P + [P[0]], fill=INK, width=6 * s); P2 = [(c + (R - 16 * s) * math.cos(math.radians(22.5 + 45 * k)), c + (R - 16 * s) * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.line(P2 + [P2[0]], fill=_c('card'), width=5 * s); f = font('poster', 104 * s); tw = d.textlength('STOP', font=f); d.text((c - tw / 2, c - 70 * s), 'STOP', font=f, fill=_c('card')); return finish(im, s, 8, seed)


def nameplate(text='YOUR STREET', post='W1', w=560, seed=17):
    """A British street nameplate."""
    h = int(w * .30); im, d, s = canvas(w, h); d.rounded_rectangle([6 * s, 6 * s, (w - 6) * s, (h - 6) * s], radius=10 * s, fill=_c('white'), outline=INK, width=7 * s)
    f = font('bebas', 92 * s); d.text((34 * s, h * s * .5 - 50 * s), text, font=f, fill=INK); f2 = font('bebas', 60 * s); tw = d.textlength(post, font=f2); d.text(((w - 34) * s - tw, h * s * .5 - 34 * s), post, font=f2, fill=_c('red'))
    return finish(im, s, 7, seed)


def bar(w, h, color='ochre', seed=18):
    """A data bar: a strip of colour paper with engraved lines (its height is the value)."""
    im, d, s = canvas(w, max(h, 6), 2); d.rectangle([0, 0, w * s, max(h, 6) * s], fill=_c(color), outline=INK, width=3 * s); hatch(im, (0, 0, w, max(h, 6)), s, 9, (34, 28, 23, 80))
    return finish(im, s, 5, seed)


def arrow(w=150, seed=19, color='ink'):
    h = int(w * 1.5); im, d, s = canvas(w, h); c = w * s / 2
    d.line([(c, 10 * s), (c, (h - 40) * s)], fill=_c(color), width=20 * s); d.polygon([(c, (h - 8) * s), (c - 56 * s, (h - 76) * s), (c + 56 * s, (h - 76) * s)], fill=_c(color)); return finish(im, s, 7, seed)


def waves(w=260, seed=20, color='ochre'):
    im, d, s = canvas(w, w)
    for k, r in enumerate((.3, .55, .8)): d.arc([-(r * w) * s + 20 * s, w * s / 2 - r * w * s, (r * w) * s + 20 * s, w * s / 2 + r * w * s], -42, 42, fill=_c(color), width=(12 - k * 2) * s)
    return im.resize((w, w), Image.LANCZOS)


def door(w=560, h=1920, seed=21, flip=False):
    """Half of a dark double door, for 'advertising moved indoors'."""
    im, d, s = canvas(w, h, 1); d.rectangle([0, 0, w, h], fill=_c('coal'))
    for y0 in (150, 760, 1370): d.rectangle([70, y0, w - 70, y0 + 470], outline=_c((70, 64, 58)), width=8)
    d.ellipse([w - 66, h // 2 - 26, w - 14, h // 2 + 26], fill=_c('mustard'), outline=INK, width=4)
    a = np.asarray(im).copy(); a[..., :3] = np.clip(a[..., :3] * (paper(w, h, 'white', seed, .05)[..., :1] / 247.0), 0, 255)
    out = Image.fromarray(a); return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


def ring(w, h, color='yellow', seed=22, width=14):
    """A highlighter ring drawn by hand around something: two loose passes that do not quite meet."""
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for k in range(2):
        pts = []
        for a in np.linspace(-.3 + k * .5, 2 * math.pi + .25 + k * .4, 90):
            j = 1 + .03 * math.sin(a * 3 + k * 2) + r.uniform(-.008, .008)
            pts.append((w + math.cos(a) * (w - 30 - k * 10) * j, h + math.sin(a) * (h - 30 - k * 8) * j))
        d.line(pts, fill=_c(color, 225), width=width * 2, joint='curve')
    return im.resize((w, h), Image.LANCZOS)


def cross(w=220, seed=23, color='red'):
    im = Image.new('RGBA', (w * 2, w * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(24, 30), (w * 2 - 30, w * 2 - 22)], fill=_c(color, 235), width=34); d.line([(w * 2 - 26, 34), (30, w * 2 - 28)], fill=_c(color, 235), width=34)
    return im.resize((w, w), Image.LANCZOS)


def table(w=620, h=70, seed=24):
    im, d, s = canvas(w, h, 2); d.rectangle([0, 0, w * s, h * s], fill=_c((150, 96, 52)), outline=INK, width=4 * s); hatch(im, (0, 0, w, h), s, 9, (34, 28, 23, 70)); return finish(im, s, 6, seed)


# ---- more props (ad 02: the 1970s TV ads, Black Friday) -----------------------------------------------------------------
def calendar(top='JUNE', big='2025', w=300, seed=31, color='red'):
    """A tear-off calendar page: a colour band with the month, the big figure under it, two binder rings."""
    h = int(w * 1.1); im, d, s = canvas(w, h); y0 = 26 * s; band = y0 + int(h * s * .30)
    d.rounded_rectangle([8 * s, y0, (w - 8) * s, (h - 8) * s], radius=16 * s, fill=_c('white'), outline=INK, width=6 * s)
    d.rounded_rectangle([8 * s, y0, (w - 8) * s, band], radius=16 * s, fill=_c(color), outline=INK, width=6 * s)
    d.rectangle([11 * s, band - 20 * s, (w - 11) * s, band], fill=_c(color)); d.line([(8 * s, band), ((w - 8) * s, band)], fill=INK, width=6 * s)
    for x in (.27, .73): d.rounded_rectangle([w * s * x - 10 * s, 4 * s, w * s * x + 10 * s, 50 * s], radius=9 * s, fill=_c('grey'), outline=INK, width=4 * s)
    f = font('poster', h * s * .19); l, t, r, b = d.textbbox((0, 0), top, font=f); d.text((w * s / 2 - (r - l) / 2 - l, (y0 + band) / 2 - (b - t) / 2 - t + 6 * s), top, font=f, fill=_c('white'))
    fs = h * s * .36; f = font('fat', fs)
    while d.textlength(big, font=f) > (w - 50) * s: fs *= .94; f = font('fat', fs)
    l, t, r, b = d.textbbox((0, 0), big, font=f); d.text((w * s / 2 - (r - l) / 2 - l, (band + (h - 8) * s) / 2 - (b - t) / 2 - t), big, font=f, fill=INK)
    hatch(im, (w * .62, h * .34, w, h), s, 11, (34, 28, 23, 40)); return finish(im, s, 8, seed)


def tv(w=440, seed=32, screen='sky'):
    """A 1970s television set: wood cabinet, rounded screen, two dials, a rabbit-ear aerial, splayed legs."""
    h = int(w * 1.04); im, d, s = canvas(w, h); top = int(h * .23); bot = h - 44; L = 6 * s
    for x in (.22, .78): d.line([(w * s * .5, (top + 4) * s), (w * s * x, 12 * s)], fill=INK, width=7 * s); d.ellipse([w * s * x - 10 * s, 2 * s, w * s * x + 10 * s, 22 * s], fill=_c('ochre'), outline=INK, width=3 * s)
    for x0, x1 in ((.16, .10), (.84, .90)): d.line([(w * s * x0, (bot - 4) * s), (w * s * x1, (h - 6) * s)], fill=INK, width=12 * s)
    d.rounded_rectangle([8 * s, top * s, (w - 8) * s, bot * s], radius=30 * s, fill=_c((150, 96, 52)), outline=INK, width=L); hatch(im, (8, top, w - 8, bot), s, 10, (34, 28, 23, 55))
    sx1 = w * .72; d.rounded_rectangle([30 * s, (top + 24) * s, sx1 * s, (bot - 24) * s], radius=44 * s, fill=_c(screen), outline=INK, width=L)
    d.arc([46 * s, (top + 38) * s, (sx1 - 60) * s, (bot - 90) * s], 185, 250, fill=_c('white'), width=7 * s)                    # glare on the glass
    cx = w * .855
    for k, fy in enumerate((.30, .52)):
        cy = top + (bot - top) * fy; d.ellipse([(cx - 25) * s, (cy - 25) * s, (cx + 25) * s, (cy + 25) * s], fill=_c('card'), outline=INK, width=5 * s); d.line([(cx * s, cy * s), ((cx + (13, -9)[k]) * s, (cy - 16) * s)], fill=INK, width=5 * s)
    for k in range(4): y = top + (bot - top) * .72 + k * 10; d.line([((cx - 22) * s, y * s), ((cx + 22) * s, y * s)], fill=INK, width=3 * s)
    return finish(im, s, 9, seed)


def tv_screen(w=440):
    """Where the screen of tv(w) sits, as (dx, dy) from the sprite's centre: put a piece 'on the telly' there."""
    h = int(w * 1.04); top = int(h * .23); bot = h - 44; return (30 + w * .72) / 2 - w / 2, (top + bot) / 2 - h / 2


def lollipop(w=180, seed=33, color='ochre'):
    """A lollipop on a paper stick (a plain one: no wrapper, no mascot)."""
    h = int(w * 2.2); im, d, s = canvas(w, h); c = w * s / 2; R = w * s * .45; cy = R + 8 * s
    d.rounded_rectangle([c - 8 * s, cy, c + 8 * s, (h - 8) * s], radius=7 * s, fill=_c('white'), outline=INK, width=4 * s)
    d.ellipse([c - R, cy - R, c + R, cy + R], fill=_c(color), outline=INK, width=6 * s)
    pts = [(c + math.cos(a) * R * .86 * a / (5.2 * math.pi), cy + math.sin(a) * R * .86 * a / (5.2 * math.pi)) for a in np.linspace(0, 5.2 * math.pi, 140)]
    d.line(pts, fill=_c('card', 235), width=9 * s, joint='curve'); d.arc([c - R * .78, cy - R * .78, c + R * .78, cy + R * .78], 200, 250, fill=_c('white'), width=6 * s)
    hatch(im, (w * .55, 0, w, w), s, 10, (34, 28, 23, 45)); return finish(im, s, 8, seed)


def tyre(w=300, seed=34):
    """A car tyre on its wheel."""
    im, d, s = canvas(w, w); c = w * s / 2; R = w * s * .47; E = lambda k, **kw: d.ellipse([c - R * k, c - R * k, c + R * k, c + R * k], **kw)
    E(1, fill=_c((52, 48, 45)), outline=INK, width=6 * s)
    for k in range(40): a = k * 2 * math.pi / 40; d.line([(c + math.cos(a) * R * .84, c + math.sin(a) * R * .84), (c + math.cos(a + .1) * R * .98, c + math.sin(a + .1) * R * .98)], fill=_c('grey'), width=5 * s)
    E(.80, outline=_c('grey'), width=3 * s); E(.58, fill=_c('grey'), outline=INK, width=5 * s); E(.46, fill=_c('card'), outline=INK, width=4 * s)
    for k in range(5): a = k * 2 * math.pi / 5 - .3; x, y = c + math.cos(a) * R * .29, c + math.sin(a) * R * .29; d.ellipse([x - R * .075, y - R * .075, x + R * .075, y + R * .075], fill=_c((52, 48, 45)), outline=INK, width=2 * s)
    E(.11, fill=_c((52, 48, 45)), outline=INK, width=3 * s); hatch(im, (w * .5, w * .5, w, w), s, 9, (0, 0, 0, 70)); return finish(im, s, 8, seed)


def shopfront(w=600, seed=35, sign='TYRES', broken=False):
    """A shop front: a sign board, a striped awning, one big window, a door. broken=True puts a star-shaped hole in the glass."""
    h = int(w * .88); im, d, s = canvas(w, h); L = 6 * s
    d.rectangle([14 * s, 70 * s, (w - 14) * s, (h - 8) * s], fill=_c('card'), outline=INK, width=L)
    d.rectangle([14 * s, 8 * s, (w - 14) * s, 86 * s], fill=_c('blue'), outline=INK, width=L); f = font('poster', 58 * s); l, t, r, b = d.textbbox((0, 0), sign, font=f); d.text((w * s / 2 - (r - l) / 2 - l, 47 * s - (b - t) / 2 - t), sign, font=f, fill=_c('card'))
    n = 9; a0, a1 = 86, 150
    for k in range(n):
        x0 = 14 + (w - 28) * k / n; x1 = 14 + (w - 28) * (k + 1) / n; col = _c('red' if k % 2 == 0 else 'white')
        d.rectangle([x0 * s, a0 * s, x1 * s, a1 * s], fill=col, outline=INK, width=3 * s); d.pieslice([x0 * s, (a1 - 20) * s, x1 * s, (a1 + 20) * s], 0, 180, fill=col, outline=INK, width=3 * s)
    wx0, wy0, wx1, wy1 = 46, 196, w * .64, h - 52
    d.rectangle([wx0 * s, wy0 * s, wx1 * s, wy1 * s], fill=_c('sky'), outline=INK, width=L)
    d.line([((wx0 + 26) * s, (wy1 - 30) * s), ((wx0 + 110) * s, (wy0 + 30) * s)], fill=_c('white'), width=8 * s); d.line([((wx0 + 70) * s, (wy1 - 30) * s), ((wx0 + 130) * s, (wy0 + 70) * s)], fill=_c('white'), width=5 * s)
    d.rectangle([w * .70 * s, 196 * s, (w - 44) * s, (h - 8) * s], fill=_c('teal'), outline=INK, width=L); d.ellipse([(w * .70 + 16) * s, (h * .62) * s, (w * .70 + 34) * s, (h * .62 + 18) * s], fill=_c('mustard'), outline=INK, width=3 * s)
    d.rectangle([14 * s, (h - 30) * s, (w - 14) * s, (h - 8) * s], fill=_c('grey'), outline=INK, width=4 * s)
    if broken:
        r = np.random.default_rng(seed); cx, cy = (wx0 + wx1) / 2 * s, (wy0 + wy1) / 2 * s; R0 = (wy1 - wy0) * s * .40; P = []
        for k in range(16): a = k * 2 * math.pi / 16 + r.uniform(-.1, .1); rad = R0 * (1.0 if k % 2 == 0 else .46) * r.uniform(.8, 1.15); P.append((cx + math.cos(a) * rad * 1.25, cy + math.sin(a) * rad))
        d.polygon(P, fill=_c('coal'), outline=INK); d.line(P + [P[0]], fill=INK, width=4 * s)
        for k in range(0, 16, 2): a = math.atan2(P[k][1] - cy, P[k][0] - cx); e = (min(max(P[k][0] + math.cos(a) * R0 * .55, (wx0 + 6) * s), (wx1 - 6) * s), min(max(P[k][1] + math.sin(a) * R0 * .55, (wy0 + 6) * s), (wy1 - 6) * s)); d.line([P[k], e], fill=INK, width=3 * s)
    hatch(im, (w * .7, 196, w - 44, h - 8), s, 10, (34, 28, 23, 60)); return finish(im, s, 9, seed)


def shop_window(w=600):
    """Centre of the window of shopfront(w), as (dx, dy) from the sprite's centre."""
    h = int(w * .88); return (46 + w * .64) / 2 - w / 2, (196 + h - 52) / 2 - h / 2


def saletag(text='BLACK FRIDAY', w=460, seed=36, color='coal', ink='yellow'):
    """A swing tag: a punched hole, a loop of string, the words printed big."""
    h = int(w * .42); im, d, s = canvas(w, h + 30); y0 = 30 * s; my = y0 + h * s / 2
    P = [(84 * s, y0 + 8 * s), ((w - 10) * s, y0 + 8 * s), ((w - 10) * s, y0 + (h - 8) * s), (84 * s, y0 + (h - 8) * s), (10 * s, my)]
    d.polygon(P, fill=_c(color)); d.line(P + [P[0], P[1]], fill=INK, width=6 * s, joint='curve')
    d.rounded_rectangle([96 * s, y0 + 22 * s, (w - 24) * s, y0 + (h - 22) * s], radius=8 * s, outline=_c(ink), width=3 * s)
    d.arc([10 * s, 2 * s, 96 * s, my + 6 * s], 150, 372, fill=_c('card'), width=6 * s); d.ellipse([52 * s, my - 15 * s, 82 * s, my + 15 * s], fill=_c('card'), outline=INK, width=4 * s)
    fs = h * s * .58; f = font('poster', fs)
    while d.textlength(text, font=f) > (w - 150) * s: fs *= .95; f = font('poster', fs)
    l, t, r, b = d.textbbox((0, 0), text, font=f); d.text(((96 + w - 24) * s / 2 - (r - l) / 2 - l, my - (b - t) / 2 - t), text, font=f, fill=_c(ink)); return finish(im, s, 8, seed)


def flame(w=150, seed=37):
    """A flame in three papers."""
    h = int(w * 1.5); im, d, s = canvas(w, h)
    def drop(cx, cy, rx, ry, col, lean=0.0):
        P = [(cx + math.sin(a) * abs(math.sin(a / 2)) ** 1.6 * rx + lean * rx * (math.cos(a) + 1) / 2 * math.sin(a * 1.5), cy - math.cos(a) * ry) for a in np.linspace(0, 2 * math.pi, 90)]
        d.polygon(P, fill=_c(col)); return P
    c = w * s / 2; P = drop(c, h * s * .5, w * s * .47, h * s * .47, 'ochre', .25); d.line(P + [P[0]], fill=INK, width=5 * s)
    drop(c, h * s * .60, w * s * .31, h * s * .33, 'mustard', -.2); drop(c, h * s * .70, w * s * .16, h * s * .19, 'yellow'); return finish(im, s, 7, seed)


def newspaper(w=460, seed=38, masthead='THE DAILY PAPER', headline='THE QUESTION', color='card'):
    """A folded newspaper front page: a made-up masthead, a headline, columns of grey lines and a picture box.
    The masthead is generic on purpose: the real paper is named on a typed slip beside it."""
    h = int(w * 1.28); im, d, s = canvas(w, h); L = 5 * s
    d.polygon([(10 * s, 16 * s), ((w - 10) * s, 8 * s), ((w - 6) * s, (h - 14) * s), (14 * s, (h - 8) * s)], fill=_c(color), outline=INK)
    d.line([(10 * s, 16 * s), ((w - 10) * s, 8 * s), ((w - 6) * s, (h - 14) * s), (14 * s, (h - 8) * s), (10 * s, 16 * s)], fill=INK, width=L)
    fs = h * s * .085; f = font('fell', fs)
    while d.textlength(masthead, font=f) > (w - 70) * s: fs *= .95; f = font('fell', fs)
    tw = d.textlength(masthead, font=f); d.text((w * s / 2 - tw / 2, 30 * s), masthead, font=f, fill=INK)
    y = 30 * s + fs * 1.25; d.line([(30 * s, y), ((w - 30) * s, y)], fill=INK, width=4 * s); d.line([(30 * s, y + 9 * s), ((w - 30) * s, y + 9 * s)], fill=INK, width=2 * s)
    fs = h * s * .11; f = font('poster', fs)
    while d.textlength(headline, font=f) > (w - 76) * s: fs *= .95; f = font('poster', fs)
    tw = d.textlength(headline, font=f); l, t, r, b = d.textbbox((0, 0), headline, font=f); y += 24 * s; d.text((w * s / 2 - tw / 2, y - t), headline, font=f, fill=INK); y += (b - t) + 26 * s
    bx = [36 * s, y, w * s * .52, y + h * s * .27]; d.rectangle(bx, fill=_c('grey'), outline=INK, width=4 * s)                  # the picture: two heads, nobody in particular
    for kx in (.34, .66):
        cx = bx[0] + (bx[2] - bx[0]) * kx; cy = bx[1] + (bx[3] - bx[1]) * .44; r = (bx[2] - bx[0]) * .13
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_c('ink')); d.pieslice([cx - r * 1.7, cy + r * .9, cx + r * 1.7, cy + r * 4.2], 180, 360, fill=_c('ink'))
    rg = np.random.default_rng(seed)
    def lines(x0, x1, y0, y1):
        yy = y0
        while yy < y1: d.line([(x0, yy), (x1 - rg.uniform(0, (x1 - x0) * .25) * (rg.random() < .25), yy)], fill=_c('ink', 150), width=3 * s); yy += 13 * s
    lines(w * s * .56, (w - 36) * s, y + 4 * s, y + h * s * .27); cy = y + h * s * .27 + 26 * s; cw = (w - 72 - 2 * 18) * s / 3
    for k in range(3): lines(36 * s + k * (cw + 18 * s), 36 * s + k * (cw + 18 * s) + cw, cy, (h - 40) * s)
    hatch(im, (w * .62, h * .5, w, h), s, 12, (34, 28, 23, 34)); return finish(im, s, 9, seed)


def presscam(w=330, seed=39):
    """A press photographer's camera of the 1920s to 1950s: a box with a lens board, a side flash gun and its reflector."""
    h = int(w * 1.0); im, d, s = canvas(w, h); L = 6 * s; g = (70, 66, 62)
    d.rounded_rectangle([w * s * .06, h * s * .34, w * s * .66, h * s * .94], radius=12 * s, fill=_c(g), outline=INK, width=L)                 # the body
    d.rectangle([w * s * .16, h * s * .44, w * s * .56, h * s * .84], fill=_c('ink'), outline=INK, width=4 * s)                                # bellows board
    cx, cy, r = w * s * .36, h * s * .64, w * s * .13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_c('grey'), outline=_c('card'), width=5 * s); d.ellipse([cx - r * .5, cy - r * .5, cx + r * .5, cy + r * .5], fill=_c('blue'), outline=INK, width=3 * s)
    d.rectangle([w * s * .22, h * s * .24, w * s * .46, h * s * .34], fill=_c(g), outline=INK, width=4 * s)                                    # the viewfinder
    d.rectangle([w * s * .70, h * s * .40, w * s * .78, h * s * .96], fill=_c('grey'), outline=INK, width=4 * s)                               # the flash handle
    fx, fy, fr = w * s * .74, h * s * .22, w * s * .21
    d.ellipse([fx - fr, fy - fr, fx + fr, fy + fr], fill=_c('card'), outline=INK, width=L); d.ellipse([fx - fr * .62, fy - fr * .62, fx + fr * .62, fy + fr * .62], outline=_c('grey'), width=3 * s)
    d.ellipse([fx - fr * .3, fy - fr * .3, fx + fr * .3, fy + fr * .3], fill=_c('yellow'), outline=INK, width=3 * s)                           # the bulb
    hatch(im, (w * .06, h * .34, w * .66, h * .94), s, 12, (20, 20, 20, 70)); return finish(im, s, 9, seed)


def reporter(color='coal', w=300, flip=False, seed=40, pad='card'):
    """A young reporter of the 1950s as a paper silhouette: short waved hair, a collar, a notebook. Nobody's likeness."""
    h = int(w * 1.25); im, d, s = canvas(w, h); cx = w * s / 2
    d.polygon([(10 * s, h * s), (30 * s, h * s * .68), (cx - 44 * s, h * s * .58), (cx + 44 * s, h * s * .58), ((w - 30) * s, h * s * .68), ((w - 10) * s, h * s)], fill=_c(color))
    d.rectangle([cx - 20 * s, h * s * .46, cx + 20 * s, h * s * .62], fill=_c(color))                                                          # neck
    d.ellipse([cx - 58 * s, h * s * .13, cx + 58 * s, h * s * .52], fill=_c(color))                                                            # head
    for dx, dy, r in ((-52, .22, 40), (52, .22, 40), (-64, .34, 34), (64, .34, 34), (0, .13, 52), (-34, .14, 44), (34, .14, 44), (-58, .44, 26), (58, .44, 26)):
        d.ellipse([cx + (dx - r) * s, h * s * dy - r * s, cx + (dx + r) * s, h * s * dy + r * s], fill=_c(color))                               # the hair: a set wave to the jaw
    d.polygon([(cx - 44 * s, h * s * .585), (cx, h * s * .70), (cx - 60 * s, h * s * .72)], fill=_c('card')); d.polygon([(cx + 44 * s, h * s * .585), (cx, h * s * .70), (cx + 60 * s, h * s * .72)], fill=_c('card'))
    d.rounded_rectangle([cx + 30 * s, h * s * .74, cx + 118 * s, h * s * .97], radius=6 * s, fill=_c(pad), outline=INK, width=4 * s)             # the notebook
    for k in range(4): d.line([(cx + 42 * s, h * s * (.79 + k * .04)), (cx + 106 * s, h * s * (.79 + k * .04))], fill=INK, width=2 * s)
    out = finish(im, s, 8, seed); return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


def note(w=150, seed=41, color='ink'):
    """A pair of quavers: the jingle."""
    h = int(w * 1.1); im, d, s = canvas(w, h); c = _c(color)
    for x in (.18, .70):
        d.ellipse([w * s * x - 4 * s, h * s * .70, w * s * x + w * s * .22, h * s * .92], fill=c); d.rectangle([w * s * x + w * s * .17, h * s * .14, w * s * x + w * s * .22, h * s * .82], fill=c)
    d.polygon([(w * s * .35, h * s * .08), (w * s * .92, h * s * .08), (w * s * .92, h * s * .26), (w * s * .35, h * s * .26)], fill=c); return finish(im, s, 7, seed)


def star(w=170, seed=42, color='mustard'):
    """A five-point star: the celebrity."""
    im, d, s = canvas(w, w); c = w * s / 2
    P = [(c + math.sin(math.radians(k * 36)) * (c - 8 * s) * (1 if k % 2 == 0 else .42), c - math.cos(math.radians(k * 36)) * (c - 8 * s) * (1 if k % 2 == 0 else .42)) for k in range(10)]
    d.polygon(P, fill=_c(color)); d.line(P + [P[0], P[1]], fill=INK, width=5 * s, joint='curve'); hatch(im, (w * .5, 0, w, w), s, 10, (34, 28, 23, 50)); return finish(im, s, 7, seed)


# ---- more props (ads 03 to 05: the ox contest, the candid microphone, the published accounts) ---------------------------
def ox(w=460, seed=43, color=(150, 96, 52), flip=False):
    """A fat ox in profile: the animal at the Plymouth weight-judging contest Galton wrote up in 1907."""
    h = int(w * .74); im, d, s = canvas(w, h); c = _c(color); X = lambda v: v * w * s; Y = lambda v: v * h * s
    d.line([(X(.135), Y(.30)), (X(.07), Y(.40)), (X(.075), Y(.66))], fill=INK, width=7 * s, joint='curve'); d.ellipse([X(.05), Y(.63), X(.10), Y(.76)], fill=INK)   # tail
    for x in (.19, .30, .60, .71):                                                                                                                                  # legs and hooves
        d.rectangle([X(x), Y(.58), X(x + .07), Y(.93)], fill=c, outline=INK, width=4 * s); d.rectangle([X(x) - 3 * s, Y(.89), X(x + .07) + 3 * s, Y(.95)], fill=INK)
    d.rounded_rectangle([X(.12), Y(.22), X(.81), Y(.72)], radius=int(h * s * .19), fill=c, outline=INK, width=5 * s)                                                 # the barrel
    d.polygon([(X(.64), Y(.235)), (X(.84), Y(.20)), (X(.88), Y(.50)), (X(.74), Y(.66))], fill=c)                                                                      # shoulder into neck
    d.ellipse([X(.30), Y(.27), X(.52), Y(.52)], fill=_c('card')); d.ellipse([X(.18), Y(.44), X(.30), Y(.62)], fill=_c('card'))                                       # two pale patches
    for x0, x1, tip in ((.80, .84, .755), (.93, .89, .975)): d.polygon([(X(x0), Y(.20)), (X(tip), Y(.03)), (X(x1), Y(.19))], fill=_c('card'), outline=INK, width=4 * s)   # horns
    d.rounded_rectangle([X(.775), Y(.17), X(.965), Y(.50)], radius=int(h * s * .08), fill=c, outline=INK, width=5 * s)                                               # head
    d.rounded_rectangle([X(.855), Y(.37), X(.99), Y(.56)], radius=int(h * s * .07), fill=_c('card'), outline=INK, width=4 * s)                                       # muzzle
    d.ellipse([X(.955) - 4 * s, Y(.44) - 4 * s, X(.955) + 4 * s, Y(.44) + 4 * s], fill=INK); d.ellipse([X(.86) - 6 * s, Y(.27) - 6 * s, X(.86) + 6 * s, Y(.27) + 6 * s], fill=INK)
    d.polygon([(X(.775), Y(.22)), (X(.71), Y(.17)), (X(.765), Y(.30))], fill=c, outline=INK, width=4 * s)                                                             # ear
    hatch(im, (w * .12, h * .47, w * .82, h * .74), s, 10, (34, 28, 23, 64)); out = finish(im, s, 9, seed)
    return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


def ticket(text='1,207 lb', w=300, seed=44, color='card', head='MY GUESS', ink='ink'):
    """A numbered guess card with a tear line: one entry in the contest."""
    h = int(w * .58); im, d, s = canvas(w, h)
    d.rounded_rectangle([5 * s, 5 * s, (w - 5) * s, (h - 5) * s], radius=12 * s, fill=_c(color), outline=INK, width=5 * s)
    for x in (0, w): d.ellipse([(x - 16) * s, (h / 2 - 16) * s, (x + 16) * s, (h / 2 + 16) * s], fill=(0, 0, 0, 0), outline=INK, width=5 * s)                       # the punched notches
    d.rectangle([-20 * s, 0, 4 * s, h * s], fill=(0, 0, 0, 0)); d.rectangle([(w - 4) * s, 0, (w + 20) * s, h * s], fill=(0, 0, 0, 0))
    for k in range(26, w - 26, 16): d.line([(k * s, h * s * .34), ((k + 8) * s, h * s * .34)], fill=INK, width=2 * s)
    f = font('typeb', h * s * .15); tw = d.textlength(head, font=f); d.text((w * s / 2 - tw / 2, h * s * .12), head, font=f, fill=INK)
    fs = h * s * .40; f = font('poster', fs)
    while d.textlength(text, font=f) > (w - 60) * s: fs *= .94; f = font('poster', fs)
    l, t, r, b = d.textbbox((0, 0), text, font=f); d.text((w * s / 2 - (r - l) / 2 - l, h * s * .64 - (b - t) / 2 - t), text, font=f, fill=_c(ink))
    return finish(im, s, 6, seed)


def magnifier(w=300, seed=45, glass='sky'):
    """A magnifying glass: checking the figures."""
    im, d, s = canvas(w, w); r = w * s * .31; cx = cy = w * s * .37; k = math.sqrt(.5)
    d.line([(cx + r * k, cy + r * k), (w * s * .90, w * s * .90)], fill=INK, width=44 * s); d.line([(cx + r * k + 16 * s, cy + r * k + 16 * s), (w * s * .885, w * s * .885)], fill=_c((150, 96, 52)), width=30 * s)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_c(glass, 215), outline=INK, width=14 * s)
    d.arc([cx - r * .68, cy - r * .68, cx + r * .68, cy + r * .68], 195, 265, fill=_c('white'), width=9 * s); return finish(im, s, 8, seed)


def dslr(w=330, seed=46):
    """A modern camera: a plain black body, a prism hump, one big lens. No maker's mark."""
    h = int(w * .74); im, d, s = canvas(w, h); cx = w * s * .5
    d.polygon([(w * s * .34, h * s * .22), (w * s * .42, h * s * .06), (w * s * .60, h * s * .06), (w * s * .68, h * s * .22)], fill=_c('coal'), outline=INK)
    d.rounded_rectangle([w * s * .70, h * s * .12, w * s * .84, h * s * .24], radius=5 * s, fill=_c('red'), outline=INK, width=4 * s)                                 # the shutter button
    d.rounded_rectangle([8 * s, h * s * .20, (w - 8) * s, (h - 8) * s], radius=22 * s, fill=_c('coal'), outline=INK, width=6 * s)
    d.rounded_rectangle([8 * s, h * s * .20, w * s * .22, (h - 8) * s], radius=22 * s, fill=_c((64, 58, 52)), outline=INK, width=6 * s)                               # the grip
    R = h * s * .31; cy = h * s * .60
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=_c('grey'), outline=INK, width=6 * s); d.ellipse([cx - R * .74, cy - R * .74, cx + R * .74, cy + R * .74], fill=_c('ink'), outline=INK, width=4 * s)
    d.ellipse([cx - R * .46, cy - R * .46, cx + R * .46, cy + R * .46], fill=_c('blue')); d.ellipse([cx - R * .36, cy - R * .40, cx - R * .08, cy - R * .12], fill=_c('white', 220))
    hatch(im, (w * .62, h * .2, w, h), s, 10, (250, 247, 240, 40)); return finish(im, s, 8, seed)


def clock(w=260, seed=47, minutes=60, color='red'):
    """A clock face with a wedge shaded for the minutes that passed (60 = the whole face: one hour)."""
    im, d, s = canvas(w, w); c = w * s / 2; R = c - 10 * s
    d.ellipse([c - R, c - R, c + R, c + R], fill=_c('white'), outline=INK, width=8 * s)
    if minutes: d.pieslice([c - R + 16 * s, c - R + 16 * s, c + R - 16 * s, c + R - 16 * s], -90, -90 + 360 * min(minutes, 60) / 60, fill=_c(color, 200))
    for k in range(12): a = math.radians(k * 30); d.line([(c + math.sin(a) * R * .80, c - math.cos(a) * R * .80), (c + math.sin(a) * R * .93, c - math.cos(a) * R * .93)], fill=INK, width=(7 if k % 3 == 0 else 4) * s)
    d.line([(c, c), (c, c - R * .70)], fill=INK, width=9 * s); d.line([(c, c), (c + R * .44, c)], fill=INK, width=11 * s); d.ellipse([c - 11 * s, c - 11 * s, c + 11 * s, c + 11 * s], fill=INK)
    return finish(im, s, 8, seed)


def tick(w=200, seed=48, color='green'):
    """A hand-drawn tick."""
    im = Image.new('RGBA', (w * 2, w * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(30, w * 1.1), (w * .74, w * 2 - 40), (w * 2 - 30, 40)], fill=_c(color, 240), width=36, joint='curve'); return im.resize((w, w), Image.LANCZOS)
