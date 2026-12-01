# ------------------------------------------------------------------------------------------------ drawn scenes for a clean long form
# scene names: 'score:hook' | 'score:all' (the scoreboard), 'card:<name>' (strips cut from his own screenshot: project.CARDS),
# 'photo:<name>' (a still of his, slow push: project.PHOTOS), 'steps' (project.STEPS), 'formula' (project.FORMULA), 'end'
_bgc = {}


def bg_dark():
    if 'bg' not in _bgc:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
        g = 34 - 26 * np.clip(r / 0.7, 0, 1)
        _bgc['bg'] = np.stack([g * 1.08, g, g * 0.96], -1).clip(0, 255).astype(np.uint8)
    return _bgc['bg'].copy()


def text_img(text, font='m8', size=60, fg=(255, 255, 255), shadow=True):
    k = ('txt', text, font, size, fg, shadow)
    if k in _cache:
        return _cache[k]
    f = F(font, size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = d0.textlength(text, font=f)
    lay = Image.new('RGBA', (int(tw) + 60, int(size * 1.5) + 60), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((30, 30), text, font=f, fill=fg + (255,))
    _cache[k] = to_np(shadowed(lay, 10, 0.5, 4) if shadow else lay)
    return _cache[k]


def crop_card(path, box, width, radius=26):
    """a strip cut from one of his own screenshots (the real pixels, never redrawn), with round corners and a shadow"""
    k = ('crop', path, tuple(box), width)
    if k in _cache:
        return _cache[k]
    im = Image.open(path).convert('RGB').crop(tuple(box))
    c = im.resize((width, int(im.size[1] * width / im.size[0])), Image.LANCZOS)
    lay = Image.new('RGBA', (c.size[0] + 80, c.size[1] + 80), (0, 0, 0, 0))
    mask = Image.new('L', c.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, c.size[0], c.size[1]], radius, fill=255)
    lay.paste(c, (40, 40), mask)
    _cache[k] = to_np(shadowed(lay, 18, 0.6, 10))
    return _cache[k]


def score_row(i, quote=True):
    """one line of the scoreboard: what was offered, his first words, yes of asked"""
    k = ('score', i, quote)
    if k in _cache:
        return _cache[k]
    name, said, yes, asked = project.SCORE[i]
    wd, ht = (1720, 190) if quote else (1500, 150)
    im = Image.new('RGBA', (wd, ht), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, wd - 1, ht - 1], 28, fill=(255, 255, 255, 18), outline=(255, 255, 255, 40), width=2)
    d.text((40, 22), name.upper(), font=F('m8', 30 if quote else 50), fill=(LIME if quote else (255, 255, 255)) + (255,))
    if quote:
        d.text((40, 70), said, font=F('m8', 50), fill=(255, 255, 255, 255))
    # the result: a yellow block with the yeses, then "of n"
    fn, fo = F('m8', 84), F('m7', 40)
    ys, os_ = str(yes), f'of {asked}'
    wy, wo = d.textlength(ys, font=fn), d.textlength(os_, font=fo)
    x = wd - 44 - wo - 26 - wy - 36
    cy = ht / 2
    d.rounded_rectangle([x, cy - 56, x + wy + 36, cy + 56], 16, fill=LIME + (255,))
    d.text((x + 18, cy - 62), ys, font=fn, fill=INK + (255,))
    d.text((x + wy + 36 + 22, cy - 28), os_, font=fo, fill=(255, 255, 255, 255))
    # a thin bar under the row: the share that said yes
    bx0, bx1, by = 40, x - 50, ht - 30
    if quote:
        d.rounded_rectangle([bx0, by, bx1, by + 10], 5, fill=(255, 255, 255, 46))
        d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * yes / asked, by + 10], 5, fill=LIME + (255,))
    _cache[k] = to_np(shadowed(_pad(im, 30), 16, 0.45, 8))
    return _cache[k]


def photo_frame(name, v):
    """a still of his, filling the frame, with a slow push"""
    path, cy = project.PHOTOS[name]
    k = ('photo', name)
    if k not in _cache:
        im = cv2.imread(path)
        h, w = im.shape[:2]
        ch = int(w * 9 / 16)
        y0 = int(np.clip(cy * h - ch / 2, 0, h - ch))
        _cache[k] = cv2.resize(im[y0:y0 + ch], (int(W * 1.12), int(H * 1.12)), interpolation=cv2.INTER_AREA)
    big = _cache[k]
    z = 1.0 + 0.10 * v
    w_, h_ = W * 1.12 / z, H * 1.12 / z
    x0, y0 = (big.shape[1] - w_) / 2, (big.shape[0] - h_) / 2
    M = np.float32([[W / w_, 0, -x0 * W / w_], [0, H / h_, -y0 * H / h_]])
    return cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LINEAR)


