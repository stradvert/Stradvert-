# watermark.py : moving client preview watermark (Ryan, 11 Dec 2026: a static mark "could move more so it's harder to steal"). Two "CRMPT" marks in the caption yellow drift on slow paths that never repeat,
# so the mark crosses every part of the frame over a few seconds: it cannot be cropped off or blurred out in one place.
# Masters stay clean; this writes a watermarked copy.   python3 -I wm3.py clean.mp4 out.mp4
import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.environ.get('WM_FONT', os.path.join(HERE, 'fonts', 'montserrat-latin-800-normal.ttf'))   # a TTF: PIL may not read woff2


def mark(path, size, alpha, text='CRMPT'):
    f = ImageFont.truetype(FONT, size)
    bb = ImageDraw.Draw(Image.new('RGBA', (1, 1))).textbbox((0, 0), text, font=f)
    pad = 6
    im = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), text, font=f, fill=(242, 250, 29, int(255 * alpha)))
    im.save(path)


def path_expr(tx, ty, px, py):
    # x across 4% to 96% of the width, y across 9% to 88% of the height, each on its own period
    x = f"0.04*W+(0.92*W-w)*(0.5+0.5*sin(2*PI*t/{tx}+{px}))"
    y = f"0.09*H+(0.79*H-h)*(0.5+0.5*sin(2*PI*t/{ty}+{py}))"
    return x, y


def main(src, out, crf='20'):
    w = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width',
                                            '-of', 'json', src]))['streams'][0]['width']
    a, b = os.path.join(os.path.dirname(os.path.abspath(out)), f'.wm_a_{w}.png'), os.path.join(os.path.dirname(os.path.abspath(out)), f'.wm_b_{w}.png')
    if not os.path.exists(a): mark(a, int(w * 0.075), 0.42)
    if not os.path.exists(b): mark(b, int(w * 0.052), 0.30)
    xa, ya = path_expr(9.1, 13.3, 0.0, 1.1)
    xb, yb = path_expr(11.7, 7.9, 2.6, 4.0)
    fc = (f"[0:v][1:v]overlay=x='{xa}':y='{ya}':eval=frame:format=auto[v1];"
          f"[v1][2:v]overlay=x='{xb}':y='{yb}':eval=frame:format=auto,format=yuv420p[v]")
    subprocess.check_call(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-loop', '1', '-i', a, '-loop', '1', '-i', b,
                           '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-shortest',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-color_primaries', 'bt709', '-color_trc', 'bt709',
                           '-colorspace', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', '-map_metadata', '-1', out])


if __name__ == '__main__':
    main(*sys.argv[1:])
