# words.py clip a b [clip a b ...] : the words said in a stretch of a clip, with times inside the clip
import sys, json, os
B = os.getcwd()
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}
D = json.load(open(B + '/tr.json'))
W = []
for s in D:
    W += s['words'] if isinstance(s, dict) and 'words' in s else (s['w'] if isinstance(s, dict) else [s])
a = sys.argv[1:]
for i in range(0, len(a), 3):
    name, t0, t1 = a[i], float(a[i + 1]), float(a[i + 2])
    st = SL[name]['start']
    print(f'== {name} {t0} to {t1}')
    print('   ' + ' '.join(f"{w[0] if not isinstance(w, dict) else w['w']}@{(w[1] if not isinstance(w, dict) else w['s']) - st:.2f}" for w in W
                           if st + t0 <= (w[1] if not isinstance(w, dict) else w['s']) <= st + t1))
