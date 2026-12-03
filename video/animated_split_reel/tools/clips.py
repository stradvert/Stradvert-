# transcribe short raw clips: python3 clips.py a-b a-b ...
import sys, wave, numpy as np
from faster_whisper import WhisperModel
w = wave.open("a16.wav"); X = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("medium.en", compute_type="int8")
for a in sys.argv[1:]:
    t0, t1 = map(float, a.split("-"))
    seg = np.concatenate([np.zeros(8000, np.float32), X[int(t0 * 16000):int(t1 * 16000)], np.zeros(8000, np.float32)])
    segs, _ = m.transcribe(seg, beam_size=5, vad_filter=False, condition_on_previous_text=False, word_timestamps=True)
    ws = [w for s in segs for w in s.words]
    print(f"{a:16s}", " ".join(f"{x.word.strip()}({x.start - 0.5 + t0:.2f}-{x.end - 0.5 + t0:.2f})" for x in ws))
