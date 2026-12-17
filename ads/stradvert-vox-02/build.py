"""Stradvert paper-collage ad 02: "filmed in June 2025, still the biggest ad on Black Friday 2026".

    python ads/stradvert-vox-02/build.py stills     one frame at the busiest moment of each scene (check before rendering)
    python ads/stradvert-vox-02/build.py            render out/picture.mp4, then mix.py adds the sound

Every piece is cued to the word it illustrates (ad.cue), so re-recording the voice re-times the ad.
History props are drawn in code. Everything about Stradvert is real: the dashboard crops are the two screenshots
published on stradvert.org/proof (Pulse of Potential, with the client's permission), in euros as the dashboard shows them.
Drop a real frame of the Sloth ad at assets/street_sloth.jpg and the hook uses it instead of the dashboard thumbnail.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from PIL import Image
from ads.engine import collage as C, props as P
from ads.engine.render import Ad

A = lambda n: Image.open(os.path.join(HERE, 'assets', n))
ad = Ad(HERE); T = ad.cue
SLOTH = A('street_sloth.jpg') if os.path.exists(os.path.join(HERE, 'assets', 'street_sloth.jpg')) else A('thumb_sloth.jpg')

# ---- 1. hook: "Could an ad filmed in June 2025 still be a brand's biggest ad on Black Friday 2026?" -------------------
ad.add(C.sheet(760, 760, 'blue', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
ad.add(P.camera(380), 320, 540, 0.0, 'slap', rot=-3)                                                                   # first frame: colour, an object, the ad itself
ad.add(C.polaroid(SLOTH, 300, 'the ad', 3), 840, 1080, 0.08, 'drop', rot=7, z=3)                                       # the product, small
ad.add(P.calendar('JUNE', '2025'), 800, 400, T('June'), 'slap', rot=8, z=4)
ad.type('17 months later', 310, 900, T('still'), face='serif', size=58, paper_='card', rot=-2)
ad.word('BIGGEST', 330, 1060, T('biggest'), size=118, seed=4, rot=3)
ad.add(C.slip('ad by spend', 'poster', 60, 'ink', 'card', seed=5), 330, 1205, T('ad', 2), 'left', rot=-2, z=6)
ad.add(P.saletag('BLACK FRIDAY', 470), 770, 720, T('Black'), 'slap', rot=-5, z=5)
ad.add(C.stamp('2026', 'ochre', 104, 1), 600, 1310, T('2026'), 'slap', rot=-6, z=6)
ad.add(P.ring(410, 480), 840, 1080, T('Friday'), 'pop', z=7, sfx='scratch')

# ---- 2. history 1: "1970. Tootsie Pop airs a cartoon asking one question: how many licks?" --------------------------
ad.page(T('hist1') - .08, 'red', 'left')
rul, rx = P.ruler([1970, 1975, 2020, 2026])
ad.add(rul, 540, 300, T('hist1') + .1, 'right', z=1)
ad.add(P.marker(color='mustard'), 540 + rx[1970], 232, T('1970'), 'drop', z=3)
ad.add(C.stamp('1970', 'card', 150, 6), 250, 520, T('1970'), 'slap', rot=-7, z=3)
ad.type('the Tootsie Pop commercial', 720, 520, T('Tootsie'), face='serif', size=44, rot=2)
TVX, TVY = 700, 860; sdx, sdy = P.tv_screen(460)
ad.add(P.lollipop(180), 230, 900, T('Pop'), 'drop', rot=-8, z=3)
ad.add(P.tv(460), TVX, TVY, T('airs'), 'slap', rot=2, z=2)
ad.add(P.lollipop(110, seed=41, color='mustard'), TVX + sdx, TVY + sdy + 8, T('cartoon'), 'pop', rot=6, z=4)           # the cartoon, on the telly
ad.add(P.bubble('?', size=96), 440, 690, T('question'), 'pop', z=5)
ad.word('HOW MANY LICKS?', 540, 1215, T('how'), size=74, seed=7, rot=-2, per=.04, until=T('hist2') - .03)

# ---- 3. history 2: "Fifty years later, still on air." ----------------------------------------------------------------
ad.add(P.marker(color='mustard'), 540 + rx[2020], 232, T('Fifty') + .1, 'drop', z=3)
ad.word('50 YEARS', 540, 1215, T('Fifty'), size=130, seed=8, rot=2)
ad.add(C.stamp('STILL ON AIR', 'yellow', 96, 9), TVX - 30, TVY + 40, T('still', 2), 'slap', rot=-12, z=7)
ad.add(P.waves(220, color='card'), 985, 610, T('air', 2), 'pop', z=3)

# ---- 4. history 3: "1975. A tyre shop films a tyre going through its window. Guinness lists it as the longest-running TV ad."
ad.page(T('hist3') - .08, 'teal', 'right')
ad.add(rul, 540, 300, T('hist3') + .1, 'cut', z=1, sfx=None)
ad.add(P.marker(), 540 + rx[1975], 232, T('1975') + .1, 'drop', z=3)
ad.add(C.stamp('1975', 'card', 150, 12), 820, 520, T('1975'), 'slap', rot=7, z=3)
SX, SY = 360, 850; wdx, wdy = P.shop_window(620); smash = T('through') + .14
ad.add(P.shopfront(620), SX, SY, T('shop'), 'slap', rot=-2, z=2, until=smash)
ad.add(P.shopfront(620, broken=True), SX, SY, smash, 'cut', rot=-2, z=2, sfx='thud')
ad.add(P.camera(300), 890, 790, T('films'), 'slap', rot=5, z=3)
ad.add(P.tyre(230), 880, 1050, T('tyre', 2), 'right', z=4, until=smash)
ad.add(P.tyre(190, seed=44), SX + wdx + 6, SY + wdy + 4, smash, 'cut', rot=20, z=5, sfx='scratch')
ad.type('listed by Guinness World Records', 560, 1200, T('Guinness'), size=40, rot=-1, z=6, cps=50)
ad.add(C.stamp('LONGEST-RUNNING TV AD', 'yellow', 72, 13), 540, 1300, T('longest'), 'slap', rot=-3, z=7)

# ---- 5. villain: "Online, most ads burn out in weeks. Every Black Friday, brands scramble for new ones." --------------
ad.page(T('villain') + .02, 'coal', 'top', sfx='thud')
ad.add(C.slip('ONLINE', 'poster', 110, 'coal', 'card', seed=19), 540, 330, T('Online') + .14, 'slap', rot=-2, z=1)
half = T('Every') - .05
for i, x in enumerate((230, 540, 850)):
    dy = (0, -30, 10)[i]
    ad.add(P.phone(240, seed=50 + i, screen=('ochre', 'teal', 'blue')[i]), x, 790 + dy, T('most') + i * .1, 'slap', rot=(-6, 3, 7)[i], z=2 + i, until=half)
    ad.add(P.flame(150, seed=60 + i), x + 8, 590 + dy, T('burn') + i * .08, 'pop', z=6, until=half)
    ad.add(P.cross(210), x, 800 + dy, T('out') + i * .07, 'slap', z=8, sfx='scratch' if i == 0 else None, until=half)
    ad.add(P.calendar('WEEK', str(i + 1), w=190, seed=70 + i, color='ochre'), x, 1190, T('weeks') - .12 + i * .1, 'drop', rot=(4, -3, 5)[i], z=7, until=half)
ad.add(P.saletag('BLACK FRIDAY', 640), 540, 620, T('Black', 2), 'slap', rot=-4, z=3)
ad.add(C.stamp('NEW ADS NEEDED', 'yellow', 84, 21), 540, 870, T('scramble'), 'slap', rot=5, z=5)
for i in range(6):                                                                                                     # the scramble: six more of the same, briefed in a hurry
    ad.add(P.phone(250, seed=80 + i, screen=('ochre', 'teal', 'blue', 'mustard')[i % 4], tag='NEW'), 130 + i * 164, 1140 + (10, -14, 6, -8, 12, -4)[i], T('new') - .22 + i * .06, 'right',
           rot=(-8, 5, -3, 7, -5, 4)[i], z=10 + i, scale=.56, sfx='tick')

# ---- 6. why: "A street interview is a question and a stranger's answer, so it doesn't date." -------------------------
ad.page(T('why') - .06, 'mustard', 'right')
ad.add(C.sheet(880, 900, 'card', 21), 590, 760, T('why'), 'right', rot=3, z=-3, sfx=None)
ad.add(C.polaroid(A('street_koala.jpg'), 520, 'a Stradvert street ad', 22, crop=(0, 150, 480, 730)), 610, 770, T('street'), 'slap', rot=3, z=2)
ad.add(P.bubble('?', size=110), 230, 480, T('question', 2), 'pop', z=5)
ad.add(P.bubble('!', 'teal', 110, seed=23, flip=True), 930, 420, T('answer'), 'pop', z=5)
ad.add(P.calendar('DATE', '?', w=210, seed=24), 190, 1120, T('so'), 'drop', rot=-8, z=4)
ad.add(P.cross(210), 190, 1135, T("doesn't") + .1, 'slap', z=6, sfx='scratch')
ad.add(C.stamp("DOESN'T DATE", 'ink', 84, 25), 650, 1270, T('date') - .08, 'slap', rot=-4, z=7)

# ---- 7. product: "That's what Stradvert films." ---------------------------------------------------------------------
ad.page(T('product') - .06, 'coal', 'bottom')
ad.add(C.clipping(A('logo_card.png'), 820, 28, border=0, color='coal'), 540, 640, T('Stradvert'), 'slap', rot=-2, z=2, sfx='thud')   # the product, large
ad.add(C.slip('street interview ads', 'typeb', 50, 'yellow', 'ink', seed=29), 540, 1020, T('films', 2), 'pop', rot=2, z=3)

# ---- 8. proof: "For one client, two ads we filmed in 2025 were still the top two by spend in November 2026, ..." -----
ad.page(T('proof') - .06, 'card', 'right')
chart = A('pulse_nov_chart.jpg').crop((20, 0, 580, 510))                                                              # the first three bars as published: ours are the first two
ad.type("Pulse of Potential's ad dashboard, November 2026", 540, 250, T('proof') + .05, size=32, rot=-1, z=3, cps=60)
ad.add(C.clipping(chart, 640, 32, border=8), 390, 740, T('two'), 'left', rot=-1, z=2)
ad.add(C.slip('filmed\n2025', 'poster', 84, 'ink', 'card', seed=33, align='center'), 895, 530, T('filmed', 2), 'slap', rot=5, z=5)
ad.add(P.ring(410, 520), 362, 800, T('top'), 'pop', z=7, sfx='scratch')
ad.word('TOP 2', 885, 770, T('top'), size=78, seed=9, rot=-3)
ad.add(C.slip('by spend', 'typeb', 40, 'yellow', 'ink', seed=34), 895, 890, T('by'), 'pop', rot=2, z=6)
ad.add(C.clipping(A('pulse_nov_rows.jpg').crop((0, 0, 715, 216)), 840, 35, border=8), 520, 1145, T('spend'), 'left', rot=1, z=8)
ad.add(C.clipping(A('pulse_nov_dates.jpg'), 560, 36, border=6), 540, 340, T('November'), 'drop', rot=-1, z=4)
ad.add(C.slip('€85,390 behind these two in November', 'poster', 46, 'yellow', 'ink', seed=37), 540, 1305, T('2026', 2), 'slap', rot=-2, z=9)

# ---- 8b. "... and again over Black Friday weekend." / 9. "Nobody briefed them for the sale. Meta chose them." --------
ad.page(T('again') - .3, 'coal', 'bottom')
ad.word('AGAIN', 540, 300, T('again'), size=130, seed=11, rot=-2)
ad.add(P.saletag('BLACK FRIDAY', 520), 540, 500, T('Black', 3), 'slap', rot=-3, z=3)
ad.add(C.clipping(A('pulse_bfcm_dates.jpg'), 600, 41, border=6), 540, 665, T('Friday', 3) + .12, 'drop', rot=1, z=4)
ad.add(C.clipping(A('pulse_bfcm_rows.jpg').crop((0, 0, 665, 204)), 940, 42, border=8), 540, 855, T('weekend'), 'left', rot=-1, z=5)
ad.add(C.slip('€34,782 behind them in four days', 'poster', 50, 'yellow', 'ink', seed=43), 540, 1065, T('weekend') + .35, 'slap', rot=2, z=7)
ad.type('nobody briefed them for the sale', 540, 1170, T('Nobody'), size=40, rot=-1, z=6, cps=44)
ad.add(C.stamp('META CHOSE THEM', 'yellow', 92, 44), 540, 1290, T('chose'), 'slap', rot=-4, z=9, sfx='thud')

# ---- 10. offer: "Apply below for a free written concept in two working days: the question, four hooks and the angle." --
ad.page(T('offer') + .04, 'paper', 'left')
ad.add(C.clipping(A('logo_card.png'), 340, 41, border=0, color='coal'), 540, 320, T('offer') + .1, 'drop', rot=-2, z=1, sfx=None)
ad.add(P.arrow(130), 930, 1130, T('below'), 'drop', z=4)
ad.word('FREE', 540, 610, T('free'), size=180, seed=3, rot=-2)
ad.add(C.slip('written concept', 'serif', 78, 'card', 'ink', seed=42), 540, 785, T('written'), 'slap', rot=2, z=5)
ad.add(C.stamp('2 WORKING DAYS', 'ochre', 82, 43), 540, 935, T('two', 3), 'slap', rot=-5, z=6)
ad.type("1. the question we'd ask on the street", 500, 1060, T('question', 3), size=36, rot=-1, cps=46)
ad.type('2. four hooks', 500, 1135, T('four'), size=36, rot=1, cps=46)
ad.type("3. the angle we'd test first", 500, 1210, T('angle'), size=36, rot=-1, cps=46)
end = T('offer', end=True) + .35
ad.add(C.slip('sent after a 30 minute call\nfor brands spending £10,000+ a month on Meta', 'typeb', 30, 'ink', 'card', seed=44, align='center'), 540, 1296, end, 'pop', rot=1, z=6)
ad.add(C.slip('stradvert.org/apply', 'poster', 84, 'yellow', 'ink', pad=(40, 22), seed=45), 540, 1452, end + .15, 'slap', rot=-2, z=8, sfx='thud')

ad.captions()

SCENES = dict(first=0.2, hook=T('2026') + .18, hist1=T('licks') + .2, hist2=T('air', 2) + .1, hist3_a=T('tyre', 2) + .2, hist3=T('TV') + .5, villain_a=T('weeks') + .35, villain_b=T('ones') + .3,
              why=T('date') + .2, product=T('films', 2) + .5, proof_a=T('2026', 2) + .45, proof_b=T('weekend') + .7, proof2=T('them', 2) + .35, offer=T('angle') + .3, end=ad.dur - .35)

if __name__ == '__main__':
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    ad.save_marks(start=T('hist1'), dark0=T('villain'), dark1=T('why'), bright=T('product'), scenes=SCENES)
    if sys.argv[1:2] == ['marks']: sys.exit(0)
    if sys.argv[1:2] == ['stills']:
        for k, t in SCENES.items(): ad.still(t, os.path.join(out, f'still_{k}.jpg'), 1.0 if len(sys.argv) > 2 else .5); print(k, round(t, 2))
    else:
        print('rendering', round(ad.dur, 2), 's'); ad.render(os.path.join(out, 'picture.mp4'))
