# When does each card appear in his screen recording of the editor? Gives recording time against reel time.
#   python3 -I recmap.py rec.mp4
import sys, subprocess, numpy as np
p = sys.argv[1]
W, H = 330, 717            # a quarter of 1320 x 2868
cmd = ['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=%d:%d:flags=area' % (W, H), '-pix_fmt', 'gray', '-f', 'rawvideo', '-']
raw = subprocess.run(cmd, stdout=subprocess.PIPE).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
n = len(a); fps = 60.0
print('frames', n)
# preview of the reel inside the recording (full-size px): x 242..1078, y 315..1812 -> reel px = (x - 242) / 0.774
def reg(x0, y0, x1, y1):       # reel px box -> mean level over time
    s = 0.774 / 4.0
    X0, X1 = int(round(242 / 4 + x0 * s)), int(round(242 / 4 + x1 * s)); Y0, Y1 = int(round(315 / 4 + y0 * s)), int(round(315 / 4 + y1 * s))
    return a[:, Y0:Y1, X0:X1].mean((1, 2))
boxes = {'A (lands 1.8 s)': (260, 440, 800, 540), 'B (lands 3.0 s)': (200, 640, 900, 860), 'C (lands 4.2 s)': (260, 970, 800, 1090)}
for name, b in boxes.items():
    v = reg(*b); d = np.abs(np.diff(v))
    base = np.median(v[:60]); k = np.where(np.abs(v - base) > 0.35 * np.abs(v - base).max())[0]
    print('%-16s level start %.1f end %.1f  first big change at frame %d = %.3f s; largest step at %.3f s' % (name, v[:30].mean(), v[-30:].mean(), k[0], k[0] / fps, (np.argmax(d) + 1) / fps))
    i0 = max(k[0] - 8, 0)
    print('    levels around it:', ' '.join('%.0f' % x for x in v[i0:i0 + 26]))
# is the picture moving at all before play? frame-to-frame change of the whole preview
pv = a[:, 80:450, 62:268]; ch = np.abs(np.diff(pv, axis=0)).mean((1, 2))
mv = np.where(ch > 0.05)[0]
print('picture first changes at frame %d = %.3f s; last change at %.3f s' % (mv[0] + 1, (mv[0] + 1) / fps, (mv[-1] + 1) / fps))
print('change per frame, first 2 s:', ' '.join('%.2f' % x for x in ch[:120:4]))
