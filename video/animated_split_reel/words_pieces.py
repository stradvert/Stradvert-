# Word times for captions and cues: each piece of the cut is transcribed on its own (faster-whisper medium.en, word
# timestamps), which places words far better than the long transcript does. Raw-time words are cached in
# words_pieces_raw.json (keyed by the cut list), then mapped onto segs.json -> words_cut.json (+ an empty
# fragments.json: every edge is clean now, nothing is muted).
import ast, json, os, re, wave
import numpy as np

src = open("cut.py").read()
CUTS = ast.literal_eval(re.search(r"^CUTS = (\[.*?^\])", src, re.S | re.M).group(1))
key = json.dumps([[c[1], c[2]] for c in CUTS])
# what he says, in the words the captions and the animation cues use
FIX = {"qgc": "UGC", "ugc": "UGC", "ugc,": "UGC,", "shot.": "spot.", "shot": "spot", "potential.": "Potential", "potential": "Potential",
       "pulse": "Pulse", "$164,000": "164k", "164,000": "164k", "$164k": "164k", "dollars,": "dollars", "ai.": "AI.", "ai": "AI",
       "11": "eleven", "4th.": "fourth.", "4th": "fourth", "us": "US", "ad,": "ads,", "show.": "spot.", "editing...": "editing."}

cache = json.load(open("words_pieces_raw.json")) if os.path.exists("words_pieces_raw.json") else {}
if cache.get("key") != key:
    from faster_whisper import WhisperModel
    w = wave.open("a16.wav"); X = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    m = WhisperModel("medium.en", compute_type="int8")
    out = []
    for c in CUTS:
        a, b = c[1], c[2]
        segs, _ = m.transcribe(X[int(a * 16000):int(b * 16000)], beam_size=5, vad_filter=False, condition_on_previous_text=False, word_timestamps=True)
        ws = [{"w": x.word.strip(), "s": round(a + max(0.0, x.start), 3), "e": round(a + min(b - a, x.end), 3)} for s in segs for x in s.words]
        print(f"{a:7.2f}-{b:7.2f}", " ".join(x["w"] for x in ws), flush=True)
        out.append(ws)
    cache = {"key": key, "pieces": out}
    json.dump(cache, open("words_pieces_raw.json", "w"), indent=0)

if os.path.exists("segs.json"):
    S = json.load(open("segs.json"))["segs"]
    if max(s.get("piece", -1) for s in S) == len(CUTS) - 1:
        wc = []
        for pi, ws in enumerate(cache["pieces"]):
            ps = [s for s in S if s["piece"] == pi]
            for x in ws:
                mid = (x["s"] + x["e"]) / 2
                s = next((s for s in ps if s["a"] <= mid < s["b"]), ps[-1] if mid >= ps[-1]["a"] else ps[0])
                t = lambda r: round(s["t0"] + r - s["a"], 3)
                wc.append({"w": FIX.get(x["w"].lower(), x["w"]), "s": t(x["s"]), "e": t(x["e"]), "beat": s["beat"]})
        json.dump(wc, open("words_cut.json", "w"), indent=0)
        json.dump([], open("fragments.json", "w"))
        print(len(wc), "words ->", " | ".join(f'{b}: ' + " ".join(x["w"] for x in wc if x["beat"] == b) for b in dict.fromkeys(x["beat"] for x in wc)))
    else:
        print("segs.json is from an older cut; run again after cut.py")
