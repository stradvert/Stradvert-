import wave, json, sys, numpy as np
w = wave.open("a16.wav"); X = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
W = json.load(open("words.json"))
def db(t0, t1, step=0.01):
    out = []
    for t in np.arange(t0, t1, step):
        s = X[int(t * 16000): int((t + 0.02) * 16000)]
        out.append(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9))
    return out
def ch(v): return " " if v < -50 else "." if v < -40 else ":" if v < -32 else "-" if v < -25 else "=" if v < -18 else "#"
def show(t0, t1, label=""):
    v = db(t0, t1); line = "".join(ch(x) for x in v)
    mk = [" "] * len(v)
    for x in W:
        for t, c in ((x["s"], "["), (x["e"], "]")):
            i = int(round((t - t0) / 0.01))
            if 0 <= i < len(v): mk[i] = c
    names = " ".join(f'{x["w"]}@{x["s"]:.2f}' for x in W if t0 <= x["s"] < t1)
    print(f"{label:10s} {t0:7.2f} |{line}|\n{'':10s} {'':7s} |{''.join(mk)}| {names}")
for a in sys.argv[1:]:
    lab, t0, t1 = a.split(":"); show(float(t0), float(t1), lab)
