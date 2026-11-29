# audition.py: the same stretches of the finished picture under each audition mix, with a label saying what is playing.
# He picks music by ear and in context, so send these before a full export. Run from the project folder:
#   MUSIC_PLAN=music_plan_A MIX_TAG=A python3 snd_meme.py      (once per score: writes mix_A.wav and leaves mix.wav alone)
#   python3 audition.py A B C
# audition.json: {"picture": "final_1080.mp4", "font": "fonts/montserrat-latin-700-normal.ttf", "out": "../video_out/x/",
#                 "cuts": [[0, 52], [240, 32], [543, 26]], "labels": {"A": ["SCORE A   hook  <track>", "...", "..."]}}
# One label per cut. No colons, commas or apostrophes in a label (the text goes through a filter graph), and no dashes.
import sys, os, json, subprocess

B = os.getcwd() + '/'
C = json.load(open(B + 'audition.json'))
os.makedirs(B + 'aud', exist_ok=True)
os.makedirs(C['out'], exist_ok=True)
for k in sys.argv[1:]:
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for s, d in C['cuts']:
        cmd += ['-ss', str(s), '-t', str(d), '-i', B + C['picture']]
    for s, d in C['cuts']:
        cmd += ['-ss', str(s), '-t', str(d), '-i', B + f'mix_{k}.wav']
    n = len(C['cuts'])
    fc = []
    for i, (s, d) in enumerate(C['cuts']):
        tf = B + f'aud/label_{k}_{i}.txt'
        open(tf, 'w').write(C['labels'][k][i])
        fc.append(f"[{i}:v]scale=1280:720:flags=bicubic,drawtext=fontfile={B + C['font']}:textfile={tf}:x=24:y=20:fontsize=26:fontcolor=white:"
                  f"box=1:boxcolor=black@0.62:boxborderw=12[v{i}]")
        fc.append(f"[{i + n}:a]afade=t=in:d=0.12,afade=t=out:st={d - 0.25}:d=0.25[a{i}]")
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]')
    out = C['out'] + f'music_audition_{k}.mp4'
    subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '25',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')
