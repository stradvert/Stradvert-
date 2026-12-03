# mk_engine.py : run in the project folder. Writes la.py (the long form engine for a trip that arrives as many clips) and skin.py (a clean look,
# no old-software skin) there, made from ../meme.py and ../retro.py. Every change is a named replacement that fails loudly if the source moved,
# so the single-raw engine stays untouched. Then: python3 la.py plan | audio | caps | track | sides | cues | stills | render | mux
import os, re, sys
B = os.getcwd()                                                   # the project folder (project.py and spec.py live there)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
R = os.path.dirname(HERE)                                         # video/long_form_assembly


def patch(t, old, new, n=1, name=''):
    assert t.count(old) == n, (name or old[:70], t.count(old))
    return t.replace(old, new)


# ===================================================================================================== la.py
t = open(R + '/meme.py').read()
t = patch(t, 'import retro as fx', 'import skin as fx', name='skin')
t = patch(t, "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))", "sys.path.insert(0, '" + R + "')", name='path')

t = patch(t, "ASRC = getattr(project, 'EXTRA_AUDIO', {})", '''SLOTS = getattr(project, 'SLOTS', None)                # a trip in many files, laid on one timeline: [{'name', 'path', 'kind', 'start', 'dur'}]


def locate(t):
    """the clip a time on the timeline falls in, and the seconds inside it"""
    for s in SLOTS:
        if s['start'] - 0.5 <= t < s['start'] + s['dur'] + 1.5:
            return s, max(0.0, t - s['start'])
    raise ValueError(f'no clip at {t}')


def src_in(src, t):
    """for a time on the many-clip timeline: (file, seconds into it, filter, frame size). None for a source that is one file"""
    if not SLOTS or src not in ('V', 'W'):
        return None
    s, lt = locate(t)
    if s['kind'] == 'g':        # camera glasses, 3:4: the full width, padded to a vertical frame (the picture sits in rows 240 to 1680)
        return s['path'], lt, 'fps=30,scale=1080:1440:flags=lanczos:in_color_matrix=bt709:out_range=pc,pad=1080:1920:0:240:black,format=bgr24', (1080, 1920)
    if s['kind'] == 'v':
        return s['path'], lt, 'fps=30,scale=1080:1920:flags=bicubic:in_color_matrix=bt709:out_range=pc,format=bgr24', (1080, 1920)
    if s['kind'] == 'p':        # a vertical clip sitting inside a wide export (608 columns from 656): cut it out and bring it up to a vertical frame
        return s['path'], lt, 'fps=30,crop=608:1080:656:0,scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_range=pc,format=bgr24', (1080, 1920)
    return s['path'], lt, 'fps=30,scale=1920:1080:flags=bicubic:in_color_matrix=bt709:out_range=pc,format=bgr24', (1920, 1080)


ASRC = getattr(project, 'EXTRA_AUDIO', {})''', name='slots')

# plan: a sync piece carries the counter it belongs to
t = patch(t, "boom=it.get('boom'), toast=it.get('toast'), hit=it.get('hit'), sfx=it.get('sfx'), z=it.get('z'), hask=it.get('hask')))",
          "boom=it.get('boom'), toast=it.get('toast'), hit=it.get('hit'), sfx=it.get('sfx'), z=it.get('z'), hask=it.get('hask'), ctr=it.get('ctr'), lift=it.get('lift'), pos=it.get('pos')))", name='ctr')
# drawn scenes come and go on the same soft zoom as a chapter
t = patch(t, "                p['trin'] = 'glitch'", "                p['trin'] = p['trin'] or 'zoom'", name='trin')
t = patch(t, "                p['trout'] = 'glitch'", "                p['trout'] = 'zoom'", name='trout')

# track: read the right clip
t = patch(t, '''            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{p['f0'] / FPS:.4f}", '-i', SRC['V'], '-frames:v', str(n), '-vf',
                                'select=not(mod(n\\\\,3)),scale=360:640', '-vsync', '0', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], capture_output=True)''',
          '''            v_ = src_in('V', p['f0'] / FPS)
            path_, lt_, vf_ = (v_[0], v_[1], v_[2].replace(',format=bgr24', '') + ',') if v_ else (SRC['V'], p['f0'] / FPS, '')
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{lt_:.4f}", '-i', path_, '-frames:v', str(n), '-vf',
                                vf_ + 'select=not(mod(n\\\\,3)),scale=360:640', '-vsync', '0', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], capture_output=True)''', name='track')

