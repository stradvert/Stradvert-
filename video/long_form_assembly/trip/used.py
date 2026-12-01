# used.py <transcripts folder> <clip key>[,<clip key>...] [from] [to] : run in the project folder. A clip's transcript, one segment a line,
# with '*' where the current cut (edl.json) already uses it. For the round where he says there are funny moments you missed: read what
# is NOT starred. Transcripts are the JSON files many_clips writes (a list of segments with 's', 'e', 't').
import json, sys, os
B = os.getcwd()
P = json.load(open(B + '/edl.json'))
SL = json.load(open(B + '/slots.json'))
used = {}
for p in P:
    if p['kind'] == 'sync' or (p['kind'] == 'vo' and p.get('snd')):
        a, b = (p['tin'], p['tout']) if p['kind'] == 'sync' else p['snd']
        for s in SL:
            if s['start'] <= a < s['start'] + s['dur']:
                used.setdefault(s['key'], []).append((a - s['start'], b - s['start']))
a0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0
b0 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
for key in sys.argv[2].split(','):
    print(f"== {key}: {round(sum(b - a for a, b in used.get(key, [])))} s of it is in the cut")
    for s in json.load(open(f'{sys.argv[1]}/{key}.json')):
        if a0 <= s['s'] < b0:
            u = any(a < s['e'] and s['s'] < b for a, b in used.get(key, []))
            print(f"{'*' if u else ' '}{int(s['s'] // 60)}:{s['s'] % 60:04.1f} {s['t']}")
