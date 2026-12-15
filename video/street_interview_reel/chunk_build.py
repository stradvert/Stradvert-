# chunk_build.py <spec> <hook> <outdir> [all|audio|stills t,t,...]
# The street interview engine's clean frames, given his look by counter_reel/comp.html, rendered in chunks so the
# disk never holds more than one chunk of frames. Then the voice mix, the look's effects, and the finished file.
import sys, os, json, importlib, subprocess, shutil, time, glob
E = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, E)
import eng
from PIL import Image
REPO = os.path.dirname(E)
name, hook, od = sys.argv[1:4]
mode = sys.argv[4] if len(sys.argv) > 4 else 'all'
spec = importlib.import_module(name).SPEC
gfx = importlib.import_module('gfx_' + name)  # gfx_<spec>.py: fill(D, plan, hook) adds pills, stickers, cards, cues
plan = eng.make_plan(spec, hook, log=lambda *a: None)
FPS = eng.FPS; N = int(round(plan['total'] * FPS))
os.makedirs(od, exist_ok=True)
C = od + '/comp'; os.makedirs(C + '/frames', exist_ok=True); os.makedirs(C + '/fonts', exist_ok=True); os.makedirs(C + '/img', exist_ok=True)
# the look: his comp.html, or a client's own look made by brand_comp.py (gfx.COMP), with any extra fonts (gfx.FONTS, paths)
shutil.copy(f'{REPO}/counter_reel/render.js', C)
shutil.copy(getattr(gfx, 'COMP', None) or f'{REPO}/counter_reel/comp.html', C + '/comp.html')
for f in glob.glob(f'{REPO}/minimal_portrait_reel/fonts/*.woff2') + list(getattr(gfx, 'FONTS', [])): shutil.copy(f, C + '/fonts')
# images the job's graphics use (cards, icons): gfx_<spec>.ASSETS lists file names in <job>/assets
A = eng.C + '/assets'
for f in getattr(gfx, 'ASSETS', []): shutil.copy(f'{A}/{f}', C + '/img')
pic = eng.Picture(plan); pcs = plan['pieces']
shots, caps, cap_end, who = [], [], [], []
prev = 0.0
for i, p in enumerate(pcs):
    shots.append(dict(k=p['id'], t0=round(prev, 3), t1=round(p['pic_end'], 3), f0=1, z0=1.0, z1=1.0, fx=0.5, fy=0.5, sx=0.5, sy=0.5,
                      freeze=False, pop=False, grey=False, bright=False))
    prev = p['pic_end']
    if p.get('nocap'): continue
    phs, _ = pic.caps[i]
    for ph in phs:
        caps.append([[tk['disp'], round(tk['os'], 3)] for tk in ph['toks']])
        cap_end.append(round(ph['t1'], 3)); who.append(str(p.get('who', 'r')).upper())
nos = [s for s in plan['stamps'] if s['kind'] == 'no']
D = dict(nf=N, total=N, shots=shots, caps=caps, capEnd=cap_end, who=who, xs=[round(s['t'], 3) for s in nos], xPos=[],
         noTiles=True, xScale=0.8, xHold=0.30, q=[], check=9999, checkEnd=9999, fz=None, zeroText='', winText='',
         stripOn=None, pills=[], stickers=[], whips=[], snd={}, link='', badge=None, card=None, cues=[], overlays=[])
D = gfx.fill(D, plan, hook)
json.dump(D, open(C + '/data.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(pieces=[dict(id=p['id'], src=p['src'], a=round(p['a'], 3), b=round(p['b'], 3), o0=round(p['o0'], 3), pic_end=round(p['pic_end'], 3)) for p in pcs],
               total=plan['total']), open(od + '/cutlist.json', 'w'), indent=1)
print(f'{hook}: {N} frames, {plan["total"]:.2f} s, {len(pcs)} pieces, {len(caps)} caption phrases, X at {D["xs"]}', flush=True)

# A clip playing in a small card over the picture (the payoff video while someone reacts to it): D['pip'] =
# [dict(s, e, t0, x, y, w)] in output seconds, t0 the clip's own second at s; the clip is gfx.PIP_SRC. Drawn under the look.
PIPD = od + '/pip'
if D.get('pip') and not os.path.exists(PIPD + '/00001.png'):
    os.makedirs(PIPD, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', gfx.PIP_SRC, '-vf', f'fps={FPS},scale={D["pip"][0]["w"]}:-2:flags=lanczos',
                    PIPD + '/%05d.png'], check=True)