# a window can be nudged by hand after tracking ('dy': rows), to keep a sign or a hand out of the top or bottom
t = patch(t, "    return f\"{p['f0']}:{p['n']}:{p.get('cy')}:\" + json.dumps({k: o[k] for k in ('pan', 'fy', 'static') if k in o}, sort_keys=True)",
          "    return f\"{p['f0']}:{p['n']}:{p.get('cy')}:\" + json.dumps({k: o[k] for k in ('pan', 'fy', 'static', 'dy') if k in o}, sort_keys=True)", name='tkey')
t = patch(t, "        cache[k_] = T[p['id']]", "        if o.get('dy'):\n            T[p['id']] = [float(np.clip(v_ + o['dy'], 0, 1920 - 608)) for v_ in T[p['id']]]\n        cache[k_] = T[p['id']]", name='dy')
# counters: one per run of asks, each with its own title and size. A hook's own count shows the stamps only.
t = patch(t, '''        self.counters = []
        if ask_g and WALL_VO in self.vo:
            self.counters.append(dict(a=ask_g[0]['at'] / FPS - 0.1, b=self.vo[WALL_VO][0] + 0.15, asks=self.asks))''',
          '''        self.counters = []
        CT = getattr(project, 'COUNTERS', {})
        by = {}
        for a_ in self.asks:
            by.setdefault(self.first[a_['base']].get('ctr') or 'main', []).append(a_)
        for c_, asks_ in by.items():
            cfg = CT.get(c_, {})
            end_ = cfg.get('until')
            b_ = (self.vo[end_][0] + cfg.get('hold', 0.15)) if end_ in self.vo else asks_[-1]['t'] + 3.0
            self.counters.append(dict(a=self.gt[asks_[0]['base']][0] - 0.1, b=b_, asks=asks_, title=cfg.get('title', ''), total=cfg.get('total', len(asks_))))''', name='counters')
t = patch(t, "            self.counters.append(dict(a=self.hasks[0]['t'] - 0.6, b=(h_end or self.hasks[-1]['t'] + 1.25) + 0.2, asks=self.hasks))",
          "            self.counters.append(dict(a=self.hasks[0]['t'] - 0.6, b=(h_end or self.hasks[-1]['t'] + 1.25) + 0.2, asks=self.hasks, bare=True))", name='hook counter')
t = patch(t, '''            if not (C['a'] <= t < C['b'] and plain):
                continue
            done = [a for a in C['asks'] if a['t'] <= t]''',
          '''            if not (C['a'] <= t < C['b'] and plain):
                continue
            if C.get('bare'):                                              # a hook: each stamp pops and goes, no window
                for a_ in C['asks']:
                    dt_ = t - a_['t']
                    if 0 <= dt_ < 0.8:
                        fx.blend_scaled(fr, fx.stamp_img(a_['kind'], 250), W / 2, 330, max(0.05, fx.back(dt_ / 0.2)),
                                        min(1.0, dt_ / 0.06) * (1 - fx.ease((dt_ - 0.58) / 0.22)))
                continue
            tot_ = C.get('total', len(C['asks']))
            done = [a for a in C['asks'] if a['t'] <= t]''', name='bare')
t = patch(t, "            ov = fx.counter_img(shown)", "            ov = fx.counter_img(shown, C.get('title', ''), tot_)", name='counter img')
t = patch(t, "                bx, by = fx.chip_pos(len(shown) - 1, x0, y0)",
          "                bx, by = fx.chip_pos(done[-1]['pos'] if done[-1].get('pos') is not None else len(done) - 1, x0, y0, tot_)", name='chip1')
t = patch(t, "                tx, ty = fx.chip_pos(len(shown), x0, y0)",
          "                tx, ty = fx.chip_pos(fly['pos'] if fly.get('pos') is not None else len(vis_), x0, y0, tot_)", name='chip2')
