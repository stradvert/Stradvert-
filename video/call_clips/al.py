# al.py : sound for call clips. A known line is aligned to its stretch of the recording (wav2vec2 CTC),
# each piece is cut in the quiet beside its first and last word, pieces are levelled and joined over room tone,
# another speaker's voice is disguised, and the result is brought to a target loudness and measured.
import os, re, json, subprocess, hashlib
import numpy as np, soundfile as sf

# The job folder holds dl/ (the recording), work/ (its sound), models/, fonts/, assets/ and out/. This code sits in <job>/eng/.
E = os.path.dirname(os.path.abspath(__file__))
C = os.environ.get('CALLS_DIR') or os.path.dirname(E)
A48 = C + '/work/a48.wav'; A16 = C + '/work/a16.wav'          # the recording's sound, mono, at 48 kHz and at 16 kHz
MD = C + '/models/w2v'                                         # wav2vec2 CTC as ONNX: model.onnx and vocab.json
CACHE = E + '/cache'; os.makedirs(CACHE, exist_ok=True)
RNN = os.environ.get('CALLS_RNN') or C + '/models/sh.rnnn'     # rnnoise model for arnndn (left out if the file is not there)
_M = {}


def model():
    if not _M:
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = 4
        _M['S'] = ort.InferenceSession(MD + '/model.onnx', so, providers=['CPUExecutionProvider'])
        _M['V'] = json.load(open(MD + '/vocab.json'))
        _M['in'] = _M['S'].get_inputs()[0].name
    return _M['S'], _M['V'], _M['in']


def rd(path, t0, t1):
    info = sf.info(path); sr = info.samplerate
    a = max(0, int(round(t0 * sr))); b = min(info.frames, int(round(t1 * sr)))
    x, _ = sf.read(path, start=a, frames=b - a, dtype='float32', always_2d=False)
    return x, sr


def norm(t):
    t = t.upper().replace('-', ' ')
    t = re.sub(r"[^A-Z' ]", '', t)
    return [x for x in t.split() if x.strip("'")]


TOK = re.compile(r"\[[^\]]+\]|\{[^}]+\}|\||[^\s|]+")


def parse(text):
    """word            shown and spoken
       {um}            spoken, not shown
       [50%=fifty percent]   shown as one caption word, spoken as the words after '='
       |               caption break before the next word"""
    toks = []; brk = False
    for m in TOK.findall(text):
        if m == '|': brk = True; continue
        if m[0] == '{': disp = None; spoken = m[1:-1]
        elif m[0] == '[': disp, spoken = m[1:-1].split('=', 1)
        else: disp = m; spoken = m
        sp = norm(spoken)
        if not sp: continue
        toks.append({'disp': disp, 'sp': sp, 'brk': brk}); brk = False
    return toks


def viterbi(lp, tok):
    T = lp.shape[0]; S_ = [0]
    for c in tok: S_ += [c, 0]
    S_ = np.array(S_); N = len(S_); NEG = -1e9
    dp = np.full((T, N), NEG); bp = np.zeros((T, N), dtype=np.int8)
    dp[0, 0] = lp[0, S_[0]]; dp[0, 1] = lp[0, S_[1]]
    for t in range(1, T):
        p0 = dp[t - 1]; p1 = np.concatenate([[NEG], p0[:-1]]); p2 = np.concatenate([[NEG, NEG], p0[:-2]])
        ok2 = np.zeros(N, bool); ok2[2:] = (S_[2:] != 0) & (S_[2:] != S_[:-2])
        p2 = np.where(ok2, p2, NEG)
        st = np.stack([p0, p1, p2]); k = st.argmax(0); dp[t] = st.max(0) + lp[t, S_]; bp[t] = k
    s = N - 1 if dp[-1, N - 1] >= dp[-1, N - 2] else N - 2
    path = [0] * T
    for t in range(T - 1, -1, -1):
        path[t] = s; s -= int(bp[t, s])
    return S_, path


