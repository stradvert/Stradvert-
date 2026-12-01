# audition_open.example.py : the same opening on several tracks, for him to pick by ear (he asked for "different music options" on a hook
# built around a drop). Copy it beside the main build folder and set OPT, END and OUT. For each track: a folder beside the main build, the
# opening of the main cut list up to END, the trailer cut on that track's own beat (SCORE picks the beat in spec_helpers.py), the track's
# hard entry placed on the title cut, a label on screen with the track's name, and a measure of the entry against the cut.
# Before: pick tracks from the library's catalogue (never from memory), run drops.py on them, keep the ones with a hard entry and enough
# above 170 Hz to be heard on a phone, and fit each one's beat around its entry with beatgrid.py. Pieces already rendered anywhere are reused.
import os, sys, json, subprocess, shutil, glob
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw
from scipy.signal import butter, sosfiltfilt
S = os.path.dirname(os.path.abspath(__file__))
M = S + '/build3'
OUT = os.environ.get('OUT', 'video_out')                 # where the labelled clips go
END = "vo('O4'"                                          # the opening runs up to this line of the main cut list
# letter: (track file, seconds of its hard entry, title, note for the label)
OPT = {'E': ('coming.mp3', 60.992, 'I Can Feel it Coming', 'the one in now'),
       'G': ('go_cart.mp3', 15.68, 'Go Cart', 'clean, bass drop'),
       'U': ('unanswered.mp3', 70.26, 'Unanswered Questions', 'minimal, dark beat'),
       'H': ('griphop.mp3', 138.68, 'Griphop', 'rap beat, big strings')}
main = open(M + '/spec.py').read()
a = main.index("ch('1. Cold open', None)")
spec = main[:a] + main[a:main.index(END)]
KEYS = ('id', 'kind', 'src', 'f0', 'n', 'cy', 'opts', 'text', 'cap', 'ask', 'ty', 'note', 'style', 'va', 'punch', 'hit', 'hask', 'z', 'ctr', 'pos', 'trin', 'trout', 'chfirst', 'chl', 'sub',
        'bars', 'mg', 'snd', 'tag')
key = lambda p: json.dumps({k: p.get(k) for k in KEYS}, sort_keys=True)
have = {}
for d in [M] + sorted(glob.glob(S + '/au?')) + sorted(glob.glob(S + '/hk?')):
    e = d + ('/seg_edl.json' if d == M else '/edl.json')
    if os.path.exists(e):
        for p in json.load(open(e)):
            f = f"{d}/seg/{p['i']:04d}.mp4"
            if os.path.exists(f):
                have.setdefault(key(p), f)
