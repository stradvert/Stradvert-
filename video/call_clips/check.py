"""check.py <mp4> [fps=1] [cols=8] : finished-file check. Streams, lengths, tags, loudness, peak, and a sheet of frames."""
import sys, os, json, subprocess, re
import numpy as np
from PIL import Image, ImageDraw
SP = os.environ.get('CALLS_DIR') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the job folder
os.makedirs(os.path.join(SP, 'out', 'chk'), exist_ok=True)

def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', p], capture_output=True, text=True)
    return json.loads(r.stdout)

def main(p, fps=1.0, cols=8):
    j = probe(p)
    v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]
    a = [s for s in j['streams'] if s['codec_type'] == 'audio'][0]
    vd, ad = float(v.get('duration', 0)), float(a.get('duration', 0))
    W, H = v['width'], v['height']
    print(os.path.basename(p), f"{os.path.getsize(p)/1e6:.1f} MB")
    print(f"  video {v['codec_name']} {W}x{H} {v['r_frame_rate']} {v.get('nb_frames')} frames {vd:.3f}s  pix {v.get('pix_fmt')} {v.get('color_space')}/{v.get('color_primaries')}")
    print(f"  audio {a['codec_name']} {a['sample_rate']} Hz ch {a['channels']} {ad:.3f}s   diff {vd-ad:+.3f}s")
    tags = dict(j['format'].get('tags', {}))
    for s in j['streams']:
        for k, val in (s.get('tags') or {}).items():
            tags[f"{s['codec_type']}.{k}"] = val
    bad = {k: val for k, val in tags.items() if k.lower() not in ('major_brand', 'minor_version', 'compatible_brands', 'encoder', 'video.language', 'audio.language', 'video.handler_name', 'audio.handler_name', 'video.vendor_id', 'audio.vendor_id', 'video.encoder')}
    print('  tags:', 'none beyond container defaults' if not bad else bad)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr); pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r.stderr)
    print(f"  loudness {m[-1] if m else '?'} LUFS   true peak {pk[-1] if pk else '?'} dBTP")
    # sheet
    tw = 270 if W <= H else 320
    th = int(round(tw * H / W / 2)) * 2
    n = int(vd * fps) + 1
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'fps={fps},scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, th, tw, 3)
    rows = (len(fr) + cols - 1) // cols
    per = 6 * cols if W <= H else 5 * cols
    out = []
    for k in range(0, len(fr), per):
        part = fr[k:k + per]
        rr = (len(part) + cols - 1) // cols
        sh = Image.new('RGB', (cols * tw, rr * th), (20, 20, 20))
        d = ImageDraw.Draw(sh)
        for i, f in enumerate(part):
            x, y = (i % cols) * tw, (i // cols) * th
            sh.paste(Image.fromarray(f), (x, y))
            d.rectangle([x, y, x + 62, y + 16], fill=(0, 0, 0))
            d.text((x + 3, y + 2), f"{(k + i) / fps:6.2f}", fill=(255, 255, 0))
        o = os.path.join(SP, 'out', 'chk', os.path.basename(p).replace('.mp4', f'_{k // per:02d}.jpg'))
        sh.save(o, quality=82); out.append(o)
    print('  sheets:', *out, sep='\n    ')

if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], float(a[1]) if len(a) > 1 else 1.0, int(a[2]) if len(a) > 2 else 8)
