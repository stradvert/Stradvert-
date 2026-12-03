# Hook-test variants of the finished edit: re-orders (or drops) whole pieces of the v5 timeline without re-cutting
# the raw, so every edge, grade and caption stays exactly as signed off. Pieces whose punch-in would now match the
# piece next to them are re-cropped from the 4K raw at the new zoom and re-graded (bgswap) so cuts still alternate.
# usage: python3 make_variant.py <dir> <piece order, comma separated> [piece:zoom,...]
# then, inside <dir>: render.mjs, compose.py, sound.py, mux (see README).
import ast, json, os, subprocess, sys
import numpy as np

V5 = os.path.dirname(os.path.abspath(__file__))
FPS, SR = 30, 48000
out, order = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
rezoom = {int(k): float(v) for k, v in (x.split(":") for x in sys.argv[3].split(","))} if len(sys.argv) > 3 else {}
os.makedirs(out, exist_ok=True)
for name in ["comp", "models", "bg", "src", "compose.py", "sound.py", "bgswap.py", "render.mjs"]:
    if not os.path.lexists(f"{out}/{name}"): os.symlink(f"{V5}/{name}", f"{out}/{name}")
run = lambda *a: subprocess.run(list(a), check=True)

S = json.load(open(f"{V5}/segs.json")); W = json.load(open(f"{V5}/words_cut.json"))
TK = json.load(open(f"{V5}/takeover.json")); ON = json.load(open(f"{V5}/onsets.json"))
CUTS = ast.literal_eval(open(f"{V5}/cut.py").read().split("CUTS = ", 1)[1].split("\n]\n", 1)[0] + "\n]")
pieces = {}
for s in S["segs"]:
    p = pieces.setdefault(s["piece"], {"f0": s["f0"], "n": 0, "segs": []})
    p["f0"] = min(p["f0"], s["f0"]); p["n"] += s["n"]; p["segs"].append(s)
for p in pieces.values(): p["t0"], p["t1"] = p["f0"] / FPS, (p["f0"] + p["n"]) / FPS

# new timeline
segs, words, takes, shift, f = [], [], [], {}, 0
for i in order:
    p = pieces[i]; d = f / FPS - p["t0"]; shift[i] = d
    z = rezoom.get(i, p["segs"][0]["zoom"])
    for s in p["segs"]:
        segs.append({**s, "i": len(segs), "t0": round(s["t0"] + d, 4), "t1": round(s["t1"] + d, 4), "f0": s["f0"] - p["f0"] + f, "zoom": z})
    for w in W:
        if p["t0"] <= (w["s"] + w["e"]) / 2 < p["t1"]: words.append({**w, "s": round(w["s"] + d, 3), "e": round(w["e"] + d, 3)})
    for t in TK:
        if p["t0"] <= (t[0] + t[1]) / 2 < p["t1"]: takes.append([round(t[0] + d, 3), round(t[1] + d, 3), *t[2:]])
    f += p["n"]
nf = f
on = dict(ON)
if 0 in order:
    on["tally"] = [round(t + shift[0], 3) for t in ON["tally"]]; on["window"] = [round(t + shift[0], 3) for t in ON["window"]]
json.dump({"segs": segs, "nf": nf, "dur": round(nf / FPS, 3)}, open(f"{out}/segs.json", "w"), indent=1)
json.dump(words, open(f"{out}/words_cut.json", "w"), indent=1)
json.dump(takes, open(f"{out}/takeover.json", "w")); json.dump(on, open(f"{out}/onsets.json", "w"))
json.dump([], open(f"{out}/fragments.json", "w"))


def recut(i, z):
    """piece i of the cut list cropped from the 4K raw at punch-in z and graded, frame-exact to the v5 piece."""
    p, (beat, a, b, *_) = pieces[i], CUTS[i]
    tmp = f"{out}/re{i:02d}"; os.makedirs(tmp, exist_ok=True)
    for name in ["models", "bg", "bgswap.py"]:
        if not os.path.lexists(f"{tmp}/{name}"): os.symlink(f"{V5}/{name}", f"{tmp}/{name}")
    fx4k = p["segs"][0]["x0"] + 1215 / 2                       # face centre in the 4K frame, as cut.py found it
    cw, ch = int(2160 / z) // 2 * 2, int(2040 / z) // 2 * 2
    xw = int(np.clip(fx4k - cw / 2, 0, 3840 - cw)) // 2 * 2; yw = int(780 - 780 / z) // 2 * 2
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f"{V5}/src/raw.mp4", "-an", "-vf",
        f"fps={FPS},crop={cw}:{ch}:{xw}:{yw},scale=1080:1020:flags=lanczos,format=yuv420p", "-frames:v", str(p["n"]),
        "-c:v", "libx264", "-crf", "12", "-preset", "fast", f"{tmp}/wide.mov")
    json.dump({"segs": [{"f0": 0, "n": p["n"]}]}, open(f"{tmp}/segs.json", "w"))
    subprocess.run(["python3", "bgswap.py", "full"], cwd=tmp, check=True, env={**os.environ, "LOOKS": "room"})
    return f"{tmp}/wide_room.mov"


# pictures: slices of the v5 wide_room.mov (graded panel) and base.mov (picture + cleaned voice) in the new order;
# re-cut pieces are extra inputs after wide_room.mov
ins, fw, fb = ["-i", f"{V5}/wide_room.mov"], [], []
for j, i in enumerate(order):
    a, n = pieces[i]["f0"], pieces[i]["n"]
    if i in rezoom:
        ins += ["-i", recut(i, rezoom[i])]
        fw.append(f"[{len(ins) // 2 - 1}:v]trim=start_frame=0:end_frame={n},setpts=PTS-STARTPTS[w{j}]")
    else:
        fw.append(f"[0:v]trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS[w{j}]")
    fb.append(f"[0:v]trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS[v{j}];"
              f"[0:a]atrim=start_sample={a * SR // FPS}:end_sample={(a + n) * SR // FPS},asetpts=PTS-STARTPTS[a{j}]")
cat = "".join(f"[w{j}]" for j in range(len(order))) + f"concat=n={len(order)}:v=1:a=0[w]"
run(*(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fw + [cat]), "-map", "[w]",
       "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", f"{out}/wide_room.mov"]))
catb = "".join(f"[v{j}][a{j}]" for j in range(len(order))) + f"concat=n={len(order)}:v=1:a=1[v][a]"
run("ffmpeg", "-v", "error", "-y", "-i", f"{V5}/base.mov", "-filter_complex", ";".join(fb + [catb]), "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", f"{out}/base.mov")
run("ffmpeg", "-v", "error", "-y", "-i", f"{out}/base.mov", "-vn", "-af", "loudnorm=I=-15:TP=-2:LRA=9", "-ar", "48000", "-ac", "1", f"{out}/voice.wav")
print(out, "pieces", order, "frames", nf, "dur", round(nf / FPS, 2), "words", len(words), "takeovers", len(takes))
