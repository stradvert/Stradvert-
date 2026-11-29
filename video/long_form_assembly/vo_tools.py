# vo_tools.py: his voiceover recording into the cut. Put the recording at vo/vo48.wav (48 kHz mono, 16 bit) and its word level
# transcript at vo/vo_tr.json ({'words': [[start, end, word], ...]}, ../raw_review/transcribe.py makes one). vomap.py says which
# words are which line (see vomap.example.py).
#   python3 vo_tools.py cut      clean the recording, find each line by its words, cut it on quiet edges, write vo/lines/<id>.wav
#   python3 vo_tools.py qc       transcribe every cut line so it can be read against the plan
#   python3 vo_tools.py align    word times of the big type against each line's sound (vo_words.json)
import sys, os, re, json, wave, subprocess
import numpy as np

B = os.getcwd()
sys.path.insert(0, B)
V = B + '/vo/'
SR = 48000
GAP = 0.10            # seconds of air between two parts of one line


def norm(w):
    return re.sub(r"[^a-z0-9]", '', w.lower())


def read(path):
    w = wave.open(path)
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)


def write(path, x):
    w = wave.open(path, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(np.clip(x, -32000, 32000).astype(np.int16).tobytes())
    w.close()


def quiet(x, t0, t1):
    """start of the quietest 30 ms between t0 and t1"""
    a, b = int(t0 * SR), int(t1 * SR)
    k = int(0.03 * SR)
    best, at = None, a
    for i in range(a, max(a + 1, b - k), int(0.005 * SR)):
        e = float((x[i:i + k] ** 2).mean())
        if best is None or e < best:
            best, at = e, i
    return (at + k // 2) / SR


def tighten(y, hold=0.5, keep=0.13):
    """pauses inside a line longer than hold are cut down to twice keep, so a read with thinking gaps runs like speech"""
    k = int(0.01 * SR)
    n = len(y) // k
    e = np.sqrt((y[:n * k].reshape(n, k) ** 2).mean(axis=1))
    thr = max(110.0, 0.07 * float(np.percentile(e, 90)))
    quiet_ = e < thr
    out, i, last = [], 0, 0
    while i < n:
        if quiet_[i]:
            j = i
            while j < n and quiet_[j]:
                j += 1
            if (j - i) * 0.01 > hold and i > 0 and j < n:
                a_, b_ = int((i * 0.01 + keep) * SR), int((j * 0.01 - keep) * SR)
                seg = y[last:a_].copy()
                f = int(0.008 * SR)
                seg[-f:] *= np.linspace(1, 0, f)
                out.append(seg)
                y[b_:b_ + f] *= np.linspace(0, 1, f)
                last = b_
            i = j
        else:
            i += 1
    out.append(y[last:])
    return np.concatenate(out)


def find(words, w0, w1, first, last):
    fw, lw = [norm(z) for z in first.split()], [norm(z) for z in last.split()]
    toks = [(norm(w), s, e) for s, e, w in words if norm(w)]
    i0 = None
    for i in range(len(toks) - len(fw) + 1):
        if toks[i][1] >= w0 - 0.01 and [t[0] for t in toks[i:i + len(fw)]] == fw:
            i0 = i
            break
    if i0 is None:
        return None
    for j in range(i0, len(toks) - len(lw) + 1):
        if [t[0] for t in toks[j:j + len(lw)]] == lw and toks[j + len(lw) - 1][2] <= w1 + 0.01:
            return toks[i0][1], toks[j + len(lw) - 1][2]
    return None


def cut():
    from vomap import VOMAP
    os.makedirs(V + 'lines', exist_ok=True)
    import project
    rn = project.RNNOISE          # an rnnoise speech model file (.rnnn) for ffmpeg's arnndn
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V + 'vo48.wav', '-af',
                    f'highpass=f=75,arnndn=m={rn}:mix=0.75,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=2', '-ar', '48000', '-ac', '1',
                    '-c:a', 'pcm_s16le', V + 'vo_dn48.wav'], check=True)
    x = read(V + 'vo_dn48.wav')
    words = json.load(open(V + 'vo_tr.json'))['words']
    out = {}
    for vid, m in VOMAP.items():
        segs = []
        for part in m['parts']:
            if len(part) == 2:                                   # exact times, set by hand from a forced alignment
                a, b = part
            else:
                (w0, w1, first, last) = part
                r = find(words, w0, w1, first, last)
                if r is None:
                    print('  NOT FOUND', vid, first, '...', last)
                    continue
                a = quiet(x, r[0] - 0.16, r[0] - 0.02)
                b = quiet(x, r[1] + 0.05, r[1] + 0.24)
            y = tighten(x[int(a * SR):int(b * SR)].copy())
            f = int(0.012 * SR)
            y[:f] *= np.linspace(0, 1, f)
            y[-f:] *= np.linspace(1, 0, f)
            segs.append((a, b, y))
        if not segs:
            continue
        parts = []
        for k, (a, b, y) in enumerate(segs):
            if k:
                parts.append(np.zeros(int(GAP * SR), dtype=np.float32))
            parts.append(y)
        y = np.concatenate(parts)
        bl = np.sqrt((y[:len(y) // 2400 * 2400].reshape(-1, 2400) ** 2).mean(axis=1))          # level like the speech pieces of the cut
        ref = np.sqrt((np.sort(bl)[len(bl) // 2:] ** 2).mean())
        y = y * float(np.clip(2600.0 / (ref + 1e-6), 0.3, 9.0))
        write(V + f'lines/{vid}.wav', y)
        out[vid] = dict(dur=round(len(y) / SR, 3), parts=[(round(a, 2), round(b, 2)) for a, b, _ in segs])
        print(f"  {vid:7s} {len(y) / SR:5.2f}s  from {[(round(a, 1), round(b, 1)) for a, b, _ in segs]}")
    json.dump(out, open(B + '/vo_lines.json', 'w'), indent=0)
    print('lines', len(out), 'of', len(VOMAP), 'total', round(sum(v['dur'] for v in out.values()), 1), 's')


def qc():
    os.environ['HF_HUB_DISABLE_XET'] = '1'
    from scipy.signal import resample_poly
    from faster_whisper import WhisperModel
    m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=4)
    L = json.load(open(B + '/vo_lines.json'))
    for vid in L:
        x = read(V + f'lines/{vid}.wav') / 32768.0
        seg, _ = m.transcribe(resample_poly(x, 1, 3).astype(np.float32), beam_size=5, condition_on_previous_text=False)
        print(f"{vid:7s} {L[vid]['dur']:5.2f}s | {' '.join(s.text.strip() for s in seg)}", flush=True)
    print('VOQC_DONE')


def align():
    sys.argv = sys.argv[:1]
    from scipy.signal import resample_poly
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import meme as b3
    from vomap import VOMAP
    L = json.load(open(B + '/vo_lines.json'))
    out = {}
    for vid in L:
        x = read(V + f'lines/{vid}.wav') / 32768.0
        ws = VOMAP[vid]['ty'].replace('*', '').replace('!', '').replace(' / ', ' ').split()
        al = b3.b2.ctc_align(resample_poly(x, 1, 3).astype(np.float32), ws)
        out[vid] = [[w, round(a, 3), round(b, 3)] for w, (a, b) in zip(ws, al)]
    json.dump(out, open(B + '/vo_words.json', 'w'))
    print('aligned', len(out))


if __name__ == '__main__':
    {'cut': cut, 'qc': qc, 'align': align}[sys.argv[1]]()
