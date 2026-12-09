"""idx.py <stem.jsonl> [turns.json] [key ...] : the transcript as lines with times (and HOST or GUEST where turns.json exists),
then every place a key word is said, with the lines around it. Pass the words of the job's stock question as keys."""
import sys, json, os
segs = [json.loads(l) for l in open(sys.argv[1])]
rest = sys.argv[2:]
turns = None
if rest and rest[0].endswith('.json'):
    turns = json.load(open(rest[0])); rest = rest[1:]
keys = [k.lower() for k in rest] or ['can i', 'would you', 'post']


def mmss(t): return f'{int(t // 60):02d}:{t % 60:05.2f}'


if turns:
    print('== turns (H him, G a stranger; rough on fast back and forth)')
    for t in turns:
        print(f"{t['s']:8.2f} {mmss(t['s'])} {t['who']} {t.get('conf', 0):.2f}  {t['t']}")
else:
    print('== segments')
    for s in segs:
        print(f"{s['s']:8.2f} {mmss(s['s'])}  {s['t']}")
print('\n== key words')
for i, s in enumerate(segs):
    low = s['t'].lower()
    if any(k in low for k in keys):
        print(f"--- {s['s']:.1f} ({mmss(s['s'])})")
        for q in segs[max(0, i - 1):i + 4]:
            print(f"   {q['s']:8.2f}  {q['t']}")
