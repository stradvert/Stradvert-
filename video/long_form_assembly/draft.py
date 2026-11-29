# Full frame draft of a long cut: the look a draft has to have before it goes to Ryan.
# Vertical shots are reframed to 16:9 on the faces (reframe.py), the real sound gets word by word captions, each
# voiceover line shows as a narration subtitle with a small chip, plus chapter pills, an ask counter, a wall of tiles,
# a title and an end card. Run in the project folder (project.py and spec.py live there, never in this repo):
#   python3 draft.py plan | audio | caps | track | tiles | stills [ids] | render [ids] | mux
import sys, os, re, json, subprocess, wave, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = os.getcwd()
sys.path.insert(0, B)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as lf            # the planner pieces: words, find, align, pause trimming
import reframe
project = lf.project

FPS, SR, SPF = 30, 48000, 1600
W, H = 1920, 1080
WIN = 608
YEL = (252, 239, 0)
INK = (17, 17, 17)
SRC = lf.SRC
A = lf.A
FONTS = getattr(project, 'FONTS', B + '/fonts')        # Montserrat as ttf (convert the woff2 files with fontTools)
BEDS = getattr(project, 'BEDS', {})                    # {'park': (t0, t1), ...}: where to look for a stretch of clean air
COUNTER = getattr(project, 'COUNTER', None)            # {'after': sync id, 'until_vo': vo id, 'labels': ('ASKED', 'REMEMBERED')}
WALL_VO = getattr(project, 'WALL_VO', None)            # the voiceover line that plays over the wall of tiles
LABEL = getattr(project, 'LABEL', 'DRAFT')


