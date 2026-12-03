# Cut list -> portrait parts (1080x1920, 30 fps) cropped from the 4K source around his face, cleaned voice,
# base.mov, wide.mov and segs.json (where each piece lands on the new timeline). Word times: words_pieces.py.
import json, os, subprocess, wave
import numpy as np, cv2

SRC = "src/raw.mp4"
FPS = 30
# (beat, raw start, raw end[, [(beat, raw time), ...] where a later beat starts inside the same piece]).
# Every edge was set on the waveform (qa/env.py) and checked by transcribing the first and last second of the piece
# alone (qa/clips.py): whole words in, nothing of the neighbouring word left in. Word timestamps from the full
# transcript are up to 0.3 s off at the start of a phrase, so they are never used to cut.
CUTS = [
    ("hook", 44.30, 52.20),
    ("dies", 94.70, 97.12), ("dies", 102.77, 106.32),
    ("fix", 113.95, 116.36), ("fix", 117.12, 119.45),
    ("street", 128.55, 132.10), ("street", 164.10, 168.35),
    ("faces", 187.08, 191.16), ("faces", 191.65, 192.62),
    ("proof", 303.075, 304.72), ("proof", 305.68, 307.40), ("proof", 312.88, 317.42),
    ("offer", 339.475, 340.83), ("offer", 341.31, 342.75),
    ("offer", 380.74, 386.55, [("cta", 381.91)]),
]
# punch-in on alternate pieces, so the cuts between takes read as deliberate (eye line held where it was)
ZOOM = [1.0 if i % 2 == 0 else 1.12 for i in range(len(CUTS))]
EYE_Y = 780                                  # eye line in the 4K frame, from the top of the wide crop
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
CUTS = [c if len(c) == 4 else (*c, []) for c in CUTS]
segs, files, t0 = [], [], 0.0
for i, (beat, a, b, splits) in enumerate(CUTS):
    fx = face_x(a, b)
    x0 = int(np.clip(fx * 3840 - CW / 2, 0, 3840 - CW)) // 2 * 2
    d = b - a
    mov, wav = f"parts/{i:02d}.mp4", f"parts/{i:02d}.wav"
    z = ZOOM[i]; cw, ch = int(2160 / z) // 2 * 2, int(2040 / z) // 2 * 2
    xw = int(np.clip(fx * 3840 - cw / 2, 0, 3840 - cw)) // 2 * 2; yw = int(EYE_Y - EYE_Y / z) // 2 * 2
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC, "-an", "-filter_complex",
        f"[0:v]fps={FPS},split[a][b];[a]crop={CW}:2160:{x0}:0,scale=1080:1920:flags=lanczos,format=yuv420p[t];"
        f"[b]crop={cw}:{ch}:{xw}:{yw},scale=1080:1020:flags=lanczos,format=yuv420p[w]",
        "-map", "[t]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", mov,
        "-map", "[w]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", mov.replace(".mp4", "_w.mp4"))
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC, "-map", "0:a:0", "-af", AF, "-c:a", "pcm_s16le", wav)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=nb_read_frames",
                            "-of", "csv=p=0", mov], capture_output=True, text=True).stdout.strip())
    edges = [(beat, a)] + splits + [(None, b)]
    for (bt, ra), (_, rb) in zip(edges, edges[1:]):
        s0, s1 = t0 + ra - a, (t0 + rb - a) if rb < b else t0 + n / FPS
        segs.append({"i": len(segs), "piece": i, "beat": bt, "a": ra, "b": rb, "t0": round(s0, 4), "t1": round(s1, 4),
                     "f0": int(round(s0 * FPS)), "n": int(round(s1 * FPS)) - int(round(s0 * FPS)), "x0": x0, "zoom": z})
    files.append((mov, wav, n))
    print(f"{i:02d} {beat:7s} {a:7.2f}-{b:7.2f} face {fx:.2f} zoom {z} frames {n}", flush=True)
    t0 += n / FPS

# join: picture plus voice, 8 ms in and 28 ms out at every cut so nothing clicks
ins, fc = [], []
for i, (mov, wav, n) in enumerate(files):
    ins += ["-i", mov, "-i", wav]
    L = n / FPS
    fc.append(f"[{2*i}:v:0]setpts=PTS-STARTPTS[v{i}];[{2*i+1}:a]afade=t=in:d=0.008,afade=t=out:st={max(0, L-0.03):.3f}:d=0.028,"
              f"apad=whole_dur={L:.5f},atrim=0:{L:.5f},asetpts=PTS-STARTPTS[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=1[v][a]")
run(*(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
       "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "base.mov"]))
run("ffmpeg", "-v", "error", "-y", "-i", "base.mov", "-vn", "-af", "loudnorm=I=-15:TP=-2:LRA=9", "-ar", "48000", "-ac", "1", "voice.wav")
with open("parts/wide.txt", "w") as fh:
    for mov, wav, n in files: fh.write(f"file '{os.path.basename(mov).replace('.mp4', '_w.mp4')}'\n")
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "parts/wide.txt", "-c", "copy", "wide.mov")

json.dump({"segs": segs, "nf": int(round(t0 * FPS)), "dur": round(t0, 3)}, open("segs.json", "w"), indent=1)
print("total", round(t0, 2), "s,", int(round(t0 * FPS)), "frames")
