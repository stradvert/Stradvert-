# phone_mock.py: brand-styled 1080x1920 b-roll for an app ad (phone with a screen recording, a card, a camera view).
# Use: import phone_mock as mock; see the job script pattern in the README ("An app ad in the client's own look").
#   phone(...)  a screen recording's frames inside a phone on the brand's colour, with a pop in and a slow push to a point
#   card(...)   an image or a clip in a bordered card with a hard shadow, a label above it
#   full(...)   frames cropped to fill the frame (a camera view), with an optional shutter flash
# Look: flat brand colour, halftone dots, one huge word in a condensed type behind, black borders and hard offset shadows.
import os, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30


def ease_back(x, s=1.6):
    x = min(1.0, max(0.0, x)); x -= 1
    return x * x * ((s + 1) * x + s) + 1


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def background(col, dot, word=None, font=None, wcol=(255, 255, 255), wy=70, size=300, edge=(17, 17, 17)):
    im = Image.new('RGB', (W, H), col); d = ImageDraw.Draw(im)
    sp = 24
    for j, y in enumerate(range(-sp, H + sp, sp)):
        for i, x in enumerate(range(-sp, W + sp, sp)):
            xx = x + (sp // 2 if j % 2 else 0)
            r = 1.2 + 5.2 * (0.5 + 0.5 * math.sin((xx * 0.6 + y) / 260.0))      # dots that swell in soft diagonal bands
            d.ellipse((xx - r, y - r, xx + r, y + r), fill=dot)
    if word:
        f = ImageFont.truetype(font, size)
        while d.textlength(word, font=f) > W - 70: size -= 6; f = ImageFont.truetype(font, size)
        tw = d.textlength(word, font=f); x = (W - tw) / 2
        for o in range(16, 0, -2): d.text((x + o, wy + o), word, font=f, fill=edge)       # the hard extrusion
        d.text((x, wy), word, font=f, fill=wcol, stroke_width=9, stroke_fill=edge)
    return im


def rounded(size, r, fill):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
    if fill is None: return m
    im = Image.new('RGBA', size, fill); im.putalpha(m); return im


class Writer:
    def __init__(self, out, audio=None):
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
        if audio: cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-g', '15', '-map_metadata', '-1', out]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE); self.n = 0

    def put(self, im):
        self.p.stdin.write(np.asarray(im.convert('RGB'), np.uint8).tobytes()); self.n += 1

    def close(self):
        self.p.stdin.close(); self.p.wait()


def phone_img(screen, sw=640, crop_top=0.045, crop_bot=0.0):
    """A screenshot in a black phone body. Returns RGBA and the screen box inside it."""
    w0, h0 = screen.size
    sc = screen.crop((0, int(h0 * crop_top), w0, int(h0 * (1 - crop_bot))))
    sh = int(round(sw * sc.size[1] / sc.size[0]))
    sc = sc.convert('RGB').resize((sw, sh), Image.LANCZOS)
    bz = 18; bw, bh = sw + 2 * bz, sh + 2 * bz
    body = rounded((bw, bh), 84, (14, 14, 16, 255))
    ImageDraw.Draw(body).rounded_rectangle((3, 3, bw - 4, bh - 4), 81, outline=(60, 60, 64), width=3)
    body.paste(sc, (bz, bz), rounded((sw, sh), 66, None))
    return body, (bz, bz, sw, sh)


def place(canvas, img, cx, cy, s, shadow=24):
    """Paste an RGBA image scaled by s, centred at cx, cy, with a hard black offset shadow."""
    w, h = img.size; nw, nh = max(2, int(w * s)), max(2, int(h * s))
    im = img.resize((nw, nh), Image.BICUBIC)
    x, y = int(cx - nw / 2), int(cy - nh / 2)
    if shadow:
        sh = Image.new('RGBA', (nw, nh), (17, 17, 17, 255)); sh.putalpha(im.split()[3])
        canvas.paste(sh, (x + int(shadow * s), y + int(shadow * s)), sh)
    canvas.paste(im, (x, y), im)


def phone(out, frames, dur, bg, focus=(0.5, 0.45), z=(1.0, 1.25), center=(540, 1110), fps_src=None, sw=640, crop_top=0.045, hold_from=None):
    """frames: list of paths, one per output frame (repeats allowed) or a few stills spread over dur."""
    n = int(round(dur * FPS)); wr = Writer(out)
    cache = {}
    for k in range(n):
        t = k / FPS
        f = frames[min(len(frames) - 1, int(k * len(frames) / n))] if fps_src is None else frames[min(len(frames) - 1, int(t * fps_src))]
        if f not in cache:
            cache.clear(); cache[f] = phone_img(Image.open(f), sw, crop_top)
        ph, (sx, sy, sw_, sh_) = cache[f]
        pop = ease_back(t / 0.28); zz = z[0] + (z[1] - z[0]) * ease(t / max(0.5, dur))
        s = (0.86 + 0.14 * pop) * zz
        # the focus point of the screen, in phone pixels
        fx = sx + focus[0] * sw_; fy = sy + focus[1] * sh_
        pw, phh = ph.size
        # at zoom 1 the phone sits centred on `center`; as it pushes, the focus point drifts towards the middle of the frame
        ax = center[0] + (fx - pw / 2); ay = center[1] + (fy - phh / 2)
        q = ease(t / max(0.5, dur)) * 0.6
        tx = ax + (540 - ax) * q; ty = ay + (1000 - ay) * q
        cx = tx - (fx - pw / 2) * s; cy = ty - (fy - phh / 2) * s + (1 - pop) * 70
        c = bg.copy(); place(c, ph, cx, cy, s); wr.put(c)
    wr.close(); return n


def card(out, src, dur, bg, w=880, cy=1030, label=None, label_font=None, rot=0.0, audio=None, t0=0.0, border=10, label_col=((17, 17, 17), (255, 210, 10))):
    """src: an image path, or a video path (its frames are read at FPS from t0)."""
    n = int(round(dur * FPS)); wr = Writer(out, audio)
    vid = src.endswith('.mp4')
    if vid:
        r = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', src, '-vf', f'fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                             stdout=subprocess.PIPE)
        import json
        info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', src],
                                         capture_output=True, text=True).stdout)['streams'][0]
        vw, vh = info['width'], info['height']
    else:
        still = Image.open(src).convert('RGB'); vw, vh = still.size
    hh = int(round(w * vh / vw))
    lab = None
    if label:
        f = ImageFont.truetype(label_font, 76); tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        tw = int(tmp.textlength(label, font=f)); lab = Image.new('RGBA', (tw + 64, 118), (0, 0, 0, 0))
        ImageDraw.Draw(lab).rounded_rectangle((0, 0, tw + 63, 117), 16, fill=label_col[0])
        ImageDraw.Draw(lab).text((32, 12), label, font=f, fill=label_col[1])
    last = None
    for k in range(n):
        t = k / FPS
        if vid:
            buf = r.stdout.read(vw * vh * 3)
            fr = Image.frombytes('RGB', (vw, vh), buf) if len(buf) == vw * vh * 3 else last
        else: fr = still
        last = fr
        img = Image.new('RGBA', (w + 2 * border, hh + 2 * border), (17, 17, 17, 255))
        img.paste(fr.resize((w, hh), Image.LANCZOS), (border, border))
        m = rounded(img.size, 22, None); img.putalpha(m)
        if rot: img = img.rotate(rot, Image.BICUBIC, expand=True)
        pop = ease_back(t / 0.26); s = 0.88 + 0.12 * pop
        c = bg.copy()
        place(c, img, 540, cy + (1 - pop) * 60, s, shadow=20)
        if lab is not None:
            lp = ease_back((t - 0.12) / 0.26)
            if lp > 0:
                ytop = cy - (hh + 2 * border) * s / 2 - 150
                place(c, lab, 540, ytop + 59 + (1 - lp) * 30, 0.7 + 0.3 * lp, shadow=10)
        wr.put(c)
    if vid: r.stdout.close(); r.wait()
    wr.close(); return n


def full(out, frames, box, flash_at=None, focus=0.5):
    """frames: one path per output frame. box: (y0, y1) rows of the source to keep (cuts a banner off), the width is cropped to 9:16."""
    wr = Writer(out)
    for k, f in enumerate(frames):
        im = Image.open(f).convert('RGB'); w0, h0 = im.size
        y0, y1 = box; ch = y1 - y0; cw = int(ch * W / H)
        x0 = int(min(max(focus * w0 - cw / 2, 0), w0 - cw))
        fr = im.crop((x0, y0, x0 + cw, y1)).resize((W, H), Image.LANCZOS)
        if flash_at is not None and k >= flash_at:
            a = max(0.0, 1.0 - (k - flash_at) / 5.0) * 0.95
            if a > 0: fr = Image.blend(fr, Image.new('RGB', (W, H), (255, 255, 255)), a)
        wr.put(fr)
    wr.close(); return len(frames)
