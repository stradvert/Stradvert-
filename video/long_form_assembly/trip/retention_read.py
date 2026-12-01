# retention_read.py curve.txt cutlist.json [views] : read a platform's audience retention curve against the cut it belongs to.
#
# curve.txt    one point a line, "m:ss percent" (the points the retention graph gives when you hover along it)
# cutlist.json the pieces of the cut in order: a list of {id, n (frames), kind, text or cap}, or a file that holds that list under "edl"
# views        optional. With it every percentage is also shown as a number of people, because late in a small video
#              one point of the curve is one or two viewers and a bump there means nothing
#
# For every stretch between two points it prints what share of the people still watching left, how fast, and what was on screen.
# Then the stretches that cost the most, and where the curve stops falling. Read the first minute first: it has the most people in it.
import json, sys

FPS = 30
sec = lambda s: int(s.split(':')[0]) * 60 + float(s.split(':')[1])
mmss = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"
pts = [(sec(a), float(b)) for a, b in (l.split()[:2] for l in open(sys.argv[1]) if l.strip() and not l.startswith('#'))]
cut = json.load(open(sys.argv[2]))
cut = cut['edl'] if isinstance(cut, dict) else cut
views = float(sys.argv[3]) if len(sys.argv) > 3 else None
t, pieces = 0.0, []
for p in cut:
    d = p['n'] / FPS
    pieces.append((t, t + d, p['id'], p.get('kind', ''), (p.get('cap') or p.get('text') or '').strip()))
    t += d
print(f"cut {mmss(t)} ({len(pieces)} pieces), curve {len(pts)} points from {mmss(pts[0][0])} to {mmss(pts[-1][0])}" + (f", {views:.0f} views" if views else ''))


def on_screen(a, b):
    """what played between a and b: the pieces, with speech from the picture marked apart from narration"""
    out, last = [], None
    for s, e, i, k, txt in pieces:
        if e <= a or s >= b:
            continue
        base = i.split('.')[0]
        if base == last:
            continue
        last = base
        tag = {'sync': 'said on camera', 'vo': 'narration', 'title': 'title card', 'nat': 'pictures', 'freeze': 'held frame'}.get(k, k)
        out.append(f"{base} ({tag}{': ' + txt[:48] if txt else ''})")
    return out


rows = []
for (a, pa), (b, pb) in zip(pts, pts[1:]):
    lost = pa - pb
    rows.append(dict(a=a, b=b, pa=pa, pb=pb, lost=lost, rate=lost / (b - a), share=lost / pa if pa else 0, what=on_screen(a, b)))
print(f"\n{'from':>5} {'to':>5}  {'watching':>11}  {'left':>5}  {'of those there':>14}  {'a second':>8}  on screen")
for r in rows:
    n = f" ({r['pb'] * views / 100:.0f})" if views else ''
    print(f"{mmss(r['a']):>5} {mmss(r['b']):>5}  {r['pa']:4.0f} to {r['pb']:3.0f}%{n}  {r['lost']:5.1f}  {r['share'] * 100:13.0f}%  {r['rate']:8.2f}  " + '; '.join(r['what'][:3])
          + (f" (+{len(r['what']) - 3} more)" if len(r['what']) > 3 else ''))
print('\nthe stretches that cost the most (share of the people still there, a second):')
for r in sorted(rows, key=lambda r: -r['share'] / (r['b'] - r['a']))[:5]:
    print(f"  {mmss(r['a'])} to {mmss(r['b'])}: {r['share'] * 100:.0f}% of those watching left in {r['b'] - r['a']:.0f} s  |  " + '; '.join(r['what'][:3]))
flat = None
for k, r in enumerate(rows):
    if all(abs(q['lost']) <= 1.0 for q in rows[k:k + 3]) and len(rows[k:k + 3]) == 3:
        flat = r
        break
if flat:
    print(f"\nthe curve first holds (three stretches within a point) from {mmss(flat['a'])} at {flat['pa']:.0f}%"
          + (f", about {flat['pa'] * views / 100:.0f} people" if views else '') + ': ' + '; '.join(flat['what'][:3]))
    kinds = {}
    for s, e, i, k, txt in pieces:
        if e > flat['a']:
            break
        kinds[k] = kinds.get(k, 0) + (e - s)
    tot = sum(kinds.values()) or 1
    print('before that point the cut was ' + ', '.join(f"{v / tot * 100:.0f}% {k}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])))
first = next((s for s, e, i, k, txt in pieces if k == 'sync'), None)
if first is not None:
    print(f"first piece said on camera starts at {mmss(first)}")
if views:
    small = next((mmss(a) for a, p in pts if p * views / 100 < 15), None)
    if small:
        print(f"from {small} each point of the curve is under 15 people: read nothing into bumps after it")