NPIP = len(glob.glob(PIPD + '/*.png'))
from PIL import ImageDraw as _ID

def pip(im, n):
    t = n / FPS
    for P in D.get('pip', []):
        if not (P['s'] <= t < P['e']): continue
        k = min(NPIP, max(1, int(round((P['t0'] + t - P['s']) * FPS)) + 1))
        fr = Image.open(f'{PIPD}/{k:05d}.png').convert('RGB')
        b = 8; w_, h_ = fr.size
        card = Image.new('RGB', (w_ + 2 * b, h_ + 2 * b), (17, 17, 17)); card.paste(fr, (b, b))
        m = Image.new('L', card.size, 0); _ID.Draw(m).rounded_rectangle((0, 0, card.size[0] - 1, card.size[1] - 1), 18, fill=255)
        pop = min(1.0, (t - P['s']) / 0.16); s_ = 0.85 + 0.15 * (1 - (1 - pop) ** 3)
        if s_ < 0.999:
            card = card.resize((int(card.size[0] * s_), int(card.size[1] * s_)), Image.BICUBIC); m = m.resize(card.size, Image.BICUBIC)
        x = int(P['x'] + (w_ + 2 * b) * (1 - s_) / 2); y = int(P['y'] + (h_ + 2 * b) * (1 - s_) / 2)
        sh = Image.new('RGB', card.size, (17, 17, 17)); im.paste(sh, (x + 12, y + 12), m); im.paste(card, (x, y), m)
    return im

# A split screen (the payoff video under someone watching it live): D['split'] = [dict(s, e, t0)] in output seconds, t0 the
# clip's own second at s. The top half is the engine frame (frame that piece so the person sits in rows 0 to 960, e.g. focus
# y = (top + 960 / 2 / z) / 1920 with z on a 1080x1920 source), the bottom half is gfx.PIP_SRC cut by gfx.SPLIT_VF, with a seam
# and gfx.SPLIT_LABEL (text) in gfx.LABEL_FONT (a .ttf). The clip's own sound goes under the voice, about 9 dB down (see the mix).
SBD = od + '/split'
if D.get('split') and not os.path.exists(SBD + '/00001.jpg'):
    os.makedirs(SBD, exist_ok=True)
    vf = getattr(gfx, 'SPLIT_VF', 'crop=iw:iw*8/9:0:(ih-iw*8/9)*0.4,scale=1080:960:flags=lanczos,unsharp=5:5:0.45')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', gfx.PIP_SRC, '-vf', f'fps={FPS},{vf}', '-q:v', '2', SBD + '/%05d.jpg'], check=True)
NSB = len(glob.glob(SBD + '/*.jpg'))

def split(im, n):
    t = n / FPS
    for P in D.get('split', []):
        if not (P['s'] <= t < P['e']): continue
        k = min(NSB, max(1, int(round((P['t0'] + t - P['s']) * FPS)) + 1))
        im.paste(Image.open(f'{SBD}/{k:05d}.jpg').convert('RGB'), (0, 960))
        d = _ID.Draw(im); d.rectangle((0, 953, 1080, 966), fill=(17, 17, 17))
        if getattr(gfx, 'SPLIT_LABEL', None):
            from PIL import ImageFont
            f = ImageFont.truetype(gfx.LABEL_FONT, 46); tw = int(d.textlength(gfx.SPLIT_LABEL, font=f)); x, y, h = 36, 990, 74
            d.rounded_rectangle((x + 7, y + 7, x + tw + 55, y + h + 7), 14, fill=(17, 17, 17))
            d.rounded_rectangle((x, y, x + tw + 48, y + h), 14, fill=(255, 210, 10), outline=(17, 17, 17), width=5)
            d.text((x + 24, y + 9), gfx.SPLIT_LABEL, font=f, fill=(17, 17, 17))
    return im

def eng_frames(ns, q=90):
    for n in ns: split(pip(Image.fromarray(pic.frame(n, clean=True)), n), n).save(f'{C}/frames/{n + 1:05d}.jpg', quality=q)

def node(ns, out):
    subprocess.run(['node', 'render.js', ','.join(map(str, ns)), out, '4'], cwd=C, check=True, capture_output=True)

