# steady_piece.py clip.mov derot.json out.mkv plate_dir [first=150] [n=72] [z0=1.12] [z1=1.15]
# A held shot as a short steady piece with one slow, even push, in standard colour, written as full range RGB so that
# story_reel.py can read it like any other clip (give that shot "range": "rgb" in the spec). plate_dir is the folder
# that holds plate.py. derot.json comes from derot.py. The anchor is the point of the view that stays where it is.
import sys, subprocess, numpy as np
sys.path.insert(0, sys.argv[4])
import plate as P
CLIP, DEROT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FIRST = int(sys.argv[5]) if len(sys.argv) > 5 else 150
N = int(sys.argv[6]) if len(sys.argv) > 6 else 72
Z0 = float(sys.argv[7]) if len(sys.argv) > 7 else 1.12
Z1 = float(sys.argv[8]) if len(sys.argv) > 8 else 1.15
A_OUT = (540.0, 390.0); A_REF = (735.0, 36.0 + 390.0 / 1.12)      # where a point of the view sits in the reel, and that point in the clip
D = P.Derot(DEROT, 15)
enc = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (P.OW, P.OH), '-r', '30', '-i', '-',
       '-c:v', 'libx264rgb', '-preset', 'fast', '-crf', '4', OUT]
pe = subprocess.Popen(enc, stdin=subprocess.PIPE)
rng = np.random.default_rng(7); k = 0
for i, f in P.frames(CLIP, FIRST, FIRST + N - 1):
    z = Z0 + (Z1 - Z0) * k / float(N - 1)
    M = D.Hm(i) @ P.view(z, A_REF, A_OUT)
    pts, m = P.corners_ok(M, D.W, D.H_)
    assert min(m) >= 0, 'frame %d: the window leaves the picture %s' % (i, m)
    pe.stdin.write(P.dither8(P.to709(P.warp(f, M)), rng).tobytes()); k += 1
pe.stdin.close(); pe.wait(); print('wrote', OUT, k, 'frames')