def align(t0, t1, text):
    """Word times (seconds in the recording) for text, which must be what is said between t0 and t1."""
    key = hashlib.md5(f'{t0:.3f}|{t1:.3f}|{text}'.encode()).hexdigest()[:16]
    cp = f'{CACHE}/al_{key}.json'
    if os.path.exists(cp): return json.load(open(cp))
    toks = parse(text)
    x, sr = rd(A16, t0, t1)
    x = (x - x.mean()) / np.sqrt(x.var() + 1e-7)
    S, V, iname = model()
    lg = S.run(None, {iname: x[None, :]})[0][0]
    mx = lg.max(1, keepdims=True)
    lp = lg - mx - np.log(np.exp(lg - mx).sum(1, keepdims=True))
    tok = []; owner = []
    for i, tk in enumerate(toks):
        for p in tk['sp']:
            if tok: tok.append(V['|']); owner.append(-1)
            for ch in p: tok.append(V[ch]); owner.append(i)
    S_, path = viterbi(lp, tok)
    T = lp.shape[0]; fd = (t1 - t0) / T
    sp = {}; pr = {}
    for t, s in enumerate(path):
        if s % 2 == 1:
            o = owner[(s - 1) // 2]
            if o >= 0:
                if o not in sp: sp[o] = [t, t]
                sp[o][1] = t
                pr.setdefault(o, []).append(float(np.exp(lp[t, S_[s]])))
    for i, tk in enumerate(toks):
        f = sp.get(i, [0, 0])
        tk['s'] = round(t0 + f[0] * fd, 3); tk['e'] = round(t0 + (f[1] + 1) * fd, 3)
        tk['conf'] = round(float(np.mean(pr.get(i, [0]))), 2)
    json.dump(toks, open(cp, 'w'))
    return toks


def env_db(x, sr, hop=0.005, win=0.020):
    n = int(win * sr); h = int(hop * sr)
    x2 = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)])
    idx = np.arange(0, max(1, len(x) - n), h)
    r = np.sqrt((x2[idx + n] - x2[idx]) / n + 1e-12)
    return 20 * np.log10(r + 1e-9), idx / sr + win / 2


def edges(first_s, last_e, lead=0.22, tail=0.45, force=(None, None)):
    """Cut points for a piece: the quietest point just before its first word, and the first quiet point after its last."""
    base = first_s - 0.35
    x, sr = rd(A48, base, last_e + tail + 0.2)
    d, tt = env_db(x, sr); tt = tt + base
    m = (tt >= first_s - lead) & (tt <= first_s + 0.012)
    i = int(np.argmin(np.where(m, d, 1e9))); a = float(tt[i])
    m2 = (tt >= last_e - 0.01) & (tt <= last_e + tail)
    dd = np.where(m2, d, 1e9); floor = float(dd.min())
    j = int(np.argmax(m2 & (d <= floor + 4.0))); b = float(tt[j]) + 0.03
    if force[0] is not None: a = force[0]
    if force[1] is not None: b = force[1]
    la = float(np.interp(a, tt, d)); lb = float(np.interp(b, tt, d))
    pk = float(d[(tt >= first_s) & (tt <= last_e)].max()) if ((tt >= first_s) & (tt <= last_e)).any() else 0.0
    return a, b, la, lb, pk


def gated_rms(x, sr):
    d, _ = env_db(x, sr, hop=0.01, win=0.05)
    lin = 10 ** (d / 20)
    g = lin[d > d.max() - 30]
    return float(np.sqrt(np.mean(g ** 2))) if len(g) else 1e-4


def ff(args):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(r.stderr[-800:])
    return r


def disguise(x, sr, tmp, pitch=0.88):
    """Another speaker: phone band, pitch moved, so the voice is not the person's own."""
    a = tmp + '_o_in.wav'; b = tmp + '_o_out.wav'
    sf.write(a, x, sr, subtype='FLOAT')
    ff(['-i', a, '-af', f'highpass=f=260,lowpass=f=3600,rubberband=pitch={pitch}:formant=shifted,'
        'acompressor=threshold=0.05:ratio=4:attack=5:release=120:makeup=2', '-ar', str(sr), '-c:a', 'pcm_f32le', b])
    y, _ = sf.read(b, dtype='float32')
    n = len(x)
    y = y[:n] if len(y) >= n else np.concatenate([y, np.zeros(n - len(y), np.float32)])
    return y


def room_tone(t_lo, t_hi, sr=48000, dur=0.7):
    """Quietest stretch near the pieces, for the floor under joins."""
    x, sr = rd(A48, t_lo, t_hi)
    d, tt = env_db(x, sr, hop=0.05, win=dur)
    i = int(np.argmin(d)); a = int((tt[i] - dur / 2) * sr); a = max(0, a)
    return x[a:a + int(dur * sr)].copy(), float(d[i])


def loop_tone(tone, n, sr, xf=0.08):
    k = int(xf * sr); L = len(tone)
    out = np.zeros(n + L, np.float32); pos = 0; first = True
    w_in = np.linspace(0, 1, k, dtype=np.float32); w_out = 1 - w_in
    while pos < n:
        seg = tone.copy()
        if not first: seg[:k] *= w_in
        seg[-k:] *= w_out
        out[pos:pos + L] += seg
        pos += L - k; first = False
    return out[:n]