if mode == 'stills':
    ts = [float(x) for x in sys.argv[5].split(',')]
    ns = sorted(set(min(N - 1, int(round(t * FPS))) for t in ts))
    eng_frames(ns); node(ns, 'st')
    ims = [Image.open(f'{C}/st/{n:05d}.jpg').resize((270, 480)) for n in ns]
    cols = 8; rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (270 * cols, 480 * rows))
    from PIL import ImageDraw
    for k, (n, im) in enumerate(zip(ns, ims)):
        ImageDraw.Draw(im).text((6, 6), f'{n / FPS:.2f}', fill=(255, 255, 0)); sh.paste(im, ((k % cols) * 270, (k // cols) * 480))
    sh.save(f'{od}/stills_{hook}.jpg', quality=86); print('stills', f'{od}/stills_{hook}.jpg'); pic.close(); sys.exit()

if mode in ('all', 'audio'):
    wav = od + '/voice.wav'; eng.build_audio(plan, wav)
    if D.get('split'):          # the split screen clip's own sound under the voice, about 9 dB down, faded in and out
        import numpy as np, soundfile as sf
        v, vsr = sf.read(wav, dtype='float32'); mono = v.ndim == 1
        S = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', gfx.PIP_SRC, '-vn', '-ac', '1', '-ar', str(vsr), '-f', 'f32le', '-'],
                                         capture_output=True, check=True).stdout, np.float32)
        def loud(x):            # level of the louder half of 50 ms blocks
            nb = len(x) // 2400; e = np.sort((x[:nb * 2400].reshape(nb, 2400) ** 2).mean(1))[nb // 2:]
            return 10 * np.log10(e.mean() + 1e-12)
        for P in D['split']:
            a = int(P['s'] * vsr); s0 = int(P['t0'] * vsr); seg = S[s0:s0 + int((P['e'] - P['s']) * vsr)].copy(); L = len(seg)
            if L < 4800: continue
            g = min(4.0, 10 ** ((loud(v[a:a + L] if mono else v[a:a + L, 0]) - 9.0 - loud(seg)) / 20))
            fd = int(0.04 * vsr); r = np.ones(L, np.float32); r[:fd] = np.linspace(0, 1, fd); r[-fd:] = np.linspace(1, 0, fd)
            if mono: v[a:a + L] += seg * r * g
            else: v[a:a + L] += (seg * r * g)[:, None]
        sf.write(wav, v, vsr, subtype='FLOAT')
    subprocess.run(['python3', f'{REPO}/counter_reel/snd_cues.py', C + '/data.json', od + '/music.wav', od + '/sfx.wav'], check=True, capture_output=True)
    # effects about 8 dB under the voice, then the whole to -14 LUFS with a limiter
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-i', od + '/sfx.wav', '-filter_complex',
                    '[0]aresample=48000,pan=stereo|c0=c0|c1=c0[v];[1]aresample=48000,volume=-8dB[s];[v][s]amix=inputs=2:normalize=0:duration=first,'
                    'loudnorm=I=-14:TP=-1.5:LRA=11:linear=true', '-ar', '48000', od + '/mix.wav'], check=True)
    print('mix', subprocess.run(['ffmpeg', '-hide_banner', '-i', od + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                               capture_output=True, text=True).stderr.strip().splitlines()[-8:], flush=True)
    if mode == 'audio': pic.close(); sys.exit()

CH = 240; chunks = []; t0 = time.time()
for k, a in enumerate(range(0, N, CH)):
    b = min(N, a + CH); ns = list(range(a, b))
    eng_frames(ns); node(ns, 'out')
    cp = f'{od}/chunk_{k:03d}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-start_number', str(a), '-i', f'{C}/out/%05d.jpg', '-frames:v', str(b - a),
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-g', '60', cp], check=True)
    for n in ns:
        for f in (f'{C}/frames/{n + 1:05d}.jpg', f'{C}/out/{n:05d}.jpg'):
            if os.path.exists(f): os.remove(f)
    chunks.append(cp); print(f'  chunk {k} frames {a}-{b} {time.time() - t0:.0f}s', flush=True)
pic.close()
# absolute paths: ffmpeg reads the paths in a concat list relative to the list's folder, so relative ones failed
with open(od + '/chunks.txt', 'w') as fh: fh.writelines(f"file '{os.path.abspath(c)}'\n" for c in chunks)
# joined and given its sound in one pass (no joined copy on disk: the disk is short)
out = f'{od}/{spec["name"]}_{hook}.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', od + '/chunks.txt', '-i', od + '/mix.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-map_metadata', '-1', '-movflags', '+faststart', out], check=True)
for c in chunks: os.remove(c)
print('done', out, f'{time.time() - t0:.0f}s', flush=True)
