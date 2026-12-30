"""The collage stage: put sprites on a parchment table, move them like cut-out animation, and write the picture.

    ad = Ad('ads/my-ad')                      # reads vo/words.json (made by vo.py)
    t = ad.cue('radio')                        # the moment the voice says "radio" (nth=2 for the second time)
    ad.page(t, 'teal', frm='left')             # a new backdrop sheet slides over everything on the table
    ad.add(sprite, x, y, t, enter='slap')      # a piece arrives on its word; it stays until the next page covers it
    ad.captions()                              # word-timed caption slips, above the bottom fifth
    ad.render('out/ad.mp4')                    # 1080 x 1920, 30 fps, pieces move on twos

Every piece is cued to a spoken word, not to a time, so a re-recorded voiceover (python vo.py align ...) re-times the
whole ad without touching the scene file.
"""
import json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
from . import collage as C

W, H, FPS, STEP = 1080, 1920, 30, 2          # STEP 2 = drawings held for two frames (cut-out animation "on twos")
SAFE_TOP, SAFE_BOTTOM = int(H * .10), int(H * .80)


def back_out(u, s=1.7):
    u = min(max(u, 0), 1) - 1; return u * u * ((s + 1) * u + s) + 1


class Piece:
    def __init__(s, **k): s.__dict__.update(k)


