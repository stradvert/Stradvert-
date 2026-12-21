#!/usr/bin/env python3
"""Line reel: one vertical clip with timed lines of type from a JSON spec (a hook line, captions that can grow).
  python3 -I line_reel.py spec.json [--still 0.5,3.0 DIR]
spec: {"src":..., "out":..., "lufs":-16, "sharpen":0, "items":[{"text":"a|b","t":[0.2,2.3],"y":540,"size":80,
       "color":"#FFFFFF","align":"center","x":60,"dark":0.3}]}
y is the centre of the block; align left uses x as the left edge."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
W, H, SS = 1080, 1920, 2


def text_png(lines, size, path, color='#FFFFFF', dark=0.0, align='center', weight='SemiBold', lead=1.2):
    f = ImageFont.truetype(FONT % weight, size * SS)
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    ws = [d0.textlength(t, font=f) for t in lines]
    asc, desc = f.getmetrics(); lh = int((asc + desc) * lead)
    pad = 90 * SS
    w = int(max(ws)) + 2 * pad; h = lh * len(lines) + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    zero = Image.new('L', (w, h), 0)
    if dark > 0:
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle([pad * 0.45, pad * 0.55, w - pad * 0.45, h - pad * 0.55], radius=60 * SS, fill=int(255 * dark))
        im = Image.merge('RGBA', (zero, zero, zero, m.filter(ImageFilter.GaussianBlur(34 * SS))))
    xs = [pad if align == 'left' else (w - ws[i]) / 2 for i in range(len(lines))]
    sh = Image.new('L', (w, h), 0); ds = ImageDraw.Draw(sh)
    for i, t in enumerate(lines): ds.text((xs[i], pad + i * lh + 2 * SS), t, font=f, fill=255)
    for blur, k in ((9, 0.8), (2, 0.65)):
        s = sh.filter(ImageFilter.GaussianBlur(blur * SS)).point(lambda v: int(v * k))
        im = Image.alpha_composite(im, Image.merge('RGBA', (zero, zero, zero, s)))
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines): d.text((xs[i], pad + i * lh), t, font=f, fill=color)
    im = im.resize((w // SS, h // SS), Image.LANCZOS); im.save(path)
    return im.size, pad // SS


def main():
    sp = json.load(open(sys.argv[1]))
    still = sys.argv[3:5] if len(sys.argv) > 2 and sys.argv[2] == '--still' else None
    tmp = os.path.splitext(sp['out'])[0] + '_ov'; os.makedirs(tmp, exist_ok=True)
    sharp = ',unsharp=5:5:%s:5:5:0' % sp['sharpen'] if sp.get('sharpen') else ''
    fc = [f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}{sharp},fps=30,format=yuv420p[base]"]
    ins, last = [], 'base'
    for k, it in enumerate(sp['items'], 1):
        p = os.path.join(tmp, 'i%02d.png' % k)
        (w, h), pad = text_png(it['text'].split('|'), it.get('size', 76), p, it.get('color', '#FFFFFF'), it.get('dark', 0.0), it.get('align', 'center'))
        t0, t1 = it['t']
        x = it['x'] - pad if it.get('align') == 'left' else (W - w) // 2
        y0 = it['y'] - h // 2
        fi, fo = it.get('fin', 0.14), it.get('fout', 0.12)
        ins += ['-loop', '1', '-framerate', '30', '-i', p]
        fc.append(f"[{k}:v]format=rgba,fade=in:st={t0}:d={fi}:alpha=1,fade=out:st={t1 - fo}:d={fo}:alpha=1[o{k}]")
        rise = f"{y0}+14*pow(1-min(1\\,max(0\\,(t-{t0})/0.2))\\,2)"
        fc.append(f"[{last}][o{k}]overlay=x={x}:y='{rise}':enable='between(t,{t0},{t1})':eof_action=pass[v{k}]")
        last = f'v{k}'
    if still:
        os.makedirs(still[1], exist_ok=True)
        for ts in still[0].split(','):
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', sp['src']] + ins + ['-filter_complex', ';'.join(fc), '-map', f'[{last}]',
                            '-ss', ts, '-frames:v', '1', '-q:v', '3', os.path.join(still[1], 'still_%05.2f.jpg' % float(ts))], check=True)
        return
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', sp['src']], capture_output=True, text=True).stdout)
    dur = sp.get('dur', dur)
    af = f"[0:a]loudnorm=I={sp.get('lufs', -16)}:TP=-2:LRA=11,afade=in:st=0:d=0.06,afade=out:st={dur - 0.12:.3f}:d=0.12,aresample=48000[a]"
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', sp['src']] + ins + ['-filter_complex', ';'.join(fc) + ';' + af, '-map', f'[{last}]', '-map', '[a]',
                    '-t', f'{dur:.3f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-r', '30',
                    '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-map_metadata', '-1', '-movflags', '+faststart', sp['out']], check=True)
    print('wrote', sp['out'])


if __name__ == '__main__':
    main()
