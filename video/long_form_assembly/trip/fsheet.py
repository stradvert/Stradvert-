# fsheet.py file.mp4 out_prefix [fps=1] [cols=10] [rows=12] [t0] [t1] : the finished file as sheets of small frames, each tagged with its time
import sys, subprocess, numpy as np, cv2
f, out = sys.argv[1], sys.argv[2]
fps = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 10
rows = int(sys.argv[5]) if len(sys.argv) > 5 else 12
t0 = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
t1 = float(sys.argv[7]) if len(sys.argv) > 7 else None
W, H = 320, 180
cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}'] + (['-t', f'{t1 - t0:.3f}'] if t1 else []) + ['-i', f, '-vf', f'fps={fps},scale={W}:{H},format=bgr24', '-f', 'rawvideo', '-']
raw = subprocess.run(cmd, capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).copy()
per = cols * rows
for k in range(0, len(fr), per):
    tiles = []
    for i in range(k, min(len(fr), k + per)):
        im = fr[i]
        t = t0 + (i + 0.5) / fps
        lab = '%d:%04.1f' % (int(t) // 60, t % 60)
        cv2.putText(im, lab, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
        cv2.putText(im, lab, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        tiles.append(im)
    while len(tiles) % cols:
        tiles.append(np.zeros((H, W, 3), np.uint8))
    sheet = np.vstack([np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)])
    name = f'{out}_{k // per + 1:02d}.jpg'
    cv2.imwrite(name, sheet, [cv2.IMWRITE_JPEG_QUALITY, 82])
    print(name, sheet.shape, 'from %.1f s' % (t0 + k / fps))
