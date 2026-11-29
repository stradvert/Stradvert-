# ring.py: the score as a 2004 phone would play it. Two-operator FM voices (the sound of polyphonic ringtones), thin drums,
# original tunes. A dramatic build and a suspense hold for the hook, a theme, and lighter cues for the body.
import numpy as np
import synth as sy            # ../counter_reel/synth.py: filters, stereo, add()

sr = 48000
rng = np.random.default_rng(9)


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def buf(d):
    return np.zeros((int(d * sr) + sr, 2))


def fm(m, dur, vol=0.3, ratio=1.0, idx=2.0, dec=7.0, vib=0.0, amp_dec=0.0, pan=0.0):
    """one FM note: a sine whose phase is pushed by a second sine. the push fades, so the note starts bright and mellows"""
    n = int((dur + 0.04) * sr)
    t = np.arange(n) / sr
    ph = 2 * np.pi * note(m) * t
    if vib:
        ph = ph + vib * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.12) / 0.1, 0, 1)
    ie = idx * (0.25 + 0.75 * np.exp(-t * dec))
    x = np.sin(ph + ie * np.sin(ratio * ph))
    env = np.clip(t / 0.004, 0, 1) * np.exp(-t * amp_dec) * np.clip((dur + 0.04 - t) / 0.035, 0, 1)
    return sy.st(x * env * vol, pan)


LEAD = dict(ratio=1.0, idx=2.6, dec=5.0, vib=0.18)
BELL = dict(ratio=3.5, idx=1.4, dec=9.0, amp_dec=5.0)
PLUCK = dict(ratio=2.0, idx=2.2, dec=18.0, amp_dec=7.0)
BASS = dict(ratio=1.0, idx=1.6, dec=10.0, amp_dec=3.0)
PAD = dict(ratio=2.0, idx=0.9, dec=1.0)


def kick(vol=0.5):
    n = int(0.09 * sr)
    t = np.arange(n) / sr
    return np.sin(2 * np.pi * np.cumsum(70 + 190 * np.exp(-t * 60)) / sr) * np.exp(-t * 38) * vol


def snare(vol=0.3):
    n = int(0.1 * sr)
    t = np.arange(n) / sr
    return sy.bq(rng.standard_normal(n), 'bp', 1400, 2, 6000) * np.exp(-t * 45) * vol


def hat(vol=0.15):
    n = int(0.03 * sr)
    t = np.arange(n) / sr
    return sy.bq(rng.standard_normal(n), 'hp', 6500) * np.exp(-t * 160) * vol


