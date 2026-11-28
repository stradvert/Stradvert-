# Rough assembly for a long cut from one raw: find and snap the cuts, guide overlays, video pieces, audio, mux.
#   python3 build.py plan [-q] | ov | stills [ids] | video [ids] | audio | mux      (run in the project folder)
# The project folder holds project.py (where the footage is) and spec.py (the sequence). Neither lives in this repo.
import sys, os, re, json, subprocess, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np

B = os.getcwd()
sys.path.insert(0, B)
import project            # see project.example.py

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = project.SRC          # {'V': vertical export, 'W': widescreen export}
A = project.AUDIO          # folder with master48.wav, master48_dn.wav, master16.wav
FPS = 30
SR = 48000
SPF = SR // FPS
WPS = getattr(project, 'WPS', 2.75)   # words per second for a voiceover placeholder
PANEL_W, PANEL_H = 864, 1080          # 4:5 picture panel on the left, guide column on the right
CROP_H = 1350
LABEL = getattr(project, 'LABEL', 'ROUGH ASSEMBLY, not for posting')


def norm(w):
    return re.sub(r"[^a-z0-9]", '', w.lower())


def load_words():
    """project.WORDS = [(transcript.json, None), (redo.json, (t0, t1)), ...]: a later file replaces words inside its range"""
    ws = []
    for path, rng in project.WORDS:
        T = json.load(open(path))
        new = [w for s in T for w in s['w']]
        if rng:
            ws = [w for w in ws if not (rng[0] <= w[1] <= rng[1])]
            new = [w for w in new if rng[0] <= w[1] <= rng[1]]
        ws += new
    ws.sort(key=lambda w: w[1])
    return [(norm(w[0]), float(w[1]), float(w[2]), w[0]) for w in ws if norm(w[0])]


def find(words, near, first, last, n_after=0):
    f = [norm(x) for x in first.split()]
    l = [norm(x) for x in last.split()]
    toks = [w[0] for w in words]
    cands = [i for i in range(len(toks) - len(f)) if toks[i:i + len(f)] == f and abs(words[i][1] - near) < 30]
    if not cands:
        return None
    i = min(cands, key=lambda i: abs(words[i][1] - near))
    j = None
    for k in range(i, min(len(toks) - len(l) + 1, i + 400)):
        if toks[k:k + len(l)] == l and k + len(l) >= i + len(f):
            j = k + len(l) - 1
            break
    if j is None:
        return None
    j = min(len(words) - 1, j + n_after)
    return i, j


_env = None


