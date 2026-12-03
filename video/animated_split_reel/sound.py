# Sound design for the "run the ads" edit: his cleaned voice plus a synthesised hit for every animation, matched to
# each world (woodblock and slide whistle for the 1930s cartoon, chip blips for the pixel game, a projector for the
# silent film, clunks and dings for the assembly line). No music. librosa measures his voice so the effects duck under
# it. Writes sfx.wav and mix.wav (48 kHz mono).
import json, re, wave
import numpy as np, librosa
from scipy.signal import butter, sosfilt

SR = 48000
W = json.load(open("words_cut.json")); SEG = json.load(open("segs.json")); ON = json.load(open("onsets.json"))
DUR = SEG["dur"]; END = DUR + 1.0; N = int(END * SR)
beats = {}
for s in SEG["segs"]:
    b = beats.setdefault(s["beat"], [s["t0"], s["t1"]]); b[0] = min(b[0], s["t0"]); b[1] = max(b[1], s["t1"])
norm = lambda s: re.sub(r"[^a-z0-9$']", "", s.lower())


def w(beat, word, nth=0, end=False):
    k = norm(word)
    hits = [x for x in W if x["beat"] == beat and norm(x["w"]) == k] or [x for x in W if x["beat"] == beat and norm(x["w"]).startswith(k)]
    x = hits[min(nth, len(hits) - 1)]
    return x["e"] if end else x["s"]


rng = np.random.default_rng(11)
sfx = np.zeros(N + SR, np.float32)
T = lambda d: np.arange(int(d * SR)) / SR


def add(x, t, g=1.0):
    s = int(t * SR)
    if 0 <= s < len(sfx): sfx[s:s + len(x)] += (x[: len(sfx) - s] * g).astype(np.float32)


def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def env(n, a=0.002, d=0.1): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)


def woodblock(f=900):
    t = T(0.12); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t)) * env(len(t), 0.001, 0.025) * 0.22
def slide(f0, f1, d=0.45):
    t = T(d); f = f0 * (f1 / f0) ** (t / d); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * np.sin(np.pi * t / d) ** 0.6 * 0.12
def boing():
    t = T(0.5); f = 220 + 140 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.18); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.2) * 0.16
def whoosh(d=0.35, lo=400, hi=3000, g=0.07):
    t = T(d); x = rng.normal(0, 1, len(t)); y = bp(x, lo, hi) * np.sin(np.pi * t / d) ** 2; return y * g
def thump(f0=110, f1=45, d=0.3, g=0.25):
    t = T(d); f = f1 + (f0 - f1) * np.exp(-t / 0.04); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.08) * g
def pop(f=700, g=0.08):
    t = T(0.08); return np.sin(2 * np.pi * f * t * (1 + 0.8 * np.exp(-t / 0.01))) * np.exp(-t / 0.018) * g
def square(f, d, g=0.06, duty=0.5):
    t = T(d); return np.where((t * f) % 1 < duty, 1.0, -1.0) * env(len(t), 0.001, d * 0.6) * g
def chip_seq(notes, step=0.07, g=0.05):
    return np.concatenate([square(n, step, g) for n in notes])
def noise_burst(d=0.25, lo=300, hi=5000, g=0.1):
    t = T(d); return bp(rng.normal(0, 1, len(t)), lo, hi) * np.exp(-t / (d / 3)) * g
def ding(f=1320, g=0.05):
    t = T(0.6); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t / 0.18) * g
def clank(g=0.08):
    t = T(0.2); x = sum(np.sin(2 * np.pi * f * t) for f in (310, 547, 893, 1370)) * np.exp(-t / 0.05); return x * g / 4 + noise_burst(0.08, 1500, 7000, g * 0.6)[: len(t)].sum() * 0
def chalk(d=0.35):
    t = T(d); return bp(rng.normal(0, 1, len(t)), 2000, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / d) * 0.05


