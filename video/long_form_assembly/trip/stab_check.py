# stab_check.py id [...] : render a steadied shot's picture (no overlays) with its offsets and measure what shake is left. Writes a side by side clip.
import sys, json, os, subprocess, cv2, numpy as np
import la
la.TL = la.Timeline()
TR = json.load(open(la.B + '/tracks.json'))
SB = json.load(open(la.B + '/stab.json'))
os.makedirs(la.B + '/chk', exist_ok=True)
for pid in sys.argv[1:]:
    p = [q for q in la.TL.P if q['id'] == pid][0]
    res = {}
    vids = {}
    for name, sb in (('raw', {}), ('stab', SB)):
        la.SB = sb
        pr, size = la.reader(p)
        nb = size[0] * size[1] * 3
        gs, frs, last = [], [], None
        for k in range(p['n']):
            buf = pr.stdout.read(nb)
            raw = last if len(buf) < nb else np.frombuffer(buf, dtype=np.uint8).reshape(size[1], size[0], 3)
            last = raw
            fr = la.picture(dict(p, opts=dict(p.get('opts') or {}, raw=True)), k, raw, TR, la.TL)
            frs.append(cv2.resize(fr, (640, 360), interpolation=cv2.INTER_AREA))
            gs.append(cv2.cvtColor(cv2.resize(fr, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32))
        pr.wait()
        c = la.stab_path(gs)
        v = np.diff(c, axis=0)
        res[name] = (float(np.sqrt(((v - v.mean(axis=0)) ** 2).sum(axis=1).mean())), float(np.hypot(*v.mean(axis=0))), float(np.percentile(np.hypot(v[:, 0], v[:, 1]), 90)))
        vids[name] = frs
    out = f"{la.B}/chk/stab_{pid.replace('.', '_')}.mp4"
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1280x360', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for a, b in zip(vids['raw'], vids['stab']):
        enc.stdin.write(np.hstack([a, b]).tobytes())
    enc.stdin.close(); enc.wait()
    m = SB.get(pid, {}).get('mode')
    print(f"{pid:10s} {str(m):6s} shake {res['raw'][0]:5.2f} -> {res['stab'][0]:5.2f}   speed {res['raw'][1]:5.2f} -> {res['stab'][1]:5.2f}   p90 {res['raw'][2]:5.1f} -> {res['stab'][2]:5.1f}", flush=True)
