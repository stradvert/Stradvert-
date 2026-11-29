# tension.py: serious cues with no tune in them. A low string drone, a pulse and short low notes that build (tension), one hit for
# the title (impact) and a held bed with a heartbeat for the reveal (suspense). Everything is made here: no samples.
# His note on draft 4: the bell-like score read as cheesy and killed the hook. The hook needs tension.
import numpy as np
from scipy.signal import butter, sosfilt

sr = 48000
D2 = 73.42


def _n(d):
    return int(round(d * sr))


def _f(x, kind, fc, fc2=None, order=2):
    if kind == 'bp':
        sos = butter(order, [fc, fc2], btype='band', fs=sr, output='sos')
    else:
        sos = butter(order, min(fc, sr * 0.45), btype={'lp': 'low', 'hp': 'high'}[kind], fs=sr, output='sos')
    return sosfilt(sos, x, axis=0)


def _saw(f, n, ph=0.0):
    t = np.arange(n) / sr
    y = np.zeros(n)
    k = 1
    while k * f < 5000 and k <= 22:
        y += np.sin(2 * np.pi * k * f * t + ph * k) / k
        k += 1
    return y * 0.64


def _strings(f, n, det=0.005):
    """a small section: three saws a few cents apart, a different mix left and right"""
    left = _saw(f * (1 - det), n, 0.3) + 0.8 * _saw(f, n, 1.1)
    right = _saw(f * (1 + det), n, 2.0) + 0.8 * _saw(f, n, 0.5)
    return np.stack([left, right], axis=1)


def _put(out, x, t, g=1.0):
    i = _n(t)
    m = min(len(x), len(out) - i)
    if m > 0:
        out[i:i + m] += x[:m] * g


def _thump(f0, dec, drop=40.0):
    m = _n(0.5)
    t = np.arange(m) / sr
    ph = 2 * np.pi * (f0 * t + drop * 0.05 * (1 - np.exp(-t / 0.05)))
    y = np.sin(ph) * np.exp(-t / dec)
    return np.stack([y, y], axis=1)


def _drone(dur, lo=170.0, hi=650.0):
    n = _n(dur)
    t = np.arange(n) / sr
    u = np.clip(t / max(dur, 1e-3), 0, 1)[:, None]
    dr = _strings(D2, n, 0.004) + 0.7 * _strings(D2 * 1.5, n, 0.005) + 0.5 * _strings(D2 * 2, n, 0.004)
    dr = _f(_f(dr, 'lp', lo) * (1 - u) + _f(dr, 'lp', hi) * u, 'hp', 70)       # no sub: it has to read on a phone
    return dr * (1 + 0.12 * np.sin(2 * np.pi * 0.23 * t))[:, None]


def _rise(d, seed):
    m = _n(d)
    t = np.arange(m) / sr
    nz = np.random.default_rng(seed).standard_normal((m, 2))
    u = (t / d)[:, None]
    return (_f(nz, 'bp', 300, 900) * (1 - u) + _f(nz, 'bp', 1500, 5000) * u) * u ** 2.2


