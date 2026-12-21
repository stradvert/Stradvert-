#!/usr/bin/env python3
"""Native reel: one or more vertical clips joined, with text that looks typed in the app (a rounded box behind
each line, the boxes of a block merged into one shape, text that pops on and off with no fade).
  python3 -I native_reel.py spec.json [--still 0.5,3.0 DIR]
spec: {"out":..., "font":"/path/Bold.ttf", "lufs":-16,
       "clips":[{"src":..., "ss":0, "t":8.2, "sharpen":0}],
       "items":[{"text":"a|b","t":[0.0,8.0],"y":360,"size":64,"bg":"#FFFFFF","fg":"#000000","align":"center","x":60}]}
t and y are on the joined timeline and the 1080x1920 frame; y is the centre of the block."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, SS = 1080, 1920, 3


def box_png(lines, size, path, font, bg='#FFFFFF', fg='#000000', align='center'):
    f = ImageFont.truetype(font, size * SS)
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    ws = [d0.textlength(t, font=f) for t in lines]
    asc, desc = f.getmetrics()
    lh = int(size * SS * 1.42); px = int(size * SS * 0.42); r = int(size * SS * 0.26)
    m = r * 2
    w = int(max(ws)) + 2 * px + 2 * m; h = lh * len(lines) + 2 * m
    mask = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(mask)
    xs = []
    for i, t in enumerate(lines):
        bw = ws[i] + 2 * px
        x0 = m if align == 'left' else (w - bw) / 2
        xs.append(x0 + px)
        dm.rectangle([x0, m + i * lh, x0 + bw, m + (i + 1) * lh], fill=255)
    # blur then threshold: rounds the outer corners and the inner joins between lines of different width
    mask = mask.filter(ImageFilter.GaussianBlur(r * 0.55)).point(lambda v: 255 if v > 127 else 0)
    mask = mask.filter(ImageFilter.GaussianBlur(SS * 0.6))
    im = Image.new('RGBA', (w, h), bg); im.putalpha(mask)
    d = ImageDraw.Draw(im)
    ty = (lh - (asc + desc)) / 2
    for i, t in enumerate(lines): d.text((xs[i], m + i * lh + ty), t, font=f, fill=fg)
    im = im.resize((w // SS, h // SS), Image.LANCZOS); im.save(path)
    return im.size, (m + px) // SS


def loud(src, ss, t):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-ss', str(ss), '-t', str(t), '-i', src, '-vn', '-af', 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])


def main():
    sp = json.load(open(sys.argv[1]))
    still = sys.argv[3:5] if len(sys.argv) > 2 and sys.argv[2] == '--still' else None
    tmp = os.path.splitext(sp['out'])[0] + '_ov'; os.makedirs(tmp, exist_ok=True)
    ins, fc, n = [], [], len(sp['clips'])
    for i, c in enumerate(sp['clips']):
        ins += ['-ss', str(c.get('ss', 0)), '-t', str(c['t']), '-i', c['src']]
        sharp = ',unsharp=5:5:%s:5:5:0' % c['sharpen'] if c.get('sharpen') else ''
        fc.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}{sharp},fps=30,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[c{i}]")
        if not still:
            g = c.get('gain', sp.get('lufs', -16) - loud(c['src'], c.get('ss', 0), c['t']))
            print('clip', i, 'gain %.1f dB' % g)
            fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB,afade=in:st=0:d=0.04,afade=out:st={c['t'] - 0.06:.3f}:d=0.06,asetpts=PTS-STARTPTS[a{i}]")
    fc.append(''.join(f'[c{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[base]')
    last = 'base'
    for k, it in enumerate(sp['items']):
        p = os.path.join(tmp, 'i%02d.png' % k)
        (w, h), pad = box_png(it['text'].split('|'), it.get('size', 64), p, sp['font'], it.get('bg', '#FFFFFF'), it.get('fg', '#000000'), it.get('align', 'center'))
        t0, t1 = it['t']
        x = it['x'] - pad if it.get('align') == 'left' else (W - w) // 2 + it.get('dx', 0)
        ins += ['-i', p]
        fc.append(f"[{last}][{n + k}:v]overlay=x={x}:y={it['y'] - h // 2}:enable='between(t,{t0},{t1 - 0.001})'[v{k}]")
        last = f'v{k}'
    if still:
        os.makedirs(still[1], exist_ok=True)
        for ts in still[0].split(','):
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc) + f';[{last}]trim=start={ts},setpts=PTS-STARTPTS[o]',
                            '-map', '[o]', '-frames:v', '1', '-q:v', '3', os.path.join(still[1], 'still_%05.2f.jpg' % float(ts))], check=True)
        return
    fc.append(''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1,alimiter=limit=0.78:attack=2:release=60:level=0[a]')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-r', '30',
                    '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', sp['out']], check=True)
    print('wrote', sp['out'])


if __name__ == '__main__':
    main()
