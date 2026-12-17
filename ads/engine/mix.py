"""Sound for a collage ad: the voice (through an old wireless set if asked), paper foley on every piece, and real
recordings underneath that change with the year being talked about.

    python ads/engine/mix.py <ad_dir> [name] [--music "ads/music/Track.mp3"] [--dry] [--no-music] [--no-foley]
        out/picture.mp4 + vo/vo.wav + out/events.json + out/marks.json  ->  out/<name>.mp4

script.json:
  "music": [ {"file": "ads/music/pd/x.mp3", "from": "hook",  "start": 12.0},      one entry per stretch of the ad
             {"file": "ads/music/cc0/y.mp3", "from": "hist2", "start": "auto"},    from = a line id, a mark saved by build.py, or seconds
             {"file": "ads/music/cc0/z.mp3", "from": "villain", "tone": "wall"},   tone: wall = heard through a wall
             {"file": "ads/music/pd/x.mp3", "from": "why1",  "start": "resume"} ]  resume = where it would be by now
     start = seconds into the track, or "auto" (where the track gets going). gain = level trim for one entry.
     Each change is covered by a quarter second of dial static (set "tune": false to switch it off).
     A single {"file": ...} still works: one track for the whole ad.
  "voice_fx": {"radio": 0.7}    0 = clean studio voice, 1 = a 1930s wireless set (narrow band, valve grit, crackle)

Foley is synthesised here. Music is never synthesised: every bed is a real recording (see ads/music/CREDITS.md).
The voice sits about 16 dB over the music while it speaks, and foley and music dip further on the first word of every
line; the master lands near -14 LUFS.
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly

SR = 44100
R = np.random.default_rng(5)


def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, hi): return sosfilt(butter(2, hi, 'lowpass', fs=SR, output='sos'), x)
def env(n, a=.003, d=.08): t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)


def foley(kind):
    """Paper sounds: a slap for a piece landing, a pat, a thud, a slide, a whoosh for a page, a tick, a typewriter key, a pen scratch."""
    if kind == 'slap': n = int(.11 * SR); return bp(R.standard_normal(n), 500, 4200) * env(n, .001, .022) * .55 + np.sin(2 * np.pi * 140 * np.arange(n) / SR) * env(n, .001, .03) * .35
    if kind == 'pat': n = int(.08 * SR); return bp(R.standard_normal(n), 300, 2400) * env(n, .002, .018) * .32
    if kind == 'thud': n = int(.22 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (95 - 60 * t) * t) * env(n, .002, .06) * .7 + bp(R.standard_normal(n), 200, 1500) * env(n, .001, .02) * .25
    if kind == 'tick': n = int(.04 * SR); return bp(R.standard_normal(n), 1800, 6000) * env(n, .0005, .008) * .28
    if kind == 'key': n = int(.045 * SR); return bp(R.standard_normal(n), 1500, 5200) * env(n, .0005, .006) * .2 + np.sin(2 * np.pi * 320 * np.arange(n) / SR) * env(n, .0005, .01) * .08
    if kind == 'scratch': n = int(.2 * SR); t = np.arange(n) / SR; return bp(R.standard_normal(n), 1200, 5000) * np.sin(np.pi * t / .2) ** .6 * (.6 + .4 * np.sin(2 * np.pi * 38 * t)) * .22
    if kind == 'tune':                                                                                         # a wireless dial swept past a station: static and a falling whistle
        n = int(.24 * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(2600 * np.exp(-t * 9) + 500) / SR
        return (bp(R.standard_normal(n), 700, 5000) * .15 + np.sin(ph) * .035) * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** .7
    n = int((.34 if kind == 'whoosh' else .2) * SR); t = np.arange(n) / SR                                   # slide / whoosh
    return bp(R.standard_normal(n), 250, 2600 if kind == 'whoosh' else 1800) * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** 1.5 * (.3 if kind == 'whoosh' else .16)


def radio(x, amount=.85, seed=11):
    """The voice as it leaves an old wireless set: no bass, no top, a horn-speaker honk around 1.7 kHz, valve grit,
    and the slow breathing of an AM signal. Every word stays intelligible (the band is a telephone's)."""
    if amount <= 0: return x
    t = np.arange(len(x)) / SR; r = np.random.default_rng(seed)
    y = sosfilt(butter(3, [300, 4200], 'bandpass', fs=SR, output='sos'), x) + .45 * bp(x, 1300, 2300)
    y = np.tanh(y * 4.0) / 4.0 * 1.3                                                                    # valve grit on the loud syllables
    y *= 1 + .05 * np.sin(2 * np.pi * .43 * t + r.uniform(0, 6)) + .025 * np.sin(2 * np.pi * 3.1 * t)    # the signal breathes
    y = y / (np.sqrt(np.mean(y[np.abs(y) > .01] ** 2)) + 1e-9) * np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))
    return x * (1 - amount) + y * amount


