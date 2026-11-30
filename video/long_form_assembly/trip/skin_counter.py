KS = 1.25                      # the card is drawn a quarter bigger than its first size: he found a small counter "hidden in the corner"
CW, CH = int(560 * KS), int(196 * KS)


def _bw(total):
    return min(int(34 * KS), (CW - int(52 * KS) - (total - 1) * 8) // max(1, total))


def counter_img(kinds, title='', total=None):
    """a run of asks as a small dark card: what was offered, how many asked, how many yes, one block an ask"""
    total = total or max(len(kinds), 1)
    k = ('counter', tuple(kinds), title, total)
    if k in _cache:
        return _cache[k]
    q = lambda v: int(round(v * KS))
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CW - 1, CH - 1], q(26), fill=INK + (232,))
    d.rounded_rectangle([0, 0, CW - 1, CH - 1], q(26), outline=(255, 255, 255, 46), width=2)
    ft, fl, fn = F('m8', q(23)), F('m7', q(19)), F('m8', q(62))
    d.text((q(26), q(17)), title.upper(), font=ft, fill=LIME + (255,))
    asked, yes = sum(1 for x in kinds if x), sum(1 for x in kinds if x == 'yes')
    y = q(46)
    d.text((q(26), y + q(36)), 'ASKED', font=fl, fill=(185, 185, 185, 255))
    d.text((q(112), y), str(asked), font=fn, fill=(255, 255, 255, 255))
    x2 = q(286)
    d.text((x2, y + q(36)), 'YES', font=fl, fill=(185, 185, 185, 255))
    nx = x2 + q(62)
    tw = d.textlength(str(yes), font=fn)
    if yes:
        d.rounded_rectangle([nx - q(12), y + q(10), nx + tw + q(12), y + q(80)], q(12), fill=LIME + (255,))
    d.text((nx, y), str(yes), font=fn, fill=(INK if yes else (255, 255, 255)) + (255,))
    bw = _bw(total)
    for i in range(total):
        x = q(26) + i * (bw + 8)
        if i < len(kinds) and kinds[i]:
            d.rounded_rectangle([x, CH - q(48), x + bw, CH - q(18)], 7, fill=KCOL[kinds[i]] + (255,))
            mark(d, kinds[i], x + bw / 2, CH - q(33), q(6), 5)
        else:
            d.rounded_rectangle([x, CH - q(48), x + bw, CH - q(18)], 7, outline=(255, 255, 255, 70), width=2)
    _cache[k] = to_np(shadowed(_pad(im, 30), 14, 0.5, 8))
    return _cache[k]


def _pad(im, p):
    out = Image.new('RGBA', (im.size[0] + 2 * p, im.size[1] + 2 * p), (0, 0, 0, 0))
    out.alpha_composite(im, (p, p))
    return out


def chip_pos(i, x0, y0, total=12):
    """centre of block i of the counter, for a card drawn with its padded image at (x0, y0)"""
    bw = _bw(total)
    return x0 + 30 + int(round(26 * KS)) + i * (bw + 8) + bw / 2, y0 + 30 + CH - int(round(33 * KS))
