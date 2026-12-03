# Cut list -> portrait parts (1080x1920, 30 fps) cropped from the 4K source around his face, cleaned voice,
# base.mov, segs.json (where each piece lands on the new timeline) and words_cut.json (word times on the new timeline).
import json, os, subprocess, wave
import numpy as np, cv2

SRC = "src/raw.mp4"
FPS = 30
W = json.load(open("words.json"))
# (beat, raw start, raw end): best take of each line, joined on word edges
CUTS = [
    ("hook", 44.20, 52.10),
    ("dies", 94.32, 97.10), ("dies", 102.74, 103.40), ("dies", 103.70, 106.12),
    ("fix", 113.60, 114.56), ("fix", 115.06, 116.26), ("fix", 117.10, 119.42),
    ("street", 128.55, 130.84), ("street", 131.16, 132.04), ("street", 164.12, 164.58), ("street", 164.96, 168.24),
    ("faces", 186.92, 191.14), ("faces", 191.54, 192.55),
    ("proof", 302.99, 304.66), ("proof", 305.62, 307.16), ("proof", 312.84, 317.32),
    ("offer", 339.60, 340.76), ("offer", 341.22, 342.62), ("offer", 380.48, 381.94),
    ("cta", 381.94, 382.72), ("cta", 383.32, 385.46),
]
os.makedirs("parts", exist_ok=True)
run = lambda *a: subprocess.run(list(a), check=True)

# head position: Robust Video Matting alpha on a few frames of each piece (960x540), centroid of the top 45 % of the matte
import onnxruntime as ort
_so = ort.SessionOptions(); _so.intra_op_num_threads = 4
RVM = ort.InferenceSession("models/rvm_resnet50_fp32.onnx", _so, providers=["CPUExecutionProvider"])


def face_x(a, b):
    xs = []
    for t in np.linspace(a + 0.2, b - 0.2, 5):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", SRC, "-frames:v", "1", "-vf", "scale=960:540",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        im = np.frombuffer(r.stdout, np.uint8).reshape(540, 960, 3).astype(np.float32) / 255
        src = im.transpose(2, 0, 1)[None]
        rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
        for _ in range(3):
            fgr, pha, *rec = RVM.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3],
                                            "downsample_ratio": np.array([0.5], np.float32)})
        al = pha[0, 0][: int(540 * 0.45)]
        if al.sum() > 50:
            xs.append(float((al.sum(0) * np.arange(960)).sum() / al.sum()) / 960)
    return float(np.median(xs)) if xs else 0.5


AF = ("aresample=48000,pan=mono|c0=0.5*c0+0.5*c1,highpass=f=80,afftdn=nr=10:nf=-40,"
      "equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=4500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150")
CW = 1215                                   # 9:16 window in the 3840x2160 source
import wave as _wave
_w = _wave.open("a16.wav"); _X = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).astype(np.float32) / 32768


def snap(t, win=0.07):
    best = None
    for c in np.arange(t - win, t + win + 1e-6, 0.005):
        s0 = _X[int((c - 0.005) * 16000):int((c + 0.005) * 16000)]
        e = float(np.sqrt((s0 ** 2).mean())) if len(s0) else 1
        if best is None or e < best[0]: best = (e, c)
    return round(float(best[1]), 3)


CUTS = [(beat, snap(a), snap(b)) for beat, a, b in CUTS]
segs, files, t0 = [], [], 0.0
for i, (beat, a, b) in enumerate(CUTS):
    fx = face_x(a, b)
    x0 = int(np.clip(fx * 3840 - CW / 2, 0, 3840 - CW)) // 2 * 2
    d = b - a
    mov, wav = f"parts/{i:02d}.mp4", f"parts/{i:02d}.wav"
    xw = int(np.clip(fx * 3840 - 1080, 0, 3840 - 2160)) // 2 * 2
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC, "-an", "-filter_complex",
        f"[0:v]fps={FPS},split[a][b];[a]crop={CW}:2160:{x0}:0,scale=1080:1920:flags=lanczos,format=yuv420p[t];"
        f"[b]crop=2160:2040:{xw}:0,scale=1080:1020:flags=lanczos,format=yuv420p[w]",
        "-map", "[t]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", mov,
        "-map", "[w]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", mov.replace(".mp4", "_w.mp4"))
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC, "-map", "0:a:0", "-af", AF, "-c:a", "pcm_s16le", wav)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=nb_read_frames",
                            "-of", "csv=p=0", mov], capture_output=True, text=True).stdout.strip())
    segs.append({"i": i, "beat": beat, "a": a, "b": b, "t0": round(t0, 4), "t1": round(t0 + n / FPS, 4), "f0": int(round(t0 * FPS)), "n": n, "x0": x0})
    files.append((mov, wav, n))
    print(f"{i:02d} {beat:7s} {a:7.2f}-{b:7.2f} face {fx:.2f} x0 {x0} frames {n}", flush=True)
    t0 += n / FPS

# join: picture plus voice, 12 ms fades at every cut so nothing clicks
ins, fc = [], []
for i, (mov, wav, n) in enumerate(files):
    ins += ["-i", mov, "-i", wav]
    L = n / FPS
    fc.append(f"[{2*i}:v:0]setpts=PTS-STARTPTS[v{i}];[{2*i+1}:a]afade=t=in:d=0.012,afade=t=out:st={max(0, L-0.02):.3f}:d=0.018,"
              f"apad=whole_dur={L:.5f},atrim=0:{L:.5f},asetpts=PTS-STARTPTS[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=1[v][a]")
run(*(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
       "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "base.mov"]))
run("ffmpeg", "-v", "error", "-y", "-i", "base.mov", "-vn", "-af", "loudnorm=I=-15:TP=-2:LRA=9", "-ar", "48000", "-ac", "1", "voice.wav")
with open("parts/wide.txt", "w") as fh:
    for mov, wav, n in files: fh.write(f"file '{os.path.basename(mov).replace('.mp4', '_w.mp4')}'\n")
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "parts/wide.txt", "-c", "copy", "wide.mov")

# word times on the new timeline
wc = []
for s in segs:
    for x in W:
        if s["a"] - 0.05 <= x["s"] < s["b"] - 0.05:
            wc.append({"w": x["w"], "s": round(s["t0"] + max(0, x["s"] - s["a"]), 3), "e": round(s["t0"] + min(x["e"], s["b"]) - s["a"], 3), "beat": s["beat"]})
json.dump({"segs": segs, "nf": int(round(t0 * FPS)), "dur": round(t0, 3)}, open("segs.json", "w"), indent=1)
json.dump(wc, open("words_cut.json", "w"), indent=0)
print("total", round(t0, 2), "s,", int(round(t0 * FPS)), "frames,", len(wc), "words")
