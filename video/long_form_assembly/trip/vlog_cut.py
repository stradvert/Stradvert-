# vlog_cut.py : the vlog cut, on top of the many-clip engine (mk_engine.py applies it). First used 30 Nov 2026, when a first draft in
# the plain look came back as "could be edited into a more creative vlog style edit, minimal but well cut, with trailer hook, fast
# cuts and dramatic music". Cuts on the beat, letterbox bars for a trailer open, flashes and kicks on cuts, speed ramps, place
# titles over a run of shots, name tags, his own voice from the raw over other pictures (an L-cut), and plain subtitles for lines
# he has not recorded. Every change is a named replacement.


def apply(t, patch):
    # ---------------------------------------------------------------- plan: states, the beat grid, a line whose sound is the raw
    t = patch(t, '''    chap = label = None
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
            if va:''', '''    chap = label = None
    newch = False
    stx, gcur, hard = {}, None, False
    for it in spec.SEQ:
        k = it['k']
        if k == 'ch':
            chap, label, newch = it['title'], it['label'], True
            hard = bool(it.get('hard'))
            continue
        if k == 'st':                                           # a state every piece after it carries (letterbox bars, the music level)
            stx = {a_: b_ for a_, b_ in dict(stx, **it['set']).items() if b_ is not None}
            continue
        if k == 'grid':                                         # cuts on the beat from here: (seconds a beat, steps a beat)
            gcur = (it['beat'], it.get('div', 1), len(P)) if it.get('beat') else None
            continue
        add = []
        if k == 'vo':
            n = round((it.get('dur') or lf.vo_dur(it['text'])) * FPS)
            va = it['id'] in VOL
            snd = None
            if it.get('snd'):                                   # the line's sound is his own voice from the raw, laid over other pictures
                s0, s1 = lf.quiet(it['snd'][0] - 0.04, it['snd'][0] + 0.05), lf.quiet(it['snd'][1] - 0.04, it['snd'][1] + 0.05)
                snd, va = (s0, s1), True
                n = int(np.ceil((s1 - s0) * FPS)) + 2
            if va and not snd:''', name='plan states')
    t = patch(t, "gain=it['nat'], note=(o.get('note') if own else it.get('note')), style=it.get('style'), va=va))",
              "gain=it['nat'], note=(o.get('note') if own else it.get('note')), style=it.get('style'), va=va, snd=snd))", name='snd on piece')
    t = patch(t, '''        for a in add:
            a.update(dict(ch=chap, chl=label))
            a['chfirst'] = newch
            newch = False
            P.append(a)
    t = 0
    for i, p in enumerate(P):
        p['i'] = i''', '''        for a in add:
            a.update(dict(ch=chap, chl=label))
            a.update(stx)
            if gcur:
                a['grid'] = gcur
            a['chfirst'] = newch
            if newch and hard:
                a['hard'] = True
            newch = False
            P.append(a)
    t, gid, org = 0, None, 0                                    # cuts on the beat: every piece that is not speech ends on the nearest grid line
    for i, p in enumerate(P):
        g = p.get('grid')
        if g:
            if g[2] != gid:
                gid, org = g[2], t
            if p['kind'] != 'sync':
                step = g[0] / g[1] * FPS
                k_ = max(1, round((t + p['n'] - org) / step))
                if p.get('va') and (i + 1 == len(P) or P[i + 1].get('vo') != p.get('vo')):
                    k_ = int(np.ceil((t + p['n'] - org) / step - 1e-6))        # a spoken line is never cut short
                while org + round(k_ * step) - t < max(4, 0.45 * step):
                    k_ += 1
                p['n'] = int(org + round(k_ * step) - t)
        else:
            gid = None
        t += p['n']
    for i, p in enumerate(P):                                   # letterbox bars slam in on their first piece and open on a title
        if p.get('bars'):
            if i == 0 or not P[i - 1].get('bars'):
                p['bars'] = 'in'
            elif p['kind'] == 'title':
                p['bars'] = 'out'
    t = 0
    for i, p in enumerate(P):
        p['i'] = i''', name='grid snap')
    t = patch(t, "        if p.get('chfirst') and i > 0:\n            p['trin'] = 'zoom'", "        if p.get('chfirst') and i > 0 and not p.get('hard'):\n            p['trin'] = 'zoom'", name='hard cut')

    # ---------------------------------------------------------------- audio: his raw voice over other pictures
    t = patch(t, "    print('voiceover lines laid in:', len(first))", '''    seen_ = set()
    for p in P:                                              # his own voice from the raw, carried over other pictures
        if p['kind'] == 'vo' and p.get('snd') and p['vo'] not in seen_:
            seen_.add(p['vo'])
            s0, s1 = p['snd']
            a_, n_ = int(s0 * SR), int((s1 - s0) * SR)
            x = (1 - DN) * raw[a_:a_ + n_].astype(np.float32) + DN * dn[a_ + 480:a_ + n_ + 480].astype(np.float32)
            bl = np.sqrt((x[:len(x) // 2400 * 2400].reshape(-1, 2400) ** 2).mean(axis=1))
            x = x * float(np.clip(2600.0 / (np.sqrt((np.sort(bl)[len(bl) // 2:] ** 2).mean()) + 1e-6), 0.4, 9.0))
            fi, fo = int(0.008 * SR), int(0.014 * SR)
            x[:fi] *= np.linspace(0, 1, fi)
            x[-fo:] *= np.linspace(1, 0, fo)
            i0 = p['at'] * SPF + SPF
            m_ = min(len(x), total - i0)
            out[i0:i0 + m_] += x[:m_]
    print('voiceover lines laid in:', len(first), 'raw voice lines:', len(seen_))''', name='snd audio')

    t = patch(t, "        if p['kind'] == 'vo' and p.get('va'):\n            first.setdefault(p['vo'], p['at'])",
              "        if p['kind'] == 'vo' and p.get('va') and not p.get('snd'):\n            first.setdefault(p['vo'], p['at'])", name='va not snd')
    # the hook's stamps: each X or tick belongs to its own shot and goes with it, and makes no counter tick
    t = patch(t, "                    if 0 <= dt_ < 0.8:\n                        fx.blend_scaled(fr, fx.stamp_img(a_['kind'], 250), W / 2, 330,",
              "                    if 0 <= dt_ < 0.8 and a_['base'] in (p['id'], p.get('base')):\n                        fx.blend_scaled(fr, fx.stamp_img(a_['kind'], 250), W / 2, 330,", name='stamp own shot')
    t = patch(t, """        for a in self.asks + self.hasks:
            ev.append(dict(t=a['t'], k='ask_' + a['kind']))
            ev.append(dict(t=a['t'] + 0.78, k='tick'))""", """        for a in self.asks + self.hasks:
            ev.append(dict(t=a['t'], k='ask_' + a['kind']))
            if a in self.asks:
                ev.append(dict(t=a['t'] + 0.78, k='tick'))""", name='no hook tick')
    # ---------------------------------------------------------------- captions for those lines
    t = patch(t, '''# ================================================================================================= the timeline of overlays''',
              '''def caps_snd():
    """word by word captions for the lines whose sound is his raw voice (the caption aligner only reads speech pieces)"""
    import scipy.signal as ss
    P = edl()
    w = wave.open(B + '/mix_raw.wav')
    mix = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    out = [c for c in json.load(open(B + '/caps.json')) if not c.get('snd')]
    seen = {}
    for p in P:
        if p['kind'] == 'vo' and p.get('snd'):
            seen.setdefault(p['vo'], [p['at'], p['at'] + p['n'], p])
            seen[p['vo']][1] = p['at'] + p['n']
    for vid, (a, b, p) in seen.items():
        t0, end = a / FPS, b / FPS
        ws = p['text'].split()
        al = b2.ctc_align(ss.resample_poly(mix[a * SPF:b * SPF], 1, 3), ws)
        words = [[wd, round(t0 + x, 3), round(t0 + y, 3)] for wd, (x, y) in zip(ws, al)]
        cg, cur = [], []
        for i, (wd, x, y) in enumerate(words):
            cur.append([wd, x, y])
            gap = (words[i + 1][1] - y) if i + 1 < len(words) else 9
            chars = sum(len(c[0]) for c in cur) + len(cur) - 1
            nxt = len(words[i + 1][0]) if i + 1 < len(words) else 0
            if wd[-1] in '.?!' or len(cur) >= 4 or chars + 1 + nxt > 24 or gap > 0.55 or (wd[-1] == ',' and len(cur) >= 3):
                cg.append(cur)
                cur = []
        if cur:
            cg.append(cur)
        for i, c in enumerate(cg):
            s = max(t0, c[0][1] - 0.06)
            e = min(end, (cg[i + 1][0][1] - 0.04) if i + 1 < len(cg) else end, c[-1][2] + 0.7)
            out.append(dict(s=round(s, 3), e=round(max(e, s + 0.2), 3), words=c, base=vid, snd=True))
    out.sort(key=lambda c: c['s'])
    json.dump(out, open(B + '/caps.json', 'w'))
    print('caption groups with the raw voice lines', len(out))


# ================================================================================================= the timeline of overlays''', name='caps_snd')
    t = patch(t, "    elif cmd == 'caps':\n        b2.caps()", "    elif cmd == 'caps':\n        b2.caps()\n        caps_snd()", name='caps cmd')

    # ---------------------------------------------------------------- timeline: phrases on the beat, subtitles, place titles
    t = patch(t, '''            ph = p.get('ty') or auto_phrases(p['text'])
            wts = [len(x.replace('*', '').split()) + 1.2 for x in ph]''',
              '''            ph = p.get('ty') or auto_phrases(p['text'], 46 if p.get('style') == 'sub' else 26)
            wts = [len(x.replace('*', '').split()) + 1.2 for x in ph]
            if all(re.match(r'^!?[0-9.]+[|]', x) for x in ph):          # 'beats|phrase': each phrase holds for that share of the line (so it changes on a cut)
                wts = [float(x.lstrip('!').split('|')[0]) for x in ph]
                ph = [('!' if x.startswith('!') else '') + x.split('|', 1)[1] for x in ph]''', name='phrase weights')
    t = patch(t, "                self.nar.append(dict(s=t, e=t + d, text=x.lstrip('!'), show=not x.startswith('!'), vo=vid, style=p.get('style'), note=p.get('note')))",
              "                self.nar.append(dict(s=t, e=t + d, text=x.lstrip('!'), show=(not x.startswith('!')) and not p.get('snd'), vo=vid, style=p.get('style'), note=p.get('note')))",
              name='snd no type')
    t = patch(t, '''        # the asks
        self.asks = []''', '''        self.overs = {}                                       # a place title that runs over several shots
        for p in P:
            ov_ = (p.get('opts') or {}).get('over')
            if ov_:
                g_ = self.overs.setdefault(ov_[0], dict(s=p['at'] / FPS, e=0.0, small=ov_[1], big=ov_[2]))
                g_['e'] = (p['at'] + p['n']) / FPS
        # the asks
        self.asks = []''', name='overs')

    # ---------------------------------------------------------------- zoom: a kick on a cut, and b-roll without a line can push too
    t = patch(t, '''        if p['kind'] in ('vo', 'title') and 'pan' not in o:
            u = (t - p['at'] / FPS) / max(1e-6, p['n'] / FPS)
            return 1.0 + o.get('push', 0.055) * u
        return 1.0''', '''        if p['kind'] in ('vo', 'title', 'nat') and 'pan' not in o:
            dt_ = t - p['at'] / FPS
            z = 1.0 + o.get('push', 0.0 if p['kind'] == 'nat' else 0.055) * dt_ / max(1e-6, p['n'] / FPS)
            if o.get('kick'):                                              # the picture lands big and settles: a hit on the cut
                z += o['kick'] * (1 - fx.ease(dt_ / 0.24))
            return z
        return 1.0''', name='kick')
    t = patch(t, '''        if o.get('hit') is not None:
            return 1.0 + 0.07 * fx.ease((t - p['at'] / FPS - o['hit']) / 0.08)''',
              '''        if o.get('hit') is not None:
            return 1.0 + 0.07 * fx.ease((t - p['at'] / FPS - o['hit']) / 0.08) + o.get('kick', 0.0) * (1 - fx.ease((t - p['at'] / FPS) / 0.24))''', name='kick hit')

    # ---------------------------------------------------------------- sound cues for the new moves
    t = patch(t, '''            if p.get('trin') == 'zoom':
                ev.append(dict(t=at - 0.2, k='whoosh'))''', '''            o_ = p.get('opts') or {}
            if o_.get('flash') and (p['kind'] != 'sync' or p['id'] == self.first[p['base']]['id']):
                ev.append(dict(t=at - 0.05, k='cut'))
            if p.get('bars') == 'in':
                ev.append(dict(t=at, k='slam'))
            for kind_, off_ in o_.get('cue') or []:
                ev.append(dict(t=at + off_, k=kind_, d=o_.get('cue_d', 1.0)))
            if p.get('trin') == 'zoom':
                ev.append(dict(t=at - 0.2, k='whoosh'))''', name='cues')
    t = patch(t, '''        for c in self.chap:
            ev.append(dict(t=c['s'], k='chapter'))''', '''        for c in self.chap:
            ev.append(dict(t=c['s'], k='chapter'))
        for g_ in self.overs.values():
            ev.append(dict(t=g_['s'], k='stinger'))''', name='stinger cue')

    # ---------------------------------------------------------------- drawing: bars, place titles, name tags, captions clear of the bars
    t = patch(t, '''    def draw(self, fr, t, p):
        u = t - p['at'] / FPS
        o = p.get('opts') or {}
''', '''    def draw(self, fr, t, p):
        u = t - p['at'] / FPS
        o = p.get('opts') or {}
        bar_ = p.get('bars')
        if bar_:                                                           # a trailer's letterbox: in with the first hit, open on the title
            bh_ = int(132 * (fx.ease(u / 0.14) if bar_ == 'in' else (1 - fx.ease((u - 0.2) / 0.45)) if bar_ == 'out' else 1.0))
            if bh_ > 0:
                fr[:bh_] = 0
                fr[H - bh_:] = 0
        if o.get('over'):
            g_ = self.overs[o['over'][0]]
            fx.stinger(fr, g_['small'], g_['big'], t - g_['s'], g_['e'] - g_['s'])
        if o.get('tag'):
            ga_, gb_ = self.gt[p['base']] if p['kind'] == 'sync' else (p['at'] / FPS, (p['at'] + p['n']) / FPS)
            fx.name_tag(fr, o['tag'], t - ga_, gb_ - ga_)
''', name='bars')
    t = patch(t, "                fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, 868 + (1 - a) * 14, 0.35 + 0.65 * a)",
              "                fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, (758 if p.get('bars') else 868) + (1 - a) * 14, 0.35 + 0.65 * a)", name='cap y')
    t = patch(t, "                            ta_ = fx.type_at(o['scene']) if o.get('scene') else (600, 108, 'big')",
              "                            ta_ = fx.type_at(o['scene']) if o.get('scene') else ((790, 86, 'big') if p.get('bars') else (600, 108, 'big'))", name='type y')
    t = patch(t, '''                    elif nx['show']:
                        if p['src'] == 'B':''', '''                    elif nx['show'] and nx.get('style') == 'sub' and not o.get('scene'):       # the minimal look: a line he will say, as a subtitle
                        ov = fx.sub_img(nx['text'])
                        a_ = fx.ease((t - nx['s']) / 0.12)
                        fx.blend(fr, ov, W / 2 - ov[0].shape[1] / 2, (772 if p.get('bars') else 886) + (1 - a_) * 10, a_)
                    elif nx['show']:
                        if p['src'] == 'B':''', name='sub style')

    # ---------------------------------------------------------------- pictures: a flash on a cut, the film look on chosen b-roll, speed
    t = patch(t, "            fr = view_v(raw, tr[min(k, len(tr) - 1)], o.get('zoom', 1.3), focus=o['focus'], g=1.0)",
              """            fo_ = o['focus']
            if o.get('focus2'):                              # the point moves, slow then fast: someone coming down
                u_ = (k / max(1, p['n'] - 1)) ** 2
                fo_ = (fo_[0] + (o['focus2'][0] - fo_[0]) * u_, fo_[1] + (o['focus2'][1] - fo_[1]) * u_)
            fr = view_v(raw, tr[min(k, len(tr) - 1)], o.get('zoom', 1.3), focus=fo_, g=1.0)""", name='moving focus')
    t = patch(t, "    a_in = max(0.0, 1 - k / 5.0) if p.get('trin') else 0.0", '''    if o.get('flash') and k < 4 and (p['kind'] != 'sync' or p['id'] == TL.first[p['base']]['id']):      # on speech: only where the ask starts
        a_ = (0.82, 0.5, 0.26, 0.1)[k] * float(o['flash'])
        fr = cv2.addWeighted(fr, 1 - a_, np.full_like(fr, 255), a_, 0)
    a_in = max(0.0, 1 - k / 5.0) if p.get('trin') else 0.0''', name='flash')
    t = patch(t, "    if p['kind'] in ('vo', 'title') and p['src'] in ('V', 'W', 'X'):        # the narrated pictures get a gentle film look",
              "    if (p['kind'] in ('vo', 'title') or o.get('cine')) and p['src'] in ('V', 'W', 'X'):        # the narrated pictures get a gentle film look", name='cine')
    t = patch(t, '''    v_ = src_in(p['src'], t)
    if v_:
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{v_[1]:.4f}', '-i', v_[0], '-frames:v', str(n), '-vf', v_[2], '-f', 'rawvideo', '-'],
                              stdout=subprocess.PIPE, bufsize=10 ** 8)
        return pr, v_[3]''', '''    v_ = src_in(p['src'], t)
    if v_:
        sp_ = (p.get('opts') or {}).get('speed')
        lt_, vf_ = v_[1], v_[2]
        if sp_:                                              # fast forward or slow motion: frame k shows the source at k x speed
            lt_ = src_in(p['src'], p['f0'] / FPS)[1] + (t - p['f0'] / FPS) * sp_
            vf_ = f'setpts=PTS/{sp_},' + vf_
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{lt_:.4f}', '-i', v_[0], '-frames:v', str(n), '-vf', vf_, '-f', 'rawvideo', '-'],
                              stdout=subprocess.PIPE, bufsize=10 ** 8)
        return pr, v_[3]''', name='speed')
    t = patch(t, "json.dumps({k: o[k] for k in ('pan', 'fy', 'static', 'dy') if k in o}, sort_keys=True)",
              "json.dumps({k: o[k] for k in ('pan', 'fy', 'static', 'dy', 'speed') if k in o}, sort_keys=True)", name='tkey speed')
    t = patch(t, "            path_, lt_, vf_ = (v_[0], v_[1], v_[2].replace(',format=bgr24', '') + ',') if v_ else (SRC['V'], p['f0'] / FPS, '')",
              "            path_, lt_, vf_ = (v_[0], v_[1], v_[2].replace(',format=bgr24', '') + ',') if v_ else (SRC['V'], p['f0'] / FPS, '')\n"
              "            if o.get('speed'):\n                vf_ = f\"setpts=PTS/{o['speed']},\" + vf_", name='track speed')
    return t


