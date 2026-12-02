# srcmap.py [clip ...] : which seconds of each clip the cut uses, pieces that run past the end of their clip, and pieces that show the same footage twice.
import json, sys
sl = json.load(open('slots.json'))
e = json.load(open('edl.json'))
def slot(t):
    for s in sl:
        if s['start'] - 0.5 <= t < s['start'] + s['dur'] + 1.5:
            return s
U = {}
for p in e:
    if p['src'] in ('V', 'W') and p.get('f0') is not None and p['kind'] != 'title':
        t = p['f0'] / 30.0
        s = slot(t)
        if not s:
            continue
        sp = (p.get('opts') or {}).get('speed', 1) or 1
        a, b = t - s['start'], t - s['start'] + p['n'] / 30.0 * sp
        U.setdefault(s['name'], []).append((round(a, 2), round(b, 2), p['id']))
        if b > s['dur'] + 0.05:
            print('PAST THE END', p['id'], s['name'], 'needs to', round(b, 2), 'clip is', round(s['dur'], 2))
for n in sys.argv[1:]:
    d = [s['dur'] for s in sl if s['name'] == n][0]
    print(n, 'dur', round(d, 1), ':', ' '.join(f'{a}-{b}:{i}' for a, b, i in sorted(U.get(n, []))))