# ================================================================================================= plan
def plan():
    import spec
    words = lf.load_words()
    items = {}
    miss = []
    for it in spec.SEQ:
        if it['k'] == 'sync' and not it.get('t'):
            r = lf.find(words, it['near'], it['first'], it['last'], it['n_after'])
            if r is None:
                miss.append(it['id'])
            else:
                items[it['id']] = r
    AL = lf.run_align(words, items)
    P = []
    chap = label = None
    newch = False
    for it in spec.SEQ:
        k = it['k']
        if k == 'ch':
            chap, label, newch = it['title'], it['label'], True
            continue
        base = dict(ch=chap, chl=label)
        add = []
        if k == 'vo':
            n = round((it.get('dur') or lf.vo_dur(it['text'])) * FPS)
            sh = it['shots']
            per = [n // len(sh)] * len(sh)
            per[-1] += n - sum(per)
            for q, s in enumerate(sh):
                add.append(dict(id=f"{it['id']}.{q + 1}" if len(sh) > 1 else it['id'], kind='vo', vo=it['id'], text=it['text'], src=s[0],
                                f0=round(s[1] * FPS), n=per[q], cy=(s[2] if len(s) > 2 else None), opts=(s[3] if len(s) > 3 else None),
                                gain=it['nat'], note=it.get('note')))
        elif k == 'sync':
            if it.get('t'):
                rng = [(lf.quiet(a_ - 0.04, a_ + 0.05), lf.quiet(b_ - 0.04, b_ + 0.05)) for a_, b_ in it['t']]
                seq = []
            elif it['id'] in items:
                i, j = items[it['id']]
                rng, seq = lf.subranges(words, i, j, AL[it['id']], it['gap'], it['pad'])
            else:
                continue
            bl = [(x['s'] - 0.03, x['e'] + 0.03) for x in seq if it.get('bleep') and lf.norm(x['w']) == lf.norm(it['bleep'])]
            last = None
            for q, (a, b) in enumerate(rng):
                f0, f1 = int(np.floor(a * FPS)), int(np.ceil(b * FPS))
                if last is not None and f0 < last and f0 >= add[-1]['f0']:
                    f0 = last
                if f1 - f0 < 3:
                    continue
                add.append(dict(id=it['id'] + ('' if len(rng) == 1 else 'abcdefghijklmnop'[q]), kind='sync', src=it['src'], f0=f0, n=f1 - f0,
                                cy=it['cy'], opts=it.get('opts'), tin=max(a, f0 / FPS), tout=b, bleeps=bl, gain=1.0, base=it['id'],
                                cap=it.get('cap'), ask=it.get('ask'), text=it.get('cap') or ''))
                last = f1
        elif k in ('nat', 'title'):
            add.append(dict(id=it['id'], kind=k, text=it['text'], src=it['src'], f0=round(it['t0'] * FPS), n=round(it['dur'] * FPS),
                            cy=it['cy'], opts=it.get('opts'), gain=(it['gain'] if k == 'nat' else 0.05), sub=it.get('sub')))
        for a in add:
            a.update(base)
            a['chfirst'] = newch
            newch = False
            P.append(a)
    t = 0
    for i, p in enumerate(P):
        p['i'] = i
        p['at'] = t
        t += p['n']
    json.dump(P, open(B + '/edl.json', 'w'), indent=1)
    cur = None
    c0 = 0
    for p in P:
        if p['ch'] != cur:
            if cur:
                print(f"   == {cur}: {(p['at'] - c0) / FPS:.1f} s")
            cur, c0 = p['ch'], p['at']
    print(f"   == {cur}: {(t - c0) / FPS:.1f} s")
    print('TOTAL', f"{int(t / FPS // 60)}:{t / FPS % 60:04.1f}", 'pieces', len(P), 'missing', miss)
    use = sorted([(p['src'], p['f0'], p['f0'] + p['n'], p['id'], p['kind']) for p in P])
    for a, b in zip(use, use[1:]):
        if a[0] == b[0] and b[1] < a[2] and not (a[4] == 'sync' and b[4] == 'sync'):
            print('  OVERLAP', a[3], b[3], round((a[2] - b[1]) / FPS, 2), 's')


def edl():
    return json.load(open(B + '/edl.json'))


# ================================================================================================= audio
def find_bed(t0, t1, dur=9.0):
    """the stretch between t0 and t1 with the least speech, for an ambience bed"""
    raw = np.memmap(A + 'master48.wav', dtype=np.int16, mode='r', offset=44)
    dn = np.memmap(A + 'master48_dn.wav', dtype=np.int16, mode='r', offset=44)
    best = None
    t = t0
    while t + dur < t1:
        a = int(t * SR)
        x = dn[a + 480:a + int(dur * SR) + 480].astype(np.float32)
        r = raw[a:a + int(dur * SR)].astype(np.float32)
        e = np.sqrt((x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(axis=1))
        er = np.sqrt((r[:len(r) // 4800 * 4800].reshape(-1, 4800) ** 2).mean(axis=1))
        score = float(np.percentile(e, 98)) + 0.3 * float(er.max() - er.min())
        if best is None or score < best[0]:
            best = (score, t)
        t += 1.0
    a = int(best[1] * SR)
    return raw[a:a + int(dur * SR)].astype(np.float32), best[1]


def audio():
    P = edl()
    raw = np.memmap(A + 'master48.wav', dtype=np.int16, mode='r', offset=44)
    dn = np.memmap(A + 'master48_dn.wav', dtype=np.int16, mode='r', offset=44)
    total = sum(p['n'] for p in P) * SPF
    out = np.zeros(total, dtype=np.float32)
    DN = 0.6
    beds = {}
    for name, (a, b) in BEDS.items():
        x, at = find_bed(a, b)
        x = x - x.mean()
        x *= 300.0 / (np.sqrt((x ** 2).mean()) + 1e-6)
        beds[name] = x
        print('bed', name, 'from raw', round(at, 1))
    for p in P:
        a = p['f0'] * SPF
        n = p['n'] * SPF
        x = (1 - DN) * raw[a:a + n].astype(np.float32) + DN * dn[a + 480:a + n + 480].astype(np.float32)
        if len(x) < n:
            x = np.pad(x, (0, n - len(x)))
        g = np.ones(n, dtype=np.float32)
        if p['kind'] == 'sync':
            i0 = max(0, int(round(p['tin'] * SR)) - a)
            i1 = min(n, int(round(p['tout'] * SR)) - a)
            fi, fo = int(0.008 * SR), int(0.014 * SR)
            g[:i0] = 0
            g[i0:i0 + fi] = np.linspace(0, 1, fi)[:max(0, min(fi, n - i0))]
            g[i1:] = 0
            g[max(0, i1 - fo):i1] = np.linspace(1, 0, fo)[-(i1 - max(0, i1 - fo)):]
            s_ = x[i0:i1]
            if len(s_) > 4800:
                bl = np.sqrt((s_[:len(s_) // 2400 * 2400].reshape(-1, 2400) ** 2).mean(axis=1))
                ref = np.sqrt((np.sort(bl)[len(bl) // 2:] ** 2).mean())
                x = x * float(np.clip(2600.0 / (ref + 1e-6), 0.4, 9.0))
            for (b0, b1) in p.get('bleeps') or []:
                j0, j1 = max(0, int(b0 * SR) - a), min(n, int(b1 * SR) - a)
                if j1 - j0 < int(0.03 * SR):
                    continue
                tt = np.arange(j1 - j0) / SR
                r = int(0.006 * SR)
                w = np.ones(j1 - j0)
                w[:r] = np.linspace(0, 1, r)
                w[-r:] = np.linspace(1, 0, r)
                x[j0:j1] = x[j0:j1] * (1 - w) + 1500.0 * np.sin(2 * np.pi * 1000 * tt) * w
            out[p['at'] * SPF:p['at'] * SPF + n] = x * g
        else:
            f = int(0.06 * SR)
            g[:f] = np.linspace(0, 1, f)
            g[-f:] = np.linspace(1, 0, f)
            y = x * g * p['gain']
            if beds and p['kind'] in ('vo', 'title') and p['gain'] < 0.01:  # silent picture: lay a bed of air under the narration
                name = next((k for k, (b0, b1) in BEDS.items() if b0 <= p['f0'] / FPS <= b1), list(BEDS)[-1])
                bed = beds[name]
                o = (p['at'] * SPF) % len(bed)
                idx = (np.arange(n) + o) % len(bed)
                y = y + bed[idx] * g
            out[p['at'] * SPF:p['at'] * SPF + n] = y
    w = wave.open(B + '/mix_raw.wav', 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(np.clip(out, -32000, 32000).astype(np.int16).tobytes())
    w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/mix_raw.wav', '-af',
                    'highpass=f=70,acompressor=threshold=-22dB:ratio=3:attack=6:release=140:makeup=3', '-c:a', 'pcm_s16le', B + '/mix_c.wav'], check=True)
    r = subprocess.run(['ffmpeg', '-nostats', '-i', B + '/mix_c.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1])
    gain = -16.0 - I
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/mix_c.wav', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000',
                    '-ac', '2', '-c:a', 'pcm_s16le', B + '/mix.wav'], check=True)
    r2 = subprocess.run(['ffmpeg', '-nostats', '-i', B + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print('loudness', I, '->', re.findall(r'I:\s+(-?[0-9.]+) LUFS', r2)[-1], 'LUFS, peak', re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', r2)[-1], 'seconds', total / SR)


# ================================================================================================= captions
def groups(P):
    out = []
    cur = None
    for p in P:
        if p['kind'] != 'sync':
            cur = None
            continue
        if cur and cur['base'] == p['base']:
            cur['n'] += p['n']
            cur['parts'].append(p['id'])
        else:
            cur = dict(base=p['base'], at=p['at'], n=p['n'], cap=p.get('cap') or '', ask=p.get('ask'), parts=[p['id']])
            out.append(cur)
    return out


_ctc = None


def ctc_align(x16, wordlist):
    """x16: float mono 16 kHz. wordlist: display words. returns [(start, end)] seconds for each word"""
    global _ctc
    import onnxruntime as ort
    if _ctc is None:
        V = json.load(open(lf.project.ALIGN_MODEL + '/vocab.json'))
        so = ort.SessionOptions()
        so.intra_op_num_threads = 4
        _ctc = (V, ort.InferenceSession(lf.project.ALIGN_MODEL + '/model.onnx', so, providers=['CPUExecutionProvider']))
    V, sess = _ctc
    x = x16.astype(np.float32)
    x = (x - x.mean()) / np.sqrt(x.var() + 1e-7)
    lg = sess.run(None, {sess.get_inputs()[0].name: x[None, :]})[0][0]
    mx = lg.max(1, keepdims=True)
    lp = lg - mx - np.log(np.exp(lg - mx).sum(1, keepdims=True))
    tok, owner = [], []
    for wi, w in enumerate(wordlist):
        chars = [c for c in re.sub(r"[^A-Z']", '', w.upper().replace('’', "'")) if c in V]
        if not chars:
            continue
        if tok:
            tok.append(V['|'])
            owner.append(-1)
        for c in chars:
            tok.append(V[c])
            owner.append(wi)
    T = lp.shape[0]
    S_ = [0]
    for c in tok:
        S_ += [c, 0]
    S_ = np.array(S_)
    N = len(S_)
    NEG = -1e9
    dp = np.full((T, N), NEG)
    bp = np.zeros((T, N), dtype=np.int8)
    dp[0, 0] = lp[0, S_[0]]
    dp[0, 1] = lp[0, S_[1]]
    for t in range(1, T):
        p0 = dp[t - 1]
        p1 = np.concatenate([[NEG], p0[:-1]])
        p2 = np.concatenate([[NEG, NEG], p0[:-2]])
        ok2 = np.zeros(N, bool)
        ok2[2:] = (S_[2:] != 0) & (S_[2:] != S_[:-2])
        p2 = np.where(ok2, p2, NEG)
        st = np.stack([p0, p1, p2])
        k = st.argmax(0)
        dp[t] = st.max(0) + lp[t, S_]
        bp[t] = k
    s = N - 1 if dp[-1, N - 1] >= dp[-1, N - 2] else N - 2
    path = [0] * T
    for t in range(T - 1, -1, -1):
        path[t] = s
        s -= int(bp[t, s])
    fd = (len(x16) / 16000.0) / T
    sp = {}
    for t, s in enumerate(path):
        if s % 2 == 1:
            o = owner[(s - 1) // 2]
            if o >= 0:
                sp.setdefault(o, [t, t])
                sp[o][1] = t
    res = []
    prev = 0.0
    for wi in range(len(wordlist)):
        if wi in sp:
            a, b = sp[wi][0] * fd, (sp[wi][1] + 1) * fd
            prev = b
        else:
            a, b = prev, prev + 0.12
        res.append((a, b))
    return res


def caps():
    import scipy.signal as ss
    P = edl()
    w = wave.open(B + '/mix_raw.wav')
    mix = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    out = []
    for g in groups(P):
        if not g['cap']:
            continue
        t0 = g['at'] / FPS
        x = mix[g['at'] * SPF:(g['at'] + g['n']) * SPF]
        x16 = ss.resample_poly(x, 1, 3)
        ws = g['cap'].split()
        al = ctc_align(x16, ws)
        words = [[wd, round(t0 + a, 3), round(t0 + b, 3)] for wd, (a, b) in zip(ws, al)]
        # caption groups: short, break on sentence ends, long gaps
        cg = []
        cur = []
        for i, (wd, a, b) in enumerate(words):
            cur.append([wd, a, b])
            gap = (words[i + 1][1] - b) if i + 1 < len(words) else 9
            chars = sum(len(c[0]) for c in cur) + len(cur) - 1
            nxt = len(words[i + 1][0]) if i + 1 < len(words) else 0
            if wd[-1] in '.?!' or len(cur) >= 4 or chars + 1 + nxt > 24 or gap > 0.55 or (wd[-1] == ',' and len(cur) >= 3):
                cg.append(cur)
                cur = []
        if cur:
            cg.append(cur)
        end = (g['at'] + g['n']) / FPS
        for i, c in enumerate(cg):
            s = max(t0, c[0][1] - 0.06)
            e = min(end, (cg[i + 1][0][1] - 0.04) if i + 1 < len(cg) else end, c[-1][2] + 0.7)
            out.append(dict(s=round(s, 3), e=round(max(e, s + 0.2), 3), words=c, base=g['base']))
    json.dump(out, open(B + '/caps.json', 'w'))
    print('caption groups', len(out), 'words', sum(len(c['words']) for c in out))


# ================================================================================================= reframing tracks
def hint_top(p):
    cy = 0.3 if p.get('cy') is None else p['cy']
    return float(np.clip(cy * 570 + 675 - 0.45 * WIN, 0, 1920 - WIN))


def track():
    P = edl()
    T = {}
    for p in P:
        if p['src'] != 'V':
            continue
        n = p['n']
        o = p.get('opts') or {}
        if 'pan' in o:
            a, b = o['pan']
            T[p['id']] = [round(a + (b - a) * i / max(1, n - 1), 1) for i in range(n)]
            continue
        if 'fy' in o:
            T[p['id']] = [float(o['fy'])] * n
            continue
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{p['f0'] / FPS:.4f}", '-i', SRC['V'], '-frames:v', str(n), '-vf',
                            'select=not(mod(n\\,3)),scale=360:640', '-vsync', '0', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], capture_output=True)
        fr = np.frombuffer(r.stdout, dtype=np.uint8)
        k = len(fr) // (360 * 640 * 3)
        fr = fr[:k * 360 * 640 * 3].reshape(k, 640, 360, 3)
        tops = [reframe.window_top(reframe.faces(fr[i])) for i in range(k)]
        have = [(i, y) for i, y in enumerate(tops) if y is not None]
        if len(have) < max(1, k // 5):
            T[p['id']] = [hint_top(p)] * n
            p['_tr'] = 'hint'
            continue
        xs = np.array([i for i, _ in have])
        ys = np.array([y for _, y in have])
        full = np.interp(np.arange(k), xs, ys)
        med = np.array([np.median(full[max(0, i - 3):i + 4]) for i in range(k)])
        m = float(np.median(med))
        if np.mean(np.abs(med - m) <= 150) >= 0.9 or o.get('static'):      # a held frame keeps the faces in: do not move
            T[p['id']] = [round(m, 1)] * n
        else:                                                              # follow, slowly
            ker = 19
            pad = np.pad(med, (ker // 2, ker // 2), mode='edge')
            sm = np.convolve(pad, np.ones(ker) / ker, mode='valid')
            v = np.interp(np.arange(n) / 3.0, np.arange(k), sm)
            lim = 240.0 / FPS
            for q in range(1, n):
                v[q] = v[q - 1] + float(np.clip(v[q] - v[q - 1], -lim, lim))
            T[p['id']] = [round(float(x), 1) for x in v]
    json.dump(T, open(B + '/tracks.json', 'w'))
    mv = sum(1 for v in T.values() if max(v) - min(v) > 1)
    print('tracks', len(T), 'moving', mv, 'on hints', sum(1 for p in P if p.get('_tr') == 'hint'))


# ================================================================================================= overlays
_fonts = {}


def F(wt, size):
    k = (wt, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(f'{FONTS}/montserrat-latin-{wt}-normal.ttf', size)
    return _fonts[k]


def shadowed(layer, radius=10, alpha=0.5, dy=5):
    """soft shadow under an RGBA layer"""
    a = layer.split()[3]
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, int(255 * alpha)), (0, dy), a)
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    return Image.alpha_composite(sh, layer)


def to_np(im):
    a = np.asarray(im, dtype=np.float32)
    return a[..., [2, 1, 0]].copy(), (a[..., 3:4] / 255.0).copy()


_cache = {}


def cap_img(gi, k, words):
    key = ('cap', gi, k)
    if key in _cache:
        return _cache[key]
    f = F(800, 58)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    ws = [w for w, _, _ in words]
    wid = [d0.textlength(w, font=f) for w in ws]
    padx, gap = 15, 3
    tw = sum(wid) + len(ws) * 2 * padx + (len(ws) - 1) * gap
    hh = 92
    im = Image.new('RGBA', (int(tw) + 60, hh + 50), (0, 0, 0, 0))
    txt = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    x = 30
    for i, w in enumerate(ws):
        if i == k:
            d.rounded_rectangle([x, 20, x + wid[i] + 2 * padx, 20 + hh], 16, fill=YEL + (255,))
            d.text((x + padx, 20 + 9), w, font=f, fill=INK + (255,))
        else:
            d.text((x + padx, 20 + 9), w, font=f, fill=(255, 255, 255, 255))
        x += wid[i] + 2 * padx + gap
    im = shadowed(txt, 9, 0.6, 4)
    _cache[key] = to_np(im)
    return _cache[key]


def pill_img(key, text, wt=700, size=34, fg=INK, bg=(255, 255, 255), alpha=255, padx=30, pady=16, radius=40, chip=None):
    if key in _cache:
        return _cache[key]
    f = F(wt, size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = d0.textlength(text, font=f)
    cw = 0
    if chip:
        cf = F(800, int(size * 0.62))
        cw = d0.textlength(chip, font=cf) + 22 + 14
    w = int(tw + cw + 2 * padx)
    h = int(size * 1.25 + 2 * pady)
    lay = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([30, 24, 30 + w, 24 + h], min(radius, h // 2), fill=bg + (alpha,))
    x = 30 + padx
    if chip:
        ch_h = int(size * 0.62 * 1.5)
        cy0 = 24 + (h - ch_h) // 2
        d.rounded_rectangle([x, cy0, x + cw - 14, cy0 + ch_h], 9, fill=YEL + (255,))
        d.text((x + 11, cy0 + int(ch_h * 0.14)), chip, font=cf, fill=INK + (255,))
        x += cw
    d.text((x, 24 + pady + int(size * 0.02)), text, font=f, fill=fg + (255,))
    im = shadowed(lay, 12, 0.35, 8)
    _cache[key] = to_np(im)
    return _cache[key]


def badge_img(kind):
    key = ('badge', kind)
    if key in _cache:
        return _cache[key]
    s = 92
    lay = Image.new('RGBA', (s + 40, s + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    col = {'no': (235, 64, 52), 'yes': (46, 204, 113), 'name': (150, 150, 150)}[kind]
    d.ellipse([20, 20, 20 + s, 20 + s], fill=col + (255,))
    c = 20 + s // 2
    if kind == 'no':
        d.line([c - 20, c - 20, c + 20, c + 20], fill=(255, 255, 255, 255), width=11)
        d.line([c - 20, c + 20, c + 20, c - 20], fill=(255, 255, 255, 255), width=11)
    elif kind == 'yes':
        d.line([c - 24, c + 2, c - 6, c + 20, c + 26, c - 18], fill=(255, 255, 255, 255), width=11, joint='curve')
    else:
        d.line([c - 20, c, c + 20, c], fill=(255, 255, 255, 255), width=11)
    _cache[key] = to_np(shadowed(lay, 10, 0.4, 6))
    return _cache[key]


def title_img(key, lines, size=96, hi=None):
    if key in _cache:
        return _cache[key]
    f = F(800, size)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    lh = int(size * 1.22)
    y = H // 2 - lh * len(lines) // 2
    for ln in lines:
        tw = d.textlength(ln, font=f)
        x = W / 2 - tw / 2
        if hi and hi in ln:
            pre = ln[:ln.index(hi)]
            x0 = x + d.textlength(pre, font=f)
            d.rounded_rectangle([x0 - 16, y - 2, x0 + d.textlength(hi, font=f) + 16, y + lh - 6], 18, fill=YEL + (255,))
            d.text((x, y + 4), pre, font=f, fill=(255, 255, 255, 255))
            d.text((x0, y + 4), hi, font=f, fill=INK + (255,))
            d.text((x0 + d.textlength(hi, font=f), y + 4), ln[ln.index(hi) + len(hi):], font=f, fill=(255, 255, 255, 255))
        else:
            d.text((x, y + 4), ln, font=f, fill=(255, 255, 255, 255))
        y += lh
    _cache[key] = to_np(shadowed(lay, 14, 0.55, 6))
    return _cache[key]


def blend(fr, ov, x, y, op=1.0):
    rgb, a = ov
    h, w = rgb.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r = rgb[y0 - y:y1 - y, x0 - x:x1 - x]
    al = a[y0 - y:y1 - y, x0 - x:x1 - x] * op
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = (reg * (1 - al) + r * al).astype(np.uint8)


def ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def split_phrases(text, maxc=50):
    parts = re.split(r'(?<=[.?!:])\s+', text.strip())
    out = []
    for p in parts:
        while len(p) > maxc:
            cut = p.rfind(', ', 0, maxc)
            cut = cut + 1 if cut > 12 else p.rfind(' ', 0, maxc)
            out.append(p[:cut].strip())
            p = p[cut:].strip()
        out.append(p)
    return [o for o in out if o]


class Timeline:
    def __init__(self):
        P = edl()
        self.P = P
        self.caps = json.load(open(B + '/caps.json')) if os.path.exists(B + '/caps.json') else []
        self.nar = []                  # narration subtitles for voiceover lines
        seen = {}
        for p in P:
            if p['kind'] == 'vo':
                seen.setdefault(p['vo'], [p['at'], p['at'] + p['n'], p['text'], p.get('note')])
                seen[p['vo']][1] = p['at'] + p['n']
        for vid, (a, b, text, note) in seen.items():
            ph = split_phrases(text)
            tot = sum(len(x.split()) + 1.2 for x in ph)
            t = a / FPS
            for x in ph:
                d = (b - a) / FPS * (len(x.split()) + 1.2) / tot
                self.nar.append(dict(s=t + 0.03, e=t + d - 0.03, text=x, vo=vid, note=note))
                t += d
        self.chap = [dict(s=p['at'] / FPS + 0.2, e=p['at'] / FPS + 3.4, text=p['chl']) for p in P if p.get('chfirst') and p.get('chl')]
        self.asks = []
        gs = groups(P)
        c_from = c_to = None
        asked = yes = 0
        for g in gs:
            if COUNTER and g['base'] == COUNTER['after']:
                c_from = (g['at'] + g['n']) / FPS
            if g.get('ask'):
                asked += 1
                yes += 1 if g['ask'] == 'yes' else 0
                when = (g['at'] + g['n']) / FPS - (0.35 if g['ask'] != 'yes' else 0.6 * g['n'] / FPS)
                self.asks.append(dict(t=when, kind=g['ask'], asked=asked, yes=yes))
        last24 = [p for p in P if COUNTER and p.get('vo') == COUNTER['until_vo']]
        c_to = (last24[-1]['at'] + last24[-1]['n']) / FPS if last24 else None
        self.counter = (c_from, c_to)
        self.tiles = json.load(open(B + '/tiles/meta.json')) if os.path.exists(B + '/tiles/meta.json') else []

    def draw(self, fr, t, p):
        # title and end cards
        if p['kind'] == 'title':
            u = (t - p['at'] / FPS)
            fr[:] = (fr.astype(np.float32) * (1 - 0.42 * ease(u / 0.3))).astype(np.uint8)
            if p['id'] == 'END':
                ep = pill_img(('end',), p['text'], 700, 70, padx=64, pady=28, radius=70)
                blend(fr, ep, W / 2 - ep[0].shape[1] / 2, H / 2 - 90, ease(u / 0.35))
            else:                                       # title text: lines split with "|", the highlighted word in sub
                blend(fr, title_img(('title', p['id']), p['text'].split('|'), 100, p.get('sub')), 0, 0, ease(u / 0.3))
        # the wall: every ask as a tile
        if WALL_VO and p.get('vo') == WALL_VO and self.tiles:
            u = t - p['at'] / FPS
            fr[:] = (fr.astype(np.float32) * (1 - 0.80 * ease(u / 0.25))).astype(np.uint8)
            for i, kind in enumerate(self.tiles):
                ti = 0.30 + i * 0.105
                if u < ti:
                    continue
                a = ease((u - ti) / 0.2)
                row, col = (i // 7, i % 7)
                n_row = min(7, len(self.tiles) - row * 7)
                x0 = (W - (n_row * 232 + (n_row - 1) * 18)) / 2
                blend(fr, tile_img(i, kind), x0 + col * 250 - 20, 250 + row * 150 - 20 + (1 - a) * 18, a)
        # chapter pill
        for c in self.chap:
            if c['s'] <= t < c['e']:
                u = ease((t - c['s']) / 0.35) * (1 - ease((t - (c['e'] - 0.3)) / 0.3))
                blend(fr, pill_img(('ch', c['text']), c['text'], 800, 36, padx=34, pady=18), 40 + (u - 1) * 60, 34, u)
        # counter
        if self.counter[0] and self.counter[0] <= t < self.counter[1]:
            asked = yes = 0
            flash = None
            for a in self.asks:
                if a['t'] <= t:
                    asked, yes = a['asked'], a['yes']
                    if t - a['t'] < 0.8:
                        flash = (a['kind'], t - a['t'])
            u = ease((t - self.counter[0]) / 0.35)
            p1 = pill_img(('asked', asked), f"{COUNTER['labels'][0]}  {asked}", 800, 34, padx=30, pady=16)
            p2 = pill_img(('yes', yes), f"{COUNTER['labels'][1]}  {yes}", 800, 34, fg=INK if yes else (255, 255, 255), bg=YEL if yes else INK, alpha=255 if yes else 220, padx=30, pady=16)
            x2 = W - 40 - p2[0].shape[1] + 30
            x1 = x2 - p1[0].shape[1] + 44
            blend(fr, p1, x1, 34, u)
            blend(fr, p2, x2, 34, u)
            if flash:
                k, dt = flash
                s = ease(dt / 0.18) * (1 - ease((dt - 0.6) / 0.2))
                blend(fr, badge_img(k), x1 - 118, 22 + (1 - ease(dt / 0.18)) * 18, s)
        # captions on the real sound, or the narration line
        done = False
        for gi, c in enumerate(self.caps):
            if c['s'] <= t < c['e']:
                k = 0
                for i, wd in enumerate(c['words']):
                    if t >= wd[1] - 0.04:
                        k = i
                ov = cap_img(gi, k, c['words'])
                u = ease((t - c['s']) / 0.10)
                blend(fr, ov, W / 2 - ov[0].shape[1] / 2, 868 + (1 - u) * 14, 0.35 + 0.65 * u)
                done = True
                break
        if not done:
            for nx in self.nar:
                if nx['s'] <= t < nx['e']:
                    ov = pill_img(('nar', nx['text']), nx['text'], 600, 40, fg=(255, 255, 255), bg=INK, alpha=222, padx=30, pady=16, radius=34, chip='VOICEOVER')
                    u = ease((t - nx['s']) / 0.14)
                    blend(fr, ov, W / 2 - ov[0].shape[1] / 2, 890 + (1 - u) * 12, u)
                    if nx.get('note'):
                        nv = pill_img(('note', nx['note']), nx['note'].upper(), 700, 26, fg=INK, bg=YEL, padx=22, pady=10, radius=24)
                        blend(fr, nv, W / 2 - nv[0].shape[1] / 2, 812, u)
                    break
        st = p['f0'] / FPS + (t - p['at'] / FPS)
        mk = pill_img(('mk', int(st)), f'{LABEL}   raw {int(st // 60)}:{int(st % 60):02d}', 600, 20, fg=(255, 255, 255), bg=INK, alpha=110, padx=14, pady=8, radius=18)
        blend(fr, mk, W - mk[0].shape[1] + 10, H - mk[0].shape[0] + 14, 0.8)


# ================================================================================================= frames
def decode(p, start=None, count=None):
    t = (p['f0'] if start is None else start) / FPS
    n = p['n'] if count is None else count
    if p['src'] == 'V':
        vf = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24'
        size = (1080, 1920)
    else:
        vf = 'scale=1920:1080:flags=bicubic:in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24'
        size = (1920, 1080)
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t:.4f}', '-i', SRC[p['src']], '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', '-'],
                          stdout=subprocess.PIPE, bufsize=10 ** 8)
    return pr, size


def frame_out(p, raw, i, tracks):
    if p['src'] == 'V':
        tr = tracks[p['id']]
        y = int(round(tr[min(i, len(tr) - 1)]))
        y = max(0, min(1920 - WIN, y))
        fr = cv2.resize(raw[y:y + WIN], (W, H), interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(fr, (0, 0), 1.2)
        fr = cv2.addWeighted(fr, 1.32, bl, -0.32, 0)
    else:
        fr = raw.copy()
    return fr


def render_piece(i):
    P = TL.P
    p = P[i]
    out = f'{B}/seg/{i:04d}.mp4'
    pr, size = decode(p)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast',
                            '-crf', '18', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                            '-an', out], stdin=subprocess.PIPE)
    nb = size[0] * size[1] * 3
    last = None
    for k in range(p['n']):
        buf = pr.stdout.read(nb)
        if len(buf) < nb:
            raw = last
        else:
            raw = np.frombuffer(buf, dtype=np.uint8).reshape(size[1], size[0], 3)
            last = raw
        fr = frame_out(p, raw, k, TR)
        TL.draw(fr, (p['at'] + k) / FPS, p)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    enc.wait()
    pr.wait()
    return i


def still(i, path):
    p = TL.P[i]
    mid = p['n'] // 2
    pr, size = decode(p, p['f0'] + mid, 1)
    raw = np.frombuffer(pr.stdout.read(size[0] * size[1] * 3), dtype=np.uint8).reshape(size[1], size[0], 3)
    pr.wait()
    fr = frame_out(p, raw, mid, TR)
    TL.draw(fr, (p['at'] + mid) / FPS, p)
    cv2.imwrite(path, fr, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return path


def stills(ids):
    os.makedirs(B + '/st', exist_ok=True)
    sel = [p for p in TL.P if not ids or p['id'] in ids or p['id'].split('.')[0] in ids or p.get('base') in ids]
    from multiprocessing import Pool
    with Pool(4) as pool:
        pool.starmap(still, [(p['i'], f"{B}/st/{p['i']:04d}.jpg") for p in sel])
    cols, tw, th = 5, 640, 360
    for s in range(0, len(sel), 30):
        grp = sel[s:s + 30]
        sh = np.zeros((((len(grp) + cols - 1) // cols) * th, cols * tw, 3), np.uint8)
        for k, p in enumerate(grp):
            im = cv2.resize(cv2.imread(f"{B}/st/{p['i']:04d}.jpg"), (tw, th), interpolation=cv2.INTER_AREA)
            cv2.putText(im, p['id'], (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            sh[(k // cols) * th:(k // cols + 1) * th, (k % cols) * tw:(k % cols + 1) * tw] = im
        cv2.imwrite(f"{B}/st/sheet_{s // 30:02d}.jpg", sh, [cv2.IMWRITE_JPEG_QUALITY, 82])
        print(f"{B}/st/sheet_{s // 30:02d}.jpg", [p['id'] for p in grp])


def tiles():
    """one clean 16:9 still per ask, for the wall of tiles"""
    P = edl()
    TRK = json.load(open(B + '/tracks.json'))
    os.makedirs(B + '/tiles', exist_ok=True)
    meta = []
    for g in groups(P):
        if not g.get('ask'):
            continue
        parts = [p for p in P if p['id'] in g['parts']]
        p = max(parts, key=lambda x: x['n'])
        k = int(p['n'] * 0.6)
        pr, size = decode(p, p['f0'] + k, 1)
        raw = np.frombuffer(pr.stdout.read(size[0] * size[1] * 3), dtype=np.uint8).reshape(size[1], size[0], 3)
        pr.wait()
        fr = frame_out(p, raw, k, TRK)
        cv2.imwrite(f"{B}/tiles/{len(meta):02d}.jpg", cv2.resize(fr, (232, 130), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
        meta.append(g['ask'])
    json.dump(meta, open(B + '/tiles/meta.json', 'w'))
    print('tiles', len(meta), meta)


def tile_img(i, kind):
    key = ('tile', i)
    if key in _cache:
        return _cache[key]
    from PIL import ImageEnhance
    im = Image.open(f'{B}/tiles/{i:02d}.jpg').convert('RGB')
    if kind != 'yes':                                  # the no's sit back, the yeses stay in colour
        im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.25)).enhance(0.62)
    w, h = im.size
    lay = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], 14, fill=255)
    lay.paste(im, (20, 20), mask)
    d = ImageDraw.Draw(lay)
    col = {'no': (235, 64, 52), 'yes': (46, 204, 113), 'name': (150, 150, 150)}[kind]
    if kind == 'yes':
        d.rounded_rectangle([18, 18, 22 + w, 22 + h], 16, outline=YEL + (255,), width=6)
    c = (20 + w - 26, 20 + h - 26)
    d.ellipse([c[0] - 20, c[1] - 20, c[0] + 20, c[1] + 20], fill=col + (255,))
    if kind == 'no':
        d.line([c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8], fill=(255, 255, 255, 255), width=5)
        d.line([c[0] - 8, c[1] + 8, c[0] + 8, c[1] - 8], fill=(255, 255, 255, 255), width=5)
    elif kind == 'yes':
        d.line([c[0] - 10, c[1] + 1, c[0] - 3, c[1] + 8, c[0] + 10, c[1] - 7], fill=(255, 255, 255, 255), width=5, joint='curve')
    else:
        d.line([c[0] - 8, c[1], c[0] + 8, c[1]], fill=(255, 255, 255, 255), width=5)
    f = F(800, 22)
    d.rounded_rectangle([28, 28, 28 + 38, 28 + 30], 9, fill=(255, 255, 255, 235))
    tw = d.textlength(str(i + 1), font=f)
    d.text((28 + 19 - tw / 2, 30), str(i + 1), font=f, fill=INK + (255,))
    _cache[key] = to_np(shadowed(lay, 8, 0.45, 5))
    return _cache[key]


def render(ids):
    os.makedirs(B + '/seg', exist_ok=True)
    sel = [p['i'] for p in TL.P if not ids or p['id'] in ids or p.get('base') in ids]
    from multiprocessing import Pool
    with Pool(4) as pool:
        for k, _ in enumerate(pool.imap_unordered(render_piece, sel)):
            if k % 20 == 0:
                print('rendered', k, 'of', len(sel), flush=True)
    with open(B + '/concat.txt', 'w') as f:
        for p in TL.P:
            f.write(f"file 'seg/{p['i']:04d}.mp4'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + '/concat.txt', '-c', 'copy', B + '/video.mp4'], check=True)
    print('video done')


def mux():
    out = B + '/draft_1080.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/video.mp4', '-i', B + '/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-shortest', out], check=True)
    print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')


if __name__ == '__main__':
    cmd = sys.argv[1]
    ids = set(sys.argv[2:]) or None
    if cmd == 'plan':
        plan()
    elif cmd == 'audio':
        audio()
    elif cmd == 'caps':
        caps()
    elif cmd == 'track':
        track()
    elif cmd == 'mux':
        mux()
    elif cmd == 'tiles':
        tiles()
    else:
        TL = Timeline()
        TR = json.load(open(B + '/tracks.json'))
        if cmd == 'stills':
            stills(ids)
        elif cmd == 'render':
            render(ids)
