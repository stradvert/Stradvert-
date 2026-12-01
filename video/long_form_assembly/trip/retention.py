# retention.py : two changes for the pass that keeps people watching (draft 6 of the second long form).
# 1. opts={'hide': [(part, x, y, w, h), ...]} puts big pixels over something the video shows later (the print on a T-shirt, a screen),
#    with the box moving between keys. part is 0..1 through the piece, the box is on the finished 1920 x 1080 frame, so look at stills
#    of the piece first and leave a margin. It sits under the captions. Pair it with bleept=[(a, b)] on the word, and a tag that says
#    what is coming. The thing hidden must be shown and said later in the same video.
# 2. A caption's end time is rounded up, so it showed for one frame of the next picture: on a title card that lands on a drop, that
#    one frame is seen. It now ends inside its own piece.
def apply(t, patch):
    t = patch(t, """    else:
        fr = view_w(raw, TL.zoom_at(p, t))
    if o.get('bwat') is not None""", """    else:
        fr = view_w(raw, TL.zoom_at(p, t))
    if o.get('hide'):                                       # big pixels over something the video shows later
        hk_ = o['hide']
        u_ = k / max(1, p['n'] - 1)
        j_ = max([i_ for i_, q_ in enumerate(hk_) if q_[0] <= u_ + 1e-9] or [0])
        a_, b_ = hk_[j_], hk_[min(j_ + 1, len(hk_) - 1)]
        f_ = 0.0 if b_[0] <= a_[0] else min(1.0, max(0.0, (u_ - a_[0]) / (b_[0] - a_[0])))
        x_, y_, w_, h_ = [int(round(a_[m_] + (b_[m_] - a_[m_]) * f_)) for m_ in (1, 2, 3, 4)]
        x_, y_ = max(0, x_), max(0, y_)
        reg_ = fr[y_:y_ + h_, x_:x_ + w_]
        if reg_.size:
            fr[y_:y_ + h_, x_:x_ + w_] = fx.mosaic(reg_, 40)
    if o.get('bwat') is not None""", name='hide')
    return t


def captions(t):
    """the plain caption test, once: the one that draws word captions (the others are type and scenes)"""
    old = "            if c['s'] <= t < c['e']:\n"
    i = t.index(old, t.index("if c['s'] <= t < c['e'] and p['src'] != 'G':"))
    return t[:i] + "            if c['s'] <= t < c['e'] - 0.002:      # the end is rounded up: without this it shows for one frame of the next picture\n" + t[i + len(old):]
