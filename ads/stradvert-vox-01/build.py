"""Stradvert paper-collage ad 01: "the 1932 radio stunt".

    python ads/stradvert-vox-01/build.py stills     one frame at the busiest moment of each scene (check before rendering)
    python ads/stradvert-vox-01/build.py            render out/picture.mp4, then mix.py adds the sound

Every piece is cued to the word it illustrates (ad.cue), so re-recording the voice re-times the ad.
History props are drawn in code. Everything about Stradvert is real: street frames from Ryan's own ads, Motion
screenshots from stradvert.org/proof (Real Mad Honey, published with the client's permission).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from PIL import Image
from ads.engine import collage as C, props as P
from ads.engine.render import Ad

A = lambda n: Image.open(os.path.join(HERE, 'assets', n))
ad = Ad(HERE); T = ad.cue

# ---- 1. hook: "Could a radio stunt from 1932 explain why Meta put 290 times more budget behind one ad?" ----------------
ad.add(C.sheet(760, 760, 'teal', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
ad.add(C.polaroid(A('street_rmh_a.jpg'), 330, 'one street ad', 3), 835, 1070, 0.08, 'drop', rot=7, z=3)          # the product, small
ad.add(P.radio(), 320, 560, 0.0, 'slap', rot=-3)                                                                       # first frame: colour, an object, a face
ad.add(P.waves(240), 600, 500, T('stunt'), 'pop', z=1)
ad.add(C.stamp('1932', 'ochre', 150, 1), 770, 330, T('1932'), 'slap', rot=-8, z=4)
ad.add(P.bubble('?', size=90), 640, 730, T('explain'), 'pop', z=4)
ad.type("Meta's budget", 300, 960, T('Meta'), face='serif', size=58, paper_='card', rot=-2)
ad.word('290x', 330, 1130, T('290'), size=170, seed=4, rot=3)
ad.add(C.slip('more budget', 'poster', 64, 'ink', 'card', seed=5), 330, 1290, T('more'), 'left', rot=-2, z=6)
ad.add(P.ring(440, 500), 835, 1070, T('one'), 'pop', z=7, sfx='scratch')

# ---- 2. history 1: "Houston. Two ad salesmen take a microphone onto the pavement and ask strangers what they think." ---
ad.page(T('hist1') - .08, 'teal', 'left')
ad.add(P.texas(), 270, 440, T('Houston'), 'slap', rot=-4)
ad.add(C.stamp('HOUSTON', 'card', 104, 6, sub='TEXAS · 1932'), 770, 360, T('Houston') + .18, 'slap', rot=6, z=3)
ad.add(P.pavement(), 540, 1180, T('pavement'), 'down', z=-1)
ad.add(P.bust('coal', 320, seed=7), 210, 900, T('Two'), 'left', z=1)
ad.add(P.bust('blue', 320, flip=True, seed=8, tie='mustard'), 450, 930, T('salesmen'), 'left', z=2)
ad.add(P.microphone(210), 690, 870, T('microphone'), 'drop', z=3)
ad.add(P.walker('ochre', 150, seed=9, flip=True), 880, 940, T('strangers'), 'right', z=2)
ad.add(P.walker('mustard', 140, seed=10, flip=True), 1000, 970, T('strangers') + .14, 'right', z=3)
ad.add(P.bubble('?', size=70, flip=True), 850, 640, T('what'), 'pop', z=5)
ad.add(P.bubble('!', 'mustard', 70, seed=11), 990, 560, T('think'), 'pop', z=5)
ad.type('"Sidewalk Interviews", KTRH radio', 540, 1300, T('ask'), size=40, rot=-1, z=6)

# ---- 3. history 2: "1975. Pepsi films shoppers taking a blind taste test." ------------------------------------------
ad.page(T('hist2') - .08, 'sky', 'right')
rul, rx = P.ruler([1932, 1975, 1985, 2026])
ad.add(rul, 540, 300, T('hist2') + .1, 'right', z=1)
ad.add(P.marker(), 540 + rx[1975], 232, T('1975'), 'drop', z=3)
ad.add(C.stamp('1975', 'blue', 150, 12), 250, 520, T('1975'), 'slap', rot=-7, z=3)
ad.type('the Pepsi Challenge', 720, 520, T('Pepsi'), face='serif', size=54, rot=2)
ad.add(P.camera(360), 810, 830, T('films'), 'slap', rot=4, z=2)
ad.add(P.walker('coal', 170, seed=13, bag=True), 190, 880, T('shoppers'), 'left', z=2)
ad.add(P.walker('ochre', 160, seed=14, bag=True), 370, 900, T('shoppers') + .12, 'left', z=3)
ad.add(P.table(620, 60), 560, 1265, T('blind') - .1, 'down', z=3)
ad.add(P.cup('?', 'white', 170), 470, 1150, T('blind'), 'drop', z=4)
ad.add(P.cup('?', 'card', 170, seed=15), 660, 1150, T('taste'), 'drop', z=4)
ad.add(C.stamp('BLIND', 'red', 70, 16, sub='TASTE TEST'), 900, 1160, T('taste') + .1, 'slap', rot=11, z=5)

# ---- 4. history 3: "Ten years later, Coca-Cola changes a 99-year-old recipe." ---------------------------------------
ad.page(T('hist3') - .08, 'ochre', 'left')
ad.add(rul, 540, 300, T('hist3') + .1, 'cut', z=1, sfx=None)
ad.add(P.marker(), 540 + rx[1985], 232, T('Ten') + .15, 'drop', z=3)
ad.add(C.stamp('1985', 'card', 150, 17), 800, 520, T('later'), 'slap', rot=7, z=3)
ad.type('Coca-Cola, Atlanta', 320, 520, T('Coca'), face='serif', size=50, rot=-2)
ad.add(P.recipe(), 540, 840, T('Coca') + .1, 'slap', rot=-3, z=2, until=T('changes') + .12)
ad.add(P.recipe(struck=True), 540, 840, T('changes') + .12, 'cut', rot=-3, z=2, sfx='scratch')
ad.word('99 YEARS', 540, 1130, T('99'), size=120, seed=6, rot=-2)
ad.add(C.stamp('NEW FORMULA', 'ink', 76, 18), 640, 860, T('recipe'), 'slap', rot=-13, z=6)

# ---- 5. villain: "Then ads moved indoors. A phone, a ring light, a discount code. Anyone could make it, so everyone did."
ad.page(T('villain') + .02, 'coal', 'top', sfx='thud')
ad.add(C.slip('INDOORS', 'poster', 110, 'coal', 'card', seed=19), 540, 330, T('indoors'), 'slap', rot=-2, z=1)
ad.add(P.phone(260), 250, 780, T('phone'), 'slap', rot=-5, z=2)
ad.add(P.ringlight(270), 590, 760, T('ring'), 'drop', z=1)
ad.add(P.coupon(), 790, 1140, T('discount'), 'slap', rot=-8, z=3)
grid = [(150, 420), (400, 470), (660, 410), (920, 460), (120, 1020), (380, 1100), (640, 980), (930, 880), (270, 1250), (540, 1260), (860, 1290), (760, 640)]
for i, (gx, gy) in enumerate(grid):                                                                                    # "so everyone did": the same ad, twelve more times
    ad.add(P.phone(250, seed=30 + i, screen=('ochre', 'teal', 'blue', 'mustard')[i % 4]), gx, gy, T('everyone') - .25 + i * .06, 'slap', rot=(-9, 6, -4, 8)[i % 4], z=10 + i, scale=.62, sfx='tick')

# ---- 6. why 1: "A street interview doesn't look like an ad, so people stop." ----------------------------------------
ad.page(T('why1') - .06, 'card', 'right')
ad.add(C.sheet(900, 820, 'mustard', 21), 560, 700, T('why1'), 'right', rot=3, z=-3, sfx=None)
ad.add(C.polaroid(A('street_rmh_a.jpg'), 680, 'Hollywood Boulevard', 22), 540, 700, T('street'), 'slap', rot=-3, z=2)
ad.add(P.phone(250, seed=23), 880, 330, T('look'), 'pop', rot=8, z=4, scale=.6)
ad.add(P.cross(190), 880, 330, T('ad,', after=T('why1')), 'slap', z=5, sfx='scratch')
ad.add(P.stopsign(280), 210, 1130, T('people'), 'slap', rot=-9, z=5)
ad.type('62.69% thumbstop on this ad (Motion)', 640, 1240, T('so', 1, after=T('why1')), size=38, rot=1, z=6, cps=60)

# ---- 7. why 2: "Nobody else has your stranger on your street, so nobody can copy it." -------------------------------
ad.page(T('why2') + .08, 'teal', 'left')
ad.add(C.polaroid(A('street_koala.jpg'), 400, None, 24), 250, 620, T('Nobody'), 'slap', rot=-7, z=2)
ad.add(C.polaroid(A('street_host.jpg'), 400, None, 25), 560, 660, T('stranger', 2), 'slap', rot=3, z=3)
ad.add(C.polaroid(A('street_spoon.jpg'), 400, None, 26), 850, 610, T('stranger', 2) + .22, 'slap', rot=9, z=4)
ad.add(P.nameplate(), 540, 1100, T('street', 2), 'slap', rot=-3, z=5)
ad.add(C.stamp("CAN'T BE COPIED", 'card', 84, 27), 540, 1270, T('copy'), 'slap', rot=-4, z=6)

# ---- 8. product: "That's what Stradvert films." ---------------------------------------------------------------------
ad.page(T('product') - .06, 'coal', 'bottom')
logo = C.clipping(A('logo_card.png'), 820, 28, border=0, color='coal')
ad.add(logo, 540, 640, T('Stradvert'), 'slap', rot=-2, z=2, sfx='thud')                                               # the product, large
ad.add(C.slip('street interview ads', 'typeb', 50, 'yellow', 'ink', seed=29), 540, 1020, T('films', 2), 'pop', rot=2, z=3)

# ---- 9. proof: "In one client's account, Meta put roughly 290 times more budget behind our street ad than behind their other video ads."
ad.page(T('proof') - .06, 'card', 'right')
ad.add(C.clipping(A('logo_card.png'), 250, 31, border=0, color='coal'), 540, 285, T('proof'), 'drop', z=1, sfx=None)
ad.add(C.clipping(A('motion_account.jpg'), 1000, 32, border=8), 540, 440, T('client'), 'left', rot=-1, z=2)
ad.type("Real Mad Honey's Meta account: ad spend, last 365 days", 540, 530, T('account'), size=32, rot=1, z=3, cps=50)
ad.word('290x', 540, 1235, T('290', 2), size=140, seed=9, rot=-2)
ad.add(C.clipping(A('motion_rmh603.jpg').crop((0, 0, 361, 158)), 470, 33, border=8), 795, 705, T('our'), 'right', rot=2, z=3)
ad.add(C.slip('€107,958', 'poster', 112, 'yellow', 'ink', seed=34), 795, 940, T('street', 3), 'slap', rot=-3, z=5)
ad.add(C.slip('our street ad', 'typeb', 36, 'ink', 'card', seed=35), 795, 1052, T('street', 3) + .15, 'pop', rot=1, z=6)
ad.add(C.clipping(A('motion_rmh058m.jpg'), 440, 36, border=8), 275, 715, T('than'), 'left', rot=-2, z=3)
ad.add(C.slip('€372', 'poster', 84, 'card', 'ink', seed=37), 275, 905, T('other'), 'slap', rot=3, z=5)
ad.add(C.slip('one of their other videos', 'typeb', 30, 'ink', 'card', seed=38), 280, 1000, T('video'), 'pop', rot=-1, z=6)

# ---- 10. offer: "Apply below for a free written concept in two working days: the question, four hooks and the angle." --
ad.page(T('offer') + .04, 'paper', 'left')
ad.add(C.clipping(A('logo_card.png'), 340, 41, border=0, color='coal'), 540, 320, T('offer') + .1, 'drop', rot=-2, z=1, sfx=None)
ad.add(P.arrow(130), 930, 1130, T('below'), 'drop', z=4)
ad.word('FREE', 540, 610, T('free'), size=180, seed=3, rot=-2)
ad.add(C.slip('written concept', 'serif', 78, 'card', 'ink', seed=42), 540, 785, T('written'), 'slap', rot=2, z=5)
ad.add(C.stamp('2 WORKING DAYS', 'ochre', 82, 43), 540, 935, T('two', 2), 'slap', rot=-5, z=6)
ad.type("1. the question we'd ask on the street", 500, 1060, T('question'), size=36, rot=-1, cps=46)
ad.type('2. four hooks', 500, 1135, T('four'), size=36, rot=1, cps=46)
ad.type("3. the angle we'd test first", 500, 1210, T('angle'), size=36, rot=-1, cps=46)
end = T('offer', end=True) + .35
ad.add(C.slip('sent after a 30 minute call\nfor brands spending £10,000+ a month on Meta', 'typeb', 30, 'ink', 'card', seed=44, align='center'), 540, 1296, end, 'pop', rot=1, z=6)
ad.add(C.slip('stradvert.org/apply', 'poster', 84, 'yellow', 'ink', pad=(40, 22), seed=45), 540, 1452, end + .15, 'slap', rot=-2, z=8, sfx='thud')

ad.captions()

SCENES = dict(first=0.2, hook=T('one') + .5, hist1=T('think') + .25, hist2=T('test') + .4, hist3=T('recipe') + .5, villain=T('did') + .4, villain_pre=T('code') + .45, why1=T('stop') + .32,
              why2=T('copy') + .5, product=T('films', 2) + .4, proof=T('video') + .9, offer=T('angle') + .5, end=end + .9)

if __name__ == '__main__':
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    ad.save_marks(start=T('hist1'), dark0=T('villain'), dark1=T('why1'), bright=T('product'), scenes=SCENES)
    if sys.argv[1:2] == ['marks']: sys.exit(0)
    if sys.argv[1:2] == ['stills']:
        for k, t in SCENES.items(): ad.still(t, os.path.join(out, f'still_{k}.jpg'), 1.0 if len(sys.argv) > 2 else .5); print(k, round(t, 2))
    else:
        print('rendering', round(ad.dur, 2), 's'); ad.render(os.path.join(out, 'picture.mp4'))
