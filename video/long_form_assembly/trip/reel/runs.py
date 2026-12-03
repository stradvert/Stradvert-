# runs.py : the stretches of sound in a piece of a clip (start, end, peak level) with the aligned words, to place cuts, lifts and bleeps.
#   python3 runs.py clip a b [clip a b ...]
import os, sys, json
import numpy as np
B = os.getcwd()                    # run from the long form's build folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}
AW = json.load(open(B + '/align_words.json'))
raw = np.memmap(B + '/an/master48_dn.wav', dtype=np.int16, mode='r', offset=44)
args = sys.argv[1:]
for q in range(0, len(args), 3):
    name, a, b = args[q], float(args[q + 1]), float(args[q + 2])
    st = SL[name]['start']
    step = 0.02
    n = int((b - a) / step)
    db = []
    for i in range(n):
        i0 = int((st + a + i * step) * 48000)
        x = raw[i0:i0 + 960].astype(np.float32)
        db.append(20 * np.log10(np.sqrt((x ** 2).mean()) + 1) - 90.3)
    db = np.array(db)
    on = db > -44
    runs, i = [], 0
    while i < n:
        if on[i]:
            j = i
            while j < n and (on[j] or (j + 4 < n and on[j:j + 5].any())):
                j += 1
            if j - i >= 3:
                runs.append((a + i * step, a + j * step, db[i:j].max(), np.sqrt(np.mean((10 ** (db[i:j] / 20)) ** 2))))
            i = j
        else:
            i += 1
    print(f'== {name} {a}-{b}')
    for s, e, pk, rms in runs:
        ws = ' '.join(w['w'] for w in AW if st + s - 0.12 <= (w['s'] + min(w['e'], w['s'] + 0.3)) / 2 < st + e + 0.12)
        print(f'   {s:7.2f}-{e:7.2f}  peak {pk:6.1f}  rms {20 * np.log10(rms + 1e-9):6.1f}   {ws}')
