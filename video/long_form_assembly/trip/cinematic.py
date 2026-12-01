# cinematic.py : the cinematic pass on the vlog cut (mk_engine.py applies it after vlog_cut). First used 1 Dec 2026, when the vlog cut came
# back as "isn't cinematic and clean enough", "the narrator text shouldn't be so small at bottom, should have more focus". One film
# grade on every live picture, the narrator's lines as big type in the middle of the frame (or where the shot says: ty=(y, size) or
# ty=(y, size, 'big', x, width)), quiet place titles, bars that ease in and out around a run of shots, small draft marks, a waiting
# chip at the top. 'open': 0.15 lifts a dark shot before the grade. Every change is a named replacement.


def apply(t, patch):
    # ---------------------------------------------------------------- one grade for all live footage (it was a light curve on narrated shots only)
    t = patch(t, """    if (p['kind'] in ('vo', 'title') or o.get('cine')) and p['src'] in ('V', 'W', 'X'):        # the narrated pictures get a gentle film look
        fr = cv2.LUT(fr, fx.lut_cine())
        fx.vignette(fr, 0.32)""", """    if p['src'] in ('V', 'W', 'X') and not o.get('raw'):                # every live picture gets the same film grade
        fr = fx.grade(fr, p['i'] * 7 + k, lift=o.get('open', 0.0))""", name='grade')

    # ---------------------------------------------------------------- bars ease out on the piece after a run (unless a title opened them)
    t = patch(t, "            if i == 0 or not P[i - 1].get('bars'):\n                p['bars'] = 'in'",
              "            if i == 0 or P[i - 1].get('bars') not in (True, 'in'):\n                p['bars'] = 'in'", name='bars in')
    t = patch(t, """            elif p['kind'] == 'title':
                p['bars'] = 'out'""", """            elif p['kind'] == 'title':
                p['bars'] = 'out'
        elif i > 0 and P[i - 1].get('bars') in (True, 'in'):
            p['bars'] = 'off'""", name='bars off')
    t = patch(t, """            bh_ = int(132 * (fx.ease(u / 0.14) if bar_ == 'in' else (1 - fx.ease((u - 0.2) / 0.45)) if bar_ == 'out' else 1.0))""",
              """            bh_ = int(132 * (fx.ease(u / 0.22) if bar_ == 'in' else (1 - fx.ease((u - 0.2) / 0.45)) if bar_ == 'out' else
                             (1 - fx.ease(u / 0.3)) if bar_ == 'off' else 1.0))""", name='bars anim')
    t = patch(t, "(758 if p.get('bars') else 868) + (1 - a) * 14", "(758 if p.get('bars') in (True, 'in') else 868) + (1 - a) * 14", name='cap y bars')
    t = patch(t, "            if p.get('bars') == 'in':\n                ev.append(dict(t=at, k='slam'))", "            if p.get('bars') == 'in' and o_.get('slam'):\n                ev.append(dict(t=at, k='slam'))", name='no slam on bars')

    # ---------------------------------------------------------------- the narrator's lines: big, in the middle, or where the shot says
    t = patch(t, "ta_ = fx.type_at(o['scene']) if o.get('scene') else ((790, 86, 'big') if p.get('bars') else (600, 108, 'big'))",
              "ta_ = fx.type_at(o['scene']) if o.get('scene') else (tuple(o['ty']) + ('big',) if o.get('ty') else ((548, 112, 'big') if p.get('bars') in (True, 'in') else (566, 116, 'big')))",
              name='type place')

    # ---------------------------------------------------------------- draft marks: small and faint, so the picture can be judged
    t = patch(t, "mk = fx.pill_img(('mk', lab), lab, 'm6', 20, fg=(255, 255, 255), bg=fx.INK, alpha=110, padx=14, pady=8, radius=18)\n            fx.blend(fr, mk, W - mk[0].shape[1] + 10, H - mk[0].shape[0] + 14, 0.8)",
              "mk = fx.pill_img(('mk', lab), lab, 'm6', 15, fg=(255, 255, 255), bg=fx.INK, alpha=70, padx=10, pady=6, radius=12)\n            fx.blend(fr, mk, W - mk[0].shape[1] + 14, H - mk[0].shape[0] + 18, 0.55)", name='small mark')
    t = patch(t, "tag = fx.pill_img(('vo', lab_), lab_, 'm7', 22, fg=(255, 255, 255), bg=fx.INK, alpha=150, padx=16, pady=9, radius=20)\n                fx.blend(fr, tag, 4, H - tag[0].shape[0] + 14, 0.9)",
              "tag = fx.pill_img(('vo', lab_), lab_, 'm7', 16, fg=(255, 255, 255), bg=fx.INK, alpha=110, padx=12, pady=7, radius=14)\n                fx.blend(fr, tag, 2, H - tag[0].shape[0] + 18, 0.7)", name='small tag')

    # ---------------------------------------------------------------- the hook's X and tick: smaller, higher, out of the faces
    t = patch(t, "fx.blend_scaled(fr, fx.stamp_img(a_['kind'], 250), W / 2, 330,", "fx.blend_scaled(fr, fx.stamp_img(a_['kind'], 190), W / 2, 250 if p.get('bars') else 210,", name='stamp size')
    # ---------------------------------------------------------------- a waiting chip sits at the top, clear of the type
    t = patch(t, "fx.blend(fr, nv, W / 2 - nv[0].shape[1] / 2, 610 if o.get('scene') else 300)", "fx.blend(fr, nv, W / 2 - nv[0].shape[1] / 2, 610 if o.get('scene') else 110)", name='chip up')
    return t