t = patch(t, "            shown = [a['kind'] for a in (done[:-1] if fly else done)]",
          """            vis_ = done[:-1] if fly else done
            shown = [None] * max(tot_, len(C['asks']))
            for q_, a_ in enumerate(vis_):
                shown[a_['pos'] if a_.get('pos') is not None else q_] = a_['kind']""", name='shown')
t = patch(t, "                cx0, cy0 = 960 + (-170, 0, 170)[len(shown) % 3], 300",
          "                cx0, cy0 = o.get('pop') or (960 + (-170, 0, 170)[len(vis_) % 3], 300)     # 'pop': where this ask's stamp pops, when the middle of the frame is a head",
          name='cx0')
t = patch(t, "                self.asks.append(dict(t=when, kind=g['ask'], base=g['base']))",
          "                self.asks.append(dict(t=when, kind=g['ask'], base=g['base'], pos=self.first[g['base']].get('pos')))", name='pos')

# a small picture beside a reveal (the eye animation), and where the type sits over a drawn scene
t = patch(t, '''        # download pop-ups for the answers''',
          '''        pp = o.get('pip')
        if pp and p['kind'] == 'sync':
            fx.pip(fr, pp[0], t - self.gt[p['base']][0] - pp[1], pp[2] if len(pp) > 2 else 4.6)
        # download pop-ups for the answers''', name='pip')
t = patch(t, '''                            cy_ = {'old_places': 820, 'old_pick': 820}.get(o.get('scene'), 760 if o.get('scene') else 600)
                            fx.draw_phrase(fr, nx['text'], t - nx['s'], nx['e'] - nx['s'], cy=cy_, times=nx.get('times'))''',
          '''                            ta_ = fx.type_at(o['scene']) if o.get('scene') else (600, 108, 'big')
                            cy_, sz_, mode_ = ta_[:3]
                            cx_, mw_ = (ta_[3], ta_[4]) if len(ta_) > 3 else (W / 2, 1560)
                            if mode_ == 'pill':
                                ov = fx.pill_img(('nar', nx['text']), nx['text'].replace('*', ''), 'm7', 40, fg=(255, 255, 255), bg=fx.INK, alpha=225, padx=34, pady=18, radius=36)
                                fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, cy_, fx.ease((t - nx['s']) / 0.14))
                            elif mode_ == 'big':
                                fx.draw_phrase(fr, nx['text'], t - nx['s'], nx['e'] - nx['s'], cy=cy_, size=sz_, cx=cx_, maxw=mw_, times=nx.get('times'))''', name='type')
t = patch(t, "            lab = f'{LABEL}   raw {int(st // 60)}:{int(st % 60):02d}' if p['src'] in ('V', 'W') else LABEL",
          '''            lab = LABEL
            if p['src'] in ('V', 'W'):
                if SLOTS:
                    s_, lt_ = locate(st)
                    lab = f"{LABEL}   {s_['name']} {int(lt_ // 60)}:{int(lt_ % 60):02d}"
                else:
                    lab = f'{LABEL}   raw {int(st // 60)}:{int(st % 60):02d}\'''', name='label')

# a waiting note sits under a drawn card, not on top of it
t = patch(t, "                        fx.blend(fr, nv, W / 2 - nv[0].shape[1] / 2, 300)", "                        fx.blend(fr, nv, W / 2 - nv[0].shape[1] / 2, 610 if o.get('scene') else 300)", name='note y')
# reader: the many-clip timeline
t = patch(t, '''    t = (p['f0'] if start is None else start) / FPS
    n = p['n'] if count is None else count
    if p['src'] == 'V':
        vf, size = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', (1080, 1920)''',
          '''    t = (p['f0'] if start is None else start) / FPS
    n = p['n'] if count is None else count
    v_ = src_in(p['src'], t)
    if v_:
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{v_[1]:.4f}', '-i', v_[0], '-frames:v', str(n), '-vf', v_[2], '-f', 'rawvideo', '-'],
                              stdout=subprocess.PIPE, bufsize=10 ** 8)
        return pr, v_[3]
    if p['src'] == 'V':
        vf, size = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', (1080, 1920)''', name='reader')

