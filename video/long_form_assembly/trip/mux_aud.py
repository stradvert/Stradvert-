# mux_aud.py <tag> <out.mp4> : one audition file at 720p: the cut for that score, its mix, and a small label saying which track is playing
import sys, os, json, subprocess, importlib
from PIL import Image, ImageDraw
X, out = sys.argv[1], sys.argv[2]
B = os.getcwd()
os.environ['SCORE'] = X
import shutil
shutil.copy(f'{B}/edl_{X}.json', f'{B}/edl.json')
sys.path.insert(0, B)
import skin as fx
mp = importlib.import_module(f'music_plan_{X}')
P = json.load(open(f'{B}/edl_{X}.json'))


def when(s):
    name, edge = s.split('@')
    ps = [p for p in P if p['id'] == name or p.get('base') == name or p.get('vo') == name]
    return (ps[0]['at'] if edge == 's' else ps[-1]['at'] + ps[-1]['n']) / 30


ins, filt, last = [], [], '0:v'
for k, (text, a, b) in enumerate(mp.LABELS):
    f = fx.F('m7', 27)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = int(d0.textlength(text, font=f))
    im = Image.new('RGBA', (tw + 44, 54), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, tw + 43, 53], radius=14, fill=(14, 14, 16, 175))
    d.text((22, 9), text, font=f, fill=(255, 255, 255, 255))
    path = f'{B}/label_{X}_{k}.png'
    im.save(path)
    ins += ['-i', path]
    filt.append(f"[{last}][{k + 2}:v]overlay=(main_w-overlay_w)/2:24:enable='between(t,{when(a) + 0.15:.2f},{when(b) - 0.1:.2f})'[v{k}]")
    last = f'v{k}'
filt.append(f'[{last}]scale=1280:720:flags=lanczos,format=yuv420p[v]')
cmd = ['ffmpeg', '-v', 'error', '-y', '-i', f'{B}/video_{X}.mp4', '-i', f'{B}/mix_{X}.wav'] + ins + ['-filter_complex', ';'.join(filt), '-map', '[v]', '-map', '1:a',
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', out]
subprocess.run(cmd, check=True)
print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')
