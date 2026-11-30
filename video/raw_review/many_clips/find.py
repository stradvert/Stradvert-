# find.py <key> "<phrase>" [...] : where a phrase is said in one transcript, from the word times (first and last word)
import sys, json, re
k = sys.argv[1]
W = [w for s in json.load(open(f'tr/{k}.json')) for w in s['w']]
norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
T = [norm(w[0]) for w in W]
for ph in sys.argv[2:]:
    q = [norm(x) for x in ph.split() if norm(x)]
    hits = [i for i in range(len(T) - len(q) + 1) if T[i:i + len(q)] == q]
    out = ', '.join(f"{int(W[i][1] // 60)}:{W[i][1] % 60:05.2f} to {int(W[i + len(q) - 1][2] // 60)}:{W[i + len(q) - 1][2] % 60:05.2f}" for i in hits) or 'NOT FOUND'
    print(f'{k.split("__")[1][:22]:22s} "{ph}": {out}')