def scene(name, u, dur, p, TL):
    v = u / max(1e-6, dur)
    kind, _, arg = name.partition(':')
    if kind == 'photo':
        fr = photo_frame(arg, v)
        fr = cv2.LUT(fr, lut_cine())
        vignette(fr, 0.32)
        return fr
    fr = bg_dark()
    if kind == 'score':
        rows = [0, 2] if arg == 'hook' else list(range(len(project.SCORE)))
        quote = arg != 'hook'
        gap = 30
        hs = [score_row(i, quote)[0].shape[0] - 60 for i in rows]
        y = (H - sum(hs) - gap * (len(rows) - 1)) / 2 - (60 if arg == 'hook' else 70)
        for j, i in enumerate(rows):
            t0 = 0.15 + j * (0.55 if arg == 'hook' else min(0.9, max(0.45, (dur - 1.2) / len(rows))))
            a = ease((u - t0) / 0.3)
            if a > 0:
                ov = score_row(i, quote)
                blend(fr, ov, W / 2 - ov[0].shape[1] / 2 + (1 - a) * 60, y - 30, a)
            y += hs[j] + gap
    elif kind == 'card' and project.CARDS[arg].get('video'):        # a finished ad of his, muted, in a tall player beside the card
        cards = project.CARDS[arg]
        vpath, v0 = cards['video']
        pw, ph = 472, 840
        if ('vid', vpath) not in _pip:
            _pip[('vid', vpath)] = [cv2.VideoCapture(vpath), -2, None]
        st = _pip[('vid', vpath)]
        k_ = int(round((v0 + u) * 30))
        if k_ != st[1] + 1:
            st[0].set(cv2.CAP_PROP_POS_FRAMES, k_)
        ok, f_ = st[0].read()
        if ok:
            st[2] = cv2.resize(f_, (pw, ph), interpolation=cv2.INTER_AREA)
        st[1] = k_
        a_ = ease((u - 0.05) / 0.3)
        if st[2] is not None and a_ > 0:
            kf = ('vframe', pw, ph)
            if kf not in _cache:
                m_ = Image.new('L', (pw, ph), 0)
                ImageDraw.Draw(m_).rounded_rectangle([0, 0, pw - 1, ph - 1], 34, fill=255)
                ring = Image.new('RGBA', (pw + 80, ph + 80), (0, 0, 0, 0))
                ImageDraw.Draw(ring).rounded_rectangle([34, 34, pw + 45, ph + 45], 40, fill=(255, 255, 255, 255))
                _cache[kf] = (np.asarray(m_, dtype=np.float32)[..., None] / 255.0, to_np(shadowed(ring, 18, 0.55, 10)))
            m_, ring = _cache[kf]
            rgb, al = ring[0].copy(), ring[1]
            rgb[40:40 + ph, 40:40 + pw] = rgb[40:40 + ph, 40:40 + pw] * (1 - m_) + st[2].astype(np.float32) * m_
            blend(fr, (rgb, al), 150 - 40 + (1 - a_) * -40, 96 - 40, a_)
            if cards.get('vlabel'):
                lb = pill_img(('vlbl', cards['vlabel']), cards['vlabel'].upper(), 'm8', 22, fg=(255, 255, 255), bg=INK, alpha=215, padx=18, pady=9, radius=22)
                blend(fr, lb, 150 + pw / 2 - lb[0].shape[1] / 2, 96 + ph + 4, a_)
        cx_ = 1245
        y = cards.get('y', 150)
        if cards.get('label'):
            lb = pill_img(('lbl', cards['label']), cards['label'].upper(), 'm8', 30, fg=INK, bg=LIME, padx=26, pady=12, radius=30)
            blend(fr, lb, cx_ - lb[0].shape[1] / 2, y - 96, ease((u - 0.05) / 0.3))
        for j, (path, box, width) in enumerate(cards['strips']):
            ov = crop_card(path, box, width)
            a2 = ease((u - 0.1 - j * 0.22) / 0.3)
            if a2 > 0:
                blend_scaled(fr, ov, cx_, y + ov[0].shape[0] / 2, 0.94 + 0.06 * back((u - 0.1 - j * 0.22) / 0.3), a2)
            y += ov[0].shape[0] - 80 + cards.get('gap', 18)
    elif kind == 'card':
        cards = project.CARDS[arg]
        y = cards.get('y', 150)
        if cards.get('label'):                              # a plain label over the card (a different shoot, a place)
            lb = pill_img(('lbl', cards['label']), cards['label'].upper(), 'm8', 30, fg=INK, bg=LIME, padx=26, pady=12, radius=30)
            blend(fr, lb, W / 2 - lb[0].shape[1] / 2, y - 96, ease((u - 0.05) / 0.3))
        for j, (path, box, width) in enumerate(cards['strips']):
            ov = crop_card(path, box, width)
            a = ease((u - 0.1 - j * 0.22) / 0.3)
            s_ = 0.94 + 0.06 * back((u - 0.1 - j * 0.22) / 0.3) + 0.02 * v
            if a > 0:
                blend_scaled(fr, ov, W / 2, y + ov[0].shape[0] / 2, s_, a)
            y += ov[0].shape[0] - 80 + cards.get('gap', 18)
    elif kind == 'steps':
        y = 250
        for j, line in enumerate(project.STEPS):
            t0 = 0.2 + j * max(0.6, (dur - 1.0) / len(project.STEPS))
            a = ease((u - t0) / 0.3)
            if a > 0:
                num = text_img(str(j + 1), 'm8', 110, LIME)
                sz = 62
                while sz > 36 and ImageDraw.Draw(Image.new('RGBA', (8, 8))).textlength(line.upper(), font=F('m8', sz)) > W - 380 - 150:
                    sz -= 2
                tx = text_img(line.upper(), 'm8', sz)
                blend(fr, num, 250 + (1 - a) * 40, y - 40, a)
                blend(fr, tx, 380 + (1 - a) * 40, y - 8, a)
            y += 190
    elif kind == 'formula':
        top, bot = project.FORMULA
        a1, a2 = ease((u - 0.2) / 0.3), ease((u - min(1.4, dur * 0.45)) / 0.3)
        t1 = text_img(top.upper(), 'm8', 82)
        t2 = text_img(bot, 'serif', 130, LIME)
        blend(fr, t1, W / 2 - t1[0].shape[1] / 2, 330 + (1 - a1) * 26, a1)
        blend(fr, t2, W / 2 - t2[0].shape[1] / 2, 470 + (1 - a2) * 26, a2)
    elif kind == 'link':                                     # the one link, as a white pill
        ov = pill_img(('link', project.LINK), project.LINK, 'm8', 92, padx=70, pady=34, radius=90)
        a_ = ease((u - 0.15) / 0.3)
        blend_scaled(fr, ov, W / 2, 470, 0.92 + 0.08 * back((u - 0.15) / 0.3), a_)
    elif kind == 'end':
        pass
    else:
        raise ValueError(name)
    return fr


