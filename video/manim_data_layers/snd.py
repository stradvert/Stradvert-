# Sound for the short example: his voice (cleaned, cuts faded) plus light synthesised effects on the graphic moves.
# No music. Writes voice.wav, sfx.wav and mix.wav (48 kHz). usage: python3 snd.py
import json, re, subprocess, wave, os, sys
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
from shots import SHOTS, NF
SR = 48000
N = int(NF / 30 * SR)
WORDS = json.load(open("words_cut.json"))
FF = "/opt/creative-tools/ffmpeg7/ffmpeg" if os.path.exists("/opt/creative-tools/ffmpeg7/ffmpeg") else "ffmpeg"


def wt(word, after=0.0):
    k = re.sub(r"[^a-z0-9']", "", word.lower())
    return [w["s"] for w in WORDS if re.sub(r"[^a-z0-9']", "", w["w"].lower()) == k and w["s"] >= after - 1e-6][0]


def read(path):
    w = wave.open(path)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2:
        x = x.reshape(-1, 2).mean(1)
    return x


def write(path, x):
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


# ---- voice: each shot faded at its edges so the jump cuts do not click, then joined
voice = np.zeros(N, np.float32)
for key, a, b, sc, x0, look in SHOTS:
    subprocess.run([FF, "-v", "error", "-y", "-i", f"parts/{key}.mov", "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", f"parts/{key}.wav"], check=True)
    x = read(f"parts/{key}.wav")
    n = int((b - a) / 30 * SR)
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    fi, fo = int(0.010 * SR), int(0.018 * SR)
    x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
    s = int(a / 30 * SR)
    voice[s:s + n] = x
write("voice_raw.wav", voice)
chain = ("highpass=f=85,afftdn=nr=9:nf=-42,equalizer=f=280:t=q:w=1.0:g=-2,equalizer=f=4200:t=q:w=1.2:g=2.5,"
         "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=2,loudnorm=I=-15:TP=-2:LRA=9")
subprocess.run([FF, "-v", "error", "-y", "-i", "voice_raw.wav", "-af", chain, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", "voice.wav"], check=True)
voice = read("voice.wav")
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]

# ---- effects
rng = np.random.default_rng(3)
sfx = np.zeros(N + SR, np.float32)


def add(x, t, g=1.0):
    s = int(t * SR)
    if s < 0:
        return
    sfx[s:s + len(x)] += x[:max(0, len(sfx) - s)] * g


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x).astype(np.float32)


def whoosh(d=0.38):
    n = int(d * SR); t = np.linspace(0, 1, n)
    x = rng.normal(0, 1, n).astype(np.float32)
    y = np.zeros(n, np.float32)
    for i, (lo, hi) in enumerate(((300, 900), (700, 1800), (1400, 3200))):       # three bands faded across for an upward sweep
        w = np.exp(-((t - (0.25 + 0.25 * i)) / 0.22) ** 2)
        y += bp(x, lo, hi) * w
    return y * np.sin(np.pi * t) ** 1.5 * 0.05


def tick():
    n = int(0.012 * SR)
    return bp(rng.normal(0, 1, n).astype(np.float32), 2500, 7000) * np.exp(-np.arange(n) / (0.0018 * SR)) * 0.10


def thump(f0=95, f1=44, d=0.30):
    n = int(d * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.05)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)).astype(np.float32) * 0.20


def pop(f=620):
    n = int(0.07 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t * (1 + 0.6 * np.exp(-t / 0.01))) * np.exp(-t / 0.016)).astype(np.float32) * 0.06


def shimmer(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1318, 1.0), (1976, 0.6), (2637, 0.35)))
    return (y * np.exp(-t / 0.13)).astype(np.float32) * 0.028


def count(t0, d, n=18):
    for i in range(n):                              # ticks slow down as the count eases out
        u = (i + 0.5) / n
        add(tick(), t0 + d * (1 - (1 - u) ** (1 / 3)), 0.55 + 0.45 * u)


B0, C0, C1 = 179 / 30, 394 / 30, 430 / 30
t_pol, t_pre, t_fake = wt("polished"), wt("prepared"), wt("fake")
add(whoosh(), 0.12, 0.8)
add(pop(560), t_pol + 0.42); add(pop(700), t_pre + 0.42)
add(whoosh(0.5), t_fake - 0.06, 1.1); add(thump(), t_fake, 0.9); add(shimmer(), t_fake + 0.5)
t62, tun = wt("62"), wt("unacceptable")
add(whoosh(0.45), B0 + 0.08, 0.6)
count(t62 - 0.05, 0.85); add(shimmer(), t62 + 0.80); add(thump(), t62 + 0.80, 0.55)
add(thump(), tun, 0.8)
tb, t82, t45 = wt("backwards"), max(wt("82"), C1 + 0.03), wt("45")
add(thump(), tb, 0.8); add(whoosh(0.34), tb + 0.28, 0.8)
count(t82, 0.80); add(thump(), t82 + 0.78, 0.6)
count(t45 - 0.03, 0.70); add(thump(), t45 + 0.67, 0.9); add(shimmer(), t45 + 0.67)
add(pop(520), t45 + 0.82, 0.8)
sfx = sfx[:N]
write("sfx.wav", sfx)
mix = voice + sfx
pk = float(np.abs(mix).max())
if pk > 0.89:
    mix *= 0.89 / pk
write("mix.wav", mix)
print("voice peak %.3f sfx peak %.3f mix peak %.3f" % (np.abs(voice).max(), np.abs(sfx).max(), np.abs(mix).max()))
