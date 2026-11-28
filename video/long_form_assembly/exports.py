# exports.py a.mp4 b.mp4 [step_seconds]: compare two exports of the same timeline before trusting either.
# Prints, every `step` seconds, how far b's sound sits from a's and whether the picture is shifted, then lists
# the places where each file's audio has corrupt packets. Run it when a re-export arrives.
import subprocess, sys, re, json
import numpy as np

A_, B_ = sys.argv[1], sys.argv[2]
STEP = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0


def probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                        '-of', 'json', f], capture_output=True, text=True).stdout
    j = json.loads(r)
    return j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])


def audio(f, t, d=10):
    p = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', str(t), '-i', f, '-t', str(d), '-vn', '-ac', '1', '-ar', '8000', '-f', 's16le', '-'],
                       capture_output=True)
    return np.frombuffer(p.stdout, dtype=np.int16).astype(np.float32)


def lag(a, b):
    n = min(len(a), len(b))
    if n < 8000:
        return 0.0, 0.0
    a = a[:n] - a[:n].mean()
    b = b[:n] - b[:n].mean()
    c = np.fft.irfft(np.fft.rfft(a, 2 * n) * np.conj(np.fft.rfft(b, 2 * n)))
    k = int(np.argmax(c))
    l = k if k < n else k - 2 * n
    return l / 8.0, float(c[k] / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


def frames(f, t, d, w, h, target):
    ar = target[0] / target[1]
    vf = f'crop={int(h * ar) // 2 * 2}:{h}' if w / h > ar + 0.01 else (f'crop={w}:{int(w / ar) // 2 * 2}' if w / h < ar - 0.01 else 'null')
    p = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', f'{t:.3f}', '-i', f, '-t', f'{d:.3f}', '-an', '-vf', vf + ',scale=72:128,format=gray',
                        '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, dtype=np.uint8)
    n = len(a) // (72 * 128)
    return a[:n * 72 * 128].reshape(n, 128, 72).astype(np.float32)


def gaps(f):
    p = subprocess.Popen(['ffmpeg', '-v', 'info', '-nostats', '-i', f, '-vn', '-af', 'ashowinfo', '-f', 'null', '-'], stderr=subprocess.PIPE,
                         text=True, errors='replace')
    last = None
    out = []
    errs = 0
    sr = None
    rx = re.compile(r' pts:(\d+).*nb_samples:(\d+)')
    for line in p.stderr:
        if 'Invalid data found' in line:
            errs += 1
        if sr is None and 'Audio' in line:
            m = re.search(r'(\d+) Hz', line)
            sr = int(m.group(1)) if m else None
        m = rx.search(line)
        if m and sr:
            t = int(m.group(1)) / sr
            if last is not None and t - last > 0.004:
                out.append((last, t - last))
            last = t + int(m.group(2)) / sr
    p.wait()
    return errs, out


wa, ha, da = probe(A_)
wb, hb, db = probe(B_)
print(f'a {wa}x{ha} {da:.3f}s   b {wb}x{hb} {db:.3f}s')
target = (wa, ha) if wa / ha < wb / hb else (wb, hb)      # compare inside the narrower picture
t = 30.0
while t < min(da, db) - 15:
    l, c = lag(audio(B_, t), audio(A_, t))
    fa = frames(A_, t - 1.0, 4.0, wa, ha, target)
    fb = frames(B_, t, 2.0, wb, hb, target)
    best = None
    for s in range(0, max(1, len(fa) - len(fb) + 1)):
        e = float(((fa[s:s + len(fb)] - fb) ** 2).mean())
        if best is None or e < best[0]:
            best = (e, s)
    shift = best[1] - 30 if best else 0
    flag = '' if abs(l) < 15 and c > 0.9 and shift == 0 else '   <-- look here'
    print(f'{int(t // 60):3d}:{int(t % 60):02d}  sound of b vs a {l:+8.1f} ms (match {c:.2f})   picture shift {shift:+d} frames{flag}')
    t += STEP
for name, f in (('a', A_), ('b', B_)):
    errs, g = gaps(f)
    print(f'{name}: {errs} corrupt audio packets, {len(g)} gaps')
    for at, d in g:
        print(f'    gap at {int(at // 60)}:{at % 60:05.2f}  {d * 1000:.0f} ms')
print('Decode a file that has gaps with -af aresample=48000:async=1:min_hard_comp=0.01:first_pts=0 so the timeline stays in place.')