def type_at(name):
    """where his line sits over a drawn scene: (y, size, 'big' | 'pill' | 'none')"""
    kind = name.partition(':')[0]
    if kind == 'score':
        return (868, 78, 'big')            # his line as big type under the board (it was a small pill)
    if kind == 'card':
        c_ = project.CARDS[name.partition(':')[2]]
        if c_.get('video'):
            return (c_.get('type_y', 700), 74, 'big', 1245, 1120)
        return (c_.get('type_y', 900), 78, 'big')
    if kind in ('steps', 'formula'):
        return (905, 58, 'big')
    if kind == 'link':
        return (760, 70, 'big')
    return (600, 108, 'big')


_pip = {}


def pip(fr, name, dt, hold=4.6, size=420, cx=1560, cy=430):
    """a small square clip beside the picture: the thing they are looking at on his phone"""
    if dt < 0 or dt > hold:
        return
    if name not in _pip:
        cap = cv2.VideoCapture(project.PIPS[name])
        fs = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            fs.append(cv2.resize(f, (size, size), interpolation=cv2.INTER_AREA))
        mask = Image.new('L', (size, size), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], 44, fill=255)
        ring = Image.new('RGBA', (size + 80, size + 80), (0, 0, 0, 0))
        ImageDraw.Draw(ring).rounded_rectangle([34, 34, size + 45, size + 45], 50, fill=(255, 255, 255, 255))
        _pip[name] = (fs, np.asarray(mask, dtype=np.float32)[..., None] / 255.0, to_np(shadowed(ring, 18, 0.55, 10)))
    fs, mask, ring = _pip[name]
    f = fs[min(len(fs) - 1, int(dt * 30))]
    rgb = ring[0].copy()
    al = ring[1].copy()
    reg = rgb[40:40 + size, 40:40 + size]
    rgb[40:40 + size, 40:40 + size] = reg * (1 - mask) + f.astype(np.float32) * mask
    s_ = max(0.05, back(dt / 0.22))
    op = min(1.0, dt / 0.08) * (1 - ease((dt - (hold - 0.25)) / 0.25))
    blend_scaled(fr, (rgb, al), cx, cy, s_, op)
