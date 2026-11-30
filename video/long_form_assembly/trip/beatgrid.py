# beatgrid.py <music file> <from> <to> [beat seconds] : fit a beat grid to one stretch of a track, so cuts can sit on it.
# Fit the stretch you will use: a tempo measured over a whole file was 1.5 percent out in its loud section, which is a beat every
# forty seconds. Prints the beat, a time a beat falls on, and the level of every beat (the loud ones every four are the bar lines).
# In the cut list: grid(beat, 2) puts every cut that is not speech on the half beat, and the music region starts on a bar line
# ('file:<name>@<bar time>'). After the mix, fit the music bus again and compare with the cut times.
import subprocess, sys, numpy as np
sr, hop = 22050, 256


def load(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def flux(y):
    n = (len(y) - 1024) // hop
    win = np.hanning(1024)
    S = np.abs(np.array([np.fft.rfft(y[i * hop:i * hop + 1024] * win) for i in range(n)]))
    L = np.log1p(30 * S)
    return np.maximum(0, L[1:] - L[:-1]).sum(axis=1)


def guess(x, a, b):
    """a first tempo from the flux's own rhythm (0.33 to 1.0 s a beat)"""
    f = flux(x[int(a * sr):int(b * sr)])
    f = f - f.mean()
    lags = np.arange(int(0.33 * sr / hop), int(1.0 * sr / hop))
    ac = [float((f[:-l] * f[l:]).sum()) for l in lags]
    return lags[int(np.argmax(ac))] * hop / sr


def fit(x, a, b, g):
    """the beat length near g and a time a beat falls on, for seconds a..b of x"""
    f = flux(x[int(a * sr):int(b * sr)])
    ft = a + (np.arange(len(f)) + 1) * hop / sr + 512 / sr
    best = None
    for beat in np.arange(g * 0.97, g * 1.03, 0.0002):
        for ph in np.arange(0, beat, 0.005):
            idx = np.searchsorted(ft, np.arange(a + ph, b - 0.1, beat))
            idx = idx[idx < len(f) - 3]
            s = np.mean([f[max(0, i - 1):i + 2].max() for i in idx])
            if best is None or s > best[0]:
                best = (s, beat, a + ph)
    return best[1], best[2]


if __name__ == '__main__':
    path, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    x = load(path)
    g = float(sys.argv[4]) if len(sys.argv) > 4 else guess(x, a, b)
    beat, t0 = fit(x, a, b, g)
    print('beat', round(beat, 4), 's =', round(60 / beat, 1), 'bpm, a beat at', round(t0, 3))
    row, t = [], t0
    while t < b:
        i0, i1 = int(t * sr), int((t + beat) * sr)
        row.append(f'{t:6.2f}:{20 * np.log10(np.sqrt((x[i0:i1] ** 2).mean()) + 1e-9):4.0f}')
        t += beat
    for i in range(0, len(row), 8):
        print('  ', ' '.join(row[i:i + 8]))