# ---- one world: 1930s cartoon foley throughout
def ring(d=0.9):
    t = T(d); x = np.sin(2 * np.pi * 1250 * t) * (np.sin(2 * np.pi * 22 * t) > 0) + 0.5 * np.sin(2 * np.pi * 1870 * t) * (np.sin(2 * np.pi * 22 * t) > 0)
    return x * np.minimum(1, (d - t) / 0.05) * 0.035
def kaching():
    return np.concatenate([noise_burst(0.06, 2000, 9000, 0.08), np.zeros(int(0.03 * SR))]).astype(np.float32)
def chug(d, g=0.05):
    out = np.zeros(int(d * SR) + SR, np.float32)
    for i in range(int(d * 4)): s0 = int(i * SR / 4); x = noise_burst(0.12, 300, 2500, g); out[s0:s0 + len(x)] += x
    return out[: int(d * SR)]
def creak():
    t = T(0.5); f = 180 + 60 * np.sin(2 * np.pi * 3 * t); return bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 300, 2500) * np.sin(np.pi * t / 0.5) * 0.03

for name in [n for n in beats if beats[n][0] > 0.05]:          # every beat but the opener
    add(whoosh(0.28, 500, 3500, 0.05), beats[name][0] - 0.1); add(woodblock(700), beats[name][0])

# hook
if "hook" in beats:                                 # hook-test variants can open on another beat
    for i, t in enumerate(ON["tally"]): add(woodblock(820 + (i % 2) * 140), t)
    add(boing(), w("hook", "algorithm")); add(slide(1100, 300, 0.6), w("hook", "bored")); add(chalk(0.35), w("hook", "fourth")); add(slide(500, 900, 0.25), w("hook", "climbing", 1))

# dies: calendar flips, each ad keels over with a falling whistle and a thump, its ghost whistles up
tc, tth = w("dies", "creative"), w("dies", "three")
for tt in [(tc + tth) / 2, tth]: add(noise_burst(0.09, 1500, 7000, 0.05), tt)
for word in ["ugc", "talking", "studio", "ai"]:
    t = w("dies", word); add(slide(900, 250, 0.3), t + 0.12); add(thump(120, 50, 0.25, 0.18), t + 0.42); add(slide(700, 1400, 0.8) * 0.5, t + 0.45)

# fix: the plate pops, the fancy ad struts in, ages with a creak, gets an X, the title card words land
add(pop(600, 0.07), w("fix", "fix"))
for i in range(5): add(woodblock(950 + i * 40), w("fix", "actually") - 0.1 + i * 0.12)
add(slide(800, 220, 0.6), w("fix", "ads") + 0.15); add(creak(), w("fix", "ads") + 0.4); add(thump(140, 60, 0.25, 0.16), w("fix", "ads") + 0.5)
add(whoosh(0.3, 300, 2500, 0.05), w("fix", "fix", 1) - 0.38)
for i, word in enumerate(["ads", "that", "don't", "get", "old"]): add(woodblock(700 + i * 90), w("fix", word, 1 if word == "ads" else 0))

# street: footsteps as people arrive, the rubber arm stretches with a boing to each one, the ? and ! pop
b0 = beats["street"][0]
for i in range(10): add(woodblock(520 + (i % 2) * 60) * 0.6, b0 + 0.3 + i * 0.15)
for word, n in [("real", 0), ("real", 1), ("asking", 0), ("problem", 0)]: add(boing() * 0.7, w("street", word, n) - 0.05)
add(pop(900, 0.07), w("street", "questions")); add(pop(1100, 0.07), w("street", "problem"))

# faces: a tick for every new face on the phone, a ding on the stars, a little boing on the gauge
b0, b1 = beats["faces"]
for i in range(int((b1 - b0) / 0.33)): add(pop(1300 + (i % 4) * 110, 0.02), b0 + i * 0.33)
add(ding(1320, 0.04), w("faces", "cut")); add(boing() * 0.5, w("faces", "fatigue") - 0.1)

