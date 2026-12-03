# env.py : the level of the timeline sound in 50 ms steps around a stretch of a clip, with the aligned words, to place cuts and bleeps.
#   python3 env.py clip a b [step]
import os, sys, json
import numpy as np
B = os.getcwd()                    # run from the long form's build folder
SL = {s['name']: s for s in json.load(open(B + '/slots.json'))}
AW = json.load(open(B + '/align_words.json'))
raw = np.memmap(B + '/an/master48_dn.wav', dtype=np.int16, mode='r', offset=44)
name, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
step = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05
st = SL[name]['start']
t = a
ws = [(w['w'], w['s'] - st, w['e'] - st) for w in AW if st + a - 0.5 <= w['s'] < st + b + 0.5]
line = []
while t < b:
    i0, i1 = int((st + t) * 48000), int((st + t + step) * 48000)
    x = raw[i0:i1].astype(np.float32)
    db = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1) - 20 * np.log10(32768)
    mark = ' '.join(w for w, s, e in ws if t <= s < t + step)
    line.append(f"{t:7.2f} {db:6.1f} {'#' * max(0, int((db + 60) / 2))} {mark}")
    t += step
print('\n'.join(line))
