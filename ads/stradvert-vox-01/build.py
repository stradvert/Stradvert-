"""Stradvert collage ads, angle 01: "the 1932 radio stunt". Street interviews in advertising history, then what Meta
did with one client's budget. One body, three hooks (script.json "hooks": a, b, c).

    python ads/engine/variants.py ads/stradvert-vox-01        script.json -> a/ b/ c/, one ad folder per hook
    python ads/engine/vo.py full ads/stradvert-vox-01/a       the voice (the body is read once and shared by all three)
    python ads/stradvert-vox-01/build.py a stills             one frame at the busiest moment of each scene: look before rendering
    python ads/stradvert-vox-01/build.py a                    render a/out/picture.mp4, then mix.py adds the sound

Every piece is cued to the word it illustrates, so re-recording the voice re-times the ad. Body cues use B(), which
only listens after the hook, so they land on the same word whichever hook is in front.
History props are drawn in code. Everything about Stradvert is real: street frames from Ryan's own ads, Motion
screenshots from stradvert.org/proof (Real Mad Honey, published with the client's permission).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from ads.engine import collage as C, props as P
from ads import stradvert as S

ad, HOOK, T, B, A = S.open_variant(HERE)


# ---- 1. the hook: three ways in --------------------------------------------------------------------------------------
def radio_table():
    """First frame of hooks a and c: colour, an object, a face. The product is there, small."""
    ad.add(C.sheet(760, 760, 'teal', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(C.polaroid(A('street_rmh_a.jpg'), 330, 'one street ad', 3), 835, 1070, 0.0, 'slap', rot=7, z=3, sfx=None)   # the face is there from frame 0
    ad.add(P.radio(), 320, 560, 0.0, 'slap', rot=-3)
    ad.add(P.waves(240), 600, 500, T('stunt'), 'pop', z=1)
    ad.add(C.stamp('1932', 'ochre', 150, 1), 770, 330, T('1932'), 'slap', rot=-8, z=4)


def hook_a():   # "Could a radio stunt from 1932 explain why Meta put 290 times more budget behind one ad?"
    radio_table()
    ad.add(P.bubble('?', size=90), 640, 730, T('explain'), 'pop', z=4)
    ad.type("Meta's budget", 300, 960, T('Meta'), face='serif', size=58, paper_='card', rot=-2)
    ad.word('290x', 330, 1130, T('290'), size=170, seed=4, rot=3)
    ad.add(C.slip('more budget', 'poster', 64, 'ink', 'card', seed=5), 330, 1290, T('more'), 'left', rot=-2, z=6)
    ad.add(P.ring(440, 500), 835, 1070, T('one'), 'pop', z=7, sfx='scratch')
    return T('one') + .5


def hook_b():   # "In the same account, why did Meta put €372 behind one ad, and over €107,000 behind another?"
    ad.add(C.sheet(1010, 760, 'blue', 2), 540, 800, 0.0, 'cut', rot=-2, z=-5, sfx=None)
    ad.add(C.polaroid(A('street_rmh_a.jpg'), 440, None, 3), 790, 690, 0.0, 'slap', rot=4, z=3)                         # first frame: colour, a face, and the two real dashboard tiles
    ad.add(C.clipping(A('motion_rmh058m.jpg'), 430, 36, border=8), 280, 720, 0.0, 'cut', rot=-3, z=2, sfx=None)
    ad.add(C.stamp('SAME ACCOUNT', 'ochre', 104, 1), 430, 310, T('same'), 'slap', rot=-4, z=5)
    ad.add(C.clipping(A('motion_account.jpg'), 980, 32, border=8), 540, 448, T('account'), 'left', rot=1, z=4)
    ad.add(P.bubble('?', size=96), 300, 1190, T('did') - .1, 'pop', z=6)   # not T('why'): "why" is also a line id
    ad.add(C.slip('€372', 'poster', 104, 'card', 'ink', seed=37), 280, 905, T('372'), 'slap', rot=3, z=6)
    ad.add(C.slip('one ad', 'typeb', 38, 'ink', 'card', seed=38), 280, 1015, T('one'), 'pop', rot=-1, z=7)
    ad.add(C.clipping(A('motion_rmh603.jpg').crop((0, 0, 361, 158)), 450, 33, border=8), 790, 975, T('over'), 'right', rot=-2, z=5)
    ad.add(C.slip('€107,958', 'poster', 112, 'yellow', 'ink', seed=34), 790, 1140, T('107'), 'slap', rot=-3, z=6)
    ad.add(C.slip('another ad', 'typeb', 38, 'ink', 'card', seed=35), 790, 1258, T('another'), 'pop', rot=1, z=7)
    return T('another') + .45


def hook_c():   # "Could a radio stunt from 1932 be the one ad nobody can copy?"
    radio_table()
    ad.type('the one ad', 300, 960, T('one'), face='serif', size=58, paper_='card', rot=-2, cps=40)
    ad.add(P.ring(440, 500), 835, 1070, T('one') + .12, 'pop', z=7, sfx='scratch')
    ad.word('NOBODY', 318, 1120, T('nobody'), size=94, seed=4, rot=3, per=.05)   # must end left of the ring (x 615)
    ad.add(C.slip('can copy', 'poster', 64, 'ink', 'card', seed=5), 330, 1270, T('copy'), 'left', rot=-2, z=6)
    ad.add(P.bubble('?', size=90), 640, 730, T('copy') + .12, 'pop', z=4)
    return T('copy') + .6


hook_t = dict(a=hook_a, b=hook_b, c=hook_c)[HOOK]()

# ---- 2. history 1: "Back in 1932, two ad salesmen in Houston took a microphone onto the pavement and asked strangers what they thought."
ad.page(T('hist1') - .08, 'teal', 'left')
ad.add(C.stamp('1932', 'card', 120, 5), 800, 300, B('1932'), 'slap', rot=5, z=3)
ad.add(P.bust('coal', 320, seed=7), 210, 900, B('two'), 'left', z=1)
ad.add(P.bust('blue', 320, flip=True, seed=8, tie='mustard'), 450, 930, B('salesmen'), 'left', z=2)
ad.add(P.texas(), 270, 440, B('Houston'), 'slap', rot=-4)
ad.add(C.stamp('HOUSTON', 'card', 100, 6, sub='TEXAS'), 780, 500, B('Houston') + .18, 'slap', rot=-5, z=3)
ad.add(P.microphone(210), 690, 870, B('microphone'), 'drop', z=3)
ad.add(P.pavement(), 540, 1180, B('pavement'), 'down', z=-1)
ad.type('"Sidewalk Interviews", KTRH radio', 540, 1300, B('asked'), size=40, rot=-1, z=6, cps=40)
ad.add(P.walker('ochre', 150, seed=9, flip=True), 880, 940, B('strangers'), 'right', z=2)
ad.add(P.walker('mustard', 140, seed=10, flip=True), 1000, 970, B('strangers') + .14, 'right', z=3)
ad.add(P.bubble('?', size=70, flip=True), 850, 700, B('what'), 'pop', z=5)
ad.add(P.bubble('!', 'mustard', 70, seed=11), 990, 640, B('thought'), 'pop', z=5)

# ---- 3. history 2: "By 1975, Pepsi was filming shoppers taking a blind taste test, ..." ------------------------------
ad.page(T('hist2') - .08, 'sky', 'right')
rul, rx = P.ruler([1932, 1975, 1985, 2026])
ad.add(rul, 540, 300, T('hist2') + .1, 'right', z=1)
ad.add(P.marker(), 540 + rx[1975], 232, B('1975'), 'drop', z=3)
ad.add(C.stamp('1975', 'blue', 150, 12), 250, 520, B('1975'), 'slap', rot=-7, z=3)
ad.type('the Pepsi Challenge', 720, 520, B('Pepsi'), face='serif', size=54, rot=2)
ad.add(P.camera(360), 810, 830, B('filming'), 'slap', rot=4, z=2)
ad.add(P.walker('coal', 170, seed=13, bag=True), 190, 880, B('shoppers'), 'left', z=2)
ad.add(P.walker('ochre', 160, seed=14, bag=True), 370, 900, B('shoppers') + .12, 'left', z=3)
ad.add(P.table(620, 60), 560, 1265, B('blind') - .1, 'down', z=3)
ad.add(P.cup('?', 'white', 170), 470, 1150, B('blind'), 'drop', z=4)
ad.add(P.cup('?', 'card', 170, seed=15), 660, 1150, B('taste'), 'drop', z=4)
ad.add(C.stamp('BLIND', 'red', 70, 16, sub='TASTE TEST'), 900, 1160, B('taste') + .1, 'slap', rot=11, z=5)

# ---- 4. history 3: "... and ten years later Coca-Cola changed a 99-year-old recipe." ---------------------------------
Y85 = B('ten') - .12
ad.page(Y85, 'ochre', 'left')
ad.add(rul, 540, 300, Y85 + .12, 'cut', z=1, sfx=None)
ad.add(P.marker(), 540 + rx[1985], 232, B('ten') + .15, 'drop', z=3)
ad.add(C.stamp('1985', 'card', 150, 17), 800, 520, B('later'), 'slap', rot=7, z=3)
ad.type('Coca-Cola, Atlanta', 320, 520, B('Coca'), face='serif', size=50, rot=-2, cps=40)
ad.add(P.recipe(), 540, 840, B('Coca') + .1, 'slap', rot=-3, z=2, until=B('changed') + .12)
ad.add(P.recipe(struck=True), 540, 840, B('changed') + .12, 'cut', rot=-3, z=2, sfx='scratch')
ad.word('99 YEARS', 540, 1130, B('99'), size=120, seed=6, rot=-2)
ad.add(C.stamp('NEW FORMULA', 'ink', 76, 18), 640, 860, B('recipe'), 'slap', rot=-13, z=6)

# ---- 5. villain: "Then ads moved indoors, and with a phone and a discount code, everybody made the same one." --------
ad.page(T('villain') + .02, 'coal', 'top', sfx='thud')
ad.add(C.slip('INDOORS', 'poster', 110, 'coal', 'card', seed=19), 540, 330, B('indoors'), 'slap', rot=-2, z=1)
ad.add(P.phone(260), 250, 780, B('phone'), 'slap', rot=-5, z=2)
ad.add(P.ringlight(270), 590, 760, B('phone') + .22, 'drop', z=1)
ad.add(P.coupon(), 790, 1140, B('discount'), 'slap', rot=-8, z=3)
grid = [(150, 420), (400, 470), (660, 410), (920, 460), (120, 1020), (380, 1100), (640, 980), (930, 880), (270, 1250), (540, 1260), (860, 1290), (760, 640)]
for i, (gx, gy) in enumerate(grid):                                                                                    # "everybody made the same one": the same ad, twelve more times
    ad.add(P.phone(250, seed=30 + i, screen=('ochre', 'teal', 'blue', 'mustard')[i % 4]), gx, gy, B('everybody') - .1 + i * .07, 'slap', rot=(-9, 6, -4, 8)[i % 4], z=10 + i, scale=.62, sfx='tick')

# ---- 6. why: "But a street interview doesn't look like an ad, so people stop, and nobody can copy your stranger." ----
W = lambda w, n=1: B(w, n, after=T('why') - .01)
ad.page(T('why') - .06, 'card', 'right')
ad.add(C.sheet(900, 820, 'mustard', 21), 560, 700, T('why'), 'right', rot=3, z=-3, sfx=None)
ad.add(C.polaroid(A('street_rmh_a.jpg'), 680, 'Hollywood Boulevard', 22), 540, 700, W('street'), 'slap', rot=-3, z=2)
ad.add(P.phone(250, seed=23), 880, 330, W('look'), 'pop', rot=8, z=4, scale=.6)
ad.add(P.cross(190), 880, 330, W('ad'), 'slap', z=5, sfx='scratch')
ad.add(P.stopsign(280), 210, 1130, W('people'), 'slap', rot=-9, z=5)
ad.type('62.69% thumbstop on this ad (Motion)', 640, 1240, W('so'), size=38, rot=1, z=6, cps=70)

COPY = W('nobody') - .14                                                                                              # "... and nobody can copy your stranger."
ad.page(COPY, 'teal', 'left')
ad.add(C.polaroid(A('street_koala.jpg'), 400, None, 24), 250, 620, W('nobody'), 'slap', rot=-7, z=2)
ad.add(C.polaroid(A('street_host.jpg'), 400, None, 25), 560, 660, W('nobody') + .14, 'slap', rot=3, z=3)
ad.add(C.polaroid(A('street_spoon.jpg'), 400, None, 26), 850, 610, W('nobody') + .28, 'slap', rot=9, z=4)
ad.add(C.stamp("CAN'T BE COPIED", 'card', 84, 27), 540, 1270, W('copy'), 'slap', rot=-4, z=6)
ad.add(P.nameplate(), 540, 1100, W('stranger'), 'slap', rot=-3, z=5)

# ---- 7. product + proof: "That's what Stradvert films. In one client's account, Meta put roughly 290 times more budget
#          behind our street ad than behind their other video ads." -----------------------------------------------------
PR = lambda w, n=1: B(w, n, after=T('proof') - .01)
S.product(ad, A, T('proof') - .06, PR('Stradvert'), PR('films'))
ad.page(PR('In') - .1, 'card', 'right')
ad.add(C.clipping(A('logo_card.png'), 250, 31, border=0, color='coal'), 540, 285, PR('In'), 'drop', z=1, sfx=None)
ad.add(C.clipping(A('motion_account.jpg'), 1000, 32, border=8), 540, 440, PR('client'), 'left', rot=-1, z=2)
ad.type("Real Mad Honey's Meta account: ad spend, last 365 days", 540, 530, PR('account'), size=32, rot=1, z=3, cps=60)
ad.word('290x', 540, 1235, PR('290'), size=140, seed=9, rot=-2)
ad.add(C.clipping(A('motion_rmh603.jpg').crop((0, 0, 361, 158)), 470, 33, border=8), 795, 705, PR('our'), 'right', rot=2, z=3)
ad.add(C.slip('€107,958', 'poster', 112, 'yellow', 'ink', seed=34), 795, 940, PR('street'), 'slap', rot=-3, z=5)
ad.add(C.slip('our street ad', 'typeb', 36, 'ink', 'card', seed=35), 795, 1052, PR('street') + .15, 'pop', rot=1, z=6)
ad.add(C.clipping(A('motion_rmh058m.jpg'), 440, 36, border=8), 275, 715, PR('than'), 'left', rot=-2, z=3)
ad.add(C.slip('€372', 'poster', 84, 'card', 'ink', seed=37), 275, 905, PR('other'), 'slap', rot=3, z=5)
ad.add(C.slip('one of their other videos', 'typeb', 30, 'ink', 'card', seed=38), 280, 1000, PR('video'), 'pop', rot=-1, z=6)

# ---- 8. offer --------------------------------------------------------------------------------------------------------
end = S.offer(ad, A, T, B)

SCENES = dict(first=0.2, hook=hook_t, hist1=B('thought') + .3, hist2=B('test') + .3, hist3=B('recipe') + .5, villain_pre=B('code') + .2, villain=B('same') + .55, why1=W('stop') + .22,
              why2=W('stranger') + .45, product=PR('films') + .3, proof=PR('video') + .9, offer=T('offer', end=True) + .1, end=end + .9)

if __name__ == '__main__':
    S.finish(ad, HERE, HOOK, SCENES, start=T('hist1'), y1985=Y85, bright=T('proof'))
