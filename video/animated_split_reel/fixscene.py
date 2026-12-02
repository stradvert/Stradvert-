# Manim layer for "So the fix actually isn't better ads. The fix is ads that don't get old."
# BETTER ADS lands, gets struck through, and its letters morph into ADS THAT DON'T GET OLD (TransformMatchingShapes),
# timed to his words. Transparent PNG sequence, 1080x1920, 30 fps, covering the fix beat only.
from manim import *
import json, os

config.frame_height = 16.0
config.frame_width = 9.0
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_rate = 30

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = [w for w in json.load(open(os.path.join(HERE, "words_cut.json"))) if w["beat"] == "fix"]
SEGS = json.load(open(os.path.join(HERE, "segs.json")))["segs"]
T0 = min(s["t0"] for s in SEGS if s["beat"] == "fix")
T1 = max(s["t1"] for s in SEGS if s["beat"] == "fix")
Y, WH = "#FCEF00", "#FFFFFF"
PX = 1 / 120


def wt(word, nth=0):
    hits = [w["s"] for w in WORDS if w["w"].lower().strip(",.") == word]
    return hits[nth] - T0


def P(x, y):
    return np.array([(x - 540) * PX, (960 - y) * PX, 0.0])


class Fix(Scene):
    def construct(self):
        clock = [0.0]
        # an invisible mobject with an updater keeps the scene live, so every wait writes its frames
        tick = Dot(radius=0.001, fill_opacity=0).move_to(P(-50, -50))
        tick.add_updater(lambda m, dt: m.shift(RIGHT * 0.0001 * dt))
        self.add(tick)

        def until(t):
            d = t - clock[0]
            if d > 1 / 60:
                self.wait(d)
                clock[0] = t

        def play(*a, rt):
            self.play(*a, run_time=rt)
            clock[0] += rt

        eyebrow = Text("THE FIX", font="Anton", color=Y).scale(0.75).move_to(P(540, 1160))
        better = Text("BETTER ADS", font="Anton", color=WH).scale(1.55).move_to(P(540, 1340))
        strike = Line(better.get_left() + LEFT * 0.15, better.get_right() + RIGHT * 0.15, color=Y, stroke_width=22)
        new = Text("ADS THAT\nDON'T GET OLD", font="Anton", color=WH, t2c={"DON'T GET OLD": Y}, line_spacing=0.9)
        new.scale_to_fit_width(7.6).move_to(P(540, 1420))

        until(wt("fix") - 0.05)
        play(FadeIn(eyebrow, shift=UP * 0.3), rt=0.25)
        until(wt("better") - 0.04)
        play(FadeIn(better, scale=1.35), rt=0.22)
        until(wt("ads") + 0.12)
        play(Create(strike), better.animate.set_color("#8a8a8a"), rt=0.28)
        until(wt("ads", 1) - 0.3)
        play(TransformMatchingShapes(better, new), FadeOut(strike), rt=0.55)
        until(wt("don't") - 0.05)
        play(Indicate(new, color=None, scale_factor=1.06), rt=0.45)
        until(T1 - T0 - 0.2)
        play(FadeOut(VGroup(eyebrow, new), shift=UP * 0.2), rt=0.18)
