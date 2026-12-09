# al.py : sound for a street interview reel. A known line is aligned to its stretch of a source (wav2vec2 CTC),
# each piece is cut in the quiet beside its first and last word, pieces are levelled and joined over room tone,
# clips and effects are laid in at their times, and the result is brought to a target loudness and measured.
import os, re, json, subprocess, hashlib
import numpy as np, soundfile as sf

E = os.path.dirname(os.path.abspath(__file__))
C = os.environ.get('REEL_HOME') or os.path.dirname(E)          # the job folder: <job>/eng holds this code
WORK = C + '/work'
MD = os.environ.get('REEL_W2V') or C + '/models/w2v'           # wav2vec2 CTC as ONNX: model.onnx and vocab.json
CACHE = E + '/cache'; os.makedirs(CACHE, exist_ok=True)
RNN = os.environ.get('REEL_RNN') or C + '/models/sh.rnnn'      # rnnoise model for the denoise step (left out if missing)
SRCS = {}          # name -> dict(path, a48, a16)
_M = {}


def ff(args):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(r.stderr[-800:])
    return r


def add_src(name, path):
    """Register a source file and write its sound once: mono, 48 kHz and 16 kHz, on the file's own timeline."""
    os.makedirs(WORK, exist_ok=True)
    a48 = f'{WORK}/{name}_a48.wav'; a16 = f'{WORK}/{name}_a16.wav'
    if not os.path.exists(a48) or os.path.getmtime(a48) < os.path.getmtime(path):
        ff(['-i', path, '-vn', '-sn', '-map', '0:a:0', '-af', 'aresample=async=1:first_pts=0', '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le', a48])
        ff(['-i', a48, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', a16])
    SRCS[name] = dict(path=path, a48=a48, a16=a16)
    return SRCS[name]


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
    x, _ = sf.read(path, start=a, frames=max(0, b - a), dtype='float32', always_2d=False)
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


def align(t0, t1, text, src='raw'):
    """Word times (seconds in the source) for text, which must be what is said between t0 and t1."""
    key = hashlib.md5(f'{src}|{t0:.3f}|{t1:.3f}|{text}'.encode()).hexdigest()[:16]
    cp = f'{CACHE}/al_{key}.json'
    if os.path.exists(cp): return json.load(open(cp))
    toks = parse(text)
    x, sr = rd(SRCS[src]['a16'], t0, t1)
    x = (x - x.mean()) / np.sqrt(x.var() + 1e-7)
    S, V, iname = model()
    lg = S.run(None, {iname: x[None, :].astype(np.float32)})[0][0]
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


def edges(first_s, last_e, lead=0.22, tail=0.45, force=(None, None), src='raw'):
    """Cut points for a piece: the quietest point just before its first word, and the first quiet point after its last."""
    base = max(0.0, first_s - 0.35)
    x, sr = rd(SRCS[src]['a48'], base, last_e + tail + 0.2)
    d, tt = env_db(x, sr); tt = tt + base
    m = (tt >= first_s - lead) & (tt <= first_s + 0.012)
    if not m.any(): m = tt <= first_s + 0.012
    i = int(np.argmin(np.where(m, d, 1e9))); a = float(tt[i])
    m2 = (tt >= last_e - 0.01) & (tt <= last_e + tail)
    if not m2.any(): m2 = tt >= last_e - 0.05
    dd = np.where(m2, d, 1e9); floor = float(dd.min())
    j = int(np.argmax(m2 & (d <= floor + 4.0))); b = float(tt[j]) + 0.03
    if force[0] is not None: a = force[0]
    if force[1] is not None: b = force[1]
    la = float(np.interp(a, tt, d)); lb = float(np.interp(b, tt, d))
    w = (tt >= first_s) & (tt <= last_e)
    pk = float(d[w].max()) if w.any() else 0.0
    return a, b, la, lb, pk


def gated_rms(x, sr):
    if len(x) < int(0.06 * sr): return float(np.sqrt(np.mean(x ** 2)) + 1e-6)
    d, _ = env_db(x, sr, hop=0.01, win=0.05)
    lin = 10 ** (d / 20)
    g = lin[d > d.max() - 30]
    return float(np.sqrt(np.mean(g ** 2))) if len(g) else 1e-4


def room_tone(t_lo, t_hi, src='raw', sr=48000, dur=0.7):
    """Quietest stretch near the pieces, for the floor under joins."""
    x, sr = rd(SRCS[src]['a48'], max(0, t_lo), t_hi)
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


def build(pieces, out_wav, gap=0.06, tail=1.6, target_rms=0.07, lufs=-14.0, tp=-2.6, denoise=0.5, tone_range=None, tone_src='raw',
          extras=(), lead_in=0.0, log=print):
    """pieces: [{'id','src','a','b','who','gap'(after),'gain'(dB),'lift'([(ta, tb, dB)] in source seconds),'mute','gmax','wordless'}] in playing order.
       Each spoken piece is levelled on its own. A piece with no words has nothing to level on: it takes the gain of the nearest spoken
       piece of its source (none if there is no such piece), unless it sets 'gmax' itself.
       extras: [{'t': output seconds, 'x': mono float array at 48 kHz, 'gain': dB}] laid over the levelled voice (clips, effects).
       Returns [(id, o0, o1)] in output seconds and writes the finished mono wav at 48 kHz."""
    sr = 48000; tl = []; t = lead_in
    for p in pieces:
        d = p['b'] - p['a']; tl.append((p['id'], t, t + d)); t += d + p.get('gap', gap)
    total = t - pieces[-1].get('gap', gap) + tail
    n = int(total * sr) + 1
    prog = np.zeros(n, np.float32); env = np.zeros(n, np.float32)
    tmp = out_wav[:-4]
    gains = []; later = []

    def lay(p, x, e, g, o0):
        g *= 10 ** (p.get('gain', 0.0) / 20)
        i0 = int(o0 * sr); m = min(len(x), n - i0)
        prog[i0:i0 + m] += (x * e * g)[:m]; env[i0:i0 + m] = np.maximum(env[i0:i0 + m], e[:m])
        p['_g'] = 20 * np.log10(g)
        if p.get('src', 'raw') == tone_src: gains.append(g)

    for k, (p, (_, o0, o1)) in enumerate(zip(pieces, tl)):
        if p.get('mute'): continue
        x, _ = rd(SRCS[p.get('src', 'raw')]['a48'], p['a'], p['b']); x = x.copy()
        if len(x) < 64: continue
        for (ta, tb, db) in p.get('lift', []):          # a quiet reply inside a piece: lifted on its own, with short ramps
            i0 = max(0, int((ta - p['a']) * sr)); i1 = min(len(x), int((tb - p['a']) * sr))
            if i1 - i0 < 32: continue
            g_ = np.full(i1 - i0, 10 ** (db / 20), np.float32); r = min(int(0.02 * sr), (i1 - i0) // 2)
            g_[:r] = np.linspace(1, g_[0], r); g_[-r:] = np.linspace(g_[0], 1, r)
            x[i0:i1] *= g_
        fi = min(int(p.get('fin', 0.012) * sr), len(x) // 2); fo = min(int(p.get('fout', 0.030) * sr), len(x) // 2)
        e = np.ones(len(x), np.float32); e[:fi] = np.linspace(0, 1, fi); e[-fo:] = np.linspace(1, 0, fo)
        if p.get('wordless') and p.get('gmax') is None:       # nothing spoken to level on: levelled alone, its noise would come up to voice level
            later.append((k, p, x, e, o0)); continue
        g = target_rms / max(1e-5, gated_rms(x, sr))
        g = min(g, p.get('gmax') or 12.0)
        p['_lev'] = (k, g)
        lay(p, x, e, g, o0)
    for k, p, x, e, o0 in later:
        near = sorted((abs(k - q['_lev'][0]), q['_lev'][1]) for q in pieces if '_lev' in q and q.get('src', 'raw') == p.get('src', 'raw'))
        g = near[0][1] if near else 1.0
        log(f"  {p['id']}: no words, so it takes the gain of the nearest spoken piece of its source ({20 * np.log10(g):+.1f} dB)")
        lay(p, x, e, g, o0)
    voiced = [p for p in pieces if not p.get('mute') and p.get('src', 'raw') == tone_src]
    if voiced:
        lo = tone_range[0] if tone_range else min(p['a'] for p in voiced) - 20
        hi = tone_range[1] if tone_range else max(p['b'] for p in voiced) + 20
        tone, tdb = room_tone(lo, hi, tone_src, sr)
        gm = float(np.median(gains or [1.0]))
        bed = loop_tone(tone, n, sr) * min(gm, 6.0)
    else:
        bed = np.zeros(n, np.float32); tdb = -99.0
    fade = np.ones(n, np.float32); k = int(0.35 * sr); fade[-k:] = np.linspace(1, 0, k)
    mix = (prog + bed * (1 - env)) * fade
    raw = tmp + '_raw.wav'; sf.write(raw, mix, sr, subtype='FLOAT')
    chain = ['highpass=f=75']
    if denoise > 0 and os.path.exists(RNN): chain.append(f'arnndn=m={RNN}:mix={denoise}')
    chain += ['equalizer=f=230:t=q:w=1.0:g=-2', 'equalizer=f=3300:t=q:w=1.1:g=2.5', 'equalizer=f=9000:t=q:w=0.8:g=1.5',
              'acompressor=threshold=0.07:ratio=3:attack=6:release=140:makeup=1.6', 'alimiter=limit=0.9:level=false']
    mid = tmp + '_mid.wav'
    ff(['-i', raw, '-af', ','.join(chain), '-ar', str(sr), '-c:a', 'pcm_f32le', mid])
    if extras:                                           # clips and effects go in after the voice chain, so the noise reducer never touches them
        y, _ = sf.read(mid, dtype='float32')
        if len(y) < n: y = np.concatenate([y, np.zeros(n - len(y), np.float32)])
        for ex in extras:
            x = np.asarray(ex['x'], np.float32) * 10 ** (ex.get('gain', 0.0) / 20)
            i0 = int(ex['t'] * sr)
            if i0 < 0: x = x[-i0:]; i0 = 0
            m = min(len(x), len(y) - i0)
            if m > 0: y[i0:i0 + m] += x[:m]
        sf.write(mid, y * np.concatenate([fade, np.ones(max(0, len(y) - n), np.float32)])[:len(y)], sr, subtype='FLOAT')
    I, TP = measure(mid)
    g = lufs - I
    ff(['-i', mid, '-af', f'volume={g:.2f}dB,alimiter=limit={10 ** (tp / 20):.4f}:level=false:attack=3:release=60',
        '-ar', str(sr), '-c:a', 'pcm_s24le', out_wav])
    I2, TP2 = measure(out_wav)
    for _ in range(4):           # the limiter takes some back on a loud word: a few more passes from the same clean file
        if abs(I2 - lufs) <= 0.3: break
        g += (lufs - I2)
        ff(['-i', mid, '-af', f'volume={g:.2f}dB,alimiter=limit={10 ** (tp / 20):.4f}:level=false:attack=3:release=60',
            '-ar', str(sr), '-c:a', 'pcm_s24le', out_wav])
        I2, TP2 = measure(out_wav)
    log(f'audio {os.path.basename(out_wav)}: {total:.2f}s  loudness {I2:.1f} LUFS  true peak {TP2:.1f} dBTP  room tone {tdb:.0f} dB')
    for f in (raw, mid):
        if os.path.exists(f): os.remove(f)
    return tl, total


def measure(path):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind('Summary:'):]
    I = float(re.search(r'I:\s*(-?[\d.]+) LUFS', s).group(1))
    m = re.search(r'Peak:\s*(-?[\d.]+) dBFS', s)
    return I, float(m.group(1)) if m else 0.0


# ---- small effects made in code: light, short, never a tune ---------------------------------------------------------
def fx_thud(sr=48000):
    """A soft low knock for an X."""
    n = int(0.22 * sr); t = np.arange(n) / sr
    f = 120 * np.exp(-t * 9) + 46
    ph = 2 * np.pi * np.cumsum(f) / sr
    body = np.sin(ph) * np.exp(-t * 16)
    rs = np.random.RandomState(3); click = rs.randn(n) * np.exp(-t * 260) * 0.25
    x = body + click
    return (x / np.abs(x).max() * 0.9).astype(np.float32)


def fx_ding(sr=48000):
    """Two soft notes going up for a yes."""
    n = int(0.75 * sr); t = np.arange(n) / sr; x = np.zeros(n)
    for k, (f0, st) in enumerate(((880.0, 0.0), (1318.5, 0.09))):
        tt = np.clip(t - st, 0, None); on = (t >= st)
        x += on * (np.sin(2 * np.pi * f0 * tt) + 0.3 * np.sin(2 * np.pi * 2 * f0 * tt)) * np.exp(-tt * 7.5) * np.minimum(1, tt / 0.004)
    return (x / np.abs(x).max() * 0.8).astype(np.float32)


def fx_whoosh(sr=48000, dur=0.42):
    """A short breath of filtered noise for a reveal."""
    from scipy.signal import butter, sosfilt
    n = int(dur * sr); t = np.arange(n) / sr
    rs = np.random.RandomState(5); x = rs.randn(n)
    x = sosfilt(butter(2, [500, 5200], 'bp', fs=sr, output='sos'), x)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2.2
    x = x * env
    return (x / np.abs(x).max() * 0.7).astype(np.float32)


FX = {'thud': fx_thud, 'ding': fx_ding, 'whoosh': fx_whoosh}
