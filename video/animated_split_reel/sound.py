# Sound design for the "run the ads" edit: his cleaned voice plus a synthesised hit for every animation, matched to
# each world (woodblock and slide whistle for the 1930s cartoon, chip blips for the pixel game, a projector for the
# silent film, clunks and dings for the assembly line). No music. librosa measures his voice so the effects duck under
# it. Writes sfx.wav and mix.wav (48 kHz mono).
import json, re, wave
import numpy as np, librosa
from scipy.signal import butter, sosfilt

SR = 48000
W = json.load(open("words_cut.json")); SEG = json.load(open("segs.json")); ON = json.load(open("onsets.json"))
DUR = SEG["dur"]; END = DUR + 1.6; N = int(END * SR)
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


# ---- beat transitions: a whoosh as each new world drops in
for name in ["dies", "street", "faces", "roam", "proof", "offer", "cta"]:
    add(whoosh(0.3, 600, 4000, 0.06), beats[name][0] - 0.12)
add(whoosh(0.4, 300, 2500, 0.07), beats["fix"][0] - 0.1)

# ---- 1. hook, rubber hose: woodblock on every tally mark, boing on the shrug, slide whistle into sleep, chalk ring
for i, t in enumerate(ON["tally"]): add(woodblock(820 + (i % 2) * 140), t)
add(boing(), w("hook", "algorithm"))
add(slide(1100, 300, 0.6), w("hook", "bored"))
add(chalk(0.35), w("hook", "fourth"))
add(slide(500, 900, 0.25), w("hook", "climbing", 1))

# ---- 2. dies, pixel game: a falling blip as the bars drain, a KO and a poof for each format
add(chip_seq([660, 620, 580, 540, 500, 460, 420], 0.09, 0.03), w("dies", "creative"))
for word in ["ugc", "talking", "studio", "ai"]:
    t = w("dies", word); add(chip_seq([880, 0.001, 880, 0.001, 880], 0.04, 0.04), t); add(noise_burst(0.35, 200, 3000, 0.09), t + 0.2); add(chip_seq([330, 220, 147], 0.06, 0.04), t + 0.22)

# ---- 3. fix, Manim: swipe on the strike, shimmer on the morph
add(pop(520, 0.07), w("fix", "better"))
add(whoosh(0.22, 2000, 8000, 0.05), w("fix", "ads") + 0.12)
add(whoosh(0.5, 800, 6000, 0.06), w("fix", "ads", 1) - 0.3)
add(ding(1568, 0.04), w("fix", "don't"))

# ---- 4. street: the mic hops, the question bubble pops
for word in ["real", "streets", "question", "problem"]: add(pop(600 + 80 * len(word), 0.06), w("street", word) - 0.05)
add(pop(900, 0.07), w("street", "question"))

# ---- 5. faces: a tick per face landing in its tile, a ding on the meter
t0 = w("faces", "cut") - 0.2
for i in range(60): add(pop(1400 + (i % 5) * 90, 0.018), t0 + (i / 60) * 0.9 + 0.3)
add(ding(1175, 0.05), w("faces", "format"))

# ---- 6. roam: a chip blip per month, shield hum
tf, tm = w("roam", "filmed"), w("roam", "months", 0, True)
for m in range(1, 16): add(square(1046 + m * 20, 0.03, 0.025), tf + (max(0.3, tm - tf) * m) / 15)
add(chip_seq([523, 659, 784, 1046], 0.08, 0.035), w("roam", "still"))
add(thump(140, 70, 0.25, 0.12), beats["roam"][0] + 0.35)

# ---- 7. origin, silent film: projector gate clatter and hiss for the whole cutaway, a thud on the stumble
o0, o1 = beats["origin"]
t = T(o1 - o0); proj = (lp(rng.normal(0, 1, len(t)), 3000) * 0.008 + bp(rng.normal(0, 1, len(t)), 900, 2600) * 0.02 * (np.sin(2 * np.pi * 24 * t) > 0.6))
fade = np.minimum(1, np.minimum(t / 0.3, (t[-1] - t) / 0.3)); add(proj * fade, o0)
add(thump(90, 40, 0.35, 0.22), w("origin", "stumbled") + 0.28)
add(slide(900, 200, 0.4), w("origin", "died") - 0.25)
add(whoosh(0.3, 300, 2000, 0.05), w("origin", "and") - 0.3); add(whoosh(0.3, 300, 2000, 0.05), w("origin", "and", 1) - 0.3)

# ---- 8. proof: footsteps, a window blip, coins rolling, a fanfare, then a clean whoosh to the real screenshot
for i in range(8): add(square(180, 0.03, 0.02), beats["proof"][0] + i * 0.25)
add(chip_seq([784, 1046], 0.06, 0.035), w("proof", "pulse"))
tg, td = w("proof", "generated"), w("proof", "dollars", 0, True)
for i in range(14): add(square(1568 + (i % 3) * 200, 0.05, 0.025), tg + (td - tg) * i / 14)
add(chip_seq([523, 659, 784, 1046, 1318, 1568], 0.07, 0.04), w("proof", "30") - 0.1)
add(whoosh(0.35, 1000, 7000, 0.06), w("proof", "person") - 0.15)
add(ding(1760, 0.04), w("proof", "actual"))

# ---- 9. offer: a ding as each station lights, pops for the badges, the big button
for word in ["concepts", "filming", "editing"]: add(ding(1046 if word == "concepts" else 1175 if word == "filming" else 1318, 0.04), w("offer", word))
for word in ["uk", "usa", "bali"]: add(pop(820, 0.07), w("offer", word))
add(thump(120, 50, 0.3, 0.28), w("offer", "run")); add(noise_burst(0.5, 2000, 9000, 0.06), w("offer", "run") + 0.05)

# ---- 10. cta: chest rattle and open, item fanfare, heart blip; end card thump
tfree = w("cta", "free")
for i in range(6): add(woodblock(500 + i * 30), tfree - 0.6 + i * 0.07)
add(chip_seq([392, 523, 659, 784, 1046], 0.08, 0.045), tfree)
add(chip_seq([1046, 1318], 0.06, 0.03), w("cta", "even") + 0.3)
add(thump(100, 40, 0.4, 0.3), DUR); add(ding(1568, 0.04), DUR + 0.25)

sfx = sfx[:N]
# librosa: duck the effects under his voice (RMS envelope, 6 dB down while he is speaking)
vw = wave.open("voice.wav"); voice = np.frombuffer(vw.readframes(vw.getnframes()), np.int16).astype(np.float32) / 32768
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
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
