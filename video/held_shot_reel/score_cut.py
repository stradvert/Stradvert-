# The score for a short loop: a stretch of one track brought onto the reel's beat grid, levelled to a loudness
# target, with a short fade at each end so the loop does not click.
#   python3 score_cut.py track.mp3 out.wav start_s tempo_ratio seconds target_lufs
import sys, subprocess, re, numpy as np, soundfile as sf
src, out, t0, ratio, secs, tgt = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
SR = 48000
af = 'atempo=%.6f,highpass=f=45,lowshelf=f=120:g=-3' % ratio
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % t0, '-i', src, '-af', af, '-t', '%.3f' % (secs + 0.5), '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)[:int(round(secs * SR))]
def lufs(y):
    sf.write(out + '.tmp.wav', y, SR, subtype='FLOAT')
    r = subprocess.run(['ffmpeg', '-v', 'info', '-i', out + '.tmp.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
    return i, pk
i0, p0 = lufs(x)
g = 10 ** ((tgt - i0) / 20); y = x * g
# soft limit anything over -1.5 dBFS (tanh knee), then check
lim = 10 ** (-1.5 / 20); over = np.abs(y) > lim * 0.8
y = np.where(over, np.sign(y) * (lim * 0.8 + (lim * 0.2) * np.tanh((np.abs(y) - lim * 0.8) / (lim * 0.2))), y)
n_in, n_out = int(0.005 * SR), int(0.08 * SR)
y[:n_in] *= np.linspace(0, 1, n_in)[:, None]; y[-n_out:] *= (np.cos(np.linspace(0, np.pi / 2, n_out)) ** 2)[:, None]
i1, p1 = lufs(y)
sf.write(out, y, SR, subtype='PCM_24')
import os; os.remove(out + '.tmp.wav')
print('in  %.1f LUFS peak %.1f dBFS   gain %.1f dB   out %.1f LUFS peak %.1f dBTP   %d samples (%.3f s)' % (i0, p0, 20 * np.log10(g), i1, p1, len(y), len(y) / SR))
