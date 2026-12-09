# run.py : python3 -I run.py <spec> <mode> <fmt> <hook> [args]
#   plan | audio | stills [t ...] | render [out name]     fmt: sq v w     hook: a key of the spec's hooks
import sys, os, importlib
E = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, E)
import eng, al
name, mode, fmt, hook = sys.argv[1:5]; rest = sys.argv[5:]
spec = importlib.import_module(name).SPEC
OUT = eng.C + '/out'; os.makedirs(OUT + '/st', exist_ok=True)
plan = eng.make_plan(spec, hook, log=print)
tag = f"{spec['name']}_{hook}_{fmt}"
wav = f'{OUT}/{spec["name"]}_{hook}.wav'
if mode == 'plan':
    for p in plan['pieces']:
        print(' ', p['id'], ' '.join(f"{(tk['disp'] or '{'+' '.join(tk['sp']).lower()+'}')}@{tk['os']:.2f}" for tk in p['toks']))
elif mode == 'audio':
    eng.build_audio(plan, wav)
elif mode == 'stills':
    pic = eng.Picture(plan, fmt)
    for i, p in enumerate(plan['pieces']):
        fp, fh, nf = pic.paths[i]; print(f"  face {p['id']}: {nf} hits, height {fh:.0f}px, at start {fp(p['a'])}")
    if rest and rest[0] != 'auto': ts = [float(x) for x in rest]
    else:
        ts = [0.4, 2.0]
        for p in plan['pieces']: ts += [p['o0'] + 0.5, (p['o0'] + p['o1']) / 2, p['o1'] - 0.2]
        for b in plan['broll'] + plan['gfx']: ts += [b['o0'] + 0.15, (b['o0'] + b['o1']) / 2, b['o1'] - 0.1]
        ts += [plan['end_t0'] + 0.25, plan['total'] - 0.3]
        ts = sorted(set(round(t, 2) for t in ts if 0 <= t < plan['total']))
    o = eng.sheet(pic, ts, f'{OUT}/st/{tag}.jpg', cols=6 if fmt != 'w' else 4, tw=300 if fmt != 'w' else 480)
    print('sheet', o, len(ts))
elif mode == 'frame':
    from PIL import Image
    pic = eng.Picture(plan, fmt)
    for t in rest:
        fr = pic.frame(int(round(float(t) * eng.FPS))); p = f'{OUT}/st/{tag}_{float(t):06.2f}.jpg'
        Image.fromarray(fr).save(p, quality=92); print(p)
    pic.close()
elif mode == 'render':
    eng.build_audio(plan, wav)
    pic = eng.Picture(plan, fmt)
    out = f'{OUT}/{rest[0] if rest else tag}.mp4'
    eng.encode(pic, out, wav)
