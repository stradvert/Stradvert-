# Reel 1, the brand flex: the balcony shot held on its skyline with a slow push, the hook line in the dark
# above the windows, three real screenshot crops landing on the beat, and a loop with no join.
# The shot plays back and forth over a stretch where he sits still and the sun stays clear of the window bar:
# one end is a moment where the camera is at rest, the other is eased (the playback slows to a stop and turns,
# as the camera itself does when it changes direction), with the frames in between blended.
#   python3 flex_reel.py <workdir> <jobdir> stills|render [out.mp4]
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, sys.argv[1])
import plate as P, cards as C
S = sys.argv[2]; MODE = sys.argv[3]
FPS = 30; BEAT = 0.6; N = int(round(12.0 * FPS)); HALF = N // 2
SRC_REST, SRC_LIN, EASE = 240, 150, 18     # rest end (8.0 s), where the straight run would turn (5.0 s), half-width of the eased turn in frames
PERIOD = 180                               # frames for one out-and-back (6 s); the reel is two of them and starts at the rest end
Z0, DZ = 1.12, 0.05
A_OUT = (540.0, 390.0); A_REF = (735.0, 36.0 + 390.0 / Z0)
T_IN = (4.2, 5.4, 6.6); T_OUT = 10.2
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
LINES = ['Apparently stopping strangers', 'on the street is a real job now.']
TXT_SIZE, TXT_TOP, TXT_LEAD = 46, 280, 56
def spos(k):          # reel frame -> source frame position (a fraction inside the eased turn)
    d = abs((k % PERIOD) - PERIOD / 2.0)
    f = d if d >= EASE else d * d / (2.0 * EASE) + EASE / 2.0
    return SRC_LIN + f
def parts(k):         # the source frames a reel frame is made of, with weights
    x = spos(k); i = int(np.floor(x + 1e-9)); fr = x - i
    if fr < 0.02: return [(i, 1.0)]
    if fr > 0.98: return [(i + 1, 1.0)]
    return [(i, 1.0 - fr), (i + 1, fr)]
def zoom(k): return Z0 + DZ * (1 - np.cos(2 * np.pi * (k % N) / N)) / 2
def text_layer():
    ss = 2
    im = Image.new('RGBA', (1080 * ss, 1920 * ss), (0, 0, 0, 0))
    f = ImageFont.truetype(FONT, TXT_SIZE * ss)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh); d = ImageDraw.Draw(im)
    asc, desc = f.getmetrics(); box = []
    for i, ln in enumerate(LINES):
        w = d.textlength(ln, font=f); x = (1080 * ss - w) / 2; y = (TXT_TOP + i * TXT_LEAD) * ss
        bb = d.textbbox((x, y), ln, font=f); box.append([v / ss for v in bb])
        ds.text((x, y + 2 * ss), ln, font=f, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(7 * ss)).point(lambda v: int(min(255, v * 0.75)))
    black = Image.new('RGBA', im.size, (0, 0, 0, 255)); im.paste(black, (0, 0), sh)
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(LINES):
        w = d.textlength(ln, font=f); x = (1080 * ss - w) / 2; y = (TXT_TOP + i * TXT_LEAD) * ss
        d.text((x, y), ln, font=f, fill=(255, 255, 255, 255))
    return np.array(im.resize((1080, 1920), Image.LANCZOS)), box
def over(dst, rgba, x, y, op=1.0):
    h, w = rgba.shape[:2]; H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = src[:, :, 3:4] / 255.0 * op
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = np.clip(reg * (1 - a) + src[:, :, :3] * a + 0.5, 0, 255).astype(np.uint8)
def pop(t):          # 0..1 time since landing -> (scale, opacity, rise in px)
    if t < 0: return None
    d = 0.30; u = min(t / d, 1.0)
    s = 1 + (-0.16) * np.exp(-6.5 * u) * np.cos(7.5 * u)          # small spring to rest
    if u >= 1: s = 1.0
    return s, min(t / 0.09, 1.0), (1 - min(u * 1.6, 1.0)) ** 2 * 18
def leave(t):
    if t < 0: return 1.0, 1.0, 0.0
    u = min(t / 0.22, 1.0)
    return 1 - 0.06 * u, 1 - u, -10 * u
def layout(cards, top=404, gap=-20, xoff=(-8, 10, -4)):
    pos = {}; y = top
    for k, xo in zip('ABC', xoff):
        rgba, pad = cards[k]; h = rgba.shape[0] - 2 * pad; w = rgba.shape[1] - 2 * pad
        pos[k] = (540 + xo, y + h / 2.0); y += h + gap
    return pos, y - gap