sys.path.insert(0, M)
num = 0
for X in (sys.argv[1:] or list(OPT)):
    track, drop, title, note = OPT[X]
    num = list(OPT).index(X) + 1
    d = f'{S}/au{X}'
    os.makedirs(d + '/seg', exist_ok=True)
    for f in ('an', 'ext', 'vo', 'music', 'slots.json', 'tr.json', 'la.py', 'skin.py', 'snd.py', 'spec_helpers.py', 'mp_common.py', 'project.py'):
        if not os.path.lexists(f'{d}/{f}'):
            os.symlink(f'{M}/{f}', f'{d}/{f}')
    if not os.path.exists(d + '/track_cache.json'):
        shutil.copy(M + '/track_cache.json', d + '/track_cache.json')
    open(d + '/spec.py', 'w').write(spec)
    env = dict(os.environ, SCORE=X)
    run = lambda *a_: subprocess.run(list(a_), cwd=d, env=env, capture_output=True, text=True)
    for step in ('plan', 'audio', 'caps', 'track', 'sides', 'cues'):
        r = run('python3', 'la.py', step)
        if r.returncode:
            print(X, step, 'FAILED', r.stderr[-700:]); sys.exit(1)
    P = json.load(open(d + '/edl.json'))
    # Pieces go into a fresh folder, never shuffled in place. A rebuild that moved every piece along by one copied each piece over
    # the next before it had been read, and four clips went out with one shot repeated from ten seconds in.
    def frames(f_):
        r_ = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f_],
                            capture_output=True, text=True).stdout.strip()
        return int(r_) if r_.isdigit() else -1
    new = d + '/seg_new'
    shutil.rmtree(new, ignore_errors=True)
    os.makedirs(new)
    todo = []
    for p in P:
        f = have.get(key(p))
        if f and os.path.exists(f) and frames(f) == p['n']:
            shutil.copy2(f, f"{new}/{p['i']:04d}.mp4")
        else:
            todo.append(p['id'])
    shutil.rmtree(d + '/seg', ignore_errors=True)
    os.rename(new, d + '/seg')
    tt = [p for p in P if p['id'] == 'TITLE'][0]['at'] / 30
    first, last = P[0], P[-1]
    open(d + '/music_plan.py', 'w').write(f'''from mp_common import *
GAIN = {{'sync': 0.20, 'voice': 0.30, 'vo': 0.62, 'title': 1.0, 'nat': 0.42, 'freeze': 0.0}}
FX_GAIN = 0.62
REGIONS = [('file:{track}@{drop - tt:.3f}', '{first.get('base') or first['id']}@s', '{last.get('base') or last.get('vo') or last['id']}@e', 'fade', 1.3),
           ('impact', 'TITLE@s', 'TITLE@e+0.6', 'ring')]
def extra(P_, EV, when):
    return []
''')
    if todo:
        run('python3', 'la.py', 'render', *todo)
    else:
        open(d + '/concat.txt', 'w').write(''.join(f"file 'seg/{p['i']:04d}.mp4'\n" for p in P))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'concat.txt', '-c', 'copy', 'video.mp4'], cwd=d, check=True)
    bad = [(p['id'], p['n'], frames(f"{d}/seg/{p['i']:04d}.mp4")) for p in P if frames(f"{d}/seg/{p['i']:04d}.mp4") != p['n']]
    if bad:
        print(X, 'PIECES OF THE WRONG LENGTH', bad); sys.exit(1)
    r2 = run('python3', 'snd.py')
    fin = [l for l in (r2.stdout + r2.stderr).split('\n') if 'final' in l]
    if not fin:
        print(X, 'mix FAILED', r2.stderr[-600:]); sys.exit(1)
    # label and encode
    os.chdir(M)
    import skin
    f = skin.F('m7', 30)
    txt = f'MUSIC {num}: {title} ({note})'
    w = int(ImageDraw.Draw(Image.new('RGB', (8, 8))).textlength(txt, font=f)) + 44
    im = Image.new('RGBA', (w, 58), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, w - 1, 57), 14, fill=(255, 214, 10, 240))
    dr.text((22, 29), txt, font=f, fill=(12, 12, 12, 255), anchor='lm')
    im.save(d + '/label.png')
    out = f"{OUT}/hook_music_{num}_{track.split('.')[0]}_720p.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/video.mp4', '-i', d + '/mix.wav', '-i', d + '/label.png', '-filter_complex',
                    '[0:v]scale=1280:720:flags=lanczos[v];[v][2:v]overlay=28:24[o]', '-map', '[o]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium',
                    '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', out], check=True)
    # the entry against the title cut, and the trailer cuts in beats after it
    a_, sr = sf.read(d + '/mix.wav')
    m = a_.mean(axis=1) if a_.ndim > 1 else a_
    hop = int(0.01 * sr)
    env_ = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2)) for i in range(int((tt - 0.5) * sr), int((tt + 0.5) * sr), hop)])
    b4, af = np.sqrt(np.mean(m[int((tt - 1.2) * sr):int((tt - 0.05) * sr)] ** 2)), np.sqrt(np.mean(m[int((tt + 0.02) * sr):int((tt + 1.2) * sr)] ** 2))
    step = (np.argmax(env_ > (b4 + af) / 2) * 0.01 - 0.5) * 1000
    beat = {'E': 0.6384, 'G': 0.5218, 'U': 0.6929, 'H': 0.6661}[X]
    cuts = [round((p['at'] / 30 - tt) / beat, 2) for p in P if p['id'].startswith('TR') or p['id'] == 'F1' or p['id'] == 'F2']
    dur = sum(p['n'] for p in P) / 30
    print(f"{X} {title:24s} {dur:5.1f} s; rendered {len(todo)}; title at {tt:.2f}; level {20 * np.log10(b4):.1f} -> {20 * np.log10(af):.1f} dB, step {step:+.0f} ms; cuts in beats {cuts}; {fin[0].strip()}; {os.path.getsize(out) / 1e6:.1f} MB", flush=True)
    pr = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.split()
    print('   finished file:', pr, 'cut list', round(sum(p['n'] for p in P) / 30, 2), '(look at the sheet before sending)', flush=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', "select='eq(n,0)+gte(t-prev_selected_t,1.6)',scale=384:216,tile=7x3", '-frames:v', '1', '-q:v', '3', f'{S}/au_sheet_{X}.jpg'], check=True)
