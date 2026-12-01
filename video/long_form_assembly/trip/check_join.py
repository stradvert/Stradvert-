# check_join.py [edl.json] [video.mp4] [seg dir] : after pieces were kept, moved or rendered again, prove the joined picture is the cut list.
#
# For every piece it compares the piece's own file with the joined file: the frame count against the cut list, and the middle frame of
# the piece against the frame at the same moment of the joined picture. The middle, not the first frame: a seek lands a frame late,
# and the first frames of a piece carry flashes and kicks that differ from one frame to the next, so a first-frame check fails on
# pieces that are fine. Run it after the last rebuild and before anything is sent. It reads, it changes nothing.
import json, os, subprocess, sys
import numpy as np

FPS = 30
edl = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'edl.json'))
video = sys.argv[2] if len(sys.argv) > 2 else 'video.mp4'
seg = sys.argv[3] if len(sys.argv) > 3 else 'seg'


def frame(args):
    r = subprocess.run(['ffmpeg', '-v', 'error'] + args + ['-frames:v', '1', '-vf', 'scale=160:90', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.uint8).astype(int)


def count(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f],
                       capture_output=True, text=True)
    return int(r.stdout.strip() or 0)


t, bad = 0.0, []
for p in edl:
    f = f"{seg}/{p['i']:04d}.mp4"
    if not os.path.exists(f):
        bad.append((p['id'], 'no file'))
    else:
        n = count(f)
        if n != p['n']:
            bad.append((p['id'], f'{n} frames, the cut list says {p["n"]}'))
        k = p['n'] // 2
        a = frame(['-ss', f'{t + k / FPS - 0.004:.4f}', '-i', video])
        b = frame(['-ss', f'{k / FPS - 0.004:.4f}', '-i', f]) if k else frame(['-i', f])
        d = float(np.abs(a - b).mean()) if len(a) == len(b) and len(a) else 999.0
        if d > 3.0:
            bad.append((p['id'], f'the picture at {t + k / FPS:.2f} s is not this piece (difference {d:.1f})'))
    t += p['n'] / FPS
print(f'{len(edl)} pieces, {t:.2f} s.', 'All match.' if not bad else f'{len(bad)} problems:')
for i, why in bad:
    print('  ', i, why)
sys.exit(1 if bad else 0)
