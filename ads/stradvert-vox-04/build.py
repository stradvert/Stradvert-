"""Stradvert collage ads, angle 04: "a third of the account". A hidden microphone in 1947, a photographer stopping strangers
in 2010, audiences choosing ordinary people every time, then one real account where five street ads carried a third of a
year's spend and the client had to raise the budget for everything else.
One body, three hooks (script.json "hooks": a, b, c).

    python ads/engine/variants.py ads/stradvert-vox-04        script.json -> a/ b/ c/, one ad folder per hook
    python ads/engine/vo.py full ads/stradvert-vox-04/a       the voice (the body is read once and shared by all three)
    python ads/stradvert-vox-04/build.py a stills             one frame at the busiest moment of each scene: look before rendering
    python ads/stradvert-vox-04/build.py a                    render a/out/picture.mp4, then mix.py adds the sound

History props are drawn in code: no archive photo, no likeness of a real person. The shows and the project are named on
typed slips. Everything about Stradvert is real: the account bar and the four ad tiles are crops of the Motion screenshots
published on stradvert.org/proof (Real Mad Honey, with the client's permission), in euros as the dashboard shows them.
The fifth ad (RMH032M) and the totals are typed from the same page. The quote is the client's, as published there.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from ads.engine import collage as C, props as P
from ads import stradvert as S

ad, HOOK, T, B, A = S.open_variant(HERE)


# ---- 1. the hook: three ways in --------------------------------------------------------------------------------------
def the_ad(t_ring):
    """The product, small, in hooks a and c: one of the five street ads, ringed when the voice gets to it.
    Anything lettered beside it must end left of the ring (x 615)."""
    ad.add(C.polaroid(A('street_rmh_a.jpg'), 330, 'one street ad', 3), 835, 1070, 0.0, 'slap', rot=7, z=3, sfx=None)   # the face is there from frame 0
    ad.add(P.ring(440, 500), 835, 1070, t_ring, 'pop', z=7, sfx='scratch')


def hook_a():   # "Why did one brand have to raise its ad budget so its other ads could get any spend?"
    ad.add(C.sheet(760, 760, 'mustard', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.arrow(230, color='red'), 190, 560, 0.0, 'slap', rot=180)                                                   # first frame: colour, an object, a face
    the_ad(T('so'))
    ad.add(P.bubble('?', size=90), 600, 850, T('did') - .1, 'pop', z=6)
    ad.word('RAISE', 455, 500, T('raise'), size=96, seed=4, rot=-3, per=.05)
    ad.add(C.slip('the ad budget', 'poster', 64, 'ink', 'card', seed=5), 455, 650, T('budget'), 'slap', rot=2, z=6)
    for i in range(3): ad.add(P.phone(250, seed=30 + i, screen=('teal', 'blue', 'ochre')[i]), 150 + i * 150, 1040, T('other') + i * .08, 'slap', rot=(-6, 4, -3)[i], z=4 + i, scale=.42, sfx='tick')
    ad.add(C.slip('its other video ads', 'typeb', 34, 'ink', 'card', seed=6), 310, 1180, T('ads') + .1, 'pop', rot=-1, z=8)
    ad.add(C.slip('€225 to €372 each', 'poster', 58, 'card', 'ink', seed=7), 310, 1280, T('any'), 'left', rot=-2, z=8)
    return T('spend') + .5


def hook_b():   # "How did five street interviews end up carrying a third of one brand's ad spend for a whole year?"
    ad.add(C.sheet(1010, 760, 'teal', 2), 540, 640, 0.0, 'cut', rot=-2, z=-5, sfx=None)
    ad.add(C.polaroid(A('street_rmh_a.jpg'), 430, None, 3), 300, 650, 0.0, 'slap', rot=-5, z=2, sfx=None)              # first frame: colour, two faces, a microphone
    ad.add(C.polaroid(A('street_rmh_b.jpg'), 430, None, 4), 740, 690, 0.0, 'slap', rot=4, z=3)
    ad.add(P.microphone(170), 950, 420, 0.0, 'cut', rot=6, z=4, sfx=None)
    ad.word('5', 170, 330, T('five'), size=190, seed=4, rot=-4, z=6)
    ad.add(C.slip('street interviews', 'poster', 66, 'ink', 'card', seed=5), 540, 340, T('street'), 'slap', rot=2, z=6)
    ad.word('A THIRD', 540, 1050, T('third'), size=128, seed=6, rot=-2, per=.05, z=7)
    ad.add(C.slip("of one brand's ad spend", 'poster', 58, 'card', 'ink', seed=7), 540, 1195, T('brand'), 'left', rot=1, z=8)
    ad.add(C.stamp('365 DAYS', 'ochre', 92, 8), 760, 1300, T('whole'), 'slap', rot=-5, z=9)
    return T('year') + .5


def hook_c():   # "Could a hidden microphone from 1947 explain why Meta put a third of one brand's budget behind five street interviews?"
    ad.add(C.sheet(760, 760, 'blue', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.microphone(250), 320, 570, 0.0, 'slap', rot=-3)                                                           # first frame: colour, an object, a face
    the_ad(T('five'))
    ad.add(C.stamp('HIDDEN', 'card', 96, 1), 470, 300, T('hidden'), 'slap', rot=-8, z=4)
    ad.add(C.stamp('1947', 'ochre', 150, 2), 830, 480, T('1947'), 'slap', rot=7, z=4)
    ad.add(P.bubble('?', size=90), 640, 760, T('explain'), 'pop', z=6)
    ad.type("Meta's budget", 300, 950, T('Meta'), face='serif', size=58, paper_='card', rot=-2, cps=40)
    ad.word('A THIRD', 318, 1100, T('third'), size=100, seed=4, rot=3, per=.05)
    ad.add(C.slip('behind 5 street ads', 'poster', 56, 'ink', 'card', seed=5), 320, 1245, T('behind'), 'left', rot=-2, z=6)
    return T('interviews') + .5


hook_t = dict(a=hook_a, b=hook_b, c=hook_c)[HOOK]()

# ---- 2. history 1: "Back in 1947, a radio show hid a microphone to record ordinary people, ..." ----------------------
ad.page(T('hist1') - .08, 'ochre', 'left')
rul, rx = P.ruler([1947, 1948, 2010, 2026])
ad.add(rul, 540, 300, T('hist1') + .1, 'right', z=1)
ad.add(P.marker(color='blue'), 540 + rx[1947], 232, B('1947'), 'drop', z=3)
ad.add(C.stamp('1947', 'card', 150, 6), 250, 520, B('1947'), 'slap', rot=-7, z=3)
ad.add(P.radio(300), 210, 900, B('radio'), 'slap', rot=-4, z=2)
ad.add(P.waves(200), 400, 840, B('show'), 'pop', z=1)
ad.type('"The Candid Microphone", ABC radio', 540, 1305, B('show'), size=38, rot=-1, z=6, cps=50)
ad.add(C.stamp('HIDDEN', 'card', 92, 7), 760, 510, B('hid'), 'slap', rot=6, z=5)
ad.add(P.microphone(190), 560, 880, B('microphone'), 'drop', z=3)
ad.add(P.pavement(), 540, 1190, B('record'), 'down', z=-1)
ad.add(P.walker('coal', 150, seed=9, flip=True), 800, 940, B('ordinary'), 'right', z=2)
ad.add(P.walker('teal', 140, seed=10, flip=True), 950, 965, B('ordinary') + .14, 'right', z=3)
ad.add(P.bubble('!', 'mustard', 76, seed=11, flip=True), 860, 690, B('people'), 'pop', z=5)

# ---- 3. "... and a year later it moved to television and kept coming back for decades." ------------------------------
Y48 = B('year') - .14
ad.page(Y48, 'sky', 'right')
ad.add(rul, 540, 300, Y48 + .12, 'cut', z=1, sfx=None)
ad.add(P.marker(), 540 + rx[1948], 232, B('later'), 'drop', z=3)
ad.add(C.stamp('1948', 'blue', 150, 12), 800, 520, B('later'), 'slap', rot=7, z=3)
sdx, sdy = P.tv_screen(460)
ad.add(P.tv(460), 400, 850, B('television') - .1, 'slap', rot=-3, z=2)
ad.add(P.bubble('!', 'card', 80, seed=13), 400 + sdx, 850 + sdy - 10, B('television') + .1, 'pop', z=4, sfx=None)
ad.type('"Candid Camera"', 300, 520, B('moved'), face='serif', size=50, rot=-2, cps=40)
ad.add(C.slip('kept coming back', 'poster', 64, 'ink', 'card', seed=14), 760, 900, B('coming'), 'slap', rot=3, z=6)
ad.word('DECADES', 560, 1230, B('decades'), size=120, seed=8, rot=-2, per=.05, z=7)

# ---- 4. history 2: "And in 2010, a photographer began stopping strangers in New York, and his project has around
#          thirty million followers today." -----------------------------------------------------------------------------
H2 = lambda w, n=1: B(w, n, after=T('hist2') - .01)
ad.page(T('hist2') - .08, 'teal', 'left')
ad.add(rul, 540, 300, T('hist2') + .1, 'cut', z=1, sfx=None)
ad.add(P.marker(), 540 + rx[2010], 232, H2('2010'), 'drop', z=3)
ad.add(C.stamp('2010', 'card', 150, 15), 250, 520, H2('2010'), 'slap', rot=-7, z=3)
ad.add(P.dslr(300), 250, 860, H2('photographer'), 'slap', rot=-5, z=3)
ad.add(P.pavement(), 540, 1190, H2('stopping'), 'down', z=-1)
ad.add(P.walker('coal', 150, seed=16, flip=True), 620, 940, H2('strangers'), 'right', z=2)
ad.add(P.walker('ochre', 140, seed=17, flip=True), 770, 965, H2('strangers') + .14, 'right', z=3)
ad.add(P.walker('mustard', 150, seed=18, flip=True), 930, 940, H2('strangers') + .28, 'right', z=2)
ad.add(C.stamp('NEW YORK', 'card', 84, 19), 780, 500, H2('New'), 'slap', rot=5, z=3)
ad.type('"Humans of New York"', 560, 660, H2('project'), face='serif', size=46, rot=-2, z=6, cps=44)
ad.word('30 MILLION', 540, 1115, H2('thirty'), size=100, seed=9, rot=-2, per=.04, z=7)
ad.add(C.slip('followers', 'poster', 60, 'yellow', 'ink', seed=20), 820, 1285, H2('followers'), 'slap', rot=2, z=8)

# ---- 5. bridge: "Nobody planned any of that. Audiences just kept choosing ordinary people." --------------------------
BR = lambda w, n=1: B(w, n, after=T('bridge') - .01)
ad.page(T('bridge') - .06, 'red', 'right')
ad.add(C.stamp('NOBODY PLANNED IT', 'card', 84, 21), 540, 320, BR('planned') - .1, 'slap', rot=-3, z=3)
for i, (x, yr) in enumerate(((200, '1947'), (540, '1948'), (880, '2010'))):
    t0 = BR('Nobody') + i * .12
    if i == 0: ad.add(P.radio(230), x, 620, t0, 'slap', rot=-4, z=2)
    if i == 1: ad.add(P.tv(280), x, 620, t0, 'slap', rot=3, z=2)
    if i == 2: ad.add(P.phone(170, seed=23), x, 620, t0, 'slap', rot=6, z=2)
    ad.add(C.slip(yr, 'typeb', 38, 'card', 'ink', seed=60 + i), x, 810, t0 + .1, 'pop', rot=(-3, 2, -2)[i], z=4, sfx=None)
    ad.add(P.tick(150), x + 70, 560, BR('kept') + i * .1, 'slap', z=8, sfx='scratch' if i == 0 else 'tick')
ad.add(C.slip('AUDIENCES', 'poster', 100, 'card', 'ink', seed=24), 540, 950, BR('Audiences'), 'slap', rot=-2, z=5)
ad.add(C.stamp('KEPT CHOOSING', 'card', 84, 25), 540, 1090, BR('choosing') - .05, 'slap', rot=3, z=6)
ad.add(C.slip('ordinary people', 'poster', 78, 'yellow', 'ink', seed=26), 540, 1255, BR('ordinary'), 'slap', rot=-2, z=7)

# ---- 6. product + proof: "That's what Stradvert films. In one client's account, five of our street ads carried a third
#          of a year's spend, ..." --------------------------------------------------------------------------------------
PR = lambda w, n=1: B(w, n, after=T('proof') - .01)
S.product(ad, A, T('proof') - .06, PR('Stradvert'), PR('films'))
PROOF = PR('In') - .1
ad.page(PROOF, 'card', 'right')
ad.type("Real Mad Honey's Meta account, last 365 days", 540, 250, PROOF + .12, size=34, rot=-1, z=3, cps=70)
ad.add(C.clipping(A('motion_account.jpg').crop((395, 0, 1556, 105)), 990, 32, border=8), 540, 370, PR('account'), 'left', rot=1, z=2)
for i, (name, x, y, r) in enumerate((('tile_rmh603.jpg', 290, 560, -2), ('tile_rmh103.jpg', 790, 575, 2), ('tile_rmh291.jpg', 290, 740, 1), ('tile_rmh604.jpg', 790, 755, -1))):
    ad.add(C.clipping(A(name), 440, 33 + i, border=8), x, y, PR('five') + i * .1, 'slap', rot=r, z=4 + i, sfx='slap' if i == 0 else 'tick')
ad.add(C.slip('RMH032M    ROAS 2.72    Spend € 13.940,50', 'typeb', 30, 'white', 'ink', seed=38), 540, 905, PR('five') + .4, 'slap', rot=-1, z=8, sfx='tick')
ad.add(C.slip('five street ads, filmed on the same day', 'typeb', 32, 'ink', 'card', seed=39), 540, 985, PR('street'), 'pop', rot=1, z=9)
ad.word('A THIRD', 540, 1120, PR('third'), size=118, seed=9, rot=-2, per=.05, z=10)
ad.add(P.ring(330, 110), 868, 378, PR('spend'), 'pop', z=11, sfx='scratch')
ad.add(C.slip('€289,525 of €863,979 = 33.5%', 'poster', 50, 'yellow', 'ink', seed=40), 540, 1275, PR('spend') + .1, 'slap', rot=-2, z=11)

# ---- 7. "... and the client had to raise the budget so the others got any." ------------------------------------------
RAISE = PR('client', 2) - .28
ad.page(RAISE, 'mustard', 'left')
QUOTE = '"Meta decides where spend goes.\nIf it pushes spend only to the\nstreet interview, we have to\nraise the budget until the rest\nof the ads get spend at all."'
ad.add(C.slip(QUOTE, 'serif', 46, 'card', 'ink', pad=(40, 30), seed=41, spacing=1.3), 540, 560, RAISE + .12, 'slap', rot=-2, z=2)
ad.type('Martijn, Real Mad Honey', 660, 800, PR('client', 2) + .1, size=38, rot=1, z=5, cps=50)
ad.add(P.arrow(190, color='red'), 190, 1070, PR('raise'), 'slap', rot=180, z=4)
ad.add(C.stamp('BUDGET RAISED', 'ink', 88, 42), 640, 1010, PR('budget'), 'slap', rot=-4, z=6)
for i in range(4): ad.add(P.phone(250, seed=40 + i, screen=('teal', 'blue', 'ochre', 'grey')[i]), 420 + i * 130, 1200, PR('others') + i * .07, 'slap', rot=(-6, 4, -3, 5)[i], z=7 + i, scale=.36, sfx='tick')
ad.add(C.slip('the other video ads: €225 to €372 each', 'typeb', 32, 'ink', 'card', seed=43), 560, 1320, PR('got'), 'pop', rot=-1, z=12)

# ---- 8. "Nobody chose that. Meta moved the money on its own." --------------------------------------------------------
P2 = lambda w, n=1: B(w, n, after=T('proof2') - .01)
ad.page(T('proof2') - .08, 'coal', 'bottom')
ad.add(C.stamp('NOBODY CHOSE THAT', 'card', 84, 44), 540, 320, P2('chose') - .1, 'slap', rot=-3, z=3)
BASE = 1180
for i in range(4): ad.add(P.bar(92, 7, 'grey', seed=50 + i), 130 + i * 112, BASE - 4, P2('Nobody') + .1 + i * .05, 'up', z=2, sfx='tick' if i == 0 else None)
ad.add(C.slip('the other video ads', 'typeb', 30, 'card', 'ink', seed=45), 300, BASE + 60, P2('Nobody') + .35, 'pop', rot=-1, z=4)
ad.add(P.bar(300, 500, 'yellow', seed=46), 800, BASE - 250, P2('Meta'), 'up', z=2, sfx='slide')
ad.add(C.polaroid(A('street_rmh_a.jpg'), 290, None, 47), 800, 545, P2('Meta') + .25, 'slap', rot=4, z=5)
ad.add(C.slip('€107,958', 'poster', 80, 'ink', 'yellow', seed=48), 800, 900, P2('moved'), 'slap', rot=-3, z=6)
ad.add(C.slip('one street ad', 'typeb', 32, 'card', 'ink', seed=49), 800, BASE + 60, P2('moved') + .15, 'pop', rot=1, z=6)
ad.word('META', 310, 620, P2('Meta'), size=150, seed=11, rot=-3, per=.06, z=7)
ad.add(C.slip('moved the money', 'poster', 62, 'yellow', 'ink', seed=51), 310, 790, P2('money') - .15, 'slap', rot=2, z=8)
ad.add(C.stamp('ON ITS OWN', 'card', 78, 52), 310, 920, P2('own') - .1, 'slap', rot=-5, z=9, sfx='thud')

# ---- 9. offer --------------------------------------------------------------------------------------------------------
end = S.offer(ad, A, T, B)

SCENES = dict(first=0.2, hook=hook_t, hist1_a=B('people') + .45, hist1_b=T('hist1', end=True) + .15, hist2=T('hist2', end=True) + .15, bridge=T('bridge', end=True) + .15,
              product=PR('films') + .3, proof_a=RAISE - .04, proof_b=T('proof', end=True) + .15, proof2=T('proof2', end=True) + .15, offer=T('offer', end=True) + .1, end=end + .9)

if __name__ == '__main__':
    S.finish(ad, HERE, HOOK, SCENES, start=T('hist1'), bright=T('proof'))
