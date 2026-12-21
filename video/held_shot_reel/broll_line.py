#!/usr/bin/env python3
"""B-roll line reel: one vertical clip, a line over the opening, a bracket line that lands on the reveal.
No music in the file: the track is attached from Instagram's library when the reel is booked.

  python3 -I broll_line.py SRC OUT.mp4 --l1 "Your next ad isn't|in a studio." --l1t 0.2,2.35 --l1y 520 \
      --l2 "(it's out here)" --l2t 3.6,8.1 --l2y 1290 [--still 1.2,5.0 DIR]
"""
import argparse, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
W, H, SS = 1080, 1920, 2


def text_png(lines, size, weight, path, dark=0.0, lead=1.22):
    """white type, a soft and a tight shadow, optional soft darkening behind it -> RGBA png, returns (w, h)"""
    f = ImageFont.truetype(FONT % weight, size * SS)
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    ws = [d0.textlength(t, font=f) for t in lines]
    asc, desc = f.getmetrics(); lh = int((asc + desc) * lead)
    pad = 90 * SS
    w = int(max(ws)) + 2 * pad; h = lh * len(lines) + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if dark > 0:
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle([pad * 0.45, pad * 0.55, w - pad * 0.45, h - pad * 0.55], radius=60 * SS, fill=int(255 * dark))
        m = m.filter(ImageFilter.GaussianBlur(34 * SS))
        im = Image.merge('RGBA', (Image.new('L', (w, h), 0),) * 3 + (m,))
    sh = Image.new('L', (w, h), 0); ds = ImageDraw.Draw(sh)
    for i, t in enumerate(lines):
        ds.text(((w - ws[i]) / 2, pad + i * lh + 2 * SS), t, font=f, fill=255)
    soft = sh.filter(ImageFilter.GaussianBlur(9 * SS)).point(lambda v: int(v * 0.75))
    tight = sh.filter(ImageFilter.GaussianBlur(2 * SS)).point(lambda v: int(v * 0.6))
    for s in (soft, tight):
        im = Image.alpha_composite(im, Image.merge('RGBA', (Image.new('L', (w, h), 0),) * 3 + (s,)))
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        d.text(((w - ws[i]) / 2, pad + i * lh), t, font=f, fill=(255, 255, 255, 255))
    im = im.resize((w // SS, h // SS), Image.LANCZOS)
    im.save(path)
    return im.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--l1'); ap.add_argument('--l1t'); ap.add_argument('--l1y', type=int, default=520)
    ap.add_argument('--l1size', type=int, default=66)
    ap.add_argument('--l2'); ap.add_argument('--l2t'); ap.add_argument('--l2y', type=int, default=1290)
    ap.add_argument('--l2size', type=int, default=56); ap.add_argument('--l2dark', type=float, default=0.42)
    ap.add_argument('--l1dark', type=float, default=0.0)
    ap.add_argument('--ss', type=float, default=0.0); ap.add_argument('--t', type=float, default=0.0)
    ap.add_argument('--lufs', type=float, default=-18.0)
    ap.add_argument('--still', nargs=2, metavar=('TIMES', 'DIR'))
    a = ap.parse_args()
    tmp = os.path.splitext(a.out)[0] + '_ov'
    os.makedirs(tmp, exist_ok=True)
    ins, fc, last = [], [], 'base'
    fc.append(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps=30,format=yuv420p[base]")
    k = 1
    for tag, txt, tt, y, size, wt, dark in (('l1', a.l1, a.l1t, a.l1y, a.l1size, 'SemiBold', a.l1dark),
                                            ('l2', a.l2, a.l2t, a.l2y, a.l2size, 'SemiBold', a.l2dark)):
        if not txt: continue
        t0, t1 = [float(v) for v in tt.split(',')]
        p = os.path.join(tmp, tag + '.png')
        w, h = text_png(txt.split('|'), size, wt, p, dark)
        ins += ['-loop', '1', '-framerate', '30', '-i', p]
        x = (W - w) // 2; y0 = y - h // 2
        fc.append(f"[{k}:v]format=rgba,fade=in:st={t0}:d=0.28:alpha=1,fade=out:st={t1 - 0.22}:d=0.22:alpha=1[o{k}]")
        rise = f"{y0}+16*pow(1-min(1\\,max(0\\,(t-{t0})/0.32))\\,2)"
        fc.append(f"[{last}][o{k}]overlay=x={x}:y='{rise}':enable='between(t,{t0},{t1})':shortest=0:eof_action=pass[v{k}]")
        last = f'v{k}'; k += 1
    pre = ['-ss', str(a.ss)] if a.ss else []
    dur = ['-t', str(a.t)] if a.t else []
    if a.still:
        os.makedirs(a.still[1], exist_ok=True)
        for ts in a.still[0].split(','):
            o = os.path.join(a.still[1], 'still_%s.jpg' % ts)
            cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y'] + pre + ['-i', a.src] + ins + \
                  ['-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-ss', ts, '-frames:v', '1', '-q:v', '3', o]
            subprocess.run(cmd, check=True)
        return
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.src],
                           capture_output=True, text=True).stdout.strip()
    total = (a.t or float(probe) - a.ss)
    af = f"[0:a]loudnorm=I={a.lufs}:TP=-2:LRA=11,afade=in:st=0:d=0.08,afade=out:st={total - 0.15:.3f}:d=0.15,aresample=48000[a]"
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y'] + pre + dur + ['-i', a.src] + ins + \
          ['-filter_complex', ';'.join(fc) + ';' + af, '-map', f'[{last}]', '-map', '[a]', '-t', f'{total:.3f}',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-map_metadata', '-1', '-movflags', '+faststart', a.out]
    subprocess.run(cmd, check=True)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
