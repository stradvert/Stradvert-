# scan.py : every shot of a cut as source frames at half size (first, last, and the middle of a long one), to read the
# street behind him: a sign with a web address, a brand on a shop front, a number plate. A vertical raw runs full frame in a
# reel, so the top and bottom of the picture were never seen in the wide video.
#   VARIANT=A python3 scan.py [--all]      (run from the long form's build folder; shots already scanned for another cut are skipped)
import sys, os, json
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cv2
import trip_reel as E

seen_path = E.HERE + '/scan_seen.json'
seen = {} if ('--all' in ARGS or not os.path.exists(seen_path)) else json.load(open(seen_path))
tiles, nb = [], E.W * E.H * 3
for p in E.P:
    if p['kind'] == 'card':
        continue
    if p.get('subs'):
        shots = [(s_['clip'], s_['t'], s_['m'], s_.get('mos'), s_.get('crop')) for s_ in p['subs']]
    else:
        shots = [(p['clip'], p['t0'], 1 if p['kind'] == 'freeze' else p['n'], p.get('mos'), p.get('crop'))]
    for clip, t0, m, keys, crop in shots:
        key = f'{clip}:{t0:.2f}:{crop}'
        if seen.get(key, 0) >= m:
            continue
        seen[key] = m
        want = {0, m - 1} | ({m // 2} if m > 45 else set())
        pr = E.reader(clip, t0, m)
        for k in range(m):
            buf = pr.stdout.read(nb)
            if len(buf) < nb:
                break
            if k in want:
                raw = np.frombuffer(buf, dtype=np.uint8).reshape(E.H, E.W, 3).copy()
                if keys:
                    E.apply_mos(raw, keys, t0 + k / E.FPS)
                if crop:
                    raw = E.view(raw, 1.0, crop)
                im = cv2.resize(raw, (540, 960), interpolation=cv2.INTER_AREA)
                tag = f"{E.VARIANT}{p['i']} {clip} {t0 + k / E.FPS:.2f}"
                cv2.putText(im, tag, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
                cv2.putText(im, tag, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                tiles.append(im)
        pr.stdout.close()
        pr.wait()
json.dump(seen, open(seen_path, 'w'))
os.makedirs(E.R, exist_ok=True)
per = 8
for i in range(0, len(tiles), per):
    t = tiles[i:i + per] + [np.zeros_like(tiles[0])] * (per - len(tiles[i:i + per]))
    cv2.imwrite(f'{E.R}/scan{i // per}.jpg', np.vstack([np.hstack(t[:4]), np.hstack(t[4:])]), [cv2.IMWRITE_JPEG_QUALITY, 90])
print(E.VARIANT, 'scan tiles', len(tiles), 'sheets', (len(tiles) + per - 1) // per)
