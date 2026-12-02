# Manim data layers for the Koh Samui "view" video (short example: reason, 62%, 82% vs 45%).
# Two transparent layers at 1080x1920, 30 fps: Back (charts and header type, goes behind the speaker)
# and Caps (captions, goes in front). Everything is driven by one clock, so each move lands on its spoken word.
# Rule kept from the repo notes: only words and numbers that are spoken appear on screen.
from manim import *
import numpy as np, json, os, re

config.frame_height = 16.0
config.frame_width = 9.0
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_rate = 30

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "words_cut.json")))
NF = 628
DUR = NF / 30
Y, W, G, K = "#FCEF00", "#FFFFFF", "#C9CDD3", "#050506"
PX = 1 / 120
SQ0, SQ1 = 480, 1560                      # the picture square on the canvas (y)
A0, B0, C0, C1, C2, END = 0.0, 179 / 30, 394 / 30, 430 / 30, 560 / 30, DUR


def P(x, y):
    return np.array([(x - 540) * PX, (960 - y) * PX, 0.0])


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def pr(t, t0, d, e=None):
    x = clamp((t - t0) / d)
    return e(x) if e else x


out3 = lambda x: 1 - (1 - x) ** 3
outexpo = lambda x: 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
inout = lambda x: 0.5 - 0.5 * np.cos(np.pi * x)


def outback(x, s=1.9):
    x = x - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


_ref = {}


def mk(text, font, cap, color=W):
    """Text whose capital letters are `cap` pixels tall."""
    if font not in _ref:
        _ref[font] = Text("H", font=font, font_size=96).height
    m = Text(text, font=font, font_size=96, color=color, disable_ligatures=True)
    m.scale(cap * PX / _ref[font])
    return m


def fit(m, maxw):
    if m.width > maxw * PX:
        m.scale(maxw * PX / m.width)
    return m


def wt(word, after=0.0, nth=0):
    """Start time of a spoken word in the cut (first match at or after `after`)."""
    k = re.sub(r"[^a-z0-9']", "", word.lower())
    hits = [w["s"] for w in WORDS if re.sub(r"[^a-z0-9']", "", w["w"].lower()) == k and w["s"] >= after - 1e-6]
    return hits[nth]


class Sprite:
    """A mobject shown through a holder, so opacity, scale and shift can be set fresh every frame."""

    def __init__(self, scene, base):
        self.base = base
        self.h = VGroup()
        scene.add(self.h)

    def show(self, o=1.0, s=1.0, dx=0.0, dy=0.0, about=None, sx=None):
        if o <= 0.002:
            self.h.submobjects = []
            return
        m = self.base.copy()
        if sx is not None:
            m.stretch(sx if abs(sx) > 0.03 else 0.03, 0)
        if abs(s - 1) > 1e-4:
            m.scale(s, about_point=about if about is not None else m.get_center())
        if dx or dy:
            m.shift(np.array([dx * PX, -dy * PX, 0]))
        if o < 0.999:
            for sm in m.family_members_with_points():
                sm.set_fill(opacity=sm.get_fill_opacity() * o)
                sm.set_stroke(opacity=sm.get_stroke_opacity() * o)
        self.h.submobjects = [m]


def line(p0, p1, w=5, color=W, op=1.0):
    return Line(p0, p1, stroke_width=w, color=color).set_stroke(opacity=op)


def partial(full, a):
    m = full.copy()
    m.pointwise_become_partial(full, 0, clamp(a, 0.001, 1))
    return m


def tri(tip, direction, size=20, color=W):
    d = np.array(direction, dtype=float)
    d /= np.linalg.norm(d)
    n = np.array([-d[1], d[0], 0])
    s = size * PX
    return Polygon(tip, tip - d * s * 1.5 + n * s * 0.6, tip - d * s * 1.5 - n * s * 0.6, color=color, fill_opacity=1, stroke_width=0)


# ---------------------------------------------------------------- scene A: the more polished, the more fake
def curve_xy(u):
    k, x0, x1, yb, yt = 3.6, 78, 468, 1392, 560
    a = (yb - yt) / (np.exp(k) - 1)
    return x0 + (x1 - x0) * u, yb - a * (np.exp(k * u) - 1)


