# Cut the cards for the reel from the real screenshots: nothing redrawn, only cropped, with a soft shadow.
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
U = os.environ.get('CARD_SRC', 'screens/')     # the folder the screenshots sit in. Never in this repo: they carry client figures.
FILES = {'msg_a': 'message_a.png', 'msg_c': 'message_c.png', 'dash': 'dashboard.png'}
# The crop boxes and seed points below were set for one job's screenshots: read them off a ruler (srcgrid.py) for a new one.
def bubble_mask(rgb, seed, tol=2, open_px=4):
    """The chat bubble as a mask: pixels in the bubble's own grey (the wallpaper's doodles are a shade off), the
    piece that holds the seed, with the text inside it filled in."""
    a = np.array(rgb).astype(np.int16)
    ref = a[seed[1], seed[0]]
    m = (np.abs(a - ref).max(2) <= tol).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_px * 2 + 1,) * 2)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.where(lab == lab[seed[1], seed[0]], 255, 0).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = np.zeros_like(m); cv2.drawContours(out, cs, -1, 255, cv2.FILLED)
    out = cv2.dilate(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return out
def soft(m, r=1.2):
    return cv2.GaussianBlur(m, (0, 0), r)
def card(rgb, alpha, width, tilt=0.0, shadow=(0, 10, 26, 0.42), ss=2):
    """rgb PIL image + alpha (uint8) -> RGBA numpy at the given width, tilted, with a drop shadow. Returns (rgba, pad)."""
    W = int(round(width * ss)); H = int(round(rgb.height * W / rgb.width))
    im = rgb.resize((W, H), Image.LANCZOS)
    al = Image.fromarray(alpha).resize((W, H), Image.LANCZOS)
    im.putalpha(al)
    pad = int(60 * ss)
    canvas = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0)); canvas.paste(im, (pad, pad), im)
    if tilt: canvas = canvas.rotate(tilt, resample=Image.BICUBIC, expand=False)
    a = canvas.split()[3]
    dx, dy, blur, op = shadow
    sh = Image.new('L', canvas.size, 0); sh.paste(a, (int(dx * ss), int(dy * ss)))
    sh = sh.filter(ImageFilter.GaussianBlur(blur * ss)).point(lambda v: int(v * op))
    out = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    black = Image.new('RGBA', canvas.size, (0, 0, 0, 255)); out.paste(black, (0, 0), sh)
    out = Image.alpha_composite(out, canvas)
    out = out.resize((out.width // ss, out.height // ss), Image.LANCZOS)
    return np.array(out), pad // ss
def build(outdir, wA=860, wB=900, wC=860):
    wa = Image.open(U + FILES['msg_a']).convert('RGB')
    box = (30, 0, 1035, 242); a = wa.crop(box)
    mA = bubble_mask(a, (400 - box[0], 30 - box[1]))
    ys, xs = np.where(mA > 0); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    A = a.crop(bb); mA = soft(mA[bb[1]:bb[3], bb[0]:bb[2]])
    m50 = Image.open(U + FILES['msg_c']).convert('RGB')
    mC = bubble_mask(m50, (500, 30))
    ys, xs = np.where(mC > 0); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    C = m50.crop(bb); mC = soft(mC[bb[1]:bb[3], bb[0]:bb[2]])
    d = Image.open(U + FILES['dash']).convert('RGB')
    tbl = d.crop((582, 852, 1110, 1064))                 # ROAS | CPA | Purchase value: header and the two rows
    chip = d.crop((662, 97, 994, 149))                   # the dashboard's own date range, so the period is on the card
    B = Image.new('RGB', (tbl.width, chip.height + tbl.height), (255, 255, 255))
    B.paste(chip, (2, 0)); B.paste(tbl, (0, chip.height))
    mB = Image.new('L', B.size, 0); ImageDraw.Draw(mB).rounded_rectangle((0, 0, B.width - 1, B.height - 1), radius=16, fill=255)
    mB = np.array(mB)
    res = {}
    for name, im, m, w, tilt in (('A', A, mA, wA, 1.1), ('B', B, mB, wB, -0.7), ('C', C, mC, wC, 0.6)):
        rgba, pad = card(im, m, w, tilt)
        Image.fromarray(rgba).save(outdir + 'card_%s.png' % name)
        res[name] = (rgba, pad); print(name, 'source', im.size, 'card', rgba.shape, 'pad', pad)
    return res
if __name__ == '__main__':
    r = build(sys.argv[1])
    # preview on mid grey and on orange
    for bg, nm in (((120, 120, 120), 'grey'), ((70, 140, 235), 'orange')):
        H = sum(v[0].shape[0] - 2 * v[1] for v in r.values()) + 200
        cv = np.full((H, 1080, 3), bg, np.uint8)[:, :, ::-1].copy(); y = 40
        for k in 'ABC':
            rgba, pad = r[k]; h, w = rgba.shape[:2]; x = (1080 - w) // 2
            reg = cv[y - pad + 0:y - pad + h, x:x + w] if y - pad >= 0 else None
            yy = max(y - pad, 0); src = rgba[(yy - (y - pad)):]
            reg = cv[yy:yy + src.shape[0], x:x + w]; al = src[:reg.shape[0], :, 3:4] / 255.0
            reg[:] = (reg * (1 - al) + src[:reg.shape[0], :, :3] * al).astype(np.uint8)
            y += h - 2 * pad + 30
        Image.fromarray(cv).save(sys.argv[1] + 'cards_preview_%s.jpg' % nm, quality=92)
