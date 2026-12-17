"""Voiceover: Kokoro (offline TTS) + faster-whisper word timestamps.

  python ads/engine/vo.py test   <ad_dir> [voices]   record the hook in the candidate voices (or the ones named), report pace + accuracy
  python ads/engine/vo.py full   <ad_dir> [voice]    record the whole script, write vo/vo.wav + vo/words.json
  python ads/engine/vo.py align  <ad_dir> <wav>      word-time a human take (Ryan's own recording) instead of TTS

<ad_dir>/script.json = {"voice": "bm_lewis*0.6+am_santa*0.4", "pitch": -1.5, "speed": 1.2, "gap": 0.16, "lines": [{"id","say","show"}]}
  voice = one Kokoro voice or a blend; pitch = semitones (negative = deeper, older)
  say  = what the voice reads (numbers spelled out)
  show = the same line as it is written on screen and counted for the word total
Models live in $AD_MODELS (default ~/.cache/ad-models); run ads/setup.sh once per session.
"""
import json, os, re, sys
import numpy as np, soundfile as sf

MODELS = os.environ.get('AD_MODELS', os.path.expanduser('~/.cache/ad-models'))
SR = 24000
CANDIDATES = ['bm_george', 'bm_lewis', 'bm_daniel', 'bm_fable']


def kokoro():
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(MODELS, 'kokoro-v1.0.onnx'), os.path.join(MODELS, 'voices-v1.0.bin'))


def style(k, spec):
    """A voice, or a blend of voices: "bm_lewis" or "bm_lewis*0.6+am_santa*0.4" (the weights are normalised)."""
    parts = [(x.split('*')[0].strip(), float(x.split('*')[1]) if '*' in x else 1.0) for x in spec.split('+')]
    if len(parts) == 1: return parts[0][0]
    tot = sum(w for _, w in parts); return sum(k.get_voice_style(n) * (w / tot) for n, w in parts).astype(np.float32)


def say(k, text, voice, speed, pitch=0.0):
    """One line of speech. pitch (semitones, negative = deeper and older) is done the way a slowed record does it:
    speak faster by the same ratio, then stretch the result back, so the pace stays where `speed` puts it."""
    f = 2 ** (-pitch / 12); a, _ = k.create(text, voice=style(k, voice), speed=speed * f, lang='en-gb'); a = trim(a).astype(np.float32)
    if abs(f - 1) > 1e-3:
        from scipy.signal import resample_poly; from fractions import Fraction
        fr = Fraction(f).limit_denominator(200); a = resample_poly(a, fr.numerator, fr.denominator).astype(np.float32)
    return a


def trim(a, lead=.02, tail=.06):
    nz = np.where(np.abs(a) > np.abs(a).max() * .02)[0]
    return a[max(0, nz[0] - int(lead * SR)): nz[-1] + int(tail * SR)] if len(nz) else a


_ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
_TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()


