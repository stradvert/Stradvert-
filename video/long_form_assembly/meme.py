# The meme layer on top of draft.py: the same cut in an old-software look. A window counter with stamps, download pop-ups for
# the answers, big type for the voiceover lines, outside clips in player windows, freezes, punch-ins and soft transitions.
# First used 29 Nov 2026 (drafts 3 and 4 of the first long vlog). Run in the project folder, like draft.py:
#   python3 meme.py plan | audio | caps | track | tiles | sides | cues | stills [ids] | render [ids] | mux      then snd_meme.py
import sys, os, re, json, subprocess, wave, math
import numpy as np
import cv2

B = os.getcwd()
sys.path.insert(0, B)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draft as b2            # caption aligner, beds, groups, tiles, title type
import build as lf
import retro as fx
project = lf.project

b2.YEL = fx.LIME
FPS, SR, SPF = 30, 48000, 1600
W, H, WIN = 1920, 1080, 608
SRC = dict(lf.SRC)
SRC.update(getattr(project, 'EXTRA_SRC', {}))          # {'C': a 4:3 clip for the player window, 'B': a vertical post for the tall player, 'X': outside b-roll}
ASRC = getattr(project, 'EXTRA_AUDIO', {})             # the sound of 'C' and 'B', 48 kHz mono wav
A = lf.A
LABEL = getattr(project, 'LABEL', 'DRAFT')
FINAL = os.environ.get('FINAL') == '1'       # FINAL=1: the export he uploads. No draft label, no raw timecode, no waiting chips
WALL_VO = b2.WALL_VO
TITLE_SLAM = 0.35                                      # seconds into the title piece
QUERY = getattr(project, 'QUERY', 'do you remember it?')              # what the old search box types
STATUS = getattr(project, 'STATUS', 'Searching...')
CLIP_FILE = getattr(project, 'CLIP_FILE', 'the_file_you_wanted.mp3')      # the joke file name on the player window
SLOT_FILE = getattr(project, 'SLOT_FILE', 'the_winning_video.mp4')        # a slot waiting for a file from him
WIN_FILE = getattr(project, 'WIN_FILE', 'the_one_that_won.mp4')           # title of the tall player
PLACES = getattr(project, 'PLACES', ['one.mp4', 'two.mp4', 'three.mp4', 'four.mp4'])   # the list the pick runs down
PICK = getattr(project, 'PICK', 0)                                     # which of them wins


VO_LEAD, VO_TAIL = 0.14, 0.24          # air before and after a voiceover line inside its pictures


def vo_data():
    """his recorded lines (vo_tools.py cut): id -> seconds, the type in his own words, and word times once aligned"""
    L = json.load(open(B + '/vo_lines.json')) if os.path.exists(B + '/vo_lines.json') else {}
    Wd = json.load(open(B + '/vo_words.json')) if os.path.exists(B + '/vo_words.json') else {}
    M = {}
    if L:
        from vomap import VOMAP as M
    return L, M, Wd


def edl():
    return json.load(open(B + '/edl.json'))


# ================================================================================================= plan
def plan():
    import spec
    VOL, VOM, _ = vo_data()
    words = lf.load_words()
    items, miss = {}, []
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
        add = []
        if k == 'vo':
            n = round((it.get('dur') or lf.vo_dur(it['text'])) * FPS)
            va = it['id'] in VOL
            if va:                                              # the line is recorded: its pictures last as long as he takes to say it
                n = round((VOL[it['id']]['dur'] + VO_LEAD + VO_TAIL) * FPS)
                it = dict(it, ty=[x.strip() for x in VOM[it['id']]['ty'].split(' / ')])
            sh = it['shots']
            wts = [((s[3] or {}).get('w', 1) if len(s) > 3 else 1) for s in sh]
            per = [int(n * w_ / sum(wts)) for w_ in wts]
            per[-1] += n - sum(per)
            own = any(len(s) > 3 and s[3] and 'note' in s[3] for s in sh)      # a waiting label can belong to one shot of a line
            for q, s in enumerate(sh):
                o = dict(s[3]) if len(s) > 3 and s[3] else {}
                if s[0] == 'G':
                    o['scene'] = s[1]
                add.append(dict(id=f"{it['id']}.{q + 1}" if len(sh) > 1 else it['id'], kind='vo', vo=it['id'], text=it['text'], ty=it.get('ty'),
                                src=s[0], f0=0 if s[0] == 'G' else round(s[1] * FPS), n=per[q], cy=(s[2] if len(s) > 2 else None), opts=o or None,
                                gain=it['nat'], note=(o.get('note') if own else it.get('note')), style=it.get('style'), va=va))
        elif k == 'sync':
            ext = it['src'] not in ('V', 'W')
            if it.get('t'):
                rng = [tuple(x) for x in it['t']] if ext else [(lf.quiet(a_ - 0.04, a_ + 0.05), lf.quiet(b_ - 0.04, b_ + 0.05)) for a_, b_ in it['t']]
                seq = []
            elif it['id'] in items:
                i, j = items[it['id']]
                rng, seq = lf.subranges(words, i, j, AL[it['id']], it['gap'], it['pad'])
            else:
                continue
            bl = [(x['s'] - 0.03, x['e'] + 0.03) for x in seq if it.get('bleep') and lf.norm(x['w']) == lf.norm(it['bleep'])]
            bl += [tuple(x) for x in (it.get('bleept') or [])]
            last = None
            for q, (a, b) in enumerate(rng):
                f0, f1 = int(np.floor(a * FPS)), int(np.ceil(b * FPS))
                if last is not None and f0 < last and f0 >= add[-1]['f0']:
                    f0 = last
                if f1 - f0 < 3:
                    continue
                add.append(dict(id=it['id'] + ('' if len(rng) == 1 else 'abcdefghijklmnop'[q]), kind='sync', src=it['src'], f0=f0, n=f1 - f0,
                                cy=it['cy'], opts=it.get('opts'), tin=max(a, f0 / FPS), tout=b, bleeps=bl, gain=1.0, base=it['id'],
                                cap=it.get('cap'), ask=it.get('ask'), text=it.get('cap') or '', zalt=len(add) % 2, punch=it.get('punch'),
                                boom=it.get('boom'), toast=it.get('toast'), hit=it.get('hit'), sfx=it.get('sfx'), z=it.get('z'), hask=it.get('hask')))
                last = f1
        elif k in ('nat', 'title'):
            o = dict(it.get('opts') or {})
            if it['src'] == 'G':
                o['scene'] = it['t0']
            add.append(dict(id=it['id'], kind=k, text=it['text'], src=it['src'], f0=0 if it['src'] == 'G' else round(it['t0'] * FPS),
                            n=round(it['dur'] * FPS), cy=it['cy'], opts=o or None, gain=(it['gain'] if k == 'nat' else 0.05), sub=it.get('sub')))
        elif k == 'freeze':
            f0 = round(it['t'] * FPS) if it['t'] is not None else P[-1]['f0'] + P[-1]['n'] - 1
            add.append(dict(id=it['id'], kind='freeze', text='', src=it['src'], f0=f0, n=round(it['dur'] * FPS), cy=None,
                            opts=dict(face=it['face'], z=it['z'], look=it.get('look', 'bw')), gain=0.0))
        for a in add:
            a.update(dict(ch=chap, chl=label))
            a['chfirst'] = newch
            newch = False
            P.append(a)
    t = 0
    for i, p in enumerate(P):
        p['i'] = i
        p['at'] = t
        t += p['n']
        p['trin'] = p['trout'] = None
    for i, p in enumerate(P):                      # soft transitions: a zoom blur into each chapter, a tear around the old desktop
        if p.get('chfirst') and i > 0:
            p['trin'] = 'zoom'
            P[i - 1]['trout'] = 'zoom'
        desk = ('G', 'C', 'B')                          # the drawn desktop and its player windows: one tear going in, one coming out
        if p['src'] in desk:
            if i > 0 and P[i - 1]['src'] not in desk:
                p['trin'] = 'glitch'
            if i + 1 < len(P) and P[i + 1]['src'] not in desk:
                p['trout'] = 'glitch'
    json.dump(P, open(B + '/edl.json', 'w'), indent=1)
    cur, c0 = None, 0
    for p in P:
        if p['ch'] != cur:
            if cur:
                print(f"   == {cur}: {(p['at'] - c0) / FPS:.1f} s")
            cur, c0 = p['ch'], p['at']
    print(f"   == {cur}: {(t - c0) / FPS:.1f} s")
    print('TOTAL', f"{int(t / FPS // 60)}:{t / FPS % 60:04.1f}", 'pieces', len(P), 'missing', miss)
    use = sorted([(p['src'], p['f0'], p['f0'] + p['n'], p['id'], p['kind']) for p in P if p['src'] in ('V', 'W')])
    for a, b in zip(use, use[1:]):
        if a[0] == b[0] and b[1] < a[2] and not (a[4] == 'sync' and b[4] == 'sync'):
            print('  OVERLAP', a[3], b[3], round((a[2] - b[1]) / FPS, 2), 's')


