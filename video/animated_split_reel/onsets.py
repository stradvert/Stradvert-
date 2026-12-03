# librosa: syllable onsets in his voice, used to land each of the 11 tally marks on a syllable of
# "they've seen your one good ad eleven times". Writes onsets.json.
import json, numpy as np, librosa
W = json.load(open("words_cut.json"))
y, sr = librosa.load("voice.wav", sr=22050, mono=True)
w = lambda k, end=False: next(x["e" if end else "s"] for x in W if x["beat"] == "hook" and x["w"].lower().strip(",.") == k)
a, b = w("seen") - 0.05, w("times", True)
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=256, units="time", backtrack=False, delta=0.02, wait=2)
on = [float(t) for t in on if a <= t <= b]
# no two marks closer than 0.1 s
keep = []
for t in on:
    if not keep or t - keep[-1] >= 0.1: keep.append(t)
on = keep
# keep the 11 strongest-spaced onsets; fill evenly if his delivery gives fewer
if len(on) >= 11:
    idx = np.round(np.linspace(0, len(on) - 1, 11)).astype(int); tally = [on[i] for i in idx]
else:
    tally = sorted(on + list(np.linspace(a + 0.05, b, 11 - len(on))))
tally = [round(t, 3) for t in sorted(tally)]
json.dump({"tally": tally, "window": [round(a, 3), round(b, 3)], "found": len(on)}, open("onsets.json", "w"))
print("window", round(a, 2), round(b, 2), "onsets found", len(on), "tally", tally)