# proof: the train chugs and whistles into Manchester, the clock ticks round, the register rings up
b0 = beats["proof"][0]; tg = w("proof", "generated"); td = w("proof", "dollars", 0, True)
add(chug(max(0.5, tg - b0 - 0.2)), b0)
add(square(587, 0.35, 0.03) + square(740, 0.35, 0.02), w("proof", "manchester"))
for i in range(8): add(woodblock(1500 if i % 2 else 1200) * 0.5, w("proof", "one") + i * 0.15)
add(pop(800, 0.07), w("proof", "pulse"))
add(kaching(), tg - 0.1); add(ding(2093, 0.05), tg - 0.05)
for i in range(8): add(ding(1568 + (i % 3) * 200, 0.02), tg + (td - tg) * i / 8)
add(pop(900, 0.07), w("proof", "30")); add(ding(1760, 0.04), td)

# offer: each machine wakes with a ding, the plunger goes down with a thump and a burst
for word, f in [("concepts", 1046), ("filming", 1175), ("editing", 1318)]: add(ding(f, 0.04), w("offer", word))
add(thump(120, 50, 0.3, 0.28), w("offer", "run")); add(noise_burst(0.5, 2000, 9000, 0.06), w("offer", "run") + 0.05)

# cta: the phone rings until he answers, the door creaks open, the box pops, a little fanfare
add(ring(max(0.3, w("cta", "call") - w("cta", "book") + 0.1)), w("cta", "book") - 0.1)
add(creak(), w("cta", "turn") - 0.2); add(pop(700, 0.08), w("cta", "free")); add(chip_seq([523, 659, 784, 1046], 0.08, 0.03), w("cta", "free") + 0.05)
add(thump(100, 40, 0.4, 0.3), DUR); add(ding(1568, 0.04), DUR + 0.25)

# a quick whip and a click wherever the face panel cuts to a cartoon close-up (skipped where a beat whoosh already is)
_starts = sorted({min(x["t0"] for x in SEG["segs"] if x["beat"] == bt) for bt in {x["beat"] for x in SEG["segs"]}})
for ta, tb, *_ in json.load(open("takeover.json")):
    if min(abs(ta - s0) for s0 in _starts) > 0.15: add(whoosh(0.16, 900, 5000, 0.045), ta - 0.1); add(pop(1500, 0.045), ta)

sfx = sfx[:N]
# librosa: duck the effects under his voice (RMS envelope, 6 dB down while he is speaking)
vw = wave.open("voice.wav"); voice = np.frombuffer(vw.readframes(vw.getnframes()), np.int16).astype(np.float32) / 32768
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
# fragments.json is empty now that every edge sits in a gap, kept for a future cut that needs a word muted
for fa, fb in json.load(open("fragments.json")):
    i0, i1 = int(fa * SR), int(fb * SR); voice[i0:i1] *= np.concatenate([np.linspace(1, 0, min(240, i1 - i0)), np.zeros(max(0, i1 - i0 - 240))])
voice[int(DUR * SR):] = 0                         # the last piece already ends in its own pause
rms = librosa.feature.rms(y=voice, frame_length=2048, hop_length=480)[0]
act = np.clip((librosa.amplitude_to_db(rms, ref=np.max) + 38) / 14, 0, 1)
act = np.convolve(act, np.ones(9) / 9, mode="same")
duck = np.interp(np.arange(N), np.arange(len(act)) * 480, 1 - 0.5 * act).astype(np.float32)
sfx *= duck
mix = voice + sfx * 1.6
pk = float(np.abs(mix).max()); mix *= min(1.0, 0.89 / pk)


def save(p, x):
    o = wave.open(p, "w"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()


save("sfx.wav", sfx); save("mix.wav", mix)
print("dur", round(END, 2), "s; voice peak %.2f sfx peak %.2f mix peak %.2f" % (np.abs(voice).max(), np.abs(sfx).max(), np.abs(mix).max()))
