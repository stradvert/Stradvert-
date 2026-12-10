# to_counter.py : python3 -I to_counter.py <spec> <hook> <outdir> [jpeg quality]
# Gives a cut made in this engine his fixed street interview look (the comp in video/counter_reel/comp.html,
# see .claude/skills/street-interview-edit). Writes:
#   <outdir>/frames/00001.jpg ...  the engine's clean frames: framed, graded, no captions, panels or stamps
#   <outdir>/data.json             nf and total, one shot per piece (zoom 1: the framing is already in the frames),
#                                  caption words and times from the engine's own phrases, capEnd per phrase, the
#                                  engine's 'no' stamps as X times and places, and empty pills and stickers to fill.
# A piece with nocap gets no caption (a clip with its own captions burned in). The sound is the engine's own mix
# (run.py <spec> audio <hook>), with the look's effects added from data.json cues by counter_reel/snd_cues.py.
import sys, os, json, importlib, time
E = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, E)
import eng
from PIL import Image

name, hook, outdir = sys.argv[1:4]
q = int(sys.argv[4]) if len(sys.argv) > 4 else 94
spec = importlib.import_module(name).SPEC
plan = eng.make_plan(spec, hook, log=lambda *a: None)
N = int(round(plan['total'] * eng.FPS))
pic = eng.Picture(plan)
pcs = plan['pieces']

shots, caps, cap_end, who = [], [], [], []
prev = 0.0
for i, p in enumerate(pcs):
    shots.append(dict(k=p['id'], t0=round(prev, 3), t1=round(p['pic_end'], 3), f0=1, z0=1.0, z1=1.0,
                      fx=0.5, fy=0.5, sx=0.5, sy=0.5, freeze=False, pop=False, grey=False, bright=False))
    prev = p['pic_end']
    if p.get('nocap'):
        continue
    phs, _ = pic.caps[i]
    for ph in phs:
        caps.append([[tk['disp'], round(tk['os'], 3)] for tk in ph['toks']])
        cap_end.append(round(ph['t1'], 3)); who.append(str(p.get('who', 'r')).upper())

nos = [s for s in plan['stamps'] if s['kind'] == 'no']
D = dict(nf=N, total=N, shots=shots, caps=caps, capEnd=cap_end, who=who,
         xs=[round(s['t'], 3) for s in nos], xPos=[list(s['at']) if s.get('at') else [540, 1020] for s in nos],
         noTiles=True, xScale=0.8, xHold=0.30, q=[], check=9999, checkEnd=9999, fz=None, zeroText='', winText='',
         stripOn=None, pills=[], stickers=[], whips=[], snd={}, link='', badge=None, card=None, cues=[])
os.makedirs(outdir + '/frames', exist_ok=True)
json.dump(D, open(outdir + '/data.json', 'w'), indent=1, ensure_ascii=False)
print(f'data.json: {N} frames, {len(shots)} shots, {len(caps)} caption phrases, {len(nos)} X')

t0 = time.time()
for n in range(N):
    fr = pic.frame(n, clean=True)
    Image.fromarray(fr).save(f'{outdir}/frames/{n + 1:05d}.jpg', quality=q)
    if n % 150 == 0:
        print(f'  frame {n}/{N}  {time.time() - t0:.0f}s', flush=True)
pic.close()
print(f'wrote {N} frames in {time.time() - t0:.0f}s')
