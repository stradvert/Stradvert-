# Rebuild words_cut.json from the raw word times and list the fragments to mute: a word cut off at the end of its own
# piece (less than 60 % of it survives) is the start of a retake, so it leaves the captions and the voice.
import json
W = json.load(open("words.json")); S = json.load(open("segs.json"))["segs"]
wc, frag = [], []
for s in S:
    for x in W:
        if s["a"] - 0.05 <= x["s"] < s["b"] - 0.05:
            st = round(s["t0"] + max(0, x["s"] - s["a"]), 3)
            item = {"w": x["w"], "s": st, "e": round(s["t0"] + min(x["e"], s["b"]) - s["a"], 3), "beat": s["beat"]}
            dur = x["e"] - x["s"]; kept = min(x["e"], s["b"]) - x["s"]
            if dur > 0 and kept / dur < 0.6: frag.append([st, s["t1"], x["w"]])
            else: wc.append(item)
json.dump(wc, open("words_cut.json", "w"), indent=0)
json.dump([[a, b] for a, b, _ in frag], open("fragments.json", "w"))
print("fragments:", frag); print(len(wc), "words kept")
