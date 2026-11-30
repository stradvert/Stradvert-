# show.py <key> [...] : print a transcript in lines of about 15 seconds with timecodes
import sys, json
for k in sys.argv[1:]:
    d = json.load(open(f'tr/{k}.json'))
    info = json.load(open(f'info/{k}.json'))
    print(f"==== {k}  {info['dur']:.0f}s {info['w']}x{info['h']} made {(info.get('made') or '?')[:16]}")
    line, t0 = [], None
    for s in d:
        if t0 is None: t0 = s['s']
        line.append(s['t'])
        if s['e'] - t0 > 14:
            print(f"{int(t0 // 60)}:{t0 % 60:04.1f}  " + ' '.join(line)); line, t0 = [], None
    if line: print(f"{int(t0 // 60)}:{t0 % 60:04.1f}  " + ' '.join(line))
