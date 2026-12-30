"""Voiceover: a narrator that reads whole sentences (voice.py), checked word for word and timed by faster-whisper.

  python ads/engine/vo.py full   <ad_dir>            record the whole script, write vo/vo.wav + vo/words.json
  python ads/engine/vo.py align  <ad_dir> <wav>      word-time a human take (Ryan's own recording) instead
  python ads/engine/vo.py ref    <out.wav> [voice] [pitch]   make a new synthetic reference voice for the narrator
  python ads/engine/vo.py test   <ad_dir> [voices]   (Kokoro engine only) the hook in several voices, with pace + accuracy

<ad_dir>/script.json = {"engine": "chatterbox", "ref": "ads/voice/storyteller.wav", "tempo": 1.04, "gap": 0.28,
                        "lines": [{"id", "say", "show"}]}
  say   = what the voice reads: one or two full sentences a line, written the way a person would say them out loud,
          numbers spelled out. Each line is read in one breath, so the sentences inside it run on naturally.
  show  = the same line as it is written on screen and counted for the word total
  ref   = the voice the narrator takes its tone from (a short clip; ours is synthetic, nobody's real voice)
  tempo = pace trim after the read (1.0 = as spoken; keep under 1.08), gap = the breath between lines in seconds
  Every line is listened back to by a speech-to-text model. A take that drops or changes a word is thrown away and
  read again (up to "tries" times); the takes that pass are kept in <ad_dir>/vo/takes (or "takes": "../takes" to share
  them between hook variants), so a line that has not changed is never re-read.
  "engine": "kokoro" is the old line-by-line reader: "voice" (one voice or a blend), "pitch", "speed".
Models live in $AD_MODELS (default ~/.cache/ad-models); run ads/setup.sh once per session.
"""
import hashlib, json, os, re, subprocess, sys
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
    """340 -> 'three hundred forty'; 1932 as a year -> 'nineteen thirty two' (no 'and': norm() drops it on both sides)."""
    if year and 1100 <= n <= 2099 and n % 100: return spell(n // 100) + (' oh ' if n % 100 < 10 else ' ') + spell(n % 100)   # 1907 is said 'nineteen oh seven'
    if n < 20: return _ONES[n]
    if n < 100: return _TENS[n // 10] + (' ' + _ONES[n % 10] if n % 10 else '')
    if n < 1000: return _ONES[n // 100] + ' hundred' + (' ' + spell(n % 100) if n % 100 else '')
    return spell(n // 1000) + ' thousand' + (' ' + spell(n % 1000) if n % 1000 else '')


def norm(s, alias=None):
    """Lower-case words with digits spelled out (1932 as a year, 340 as a number), so '1932' and 'nineteen thirty-two' compare equal."""
    s = s.lower()
    for k, v in (alias or {}).items(): s = s.replace(k.lower(), v.lower())
    s = re.sub(r'€\s?(\d[\d,]*)(?:\.\d+)?', r'\1 euros', s)                                                      # €500 is said "500 euros"
    s = re.sub(r'£\s?(\d[\d,]*)(?:\.\d+)?', r'\1 pounds', s)                                                     # the speech-to-text writes "nine pounds" as £9
    s = re.sub(r'\d+(?:,\d{3})*', lambda m: spell(int(m.group(0).replace(',', '')), year=',' not in m.group(0)), s)
    return [w for w in re.sub(r"[^a-z' ]", ' ', s.replace('-', ' ')).split() if w != 'and']


def display_words(cfg, heard):
    """The words as they are written on screen (1932, 340, Coca-Cola), each with the time the voice says it.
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


_W = {}


def whisper_words(wav, model='small.en'):
    """What a listener hears, word by word with times. `wav` is a path or a 16 kHz float array."""
    if model not in _W:
        from faster_whisper import WhisperModel
        _W[model] = WhisperModel(model, device='cpu', compute_type='int8')
    segs, _ = _W[model].transcribe(wav, word_timestamps=True, language='en', beam_size=5,
                                   initial_prompt='Stradvert. Meta. Pepsi. Coca-Cola. Houston. Jackie Kennedy. Black Friday.')
    return [dict(w=w.word.strip(), t0=round(w.start, 3), t1=round(w.end, 3)) for s in segs for w in s.words]


def joined(words):
    """The heard words as one string, with the splits the speech-to-text makes inside figures and compounds closed up:
    "99 -year -old" -> "99-year-old", "250 ,000" -> "250,000"."""
    return re.sub(r'(\d) ,(\d)', r'\1,\2', ' '.join(w['w'] for w in words).replace(' -', '-'))


def misses(text, audio, alias=None):
    """Words the take got wrong: [] when a listener hears exactly the line that was written."""
    import difflib
    from scipy.signal import resample_poly
    heard = norm(joined(whisper_words(resample_poly(audio, 2, 3).astype(np.float32))), alias)
    want = norm(text, alias)
    return [(want[i1:i2], heard[j1:j2]) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, want, heard, autojunk=False).get_opcodes() if tag != 'equal']


def words_by_line(reads, starts, pad=0.0):
    """Word times for the whole voiceover, heard one line at a time. A speech-to-text model listening to fifty seconds
    in one go can lose its place where its 30 second windows meet and invent words; a single line never has that problem."""
    from scipy.signal import resample_poly
    out = []
    for a, l in zip(reads, starts):
        out += [dict(w=w['w'], t0=round(w['t0'] + l['t0'] - pad, 3), t1=round(w['t1'] + l['t0'] - pad, 3)) for w in whisper_words(resample_poly(a, 2, 3).astype(np.float32))]
    return out


def level(a, rms=.085):
    """Every take at the same loudness, so lines read on different tries sit together."""
    live = a[np.abs(a) > .01]; a = a / (np.sqrt(np.mean(live ** 2)) + 1e-9) * rms if len(live) else a
    return np.clip(a, -.98, .98).astype(np.float32)


def narrate(cfg, ad):
    """The chatterbox engine: each line read whole, verified, and kept. Returns [audio per line]."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from voice import Narrator
    ref = cfg['ref'] if os.path.exists(cfg['ref']) else os.path.join(ad, cfg['ref'])
    takes = os.path.normpath(os.path.join(ad, cfg.get('takes', 'vo/takes'))); os.makedirs(takes, exist_ok=True)
    sig = hashlib.sha1(open(ref, 'rb').read()).hexdigest()[:8]; al = cfg.get('heard_as', {}); N = None; out = []
    for L in cfg['lines']:
        p = os.path.join(takes, f"{sig}_{hashlib.sha1(L['say'].encode()).hexdigest()[:12]}.wav")
        if os.path.exists(p): a, _ = sf.read(p, dtype='float32'); print(f"  {L['id']}: kept take ({len(a)/SR:.1f}s)", flush=True); out.append(a); continue
        N = N or Narrator(ref); best = None
        for k in range(int(cfg.get('tries', 6))):                                                       # first the model's likeliest reading, then fresh takes
            a = level(trim(N.say(L['say'], temperature=0.0 if k == 0 else float(cfg.get('temperature', .7)), seed=k), .04, .1))
            bad = misses(L['say'], a, al)
            print(f"  {L['id']}: take {k + 1}, {len(a)/SR:.1f}s, {'clean' if not bad else bad}", flush=True)
            if best is None or len(bad) < len(best[1]): best = (a, bad)
            if not bad: break
        if not best[1]: sf.write(p, best[0], SR)                                                         # only a clean take is kept
        out.append(best[0])
    return out


def atempo(a, k):
    """Change pace without changing pitch (ffmpeg's atempo)."""
    if abs(k - 1) < 1e-3: return a
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k}', '-f', 'f32le', '-'], input=a.astype(np.float32).tobytes(), check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


REF_TEXT = ("Good evening. This is a story about ordinary people, and what happens when you stop them in the street and ask a simple "
            "question. Some of them laugh, some of them think about it for a while, and one or two tell you something you never expected to hear.")


def main():
    mode, ad = sys.argv[1], sys.argv[2]
    if mode == 'ref':   # a synthetic reference voice: Kokoro speaks fifteen seconds, deeper than it comes, for the narrator to take its tone from
        a = say(kokoro(), REF_TEXT, sys.argv[3] if len(sys.argv) > 3 else 'bm_george*0.6+bm_lewis*0.4', 1.0, float(sys.argv[4]) if len(sys.argv) > 4 else -1.5)
        os.makedirs(os.path.dirname(os.path.abspath(ad)), exist_ok=True); sf.write(ad, a, SR); print('wrote', ad, f'{len(a)/SR:.1f}s'); return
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
        if cfg.get('engine', 'kokoro') == 'chatterbox': reads = [atempo(a, float(cfg.get('tempo', 1.0))) for a in narrate(cfg, ad)]
        else:
            k = kokoro(); voice = sys.argv[3] if len(sys.argv) > 3 else cfg.get('voice', 'bm_george')
            reads = [say(k, L['say'], voice, L.get('speed', cfg.get('speed', 1.0)), cfg.get('pitch', 0.0)) for L in cfg['lines']]
        parts = []; starts = []; t = 0.0
        for L, a in zip(cfg['lines'], reads):
            gap = np.zeros(int(L.get('gap', cfg.get('gap', .16)) * SR), np.float32)                     # the breath after this line
            starts.append(dict(id=L['id'], t0=round(t, 3), t1=round(t + len(a) / SR, 3)))
            parts += [a, gap]; t += (len(a) + len(gap)) / SR
        full = np.concatenate(parts[:-1]); wav = os.path.join(vo, 'vo.wav'); sf.write(wav, full, SR)
    else:
        wav = sys.argv[3]; starts = []
        full, sr = sf.read(wav); full = full if full.ndim == 1 else full.mean(1)
        assert sr > 0
    words = words_by_line(reads, starts) if mode == 'full' else whisper_words(wav)
    al = cfg.get('heard_as', {})   # how the speech-to-text spells a brand name, e.g. {"str advert": "stradvert"}
    said = norm(' '.join(L['say'] for L in cfg['lines']), al)
    heard = norm(joined(words), al)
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
    for l in starts: print(f"  {l['id']:8s} {l['t0']:6.2f} to {l['t1']:6.2f}s")


if __name__ == '__main__':
    main()
