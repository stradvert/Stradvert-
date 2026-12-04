# cuts.py : the frames either side of every cut that falls inside or at the end of a line, taken from the finished reel: a recorded
# line over several pictures, or several pictures under one stretch of sound. A phrase of big type that is still up on the new
# shot, or one that starts on the old shot, shows here. It does not show on a sheet at two frames a second.
#   VARIANT=H python3 cuts.py out.jpg [frames before] [frames after]      (run from the build folder, after a render)
# Each row is one cut. The first frame of the new shot has a yellow bar on top. Read each row: the old phrase should be gone
# before the bar, and the new one should start on it or just after.
import sys, os, subprocess
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import trip_reel as E
BEFORE = int(ARGS[1]) if len(ARGS) > 1 else 3
AFTER = int(ARGS[2]) if len(ARGS) > 2 else 6
TW, TH = 240, 426
cuts = []
for i, p in enumerate(E.P):
    if p.get('subs'):                                   # several pictures under one stretch of sound
        k = p['at']
        for s in p['subs'][:-1]:
            k += s['m']
            cuts.append((k, f"{p['i']} sub"))
    if p.get('mode') == 'vo' and i + 1 < len(E.P):      # a recorded line: every cut inside it, and the cut out of it
        cuts.append((E.P[i + 1]['at'], f"{p['i']} to {E.P[i + 1]['i']}"))
rows = []
for c, name in cuts:
    a, b = max(0, c - BEFORE), c + AFTER - 1
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', E.OUT, '-vf', f"select='between(n,{a},{b})',scale={TW}:{TH}", '-vsync', '0',
                          '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, TH, TW, 3).copy()
    for j, f in enumerate(fr):
        n = a + j
        if n == c:
            f[:8] = (0, 255, 255)
        cv2.putText(f, str(n), (6, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
        cv2.putText(f, str(n), (6, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
    row = np.hstack(list(fr))
    pad = (BEFORE + AFTER) * TW - row.shape[1]
    if pad > 0:
        row = np.hstack([row, np.zeros((TH, pad, 3), np.uint8)])
    rows.append(row)
    print(f'  cut at frame {c} ({c / E.FPS:.2f} s), pieces {name}')
cv2.imwrite(ARGS[0], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
print(ARGS[0], len(rows), 'cuts')
