# vo_tools.py: his voiceover recording into the cut. Put the recording at vo/vo48.wav (48 kHz mono, 16 bit) and its word level
# transcript at vo/vo_tr.json ({'words': [[start, end, word], ...]}, ../raw_review/transcribe.py makes one). vomap.py says which
# words are which line (see vomap.example.py).
#   python3 vo_tools.py words    exact edges for every word of the recording (vo_align.json). Do this first.
#   python3 vo_tools.py cut      clean the recording and cut each line, write vo/lines/<id>.wav, print every edge
#   python3 vo_tools.py qc       transcribe every cut line so it can be read against the plan
#   python3 vo_tools.py align    word times of the big type against each line's sound (vo_words.json)
# What went wrong the first time (his notes: lines "cut weird", "you can hear the end of a sentence"): the cuts trusted the
# transcript's word times, which drift by up to a second and a half around retakes, and a phrase said in one breath was split.
# So: the words only say where to look. Every cut is placed on the sound itself, in the silence before the first word and after
# the last, and a line he runs straight into the next one stays one line. Read the printed edges and the qc text before a render.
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


def frames(x, t0, t1, k=0.01):
    a, n = int(t0 * SR), int(k * SR)
    y = x[a:int(t1 * SR)]
    m = len(y) // n
    return np.sqrt((y[:m * n].reshape(m, n) ** 2).mean(axis=1)) if m else np.zeros(0)


def level(x, t0, t1):
    e = frames(x, t0, t1)
    return float(np.percentile(e, 75)) if len(e) else 1000.0


def start_edge(e, q, fs, fprev, need=5):
    """frame where a line starts. e: 10 ms frame levels of the whole recording, q: frames that count as silence,
    fs: aligned start of the first word, fprev: aligned end of the word before it (None at the top).
    A pause is at least `need` silent frames. Returns (frame, 'pause' or 'tight')."""
    n = len(e)
    hi = min(n - 1, fs + 12)
    lo = max(need, fs - 80, (fprev - 6) if fprev is not None else 0)      # a silence inside the word before is not a pause
    if q[hi - need:hi].all():                       # the aligned start is early: the word begins after this silence
        p = hi
        while p < min(n - 1, fs + 60) and q[p]:
            p += 1
    else:
        p = hi
        while p > lo and not q[p - need:p].all():
            p -= 1
        if p <= lo:                                 # he never pauses here: cut at the dip between the two words
            w0 = max(0, (fprev - 6) if fprev is not None else fs - 10)
            seg = e[w0:fs + 5]
            return w0 + int(np.argmax(seg <= seg.min() * 1.25)), 'tight'      # earliest frame near the minimum keeps the first consonant
    s = p
    while s > 0 and q[s - 1]:
        s -= 1
    if p - s < 12:                                  # a short sound just before the word with silence before it: a soft first
        b0 = s                                      # consonant (f, th, h) or his lips. It belongs to the word: start before it
        while b0 > 0 and not q[b0 - 1] and s - b0 < 9:
            b0 -= 1
        if 0 < s - b0 <= 8 and q[max(0, b0 - need):b0].all():
            p, s = b0, b0
            while s > 0 and q[s - 1]:
                s -= 1
    return p - min(12, max(2, (p - s) - 2)), 'pause'


