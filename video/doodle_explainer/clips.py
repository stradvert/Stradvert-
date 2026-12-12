# frames for the real clips that sit in taped photos: name -> (source, start s, frames, crop w:h:x:y, out w, out h)
import subprocess, os, sys
SP = '/tmp/claude-0/-home-user-Stradvert-/b287b08f-32c0-5a6e-a5d5-d135d2f2735b/scratchpad'
OUT = SP + '/doodle/clips/'
REC = SP + '/origin/mine/slap/rec.mov'; INTRO = SP + '/origin/br/bb_workshops_intro_2021.mp4'
C = {
    'bat':   (REC, 6.36, 120, '1413:1060:603:0', 960, 720),        # the slap, its own sound (the channel logos sit below row 1060)
    'hit':   (REC, 10.40, 38, '1413:1060:603:0', 960, 720),        # back to the battle, in sync with its sound
    'champ': (INTRO, 47.6, 60, '660:880:1100:60', 540, 720),       # on stage at the championships (sponsor and mixer logos cropped out)
    'crowd': (INTRO, 35.30, 1, '1078:808:421:160', 720, 540),      # the crowd photo (a still)
    'samui': (SP + '/origin/br/bb_ko_samui_2024.mp4', 13.80, 47,
              "960:720:'max(0\\,min(1200\\,40+708*t))':'min(780\\,590+110*t)'", 720, 540),   # v3's path: shop sign and beer banner stay out
    'dot':   (SP + '/broll/ads/dot_trading_with_girl_interview.mp4', 8.6, 100, '1080:1440:0:330', 480, 640),
    'bh75':  (SP + '/origin/br2/bham_IMG_6975.MOV', 3.0, 54, '1080:1440:0:240', 480, 640),
    'rmh':   (SP + '/rmhad_tz3A/rmh.mp4', 0.5, 70, '720:900:0:0', 400, 500),
    'india': (SP + '/origin/br2/india_1000058289.mp4', 5.4, 60, '1080:1440:0:420', 480, 640),
}
only = sys.argv[1:]
for k, (src, t0, n, crop, w, h) in C.items():
    if only and k not in only: continue
    d = OUT + k; os.makedirs(d, exist_ok=True)
    vf = f"fps=30,crop={crop},scale={w}:{h}:flags=lanczos,setsar=1"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-i', src, '-frames:v', str(n), '-an', '-vf', vf,
                    '-q:v', '3', d + '/%04d.jpg'], check=True)
    print(k, len(os.listdir(d)))
