# Word-level transcript of the short cut (same settings as tr.py in the repo, small model for speed).
import os, json, sys, wave
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "small.en", device="cpu", compute_type="int8")
wf = wave.open(sys.argv[1]); AUD = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
segs, _ = m.transcribe(AUD, word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=False)
out = []
for s in segs:
    for w in s.words: out.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)})
    print(f"[{s.start:.2f}-{s.end:.2f}] {s.text}", flush=True)
json.dump(out, open(sys.argv[2], "w"), indent=0)