def end_edge(e, q, fe, fnext, need=5):
    """frame where a line ends (exclusive). fe: aligned end of the last word, fnext: aligned start of the word after it."""
    n = len(e)
    lo = max(0, fe - 12)
    hi = min(n - need, fe + 80, (fnext + 6) if fnext is not None else n)
    if q[lo:lo + need].all():                       # the aligned end is late: the sound stopped before it
        p = lo
        while p > max(0, fe - 60) and q[p - 1]:
            p -= 1
    else:
        p = lo
        while p < hi and not q[p:p + need].all():
            p += 1
        if p >= hi:                                 # no pause before the next word: cut at the dip
            w0 = fe - 4
            seg = e[w0:(fnext + 7) if fnext is not None else fe + 10]
            return w0 + len(seg) - int(np.argmax(seg[::-1] <= seg.min() * 1.25)), 'tight'   # latest frame near the minimum keeps the tail
    s = p
    while s < n and q[s]:
        s += 1
    for _ in range(2):                              # a stop or a hiss that closes the word after a short closure (the t of 'stopped',
        if s - p > 14 or s >= n:                    # the ch of 'catch', the s of 'us') belongs to the word: end after it
            break
        if fnext is not None and s >= fnext - 4:    # the next word starts here
            break
        b1 = s
        while b1 < n and not q[b1] and b1 - s < 24:
            b1 += 1
        if b1 - s >= 24 or q[b1:b1 + need + 1].sum() < need:       # a long sound is the next word or a breath (one blip in the silence after is allowed)
            break
        p = b1
        s = p
        while s < n and q[s]:
            s += 1
    return p + min(20, max(2, (s - p) - 3)), 'pause'


def long_pauses(q, a, b, hold=60, keep=19, blip=2):
    """silent runs longer than hold frames between a and b, as (cut from, cut to): keep frames stay on each side.
    a click of up to blip frames inside a silence does not split it"""
    out, i = [], a
    while i < b:
        if q[i]:
            j = i
            while j < b:
                if q[j]:
                    j += 1
                elif j + blip < b and q[j + 1:j + blip + 1].any() and q[min(b - 1, j + blip)]:
                    j += 1
                else:
                    break
            if j - i > hold and i > a and j < b:
                out.append((i + keep, j - keep))
            i = max(j, i + 1)
        else:
            i += 1
    return out


def words():
    """every word of the recording aligned to its sound, stretch by stretch, cut where the transcript shows a gap"""
    sys.argv = sys.argv[:1]
    from scipy.signal import resample_poly
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import meme as b3
    src = V + ('vo_dn48.wav' if os.path.exists(V + 'vo_dn48.wav') else 'vo48.wav')
    x16 = resample_poly(read(src) / 32768.0, 1, 3).astype(np.float32)
    W = json.load(open(V + 'vo_tr.json'))['words']
    out, i = [], 0
    while i < len(W):
        j = i
        while j + 1 < len(W) and W[j][0] - W[i][0] < 16.0:
            j += 1
        best, k = j, j                                    # end the stretch at the widest gap in its last few seconds
        while k > i + 6 and W[j][0] - W[k][0] < 6.0:
            if (W[k + 1][0] - W[k][1] if k + 1 < len(W) else 9) > (W[best + 1][0] - W[best][1] if best + 1 < len(W) else 9) + 0.05:
                best = k
            k -= 1
        j = best
        a = (W[i - 1][1] + W[i][0]) / 2 if i else max(0.0, W[i][0] - 0.5)
        b = (W[j][1] + W[j + 1][0]) / 2 if j + 1 < len(W) else W[j][1] + 0.8
        a, b = max(0.0, a - 0.25), b + 0.25
        ws = [w for _, _, w in W[i:j + 1]]
        al = b3.b2.ctc_align(x16[int(a * 16000):int(b * 16000)], ws)
        out += [[w, round(a + s, 3), round(a + e, 3)] for w, (s, e) in zip(ws, al)]
        i = j + 1
    json.dump(out, open(B + '/vo_align.json', 'w'))
    print('aligned', len(out), 'words')