def spell(n, year=False):
    """290 -> 'two hundred ninety'; 1932 as a year -> 'nineteen thirty two' (no 'and': norm() drops it on both sides)."""
    if year and 1100 <= n <= 2099 and n % 100: return spell(n // 100) + ' ' + spell(n % 100)
    if n < 20: return _ONES[n]
    if n < 100: return _TENS[n // 10] + (' ' + _ONES[n % 10] if n % 10 else '')
    if n < 1000: return _ONES[n // 100] + ' hundred' + (' ' + spell(n % 100) if n % 100 else '')
    return spell(n // 1000) + ' thousand' + (' ' + spell(n % 1000) if n % 1000 else '')


def norm(s, alias=None):
    """Lower-case words with digits spelled out (1932 as a year, 290 as a number), so '1932' and 'nineteen thirty-two' compare equal."""
    s = s.lower()
    for k, v in (alias or {}).items(): s = s.replace(k.lower(), v.lower())
    s = re.sub(r'\d+(?:,\d{3})*', lambda m: spell(int(m.group(0).replace(',', '')), year=',' not in m.group(0)), s)
    return [w for w in re.sub(r"[^a-z' ]", ' ', s.replace('-', ' ')).split() if w != 'and']


def display_words(cfg, heard):
    """The words as they are written on screen (1932, 290, Coca-Cola), each with the time the voice says it.
    The speech-to-text spells things its own way, so match the two as token streams and carry the times across."""
    import difflib
    shown = [w for L in cfg['lines'] for w in L['show'].split()]
    st = [(i, tok) for i, w in enumerate(shown) for tok in norm(w)]; ht = [(j, tok) for j, w in enumerate(heard) for tok in norm(w['w'])]
    span = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [t for _, t in st], [t for _, t in ht], autojunk=False).get_opcodes():
        if tag == 'delete' or j2 == j1: continue
        for k in range(i1, i2):
            j = j1 + (k - i1 if tag == 'equal' else int((k - i1) * (j2 - j1) / max(1, i2 - i1))); h = heard[ht[min(j, j2 - 1)][0]]
            a, b = span.get(st[k][0], (h['t0'], h['t1'])); span[st[k][0]] = (min(a, h['t0']), max(b, h['t1']))
    out = []
    for i, w in enumerate(shown):
        if i in span: t0, t1 = span[i]
        else:   # a word the comparison skips ("and"): sits between its neighbours
            t0 = out[-1]['t1'] if out else 0.0; nxt = [span[k][0] for k in range(i + 1, len(shown)) if k in span]; t1 = nxt[0] if nxt else t0 + .2
        out.append(dict(w=w, t0=round(t0, 3), t1=round(max(t1, t0 + .05), 3)))
    return out


def whisper_words(wav, model='small.en'):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device='cpu', compute_type='int8')
    segs, _ = m.transcribe(wav, word_timestamps=True, language='en', beam_size=5,
                           initial_prompt='Stradvert. Meta. Pepsi. Coca-Cola. Houston.')
    return [dict(w=w.word.strip(), t0=round(w.start, 3), t1=round(w.end, 3)) for s in segs for w in s.words]


def main():
    mode, ad = sys.argv[1], sys.argv[2]
    cfg = json.load(open(os.path.join(ad, 'script.json')))
    vo = os.path.join(ad, 'vo'); os.makedirs(vo, exist_ok=True)
    if mode == 'test':
        k = kokoro(); hook = cfg['lines'][0]
        for v in (sys.argv[3:] or CANDIDATES):
            a = say(k, hook['say'], v, cfg.get('speed', 1.0), cfg.get('pitch', 0.0))
            p = os.path.join(vo, 'test_' + re.sub(r'[^a-z0-9_]+', '-', v) + '.wav'); sf.write(p, a, SR)
            heard = ' '.join(w['w'] for w in whisper_words(p, 'base.en'))
            print(f"{v}: {len(a)/SR:.2f}s  {len(norm(hook['say']))/(len(a)/SR):.2f} w/s  heard: {heard}")
        return
    if mode == 'full':
        k = kokoro(); voice = sys.argv[3] if len(sys.argv) > 3 else cfg.get('voice', 'bm_george')
        gap = np.zeros(int(cfg.get('gap', .16) * SR), np.float32); parts = []; starts = []; t = 0.0
        for L in cfg['lines']:
            a = say(k, L['say'], voice, L.get('speed', cfg.get('speed', 1.0)), cfg.get('pitch', 0.0))
            starts.append(dict(id=L['id'], t0=round(t, 3), t1=round(t + len(a) / SR, 3)))
            parts += [a, gap]; t += (len(a) + len(gap)) / SR
        full = np.concatenate(parts[:-1]); wav = os.path.join(vo, 'vo.wav'); sf.write(wav, full, SR)
    else:
        wav = sys.argv[3]; starts = []
        full, sr = sf.read(wav); full = full if full.ndim == 1 else full.mean(1)
        assert sr > 0
    words = whisper_words(wav)
    al = cfg.get('heard_as', {})   # how the speech-to-text spells a brand name, e.g. {"str advert": "stradvert"}
    said = norm(' '.join(L['say'] for L in cfg['lines']))
    heard = norm(' '.join(x['w'] for x in words).replace(' -', '-'), al)
    if not starts:   # a human take: find each line's start and end from its words
        dw = display_words(cfg, words); k = 0
        for L in cfg['lines']:
            n = len(L['show'].split()); starts.append(dict(id=L['id'], t0=dw[k]['t0'], t1=dw[k + n - 1]['t1'])); k += n
    json.dump(dict(duration=round(len(full) / (SR if mode == 'full' else sr), 3), lines=starts, words=display_words(cfg, words), heard=words),
              open(os.path.join(vo, 'words.json'), 'w'), indent=1)
    shown = sum(len(L['show'].split()) for L in cfg['lines'])
    print(f"duration {len(full)/(SR if mode=='full' else sr):.2f}s · {shown} words on the page · {shown/(len(full)/(SR if mode=='full' else sr)):.2f} w/s")
    print('transcript:', ' '.join(x['w'] for x in words))
    import difflib
    sm = difflib.SequenceMatcher(None, said, heard); bad = [(said[i1:i2], heard[j1:j2]) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal']
    print('word-for-word:', 'MATCH' if not bad else f'{len(bad)} difference(s): {bad}')


if __name__ == '__main__':
    main()
