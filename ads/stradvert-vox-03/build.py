"""Stradvert collage ads, angle 03: "twelve in an hour". A crowd guessing the weight of an ox in 1907, why nobody can pick
the winning ad in advance, then one real shoot: twelve street ads in one hour, seven switched off, five that carried the spend.
One body, three hooks (script.json "hooks": a, b, c).

    python ads/engine/variants.py ads/stradvert-vox-03        script.json -> a/ b/ c/, one ad folder per hook
    python ads/engine/vo.py full ads/stradvert-vox-03/a       the voice (the body is read once and shared by all three)
    python ads/stradvert-vox-03/build.py a stills             one frame at the busiest moment of each scene: look before rendering
    python ads/stradvert-vox-03/build.py a                    render a/out/picture.mp4, then mix.py adds the sound

History props are drawn in code. The figures on the guess cards are the ones printed in Galton's 1907 paper (his 5th, 25th,
50th, 75th and 95th centiles). Everything about Stradvert is real: the dashboard row is the screenshot published on
stradvert.org/proof (Pulse of Potential, with the client's permission), in euros as the dashboard shows it.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from ads.engine import collage as C, props as P
from ads import stradvert as S

ad, HOOK, T, B, A = S.open_variant(HERE)
KOALA = (0, 150, 480, 730)                                                                                             # the part of the street frame with both people in it
SCREENS = ('ochre', 'teal', 'blue', 'mustard')


# ---- 1. the hook: three ways in --------------------------------------------------------------------------------------
def the_ad(t_ring, caption='one of the twelve'):
    """The product, small, in hooks a and b: one of the street ads, ringed when the voice gets to it.
    Anything lettered beside it must end left of the ring (x 635)."""
    ad.add(C.polaroid(A('street_koala.jpg'), 300, caption, 3, crop=KOALA), 840, 1080, 0.0, 'slap', rot=7, z=3, sfx=None)   # there from frame 0
    ad.add(P.ring(410, 540), 840, 1080, t_ring, 'pop', z=7, sfx='scratch')


def hook_a():   # "Why would anyone film twelve ads in a single hour, when seven of them ended up switched off?"
    ad.add(C.sheet(760, 760, 'ochre', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.clock(400), 320, 550, 0.0, 'slap', rot=-4)                                                                # first frame: colour, an object, a face
    the_ad(T('film'))
    ad.add(P.bubble('?', size=90), 640, 760, T('anyone'), 'pop', z=6)
    ad.word('12 ADS', 322, 1000, T('twelve'), size=112, seed=4, rot=3, per=.05)
    ad.add(C.stamp('ONE HOUR', 'ink', 104, 1), 790, 400, T('single'), 'slap', rot=7, z=4)
    ad.add(C.slip('7 of them', 'poster', 64, 'ink', 'card', seed=5), 330, 1150, T('seven'), 'left', rot=-2, z=6)
    ad.add(C.stamp('SWITCHED OFF', 'red', 80, 6), 330, 1275, T('switched'), 'slap', rot=-5, z=7)
    return T('off') + .4


def hook_b():   # "Could a crowd guessing the weight of an ox explain why seven of our twelve ads were switched off?"
    ad.add(C.sheet(760, 760, 'green', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.ox(460), 320, 560, 0.0, 'slap', rot=-3)                                                                   # first frame: colour, an object, a face
    the_ad(T('ads'), 'one street ad')
    for i, (txt, x, y, r, col) in enumerate((('1,074 lb', 790, 300, 8, 'card'), ('1,293 lb', 880, 450, -6, 'mustard'), ('1,207 lb', 760, 600, 4, 'card'))):
        ad.add(P.ticket(txt, 230, seed=50 + i, color=col), x, y, T('crowd') + i * .16, 'slap', rot=r, z=4 + i)
    ad.add(P.bubble('?', size=90), 600, 790, T('explain'), 'pop', z=8)
    ad.word('7 OF 12', 322, 1010, T('seven'), size=108, seed=4, rot=3, per=.05)
    ad.add(C.slip('of our ads', 'poster', 60, 'ink', 'card', seed=5), 330, 1155, T('twelve') + .25, 'left', rot=-2, z=6)
    ad.add(C.stamp('SWITCHED OFF', 'red', 80, 6), 330, 1275, T('switched'), 'slap', rot=-5, z=7)
    return T('off') + .45


def hook_c():   # "When an agency shows you its one winning ad, how many did it film to get it?"
    ad.add(C.sheet(820, 800, 'blue', 2), 360, 560, 0.0, 'cut', rot=-4, z=-5, sfx=None)
    ad.add(C.polaroid(A('street_koala.jpg'), 440, 'the winning ad', 3, crop=KOALA), 340, 590, 0.0, 'slap', rot=-4, z=2, sfx=None)   # first frame: colour, a face, the star
    ad.add(P.star(210), 620, 300, 0.0, 'slap', rot=10, z=4)
    ad.type('the agency showreel', 840, 500, T('agency'), face='serif', size=38, paper_='card', rot=3, cps=44)
    ad.add(P.ring(560, 700), 340, 590, T('one'), 'pop', z=7, sfx='scratch')
    ad.add(C.stamp('WINNER', 'ochre', 110, 1), 800, 700, T('winning'), 'slap', rot=-8, z=6)
    ad.word('HOW MANY', 540, 1050, T('how'), size=118, seed=4, rot=-2, per=.05)
    for i in range(6):                                                                                                 # the ones nobody shows you
        ad.add(P.phone(250, seed=30 + i, screen='grey', tag='?'), 140 + i * 160, 1235, T('film') + i * .07, 'slap', rot=(-7, 5, -3, 6, -5, 4)[i], z=8 + i, scale=.44, sfx='tick')
    return T('get') + .6


hook_t = dict(a=hook_a, b=hook_b, c=hook_c)[HOOK]()

# ---- 2. history 1: "Back in 1907, a scientist studied a contest in Plymouth, where nearly eight hundred people had paid
#          to guess the weight of an ox." -------------------------------------------------------------------------------
ad.page(T('hist1') - .08, 'teal', 'left')
ad.add(C.stamp('1907', 'card', 150, 5), 250, 320, B('1907'), 'slap', rot=-7, z=3)
ad.type('Francis Galton, "Vox Populi", Nature', 560, 480, B('scientist'), size=36, rot=-1, z=6, cps=60)
ad.add(C.stamp('PLYMOUTH', 'card', 92, 6, sub='ENGLAND'), 790, 320, B('Plymouth'), 'slap', rot=5, z=3)
ad.add(P.walker('coal', 150, seed=9, flip=True), 760, 950, B('eight') - .1, 'right', z=2)
ad.add(P.walker('ochre', 140, seed=10, flip=True), 880, 975, B('eight') + .05, 'right', z=3)
ad.add(P.walker('mustard', 150, seed=11, flip=True), 1000, 950, B('eight') + .2, 'right', z=2)
ad.add(P.pavement(), 540, 1190, B('eight'), 'down', z=-1)
ad.word('787', 830, 680, B('hundred'), size=130, seed=8, rot=-3, per=.06, z=7)
ad.add(C.slip('people', 'poster', 54, 'ink', 'card', seed=12), 840, 800, B('people'), 'pop', rot=2, z=7)
ad.type('sixpence a go', 300, 1295, B('paid'), size=40, rot=-1, z=6, cps=44)
ad.add(P.ticket('? lb', 220, seed=13), 190, 640, B('guess'), 'slap', rot=-8, z=5)
ad.add(P.ticket('? lb', 220, seed=14, color='mustard'), 420, 610, B('guess') + .14, 'slap', rot=6, z=5)
ad.add(P.ox(500), 320, 920, B('weight'), 'drop', rot=-2, z=4)

# ---- 3. history 2: "Nobody knew which answer was right, but when he lined them all up, the middle one was only nine
#          pounds out." ------------------------------------------------------------------------------------------------
H2 = lambda w, n=1: B(w, n, after=T('hist2') - .01)
GUESSES = ('1,074 lb', '1,162 lb', '1,207 lb', '1,236 lb', '1,293 lb')
ad.page(T('hist2') - .08, 'sky', 'right')
ad.type('the figures in his paper', 540, 270, T('hist2') + .15, size=34, rot=-1, z=3, cps=70)
LINED = H2('lined') - .05
for i, (txt, x, y, r) in enumerate(zip((GUESSES[3], GUESSES[0], GUESSES[4], GUESSES[2], GUESSES[1]), (260, 760, 420, 800, 250), (480, 560, 820, 930, 1120), (-14, 9, 17, -8, 12))):
    ad.add(P.ticket(txt, 300, seed=60 + i, color=('card', 'mustard')[i % 2]), x, y, H2('Nobody') + i * .09, 'slap', rot=r, z=3 + i, until=LINED, sfx='tick')   # a heap of guesses
ad.add(P.bubble('?', size=120), 540, 700, H2('which'), 'pop', z=12, until=LINED)
for i, txt in enumerate(GUESSES):                                                                                      # ... lined up, lowest to highest
    ad.add(P.ticket(txt, 290, seed=70 + i, color='mustard' if i == 2 else 'card'), 300, 430 + i * 165, LINED + i * .08, 'slap', rot=(-2, 1, 0, -1, 2)[i], z=3, sfx='tick')
ad.add(P.ring(400, 230), 300, 760, H2('middle'), 'pop', z=7, sfx='scratch')
ad.add(C.slip('the middle guess', 'typeb', 40, 'yellow', 'ink', seed=75), 770, 640, H2('middle') + .12, 'pop', rot=3, z=6)
ad.add(P.ox(300, flip=True), 790, 900, H2('only') - .1, 'drop', rot=2, z=4)
ad.add(C.slip('the ox: 1,198 lb', 'poster', 58, 'ink', 'card', seed=76), 780, 1085, H2('only'), 'slap', rot=-2, z=6)
ad.word('9 LB OUT', 650, 1260, H2('nine'), size=102, seed=9, rot=-2, per=.05, z=8)

# ---- 4. bridge: "Ads are the same. Nobody can pick the winner, so you film a batch and let the audience decide." ----
BR = lambda w, n=1: B(w, n, after=T('bridge') - .01)
ad.page(T('bridge') - .06, 'red', 'left')
ad.add(C.slip('ADS', 'poster', 120, 'card', 'ink', seed=19), 300, 320, BR('Ads'), 'slap', rot=-3, z=2)
ad.add(C.stamp('SAME THING', 'card', 92, 20), 720, 330, BR('same'), 'slap', rot=4, z=3)
GRID = [(130 + i * 164, 640 + (i % 2) * 22) for i in range(6)] + [(130 + i * 164, 930 - (i % 2) * 22) for i in range(6)]
for i, (gx, gy) in enumerate(GRID):                                                                                    # twelve ads, and no way to tell them apart
    ad.add(P.phone(250, seed=30 + i, screen=SCREENS[i % 4]), gx, gy, BR('Nobody') - .12 + i * .05, 'slap', rot=(-6, 4, -3, 5)[i % 4], z=4 + i, scale=.5, sfx='tick')
ad.add(P.bubble('?', size=130), 540, 790, BR('pick'), 'pop', z=20)
ad.add(P.camera(300), 200, 1200, BR('film'), 'slap', rot=-4, z=21)
ad.add(C.stamp('A BATCH', 'card', 96, 21), 560, 1150, BR('batch'), 'slap', rot=-4, z=22)
ad.add(C.slip('the audience decides', 'poster', 62, 'yellow', 'ink', seed=22), 690, 1290, BR('audience'), 'slap', rot=2, z=23)

# ---- 5. product + proof: "That's how Stradvert films. For one client, we filmed twelve street ads in one hour in
#          Manchester." -------------------------------------------------------------------------------------------------
PR = lambda w, n=1: B(w, n, after=T('proof') - .01)
S.product(ad, A, T('proof') - .06, PR('Stradvert'), PR('films'))
PROOF = PR('For') - .1
ad.page(PROOF, 'mustard', 'right')
ad.type('the client: Pulse of Potential', 540, 262, PROOF + .12, size=36, rot=-1, z=3, cps=70)
ad.add(C.polaroid(A('street_koala.jpg'), 470, 'one of the twelve', 31, crop=KOALA), 290, 760, PR('filmed'), 'slap', rot=-4, z=2)
ad.word('12', 790, 470, PR('twelve'), size=210, seed=6, rot=3, per=.08, z=5)
ad.add(C.slip('street ads', 'poster', 72, 'ink', 'card', seed=32), 790, 640, PR('street'), 'slap', rot=-2, z=6)
ad.add(P.clock(250), 700, 880, PR('hour') - .25, 'drop', rot=-5, z=4)
ad.add(C.stamp('ONE HOUR', 'ink', 92, 33), 850, 1020, PR('hour'), 'slap', rot=-6, z=7)
ad.add(P.nameplate('MANCHESTER', 'M1'), 560, 1250, PR('Manchester'), 'slap', rot=-3, z=8)

# ---- 6. "Seven were switched off, and the five that survived took €53,000 of spend at a 2.84 return." ----------------
P2 = lambda w, n=1: B(w, n, after=T('proof2') - .01)
P2T = T('proof2') - .08
ad.page(P2T, 'coal', 'bottom')
TILES = [(130 + i * 164, 420) for i in range(6)] + [(130 + i * 164, 690) for i in range(6)]
OFF = (0, 2, 3, 5, 7, 8, 10); ON = (1, 4, 6, 9, 11)
for i, (gx, gy) in enumerate(TILES):
    ad.add(P.phone(250, seed=30 + i, screen=SCREENS[i % 4]), gx, gy, P2T + .12 + i * .025, 'pop', rot=(-5, 4, -3, 5)[i % 4], z=2, scale=.46, sfx='tick' if i % 3 == 0 else None)
for k, i in enumerate(OFF): ad.add(P.cross(150), TILES[i][0], TILES[i][1], P2('Seven') + k * .07, 'slap', z=6, sfx='scratch' if k == 0 else 'tick')
ad.add(C.stamp('7 SWITCHED OFF', 'red', 70, 41), 330, 880, P2('switched'), 'slap', rot=-4, z=8)
for k, i in enumerate(ON): ad.add(P.ring(170, 280), TILES[i][0], TILES[i][1], P2('five') + k * .07, 'pop', z=7, sfx='scratch' if k == 0 else None)
ad.add(C.slip('5 survived', 'poster', 60, 'yellow', 'ink', seed=42), 810, 880, P2('survived'), 'slap', rot=3, z=8)
ad.add(C.clipping(A('pulse_koala_row.jpg'), 960, 43, border=8), 540, 1090, P2('took'), 'left', rot=-1, z=9)
ad.add(P.ring(290, 120), 706, 1139, P2('53'), 'pop', z=11, sfx='scratch')
ad.add(P.ring(180, 120), 880, 1136, P2('return') - .5, 'pop', z=11, sfx='scratch')
ad.type("the row in the client's ad account", 540, 1290, P2('spend'), size=36, rot=1, z=10, cps=70)

# ---- 7. offer --------------------------------------------------------------------------------------------------------
end = S.offer(ad, A, T, B)

SCENES = dict(first=0.2, hook=hook_t, hist1=T('hist1', end=True) + .15, hist2_a=H2('which') + .5, hist2_b=T('hist2', end=True) + .15, bridge=T('bridge', end=True) + .15,
              product=PR('films') + .3, proof=T('proof', end=True) + .15, proof2=T('proof2', end=True) + .15, offer=T('offer', end=True) + .1, end=end + .9)

if __name__ == '__main__':
    S.finish(ad, HERE, HOOK, SCENES, start=T('hist1'), bright=T('proof'))
