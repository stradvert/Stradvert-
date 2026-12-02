# mk_snd.py : run in the project folder. Writes snd.py for the vlog cut there, from ../snd_meme.py. A piece can set its own music level ('mg'), the new cuts have sounds, and the music ducks under every voice.
import os
B = os.getcwd()                                                   # the project folder
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # video/long_form_assembly


def patch(t, old, new, name=''):
    assert t.count(old) == 1, (name or old[:60], t.count(old))
    return t.replace(old, new)


t = open(R + '/snd_meme.py').read()
t = patch(t, "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'counter_reel'))",
          f"sys.path.insert(0, '{R}')\nsys.path.insert(0, '{R}/../counter_reel')", 'paths')
t = patch(t, "        if p['kind'] == 'sync' and p['src'] == 'C':\n            g = 0.0\n        level[a:b] = g",
          "        if p['kind'] == 'sync' and p['src'] == 'C':\n            g = 0.0\n        mg_ = (p.get('opts') or {}).get('mg', p.get('mg'))\n"
          "        if mg_ is not None:                                  # a piece, or a stretch, can set its own music level\n            g = mg_\n        level[a:b] = g", 'mg')
t = patch(t, "    if k == 'ask_no':\n        return ring.no_blip(), 0.7", '''    if k == 'cut':                                           # air on a hard cut
        return sy.whoosh(0.2, 0.7, 500, 5200), 0.55
    if k == 'stinger':                                       # a place title lands: a low hit under a short rush of air
        y = boom() * 0.8
        w_ = sy.whoosh(0.3, 0.8, 400, 4500)
        y[:len(w_)] += w_
        return y, 0.55
    if k == 'hit':
        return boom(), 0.7
    if k == 'ask_no':                                        # a soft low knock: clean, no tune
        n_ = int(0.22 * sr)
        t_ = np.arange(n_) / sr
        x_ = np.sin(2 * np.pi * np.cumsum(70 + 150 * np.exp(-t_ * 9)) / sr) * np.exp(-t_ * 16)
        c_ = sy.bq(rng.standard_normal(int(0.03 * sr)), 'bp', 2200, 2, 6000) * np.exp(-np.arange(int(0.03 * sr)) / sr * 160) * 0.5
        x_[:len(c_)] += c_
        return x_ * 0.55, 1.0
    if k == 'ask_yes':                                       # a small glass note
        n_ = int(0.5 * sr)
        t_ = np.arange(n_) / sr
        x_ = (np.sin(2 * np.pi * 1318.5 * t_) + 0.6 * np.sin(2 * np.pi * 1975.5 * t_) + 0.3 * np.sin(2 * np.pi * 2637.0 * t_)) * np.exp(-t_ * 11) * np.clip(t_ / 0.004, 0, 1)
        return x_ * 0.15, 1.0
    if k == 'ask_no_old':
        return ring.no_blip(), 0.7''', 'new cues')
t = patch(t, "alimiter=limit=0.89:level=false:attack=3:release=60,aresample=48000", "aresample=96000,alimiter=limit=0.75:level=false:attack=3:release=60,aresample=48000", 'true peak')     # limit on an oversampled copy: a bright track went over 0 dB between samples
t = patch(t, """    k = int(0.25 * sr)
    c = np.cumsum(np.pad(level, (k // 2 + 1, k // 2), mode='edge'))          # moving average by running sum (a plain convolve takes hours here)
    level = ((c[k:] - c[:-k]) / k)[:n]
""", """    level_raw = level.copy()
""", 'level kept raw')
t = patch(t, "    mus *= level[:, None]\n", """    # speech first: in every spoken piece the music sits DUCK dB under the voice, measured in the band a phone plays (300 to 3400 Hz).
    # One level for each exchange (no pumping between words): the middle window DUCK dB clear, the quiet quarter DUCK - 5.
    DUCK = getattr(music_plan, 'DUCK', 0)
    if DUCK:
        import scipy.signal as ss_
        sos_ = ss_.butter(4, [300, 3400], 'bp', fs=sr, output='sos')
        spb, mub = ss_.sosfilt(sos_, sp.mean(axis=1)), ss_.sosfilt(sos_, mus.mean(axis=1))
        w_ = int(0.3 * sr)
        rms_ = lambda x_: float(np.sqrt((x_ ** 2).mean()) + 1e-9)
        groups = {}
        for p in P:
            if p['kind'] in ('sync', 'voice') or (p['kind'] == 'vo' and (p.get('snd') or p.get('va'))):
                groups.setdefault(p.get('base') or p.get('vo') or p['id'], []).append(p)
        for key_, ps in groups.items():
            r_ = []
            for p in ps:
                a, b = p['at'] * 1600, min(n, (p['at'] + p['n']) * 1600)
                for i in range(a, b - w_ + 1, w_ // 2):
                    s_ = rms_(spb[i:i + w_])
                    if s_ > 10 ** (-45 / 20):
                        r_.append(s_ / max(rms_(mub[i:i + w_]), 1e-6))
            if len(r_) < 2:
                continue
            dk_ = min([q_['duck'] for q_ in ps if q_.get('duck') is not None] or [DUCK])      # a stretch can ask for less (a trailer: st(duck=0), then mg sets the level)
            g_ = min(float(np.median(r_)) / 10 ** (dk_ / 20), float(np.quantile(r_, 0.25)) / 10 ** ((dk_ - 5) / 20))
            for p in ps:
                a, b = p['at'] * 1600, min(n, (p['at'] + p['n']) * 1600)
                g0 = float(level_raw[a]) if a < n else 0.0
                level_raw[a:b] = max(0.22 * g0, min(g0, g_))
            if g_ < float(level_raw[ps[0]['at'] * 1600]) * 1.001 and os.environ.get('DUCK_LOG'):
                print(f"  duck {key_:8s} to {max(0.22 * g0, min(g0, g_)):.3f} (was {g0:.2f})")
    k = int(getattr(music_plan, 'RAMP', 0.25) * sr)
    c = np.cumsum(np.pad(level_raw, (k // 2 + 1, k // 2), mode='edge'))      # moving average by running sum (a plain convolve takes hours here)
    level = ((c[k:] - c[:-k]) / k)[:n]
    mus *= level[:, None]
""", 'duck')
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moves                                                      # the sounds of the moving graphics (a pop for each message)
t = moves.snd(t, patch)
open(B + '/snd.py', 'w').write(t)
print('snd.py', len(t.split('\n')), 'lines')
