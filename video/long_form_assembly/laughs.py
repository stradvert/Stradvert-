# laughs.py model.onnx audio16k.wav out_prefix : frame by frame laughter probability for a long recording.
# Uses the open-licence laughter model as data only (ONNX). 4 s windows every 2 s, one score per 0.16 s,
# the highest score wins where windows overlap. Writes out_prefix.npy and prints progress.
import sys, wave
import numpy as np
import onnxruntime as ort

MODEL, AUDIO, OUT = sys.argv[1:4]
SR, WIN, HOP, FRAME = 16000, 64000, 32000, 0.16
w = wave.open(AUDIO)
assert w.getframerate() == SR and w.getnchannels() == 1
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
n = len(x)
so = ort.SessionOptions()
so.intra_op_num_threads = 3
so.log_severity_level = 3
sess = ort.InferenceSession(MODEL, so, providers=['CPUExecutionProvider'])
starts = list(range(0, max(n - WIN, 0) + 1, HOP))
if starts[-1] + WIN < n:
    starts.append(n - WIN)
grid = np.full(int(n / SR / FRAME) + 2, np.nan)
B = 8
for i in range(0, len(starts), B):
    ss = starts[i:i + B]
    wins = np.stack([np.pad(x[s:s + WIN], (0, max(0, WIN - len(x[s:s + WIN])))) for s in ss]).astype(np.float32)
    valid = np.array([min(WIN, n - s) for s in ss], dtype=np.int64)
    _, fp, mask = sess.run(None, {'waveform': wins, 'n_valid': valid})
    fp = fp.astype(np.float64)
    fp[~mask] = np.nan
    for j, s in enumerate(ss):
        for k in range(fp.shape[1]):
            g = int((s / SR + k * FRAME) / FRAME)
            if g < len(grid) and fp[j, k] == fp[j, k]:
                grid[g] = fp[j, k] if grid[g] != grid[g] else max(grid[g], fp[j, k])
    if (i // B) % 40 == 0:
        print(f'{ss[0] / SR / 60:6.1f} min of {n / SR / 60:.1f}', flush=True)
        np.save(OUT + '.npy', grid)
np.save(OUT + '.npy', grid)
print('LAUGH_DONE frames', len(grid), 'over 0.9:', int(np.nansum(grid > 0.9)))