# ================================================================================================= audio (the speech bus)
def audio():
    P = edl()
    raw = np.memmap(A + 'master48.wav', dtype=np.int16, mode='r', offset=44)
    dn = np.memmap(A + 'master48_dn.wav', dtype=np.int16, mode='r', offset=44)
    ext = {}
    for k, path in ASRC.items():
        if os.path.exists(path):
            w = wave.open(path)
            ext[k] = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    total = sum(p['n'] for p in P) * SPF
    out = np.zeros(total, dtype=np.float32)
    DN = 0.6
    beds = {}
    for name, (a, b) in b2.BEDS.items():
        x, at = b2.find_bed(a, b)
        x = x - x.mean()
        x *= 300.0 / (np.sqrt((x ** 2).mean()) + 1e-6)
        beds[name] = x
        print('bed', name, 'from raw', round(at, 1))
    for p in P:
        a = p['f0'] * SPF
        n = p['n'] * SPF
        if p['kind'] == 'freeze' or p['src'] == 'G' or (p['src'] == 'B' and p['kind'] != 'sync'):
            continue
        if p['src'] == 'X':                                   # an outside picture has no sound of its own: city air under it
            f = int(0.06 * SR)
            g = np.ones(n, dtype=np.float32)
            g[:f] = np.linspace(0, 1, f)
            g[-f:] = np.linspace(1, 0, f)
            bed = beds[list(beds)[-1]]
            out[p['at'] * SPF:p['at'] * SPF + n] = bed[(np.arange(n) + (p['at'] * SPF) % len(bed)) % len(bed)] * g
            continue
        if p['src'] in ext:
            x = ext[p['src']][a:a + n].copy()
        else:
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
            if p['kind'] in ('vo', 'title') and p['gain'] < 0.01:        # silent picture: a bed of air under the narration
                bed = beds[next((k for k, (b0, b1) in b2.BEDS.items() if b0 <= p['f0'] / FPS <= b1), list(beds)[-1])]
                o = (p['at'] * SPF) % len(bed)
                idx = (np.arange(n) + o) % len(bed)
                y = y + bed[idx] * g
            out[p['at'] * SPF:p['at'] * SPF + n] = y
    VOL, _, _ = vo_data()
    first = {}
    for p in P:
        if p['kind'] == 'vo' and p.get('va'):
            first.setdefault(p['vo'], p['at'])
    for vid, at in first.items():
        wv = wave.open(B + f'/vo/lines/{vid}.wav')
        y = np.frombuffer(wv.readframes(wv.getnframes()), dtype=np.int16).astype(np.float32)
        i0 = at * SPF + int(VO_LEAD * SR)
        m_ = min(len(y), total - i0)
        out[i0:i0 + m_] += y[:m_]
    print('voiceover lines laid in:', len(first))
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
                    '-ac', '2', '-c:a', 'pcm_s16le', B + '/speech.wav'], check=True)
    print('speech bus', I, 'LUFS before, gain', round(gain, 2), 'dB, seconds', total / SR)


# ================================================================================================= reframing tracks
def tkey(p):
    o = p.get('opts') or {}
    return f"{p['f0']}:{p['n']}:{p.get('cy')}:" + json.dumps({k: o[k] for k in ('pan', 'fy', 'static') if k in o}, sort_keys=True)