def draw_cards(fr, t, cards, pos):
    for k, tin in zip('ABC', T_IN):
        st = pop(t - tin)
        if st is None: continue
        s, op, rise = st
        s2, op2, r2 = leave(t - T_OUT - {'A': 0.06, 'B': 0.03, 'C': 0.0}[k])
        s *= s2; op *= op2; rise += r2
        if op <= 0.003: continue
        rgba, pad = cards[k]
        if abs(s - 1) > 1e-4:
            nw, nh = max(2, int(round(rgba.shape[1] * s))), max(2, int(round(rgba.shape[0] * s)))
            img = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        else: img = rgba
        cx, cy = pos[k]
        over(fr, img, int(round(cx - img.shape[1] / 2)), int(round(cy + rise - img.shape[0] / 2)), op)
def plates(ks, D):
    by = {}; left = {}
    for k in ks:
        pr = parts(k); left[k] = len(pr)
        for i, w in pr: by.setdefault(i, []).append((k, w))
    out = {}; acc = {}; rng = np.random.default_rng(7)
    for i, f in P.frames(S + 'dl/IMG_5868.MOV', min(by), max(by)):
        for k, w in by.get(i, ()):
            M = D.Hm(i) @ P.view(zoom(k), A_REF, A_OUT)
            img = P.to709(P.warp(f, M))
            if w < 1.0: acc[k] = acc[k] + img * w if k in acc else img * w
            else: acc[k] = img
            left[k] -= 1
            if left[k] == 0: out[k] = P.dither8(acc.pop(k), rng)
    return out
def guides(im):
    g = im.copy()
    cv2.rectangle(g, (0, 285), (1079, 1635), (0, 255, 255), 2)          # centre 4:5
    cv2.rectangle(g, (60, 220), (960, 1500), (255, 0, 255), 1)          # clear of the app's buttons
    return g
if __name__ == '__main__':
    D = P.Derot(S + 'work/derot_5868.json', 15)
    cards = C.build(S + 'cards/', 720, 820, 720)
    pos, bottom = layout(cards)
    txt, box = text_layer()
    print('text boxes', [[round(v) for v in b] for b in box], 'cards end at y', round(bottom), 'positions', {k: (round(v[0]), round(v[1])) for k, v in pos.items()})
    if MODE == 'margins':
        worst = [1e9] * 4
        for k in range(N):
            for i, w in parts(k):
                pts, m = P.corners_ok(D.Hm(i) @ P.view(zoom(k), A_REF, A_OUT), D.W, D.H_)
                worst = [min(a, b) for a, b in zip(worst, m)]
        print('source positions at 0, 2.4, 3.0, 3.6, 6.0 s:', [round(spos(k), 2) for k in (0, 72, 90, 108, 180)], 'blended frames', sum(len(parts(k)) > 1 for k in range(N)))
        print('worst margins left right top bottom (source px)', [round(float(v), 1) for v in worst])
    elif MODE == 'stills':
        ts = [0.0, 1.5, 2.4, 3.0, 3.6, 4.3, 5.5, 6.7, 9.0, 10.1, 10.4, 11.0, 11.97]
        ks = [int(round(t * FPS)) for t in ts]
        pl = plates(ks, D)
        tiles = []
        for t, k in zip(ts, ks):
            fr = pl[k].copy(); draw_cards(fr, k / FPS, cards, pos); over(fr, txt, 0, 0)
            Image.fromarray(fr).save(S + 'shots/r1_%05.2f.jpg' % t, quality=93)
            g = guides(fr); cv2.putText(g, '%.2fs' % t, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0, 255, 0), 3)
            tiles.append(cv2.resize(g, (432, 768), interpolation=cv2.INTER_AREA))
        rows = [np.concatenate(tiles[i:i + 5] + [np.zeros_like(tiles[0])] * (5 - len(tiles[i:i + 5])), 1) for i in range(0, len(tiles), 5)]
        Image.fromarray(np.concatenate(rows, 0)).save(S + 'shots/r1_sheet.jpg', quality=88)
    else:
        out = sys.argv[4]
        pl = plates(range(N), D)
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
               '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int', '-pix_fmt', 'yuv420p',
               '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
               '-color_range', 'tv', '-movflags', '+faststart', '-map_metadata', '-1', out]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for k in range(N):
            fr = pl[k].copy(); draw_cards(fr, k / FPS, cards, pos); over(fr, txt, 0, 0)
            enc.stdin.write(fr.tobytes())
        enc.stdin.close(); enc.wait(); print('wrote', out, 'frames', N)