class SceneA:
    U1, U2 = 0.27, 0.60

    def __init__(self, sc):
        self.t_pol, self.t_pre, self.t_fake = wt("polished"), wt("prepared"), wt("fake")
        self.t_reason, self.t_simple = wt("reason"), wt("simple")
        o = P(78, 1392)
        self.yax = line(o, P(78, 520), 5)
        self.xax = line(o, P(492, 1392), 5)
        self.ytip = Sprite(sc, tri(P(78, 508), [0, 1, 0], 18))
        self.xtip = Sprite(sc, tri(P(504, 1392), [1, 0, 0], 18))
        self.yh, self.xh = VGroup(), VGroup()
        sc.add(self.yh, self.xh)
        us1 = np.linspace(0, self.U2, 50)
        us2 = np.linspace(self.U2, 1, 50)
        self.c1 = VMobject(stroke_width=9, color=W).set_points_smoothly([P(*curve_xy(u)) for u in us1])
        self.c2 = VMobject(stroke_width=11, color=Y).set_points_smoothly([P(*curve_xy(u)) for u in us2])
        self.ch1, self.ch2 = VGroup(), VGroup()
        sc.add(self.ch1, self.ch2)
        p1, p2 = curve_xy(self.U1), curve_xy(self.U2)
        self.drop1, self.drop2 = VGroup(), VGroup()
        sc.add(self.drop1, self.drop2)
        self.d1full = DashedLine(P(*p1), P(p1[0], 1392), dash_length=0.07, stroke_width=3, color=G)
        self.d2full = DashedLine(P(*p2), P(p2[0], 1392), dash_length=0.07, stroke_width=3, color=G)
        self.dot1 = Sprite(sc, Dot(P(*p1), radius=11 * PX, color=W))
        self.dot2 = Sprite(sc, Dot(P(*p2), radius=11 * PX, color=W))
        l1 = mk("POLISHED", "Archivo XB", 23).move_to(P(p1[0] + 22, 1381), aligned_edge=DOWN + LEFT)
        l2 = mk("PREPARED", "Archivo XB", 23).move_to(P(p2[0] - 26, p2[1] - 10), aligned_edge=DOWN + RIGHT)
        self.lab1, self.lab2 = Sprite(sc, l1), Sprite(sc, l2)
        self.ylab_g = Sprite(sc, mk("FAKE", "Anton", 30, G).move_to(P(104, 524), aligned_edge=UP + LEFT))
        self.ylab_y = Sprite(sc, mk("FAKE", "Anton", 30, Y).move_to(P(104, 524), aligned_edge=UP + LEFT))
        self.tip = VGroup()
        sc.add(self.tip)
        # header band
        self.pre1 = Sprite(sc, mk("THE REASON", "Anton", 64, G).move_to(P(540, 352), aligned_edge=RIGHT).shift(LEFT * 0.12))
        self.pre2 = Sprite(sc, mk("IS SIMPLE", "Anton", 64, W).move_to(P(540, 352), aligned_edge=LEFT).shift(RIGHT * 0.12))
        row = VGroup(mk("POLISHED", "Anton", 58), mk("+", "Archivo XB", 58, G), mk("PREPARED", "Anton", 58)).arrange(RIGHT, buff=0.26)
        row.move_to(P(540, 322))
        self.e_pol, self.e_plus, self.e_pre = Sprite(sc, row[0]), Sprite(sc, row[1]), Sprite(sc, row[2])
        row2 = VGroup(mk("=", "Anton", 96, W), mk("FAKE", "Anton", 96, Y)).arrange(RIGHT, buff=0.32)
        row2.move_to(P(540, 424))
        self.e_eq, self.e_fake = Sprite(sc, row2[0]), Sprite(sc, row2[1])

    def hide(self):
        for s in (self.ytip, self.xtip, self.dot1, self.dot2, self.lab1, self.lab2, self.ylab_g, self.ylab_y, self.pre1, self.pre2,
                  self.e_pol, self.e_plus, self.e_pre, self.e_eq, self.e_fake):
            s.show(0)
        for g in (self.yh, self.xh, self.ch1, self.ch2, self.drop1, self.drop2, self.tip):
            g.submobjects = []

    def frame(self, t):
        a = pr(t, 0.16, 0.7, outexpo)
        self.yh.submobjects = [partial(self.yax, a)] if a > 0 else []
        self.xh.submobjects = [partial(self.xax, pr(t, 0.30, 0.7, outexpo))] if t > 0.30 else []
        self.ytip.show(pr(t, 0.70, 0.15))
        self.xtip.show(pr(t, 0.84, 0.15))
        fk = pr(t, self.t_fake, 0.25)
        self.ylab_g.show(pr(t, 0.80, 0.25) * (1 - fk))
        self.ylab_y.show(fk, s=1 + 0.25 * (1 - pr(t, self.t_fake, 0.4, out3)), about=P(104, 540))
        # curve progress in u: polished -> prepared -> fake
        u = self.U1 * pr(t, self.t_pol - 0.04, 0.5, out3)
        u += (self.U2 - self.U1) * pr(t, self.t_pre - 0.04, 0.5, out3)
        u += (1 - self.U2) * pr(t, self.t_fake - 0.04, 0.55, lambda x: x * x * (3 - 2 * x))
        self.ch1.submobjects = [partial(self.c1, min(u, self.U2) / self.U2)] if u > 0.002 else []
        self.ch2.submobjects = [partial(self.c2, (u - self.U2) / (1 - self.U2))] if u > self.U2 + 0.002 else []
        for dot, lab, drop, dfull, tt in ((self.dot1, self.lab1, self.drop1, self.d1full, self.t_pol + 0.42),
                                          (self.dot2, self.lab2, self.drop2, self.d2full, self.t_pre + 0.42)):
            k = pr(t, tt, 0.28, outback)
            dot.show(1 if t >= tt else 0, s=max(k, 0.01))
            lab.show(pr(t, tt + 0.04, 0.2), dy=10 * (1 - pr(t, tt + 0.04, 0.3, out3)))
            drop.submobjects = []
        if u > 0.002:
            x, y = curve_xy(u)
            hot = u > self.U2 + 0.002
            r = 13 + 9 * (1 - pr(t, self.t_fake + 0.5, 0.5, out3)) * (1 if u > 0.99 else 0)
            parts = [Dot(P(x, y), radius=r * PX, color=Y if hot else W)]
            if u > 0.99:
                b = pr(t, self.t_fake + 0.5, 0.7, out3)
                parts.append(Circle(radius=(16 + 60 * b) * PX, color=Y, stroke_width=5).move_to(P(x, y)).set_stroke(opacity=0.9 * (1 - b)))
            self.tip.submobjects = parts
        else:
            self.tip.submobjects = []
        # header: "THE REASON IS SIMPLE", then the sum
        gone = pr(t, self.t_pol - 0.32, 0.22)
        self.pre1.show(pr(t, self.t_reason - 0.02, 0.18) * (1 - gone), dy=14 * (1 - pr(t, self.t_reason - 0.02, 0.3, out3)) - 26 * gone)
        self.pre2.show(pr(t, self.t_simple - 0.02, 0.18) * (1 - gone), dy=14 * (1 - pr(t, self.t_simple - 0.02, 0.3, out3)) - 26 * gone)
        self.e_pol.show(pr(t, self.t_pol, 0.12), s=0.8 + 0.2 * pr(t, self.t_pol, 0.3, outback))
        self.e_plus.show(pr(t, self.t_pre - 0.5, 0.2))
        self.e_pre.show(pr(t, self.t_pre, 0.12), s=0.8 + 0.2 * pr(t, self.t_pre, 0.3, outback))
        self.e_eq.show(pr(t, self.t_fake - 0.2, 0.15))
        self.e_fake.show(pr(t, self.t_fake, 0.1), s=0.6 + 0.4 * pr(t, self.t_fake, 0.36, outback))


