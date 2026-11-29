# snd_meme.py: music and sound effects for the meme layer, all synthesised here (no samples), then the final mix.
# Run in the project folder after meme.py audio and cues. music_plan.py there says which cue plays where.
# The score in use is ring.py (two-operator FM, the sound of a polyphonic ringtone). The first set of cues stays below.
#   python3 snd_meme.py            -> mix.wav from speech.wav + music + effects
#   python3 snd_meme.py demo       -> music_demo.wav, a few seconds of each cue
import sys, os, json, wave, re, subprocess
import numpy as np
from scipy.signal import square, sawtooth

B = os.getcwd()
sys.path.insert(0, B)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'counter_reel'))
import synth as sy            # pizz, tuba, marimba, bass, whistle, kick, clap, shaker, block, bell, whoosh, scratch, trombone ...

sr = 48000
FPS = 30
rng = np.random.default_rng(5)


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def buf(d):
    return np.zeros((int(d * sr) + sr, 2))


# ------------------------------------------------------------------------------------------------ chip voices
def pulse(m, dur, duty=0.5, vol=0.3, vib=0.0, slide=0.0):
    n = int((dur + 0.02) * sr)
    t = np.arange(n) / sr
    f = note(m) * 2 ** ((vib * np.sin(2 * np.pi * 6.2 * t) * np.clip((t - 0.09) / 0.1, 0, 1) + slide * t / max(dur, 1e-3)) / 12)
    x = square(2 * np.pi * np.cumsum(f) / sr, duty)
    env = np.clip(t / 0.004, 0, 1) * (0.62 + 0.38 * np.exp(-t * 14)) * np.clip((dur + 0.02 - t) / 0.02, 0, 1)
    return sy.bq(x * env, 'lp', 6500) * vol


def tri(m, dur, vol=0.5):
    n = int((dur + 0.02) * sr)
    t = np.arange(n) / sr
    x = sawtooth(2 * np.pi * note(m) * t, 0.5)
    env = np.clip(t / 0.004, 0, 1) * np.clip((dur + 0.02 - t) / 0.02, 0, 1)
    return x * env * vol


def chat(vol=0.2, dec=90):
    n = int(0.06 * sr)
    t = np.arange(n) / sr
    return sy.bq(rng.standard_normal(n), 'hp', 7000) * np.exp(-t * dec) * vol


def csnare(vol=0.3):
    n = int(0.16 * sr)
    t = np.arange(n) / sr
    return (sy.bq(rng.standard_normal(n), 'bp', 900, 2, 7000) * np.exp(-t * 28) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40)) * vol


def ckick(vol=0.5):
    n = int(0.18 * sr)
    t = np.arange(n) / sr
    f = 50 + 140 * np.exp(-t * 40)
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 16) * 1.6) * vol


def echo(x, delay, fb=0.35, n=3):
    out = x.copy()
    d = int(delay * sr)
    for k in range(1, n + 1):
        if k * d < len(x):
            out[k * d:] += x[:len(x) - k * d] * fb ** k
    return out