# scenes are drawn by the skin
a = t.index('def scene(p, k, TL):')
b = t.index('def desk_bg():')
t = t[:a] + '''def scene(p, k, TL):
    """a drawn scene: the skin decides what it looks like. the same scene under several lines in a row runs as one"""
    P, name = TL.P, p['opts']['scene']
    i = j = p['i']
    while i > 0 and (P[i - 1].get('opts') or {}).get('scene') == name:
        i -= 1
    while j + 1 < len(P) and (P[j + 1].get('opts') or {}).get('scene') == name:
        j += 1
    return fx.scene(name, (p['at'] + k - P[i]['at']) / FPS, (P[j]['at'] + P[j]['n'] - P[i]['at']) / FPS, p, TL)


''' + t[b:]
# a vertical shot can be held on a point by hand ('focus': (x, y) in the 1080 x 1920 frame, 'zoom'): someone small at the edge of the frame
t = patch(t, """    elif p['src'] == 'V':
        tr = TR[p['id']]
        fr = view_v(raw, tr[min(k, len(tr) - 1)], TL.zoom_at(p, t))""",
          """    elif p['src'] == 'V':
        tr = TR[p['id']]
        if o.get('focus'):
            fr = view_v(raw, tr[min(k, len(tr) - 1)], o.get('zoom', 1.3), focus=o['focus'], g=1.0)
        else:
            fr = view_v(raw, tr[min(k, len(tr) - 1)], TL.zoom_at(p, t))""", name='focus')
# only a no drops the picture to black and white
t = patch(t, "    if o.get('hit') is not None and k / FPS >= o['hit']:\n        fr = fx.bw_grain(",
          "    if o.get('hit') is not None and k / FPS >= o['hit'] and o.get('hk', 'no') == 'no':\n        fr = fx.bw_grain(", name='bw')
# a stranger's quiet reply next to his loud line can be lifted (lift=[(from, to, gain)] in seconds of the piece's own sound)
t = patch(t, '''            for (b0, b1) in p.get('bleeps') or []:''',
          '''            for (l0, l1, lg) in p.get('lift') or []:
                j0, j1 = max(0, int(l0 * SR) - a), min(n, int(l1 * SR) - a)
                if j1 > j0:
                    r_ = min(int(0.02 * SR), (j1 - j0) // 2)
                    w_ = np.ones(j1 - j0)
                    w_[:r_] = np.linspace(0, 1, r_)
                    w_[-r_:] = np.linspace(1, 0, r_)
                    x[j0:j1] = x[j0:j1] * (1 + (lg - 1) * w_)
            for (b0, b1) in p.get('bleeps') or []:''', name='lift')
import vlog_cut                                                   # the vlog cut: beat grid, bars, flashes, speed, place titles, raw voice lines
t = vlog_cut.apply(t, patch)
import cinematic                                                  # the cinematic pass: one grade, big type, quiet titles, bars that ease
t = cinematic.apply(t, patch)
import retention
t = retention.captions(retention.apply(t, patch))
import glass
t = glass.apply(t, patch)
import moves                                                      # graphics that move in place of an asset he does not have
t = moves.apply(t, patch)
import stab                                                       # steady b-roll (held still, or one even move) and a bleep in a raw-voice line
t = stab.apply(t, patch)
open(B + '/la.py', 'w').write(t)

# ===================================================================================================== skin.py
s = open(R + '/retro.py').read()
s = patch(s, "LIME = (190, 240, 0)          # the yellow-green of the lime in the old logo", "LIME = (252, 239, 0)          # his yellow (the name stays so the engine's calls still fit)", name='yellow')
a = s.index('CW, CH = 716, 250')
b = s.index('def stamp_img(kind, size=200):')
s = s[:a] + open(HERE + '/skin_counter.py').read() + '\n\n' + s[b:]
s += '\n\n' + open(HERE + '/skin_scenes.py').read()
s += vlog_cut.SKIN
s += cinematic.SKIN
s = glass.skin(s)
s = moves.skin(s)
open(B + '/skin.py', 'w').write(s)
print('la.py', len(t.split('\n')), 'lines; skin.py', len(s.split('\n')), 'lines')