# ------------------------------------------------------------------------------------------------ the hook
def build(dur):
    """dramatic and rising: a pulse that gathers arpeggios, a kick, a climbing lead and a roll. it ends where the next cue hits"""
    bpm = 124.0
    beat = 60 / bpm
    out = buf(dur)
    prog = [(50, (62, 65, 69, 74)), (46, (58, 62, 65, 70)), (43, (55, 58, 62, 67)), (45, (57, 61, 64, 69))]      # Dm Bb Gm A
    nb = int(dur / beat) + 1
    for b in range(nb):
        t0 = b * beat
        p = t0 / max(dur, 1e-6)
        root, ch = prog[(b // 4) % 4]
        for e in range(2):                                           # the pulse
            sy.add(out, fm(root - 12 + (12 if e else 0), beat / 2 * 0.8, 0.26 + 0.2 * p, **BASS), t0 + e * beat / 2)
        if p > 0.1:
            div = 4 if p > 0.55 else 2
            for e in range(div):
                sy.add(out, sy.st(hat(0.06 + 0.12 * p), 0.3), t0 + e * beat / div)
        if p > 0.22:
            div = 4 if p > 0.78 else 2
            up = 12 if p > 0.5 else 0
            for e in range(div):
                m = ch[(b * div + e) % 4] + up
                sy.add(out, fm(m, beat / div * 0.9, 0.12 + 0.14 * p, pan=-0.4 if e % 2 else 0.4, **PLUCK), t0 + e * beat / div)
        if p > 0.34:
            sy.add(out, kick(0.3 + 0.25 * p), t0)
    for q, m in enumerate((74, 77, 81, 86)):                         # the lead climbs a step each quarter
        a = dur * q / 4.0
        sy.add(out, fm(m, dur / 4.0 * 0.96, 0.10 + 0.05 * q, **LEAD), a)
    t = max(0.0, dur - 1.1)                                          # the roll into the hit
    k = 0
    while t < dur - 0.02:
        v = 0.12 + 0.3 * (1 - (dur - t) / 1.1)
        sy.add(out, sy.st(snare(v), 0.0), t)
        t += 0.085 if (dur - t) > 0.5 else 0.055
        k += 1
    return out[:int(dur * sr)]


def hold(dur):
    """suspense: one hit, then a low drone that trembles, a clock, and a bell that asks a question"""
    out = buf(dur)
    for m in (38, 50, 62):
        sy.add(out, fm(m, 1.2, 0.34, **BASS), 0.0)
    sy.add(out, kick(0.6), 0.0)
    n = int(dur * sr)
    t = np.arange(n) / sr
    drone = (np.sin(2 * np.pi * note(50) * t + 0.9 * np.sin(2 * np.pi * note(50) * 2 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 5.0 * t))) * 0.12
    out[:n] += sy.st(drone * np.clip(t / 0.4, 0, 1))
    beat = 0.5
    for b in range(int(dur / beat) + 1):
        sy.add(out, sy.st(hat(0.1), -0.3 if b % 2 else 0.3), b * beat)
        if b % 4 == 2:
            sy.add(out, fm(86 if (b // 4) % 2 == 0 else 85, 0.9, 0.16, **BELL), b * beat)
    return out[:n]


# ------------------------------------------------------------------------------------------------ the body
def theme(dur):
    """the tune: a bright lead over bell arpeggios and an octave bass, the way a phone played a pop song"""
    bpm = 132.0
    beat = 60 / bpm
    out = buf(dur)
    chords = [(57, 60, 64), (53, 57, 60), (60, 64, 67), (55, 59, 62)]          # Am F C G
    mel = [[76, None, 81, None, 84, 83, 81, None], [81, None, 84, None, 89, 88, 84, None],
           [79, None, 84, None, 88, 86, 84, None], [86, None, 83, None, 79, 81, 83, None]]
    bars = int(dur / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat
        ch = chords[b % 4]
        for e in range(8):
            sy.add(out, fm((ch[0], ch[1], ch[2], ch[1])[e % 4] + 12, beat / 2 * 0.85, 0.13, pan=-0.35 if e % 2 else 0.35, **BELL), t0 + e * beat / 2)
            sy.add(out, fm(ch[0] - 12 + (12 if e % 2 else 0), beat / 2 * 0.8, 0.24, **BASS), t0 + e * beat / 2)
            sy.add(out, sy.st(hat(0.1 if e % 2 else 0.06), 0.2), t0 + e * beat / 2)
        for q in range(4):
            sy.add(out, kick(0.45), t0 + q * beat) if q % 2 == 0 else sy.add(out, sy.st(snare(0.24)), t0 + q * beat)
        for e, m in enumerate(mel[b % 4]):
            if m:
                ln = beat / 2 * (1.8 if (e + 1 < 8 and mel[b % 4][e + 1] is None) else 0.9)
                sy.add(out, fm(m, ln, 0.2, **LEAD), t0 + e * beat / 2)
    return out[:int(dur * sr)]


def sneak(dur):
    """the hunt: a tiptoe bass, two-note stabs off the beat, and a small bell figure that comes and goes"""
    bpm = 100.0
    beat = 60 / bpm
    out = buf(dur)
    prog = [(50, (65, 69)), (50, (65, 69)), (55, (67, 70)), (57, (64, 69))]                      # Dm Dm Gm A
    lines = [[74, None, 77, None, 81, 80, 81, None], [None, 77, None, 74, None, 73, 74, None],
             [79, None, 82, None, 86, 85, 86, None], [None, 85, None, 81, None, 76, 73, None]]
    bars = int(dur / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat
        root, ch = prog[b % 4]
        sect = (b // 4) % 3
        sy.add(out, fm(root - 12, beat * 0.35, 0.3, **BASS), t0)
        sy.add(out, fm(root - 12 + (7 if b % 4 != 3 else -5), beat * 0.35, 0.24, **BASS), t0 + 2 * beat)
        for q in range(4):
            for j, m in enumerate(ch):
                sy.add(out, fm(m, beat * 0.22, 0.11, pan=-0.4 + 0.8 * j, **PLUCK), t0 + (q + 0.5) * beat)
            sy.add(out, sy.st(hat(0.07), 0.25), t0 + q * beat)
        if sect == 2:
            for e, m in enumerate(lines[b % 4]):
                if m:
                    sy.add(out, fm(m, beat * 0.4, 0.14, **BELL), t0 + e * beat / 2)
    return out[:int(dur * sr)]


def happy(dur):
    """lighter: a round bass, bell chords off the beat, and the lead whistles a tune every other phrase"""
    bpm = 116.0
    beat = 60 / bpm
    out = buf(dur)
    prog = [(48, (60, 64, 67)), (45, (57, 60, 64)), (53, (60, 65, 69)), (55, (59, 62, 67))]      # C Am F G
    tune = [[76, None, 79, 84, None, 83, 79, None], [76, None, 72, 76, None, 79, 76, None],
            [77, None, 81, 84, None, 81, 77, None], [79, None, 83, 86, None, 83, 79, 74]]
    bars = int(dur / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat
        root, ch = prog[b % 4]
        sect = (b // 4) % 4
        for tt, m in ((0, root), (1.5, root), (2, root + 7), (3.5, root + 7)):
            sy.add(out, fm(m - 12, beat * 0.4, 0.26, **BASS), t0 + tt * beat)
        for q in range(4):
            sy.add(out, kick(0.36), t0 + q * beat) if q % 2 == 0 else sy.add(out, sy.st(snare(0.18)), t0 + q * beat)
            for j, m in enumerate(ch):
                sy.add(out, fm(m, beat * 0.3, 0.1, pan=-0.45 + 0.45 * j, **BELL), t0 + (q + 0.5) * beat)
        for e in range(8):
            sy.add(out, sy.st(hat(0.08 if e % 2 else 0.05), -0.25), t0 + e * beat / 2)
        if sect in (1, 3):
            for e, m in enumerate(tune[b % 4]):
                if m:
                    sy.add(out, fm(m, beat * 0.42, 0.17, **LEAD), t0 + e * beat / 2)
    return out[:int(dur * sr)]


def soft(dur):
    """slower and warmer for the story parts and the ending: bell arpeggios over long bass notes"""
    bpm = 88.0
    beat = 60 / bpm
    out = buf(dur)
    prog = [(53, (65, 69, 72, 76)), (50, (62, 65, 69, 72)), (46, (58, 62, 65, 69)), (48, (60, 64, 67, 72))]    # F Dm Bb C
    bars = int(dur / (4 * beat)) + 1
    order = (0, 1, 2, 3, 2, 1, 2, 3)
    for b in range(bars):
        t0 = b * 4 * beat
        root, ch = prog[b % 4]
        sy.add(out, fm(root - 12, beat * 1.7, 0.24, **BASS), t0)
        sy.add(out, fm(root - 5, beat * 0.9, 0.16, **BASS), t0 + 2.5 * beat)
        for e in range(8):
            sy.add(out, fm(ch[order[e]] + 12, beat * 0.55, 0.13 if e % 2 else 0.16, pan=-0.3 + 0.6 * (e % 4) / 3, **BELL), t0 + e * beat / 2)
        if b >= 2:
            sy.add(out, kick(0.22), t0)
            for q in (1, 3):
                sy.add(out, sy.st(hat(0.06), 0.3), t0 + q * beat)
        if b % 4 == 3:
            sy.add(out, fm(ch[3] + 24, beat * 1.5, 0.1, **BELL), t0 + 3 * beat)
    return out[:int(dur * sr)]


CUES = {'build': build, 'hold': hold, 'theme': theme, 'sneak': sneak, 'happy': happy, 'soft': soft}


# ------------------------------------------------------------------------------------------------ effects in the same voice
def tapestop():
    n = int(0.42 * sr)
    t = np.arange(n) / sr
    f = 520 * np.exp(-t * 7.5) + 40
    x = np.sin(2 * np.pi * np.cumsum(f) / sr) * 0.6 + 0.25 * sy.bq(rng.standard_normal(n), 'bp', 300, 2, 2500) * np.exp(-t * 9)
    return x * np.clip((0.42 - t) / 0.08, 0, 1) * 0.35


def riser(d):
    """a climb into the title: rising arpeggio notes that get closer together, over swelling hiss"""
    out = buf(d)
    n = int(d * sr)
    x = np.arange(n) / n
    hiss = sy.bq(rng.standard_normal(n), 'bp', 900, 2, 7000) * x ** 2 * 0.12
    out[:n] += sy.st(hiss)
    t, k = 0.0, 0
    scale = (62, 65, 69, 74, 77, 81, 86, 89, 93)
    while t < d - 0.03:
        sy.add(out, fm(scale[min(k, len(scale) - 1)], 0.09, 0.14 + 0.1 * t / d, **PLUCK), t)
        t += max(0.045, 0.16 * (1 - t / d))
        k += 1
    return out[:n]


def yes_jingle():
    out = buf(1.2)
    for i, m in enumerate((79, 84, 88, 91)):
        sy.add(out, fm(m, 0.5, 0.2, **BELL), i * 0.075)
    return out


def no_blip():
    out = buf(0.4)
    sy.add(out, fm(69, 0.07, 0.2, **PLUCK), 0.0)
    sy.add(out, fm(63, 0.14, 0.2, **PLUCK), 0.08)
    return out