SKIN = r'''

# ------------------------------------------------------------------------------------------------ draft 2: the vlog cut
def sub_img(text):
    """a line he has not recorded yet, as a plain subtitle (the minimal look: no big type over the picture)"""
    k = ('sub', text)
    if k in _cache:
        return _cache[k]
    f = F('m7', 44)
    plain = text.replace('*', '')
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = d0.textlength(plain, font=f)
    lay = Image.new('RGBA', (int(tw) + 96, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([14, 12, int(tw) + 82, 86], 22, fill=INK + (200,))
    d.text((48, 21), plain, font=f, fill=(255, 255, 255, 255))
    _cache[k] = to_np(shadowed(lay, 8, 0.4, 3))
    return _cache[k]


def stinger(fr, small, big, u, dur):
    """a place title over a run of fast shots: a small line, a rule, a big line. it lands hard and leaves with the last shot"""
    a = ease(u / 0.12) * (1 - ease((u - (dur - 0.16)) / 0.16))
    if a <= 0.01:
        return
    fr[:] = (fr.astype(np.float32) * (1 - 0.36 * a)).astype(np.uint8)
    k = ('sting', small, big)
    if k not in _cache:
        d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
        size = 150
        fb = F('black', size)
        tw = d0.textlength(big, font=fb)
        while tw > 1640 and size > 70:
            size = int(size * 0.94)
            fb = F('black', size)
            tw = d0.textlength(big, font=fb)
        fs, sp = F('m8', 36), 11
        sw = sum(d0.textlength(c, font=fs) + sp for c in small) - sp
        wd = int(max(tw, sw)) + 140
        lay = Image.new('RGBA', (wd, size + 190), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        x = wd / 2 - sw / 2
        for c in small:
            d.text((x, 30), c, font=fs, fill=LIME + (255,))
            x += d0.textlength(c, font=fs) + sp
        d.rectangle([wd / 2 - 50, 90, wd / 2 + 50, 96], fill=LIME + (255,))
        d.text((wd / 2 - tw / 2, 108), big, font=fb, fill=(255, 255, 255, 255))
        _cache[k] = to_np(shadowed(lay, 16, 0.62, 7))
    blend_scaled(fr, _cache[k], W / 2, H / 2 - 6, 1.2 - 0.2 * ease(u / 0.15) + 0.03 * u / max(dur, 1e-6), a)


def name_tag(fr, tag, u, dur):
    """who this is, lower left: a name on a dark plate with a yellow edge, and a small second line"""
    name, sub = (tag[0], tag[1]) if isinstance(tag, (list, tuple)) else (tag, None)
    k = ('tag', name, sub)
    if k not in _cache:
        fn, fs = F('m8', 46), F('m6', 26)
        d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
        w_ = int(max(d0.textlength(name, font=fn), d0.textlength(sub, font=fs) if sub else 0)) + 76
        h_ = 78 + (38 if sub else 0)
        lay = Image.new('RGBA', (w_ + 40, h_ + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle([20, 20, 20 + w_, 20 + h_], 14, fill=INK + (228,))
        d.rounded_rectangle([20, 20, 31, 20 + h_], 5, fill=LIME + (255,))
        d.text((52, 30), name, font=fn, fill=(255, 255, 255, 255))
        if sub:
            d.text((53, 88), sub, font=fs, fill=(205, 205, 205, 255))
        _cache[k] = to_np(shadowed(lay, 10, 0.5, 4))
    a_in = ease((u - 0.2) / 0.2)
    a = a_in * (1 - ease((u - min(dur - 0.25, 3.6)) / 0.25))
    if a > 0.01:
        blend(fr, _cache[k], 64 - (1 - a_in) * 44, 610, a)
'''