# ------------------------------------------------------------------------------------------------ the four cues
def keygen(dur):
    """fast chip tune, the sound of a 2000s crack screen: arpeggios, octave bass, a lead with echo"""
    bpm = 150.0
    beat = 60 / bpm
    out = buf(dur)
    lead = buf(dur)
    chords = [(57, 60, 64), (53, 57, 60), (60, 64, 67), (55, 59, 62)]          # Am F C G
    mel = [[76, None, 81, None, 84, 83, 81, None], [81, None, 84, None, 89, 88, 84, None],
           [79, None, 84, None, 88, 86, 84, None], [86, None, 83, None, 79, 81, 83, None]]
    bars = int(dur / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat
        ch = chords[b % 4]
        sect = (b // 4) % 4
        for s in range(16):                                                      # arpeggio in sixteenths
            m = (ch[0], ch[1], ch[2], ch[0] + 12)[s % 4] + 12
            sy.add(out, sy.st(pulse(m, beat / 4 * 0.9, 0.25, 0.16), -0.35 if s % 2 else 0.35), t0 + s * beat / 4)
        for e in range(8):                                                       # octave bass in eighths
            sy.add(out, tri(ch[0] - 24 + (12 if e % 2 else 0), beat / 2 * 0.85, 0.2), t0 + e * beat / 2)
        if b >= 1:
            for q in range(4):
                sy.add(out, ckick(0.3), t0 + q * beat)
                if q % 2 == 1:
                    sy.add(out, csnare(0.26), t0 + q * beat)
            for e in range(8):
                sy.add(out, sy.st(chat(0.11 if e % 2 else 0.07), 0.2), t0 + e * beat / 2)
        if sect in (1, 3) or b < 4:
            for e, m in enumerate(mel[b % 4]):
                if m:
                    ln = beat / 2 * (1.8 if (e + 1 < 8 and mel[b % 4][e + 1] is None) else 0.9)
                    sy.add(lead, pulse(m, ln, 0.5, 0.2, vib=0.25), t0 + e * beat / 2)
    out += echo(lead, beat * 0.75, 0.33, 3)
    return out[:int(dur * sr)]


def sneaky(dur):
    """tiptoe music: tuba on one and three, plucked strings off the beat, a marimba line that creeps"""
    bpm = 104.0
    beat = 60 / bpm
    out = buf(dur)
    prog = [(38, (62, 65, 69)), (38, (62, 65, 69)), (43, (62, 67, 70)), (45, (61, 64, 69))]      # Dm Dm Gm A
    lines = [[62, None, 65, None, 69, 68, 69, None], [None, 65, None, 62, None, 61, 62, None],
             [67, None, 70, None, 74, 73, 74, None], [None, 73, None, 69, None, 64, 61, None]]
    bars = int(dur / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat
        root, ch = prog[b % 4]
        sect = (b // 4) % 3
        sy.add(out, sy.tuba(root + 12, beat * 0.55, 0.3), t0)
        sy.add(out, sy.tuba(root + 12 + (7 if b % 4 != 3 else -5), beat * 0.55, 0.24), t0 + 2 * beat)
        for q in range(4):
            for j, m in enumerate(ch):
                sy.add(out, sy.st(sy.pizz(m, 0.5), -0.4 + 0.4 * j), t0 + (q + 0.5) * beat, 0.5)
            if q % 2 == 1:
                sy.add(out, sy.st(sy.block(1250, 0.5), 0.3), t0 + q * beat)
        for e in range(8):
            sy.add(out, sy.st(sy.shaker(0.05 if e % 2 else 0.03), -0.2), t0 + e * beat / 2)
        if sect != 1:
            for e, m in enumerate(lines[b % 4]):
                if m:
                    sy.add(out, sy.st(sy.marimba(m + 12, 0.5), 0.15), t0 + e * beat / 2)
    return out[:int(dur * sr)]


def bounce(dur):
    """happy vlog bounce: marimba stabs, a round bass, claps, and a whistle that comes and goes"""
    bpm = 116.0
    beat = 60 / bpm
    out = buf(dur)
    prog = [(36, (60, 64, 67)), (33, (57, 60, 64)), (41, (60, 65, 69)), (43, (59, 62, 67))]      # C Am F G
    tune = [[76, None, 79, 84, None, 83, 79, None], [76, None, 72, 76, None, 79, 76, None],
            [77, None, 81, 84, None, 81, 77, None], [79, None, 83, 86, None, 83, 79, 74]]
    bars = int(dur / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat
        root, ch = prog[b % 4]
        sect = (b // 4) % 4
        for tt, m in ((0, root), (1.5, root), (2, root + 7), (3.5, root + 7)):
            sy.add(out, sy.bass(m + 12, beat * 0.45, 0.28), t0 + tt * beat)
        for q in range(4):
            if q % 2 == 0:
                sy.add(out, sy.kick(0.22), t0 + q * beat)
            else:
                sy.add(out, sy.st(sy.clap(0.4), 0.1), t0 + q * beat)
            for j, m in enumerate(ch):
                sy.add(out, sy.st(sy.marimba(m, 0.45), -0.45 + 0.45 * j), t0 + (q + 0.5) * beat, 0.6)
        for e in range(8):
            sy.add(out, sy.st(sy.shaker(0.09 if e % 2 else 0.05), -0.25), t0 + e * beat / 2)
        if sect in (1, 3):
            for e, m in enumerate(tune[b % 4]):
                if m:
                    sy.add(out, sy.st(sy.whistle(m, beat * 0.42, 0.42), 0.2), t0 + e * beat / 2)
        elif sect == 2:
            for e, m in enumerate(tune[b % 4]):
                if m:
                    sy.add(out, sy.st(sy.pizz(m - 12, 0.6), -0.2), t0 + e * beat / 2)
    return out[:int(dur * sr)]


def chill(dur):
    """slower and warmer for the office and the ending: marimba arpeggios, soft bass, bells now and then"""
    bpm = 88.0
    beat = 60 / bpm
    out = buf(dur)
    prog = [(41, (65, 69, 72, 76)), (38, (62, 65, 69, 72)), (34, (58, 62, 65, 69)), (36, (60, 64, 67, 72))]    # F Dm Bb C
    bars = int(dur / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat
        root, ch = prog[b % 4]
        sy.add(out, sy.bass(root + 12, beat * 1.6, 0.22), t0)
        sy.add(out, sy.bass(root + 19, beat * 0.8, 0.16), t0 + 2.5 * beat)
        order = (0, 1, 2, 3, 2, 1, 2, 3)
        for e in range(8):
            sy.add(out, sy.st(sy.marimba(ch[order[e]], 0.42 if e % 2 else 0.5), -0.3 + 0.6 * (e % 4) / 3), t0 + e * beat / 2)
            sy.add(out, sy.st(sy.shaker(0.04, 80), 0.3), t0 + e * beat / 2)
        if b % 2 == 1:
            sy.add(out, sy.bell((ch[2] + 12, ch[3] + 12), 0.5), t0 + 3 * beat)
        if b >= 2:
            sy.add(out, sy.kick(0.14), t0)
            sy.add(out, sy.st(sy.block(900, 0.3), -0.2), t0 + 2 * beat)
    return out[:int(dur * sr)]


import ring
import tension
CUES = dict(ring.CUES)                 # the score in polyphonic ringtone voices (draft 4). the draft 3 cues stay above for reference
CUES.update(tension.CUES)          # draft 5: no tune. tension, impact, suspense (tension.py)


# ------------------------------------------------------------------------------------------------ effects
def boom():
    n = int(1.3 * sr)
    t = np.arange(n) / sr
    f = 36 + 70 * np.exp(-t * 9)
    x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 3.6)
    x += 0.5 * sy.bq(rng.standard_normal(n), 'lp', 600) * np.exp(-t * 30)
    x = np.tanh(x * 2.4) * 0.8
    y = sy.st(x)
    return y + 0.3 * sy.reverb(sy.bq(x, 'hp', 60), 1.3, lp=900, hp=50, seed=4)[:n]


def blip_no():
    x = np.concatenate([pulse(64, 0.07, 0.5, 0.22), pulse(59, 0.11, 0.5, 0.22)])
    return sy.bq(x, 'lp', 3000)


def glitch():
    n = int(0.14 * sr)
    x = rng.standard_normal(n)
    x = np.repeat(x[::9], 9)[:n] * np.exp(-np.arange(n) / sr * 14)
    c = pulse(96, 0.05, 0.5, 0.3)
    x[:len(c)] += 0.5 * c[:n]
    return sy.bq(x, 'hp', 800) * 0.22


def key_clicks(d, count):
    out = np.zeros(int((d + 0.1) * sr))
    for i in range(count):
        t = d * (i + 0.5 * rng.random()) / count
        m = int(0.03 * sr)
        u = np.arange(m) / sr
        c = sy.bq(rng.standard_normal(m), 'bp', 1800 + 800 * rng.random(), 2, 6500) * np.exp(-u * 230) + 0.4 * np.sin(2 * np.pi * 320 * u) * np.exp(-u * 120)
        j = int(t * sr)
        out[j:j + m] += c * (0.5 + 0.5 * rng.random())
    return out * 0.3


def click():
    out = np.zeros(int(0.12 * sr))
    for t, g in ((0.0, 1.0), (0.055, 0.6)):
        m = int(0.02 * sr)
        u = np.arange(m) / sr
        out[int(t * sr):int(t * sr) + m] += sy.bq(rng.standard_normal(m), 'bp', 2500, 2, 7000) * np.exp(-u * 300) * g
    return out * 0.35


def modem(d=1.5):
    """a dial-up style handshake, built from tones and hiss (telephone band)"""
    n = int(d * sr)
    t = np.arange(n) / sr
    x = np.zeros(n)
    a, b = int(0.0 * sr), int(0.22 * sr)
    x[a:b] = np.sin(2 * np.pi * 2100 * t[a:b]) * 0.6
    a, b = int(0.24 * sr), int(0.62 * sr)
    w = (np.sin(2 * np.pi * 9 * t[a:b]) > 0)
    x[a:b] = np.where(w, np.sin(2 * np.pi * 1200 * t[a:b]), np.sin(2 * np.pi * 2400 * t[a:b])) * 0.5
    a, b = int(0.64 * sr), int(0.95 * sr)
    f = 1000 + 1400 * (t[a:b] - t[a]) / 0.31
    x[a:b] = (np.sin(2 * np.pi * np.cumsum(f) / sr) + 0.6 * np.sin(2 * np.pi * 1800 * t[a:b])) * 0.4
    a = int(0.97 * sr)
    hiss = rng.standard_normal(n - a)
    x[a:] = (sy.bq(hiss, 'bp', 900, 2, 3200) * 0.7 + 0.25 * np.sin(2 * np.pi * 1650 * t[a:])) * np.clip((d - t[a:]) / 0.25, 0, 1)
    x = sy.bq(sy.bq(x, 'hp', 350), 'lp', 3400)
    return x * 0.28


def crickets(d):
    n = int(d * sr)
    t = np.arange(n) / sr
    out = np.zeros((n, 2))
    for f0, rate, pan, ph, g in ((4350, 2.3, -0.5, 0.0, 1.0), (4720, 1.9, 0.55, 0.3, 0.7), (3980, 2.7, 0.1, 0.6, 0.45)):
        cyc = (t * rate + ph) % 1.0
        burst = (cyc < 0.42).astype(float)
        trill = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 34 * t))
        env = burst * trill
        k = int(0.004 * sr)
        env = np.convolve(env, np.ones(k) / k, mode='same')
        x = np.sin(2 * np.pi * f0 * t + 0.6 * np.sin(2 * np.pi * 34 * t)) * env * g
        out += sy.st(x, pan)
    night = sy.bq(rng.standard_normal(n), 'bp', 200, 2, 1200) * 0.05
    out += sy.st(night)
    fade = np.clip(t / 0.12, 0, 1) * np.clip((d - t) / 0.2, 0, 1)
    return out * fade[:, None] * 0.2


def slam():
    x = sy.stamp(1.0)
    y = sy.st(np.pad(x, (0, int(1.5 * sr) - len(x))))
    c = sy.crash(0.5, 1.0)
    y[:min(len(y), len(c))] += c[:min(len(y), len(c))] * 0.5
    b = boom()
    y[:min(len(y), len(b))] += b[:min(len(y), len(b))] * 0.6
    return y


def err():
    x = np.concatenate([pulse(52, 0.09, 0.5, 0.3), pulse(45, 0.2, 0.5, 0.3)])
    m = sy.marimba(40, 0.9)
    y = np.zeros(max(len(x), len(m)))
    y[:len(x)] += sy.bq(x, 'lp', 2400)
    y[:len(m)] += m
    return y


def fail():
    seq = [(67, 0.16), (64, 0.16), (60, 0.16), (55, 0.5)]
    out = []
    for m, d in seq:
        out.append(pulse(m, d, 0.5, 0.2, vib=0.3 if d > 0.3 else 0, slide=-1.5 if d > 0.3 else 0)[:int(d * sr)])
    return sy.bq(np.concatenate(out), 'lp', 4200)


def effect(e):
    k = e['k']
    if k == 'ask_no':
        return ring.no_blip(), 0.7
    if k == 'ask_yes':
        return ring.yes_jingle(), 1.0
    if k == 'tapestop':
        return ring.tapestop(), 1.0
    if k == 'bleep':                                         # a censor tone on its own (a held-back answer in a hook)
        m = int(e.get('d', 0.6) * sr)
        x = np.sin(2 * np.pi * 1000 * np.arange(m) / sr)
        r = int(0.006 * sr)
        x[:r] *= np.linspace(0, 1, r)
        x[-r:] *= np.linspace(1, 0, r)
        return np.stack([x, x], axis=1) * 0.11, 1.0
    if k == 'riser':
        return ring.riser(e['d']), 0.9
    if k == 'ask_name':
        return sy.pop(1.0, 420), 1.0
    if k == 'tick':
        return sy.block(1500, 0.5), 0.5
    if k == 'toast':
        return sy.whoosh(0.24, 0.6, 600, 6000), 0.7
    if k == 'done':
        return sy.bell((88, 93), 0.9), 0.75
    if k == 'boom':
        return boom(), 0.55
    if k == 'whoosh':
        return sy.whoosh(0.4, 0.9), 0.75
    if k == 'glitch':
        return glitch(), 0.8
    if k == 'scratch':
        return sy.scratch(1.0, 0.2), 1.0
    if k == 'crickets':
        return crickets(e['d']), 1.0
    if k == 'keys':
        return key_clicks(e['d'], e['n']), 1.0
    if k == 'click':
        return click(), 1.0
    if k == 'modem':
        return modem(e.get('d', 1.5)), 0.8
    if k == 'slam':
        return slam(), 0.7
    if k == 'error':
        return err(), 0.8
    if k == 'tile':
        return sy.block(900 + 60 * e.get('i', 0), 0.6), 0.5
    if k == 'fail':
        return fail(), 0.7
    if k == 'trombone':
        return sy.trombone(0, 1.0), 0.6
    if k == 'pop':
        return sy.pop(1.0), 1.0
    return None, 0


# ------------------------------------------------------------------------------------------------ mix
def when(P, EV, spec_):
    """'ID@s', 'ID@e' (start or end of the pieces with that id, base or line), 'yes2' (the second yes), plus an offset"""
    off = 0.0
    m = re.match(r'(.+?)([+-][0-9.]+)$', spec_)
    if m:
        spec_, off = m.group(1), float(m.group(2))
    if spec_.startswith('ev:'):
        _, kind, nth = spec_.split(':')
        return [e['t'] for e in EV if e['k'] == kind][int(nth) - 1] + off
    if spec_.startswith('yes'):
        ys = [e['t'] for e in EV if e['k'] == 'ask_yes']
        return ys[int(spec_[3:]) - 1] + off
    name, edge = spec_.split('@')
    ps = [p for p in P if p['id'] == name or p.get('base') == name or p.get('vo') == name]
    if not ps:
        raise KeyError(name)
    return (ps[0]['at'] / FPS if edge == 's' else (ps[-1]['at'] + ps[-1]['n']) / FPS) + off


def main():
    import importlib
    music_plan = importlib.import_module(os.environ.get('MUSIC_PLAN', 'music_plan'))      # MUSIC_PLAN=music_plan_A: audition another plan
    TAG = os.environ.get('MIX_TAG', '')                                                    # MIX_TAG=A: write mix_A.wav, leave mix.wav alone
    P = json.load(open(B + '/edl.json'))
    EV = json.load(open(B + '/events.json'))
    w = wave.open(B + '/speech.wav')
    sp = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768.0
    n = len(sp)
    total = n / sr
    # music
    mus = np.zeros((n, 2))
    level = np.zeros(n)
    kind_gain = music_plan.GAIN
    for p in P:                                              # how loud the music may be under each kind of piece
        a, b = p['at'] * 1600, (p['at'] + p['n']) * 1600
        g = kind_gain.get(p['kind'], 0.3)
        if p['kind'] == 'vo' and p.get('va'):
            g = kind_gain.get('voice', kind_gain['sync'])
        if p['kind'] == 'sync' and p['src'] == 'C':
            g = 0.0
        level[a:b] = g
    k = int(0.25 * sr)
    c = np.cumsum(np.pad(level, (k // 2 + 1, k // 2), mode='edge'))          # moving average by running sum (a plain convolve takes hours here)
    level = ((c[k:] - c[:-k]) / k)[:n]
    for reg in music_plan.REGIONS:
        cue, a_, b_, end = reg[:4]
        own_gain = reg[4] if len(reg) > 4 else None                                        # a region can carry its own level
        try:
            t0, t1 = when(P, EV, a_), when(P, EV, b_)
        except (KeyError, IndexError) as ex:
            print('  music region skipped', cue, a_, b_, ex)
            continue
        if t1 - t0 < 0.8:
            continue
        if cue.startswith('file:'):                          # a real track: 'file:<name in music/>@<seconds into it>'
            name, _, off = cue[5:].partition('@')
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', off or '0', '-t', f'{t1 - t0 + 0.1:.3f}', '-i', f'{B}/music/{name}', '-ac', '2', '-ar', str(sr),
                                '-f', 'f32le', '-'], capture_output=True)
            x = np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64).reshape(-1, 2)
            x = sy.bq(sy.bq(x, 'hp', 110), 'lp', 11000)
        else:
            x = sy.bq(sy.bq(CUES[cue](t1 - t0 + 0.1), 'hp', getattr(music_plan, 'HP', {}).get(cue, 240)), 'lp', 7000)
        if cue.startswith('file:'):                          # a real track is levelled on what a small speaker plays (above 170 Hz):
            ref = np.sqrt((sy.bq(x, 'hp', 170) ** 2).mean()) + 1e-9           # a track that is nearly all bass would otherwise sit silent on a phone
            x *= min(0.1 / ref, 0.2 / (np.sqrt((x ** 2).mean()) + 1e-9))
        else:
            x /= (np.sqrt((x ** 2).mean()) + 1e-9) / 0.1
        m = len(x)
        env = np.ones(m)
        fi = int(0.05 * sr)
        env[:fi] = np.linspace(0, 1, fi)
        fo = int({'cut': 0.04, 'fade': 0.9, 'slow': 2.0, 'hit': 0.02, 'ring': 0.3}[end] * sr)
        fo = min(fo, m - fi)
        env[-fo:] *= np.linspace(1, 0, fo)
        i0 = int(t0 * sr)
        m = min(m, n - i0)
        mus[i0:i0 + m] += x[:m] * env[:m, None] * (own_gain if own_gain is not None else music_plan.CUE_GAIN.get(cue, 1.0))
        print(f'  music {cue:7s} {t0:7.2f} to {t1:7.2f}  ends {end}')
    mus *= level[:, None]
    # effects
    fxb = np.zeros((n + sr * 3, 2))
    for e in EV + music_plan.extra(P, EV, when):
        x, g = effect(e)
        if x is None:
            continue
        sy.add(fxb, x, e['t'], g * music_plan.FX_GAIN)
    fxb = fxb[:n]
    mix = sp + mus * music_plan.MUSIC_GAIN + fxb
    for name, arr in (('music', mus * music_plan.MUSIC_GAIN), ('fx', fxb), ('premix', mix)):
        ww = wave.open(f'{B}/{name}.wav', 'wb')
        ww.setnchannels(2)
        ww.setsampwidth(2)
        ww.setframerate(sr)
        ww.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes())
        ww.close()
    r = subprocess.run(['ffmpeg', '-nostats', '-i', B + '/premix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/premix.wav', '-af', f'volume={-16.0 - I:.2f}dB,alimiter=limit=0.89:level=false:attack=3:release=60,aresample=48000',
                    '-c:a', 'pcm_s16le', B + f"/mix{'_' + TAG if TAG else ''}.wav"], check=True)
    r2 = subprocess.run(['ffmpeg', '-nostats', '-i', B + f"/mix{'_' + TAG if TAG else ''}.wav", '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print('final', re.findall(r'I:\s+(-?[0-9.]+) LUFS', r2)[-1], 'LUFS, peak', re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', r2)[-1], 'dBFS,', round(total, 2), 's')
    for name in ('music', 'fx'):
        rr = subprocess.run(['ffmpeg', '-nostats', '-i', f'{B}/{name}.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        print('  ', name, re.findall(r'I:\s+(-?[0-9.]+) LUFS', rr)[-1], 'LUFS')


def demo():
    out = []
    for name in ('build', 'hold', 'theme', 'sneak', 'happy', 'soft'):
        x = sy.bq(sy.bq(CUES[name](10.0), 'hp', 240), 'lp', 7000)
        x /= (np.sqrt((x ** 2).mean()) + 1e-9) / 0.1
        out.append(x)
        print(name, 'peak', round(float(np.abs(x).max()), 2))
    y = np.concatenate(out)
    ww = wave.open(B + '/music_demo.wav', 'wb')
    ww.setnchannels(2)
    ww.setsampwidth(2)
    ww.setframerate(sr)
    ww.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    ww.close()


if __name__ == '__main__':
    demo() if len(sys.argv) > 1 and sys.argv[1] == 'demo' else main()