def air(n, amount=.85, seed=12):
    """What the set adds when nobody is talking: hiss, the odd crackle, a trace of mains hum."""
    r = np.random.default_rng(seed); t = np.arange(n) / SR
    hiss = bp(r.standard_normal(n), 900, 5200) * .0035
    pops = np.zeros(n); k = r.integers(0, n, int(n / SR * 6)); pops[k] = r.uniform(-1, 1, len(k)) * r.uniform(.2, 1, len(k)) ** 3
    crackle = bp(pops, 1200, 6500) * .09
    return (hiss + crackle + .0018 * np.sin(2 * np.pi * 100 * t)) * amount


def track(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def auto_start(x):
    """Skip a quiet intro: begin where the track reaches its working level."""
    mono = x[:SR * 90].mean(1); hop = SR // 10; k = SR // 2; c = np.cumsum(np.concatenate([[0.0], mono ** 2]))       # half-second loudness, ten readings a second
    i = np.arange(0, len(mono), hop); r = np.sqrt((c[np.clip(i + k // 2, 0, len(mono))] - c[np.clip(i - k // 2, 0, len(mono))]) / k)
    return max(0.0, np.argmax(r > .5 * np.median(r)) * hop / SR - .25)


def beds(entries, dur, marks, line_t):
    """The music for the whole ad: one real recording per entry, each from its cue to the next one's, all brought to the
    same level, with short crossfades. Returns (stereo array, [(time, file, offset)], [switch times])."""
    n = int((dur + 1) * SR); out = np.zeros((n, 2)); t = np.arange(n) / SR; cache = {}; log = []
    when = lambda e: float(line_t[e['from']]) if e.get('from') in line_t else float(marks[e['from']]) if e.get('from') in marks else float(e.get('from', 0) or 0)
    seq = sorted(entries, key=when); last = {}
    for i, e in enumerate(seq):
        t0 = 0.0 if i == 0 else when(e); t1 = when(seq[i + 1]) if i + 1 < len(seq) else dur + 1
        if e['file'] not in cache: cache[e['file']] = track(e['file'])
        x = cache[e['file']]; st = e.get('start', 'auto')
        if st == 'resume' and e['file'] in last: st = last[e['file']][1] + (t0 - last[e['file']][0])   # as if it had never stopped
        st = auto_start(x) if st in ('auto', 'resume') else float(st)
        last[e['file']] = (t0, st); m = int((t1 - t0 + .4) * SR); i0 = int(st * SR)
        seg = x[i0:i0 + m]; seg = np.concatenate([seg, np.zeros((m - len(seg), 2))]) if len(seg) < m else seg
        seg = seg / (np.sqrt(np.mean(seg ** 2)) + 1e-9) * .1 * float(e.get('gain', 1.0))                # every stretch lands at -20 dBFS before its trim
        if e.get('tone') == 'wall': seg = np.stack([lp(seg[:, 0], 700), lp(seg[:, 1], 700)], 1) * 1.1   # the villain hears it through a wall
        a = int(t0 * SR); seg = seg[:n - a]; k = np.arange(len(seg)) / SR
        w = np.clip(k / .12, 0, 1) if i else np.ones(len(seg)); w = w * np.clip((t1 - t0 + .12 - k) / .12, 0, 1)
        out[a:a + len(seg)] += seg * w[:, None]; log.append((round(t0, 2), e['file'], round(st, 2)))
    out *= (1 + .18 * np.clip((t - marks.get('bright', 1e9)) / .5, 0, 1))[:, None]
    return out, log, [x[0] for x in log[1:]]


def arg(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


def main():
    pos = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and not sys.argv[i - 1].startswith('--')]
    ad = pos[0]; name = pos[1] if len(pos) > 1 else os.path.basename(os.path.abspath(ad)); out = os.path.join(ad, 'out')
    cfg = json.load(open(os.path.join(ad, 'vo', 'words.json'))); ev = json.load(open(os.path.join(out, 'events.json'))); meta = json.load(open(os.path.join(out, 'marks.json')))
    script = json.load(open(os.path.join(ad, 'script.json'))); mus = script.get('music') or []
    mus = [mus] if isinstance(mus, dict) else list(mus)
    if arg('--music'): mus = [{'file': arg('--music'), 'start': arg('--start', 'auto'), 'gain': float(arg('--gain', 1.0))}]
    amount = 0.0 if '--dry' in sys.argv else float((script.get('voice_fx') or {}).get('radio', 0.0))
    dur = meta['duration']; n = int(dur * SR); lead = meta['lead']; line_t = {L['id']: L['t0'] + lead for L in cfg['lines']}
    vo, sr = sf.read(os.path.join(ad, 'vo', 'vo.wav')); vo = vo if vo.ndim == 1 else vo.mean(1); vo = resample_poly(vo, SR, sr) if sr != SR else vo
    vo = vo / (np.sqrt(np.mean(vo[np.abs(vo) > .01] ** 2)) + 1e-9) * .12; vo = np.tanh(vo * 2.2) / 2.2 * 1.25                      # level, then a soft knee so peaks do not poke out
    vo = radio(vo, amount)
    voice = np.zeros(n + SR); i = int(lead * SR); voice[i:i + len(vo)] = vo[:len(voice) - i]
    if amount: voice += air(n + SR, amount)
    music = None; switches = []
    if mus and '--no-music' not in sys.argv:
        music, log, switches = beds(mus, dur, meta, line_t)
        for t0, f, st in log: print(f'music {t0:6.2f}s  {f}  (from {st}s)')
    else: print('no music set: voice and foley only')
    if script.get('tune', True): ev = list(ev) + [(t - .3, 'tune') for t in switches]                                 # over before the next line starts
    fx = np.zeros(n + SR)
    for t, kind in ev:
        if not 0 <= t < dur: continue
        x = foley(kind); i = int(t * SR); fx[i:i + len(x)] += x[:len(fx) - i] * R.uniform(.8, 1.0)
    if '--no-foley' in sys.argv: fx *= 0
    opening = np.zeros(n + SR)                                                                                        # the first word of a line is small (a, in, then) and lands on a page turn:
    for t0 in line_t.values(): opening[int(max(0, t0 - .1) * SR):int((t0 + .34) * SR)] = 1                           # everything else steps back for a third of a second so it is heard
    opening = np.clip(lp(opening, 9), 0, 1); fx *= 1 - .72 * opening
    centre = voice + fx * .36; mix = np.stack([centre, centre], 1)
    if music is not None:
        talking = np.zeros(n + SR)
        for w in cfg['words']: talking[int((w['t0'] + lead - .1) * SR):int((w['t1'] + lead + .2) * SR)] = 1
        duck = (1 - .55 * np.clip(lp(talking, 3), 0, 1)) * (1 - .45 * opening)                                                    # the music steps back while the voice speaks
        fade = np.clip((dur - np.arange(n + SR) / SR) / 1.4, 0, 1) * np.clip(np.arange(n + SR) / SR / .15, 0, 1)
        mix = mix + music[:n + SR] * (duck * fade * .42)[:len(music), None]
    mix = np.nan_to_num(mix[:n]); mix = np.tanh(mix * 1.6) / 1.6
    wav = os.path.join(out, 'mix.wav'); sf.write(wav, mix, SR)
    final = os.path.join(out, f'{name}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(out, 'picture.mp4'), '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', final], check=True)
    print('wrote', final)


if __name__ == '__main__':
    main()
