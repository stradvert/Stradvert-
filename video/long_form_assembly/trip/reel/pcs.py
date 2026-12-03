# pcs.py : for pieces of the long form's cut list, the clip, the clip seconds and each caption word's clip time (to reuse them in a reel).
#   python3 pcs.py ID [ID ...]      (run in the build folder)
import os, json, sys
B = os.getcwd()                    # run from the long form's build folder
SL = json.load(open(B + '/slots.json'))
P = json.load(open(B + '/edl.json'))
C = json.load(open(B + '/caps.json'))
at = 0
pos = {}
for p in P:
    pos.setdefault(p.get('base', p['id']), []).append((at / 30, p))
    pos.setdefault(p['id'], []).append((at / 30, p))
    at += p['n']
def loc(t):
    for s in SL:
        if s['start'] - 0.01 <= t < s['start'] + s['dur'] + 2:
            return s['name'], t - s['start']
    return None, t
for pid in sys.argv[1:]:
    seen = set()
    for a, p in pos.get(pid, []):
        if id(p) in seen:
            continue
        seen.add(id(p))
        c, lt = loc(p['f0'] / 30)
        sp = (p.get('opts') or {}).get('speed', 1.0)
        print(f"{p['id']:10s} out {a:7.2f}-{a + p['n'] / 30:7.2f}  {c} {lt:7.2f}-{lt + p['n'] / 30 * sp:7.2f}  kind {p.get('kind')} hit {p.get('hit')} bleep {p.get('bleept') or p.get('bleep')}")
        for g in C:
            if g.get('base') in (p['id'], p.get('base')) and a - 0.2 <= g['s'] < a + p['n'] / 30:
                print('      ', ' '.join(f"{w[0]}@{w[1] - a + lt:.2f}" for w in g['words']))