SKIN = r'''

# ------------------------------------------------------------------------------------------------ draft 3: the cinematic pass
_G = {}


def grade(fr, seed=0, lift=0.0):
    """one film grade for every live picture: a soft S curve, blacks a touch lifted, cool shadows and warm highlights, a little less
    colour, a light vignette and fine grain. lift > 0 opens a dark shot first."""
    if 'lut' not in _G:
        x = np.arange(256, dtype=np.float32) / 255.0
        s = x * x * (3 - 2 * x)
        y = x + 0.24 * (s - x)
        y = 0.020 + 0.980 * y
        y = 1 - (1 - y) ** 1.05
        sh, hi = (1 - x) ** 2, x ** 2
        lut = np.stack([y + 0.020 * sh - 0.018 * hi, y + 0.006 * sh + 0.004 * hi, y - 0.012 * sh + 0.020 * hi], axis=1)          # B, G, R
        _G['lut'] = (np.clip(lut, 0, 1) * 255).astype(np.uint8).reshape(256, 1, 3)
        sat = 0.93
        lum = np.array([0.114, 0.587, 0.299], np.float32)
        _G['sat'] = (sat * np.eye(3, dtype=np.float32) + (1 - sat) * np.tile(lum, (3, 1))).astype(np.float32)
        rng = np.random.default_rng(7)
        _G['gp'], _G['gn'] = [], []
        for _ in range(5):
            nz = cv2.resize(rng.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) * 3.0
            _G['gp'].append(np.repeat(np.clip(nz, 0, 12).astype(np.uint8)[..., None], 3, axis=2))
            _G['gn'].append(np.repeat(np.clip(-nz, 0, 12).astype(np.uint8)[..., None], 3, axis=2))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
        v = 1 - 0.20 * np.clip((rr - 0.4) / 0.6, 0, 1) ** 1.8
        _G['vig'] = np.repeat((v * 255).astype(np.uint8)[..., None], 3, axis=2)
    if lift > 0:                                                    # a dark interior or a night shot: open the shadows before the grade
        k = ('lift', round(lift, 2))
        if k not in _G:
            x = np.arange(256, dtype=np.float32) / 255.0
            _G[k] = (np.clip(x ** (1.0 / (1.0 + lift)) * (1 + 0.25 * lift), 0, 1) * 255).astype(np.uint8)
        fr = cv2.LUT(fr, _G[k])
    out = cv2.LUT(fr, _G['lut'])
    out = cv2.transform(out, _G['sat'])
    out = cv2.multiply(out, _G['vig'], scale=1 / 255.0)
    g = seed % 5
    out = cv2.subtract(cv2.add(out, _G['gp'][g]), _G['gn'][g])
    return out


def stinger(fr, small, big, u, dur):
    """a place title across a run of shots, the quiet kind: a line in serif italic, a hairline, the place in wide capitals"""
    a = ease(u / 0.35) * (1 - ease((u - (dur - 0.3)) / 0.3))
    if a <= 0.01:
        return
    fr[:] = (fr.astype(np.float32) * (1 - 0.30 * a)).astype(np.uint8)
    k = ('sting3', small, big)
    if k not in _cache:
        d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
        fs = F('serif', 62)
        size, sp = 82, 17
        fb = F('m7', size)
        tw = sum(d0.textlength(c, font=fb) + sp for c in big) - sp
        while tw > 1560 and size > 44:
            size, sp = int(size * 0.94), max(8, int(sp * 0.94))
            fb = F('m7', size)
            tw = sum(d0.textlength(c, font=fb) + sp for c in big) - sp
        low = small[:1].upper() + small[1:].lower()
        sw = d0.textlength(low, font=fs)
        wd = int(max(tw, sw)) + 160
        lay = Image.new('RGBA', (wd, size + 230), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.text((wd / 2 - sw / 2, 22), low, font=fs, fill=LIME + (255,))
        d.rectangle([wd / 2 - 150, 112, wd / 2 + 150, 113], fill=(255, 255, 255, 190))
        x = wd / 2 - tw / 2
        for c in big:
            d.text((x, 134), c, font=fb, fill=(255, 255, 255, 255))
            x += d0.textlength(c, font=fb) + sp
        _cache[k] = to_np(shadowed(lay, 18, 0.55, 6))
    blend_scaled(fr, _cache[k], W / 2, H / 2 - 4 + (1 - ease(u / 0.5)) * 10, 1.0 + 0.035 * u / max(dur, 1e-6), a)
'''