def tension(dur, bpm=100.0, seed=3):
    """builds from almost nothing to a full pulse and stops dead: for a hook that ends on a cut"""
    n = _n(dur)
    out = np.zeros((n, 2))
    t = np.arange(n) / sr
    u = np.clip(t / max(dur, 1e-3), 0, 1)
    out += _drone(dur, 260, 900) * (0.35 + 0.45 * u)[:, None] * 0.28
    step = 60.0 / bpm / 2                      # short low notes in eighths: D D D D F F E E, D D D D F F G E
    pat = [1, 1, 1, 1, 6 / 5, 6 / 5, 9 / 8, 9 / 8, 1, 1, 1, 1, 6 / 5, 6 / 5, 4 / 3, 9 / 8]
    k = 0
    while k * step < dur - 0.05:
        m = _n(0.26)
        tt = np.arange(m) / sr
        f = D2 * 2 * pat[k % len(pat)]
        note = (_strings(f, m, 0.007) + 0.7 * _strings(f * 2, m, 0.006)) * (np.minimum(1, tt / 0.008) * np.exp(-tt / 0.085))[:, None]
        lvl = (0.10 + 0.9 * (k * step / dur) ** 1.4) * (1.0 if k % 4 == 0 else 0.72)
        _put(out, _f(_f(note, 'lp', 2600), 'hp', 120), k * step, lvl * 1.0)
        k += 1
    beat = 60.0 / bpm                          # the pulse: a soft low thump each beat, a deeper one each bar
    k = 0
    while k * beat < dur - 0.1:
        bar = k % 4 == 0
        _put(out, _thump(46 if bar else 58, 0.16 if bar else 0.09), k * beat, (0.25 + 0.75 * (k * beat / dur)) * (0.42 if bar else 0.22))
        k += 1
    rng = np.random.default_rng(seed)          # ticks of air in sixteenths, from two fifths of the way in
    s16 = step / 2
    k = 0
    while k * s16 < dur - 0.05:
        tk = k * s16
        if tk > dur * 0.4:
            m = _n(0.03)
            nz = _f(rng.standard_normal((m, 2)) * np.exp(-np.arange(m) / sr / 0.006)[:, None], 'hp', 5000)
            _put(out, nz, tk, (0.12 + 0.5 * (tk / dur - 0.4) / 0.6) * (1.0 if k % 2 == 0 else 0.6))
        k += 1
    rd = min(2.5, dur * 0.4)
    _put(out, _rise(rd, seed + 1), dur - rd, 0.7)
    return out * (1.75 - 0.75 * u)[:, None]         # it builds by getting busier more than by getting louder: audible from the first line


def impact(dur):
    """one hit that rings out: for the title"""
    n = _n(dur)
    t = np.arange(n) / sr
    sub = np.sin(2 * np.pi * (38 * t + 30 * 0.12 * (1 - np.exp(-t / 0.12)))) * np.exp(-t / 0.9)
    nz = _f(np.random.default_rng(5).standard_normal((n, 2)), 'lp', 2600) * np.exp(-t / 0.22)[:, None]
    ch = _f(_strings(D2 * 2, n) + _strings(D2 * 3, n) + _strings(D2 * 4, n) + 0.6 * _strings(D2, n), 'lp', 1900) * np.exp(-t / 1.2)[:, None]
    return sub[:, None] * 0.45 + nz * 0.55 + ch * 0.5


def suspense(dur, seed=7):
    """a held low bed with a heartbeat that closes in, and air rising into the cut: for the reveal"""
    n = _n(dur)
    out = np.zeros((n, 2))
    t = np.arange(n) / sr
    u = np.clip(t / max(dur, 1e-3), 0, 1)
    out += _drone(dur, 240, 700) * (0.5 + 0.4 * u)[:, None] * 0.32
    hi = _f(_strings(D2 * 6, n, 0.003) + 0.7 * _strings(D2 * 8, n, 0.004), 'bp', 380, 1500)      # a thin high line that fades in
    out += hi * ((0.25 + 0.75 * u ** 1.5) * (0.8 + 0.2 * np.sin(2 * np.pi * 5.1 * t)))[:, None] * 0.34
    tb = 0.0
    while tb < dur - 0.4:                      # two thumps, the gap between pairs shrinking from 1.15 s to 0.75 s
        g = 0.45 + 0.55 * tb / dur
        _put(out, _thump(78, 0.09, 60), tb, g * 0.5)
        _put(out, _thump(66, 0.11, 60), tb + 0.24, g * 0.4)
        tb += 1.15 - 0.40 * tb / dur
    rd = min(1.8, dur * 0.35)
    _put(out, _rise(rd, seed), dur - rd, 0.6)
    return out


CUES = {'tension': tension, 'impact': impact, 'suspense': suspense}