def track(seed=False):
    """where the 16:9 window sits on each vertical piece. results are kept by source range, so a changed cut only tracks what is new"""
    import reframe
    P = edl()
    cpath = B + '/track_cache.json'
    cache = json.load(open(cpath)) if os.path.exists(cpath) else {}
    if seed:                                         # take over the tracks of a full run of the draft 2 tracker
        old = json.load(open(B + '/tracks.json'))
        for p in P:
            if p['src'] == 'V' and p['id'] in old and p['kind'] != 'freeze':
                cache[tkey(p)] = old[p['id']]
        json.dump(cache, open(cpath, 'w'))
        print('seeded', len(cache))
        return
    T = {}
    new = 0
    for p in P:
        if p['src'] != 'V':
            continue
        n = p['n']
        o = p.get('opts') or {}
        k_ = tkey(p)
        if k_ in cache:
            T[p['id']] = cache[k_]
            continue
        new += 1
        if 'pan' in o:
            a, b = o['pan']
            T[p['id']] = [round(a + (b - a) * i / max(1, n - 1), 1) for i in range(n)]
        elif 'fy' in o:
            T[p['id']] = [float(o['fy'])] * n
        else:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{p['f0'] / FPS:.4f}", '-i', SRC['V'], '-frames:v', str(n), '-vf',
                                'select=not(mod(n\\,3)),scale=360:640', '-vsync', '0', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], capture_output=True)
            fr = np.frombuffer(r.stdout, dtype=np.uint8)
            k = len(fr) // (360 * 640 * 3)
            fr = fr[:k * 360 * 640 * 3].reshape(k, 640, 360, 3)
            tops = [reframe.window_top(reframe.faces(fr[i])) for i in range(k)]
            have = [(i, y) for i, y in enumerate(tops) if y is not None]
            if len(have) < max(1, k // 5):
                T[p['id']] = [b2.hint_top(p)] * n
            else:
                xs = np.array([i for i, _ in have])
                ys = np.array([y for _, y in have])
                full = np.interp(np.arange(k), xs, ys)
                med = np.array([np.median(full[max(0, i - 3):i + 4]) for i in range(k)])
                m = float(np.median(med))
                if np.mean(np.abs(med - m) <= 150) >= 0.9 or o.get('static'):
                    T[p['id']] = [round(m, 1)] * n
                else:
                    ker = 19
                    pad = np.pad(med, (ker // 2, ker // 2), mode='edge')
                    sm = np.convolve(pad, np.ones(ker) / ker, mode='valid')
                    v = np.interp(np.arange(n) / 3.0, np.arange(k), sm)
                    lim = 240.0 / FPS
                    for q in range(1, n):
                        v[q] = v[q - 1] + float(np.clip(v[q] - v[q - 1], -lim, lim))
                    T[p['id']] = [round(float(x), 1) for x in v]
        cache[k_] = T[p['id']]
    for i, p in enumerate(P):                       # a freeze holds the framing of the shot before it
        if p['kind'] == 'freeze' and i > 0 and P[i - 1]['id'] in T:
            T[p['id']] = [T[P[i - 1]['id']][-1]] * p['n']
    json.dump(cache, open(cpath, 'w'))
    json.dump(T, open(B + '/tracks.json', 'w'))
    print('tracks', len(T), 'new', new, 'moving', sum(1 for v in T.values() if max(v) - min(v) > 1))


# ================================================================================================= the timeline of overlays
def auto_phrases(text, maxc=26):
    out = []
    for sent in re.split(r'(?<=[.?!:])\s+', text.strip()):
        cur = ''
        for w in sent.split():
            if cur and len(cur) + 1 + len(w) > maxc:
                out.append(cur)
                cur = w
            else:
                cur = (cur + ' ' + w).strip()
        if cur:
            out.append(cur)
    return out


class Timeline:
    def __init__(self):
        P = edl()
        self.P = P
        self.caps = json.load(open(B + '/caps.json')) if os.path.exists(B + '/caps.json') else []
        self.words = {}
        for c in self.caps:
            self.words.setdefault(c['base'], []).extend(c['words'])
        self.gs = b2.groups(P)
        self.first = {}
        for p in P:
            if p['kind'] == 'sync':
                self.first.setdefault(p['base'], p)
        self.gt = {g['base']: (g['at'] / FPS, (g['at'] + g['n']) / FPS) for g in self.gs}
        # the voiceover lines as phrases of big type
        self.nar = []
        seen = {}
        for p in P:
            if p['kind'] == 'vo':
                seen.setdefault(p['vo'], [p['at'], p['at'] + p['n'], p])
                seen[p['vo']][1] = p['at'] + p['n']
        self.vo = {}
        _, _, VW = vo_data()
        for vid, (a, b, p) in seen.items():
            ph = p.get('ty') or auto_phrases(p['text'])
            wts = [len(x.replace('*', '').split()) + 1.2 for x in ph]
            t = a / FPS
            self.vo[vid] = (a / FPS, b / FPS)
            if p.get('va') and vid in VW and len(VW[vid]) == sum(len(x.replace('*', '').replace('!', '').split()) for x in ph):
                wt = VW[vid]                                    # word times of his read, from the start of the line's sound
                t0 = a / FPS + VO_LEAD
                k = 0
                starts = []
                for x in ph:
                    n_ = len(x.replace('*', '').replace('!', '').split())
                    starts.append((k, n_))
                    k += n_
                for j, (x, (k0, n_)) in enumerate(zip(ph, starts)):
                    s_ = max(a / FPS, t0 + wt[k0][1] - 0.10)
                    e_ = (t0 + wt[starts[j + 1][0]][1] - 0.10) if j + 1 < len(ph) else b / FPS
                    e_ = max(e_, s_ + 0.25)
                    self.nar.append(dict(s=s_, e=e_, text=x.lstrip('!'), show=not x.startswith('!'), vo=vid, style=p.get('style'), note=p.get('note'),
                                         times=[t0 + wt[k0 + q][1] - s_ for q in range(n_)]))
                continue
            for x, w_ in zip(ph, wts):
                d = (b - a) / FPS * w_ / sum(wts)
                self.nar.append(dict(s=t, e=t + d, text=x.lstrip('!'), show=not x.startswith('!'), vo=vid, style=p.get('style'), note=p.get('note')))
                t += d
        self.chap = []
        for p in P:
            if p.get('chfirst') and p.get('chl'):
                self.chap.append(dict(s=p['at'] / FPS + 0.25, e=p['at'] / FPS + 3.6, text=p['chl'], num=f"{len(self.chap) + 2:02d}"))
        # the asks
        self.asks = []
        for g in self.gs:
            if g.get('ask'):
                t0, t1 = self.gt[g['base']]
                hit = self.first[g['base']].get('hit')
                when = self.word_time(g['base'], hit) if hit else None
                if when is None:
                    when = t1 - 0.5 if g['ask'] != 'yes' else t0 + 0.6 * (t1 - t0)
                self.asks.append(dict(t=when, kind=g['ask'], base=g['base']))
        ask_g = [g for g in self.gs if g.get('ask')]
        self.counters = []
        if ask_g and WALL_VO in self.vo:
            self.counters.append(dict(a=ask_g[0]['at'] / FPS - 0.1, b=self.vo[WALL_VO][0] + 0.15, asks=self.asks))
        # the hook has its own short count: a run of no's under the voiceover, then one yes
        self.hasks = []
        h_end = None
        for p in P:
            o = p.get('opts') or {}
            if p['kind'] == 'vo' and o.get('hit') is not None:
                self.hasks.append(dict(t=p['at'] / FPS + o['hit'], kind=o.get('hk', 'no'), base=p['id']))
        for base, p in self.first.items():
            if p.get('hask'):
                tw = self.word_time(base, p.get('hit'))
                self.hasks.append(dict(t=tw if tw is not None else self.gt[base][0] + 1.0, kind=p['hask'], base=base))
                h_end = self.gt[base][1]
        self.hasks.sort(key=lambda a: a['t'])
        if self.hasks:
            self.counters.append(dict(a=self.hasks[0]['t'] - 0.6, b=(h_end or self.hasks[-1]['t'] + 1.25) + 0.2, asks=self.hasks))
        self.tiles = json.load(open(B + '/tiles/meta.json')) if os.path.exists(B + '/tiles/meta.json') else []
        # pop-ups, punch-ins, booms and other cues tied to a spoken word
        self.toasts, self.punch, self.booms, self.sfx = [], {}, [], []
        for base, p in self.first.items():
            t0, t1 = self.gt[base]
            if p.get('toast'):
                name, word = p['toast']
                tw = self.word_time(base, word, end=True)
                self.toasts.append(dict(t=(tw + 0.05) if tw is not None else t1 - 1.0, name=name))
            if p.get('punch'):
                pts = []
                for word, z in p['punch'].items():
                    tw = self.word_time(base, word)
                    if tw is not None:
                        pts.append((tw - 0.03, z))
                self.punch[base] = sorted(pts)
            if p.get('boom'):
                for word in ([p['boom']] if isinstance(p['boom'], str) else p['boom']):
                    tw = self.word_time(base, word)
                    if tw is not None:
                        self.booms.append(tw)
            if p.get('sfx'):
                for kind, word in p['sfx']:
                    tw = self.word_time(base, word, end=word.endswith('$')) if word else t1
                    self.sfx.append(dict(t=tw if tw is not None else t1, k=kind))
        self.scene_t = {}
        sd = json.load(open(B + '/sides.json')) if os.path.exists(B + '/sides.json') else {}
        self.side = {}                                        # which top corner the counter takes on each piece (clear of faces)
        prev = 'L'
        for p in P:
            cur = sd.get(p.get('base') or p['id'], sd.get(p['id'], prev if p['kind'] != 'sync' else 'L'))
            self.side[p['id']] = (cur, prev)
            prev = cur
        for j, ts in enumerate(self.toasts):                  # pop-ups cascade like stacked windows, on the side the counter is not using
            pc = next((q for q in P if q['at'] / FPS <= ts['t'] < (q['at'] + q['n']) / FPS), None)
            under = any(C['a'] <= ts['t'] < C['b'] for C in self.counters)
            side = ('R' if self.side[pc['id']][0] == 'L' else 'L') if (under and pc) else ('R', 'L')[j % 2]
            ts['x'] = (W - 756 if side == 'R' else -4) + (-1 if side == 'R' else 1) * (j % 3) * 34
            ts['y'] = (j % 3) * 30
        for nx in self.nar:                                   # the error box of the old desktop scene lands on its phrase
            if not nx['show']:
                self.scene_t.setdefault(nx['vo'], []).append((nx['s'], nx['e'], nx['text']))

    def word_time(self, base, key, end=False):
        if not key:
            return None
        key = key.rstrip('$')
        nth = 1
        if '#' in key:
            key, nth = key.split('#')
            nth = int(nth)
        k = lf.norm(key)
        pre = key.endswith('*')
        k = lf.norm(key)
        for w, s, e in self.words.get(base, []):
            if lf.norm(w) == k or (pre and lf.norm(w).startswith(k)):
                nth -= 1
                if nth == 0:
                    return e if end else s
        return None

    def zoom_at(self, p, t):
        """picture scale for piece p at time t: jump cuts alternate a small punch, punchlines snap in, b-roll pushes slowly"""
        o = p.get('opts') or {}
        if p['kind'] == 'sync':
            z = p.get('z') or (1.07 if p.get('zalt') else 1.0)
            for tp, zp in self.punch.get(p['base'], []):
                if t >= tp:
                    z = z + (zp - z) * fx.ease((t - tp) / 0.10)
            return z
        if o.get('hit') is not None:
            return 1.0 + 0.07 * fx.ease((t - p['at'] / FPS - o['hit']) / 0.08)
        if p['kind'] in ('vo', 'title') and 'pan' not in o:
            u = (t - p['at'] / FPS) / max(1e-6, p['n'] / FPS)
            return 1.0 + o.get('push', 0.055) * u
        return 1.0

    def events(self):
        """every sound cue on the timeline, for the music and effects pass"""
        ev = []
        for a in self.asks + self.hasks:
            ev.append(dict(t=a['t'], k='ask_' + a['kind']))
            ev.append(dict(t=a['t'] + 0.78, k='tick'))
        for ts in self.toasts:
            ev.append(dict(t=ts['t'], k='toast'))
            ev.append(dict(t=ts['t'] + 1.2, k='done'))
        for t in self.booms:
            ev.append(dict(t=t, k='boom'))
        ev += self.sfx
        for p in self.P:
            at = p['at'] / FPS
            if p.get('trin') == 'zoom':
                ev.append(dict(t=at - 0.2, k='whoosh'))
            if p.get('trin') == 'glitch':
                ev.append(dict(t=at - 0.03, k='glitch'))
            if p.get('trout') == 'glitch':
                ev.append(dict(t=at + p['n'] / FPS - 0.1, k='glitch'))
            if p['kind'] == 'freeze' and (p.get('opts') or {}).get('look') == 'coming':
                ev.append(dict(t=at, k='bleep', d=0.62))          # the answer is bleeped on the frozen frame
                ev.append(dict(t=at + 0.25, k='riser', d=p['n'] / FPS - 0.25))
            elif p['kind'] == 'freeze':
                ev.append(dict(t=at, k='scratch'))
                ev.append(dict(t=at + 0.2, k='crickets', d=p['n'] / FPS - 0.3))
            sc = (p.get('opts') or {}).get('scene')
            if sc == 'old_places':
                for (s_, e_, _t) in self.scene_t.get(p.get('vo'), []):
                    ev.append(dict(t=s_ + 0.05, k='tick'))
            if sc == 'old_pick':
                for j in range(9):
                    ev.append(dict(t=at + 0.5 + j * 0.2, k='tick'))
                ev.append(dict(t=at + 0.5 + 9 * 0.2, k='done'))
            if sc == 'old_search':
                ty0 = self.scene_t[p['vo']][0][0]
                ev.append(dict(t=at + 0.05, k='modem', d=1.6))
                ev.append(dict(t=ty0, k='keys', d=1.0, n=25))
                ev.append(dict(t=ty0 + 1.2, k='click'))
            if sc == 'old_title':
                ev.append(dict(t=at + 0.35, k='slam'))
            if p['id'] == 'END':
                ev.append(dict(t=at + 0.1, k='done'))
        for p in self.P:
            if (p.get('opts') or {}).get('scene') == 'old_error' and p.get('vo') in self.scene_t:
                ev.append(dict(t=self.scene_t[p['vo']][0][0] + 0.05, k='error'))
        if WALL_VO in self.vo:
            for i in range(len(self.tiles)):
                ev.append(dict(t=self.vo[WALL_VO][0] + 0.30 + i * 0.105, k='tile', i=i))
        for c in self.chap:
            ev.append(dict(t=c['s'], k='chapter'))
        ev.sort(key=lambda x: x['t'])
        return ev

    # ------------------------------------------------------------------------------ drawing
    def draw(self, fr, t, p):
        u = t - p['at'] / FPS
        o = p.get('opts') or {}
        if p['kind'] == 'title':
            if p['id'] == 'END':
                fr[:] = (fr.astype(np.float32) * (1 - 0.45 * fx.ease(u / 0.3))).astype(np.uint8)
                ov = fx.pill_img(('end',), p['text'], 'm7', 70, padx=64, pady=28, radius=70)
                fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, H / 2 - 90, fx.ease(u / 0.35))
            else:
                sl = TITLE_SLAM
                a = fx.ease((u - sl) / 0.22)
                if a > 0:
                    fr[:] = (fr.astype(np.float32) * (1 - 0.66 * a)).astype(np.uint8)
                    ov = b2.title_img(('title',), p['text'].split('|'), 104, p.get('sub'))
                    s = 1.12 - 0.12 * fx.ease((u - sl) / 0.18)
                    fx.blend_scaled(fr, ov, W / 2, H / 2, s, a)
        if p.get('vo') in self.scene_t and o.get('scene') == 'old_error':          # the error box on the old desktop
            s, e, text = self.scene_t[p['vo']][0]
            if t >= s:
                ov = fx.dialog_img(getattr(project, 'BRAND', 'Error'), [text])
                sc = fx.back((t - s) / 0.22)
                fx.blend_scaled(fr, ov, W / 2, 470, max(0.05, sc), min(1.0, (t - s) / 0.08))
        if p['kind'] == 'freeze' and o.get('look') == 'coming':
            fr[:] = (fr.astype(np.float32) * (1 - 0.45 * fx.ease(u / 0.15))).astype(np.uint8)
            ov = fx.coming_img()
            fx.blend_scaled(fr, ov, W / 2, H / 2 - 20, max(0.3, fx.back((u - 0.05) / 0.22)), min(1.0, max(0.0, (u - 0.05) / 0.08)))
        # the wall: every ask as a tile
        wall = p.get('vo') == WALL_VO and self.tiles
        if wall:
            uu = t - self.vo[WALL_VO][0]
            fr[:] = (fr.astype(np.float32) * (1 - 0.80 * fx.ease(uu / 0.25))).astype(np.uint8)
            for i, kind in enumerate(self.tiles):
                ti = 0.30 + i * 0.105
                if uu < ti:
                    continue
                a = fx.ease((uu - ti) / 0.2)
                row, col = (i // 7, i % 7)
                n_row = min(7, len(self.tiles) - row * 7)
                x0 = (W - (n_row * 232 + (n_row - 1) * 18)) / 2
                fx.blend(fr, b2.tile_img(i, kind), x0 + col * 250 - 20, 250 + row * 150 - 20 + (1 - a) * 18, a)
        # chapter tab
        for c in self.chap:
            if c['s'] <= t < c['e'] and p['src'] != 'G':
                a = fx.ease((t - c['s']) / 0.35) * (1 - fx.ease((t - (c['e'] - 0.3)) / 0.3))
                ov = fx.pill_img(('ch', c['text']), c['text'], 'm8', 38, padx=30, pady=18, chip=c['num'])
                fx.blend(fr, ov, 24 + (a - 1) * 70, 20, a)
        # the counter window, with each result popping in the middle and flying to its block
        plain = p['src'] in ('V', 'W', 'X') and p['kind'] != 'freeze'
        for C in self.counters:
            if not (C['a'] <= t < C['b'] and plain):
                continue
            done = [a for a in C['asks'] if a['t'] <= t]
            fly = done[-1] if done and t - done[-1]['t'] < 0.78 else None
            shown = [a['kind'] for a in (done[:-1] if fly else done)]
            a_out = 1 - fx.ease((t - (C['b'] - 0.25)) / 0.25)
            side, prev = self.side.get(p['id'], ('L', 'L'))
            xs = {'L': 4.0, 'R': float(W - (fx.CW + 60) - 4)}
            mv = fx.ease(u / 0.3) if side != prev else 1.0                 # it slides across when a face needs the corner
            x0, y0 = xs[prev] + (xs[side] - xs[prev]) * mv, 0.0
            ov = fx.counter_img(shown)
            dt_in = t - C['a']
            if dt_in < 0.62:                                               # it opens in the middle, then docks in its corner
                e = fx.ease((dt_in - 0.26) / 0.36)
                cx_, cy_ = W / 2 + (x0 + ov[0].shape[1] / 2 - W / 2) * e, 400 + (y0 + ov[0].shape[0] / 2 - 400) * e
                fx.blend_scaled(fr, ov, cx_, cy_, (1.25 + (1 - 1.25) * e) * max(0.3, fx.back(dt_in / 0.18)), min(1.0, dt_in / 0.08))
            else:
                fx.blend(fr, ov, x0, y0, a_out)
            if done and not fly and t - done[-1]['t'] < 1.0:           # the new block lands: a small flash on it
                bx, by = fx.chip_pos(len(shown) - 1, x0, y0)
                r = 1 - fx.ease((t - done[-1]['t'] - 0.78) / 0.22)
                if r > 0.02:
                    cv2.circle(fr, (int(bx), int(by)), int(20 + 26 * (1 - r)), (255, 255, 255), max(1, int(5 * r)), cv2.LINE_AA)
            if fly:
                dt = t - fly['t']
                cx0, cy0 = 960 + (-170, 0, 170)[len(shown) % 3], 300
                tx, ty = fx.chip_pos(len(shown), x0, y0)
                st = fx.stamp_img(fly['kind'])
                if dt < 0.42:
                    fx.blend_scaled(fr, st, cx0, cy0, max(0.05, fx.back(dt / 0.2)), min(1.0, dt / 0.06))
                else:
                    v = fx.ease((dt - 0.42) / 0.36)
                    fx.blend_scaled(fr, st, cx0 + (tx - cx0) * v, cy0 + (ty - cy0) * v, 1 + (0.15 - 1) * v, 1.0)
        # download pop-ups for the answers
        for ts in self.toasts:
            dt = t - ts['t']
            if 0 <= dt < 2.6:
                a_in, a_out = fx.ease(dt / 0.25), fx.ease((dt - 2.3) / 0.3)
                pct = min(100.0, 100.0 * (dt - 0.2) / 1.0) if dt > 0.2 else 0.0
                ov = fx.toast_img(ts['name'], int(pct / 5) * 5)
                if dt < 0.25:
                    fx.blend_scaled(fr, ov, ts['x'] + ov[0].shape[1] / 2, ts['y'] + ov[0].shape[0] / 2, max(0.3, fx.back(dt / 0.22)), min(1.0, dt / 0.08))
                else:
                    fx.blend(fr, ov, ts['x'], ts['y'] - a_out * 30, 1 - a_out)
        # captions on the real sound, or the voiceover line as big type
        done = False
        for gi, c in enumerate(self.caps):
            if c['s'] <= t < c['e']:
                k = 0
                for i, wd in enumerate(c['words']):
                    if t >= wd[1] - 0.04:
                        k = i
                ov = fx.cap_img(gi, k, c['words'])
                a = fx.ease((t - c['s']) / 0.10)
                fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, 868 + (1 - a) * 14, 0.35 + 0.65 * a)
                done = True
                break
        if not done and p['kind'] == 'vo':
            for nx in self.nar:
                if nx['s'] <= t < nx['e']:
                    if wall:
                        ov = fx.pill_img(('nar', nx['text']), nx['text'].replace('*', ''), 'm7', 44, fg=(255, 255, 255), bg=fx.INK, alpha=225, padx=34, pady=18, radius=36)
                        fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, 880, fx.ease((t - nx['s']) / 0.14))
                    elif nx['show']:
                        if p['src'] == 'B':
                            fx.draw_phrase(fr, nx['text'], t - nx['s'], nx['e'] - nx['s'], cy=700 if o.get('post') else 560, size=92, cx=1290, maxw=1060, times=nx.get('times'))
                        else:
                            cy_ = {'old_places': 820, 'old_pick': 820}.get(o.get('scene'), 760 if o.get('scene') else 600)
                            fx.draw_phrase(fr, nx['text'], t - nx['s'], nx['e'] - nx['s'], cy=cy_, times=nx.get('times'))
                    if nx.get('note') and not FINAL:
                        nv = fx.pill_img(('note', nx['note']), nx['note'].upper(), 'm7', 28, fg=fx.INK, bg=fx.LIME, padx=24, pady=12, radius=26)
                        fx.blend(fr, nv, W / 2 - nv[0].shape[1] / 2, 300)
                    break
            if not p.get('va') and not FINAL:               # a line he has not recorded yet is tagged with its number
                lab_ = 'WAITING FOR YOUR FILE' if p.get('style') == 'slot' else 'YOUR LINE  ' + p['vo']
                tag = fx.pill_img(('vo', lab_), lab_, 'm7', 22, fg=(255, 255, 255), bg=fx.INK, alpha=150, padx=16, pady=9, radius=20)
                fx.blend(fr, tag, 4, H - tag[0].shape[0] + 14, 0.9)
        st = p['f0'] / FPS + u
        if not FINAL:
            lab = f'{LABEL}   raw {int(st // 60)}:{int(st % 60):02d}' if p['src'] in ('V', 'W') else LABEL
            mk = fx.pill_img(('mk', lab), lab, 'm6', 20, fg=(255, 255, 255), bg=fx.INK, alpha=110, padx=14, pady=8, radius=18)
            fx.blend(fr, mk, W - mk[0].shape[1] + 10, H - mk[0].shape[0] + 14, 0.8)


# ================================================================================================= pictures
def view_v(raw, top, z=1.0, focus=None, g=0.0):
    """a 16:9 window of the vertical frame, zoomed about the face line (or pulled towards a point)"""
    w_, h_ = 1080.0 / z, WIN / z
    if focus is None:
        x0 = 540.0 - w_ / 2
        y0 = (top + 0.42 * WIN) - 0.42 * h_
    else:
        cx = 540.0 + (focus[0] - 540.0) * g
        cy = (top + WIN / 2) + (focus[1] - (top + WIN / 2)) * g
        x0, y0 = cx - w_ / 2, cy - h_ / 2
    x0 = float(np.clip(x0, 0, 1080 - w_))
    y0 = float(np.clip(y0, 0, 1920 - h_))
    s = W / w_
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    fr = cv2.warpAffine(raw, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    bl = cv2.GaussianBlur(fr, (0, 0), 1.2)
    return cv2.addWeighted(fr, 1.32, bl, -0.32, 0)


def view_w(raw, z=1.0):
    if abs(z - 1) < 1e-4:
        return raw.copy()
    M = np.float32([[z, 0, -(z - 1) * W / 2], [0, z, -(z - 1) * H * 0.45]])
    return cv2.warpAffine(raw, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


def reader(p, start=None, count=None):
    """ffmpeg pipe of source frames for a piece. returns (process, (w, h))"""
    t = (p['f0'] if start is None else start) / FPS
    n = p['n'] if count is None else count
    if p['src'] == 'V':
        vf, size = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', (1080, 1920)
    elif p['src'] == 'C':
        vf, size = 'scale=960:720:in_range=tv:out_range=pc,format=bgr24', (960, 720)
    elif p['src'] == 'B':
        vf, size = 'scale=540:960:flags=lanczos:in_range=tv:out_range=pc,format=bgr24', (540, 960)
    else:
        vf, size = 'scale=1920:1080:flags=bicubic:in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', (1920, 1080)
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t:.4f}', '-i', SRC[p['src']], '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', '-'],
                          stdout=subprocess.PIPE, bufsize=10 ** 8)
    return pr, size


_bg = {}


def scene(p, k, TL):
    """the old desktop, drawn"""
    u = k / FPS
    name = p['opts']['scene']
    v = u / max(1e-6, p['n'] / FPS)
    full = QUERY
    if name == 'old_search':                                  # the whole window, then into the search box as the question is typed
        t0 = TL.scene_t[p['vo']][0][0] - p['at'] / FPS
        nch = int(np.clip((u - t0) / 1.0, 0, 1) * len(full))
        done = u > t0 + 1.2
        arr = fx.win_frame(typed=full[:nch] + ('|' if not done and int(u * 4) % 2 == 0 else ''), status=STATUS if done else '', searching=done)
        e = fx.ease((u - 0.8) / 1.0)
        return fx.win_camera(arr, 510 + (98 - 510) * e, 380 + (262 - 380) * e, 0.70 + (2.5 - 0.70) * e + 0.12 * v)
    if name == 'old_title':
        arr = fx.win_frame(typed=full, status=STATUS, searching=True)
        return fx.win_camera(arr, 510, 380, 0.70 + 0.06 * v)
    if name == 'old_error':
        arr = fx.win_frame(typed=QUERY.split()[-1].strip('?'), status='')
        return fx.win_camera(arr, 510, 380, 0.70 + 0.06 * v)
    if name in ('old_places', 'old_pick'):
        names = [(n_, 'video', '') for n_ in PLACES]
        if name == 'old_places':                                # each place arrives as it is said
            ts = [a_ - p['at'] / FPS for a_, b_, _ in TL.scene_t.get(p['vo'], [])]
            nrow = sum(1 for x in ts if u >= x) + (1 if ts and u >= ts[-1] + (ts[-1] - ts[-2] if len(ts) > 1 else 0.6) else 0)
            arr = fx.win_frame(typed=full, rows=names[:min(len(names), nrow)], status='Searching...' if nrow < len(names) else '')
        else:                                                  # the highlight runs down the list and lands on the winner
            j = int((u - 0.5) / 0.2) if u >= 0.5 else None
            rsel = None if j is None else (j % len(names) if j < 9 else PICK)
            arr = fx.win_frame(typed=full, rows=names, rsel=rsel)
        return fx.win_camera(arr, 545, 168, 2.15 + 0.08 * v)
    if name == 'old_slot':
        arr = fx.win_frame(typed='', downloads=[(SLOT_FILE, 'Waiting for the file', 0)])
        return fx.win_camera(arr, 520, 590, 1.45 + 0.05 * v)
    raise ValueError(name)


def desk_bg():
    if 'desk' not in _bg:
        _bg['desk'] = (fx.win_camera(fx.win_frame(typed=QUERY), 510, 380, 0.72).astype(np.float32) * 0.5).astype(np.uint8)
    return _bg['desk']


def player_bg():
    if 'pl' not in _bg:
        arr = fx.win_frame(typed='', downloads=[(CLIP_FILE, 'Complete', 100)])
        _bg['pl'] = (fx.win_camera(arr, 505, 395, 1.0).astype(np.float32) * 0.42).astype(np.uint8)
    return _bg['pl']


def picture(p, k, raw, TR, TL):
    """the picture of frame k of a piece, before overlays"""
    t = (p['at'] + k) / FPS
    o = p.get('opts') or {}
    if p['src'] == 'G':
        fr = scene(p, k, TL)
    elif p['src'] == 'C':                                  # the outside clip, inside a player window over the old desktop
        fr = player_bg().copy()
        (ch, (px, py)) = fx.player_chrome(CLIP_FILE, min(1.0, 0.08 + 0.84 * k / max(1, p['n'] - 1)))
        x0, y0 = W / 2 - ch[0].shape[1] / 2, -18
        fx.blend(fr, ch, x0, y0)
        fr[int(y0 + py):int(y0 + py) + 720, int(x0 + px):int(x0 + px) + 960] = raw
    elif p['src'] == 'B':                                  # the posted video in a tall player, with strips from his screenshot of the post
        fr = desk_bg().copy()
        pic = fx.mosaic(raw, 34) if o.get('mystery') else raw
        (ch, (px, py)) = fx.vplayer_chrome('?????.mp4' if o.get('mystery') else o.get('title', WIN_FILE), min(1.0, 0.05 + 0.9 * k / max(1, p['n'] - 1)))
        x0, y0 = 96, -22
        fx.blend(fr, ch, x0, y0)
        fr[int(y0 + py):int(y0 + py) + 960, int(x0 + px):int(x0 + px) + 540] = pic
        if o.get('post'):
            a_ = fx.ease(k / 9.0)
            fx.blend(fr, fx.post_strip('head', 940), 730, 60 + (1 - a_) * 20, a_)
            ct = fx.post_strip('counts', 1080)
            if o.get('counts'):
                fx.blend_scaled(fr, ct, 730 + ct[0].shape[1] / 2, 262 + ct[0].shape[0] / 2, 1.0 + 0.03 * fx.ease(k / 12.0), a_)
            else:
                fx.blend(fr, ct, 730, 262 + (1 - a_) * 20, a_)
    elif p['kind'] == 'freeze' and o.get('look') == 'coming':
        fr = view_v(raw, TR[p['id']][0], 1.0 + 0.07 * fx.ease(k / max(1, p['n'] - 1)))
    elif p['kind'] == 'freeze':
        z0, z1 = o['z']
        uu = k / max(1, p['n'] - 1)
        e = 1 - (1 - uu) ** 2.2
        z = z0 + (z1 - z0) * e
        fr = view_v(raw, TR[p['id']][0], z, focus=o['face'], g=min(1.0, e * 1.05))
        fr = fx.bw_grain(fr, fx.ease(k / 7.0), p['i'] * 1000 + k)
        fx.vignette(fr, 0.5)
    elif p['src'] == 'V':
        tr = TR[p['id']]
        fr = view_v(raw, tr[min(k, len(tr) - 1)], TL.zoom_at(p, t))
    else:
        fr = view_w(raw, TL.zoom_at(p, t))
    if o.get('bwat') is not None and k / FPS >= o['bwat']:
        fr = fx.bw_grain(fr, fx.ease((k / FPS - o['bwat']) / 0.07), p['i'] * 1000 + k, grain=0)
    if o.get('hit') is not None and k / FPS >= o['hit']:
        fr = fx.bw_grain(fr, fx.ease((k / FPS - o['hit']) / 0.07), p['i'] * 1000 + k, grain=0)
    if p['kind'] in ('vo', 'title') and p['src'] in ('V', 'W', 'X'):        # the narrated pictures get a gentle film look
        fr = cv2.LUT(fr, fx.lut_cine())
        fx.vignette(fr, 0.32)
    a_in = max(0.0, 1 - k / 5.0) if p.get('trin') else 0.0
    a_out = max(0.0, 1 - (p['n'] - 1 - k) / 5.0) if p.get('trout') else 0.0
    for kind, a in ((p.get('trin'), a_in), (p.get('trout'), a_out)):
        if a > 0.01:
            if kind == 'zoom':
                fr = fx.zoom_blur(fr, a)
            elif kind == 'glitch':
                fr = fx.glitch(fr, a, p['i'] * 100 + k)
    return fr


def render_piece(i):
    p = TL.P[i]
    for k_ in [k_ for k_ in fx._cache if k_[0] in ('cap', 'phrase', 'lw', 'toast', 'counter')]:      # per piece: these grow to gigabytes over a long cut
        del fx._cache[k_]
    out = f'{B}/seg/{i:04d}.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast',
                            '-crf', '18', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                            '-an', out], stdin=subprocess.PIPE)
    pr = size = None
    if p['src'] != 'G':
        pr, size = reader(p, count=1 if p['kind'] == 'freeze' else None)
        nb = size[0] * size[1] * 3
    last = None
    for k in range(p['n']):
        raw = None
        if pr is not None:
            if p['kind'] == 'freeze' and last is not None:
                raw = last
            else:
                buf = pr.stdout.read(nb)
                raw = last if len(buf) < nb else np.frombuffer(buf, dtype=np.uint8).reshape(size[1], size[0], 3)
                last = raw
        fr = picture(p, k, raw, TR, TL)
        TL.draw(fr, (p['at'] + k) / FPS, p)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    enc.wait()
    if pr is not None:
        pr.wait()
    return i


