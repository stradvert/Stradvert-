"""Stradvert collage ads, angle 02: "the newspaper question". Street interviews in the press since 1921, why a stranger
answering a question never looks dated, then two 2025 street ads still on top in November and Black Friday 2026.
One body, three hooks (script.json "hooks": a, b, c).

    python ads/engine/variants.py ads/stradvert-vox-02        script.json -> a/ b/ c/, one ad folder per hook
    python ads/engine/vo.py full ads/stradvert-vox-02/a       the voice (the body is read once and shared by all three)
    python ads/stradvert-vox-02/build.py a stills             one frame at the busiest moment of each scene: look before rendering
    python ads/stradvert-vox-02/build.py a                    render a/out/picture.mp4, then mix.py adds the sound

History props are drawn in code: no archive photo, no likeness of a real person, generic mastheads. The real papers
and names are typed on slips. Everything about Stradvert is real: the dashboard crops are the two screenshots published
on stradvert.org/proof (Pulse of Potential, with the client's permission), in euros as the dashboard shows them.
Drop a real frame of the Sloth ad at assets/street_sloth.jpg and the hooks use it instead of the dashboard thumbnail.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from ads.engine import collage as C, props as P
from ads import stradvert as S

ad, HOOK, T, B, A = S.open_variant(HERE)
SLOTH = A('street_sloth.jpg') if os.path.exists(os.path.join(HERE, 'assets', 'street_sloth.jpg')) else A('thumb_sloth.jpg')


# ---- 1. the hook: three ways in --------------------------------------------------------------------------------------
def the_ad(t_ring):
    """The product, small, in every hook: the ad itself, ringed when the voice gets to it.
    Anything lettered beside it must end left of the ring (x 635)."""
    ad.add(C.polaroid(SLOTH, 300, 'the ad', 3), 840, 1080, 0.0, 'slap', rot=7, z=3, sfx=None)   # there from frame 0
    ad.add(P.ring(410, 480), 840, 1080, t_ring, 'pop', z=7, sfx='scratch')


def hook_a():   # "Why was an ad filmed in June 2025 still a brand's biggest ad on Black Friday 2026?"
    ad.add(C.sheet(760, 760, 'blue', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.camera(380), 320, 540, 0.0, 'slap', rot=-3)                                                               # first frame: colour, an object, the ad itself
    the_ad(T('Friday'))
    ad.add(P.calendar('JUNE', '2025'), 800, 400, T('June'), 'slap', rot=8, z=4)
    ad.type('17 months later', 310, 900, T('still'), face='serif', size=58, paper_='card', rot=-2, cps=40)
    ad.word('BIGGEST', 322, 1060, T('biggest'), size=98, seed=4, rot=3, per=.05)
    ad.add(C.slip('ad by spend', 'poster', 60, 'ink', 'card', seed=5), 330, 1205, T('ad', 2), 'left', rot=-2, z=6)
    ad.add(P.saletag('BLACK FRIDAY', 470), 770, 720, T('Black'), 'slap', rot=-5, z=5)
    ad.add(C.stamp('2026', 'ochre', 104, 1), 600, 1310, T('2026'), 'slap', rot=-6, z=6)
    return T('2026') + .25


def hook_b():   # "What does Jackie Kennedy's first job have in common with a brand's biggest ad last Black Friday?"
    ad.add(C.sheet(760, 760, 'red', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.presscam(400), 320, 540, 0.0, 'slap', rot=-4)                                                             # first frame: colour, an object, the ad itself
    the_ad(T('Friday'))
    ad.type("Jackie Kennedy's", 770, 300, T('Jackie'), face='serif', size=58, paper_='card', rot=3, cps=40)
    ad.add(C.stamp('FIRST JOB', 'ink', 104, 1), 790, 450, T('first'), 'slap', rot=-6, z=4)
    ad.add(P.bubble('?', size=90), 630, 610, T('common'), 'pop', z=6)
    ad.word('BIGGEST', 322, 1060, T('biggest'), size=98, seed=4, rot=3, per=.05)
    ad.add(C.slip('ad by spend', 'poster', 60, 'ink', 'card', seed=5), 330, 1205, T('ad'), 'left', rot=-2, z=6)
    ad.add(P.saletag('BLACK FRIDAY', 470), 780, 800, T('Black'), 'slap', rot=-5, z=5)
    return T('Friday') + .45


def hook_c():   # "Could a newspaper column from 1921 explain why a 17-month-old ad was a brand's biggest on Black Friday?"
    ad.add(C.sheet(760, 760, 'blue', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.newspaper(400), 320, 550, 0.0, 'slap', rot=-4)                                                            # first frame: colour, an object, the ad itself
    the_ad(T('Friday'))
    ad.add(C.stamp('1921', 'ochre', 150, 1), 790, 330, T('1921'), 'slap', rot=8, z=4)
    ad.add(P.bubble('?', size=90), 640, 590, T('explain'), 'pop', z=6)
    ad.type('17 months old', 310, 930, T('17'), face='serif', size=58, paper_='card', rot=-2, cps=40)
    ad.word('BIGGEST', 322, 1090, T('biggest'), size=98, seed=4, rot=3, per=.05)
    ad.add(C.slip('ad by spend', 'poster', 60, 'ink', 'card', seed=5), 330, 1235, T('biggest') + .4, 'left', rot=-2, z=6)
    ad.add(P.saletag('BLACK FRIDAY', 470), 780, 800, T('Black'), 'slap', rot=-5, z=5)
    return T('Friday') + .45


hook_t = dict(a=hook_a, b=hook_b, c=hook_c)[HOOK]()

# ---- 2. history 1: "Back in 1921, a New York newspaper began stopping strangers in the street to ask them one question,
#          and it ran for more than fifty years." ------------------------------------------------------------------------
ad.page(T('hist1') - .08, 'ochre', 'left')
rul, rx = P.ruler([1921, 1952, 2026])
ad.add(rul, 540, 300, T('hist1') + .1, 'right', z=1)
ad.add(P.marker(color='blue'), 540 + rx[1921], 232, B('1921'), 'drop', z=3)
ad.add(C.stamp('1921', 'card', 150, 6), 250, 520, B('1921'), 'slap', rot=-7, z=3)
ad.add(C.stamp('NEW YORK', 'card', 84, 7), 780, 500, B('New'), 'slap', rot=5, z=3)
ad.add(P.newspaper(400), 260, 880, B('newspaper'), 'slap', rot=-4, z=2)
ad.add(P.presscam(240), 590, 790, B('stopping'), 'drop', rot=5, z=3)
ad.add(P.walker('coal', 150, seed=9, flip=True), 810, 940, B('strangers'), 'right', z=2)
ad.add(P.walker('teal', 140, seed=10, flip=True), 950, 970, B('strangers') + .14, 'right', z=3)
ad.add(P.pavement(), 540, 1190, B('street'), 'down', z=-1)
ad.type('"The Inquiring Fotographer", Daily News', 540, 1305, B('ask'), size=38, rot=-1, z=6, cps=44)
ad.add(P.bubble('?', size=84, flip=True), 800, 670, B('question'), 'pop', z=5)
ad.word('50+ YEARS', 640, 1150, B('fifty'), size=104, seed=8, rot=-2, per=.05, z=7)

# ---- 3. history 2: "By 1952, a Washington paper had given the same job to a young reporter who'd become Jackie Kennedy."
H2 = lambda w, n=1: B(w, n, after=T('hist2') - .01)
ad.page(T('hist2') - .08, 'sky', 'right')
ad.add(rul, 540, 300, T('hist2') + .1, 'cut', z=1, sfx=None)
ad.add(P.marker(), 540 + rx[1952], 232, H2('1952'), 'drop', z=3)
ad.add(C.stamp('1952', 'blue', 150, 12), 810, 520, H2('1952'), 'slap', rot=7, z=3)
ad.type('Washington Times-Herald', 340, 500, H2('Washington'), face='serif', size=46, rot=-2, cps=44)
ad.add(P.newspaper(340, 51, 'THE CAPITAL PAPER', 'ONE QUESTION'), 230, 840, H2('paper'), 'slap', rot=-5, z=2)
ad.add(C.stamp('SAME JOB', 'red', 84, 13), 250, 1060, H2('same'), 'slap', rot=-7, z=5)
ad.add(P.reporter('coal', 330), 660, 860, H2('reporter'), 'right', z=3)
ad.add(P.presscam(230), 930, 940, H2('reporter') + .16, 'drop', rot=6, z=4)
ad.type('Jacqueline Bouvier, "Inquiring Camera Girl"', 600, 1168, H2('young'), size=34, rot=1, z=6, cps=60)
ad.word('JACKIE KENNEDY', 540, 1285, H2('Jackie'), size=74, seed=5, rot=-1, per=.04, z=7)

# ---- 4. bridge: "Ad styles have come and gone since, but a stranger answering a question never looks dated." ---------
BR = lambda w, n=1: B(w, n, after=T('bridge') - .01)
ad.page(T('bridge') - .06, 'red', 'left')
ad.add(C.slip('AD STYLES', 'poster', 110, 'card', 'ink', seed=19), 540, 330, BR('styles'), 'slap', rot=-2, z=1)
sdx, sdy = P.tv_screen(260)
for i, (x, label) in enumerate(((220, 'jingles'), (540, 'celebrities'), (860, 'influencers'))):
    t0 = BR('come') - .12 + i * .13; dy = (0, -24, 8)[i]
    if i == 0: ad.add(P.tv(260), x, 690 + dy, t0, 'slap', rot=-4, z=2); ad.add(P.note(92, color='ink'), x + sdx, 690 + dy + sdy, t0 + .05, 'pop', z=3, sfx=None)
    if i == 1: ad.add(P.star(230), x, 690 + dy, t0, 'slap', rot=6, z=2)
    if i == 2: ad.add(P.ringlight(200), x - 40, 660 + dy, t0, 'slap', z=2); ad.add(P.phone(170, seed=23), x + 50, 720 + dy, t0 + .05, 'pop', rot=7, z=3, sfx=None)
    ad.add(C.slip(label, 'typeb', 38, 'card', 'ink', seed=60 + i), x, 900 + dy, t0 + .1, 'pop', rot=(-3, 2, -2)[i], z=4, sfx=None)
    ad.add(P.cross(230), x, 700 + dy, BR('gone') + i * .1, 'slap', z=8, sfx='scratch' if i == 0 else 'tick')
ad.add(C.stamp('COME AND GONE', 'card', 88, 21), 540, 1130, BR('since') - .05, 'slap', rot=-4, z=6)

NOW = BR('but') - .1                                                                                                   # "... but a stranger answering a question never looks dated."
ad.page(NOW, 'mustard', 'right')
ad.add(C.sheet(880, 900, 'card', 21), 590, 760, NOW + .05, 'right', rot=3, z=-3, sfx=None)
ad.add(C.polaroid(A('street_koala.jpg'), 520, 'a Stradvert street ad', 22, crop=(0, 150, 480, 730)), 610, 770, BR('stranger'), 'slap', rot=3, z=2)
ad.add(P.bubble('!', 'teal', 110, seed=23, flip=True), 930, 420, BR('answering'), 'pop', z=5)
ad.add(P.bubble('?', size=110), 230, 480, BR('question'), 'pop', z=5)
ad.add(P.calendar('DATE', '?', w=210, seed=24), 190, 1120, BR('never'), 'drop', rot=-8, z=4)
ad.add(P.cross(210), 190, 1135, BR('looks'), 'slap', z=6, sfx='scratch')
ad.add(C.stamp('NEVER LOOKS DATED', 'ink', 76, 25), 640, 1275, BR('dated') - .06, 'slap', rot=-4, z=7)

# ---- 5. product + proof: "That's what Stradvert films. For one client, two street ads we filmed in 2025 were still
#          their top two by spend in November 2026, ..." ------------------------------------------------------------------
PR = lambda w, n=1: B(w, n, after=T('proof') - .01)
S.product(ad, A, T('proof') - .06, PR('Stradvert'), PR('films'))
PROOF = PR('For') - .1
ad.page(PROOF, 'card', 'right')
chart = A('pulse_nov_chart.jpg').crop((20, 0, 580, 510))                                                              # the first three bars as published: ours are the first two
ad.type("Pulse of Potential's ad dashboard, November 2026", 540, 250, PROOF + .12, size=32, rot=-1, z=3, cps=70)
ad.add(C.clipping(chart, 640, 32, border=8), 390, 740, PR('two'), 'left', rot=-1, z=2)
ad.add(C.slip('filmed\n2025', 'poster', 84, 'ink', 'card', seed=33, align='center'), 895, 530, PR('filmed'), 'slap', rot=5, z=5)
ad.add(P.ring(410, 520), 362, 800, PR('top'), 'pop', z=7, sfx='scratch')
ad.word('TOP 2', 885, 770, PR('top'), size=78, seed=9, rot=-3)
ad.add(C.slip('by spend', 'typeb', 40, 'yellow', 'ink', seed=34), 895, 890, PR('by'), 'pop', rot=2, z=6)
ad.add(C.clipping(A('pulse_nov_rows.jpg').crop((0, 0, 715, 216)), 840, 35, border=8), 520, 1145, PR('spend'), 'left', rot=1, z=8)
ad.add(C.clipping(A('pulse_nov_dates.jpg'), 560, 36, border=6), 540, 340, PR('November'), 'drop', rot=-1, z=4)
ad.add(C.slip('€85,390 behind these two in November', 'poster', 46, 'yellow', 'ink', seed=37), 540, 1305, PR('2026'), 'slap', rot=-2, z=9)

# ---- 6. "... and again over Black Friday weekend." / "Nobody briefed them for the sale. Meta just kept choosing them."
P2 = lambda w, n=1: B(w, n, after=T('proof2') - .01)
ad.page(PR('again') - .3, 'coal', 'bottom')
ad.word('AGAIN', 540, 300, PR('again'), size=130, seed=11, rot=-2)
ad.add(P.saletag('BLACK FRIDAY', 520), 540, 500, PR('Black'), 'slap', rot=-3, z=3)
ad.add(C.clipping(A('pulse_bfcm_dates.jpg'), 600, 41, border=6), 540, 665, PR('Friday') + .12, 'drop', rot=1, z=4)
ad.add(C.clipping(A('pulse_bfcm_rows.jpg').crop((0, 0, 665, 204)), 940, 42, border=8), 540, 855, PR('weekend'), 'left', rot=-1, z=5)
ad.add(C.slip('€34,782 behind them in four days', 'poster', 50, 'yellow', 'ink', seed=43), 540, 1065, PR('weekend') + .35, 'slap', rot=2, z=7)
ad.type('nobody briefed them for the sale', 540, 1170, P2('Nobody'), size=40, rot=-1, z=6, cps=44)
ad.add(C.stamp('META KEPT CHOOSING THEM', 'yellow', 74, 44), 540, 1290, P2('choosing') - .05, 'slap', rot=-4, z=9, sfx='thud')

# ---- 7. offer --------------------------------------------------------------------------------------------------------
end = S.offer(ad, A, T, B)

SCENES = dict(first=0.2, hook=hook_t, hist1=B('fifty') + .9, hist2=H2('Kennedy') + .5, bridge_a=BR('since') + .25, bridge_b=BR('dated') + .35, product=PR('films') + .3,
              proof_a=PR('2026') + .45, proof_b=PR('weekend') + .75, proof2=T('proof2', end=True) + .12, offer=T('offer', end=True) + .1, end=end + .9)

if __name__ == '__main__':
    S.finish(ad, HERE, HOOK, SCENES, start=T('hist1'), bright=T('proof'))