def build(pieces, out_wav, gap=0.06, tail=1.6, target_rms=0.07, lufs=-14.0, tp=-2.6, denoise=0.5, tone_range=None, log=print):
    """pieces: [{'id','a','b','who','gap'(after, optional),'gain'(dB, optional)}] in playing order.
       Returns [(id, o0, o1)] in output seconds and writes the finished mono wav at 48 kHz."""
    sr = 48000; tl = []; t = 0.0
    for p in pieces:
        d = p['b'] - p['a']; tl.append((p['id'], t, t + d)); t += d + p.get('gap', gap)
    total = t - pieces[-1].get('gap', gap) + tail
    n = int(total * sr) + 1
    prog = np.zeros(n, np.float32); env = np.zeros(n, np.float32)
    tmp = out_wav[:-4]
    for p, (_, o0, o1) in zip(pieces, tl):
        x, _ = rd(A48, p['a'], p['b']); x = x.copy()
        fi = int(0.012 * sr); fo = int(0.030 * sr)
        e = np.ones(len(x), np.float32); e[:fi] = np.linspace(0, 1, fi); e[-fo:] = np.linspace(1, 0, fo)
        if p.get('who') == 'o':
            x = disguise(x, sr, tmp)
            g = (target_rms * 0.8) / max(1e-5, gated_rms(x, sr))
        else:
            g = target_rms / max(1e-5, gated_rms(x, sr))
        g *= 10 ** (p.get('gain', 0.0) / 20)
        g = min(g, 12.0)
        i0 = int(o0 * sr)
        prog[i0:i0 + len(x)] += x * e * g; env[i0:i0 + len(x)] = np.maximum(env[i0:i0 + len(x)], e)
        p['_g'] = 20 * np.log10(g)
    lo = tone_range[0] if tone_range else min(p['a'] for p in pieces) - 20
    hi = tone_range[1] if tone_range else max(p['b'] for p in pieces) + 20
    tone, tdb = room_tone(lo, hi, sr)
    gm = float(np.median([10 ** (p['_g'] / 20) for p in pieces if p.get('who') != 'o'] or [1.0]))
    bed = loop_tone(tone, n, sr) * gm
    fade = np.ones(n, np.float32); k = int(0.5 * sr); fade[-k:] = np.linspace(1, 0, k)
    mix = (prog + bed * (1 - env)) * fade
    raw = tmp + '_raw.wav'; sf.write(raw, mix, sr, subtype='FLOAT')
    chain = ['highpass=f=75']
    if denoise > 0 and os.path.exists(RNN): chain.append(f'arnndn=m={RNN}:mix={denoise}')
    chain += ['equalizer=f=230:t=q:w=1.0:g=-2', 'equalizer=f=3300:t=q:w=1.1:g=2.5', 'equalizer=f=9000:t=q:w=0.8:g=1.5',
              'acompressor=threshold=0.07:ratio=3:attack=6:release=140:makeup=1.6', 'alimiter=limit=0.9:level=false']
    mid = tmp + '_mid.wav'
    ff(['-i', raw, '-af', ','.join(chain), '-ar', str(sr), '-c:a', 'pcm_f32le', mid])
    I, TP = measure(mid)
    g = lufs - I
    ff(['-i', mid, '-af', f'volume={g:.2f}dB,alimiter=limit={10 ** (tp / 20):.4f}:level=false:attack=3:release=60',
        '-ar', str(sr), '-c:a', 'pcm_s24le', out_wav])
    I2, TP2 = measure(out_wav)
    if abs(I2 - lufs) > 0.35:    # the limiter took some back: one more pass
        g2 = lufs - I2; cur = out_wav[:-4] + '_p.wav'; os.replace(out_wav, cur)
        ff(['-i', cur, '-af', f'volume={g2:.2f}dB,alimiter=limit={10 ** (tp / 20):.4f}:level=false:attack=3:release=60',
            '-ar', str(sr), '-c:a', 'pcm_s24le', out_wav]); os.remove(cur)
        I2, TP2 = measure(out_wav)
    log(f'audio {os.path.basename(out_wav)}: {total:.2f}s  loudness {I2:.1f} LUFS  true peak {TP2:.1f} dBTP  room tone {tdb:.0f} dB')
    for f in (raw, mid, tmp + '_o_in.wav', tmp + '_o_out.wav'):
        if os.path.exists(f): os.remove(f)
    return tl, total


def measure(path):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind('Summary:'):]
    I = float(re.search(r'I:\s*(-?[\d.]+) LUFS', s).group(1))
    m = re.search(r'Peak:\s*(-?[\d.]+) dBFS', s)
    return I, float(m.group(1)) if m else 0.0
