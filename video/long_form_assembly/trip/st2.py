# st2.py out.jpg id:frac[:key=value,...] ... : stills of chosen pieces at chosen moments, with trial options, side by side
import sys, json, os, cv2, numpy as np
sys.path.insert(0, os.getcwd())                  # la.py is the engine mk_engine.py wrote in the project folder
import la
la.TL = la.Timeline()
la.TR = json.load(open(la.B + '/tracks.json')) if os.path.exists(la.B + '/tracks.json') else {}
ims = []
for k, a in enumerate(sys.argv[2:]):
    parts = a.split(':')
    pid, frac = parts[0], float(parts[1])
    p = [q for q in la.TL.P if q['id'] == pid][0]
    if len(parts) > 2:
        o = dict(p.get('opts') or {})
        for kv in parts[2].split(','):
            key, v = kv.split('=')
            o[key] = json.loads(v)
        p['opts'] = o
        la.TR.pop(pid, None)
        if 'fy' in o:
            la.TR[pid] = [float(o['fy'])] * p['n']
    path = f"{la.B}/st/x{k}.jpg"
    la.still(p['i'], path, frac)
    im = cv2.resize(cv2.imread(path), (960, 540), interpolation=cv2.INTER_AREA)
    cv2.putText(im, a, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
    cv2.putText(im, a, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    ims.append(im)
while len(ims) % 2:
    ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(ims[i:i + 2]) for i in range(0, len(ims), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 84])
