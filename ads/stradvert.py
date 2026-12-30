"""What every Stradvert collage ad shares: how a build file opens a hook variant, the product page and the offer page.

Change the offer here and every angle and every hook variant picks it up on its next render.
The offer is the one on stradvert.org/apply, in its words: a written concept, free, within two working days of a
30 minute call, whether we work together or not. Prices never go on screen.

On screen (CLAUDE.md rules 2 and 3): the only link is stradvert.org, and every number on the card must be said in
the voice. A path such as /apply goes on the card only when Ryan approves it for that ad (pass url=), and the spend
qualifier only when the script says it (pass small_print=). Otherwise both go in the post caption.
"""
import os, sys
from PIL import Image
from ads.engine import collage as C, props as P
from ads.engine.render import Ad


def open_variant(here):
    """`python build.py <hook id> [stills|marks]` -> (the Ad for that hook's folder, hook id, T, B, asset loader).
    T(word) is the time the voice says a word anywhere in the ad. B(word) is the same but only looks in the body,
    after the hook, so a body cue lands on the same word whichever hook is in front of it."""
    hook = sys.argv[1] if len(sys.argv) > 1 and os.path.isdir(os.path.join(here, sys.argv[1], 'vo')) else None
    if not hook: sys.exit(f'usage: python {os.path.relpath(os.path.join(here, "build.py"))} <hook id> [stills|marks]   (run ads/engine/variants.py and vo.py first)')
    ad = Ad(os.path.join(here, hook)); T = ad.cue; body = ad.lines['hist1']['t0'] + ad.lead - .01
    B = lambda w, n=1, after=None, **k: T(w, n, after=body if after is None else after, **k)
    return ad, hook, T, B, lambda n: Image.open(os.path.join(here, 'assets', n))


def product(ad, A, t_page, t_name, t_films):
    """"That's what Stradvert films.": the logo, large, on its own dark page."""
    ad.page(t_page, 'coal', 'bottom')
    ad.add(C.clipping(A('logo_card.png'), 820, 28, border=0, color='coal'), 540, 640, t_name, 'slap', rot=-2, z=2, sfx='thud')
    ad.add(C.slip('street interview ads', 'typeb', 50, 'yellow', 'ink', seed=29), 540, 1020, t_films, 'pop', rot=2, z=3)


def offer(ad, A, T, B, url='stradvert.org', small_print=None):
    """"Apply below, and after a quick call we'll send you a free written concept within two working days."
    Returns the time the end card (small print + URL) lands. url: stradvert.org unless Ryan approves a path.
    small_print: e.g. a spend qualifier, only when the voice says it (rule 3); None leaves it off."""
    o = T('offer'); O = lambda w, n=1: B(w, n, after=o - .01)
    ad.page(o + .04, 'paper', 'left')
    ad.add(C.clipping(A('logo_card.png'), 340, 41, border=0, color='coal'), 540, 320, o + .1, 'drop', rot=-2, z=1, sfx=None)
    ad.add(P.arrow(130), 965, 1150, O('below'), 'drop', z=4)
    ad.type('after a quick call', 540, 492, O('quick'), size=38, rot=1, cps=50)
    ad.word('FREE', 540, 672, O('free'), size=180, seed=3, rot=-2)
    ad.add(C.slip('written concept', 'serif', 78, 'card', 'ink', seed=42), 540, 845, O('written'), 'slap', rot=2, z=5)
    ad.add(C.stamp('2 WORKING DAYS', 'ochre', 82, 43), 540, 985, O('two'), 'slap', rot=-5, z=6)
    ad.type('whether we work together or not', 480, 1122, O('days') - .1, size=36, rot=-1, cps=60)
    end = T('offer', end=True) + .3
    if small_print:
        ad.add(C.slip(small_print, 'typeb', 30, 'ink', 'card', seed=44, align='center'), 540, 1296, end, 'pop', rot=1, z=6)
    ad.add(C.slip(url, 'poster', 84, 'yellow', 'ink', pad=(40, 22), seed=45), 540, 1452, end + .15, 'slap', rot=-2, z=8, sfx='thud')
    return end


def finish(ad, here, hook, scenes, **marks):
    """Captions, marks for the sound, then stills or the render, depending on the command line."""
    ad.captions(); out = os.path.join(here, hook, 'out'); os.makedirs(out, exist_ok=True)
    ad.save_marks(scenes=scenes, **marks); mode = sys.argv[2:3]
    if mode == ['marks']: return
    if mode == ['stills']:
        for k, t in scenes.items(): ad.still(t, os.path.join(out, f'still_{k}.jpg'), 1.0 if len(sys.argv) > 3 else .5); print(k, round(t, 2))
    else: print('rendering', hook, round(ad.dur, 2), 's', flush=True); ad.render(os.path.join(out, 'picture.mp4'))
