# listen.example.py : listen-only clips of music candidates, for him to pick by ear. Each is a stretch around the track's big entry (thirteen seconds
# before it, twenty after), levelled alike, under a still card with its number, its name and what is in it (from the library's own catalogue).
import os, sys, subprocess
from PIL import Image, ImageDraw
S = os.path.dirname(os.path.abspath(__file__))
B = os.environ.get('BUILD', os.getcwd())                 # the build folder (skin.py and music/ live there)
sys.path.insert(0, B)
os.chdir(B)
import skin
OUT = os.environ.get('OUT', 'video_out/music_picks')
os.makedirs(OUT, exist_ok=True)
# number, file, title, start of the stretch, what the catalogue says is in it, what happens
T = [(1, 'track_file_without_mp3', 'Track Title', 38.9, 'what is in it', 'what happens and when')]     # start = the big entry minus thirteen seconds (drops.py)
for n, f, title, a, what, shape in T:
    wav = f'{OUT}/_{n:02d}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', '33', '-i', f'music/{f}.mp3', '-af', 'highpass=f=35,loudnorm=I=-16:TP=-1.5:LRA=14,afade=t=in:d=0.3,afade=t=out:st=31.8:d=1.2',
                    '-ar', '48000', '-ac', '2', wav], check=True)
    im = Image.new('RGB', (1280, 720), (14, 14, 14))
    d = ImageDraw.Draw(im)
    d.text((90, 150), f'{n}', font=skin.F('m7', 230), fill=(255, 214, 10))
    d.text((90, 430), title.upper(), font=skin.F('m7', 64), fill=(245, 245, 245))
    d.text((92, 520), what, font=skin.F('m7', 34), fill=(190, 190, 190))
    d.text((92, 575), shape, font=skin.F('m7', 30), fill=(140, 140, 140))
    d.text((92, 660), 'LISTEN ONLY', font=skin.F('m7', 22), fill=(255, 214, 10))
    png = f'{OUT}/_{n:02d}.png'
    im.save(png)
    out = f"{OUT}/music_{n:02d}_{f}.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '5', '-i', png, '-i', wav, '-c:v', 'libx264', '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-r', '5',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-map_metadata', '-1', '-movflags', '+faststart', out], check=True)
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip()
    os.remove(wav); os.remove(png)
    print(n, title, r, flush=True)