def cut():
    """each line from the word times in vomap.py. The words only say where to look: the cut itself is placed on the sound,
    in the silence before the first word and after the last one, and a silence longer than 0.6 s inside a line is shortened.
    Where he runs on without a pause the cut sits in the dip between the two words, and the line is listed as tight."""
    from vomap import VOMAP
    os.makedirs(V + 'lines', exist_ok=True)
    import project
    rn = project.RNNOISE          # an rnnoise speech model file (.rnnn) for ffmpeg's arnndn
    if not os.path.exists(V + 'vo_dn48.wav') or os.path.getmtime(V + 'vo_dn48.wav') < os.path.getmtime(V + 'vo48.wav'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V + 'vo48.wav', '-af',
                        f'highpass=f=70,arnndn=m={rn}:mix=0.5,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=160:makeup=1.5', '-ar', '48000', '-ac', '1',
                        '-c:a', 'pcm_s16le', V + 'vo_dn48.wav'], check=True)
    x = read(V + 'vo_dn48.wav')
    A = json.load(open(B + '/vo_align.json'))
    S_ = np.array([a_[1] for a_ in A])
    E_ = np.array([a_[2] for a_ in A])
    FR = int(0.01 * SR)
    e = frames(x, 0, len(x) / SR)
    fr = lambda t_: int(round(t_ * 100))
    out, rep = {}, []
    for vid, m in VOMAP.items():
        segs = []
        for (t0, t1) in m['parts']:
            i = int(np.argmin(np.abs(S_ - t0)))
            j = int(np.argmin(np.abs(E_ - t1)))
            lv = float(np.percentile(e[fr(S_[i]):fr(E_[j]) + 1], 75))
            q = e < 0.10 * lv
            # A forced edge is not searched for. Around a stumble (two false starts, then the clean run) the aligned word times
            # overlap, the edge finder gets an empty window and the cut used to stop with an error.
            fs_ = (m.get('force_start') or {}).get(len(segs))       # {part number: seconds}: start this part here (past an 'um' or a false start the edge finder kept)
            if fs_ is not None:
                a, ka = fr(fs_), 'tight'
            else:
                a, ka = start_edge(e, q, fr(S_[i]), fr(E_[i - 1]) if i else None)
            fe_ = (m.get('force_end') or {}).get(len(segs))         # {part number: seconds}: end this part here (the next word runs on with no silence, or starts on a hiss the edge finder cannot see)
            if fe_ is not None:
                b, kb = fr(fe_), 'pause'
            else:
                b, kb = end_edge(e, q, fr(E_[j]), fr(S_[j + 1]) if j + 1 < len(A) else None)
            cuts = long_pauses(q, a, b)
            keep = [[a, None]]
            for (c0, c1) in cuts:
                keep[-1][1] = c0
                keep.append([c1, None])
            keep[-1][1] = b
            ys = []
            for k, (ka_, kb_) in enumerate(keep):
                y = x[ka_ * FR:kb_ * FR].copy()
                fi = int((0.004 if (k == 0 and ka == 'tight') else 0.010) * SR)
                fo = int((0.006 if (k == len(keep) - 1 and kb == 'tight') else 0.020) * SR)
                y[:fi] *= np.linspace(0, 1, fi)
                y[-fo:] *= np.linspace(1, 0, fo)
                ys.append(y)
            segs.append((a / 100, b / 100, np.concatenate(ys)))
            pic = lambda c: ''.join('#' if v > 0.3 * lv else ('+' if v > 0.10 * lv else '.') for v in e[c - 20:c]) + '|' + \
                ''.join('#' if v > 0.3 * lv else ('+' if v > 0.10 * lv else '.') for v in e[c:c + 20])
            rep.append((vid, A[i][0], ka, pic(a), A[j][0], kb, pic(b), len(cuts)))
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
        out[vid] = dict(dur=round(len(y) / SR, 3), parts=[(round(float(a), 2), round(float(b), 2)) for a, b, _ in segs])
    json.dump(out, open(B + '/vo_lines.json', 'w'), indent=0)
    print('lines', len(out), 'total', round(sum(v['dur'] for v in out.values()), 1), 's', 'pauses shortened:', sum(r[7] for r in rep))
    for r in rep:                                   # 0.2 s each side of every cut: # speech, + quiet sound, . silence
        flag = ('TIGHT ' if 'tight' in (r[2], r[5]) else '      ')
        print(f"{flag}{r[0]:7s} {r[1][:10]:10s} {r[3]}   {r[4][:10]:10s} {r[6]}")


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
    {'words': words, 'cut': cut, 'qc': qc, 'align': align}[sys.argv[1]]()
