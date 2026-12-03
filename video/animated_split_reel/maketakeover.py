# Map the raw-time look-aways onto the cut timeline -> takeover.json [t0, t1, beat, fx, fy].
# Each range is padded, stretched to a piece edge when it nearly reaches one (no 5-frame flash of face), and ranges
# with a short gap between them are merged.
import json
segs = json.load(open("segs.json"))["segs"]
# raw-time stretches where he is not looking into the lens (reading, eyes dropping), checked frame by frame on eye-line
# contact sheets at 5 and 10 fps; ordinary blinks stay on the face
looks = [[51.19, 52.17, "hook"], [94.25, 97.03, "dies"], [115.7, 116.33, "fix"], [128.7, 129.45, "street"], [188.06, 189.1, "faces"], [306.4, 307.09, "proof"], [381.91, 382.75, "cta"], [385.35, 386.55, "cta", [720, 440, 720, 450, 1.5]]]
# where the close-up frames the scene (panel coords): the character doing the thing at that moment
# focus at the start (x, y), focus at the end (x, y), zoom
FOCUS = {"hook": (520, 430, 520, 430, 1.7), "dies": (300, 330, 470, 500, 1.7), "fix": (540, 420, 540, 420, 1.7),
         "street": (318, 470, 360, 470, 1.7), "faces": (760, 360, 760, 360, 1.7), "proof": (540, 330, 540, 330, 1.45),
         "cta": (330, 440, 380, 440, 1.7)}
out = []
for ra, rb, beat, *fo in looks:
    for s in segs:
        if s["beat"] != beat or rb <= s["a"] or ra >= s["b"]: continue
        t0 = s["t0"] + max(ra, s["a"]) - s["a"] - 0.08
        t1 = s["t0"] + min(rb, s["b"]) - s["a"] + 0.08
        if t0 - s["t0"] < 0.35: t0 = s["t0"]
        if s["t1"] - t1 < 0.35: t1 = s["t1"]
        out.append([max(s["t0"], t0), min(s["t1"], t1), beat, tuple(fo[0]) if fo else FOCUS[beat]])
out.sort()
merged = []
for r in out:
    if merged and r[0] - merged[-1][1] < 0.5 and r[2:] == merged[-1][2:]: merged[-1][1] = max(merged[-1][1], r[1])
    else: merged.append(r)
res = [[round(a, 3), round(b, 3), beat, *fo] for a, b, beat, fo in merged]
json.dump(res, open("takeover.json", "w"))
for r in res: print(r, f"{r[1]-r[0]:.2f}s")