def env():
    """10 ms loudness of the master, cached"""
    global _env
    if _env is None:
        p = A + 'env10.npy'
        if os.path.exists(p):
            _env = np.load(p)
        else:
            m = np.memmap(A + 'master48.wav', dtype=np.int16, mode='r', offset=44)
            n = len(m) // 480
            out = np.zeros(n, dtype=np.float32)
            step = 480 * 6000
            for a in range(0, n * 480, step):
                x = np.asarray(m[a:min(a + step, n * 480)], dtype=np.float32)
                out[a // 480:a // 480 + len(x) // 480] = np.sqrt((x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(axis=1))
            np.save(p, out)
            _env = out
    return _env


def quiet(t0, t1):
    """time of the quietest 30 ms between t0 and t1"""
    e = env()
    a, b = max(0, int(t0 * 100)), min(len(e) - 3, int(t1 * 100))
    if b <= a:
        return t0
    sm = e[a:b] + e[a + 1:b + 1] + e[a + 2:b + 2]
    return (a + int(np.argmin(sm)) + 1.5) / 100.0


def vo_dur(text):
    return max(1.9, len(text.split()) / WPS + 0.55)


NUMS = {'10': 'ten', '15': 'fifteen', '2010': 'twenty ten', '2020': 'twenty twenty', '2006': 'two thousand and six', '21': 'twenty one',
        '31': 'thirty one', '3': 'three', '35': 'thirty five', '42': 'forty two', '60': 'sixty', '30': 'thirty'}


def run_align(words, items):
    """exact word edges for every sync piece, with the repo's CTC aligner. items: {id: (i, j)}"""
    wj = []
    for w in words:
        t = w[3]
        k = re.sub(r"[^0-9]", '', t)
        if k and k == re.sub(r"[^0-9a-zA-Z]", '', t) and k in NUMS:
            t = NUMS[k]
        wj.append({'w': t, 's': w[1], 'e': w[2]})
    spans = [[k, words[i][1] - 0.6, words[j][2] + 0.6] for k, (i, j) in items.items()]
    key = json.dumps(spans, sort_keys=True)
    cache = B + '/align_cache.json'
    if os.path.exists(cache):
        c = json.load(open(cache))
        if c.get('key') == key:
            return c['out']
    json.dump(wj, open(B + '/align_words.json', 'w'))
    json.dump(spans, open(B + '/align_spans.json', 'w'))
    subprocess.run(['python3', HERE + '/../raw_review/align.py', A + 'master16.wav', B + '/align_words.json',
                    B + '/align_spans.json', project.ALIGN_MODEL, B + '/align_out.json'], check=True, stdout=subprocess.DEVNULL)
    out = json.load(open(B + '/align_out.json'))
    json.dump({'key': key, 'out': out}, open(cache, 'w'))
    return out


def subranges(words, i, j, al, gap, pad):
    """in and out on word edges, pauses longer than `gap` cut down, each edge moved to the quietest point nearby"""
    w0, w1 = words[i][1], words[j][1]
    seq = [x for x in al['words'] if w0 - 1e-6 <= x['ws'] <= w1 + 1e-6 and x['e'] > x['s']]
    if not seq:
        return [(words[i][1] - 0.05, words[j][2] + 0.1)], []
    edges = [seq[0]['s'] - 0.07 + pad[0]]
    for a, b in zip(seq, seq[1:]):
        g = b['s'] - a['e']
        if g > gap:
            edges += [a['e'] + min(0.34, g * 0.5), b['s'] - 0.10]
    edges.append(seq[-1]['e'] + 0.15 + pad[1])
    edges = [quiet(t - 0.04, t + 0.05) for t in edges]
    rng = [(edges[k], edges[k + 1]) for k in range(0, len(edges), 2)]
    rng = [r for r in rng if r[1] - r[0] > 0.18]
    return rng, seq


def plan():
    import spec
    words = load_words()
    P = []
    chap = ''
    miss = []
    items = {}
    for it in spec.SEQ:
        if it['k'] == 'sync':
            if it.get('t'):
                continue
            r = find(words, it['near'], it['first'], it['last'], it['n_after'])
            if r is None:
                miss.append(it['id'])
            else:
                items[it['id']] = r
    AL = run_align(words, items)
    for it in spec.SEQ:
        k = it['k']
        if k == 'ch':
            chap = it['title']
            continue
        if k == 'vo':
            d = vo_dur(it['text'])
            n = round(d * FPS)
            sh = it['shots']
            per = [n // len(sh)] * len(sh)
            per[-1] += n - sum(per)
            for q, s in enumerate(sh):
                P.append(dict(id=f"{it['id']}.{q + 1}" if len(sh) > 1 else it['id'], kind='vo', vo=it['id'], text=it['text'],
                              src=s[0], f0=round(s[1] * FPS), n=per[q], cy=(s[2] if len(s) > 2 else None), ch=chap,
                              gain=it['nat'], note=it.get('note'), first=(q == 0)))
        elif k == 'sync':
            if it.get('t'):
                rng = [(quiet(a_ - 0.04, a_ + 0.05), quiet(b_ - 0.04, b_ + 0.05)) for a_, b_ in it['t']]
                seq = []
                heard = '(placed by hand)'
            elif it['id'] not in items:
                continue
            else:
                i, j = items[it['id']]
                rng, seq = subranges(words, i, j, AL[it['id']], it['gap'], it['pad'])
                heard = ' '.join(w[3] for w in words[i:j + 1])
            bl = []
            if it.get('bleep'):
                bl = [(x['s'] - 0.03, x['e'] + 0.03) for x in seq if norm(x['w']) == norm(it['bleep'])]
            last_f1 = None
            for q, (a, b) in enumerate(rng):
                f0 = int(np.floor(a * FPS))
                f1 = int(np.ceil(b * FPS))
                if last_f1 is not None and f0 < last_f1 and f0 >= P[-1]['f0']:
                    f0 = last_f1          # never show a frame twice across a jump cut
                if f1 - f0 < 3:
                    continue
                P.append(dict(id=it['id'] + ('' if len(rng) == 1 else 'abcdefghijklmnop'[q]), kind='sync', text=it['text'], src=it['src'],
                              f0=f0, n=f1 - f0, cy=it['cy'], ch=chap, tin=max(a, f0 / FPS), tout=b, heard=heard if q == 0 else '',
                              bleeps=bl, gain=1.0, base=it['id']))
                last_f1 = f1
        elif k == 'nat':
            P.append(dict(id=it['id'], kind='nat', text=it['text'], src=it['src'], f0=round(it['t0'] * FPS),
                          n=round(it['dur'] * FPS), cy=it['cy'], ch=chap, gain=it['gain']))
        elif k == 'title':
            P.append(dict(id=it['id'], kind='title', text=it['text'], src=it['src'], f0=round(it['t0'] * FPS),
                          n=round(it['dur'] * FPS), cy=it['cy'], ch=chap, gain=0.05, sub=it.get('sub')))
    t = 0
    for i, p in enumerate(P):
        p['i'] = i
        p['at'] = t
        t += p['n']
    json.dump(P, open(B + '/edl.json', 'w'), indent=1)
    cur = None
    cstart = 0
    for p in P:
        if p['ch'] != cur:
            if cur is not None:
                print(f"   == {cur}: {(p['at'] - cstart) / FPS:.1f} s")
            cur = p['ch']
            cstart = p['at']
        st = p['f0'] / FPS
        extra = ''
        if p['kind'] == 'sync' and p.get('heard'):
            extra = f" | {p['heard'][:140]}"
        if '-q' not in sys.argv or p['kind'] == 'sync':
            print(f"{p['i']:3d} {p['at'] / FPS:6.1f} {p['id']:9s} {p['kind']:5s} {p['src']} raw {int(st // 60):3d}:{st % 60:05.2f} {p['n'] / FPS:5.2f}s{extra}")
    print(f"   == {cur}: {(t - cstart) / FPS:.1f} s")
    print('TOTAL', round(t / FPS, 1), 's =', f"{int(t / FPS // 60)}:{t / FPS % 60:04.1f}", 'pieces', len(P), 'missing', miss)
    use = sorted([(p['src'], p['f0'], p['f0'] + p['n'], p['id'], p['kind']) for p in P])
    for a, b in zip(use, use[1:]):
        if a[0] == b[0] and b[1] < a[2] and not (a[4] == 'sync' and b[4] == 'sync'):
            print('  OVERLAP', a[3], b[3], round((a[2] - b[1]) / FPS, 2), 's')


# ------------------------------------------------------------------------------------------------ overlays
def fonts():
    from PIL import ImageFont
    d = '/usr/share/fonts/opentype/inter/'
    return lambda name, size: ImageFont.truetype(d + name + '.otf', size)


def wrap(draw, text, font, width):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split():
            t = (line + ' ' + w).strip()
            if draw.textlength(t, font=font) <= width:
                line = t
            else:
                if line:
                    out.append(line)
                line = w
        out.append(line)
    return out


def overlay(p, path):
    from PIL import Image, ImageDraw
    F = fonts()
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    wide = p['src'] == 'W'
    st = p['f0'] / FPS
    foot = f"raw {int(st // 60)}:{int(st % 60):02d}   piece {p['id']}   {LABEL}"
    tagc = {'vo': (255, 214, 10), 'sync': (61, 220, 132), 'nat': (150, 170, 190), 'title': (255, 255, 255)}[p['kind']]
    tag = {'vo': 'VOICEOVER GOES HERE', 'sync': 'SOUND FROM THE FOOTAGE', 'nat': 'NATURAL SOUND', 'title': ''}[p['kind']]
    if p['kind'] == 'title':
        f = F('Inter-ExtraBold', 86 if len(p['text']) > 20 else 120)
        lines = wrap(d, p['text'], f, 1500)
        h = len(lines) * (f.size + 14)
        d.rectangle([0, 0, 1920, 1080], fill=(0, 0, 0, 120))
        y = 540 - h // 2
        for ln in lines:
            w = d.textlength(ln, font=f)
            d.text((960 - w / 2, y), ln, font=f, fill=(255, 255, 255, 255))
            y += f.size + 14
        d.text((40, 1030), foot, font=F('Inter-Medium', 22), fill=(255, 255, 255, 150))
        im.save(path)
        return
    if wide:
        d.rectangle([0, 800, 1920, 1080], fill=(0, 0, 0, 165))
        x0, y0, width = 60, 818, 1800
        d.text((x0, y0), p['ch'].upper(), font=F('Inter-SemiBold', 24), fill=(255, 255, 255, 150))
        tw = d.textlength(tag, font=F('Inter-Bold', 22))
        d.rounded_rectangle([x0 + 520, y0 - 4, x0 + 520 + tw + 28, y0 + 30], 8, fill=tagc + (255,))
        d.text((x0 + 534, y0), tag, font=F('Inter-Bold', 22), fill=(0, 0, 0, 255))
        body = (p.get('vo', '') + ': ' if p['kind'] == 'vo' else '') + (p['text'] or '')
        f = F('Inter-SemiBold', 40 if p['kind'] == 'vo' else 34)
        y = y0 + 48
        for ln in wrap(d, body, f, width)[:4]:
            d.text((x0, y), ln, font=f, fill=(255, 255, 255, 255))
            y += f.size + 10
        d.text((x0, 1040), foot, font=F('Inter-Medium', 22), fill=(255, 255, 255, 150))
    else:
        x0, width = PANEL_W + 70, 1920 - PANEL_W - 140
        d.text((x0, 64), p['ch'].upper(), font=F('Inter-SemiBold', 30), fill=(255, 255, 255, 170))
        d.line([x0, 116, x0 + width, 116], fill=(255, 255, 255, 60), width=2)
        if tag:
            tw = d.textlength(tag, font=F('Inter-Bold', 26))
            d.rounded_rectangle([x0, 160, x0 + tw + 36, 208], 10, fill=tagc + (255,))
            d.text((x0 + 18, 167), tag, font=F('Inter-Bold', 26), fill=(0, 0, 0, 255))
        y = 250
        if p['kind'] == 'vo':
            d.text((x0, y), p['vo'], font=F('Inter-Bold', 34), fill=tagc + (255,))
            y += 56
            f = F('Inter-SemiBold', 50)
            for ln in wrap(d, p['text'], f, width):
                d.text((x0, y), ln, font=f, fill=(255, 255, 255, 255))
                y += 66
            if p.get('note'):
                y += 26
                f2 = F('Inter-Medium', 28)
                for ln in wrap(d, p['note'], f2, width):
                    d.text((x0, y), ln, font=f2, fill=(255, 214, 10, 255))
                    y += 38
        elif p['text']:
            f = F('Inter-Medium', 40)
            for ln in wrap(d, p['text'], f, width):
                d.text((x0, y), ln, font=f, fill=(255, 255, 255, 235))
                y += 54
        d.text((x0, 1000), foot, font=F('Inter-Medium', 21), fill=(255, 255, 255, 140))
    im.save(path)


def ov():
    P = json.load(open(B + '/edl.json'))
    os.makedirs(B + '/ov', exist_ok=True)
    for p in P:
        overlay(p, f"{B}/ov/{p['i']:04d}.png")
    print('overlays', len(P))


# ------------------------------------------------------------------------------------------------ video
def vfilter(p):
    if p['src'] == 'W':
        return "[0:v]scale=1920:1080:flags=bicubic,format=yuv420p,setsar=1[m];[m][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
    cy = 0.3 if p['cy'] is None else p['cy']
    y = int(round(cy * (1920 - CROP_H) / 2) * 2)
    return ("[0:v]format=yuv420p,split[a][b];"
            f"[a]crop=1080:{CROP_H}:0:{y},scale={PANEL_W}:{PANEL_H}:flags=bicubic,setsar=1[fg];"
            "[b]scale=192:342,crop=192:108:0:110,gblur=sigma=5,scale=1920:1080:flags=bilinear,eq=brightness=-0.20:saturation=0.85,setsar=1[bg];"
            "[bg][fg]overlay=0:0[m];[m][1:v]overlay=0:0:format=auto,format=yuv420p[v]")


def seg(p, still=None):
    out = f"{B}/seg/{p['i']:04d}.mp4"
    t = p['f0'] / FPS
    base = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.4f}', '-i', SRC[p['src']], '-loop', '1', '-i', f"{B}/ov/{p['i']:04d}.png",
            '-filter_complex', vfilter(p), '-map', '[v]']
    if still:
        mid = (p['f0'] + p['n'] // 2) / FPS
        base[5] = f'{mid:.4f}'
        subprocess.run(base + ['-frames:v', '1', '-vf', 'null', still][:-3] + ['-frames:v', '1', '-q:v', '4', still], check=True)
        return still
    subprocess.run(base + ['-frames:v', str(p['n']), '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-g', '60',
                           '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                           '-color_range', 'tv', '-an', out], check=True)
    return out


def stills(ids=None):
    from PIL import Image
    P = json.load(open(B + '/edl.json'))
    os.makedirs(B + '/st', exist_ok=True)
    sel = [p for p in P if not ids or p['id'] in ids or p['id'].split('.')[0] in ids]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda p: seg(p, f"{B}/st/{p['i']:04d}.jpg"), sel))
    cols, tw, th = 5, 640, 360
    for s in range(0, len(sel), 25):
        grp = sel[s:s + 25]
        sh = Image.new('RGB', (cols * tw, ((len(grp) + cols - 1) // cols) * th), (0, 0, 0))
        for k, p in enumerate(grp):
            im = Image.open(f"{B}/st/{p['i']:04d}.jpg").resize((tw, th))
            sh.paste(im, ((k % cols) * tw, (k // cols) * th))
        sh.save(f"{B}/st/sheet_{s // 25:02d}.jpg", quality=82)
        print(f"{B}/st/sheet_{s // 25:02d}.jpg", [p['id'] for p in grp])


def video(ids=None):
    P = json.load(open(B + '/edl.json'))
    os.makedirs(B + '/seg', exist_ok=True)
    sel = [p for p in P if not ids or p['id'] in ids]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(seg, sel))
    with open(B + '/concat.txt', 'w') as f:
        for p in P:
            f.write(f"file 'seg/{p['i']:04d}.mp4'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + '/concat.txt', '-c', 'copy', B + '/video.mp4'], check=True)
    print('video done', len(sel), 'pieces rendered')


# ------------------------------------------------------------------------------------------------ audio
def audio():
    P = json.load(open(B + '/edl.json'))
    raw = np.memmap(A + 'master48.wav', dtype=np.int16, mode='r', offset=44)
    dn = np.memmap(A + 'master48_dn.wav', dtype=np.int16, mode='r', offset=44)
    total = sum(p['n'] for p in P) * SPF
    out = np.zeros(total, dtype=np.float32)
    DN = 0.6
    for p in P:
        a = p['f0'] * SPF
        n = p['n'] * SPF
        x = (1 - DN) * raw[a:a + n].astype(np.float32) + DN * dn[a + 480:a + n + 480].astype(np.float32)   # arnndn is 480 samples late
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
            # level the piece: loud half of its 50 ms blocks to a target
            seg_ = x[i0:i1]
            if len(seg_) > 4800:
                bl = np.sqrt((seg_[:len(seg_) // 2400 * 2400].reshape(-1, 2400) ** 2).mean(axis=1))
                ref = np.sqrt((np.sort(bl)[len(bl) // 2:] ** 2).mean())
                x = x * float(np.clip(2600.0 / (ref + 1e-6), 0.4, 9.0))
            for (b0, b1) in p.get('bleeps') or []:
                j0, j1 = max(0, int(b0 * SR) - a), min(n, int(b1 * SR) - a)
                if j1 - j0 < int(0.03 * SR):
                    continue
                tt = np.arange(j1 - j0) / SR
                tone = 1500.0 * np.sin(2 * np.pi * 1000 * tt)
                r = int(0.006 * SR)
                w = np.ones(j1 - j0)
                w[:r] = np.linspace(0, 1, r)
                w[-r:] = np.linspace(1, 0, r)
                x[j0:j1] = x[j0:j1] * (1 - w) + tone * w
        else:
            f = int(0.06 * SR)
            g[:f] = np.linspace(0, 1, f)
            g[-f:] = np.linspace(1, 0, f)
            g *= p['gain']
        out[p['at'] * SPF:p['at'] * SPF + n] = x * g
    pk = float(np.abs(out).max())
    w = wave.open(B + '/mix_raw.wav', 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(np.clip(out, -32000, 32000).astype(np.int16).tobytes())
    w.close()
    # gentle compression, one fixed gain to about -16 LUFS (quiet stretches stay quiet), then a limiter
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/mix_raw.wav', '-af',
                    'highpass=f=70,acompressor=threshold=-22dB:ratio=3:attack=6:release=140:makeup=3', '-c:a', 'pcm_s16le', B + '/mix_c.wav'], check=True)
    r = subprocess.run(['ffmpeg', '-nostats', '-i', B + '/mix_c.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1])
    gain = -16.0 - I
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/mix_c.wav', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000',
                    '-ac', '2', '-c:a', 'pcm_s16le', B + '/mix.wav'], check=True)
    r2 = subprocess.run(['ffmpeg', '-nostats', '-i', B + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print('loudness before', I, 'gain', round(gain, 2), 'after', re.findall(r'I:\s+(-?[0-9.]+) LUFS', r2)[-1], 'LUFS, true peak', re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', r2)[-1])
    print('audio done, peak before limiting', round(pk), 'seconds', total / SR)


def mux():
    out = B + '/rough_1080.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/video.mp4', '-i', B + '/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-shortest', out], check=True)
    print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')


if __name__ == '__main__':
    cmd = sys.argv[1]
    ids = set(sys.argv[2:]) or None
    {'plan': plan, 'ov': ov, 'audio': audio, 'mux': mux}.get(cmd, lambda: None)() if cmd in ('plan', 'ov', 'audio', 'mux') else None
    if cmd == 'stills':
        stills(ids)
    if cmd == 'video':
        video(ids)