def still(i, path, frac=0.5):
    p = TL.P[i]
    k = int(p['n'] * frac)
    raw = None
    if p['src'] != 'G':
        pr, size = reader(p, p['f0'] + (0 if p['kind'] == 'freeze' else k), 1)
        raw = np.frombuffer(pr.stdout.read(size[0] * size[1] * 3), dtype=np.uint8).reshape(size[1], size[0], 3)
        pr.wait()
    fr = picture(p, k, raw, TR, TL)
    TL.draw(fr, (p['at'] + k) / FPS, p)
    cv2.imwrite(path, fr, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return path


def stills(ids, frac=0.5):
    os.makedirs(B + '/st', exist_ok=True)
    sel = [p for p in TL.P if not ids or p['id'] in ids or p['id'].split('.')[0] in ids or p.get('base') in ids]
    from multiprocessing import Pool
    with Pool(4) as pool:
        pool.starmap(still, [(p['i'], f"{B}/st/{p['i']:04d}.jpg", frac) for p in sel])
    cols, tw, th = 5, 640, 360
    for s in range(0, len(sel), 30):
        grp = sel[s:s + 30]
        sh = np.zeros((((len(grp) + cols - 1) // cols) * th, cols * tw, 3), np.uint8)
        for k, p in enumerate(grp):
            im = cv2.resize(cv2.imread(f"{B}/st/{p['i']:04d}.jpg"), (tw, th), interpolation=cv2.INTER_AREA)
            cv2.putText(im, p['id'], (12, 350), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 5)
            cv2.putText(im, p['id'], (12, 350), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            sh[(k // cols) * th:(k // cols + 1) * th, (k % cols) * tw:(k % cols + 1) * tw] = im
        cv2.imwrite(f"{B}/st/sheet_{s // 30:02d}.jpg", sh, [cv2.IMWRITE_JPEG_QUALITY, 80])
        print(f"{B}/st/sheet_{s // 30:02d}.jpg", [p['id'] for p in grp])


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
    out = B + ('/final_1080.mp4' if FINAL else '/draft_1080.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/video.mp4', '-i', B + '/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-shortest', out], check=True)
    print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')


def sides():
    """for each piece under a counter: left or right top corner, whichever keeps clear of faces"""
    import reframe
    det = cv2.FaceDetectorYN.create(project.FACE_MODEL, '', (640, 360), 0.6, 0.3, 50)
    sc = {}
    for C in TL.counters:
        for p in TL.P:
            t0, t1 = p['at'] / FPS, (p['at'] + p['n']) / FPS
            if t1 <= C['a'] or t0 >= C['b'] or p['src'] not in ('V', 'W', 'X') or p['kind'] == 'freeze':
                continue
            key = p.get('base') or p['id']
            v = sc.setdefault(key, {'L': 0.0, 'R': 0.0})
            for frac in (0.25, 0.6, 0.9):
                k = int(p['n'] * frac)
                pr, size = reader(p, p['f0'] + k, 1)
                raw = np.frombuffer(pr.stdout.read(size[0] * size[1] * 3), dtype=np.uint8).reshape(size[1], size[0], 3)
                pr.wait()
                fr = picture(dict(p, trin=None, trout=None), k, raw, TR, TL)
                _, out = det.detect(cv2.resize(fr, (640, 360), interpolation=cv2.INTER_AREA))
                for o_ in (out if out is not None else []):
                    x, y, w, h = [float(c) * 3 for c in o_[:4]]
                    for side, (b0, b1) in (('L', (0, 770)), ('R', (1150, 1920))):
                        v[side] += max(0.0, min(x + w, b1) - max(x, b0)) * max(0.0, min(y + h, 300) - max(y, 0))
    out = {k_: ('R' if v['L'] > v['R'] * 1.2 + 3000 else 'L') for k_, v in sc.items()}
    json.dump(out, open(B + '/sides.json', 'w'))
    print('sides', len(out), 'on the right:', sorted(k_ for k_, s_ in out.items() if s_ == 'R'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    ids = set(sys.argv[2:]) or None
    if cmd == 'plan':
        plan()
    elif cmd == 'audio':
        audio()
    elif cmd == 'caps':
        b2.caps()
    elif cmd == 'track':
        track()
    elif cmd == 'trackseed':
        track(seed=True)
    elif cmd == 'tiles':
        b2.tiles()
    elif cmd == 'mux':
        mux()
    else:
        TL = Timeline()
        TR = json.load(open(B + '/tracks.json')) if os.path.exists(B + '/tracks.json') else {}
        if cmd == 'cues':
            ev = TL.events()
            json.dump(ev, open(B + '/events.json', 'w'), indent=0)
            from collections import Counter
            print('cues', len(ev), dict(Counter(e['k'] for e in ev)))
        elif cmd == 'sides':
            sides()
        elif cmd == 'stills':
            stills(ids)
        elif cmd == 'stills2':
            stills(ids, 0.85)
        elif cmd == 'stills0':
            stills(ids, 0.06)
        elif cmd == 'render':
            render(ids)