# ---------------------------------------------------------------- scene B: 62% of Americans
class SceneB:
    def __init__(self, sc):
        self.t_if, self.t_62, self.t_am = wt("if", B0), wt("62"), wt("Americans")
        self.t_un, self.t_even = wt("unacceptable"), wt("even")
        ws = ["IF", "YOU", "FAKE", "THE", "PERSON"]
        row = VGroup(*[mk(w, "Anton", 84, Y if w == "FAKE" else W) for w in ws]).arrange(RIGHT, buff=0.26)
        fit(row, 1000).move_to(P(540, 382))
        tw = [wt("if", B0), wt("you", B0), wt("fake", B0), wt("the", B0 + 1.0), wt("person")]
        self.title = [(Sprite(sc, m), t0) for m, t0 in zip(row, tw)]
        # 10 x 10 people grid behind the speaker
        self.dots = []
        for r in range(10):
            for c in range(10):
                self.dots.append(P(88 + c * 40, 628 + r * 40))
        self.grid = VGroup()
        sc.add(self.grid)
        self.nums = {n: mk(f"{n}%", "Anton", 150, Y).move_to(P(44, 456), aligned_edge=DOWN + LEFT) for n in range(0, 63)}
        self.numh = VGroup()
        sc.add(self.numh)
        self.TX = 44 + self.nums[62].width / PX + 40          # the text block starts clear of the number
        self.l_am = Sprite(sc, mk("OF AMERICANS", "Anton", 54, W).move_to(P(self.TX, 362), aligned_edge=DOWN + LEFT))
        self.l_un = Sprite(sc, fit(mk("UNACCEPTABLE", "Anton", 74, Y), 1036 - self.TX).move_to(P(self.TX, 454), aligned_edge=DOWN + LEFT))
        ev = VGroup(mk("EVEN IF YOU ADMIT", "Archivo XB", 25, W), mk("IT'S AI", "Archivo XB", 25, W)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        ev.move_to(P(74, 1034), aligned_edge=UP + LEFT)
        self.l_even = Sprite(sc, ev)
        self.rule = VGroup()
        sc.add(self.rule)

    def hide(self):
        for s, _ in self.title:
            s.show(0)
        for s in (self.l_am, self.l_un, self.l_even):
            s.show(0)
        self.grid.submobjects = []
        self.numh.submobjects = []
        self.rule.submobjects = []

    def frame(self, t):
        gone = pr(t, self.t_62 - 0.30, 0.2)
        for s, t0 in self.title:
            s.show(pr(t, t0 - 0.02, 0.1) * (1 - gone), s=0.82 + 0.18 * pr(t, t0 - 0.02, 0.28, outback), dy=-30 * gone)
        cnt = int(round(62 * pr(t, self.t_62 - 0.05, 0.85, out3)))
        ds = []
        dim = pr(t, self.t_un, 0.4)
        for i, p in enumerate(self.dots):
            r, c = divmod(i, 10)
            k = pr(t, B0 + 0.12 + 0.045 * r + 0.02 * c, 0.3, outback)
            if k <= 0.01:
                continue
            on = i < cnt
            if on:
                ds.append(Dot(p, radius=14 * PX * k, color=Y))
            else:
                ds.append(Circle(radius=12.5 * PX * k, color=W, stroke_width=3.2).move_to(p).set_stroke(opacity=0.85 - 0.5 * dim))
        self.grid.submobjects = ds
        if t >= self.t_62 - 0.08:
            pop = 1 + 0.10 * (1 - pr(t, self.t_62 + 0.80, 0.3, out3)) * (1 if cnt >= 62 else 0)
            m = self.nums[cnt].copy()
            if pop > 1.001:
                m.scale(pop, about_point=P(44, 456))
            self.numh.submobjects = [m]
        else:
            self.numh.submobjects = []
        self.l_am.show(pr(t, self.t_am - 0.02, 0.12), dx=-18 * (1 - pr(t, self.t_am - 0.02, 0.3, out3)))
        self.l_un.show(pr(t, self.t_un, 0.1), s=0.86 + 0.14 * pr(t, self.t_un, 0.32, outback), about=P(self.TX, 454))
        self.l_even.show(pr(t, self.t_even, 0.2), dy=10 * (1 - pr(t, self.t_even, 0.3, out3)))
        a = pr(t, self.t_un + 0.12, 0.4, outexpo)
        self.rule.submobjects = [partial(line(P(self.TX, 468), P(self.TX + self.l_un.base.width / PX, 468), 6, Y), a)] if a > 0 else []


# ---------------------------------------------------------------- scene C: 82% think, 45% do
class SceneC:
    BASE, UNIT = 1396, 7.7                 # baseline y and pixels per percentage point
    X1, X2, BW = 122, 300, 150             # bar centres and width

    def __init__(self, sc):
        self.t_82, self.t_45 = max(wt("82"), C1 + 0.03), wt("45")
        self.t_ad, self.t_young, self.t_truth = wt("ad"), wt("young"), wt("truth")
        l1 = VGroup(*[mk(w, "Anton", 56, W) for w in ("MARKETERS", "HAVE", "IT")]).arrange(RIGHT, buff=0.2).move_to(P(540, 322))
        tw = [C0 + 0.10, wt("have", C0), wt("it", C0)]
        self.l1 = [(Sprite(sc, m), t0) for m, t0 in zip(l1, tw)]
        self.t_back = wt("backwards")
        self.bw = Sprite(sc, mk("BACKWARDS", "Anton", 98, Y).move_to(P(540, 420)))
        self.axis = VGroup()
        sc.add(self.axis)
        sub = VGroup(mk("YOUNG CONSUMERS", "Archivo XB", 23, G), mk("LIKE AI ADS", "Archivo XB", 23, G)).arrange(DOWN, buff=0.11, aligned_edge=LEFT)
        sub.move_to(P(46, 528), aligned_edge=UP + LEFT)
        self.sub = Sprite(sc, sub)
        self.bars = VGroup()
        sc.add(self.bars)
        self.n82 = {n: mk(f"{n}%", "Anton", 80, W) for n in range(0, 83)}
        self.n45 = {n: mk(f"{n}%", "Anton", 80, Y) for n in range(0, 46)}
        self.numh = VGroup()
        sc.add(self.numh)
        self.in1 = Sprite(sc, mk("AD EXECS THINK", "Anton", 44, K).rotate(PI / 2).move_to(P(self.X1, self.BASE - 28), aligned_edge=DOWN))
        self.in2 = Sprite(sc, mk("THE TRUTH", "Anton", 44, K).rotate(PI / 2).move_to(P(self.X2, self.BASE - 28), aligned_edge=DOWN))
        y82, y45 = self.BASE - 82 * self.UNIT, self.BASE - 45 * self.UNIT
        self.gap = Sprite(sc, Brace(Line(P(424, y45), P(424, y82)), direction=RIGHT, color=W, sharpness=1.4))
        self.lv = VGroup()
        sc.add(self.lv)
        self.y82, self.y45 = y82, y45

    def hide(self):
        for s, _ in self.l1:
            s.show(0)
        for s in (self.bw, self.sub, self.in1, self.in2, self.gap):
            s.show(0)
        for g in (self.axis, self.bars, self.numh, self.lv):
            g.submobjects = []

    def bar(self, xc, pct, color):
        h = max(pct * self.UNIT, 1.0)
        r = Rectangle(width=self.BW * PX, height=h * PX, stroke_width=0, fill_opacity=1)
        r.set_fill(color=color, opacity=0.96)
        r.move_to(P(xc, self.BASE), aligned_edge=DOWN)
        return r

    def frame(self, t):
        for s, t0 in self.l1:
            s.show(pr(t, t0, 0.1), s=0.84 + 0.16 * pr(t, t0, 0.26, outback))
        # BACKWARDS lands mirrored, then turns the right way round
        fl = pr(t, self.t_back + 0.30, 0.34, inout)
        self.bw.show(pr(t, self.t_back, 0.08), s=0.7 + 0.3 * pr(t, self.t_back, 0.28, outback), sx=-1 + 2 * fl)
        a = pr(t, C0 + 0.10, 0.6, outexpo)
        ax = [partial(line(P(30, self.BASE), P(398, self.BASE), 4, W, 0.9), a)] if a > 0 else []
        for pc in (25, 50, 75, 100):
            k = pr(t, C0 + 0.30 + pc * 0.004, 0.4, out3)
            if k > 0:
                ax.append(partial(line(P(30, self.BASE - pc * self.UNIT), P(398, self.BASE - pc * self.UNIT), 2, W, 0.28), k))
        self.axis.submobjects = ax
        self.sub.show(pr(t, self.t_young - 0.02, 0.2), dx=-14 * (1 - pr(t, self.t_young - 0.02, 0.3, out3)))
        g1 = pr(t, self.t_82, 0.8, out3)
        g2 = pr(t, self.t_45 - 0.03, 0.7, out3)
        v1, v2 = 82 * g1, 45 * g2
        bs, ns = [], []
        if t >= self.t_82:
            bs.append(self.bar(self.X1, v1, "#F2F3F5"))
            n = self.n82[int(round(v1))].copy().move_to(P(self.X1, self.BASE - v1 * self.UNIT - 16), aligned_edge=DOWN)
            ns.append(n)
        if t >= self.t_45 - 0.03:
            bs.append(self.bar(self.X2, v2, Y))
            n = self.n45[int(round(v2))].copy().move_to(P(self.X2, self.BASE - v2 * self.UNIT - 16), aligned_edge=DOWN)
            if g2 >= 1:
                n.scale(1 + 0.12 * (1 - pr(t, self.t_45 + 0.67, 0.3, out3)), about_point=P(self.X2, self.BASE - v2 * self.UNIT - 16))
            ns.append(n)
        self.bars.submobjects = bs
        self.numh.submobjects = ns
        self.in1.show(pr(t, max(self.t_ad, self.t_82 + 0.55), 0.2))
        self.in2.show(pr(t, self.t_45 + 0.45, 0.2))
        # the gap between what they think and the truth
        tg = self.t_45 + 0.80
        k = pr(t, tg, 0.3, out3)
        self.gap.show(pr(t, tg, 0.15), s=0.6 + 0.4 * k)
        lv = []
        if t > tg - 0.1:
            a2 = pr(t, tg - 0.1, 0.3, outexpo)
            lv.append(partial(DashedLine(P(self.X1 + 75, self.y82), P(420, self.y82), dash_length=0.06, stroke_width=3, color=W), a2))
            lv.append(partial(DashedLine(P(self.X2 + 75, self.y45), P(420, self.y45), dash_length=0.06, stroke_width=3, color=Y), a2))
        self.lv.submobjects = lv


class Back(Scene):
    def construct(self):
        drv = Mobject()                     # first in the scene, so every sprite after it is repainted each frame
        self.add(drv)
        A, B, C = SceneA(self), SceneB(self), SceneC(self)
        T = ValueTracker(0.0)

        def upd(_):
            t = T.get_value()
            for s in (A, B, C):
                s.hide()
            if t < B0 - 1e-6:
                A.frame(t)
            elif t < C0 - 1e-6:
                B.frame(t)
            else:
                C.frame(t)

        if os.environ.get("STILL_T"):                         # one frame, for layout checks (use with -s)
            T.set_value(float(os.environ["STILL_T"]))
            upd(None)
            self.wait(1 / 30)
            return
        drv.add_updater(upd)                # holders stay empty until the first frame, or the start state is drawn on every frame
        self.play(T.animate.set_value(DUR), run_time=DUR, rate_func=linear)


# ---------------------------------------------------------------- captions (front layer)
CAPS = [
    (A0, B0, ["The reason is", "very simple, because", "the more [polished] it looks,", "the more [prepared] it looks,", "the more [fake] it looks."]),
    (B0, C0, ["However,", "if you [fake] [the] [person]", "that's standing in it,", "[62%] of Americans", "say that is [unacceptable,]",
              "even if you admit it's AI."]),
    (C0, C1, ["Marketers have it [backwards.]"]),
    (C1, C2, ["[82%] of ad execs think", "that young consumers", "like AI ads."]),
    (C2, END, ["The truth is [45%] of them do."]),
]
ALIAS = {"marketers": "markets"}


def cap_times():
    """Match every caption word to its spoken time. Filler words in the transcript are skipped."""
    norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
    out = []
    for t0, t1, groups in CAPS:
        cand = [(norm(w["w"]), w["s"]) for w in WORDS if t0 - 0.15 <= w["s"] < t1 - 0.02]
        j = 0
        gl = []
        for g in groups:
            ws = []
            for tok in g.split():
                em = tok.startswith("[")
                txt = tok.strip("[]")
                k = norm(txt.replace("%", ""))
                k = ALIAS.get(k, k)
                tm = None
                for q in range(j, min(j + 4, len(cand))):
                    if cand[q][0] == k:
                        tm = max(t0, cand[q][1])
                        j = q + 1
                        break
                ws.append([txt, tm, em])
            gl.append(ws)
        flat = [w for g in gl for w in g]
        miss = [w[0] for w in flat if w[1] is None]
        if miss:
            print("UNMATCHED caption words:", miss)
        for i, w in enumerate(flat):
            if w[1] is None:
                prev = next((flat[x][1] for x in range(i - 1, -1, -1) if flat[x][1] is not None), t0)
                w[1] = prev + 0.12
        for gi, g in enumerate(gl):
            s = g[0][1]
            e = gl[gi + 1][0][1] - 0.02 if gi + 1 < len(gl) else t1
            out.append((s, e, g))
    return out


class Caps(Scene):
    CY, CAP = 1466, 43

    def construct(self):
        drv = Mobject()                     # first in the scene, so every sprite after it is repainted each frame
        self.add(drv)
        groups = cap_times()
        built = []
        raw = []

        def glyphs(m, full):
            """Glyph mobjects of `full` by character index (Text may or may not keep a submobject for each space)."""
            if len(m) == len(full):
                return {i: m[i] for i, ch in enumerate(full) if ch != " "}
            assert len(m) == len(full.replace(" ", "")), (len(m), full)
            out, j = {}, 0
            for i, ch in enumerate(full):
                if ch != " ":
                    out[i] = m[j]
                    j += 1
            return out

        for s, e, g in groups:
            full = "lg " + " ".join(w[0] for w in g)
            m = mk(full, "Archivo XB", self.CAP)
            raw.append((m, full, glyphs(m, full)))
        widest = max(VGroup(*[gl[i] for i in sorted(gl) if i >= 3]).width for m, full, gl in raw)
        k = min(1.0, 990 * PX / widest)
        for (s, e, g), (m, full, gl) in zip(groups, raw):
            m.scale(k)
            m.move_to(P(540, self.CY))                       # the "lg" prefix gives every line the same height, so baselines match
            body = VGroup(*[gl[i] for i in sorted(gl) if i >= 3])
            dx = P(540, 0)[0] - body.get_center()[0]
            i = 3
            ws = []
            for txt, tm, em in g:
                sl = VGroup(*[gl[j] for j in range(i, i + len(txt))])
                i += len(txt) + 1
                sl.shift(np.array([dx, 0, 0]))
                if em:
                    sl.set_color(Y)
                ws.append((Sprite(self, sl), tm))
            built.append((s, e, ws))
        T = ValueTracker(0.0)

        def upd(_):
            t = T.get_value()
            for s, e, ws in built:
                on = s - 0.03 <= t < e
                for sp, tm in ws:
                    if not on:
                        sp.show(0)
                    else:
                        sp.show(pr(t, tm - 0.03, 0.07), dy=9 * (1 - pr(t, tm - 0.03, 0.16, out3)))

        if os.environ.get("STILL_T"):                         # one frame, for layout checks (use with -s)
            T.set_value(float(os.environ["STILL_T"]))
            upd(None)
            self.wait(1 / 30)
            return
        drv.add_updater(upd)                # holders stay empty until the first frame, or the start state is drawn on every frame
        self.play(T.animate.set_value(DUR), run_time=DUR, rate_func=linear)
