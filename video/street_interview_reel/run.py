# run.py : python3 -I run.py <spec> <mode> <hook> [args]
#   plan | audio | stills [t ...] | frame t [t ...] | first | render [out name]
import sys, os, importlib
E = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, E)
import eng, al
name, mode, hook = sys.argv[1:4]; rest = sys.argv[4:]
spec = importlib.import_module(name).SPEC
OUT = eng.C + '/out'; os.makedirs(OUT + '/st', exist_ok=True)
plan = eng.make_plan(spec, hook, log=print)
tag = f"{spec['name']}_{hook}"
wav = f'{OUT}/{tag}.wav'
if mode == 'plan':
    for p in plan['pieces']:
        print(' ', p['id'], ' '.join(f"{(tk['disp'] or '{'+' '.join(tk['sp']).lower()+'}')}@{tk['os']:.2f}" for tk in p['toks']))
elif mode == 'audio':
    eng.build_audio(plan, wav)
elif mode == 'stills':
    pic = eng.Picture(plan)
    if rest and rest[0] != 'auto': ts = [float(x) for x in rest]
    else:
        ts = [0.0, 0.4]
        for p in plan['pieces']: ts += [p['o0'] + 0.03, p['o0'] + 0.5, (p['o0'] + p['o1']) / 2, p['pic_end'] - 0.08]
        for b in plan['broll'] + plan['gfx']: ts += [b['o0'] + 0.15, (b['o0'] + b['o1']) / 2, b['o1'] - 0.1]
        for s in plan['stamps']: ts += [s['t'] + 0.07, s['t'] + 0.4]
        ts += [plan['end_t0'] - 0.05, plan['total'] - 0.1]
        ts = sorted(set(round(t, 2) for t in ts if 0 <= t < plan['total']))
    o = eng.sheet(pic, ts, f'{OUT}/st/{tag}.jpg', cols=8, tw=270)
    print('sheet', o, len(ts))
elif mode in ('frame', 'first'):
    from PIL import Image
    pic = eng.Picture(plan)
    for t in (rest if mode == 'frame' else ['0']):
        fr = pic.frame(int(round(float(t) * eng.FPS))); p = f'{OUT}/st/{tag}_{float(t):06.2f}.jpg'
        Image.fromarray(fr).save(p, quality=92); print(p)
    pic.close()
elif mode == 'render':
    eng.build_audio(plan, wav)
    pic = eng.Picture(plan)
    out = f'{OUT}/{rest[0] if rest else tag}.mp4'
    eng.encode(pic, out, wav)