class Ad:
    def __init__(s, folder, lead=.3, tail=1.6):
        s.dir = folder; v = json.load(open(os.path.join(folder, 'vo', 'words.json')))
        s.lead = lead; s.words = v['words']; s.lines = {l['id']: l for l in v.get('lines', [])}
        s.dur = v['duration'] + lead + tail; s.pieces = []; s.pages = []; s.events = []; s._rc = {}; s.caps = []
        s.table = Image.fromarray(C.paper(W, H, 'paper', 11, .045)).convert('RGB')

    # ---- timing -------------------------------------------------------------------------------------------------
    def cue(s, word, nth=1, after=0.0, end=False):
        """Time (in the ad) at which the nth word matching `word` is spoken. `word` can be a line id from script.json."""
        if word in s.lines: return s.lines[word]['t1' if end else 't0'] + s.lead
        key = re.sub(r"[^a-z0-9']", '', word.lower()); n = 0
        for w in s.words:
            if w['t0'] + s.lead < after: continue
            if re.sub(r"[^a-z0-9']", '', w['w'].lower()).startswith(key):
                n += 1
                if n == nth: return (w['t1'] if end else w['t0']) + s.lead
        raise KeyError(f'the voiceover never says "{word}" (occurrence {nth}); words: ' + ' '.join(w['w'] for w in s.words))

    # ---- staging ------------------------------------------------------------------------------------------------
    def page(s, t, color, frm='left', seed=None, sfx='whoosh'):
        """A full sheet of colour paper slides in over the table and becomes the new backdrop."""
        seed = len(s.pages) * 7 + 3 if seed is None else seed
        edge = {'left': 'r', 'right': 'l', 'top': 'b', 'bottom': 't'}[frm]
        big = (W + 80, H) if frm in ('left', 'right') else (W, H + 80)
        s.pages.append(Piece(t=t, img=C.sheet(big[0], big[1], color, seed, 9, edge), frm=frm, color=color, dur=.34))
        s.pages.sort(key=lambda p: p.t)
        if sfx: s.events.append((t, sfx))

    def add(s, img, x, y, t, enter='slap', rot=0.0, z=0, until=None, sfx='auto', scale=1.0, hold=False, exit=None):
        """Place a sprite with its centre at (x, y), arriving at time t.
        enter: slap | pop | drop | left | right | up | down | cut (no move).  until: leave at this time (default: next page).
        hold=True keeps it on the table through page changes (logos, a running ruler)."""
        if scale != 1.0: img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
        if rot: img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        a = img.split()[3]; sh = Image.new('RGBA', (img.width + 80, img.height + 80), (0, 0, 0, 0))
        blur = Image.new('L', sh.size, 0); blur.paste(a, (40, 40)); blur = blur.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .42))
        sh.putalpha(blur)
        p = Piece(img=img, sh=sh, x=x, y=y, t=t, enter=enter, z=z, until=until, hold=hold, exit=exit, id=len(s.pieces))
        s.pieces.append(p)
        if sfx == 'auto': sfx = {'slap': 'slap', 'pop': 'pat', 'drop': 'thud', 'cut': None}.get(enter, 'slide')
        if sfx: s.events.append((t, sfx))
        return p

    def word(s, text, x, y, t, size=150, seed=0, per=.07, rot=0, z=5, until=None):
        """A word in ransom letters, one letter slapped down every `per` seconds."""
        for i, (sp, dx, dy, r) in enumerate(C.ransom(text, size, seed)):
            c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            s.add(sp, x + dx * c + dy * sn, y - dx * sn + dy * c, t + i * per, 'slap', rot + r, z, until, sfx='tick')

    def type(s, text, x, y, t, cps=26, rot=0, z=4, until=None, hold=False, **kw):
        """A typewriter slip: the paper arrives blank and the words type on, with key sounds."""
        full = C.slip(text, **kw); tw = full.width - 2 * kw.get('pad', (26, 16))[0] - 12
        p = s.add(C.slip(text, **{**kw, 'ink': kw.get('paper_', 'card')}), x, y, t, 'pop', rot, z, until, sfx='pat', hold=hold)
        p.typed = dict(text=text, kw={**kw, 'width': tw}, cps=cps, rot=rot, t0=t + .12)
        for k in range(0, len(text), 3): s.events.append((t + .12 + k / cps, 'key'))
        return p

    def captions(s, y=1430, size=60, max_chars=20, face='typeb'):
        """Word-timed caption slips: a few words at a time, the spoken word under a highlighter. Kept above the bottom fifth."""
        clauses = [[]]; chunks = []
        for i, w in enumerate(s.words):
            clauses[-1].append(i)
            if re.search(r'[.?!:,]$', w['w']) and i + 1 < len(s.words): clauses.append([])
        ln = lambda idx: len(' '.join(s.words[j]['w'] for j in idx))
        for cl in clauses:   # split a clause into the fewest lines that fit, as evenly as possible: no one-word orphans
            n = max(1, math.ceil(ln(cl) / max_chars))
            while True:
                q, r = divmod(len(cl), n); sizes = [q + (1 if k < r else 0) for k in range(n)]; cuts = [sum(sizes[:k]) for k in range(n + 1)]; parts = [cl[cuts[k]:cuts[k + 1]] for k in range(n) if cuts[k] < cuts[k + 1]]
                if all(ln(p) <= max_chars + 6 for p in parts) or n >= len(cl): break
                n += 1
            if len(parts) > 1 and len(parts[-1]) == 1 and ln(parts[-2] + parts[-1]) <= max_chars + 8: parts[-2:] = [parts[-2] + parts[-1]]
            chunks += parts
        for k, ch in enumerate(chunks):
            t0 = s.words[ch[0]]['t0'] + s.lead; t1 = (s.words[chunks[k + 1][0]]['t0'] + s.lead) if k + 1 < len(chunks) else s.words[ch[-1]]['t1'] + s.lead + .5
            s.caps.append(dict(idx=ch, t0=t0, t1=min(t1, s.words[ch[-1]]['t1'] + s.lead + .7), rot=(-1.2, 1.0, -.6, 1.4)[k % 4], y=y, size=size, face=face))

    # ---- drawing ------------------------------------------------------------------------------------------------
    def _scaled(s, p, k):
        key = (p.id, round(k, 2))
        if key not in s._rc: s._rc[key] = (p.img.resize((max(2, round(p.img.width * k)), max(2, round(p.img.height * k))), Image.BILINEAR),
                                             p.sh.resize((max(2, round(p.sh.width * k)), max(2, round(p.sh.height * k))), Image.BILINEAR))
        return s._rc[key]

    def _pose(s, p, t):
        """Where a piece is at time t: (dx, dy, scale, lift). Moves are stepped per drawing, overshoot and settle."""
        d = int((t - p.t) * FPS / STEP); u = (d + 1) / 5.0; e = p.enter; r = np.random.default_rng(p.id * 131 + d)
        jx, jy = (r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5)) if d < 7 else (0, 0)
        if e == 'cut' or d >= 7: return jx, jy, 1.0, 0.0
        if e == 'slap': return [(-26, -40, 1.22, 1.0), (-8, -12, 1.07, .45), (3, 3, .985, 0)][d] if d < 3 else (jx, jy, 1.0, 0)
        if e == 'pop': k = [.55, .95, 1.1, 1.03][d] if d < 4 else 1.0; return jx, jy, k, .3 * (d < 3)
        if e == 'drop':
            if d < 4: return 0, -(H * .9) * (1 - ((d + 1) / 4) ** 2), 1.0, .6
            return 0, [-34, -10, 0][min(d - 4, 2)], 1.0, .2
        dist = {'left': (-W, 0), 'right': (W, 0), 'up': (0, -H * .7), 'down': (0, H * .7)}[e]; k = 1 - back_out(u)
        return dist[0] * k + jx, dist[1] * k + jy, 1.0, .35 * (u < 1)

    def _page_pos(s, pg, t):
        u = (int((t - pg.t) * FPS / STEP) + 1) / (pg.dur * FPS / STEP); k = max(0.0, 1 - back_out(u, 1.1)) if u < 1 else 0.0
        return {'left': (-(W + 80) * k, 0), 'right': (-80 + (W + 80) * k, 0), 'top': (0, -(H + 80) * k), 'bottom': (0, -80 + (H + 80) * k)}[pg.frm]

    def frame(s, t):
        """One drawing: the table, the page that has landed and its pieces, any page still sliding in with its own
        pieces on top, then the pieces that stay through page changes, then the caption."""
        for p in s.pieces:
            if not hasattr(p, 'pg'): p.pg = max([i for i, pg in enumerate(s.pages) if pg.t <= p.t + 1e-6] or [-1])
        on = [p for p in s.pieces if p.t <= t and (p.until is None or t < p.until)]
        landed = max([i for i, pg in enumerate(s.pages) if t >= pg.t + pg.dur] or [-1])
        sliding = [i for i, pg in enumerate(s.pages) if pg.t <= t < pg.t + pg.dur]
        base = s.table.copy()
        if landed >= 0:
            x, y = s._page_pos(s.pages[landed], t); base.paste(s.pages[landed].img, (round(x), round(y)), s.pages[landed].img)
        s._draw(base, [p for p in on if p.pg == landed and not p.hold], t)
        for i in sliding:
            x, y = s._page_pos(s.pages[i], t); base.paste(s.pages[i].img, (round(x), round(y)), s.pages[i].img)
            s._draw(base, [p for p in on if p.pg == i and not p.hold], t)
        s._draw(base, [p for p in on if p.hold], t); s._caption(base, t); return base

    def _draw(s, base, pieces, t):
        for p in sorted(pieces, key=lambda p: (p.z, p.t, p.id)):
            dx, dy, k, lift = s._pose(p, t); rest = abs(k - 1) < .005; img, sh = (p.img, p.sh) if rest else s._scaled(p, k)
            ty = getattr(p, 'typed', None)
            if ty and rest:   # typed so far: same slip size, so the paper does not move while the words appear
                n = min(len(ty['text']), int(max(0.0, t - ty['t0']) * ty['cps'])); key = ('ty', p.id, n)
                if key not in s._rc:
                    im = C.slip(ty['text'][:n] + '\n' * ty['text'][n:].count('\n'), **ty['kw'])
                    s._rc[key] = im.rotate(ty['rot'], resample=Image.BICUBIC, expand=True) if ty['rot'] else im
                img = s._rc[key]
            cx, cy = p.x + dx, p.y + dy; so = 10 + 26 * lift
            base.paste(sh, (round(cx - sh.width / 2 + so), round(cy - sh.height / 2 + so * 1.3)), sh)
            base.paste(img, (round(cx - img.width / 2), round(cy - img.height / 2)), img)

    def _caption(s, base, t):
        for c in s.caps:
            if not (c['t0'] <= t < c['t1']): continue
            cur = max([i for i in c['idx'] if s.words[i]['t0'] + s.lead <= t + 1e-6] or [c['idx'][0]])
            key = ('cap', c['idx'][0], cur)
            if key not in s._rc:
                ws = [s.words[i]['w'] for i in c['idx']]; txt = ' '.join(ws); a = len(' '.join(ws[:c['idx'].index(cur)])) + (1 if cur != c['idx'][0] else 0)
                im = C.slip(txt, c['face'], c['size'], 'card', 'ink', pad=(30, 18), seed=c['idx'][0], hi=(a, a + len(ws[c['idx'].index(cur)])))
                im = im.rotate(c['rot'], resample=Image.BICUBIC, expand=True); a_ = im.split()[3]
                sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); bl = Image.new('L', sh.size, 0); bl.paste(a_, (30, 30))
                sh.putalpha(bl.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * .45))); s._rc[key] = (im, sh)
            im, sh = s._rc[key]; d = int((t - c['t0']) * FPS / STEP); oy = (-14, -4)[d] if d < 2 else 0
            base.paste(sh, (round(W / 2 - sh.width / 2 + 9), round(c['y'] + oy - sh.height / 2 + 12)), sh)
            base.paste(im, (round(W / 2 - im.width / 2), round(c['y'] + oy - im.height / 2)), im)

    # ---- output -------------------------------------------------------------------------------------------------
    def save_marks(s, **marks):
        """Times the sound needs: where the voice starts, where the score goes dark (the villain) and opens up (the product)."""
        os.makedirs(os.path.join(s.dir, 'out'), exist_ok=True)
        rnd = lambda v: {k: round(x, 3) for k, x in v.items()} if isinstance(v, dict) else round(v, 3)                     # scenes={name: time} rides along for check.py
        json.dump(dict(duration=round(s.dur, 3), lead=s.lead, **{k: rnd(v) for k, v in marks.items()}), open(os.path.join(s.dir, 'out', 'marks.json'), 'w'))
        json.dump(sorted(s.events), open(os.path.join(s.dir, 'out', 'events.json'), 'w'))

    def still(s, t, path, scale=.5):
        im = s.frame(t); im = im.resize((round(W * scale), round(H * scale)), Image.LANCZOS) if scale != 1 else im
        im.save(path, quality=88); return path

    def render(s, out, crf=19):
        n = int(math.ceil(s.dur * FPS / STEP)); os.makedirs(os.path.dirname(out), exist_ok=True)
        vf = f"vignette=PI/4.6,noise=alls=7:allf=t+u,format=yuv420p"
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS // STEP), '-i', '-',
                               '-vf', f'fps={FPS},{vf}', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        for i in range(n):
            ff.stdin.write(s.frame(i * STEP / FPS + 1e-4).tobytes())
            if i % 60 == 0: print(f'  drawing {i}/{n}', file=sys.stderr, flush=True)
        ff.stdin.close(); ff.wait(); return out
