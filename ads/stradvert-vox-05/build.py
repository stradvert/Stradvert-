"""Stradvert collage ads, angle 05: "we give you the account". A 1975 taste test that let strangers find out for themselves,
agency numbers that even the writers reviewing the category could not verify, then what Stradvert did instead: published
two clients' ad accounts, with the spend, the return and the ads that were switched off.
One body, three hooks (script.json "hooks": a, b, c).

    python ads/engine/variants.py ads/stradvert-vox-05        script.json -> a/ b/ c/, one ad folder per hook
    python ads/engine/vo.py full ads/stradvert-vox-05/a       the voice (the body is read once and shared by all three)
    python ads/stradvert-vox-05/build.py a stills             one frame at the busiest moment of each scene: look before rendering
    python ads/stradvert-vox-05/build.py a                    render a/out/picture.mp4, then mix.py adds the sound

History props are drawn in code: plain cups, no brand marks. The campaign is named on a typed slip. The claims on the
villain page are generic on purpose: no other agency is named and none of their figures is quoted. Everything about
Stradvert is real: every dashboard piece is a crop of a screenshot published on stradvert.org/proof (Real Mad Honey and
Pulse of Potential, with the clients' permission), in euros as the dashboards show them.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from ads.engine import collage as C, props as P
from ads import stradvert as S

ad, HOOK, T, B, A = S.open_variant(HERE)
ACCOUNT = A('motion_account.jpg').crop((395, 0, 1556, 105))                                                            # ROAS, revenue and ad spend, as the dashboard shows them
SCREENS = ('ochre', 'teal', 'blue', 'mustard')


# ---- 1. the hook: three ways in --------------------------------------------------------------------------------------
def the_face():
    """A street ad, small, in every hook: the face is there from frame 0. Anything lettered beside it must end left of x 650."""
    ad.add(C.polaroid(A('street_rmh_a.jpg'), 330, 'one of the ads', 3), 835, 1070, 0.0, 'slap', rot=7, z=3, sfx=None)


def hook_a():   # "Why would an ad agency publish its own clients' ad accounts for anyone to check?"
    ad.add(C.sheet(760, 760, 'teal', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(C.clipping(A('pulse_koala_row.jpg'), 600, 31, border=8), 330, 640, 0.0, 'cut', rot=-5, z=0, sfx=None)          # first frame: colour, a real account row under a magnifying glass, a face
    ad.add(P.magnifier(360), 420, 500, 0.0, 'slap', rot=-4, z=2)
    the_face()
    ad.add(P.bubble('?', size=90), 640, 800, T('would'), 'pop', z=6)
    ad.add(C.stamp('PUBLISHED', 'ochre', 104, 1), 780, 380, T('publish'), 'slap', rot=7, z=4)
    ad.type("its own clients' ad accounts", 320, 960, T('clients'), face='serif', size=42, paper_='card', rot=-2, cps=50)
    ad.word('ANYONE', 318, 1110, T('anyone'), size=98, seed=4, rot=3, per=.05)
    ad.add(C.slip('can check', 'poster', 64, 'ink', 'card', seed=5), 330, 1255, T('check'), 'left', rot=-2, z=6)
    return T('check') + .5


def hook_b():   # "Why couldn't the writers who ranked street interview agencies verify most of the numbers they were given?"
    ad.add(C.sheet(760, 760, 'red', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.newspaper(400, masthead='THE ROUNDUP', headline='BEST AGENCIES'), 320, 550, 0.0, 'slap', rot=-4)          # first frame: colour, an object, a face
    the_face()
    ad.add(C.stamp('RANKED', 'ink', 104, 1), 800, 340, T('ranked'), 'slap', rot=6, z=4)
    ad.add(P.magnifier(250), 790, 610, T('verify') - .15, 'slap', rot=-6, z=5)
    ad.add(P.cross(210), 780, 600, T('verify') + .12, 'slap', z=8, sfx='scratch')
    ad.type('four industry roundups, 2026', 345, 915, T('writers'), size=30, rot=-1, z=4, cps=60)
    ad.word('MOST', 322, 1040, T('most'), size=124, seed=4, rot=3, per=.06)
    ad.add(C.slip('of the numbers', 'poster', 60, 'ink', 'card', seed=5), 330, 1175, T('numbers'), 'left', rot=-2, z=6)
    ad.add(C.stamp('NOT VERIFIED', 'red', 80, 6), 330, 1290, T('given') - .25, 'slap', rot=-5, z=7)
    return T('given') + .5


def hook_c():   # "Could a taste test from 1975 explain why we publish our clients' ad accounts?"
    ad.add(C.sheet(760, 760, 'mustard', 2), 330, 560, 0.0, 'cut', rot=-5, z=-5, sfx=None)
    ad.add(P.table(520, 60), 330, 730, 0.0, 'cut', rot=-3, z=0, sfx=None)                                              # first frame: colour, two plain cups, a face
    ad.add(P.cup('?', 'white', 190), 230, 580, 0.0, 'slap', rot=-3, z=1)
    ad.add(P.cup('?', 'card', 190, seed=15), 440, 570, 0.0, 'cut', rot=-3, z=1, sfx=None)
    the_face()
    ad.add(C.stamp('TASTE TEST', 'red', 84, 1), 330, 320, T('taste'), 'slap', rot=-6, z=4)
    ad.add(C.stamp('1975', 'ochre', 150, 2), 810, 420, T('1975'), 'slap', rot=7, z=4)
    ad.add(P.bubble('?', size=90), 640, 800, T('explain'), 'pop', z=6)
    ad.word('PUBLISH', 318, 1010, T('publish'), size=94, seed=4, rot=3, per=.05)
    ad.add(C.slip("our clients' ad accounts", 'poster', 50, 'ink', 'card', seed=5), 325, 1150, T('clients'), 'left', rot=-2, z=6)
    ad.add(C.clipping(A('pulse_koala_row.jpg'), 540, 31, border=8), 330, 1285, T('accounts'), 'left', rot=1, z=7)
    return T('accounts') + .65


hook_t = dict(a=hook_a, b=hook_b, c=hook_c)[HOOK]()

# ---- 2. history 1: "Back in 1975, Pepsi was far behind in Dallas, so instead of claiming it tasted better, ..." -------
ad.page(T('hist1') - .08, 'sky', 'left')
rul, rx = P.ruler([1975, 1983, 2026])
ad.add(rul, 540, 300, T('hist1') + .1, 'right', z=1)
ad.add(P.marker(), 540 + rx[1975], 232, B('1975'), 'drop', z=3)
ad.add(C.stamp('1975', 'blue', 150, 12), 250, 520, B('1975'), 'slap', rot=-7, z=3)
ad.type('the Pepsi Challenge', 720, 520, B('Pepsi'), face='serif', size=54, rot=2, cps=40)
ad.add(P.bar(110, 330, 'grey', seed=13), 250, 880, B('far') - .1, 'up', z=2)
ad.add(P.bar(110, 70, 'blue', seed=14), 400, 1010, B('far'), 'up', z=2)
ad.add(C.slip('far behind', 'typeb', 40, 'yellow', 'ink', seed=15), 330, 1110, B('behind'), 'pop', rot=-2, z=5)
ad.add(P.texas(340, pin=(.69, .40)), 760, 860, B('Dallas') - .1, 'slap', rot=4, z=2)
ad.add(C.stamp('DALLAS', 'card', 96, 16, sub='TEXAS'), 760, 1100, B('Dallas'), 'slap', rot=-5, z=4)
ad.add(P.bubble('BETTER!', 'card', 64, seed=17), 520, 720, B('claiming'), 'pop', z=6)
ad.add(P.cross(200), 520, 700, B('better'), 'slap', z=8, sfx='scratch')

# ---- 3. "... it set up tables where strangers could find out for themselves." ----------------------------------------
TAB = B('set') - .16
ad.page(TAB, 'ochre', 'right')
ad.add(rul, 540, 300, TAB + .12, 'cut', z=1, sfx=None)
ad.add(P.marker(), 540 + rx[1975], 232, TAB + .12, 'cut', z=3, sfx=None)
ad.add(P.table(700, 64), 540, 1120, B('tables') - .1, 'down', z=3)
ad.add(P.cup('?', 'white', 180), 440, 995, B('tables'), 'drop', z=4)
ad.add(P.cup('?', 'card', 180, seed=15), 650, 995, B('tables') + .14, 'drop', z=4)
ad.type('tables in shopping malls', 540, 1290, B('tables') + .3, size=38, rot=-1, z=6, cps=50)
ad.add(P.walker('coal', 160, seed=18, bag=True), 170, 930, B('strangers'), 'left', z=2)
ad.add(P.walker('teal', 150, seed=19, flip=True), 930, 940, B('strangers') + .14, 'right', z=2)
ad.add(C.stamp('FIND OUT YOURSELF', 'card', 84, 20), 540, 520, B('find') - .05, 'slap', rot=-4, z=6)
ad.add(C.stamp('BLIND', 'card', 76, 16, sub='TASTE TEST'), 545, 720, B('themselves') - .1, 'slap', rot=8, z=5)

# ---- 4. history 2: "Then it put their reactions on television, and the campaign ran for eight years." ----------------
H2 = lambda w, n=1: B(w, n, after=T('hist2') - .01)
ad.page(T('hist2') - .08, 'teal', 'left')
ad.add(rul, 540, 300, T('hist2') + .1, 'cut', z=1, sfx=None)
sdx, sdy = P.tv_screen(460)
ad.add(P.bubble('!', 'mustard', 90, seed=21, flip=True), 800, 640, H2('reactions'), 'pop', z=5)
ad.add(P.tv(460), 380, 830, H2('television') - .12, 'slap', rot=-3, z=2)
ad.add(P.cup('?', 'white', 120, seed=22), 380 + sdx, 830 + sdy, H2('television') + .1, 'pop', z=4, sfx=None)
ad.add(C.stamp('ON TV', 'card', 96, 23), 250, 520, H2('television'), 'slap', rot=-7, z=3)
ad.add(C.slip('the campaign ran', 'poster', 60, 'ink', 'card', seed=24), 780, 900, H2('campaign'), 'slap', rot=3, z=6)
ad.add(P.marker(color='blue'), 540 + rx[1983], 232, H2('eight'), 'drop', z=3)
ad.word('8 YEARS', 560, 1220, H2('eight'), size=128, seed=8, rot=-2, per=.05, z=7)
ad.type('1975 to 1983', 800, 1050, H2('years'), size=40, rot=1, z=6, cps=40)

# ---- 5. villain: "Most agency numbers are still taken on trust. When writers reviewed street interview agencies, they
#          couldn't verify most of the figures they were given, ours included." -----------------------------------------
V = lambda w, n=1: B(w, n, after=T('villain') - .01)
ad.page(T('villain') + .02, 'coal', 'top', sfx='thud')
CLAIMS = (('MILLIONS OF VIEWS', 300, 450, -5, 'card'), ('THOUSANDS OF ADS', 770, 520, 4, 'mustard'), ('MILLIONS GENERATED', 320, 660, 3, 'sky'), ('HUNDREDS OF BRANDS', 760, 730, -4, 'card'))
for i, (txt, x, y, r, col) in enumerate(CLAIMS):                                                                       # the kind of number every agency quotes: nobody's in particular
    ad.add(C.slip(txt, 'poster', 54, col, 'ink', seed=30 + i), x, y, V('numbers') - .25 + i * .11, 'slap', rot=r, z=2 + i)
ad.add(C.stamp('TAKEN ON TRUST', 'card', 88, 34), 540, 300, V('taken') - .05, 'slap', rot=-3, z=8)
ad.add(P.newspaper(300, masthead='THE ROUNDUP', headline='BEST AGENCIES'), 210, 1040, V('writers'), 'slap', rot=-6, z=6)
ad.type('four industry roundups, 2026', 640, 900, V('reviewed'), size=32, rot=1, z=7, cps=60)
ad.add(P.magnifier(250), 520, 1090, V('verify') - .15, 'slap', rot=-5, z=9)
for i, (txt, x, y, r, col) in enumerate(CLAIMS): ad.add(C.stamp('NOT VERIFIED', 'red', 46, 40 + i), x + 60, y + 44, V('verify') + .1 + i * .09, 'slap', rot=-r - 4, z=10 + i, sfx='thud' if i == 0 else 'tick')
ad.add(C.clipping(A('logo_card.png'), 250, 45, border=0, color='coal'), 850, 1110, V('ours') - .1, 'slap', rot=4, z=14)
ad.add(C.stamp('OURS TOO', 'red', 70, 46), 840, 1260, V('included') - .1, 'slap', rot=-6, z=15, sfx='thud')

# ---- 6. product + proof: "So Stradvert found another way. We published the accounts instead: real screenshots from two clients,
#          showing the spend, the return, and the ads that got switched off." -------------------------------------------
PD = lambda w, n=1: B(w, n, after=T('product') - .01)
PR = lambda w, n=1: B(w, n, after=T('proof') - .01)
S.product(ad, A, T('product') - .06, PD('Stradvert'), PD('found'))
PROOF = T('proof') - .1
ad.page(PROOF, 'card', 'right')
ad.add(C.stamp('PUBLISHED', 'ochre', 110, 51), 370, 290, PR('published'), 'slap', rot=-4, z=3)
ad.type('stradvert.org/proof', 800, 300, PR('instead'), size=34, rot=2, z=4, cps=60)
ad.add(C.clipping(ACCOUNT, 980, 52, border=8), 540, 480, PR('real'), 'left', rot=1, z=2)
ad.add(C.slip('Real Mad Honey, last 365 days', 'typeb', 30, 'ink', 'card', seed=53), 330, 580, PR('real') + .2, 'pop', rot=-1, z=5)
ad.add(C.clipping(A('pulse_koala_row.jpg'), 920, 54, border=8), 540, 790, PR('two'), 'right', rot=-1, z=2)
ad.add(C.slip('Pulse of Potential, one shoot', 'typeb', 30, 'ink', 'card', seed=55), 740, 945, PR('two') + .2, 'pop', rot=1, z=5)
ad.add(P.ring(320, 110), 866, 492, PR('spend'), 'pop', z=8, sfx='scratch')
ad.add(P.ring(280, 115), 700, 836, PR('spend') + .14, 'pop', z=8, sfx=None)
ad.add(P.ring(190, 100), 165, 486, PR('return'), 'pop', z=8, sfx='scratch')
ad.add(P.ring(170, 115), 866, 832, PR('return') + .14, 'pop', z=8, sfx=None)
ROW = [(105 + i * 79, 1110) for i in range(12)]
for i, (gx, gy) in enumerate(ROW): ad.add(P.phone(250, seed=30 + i, screen=SCREENS[i % 4]), gx, gy, PR('ads') - .15 + i * .03, 'pop', rot=(-5, 4, -3, 5)[i % 4], z=3, scale=.3, sfx='tick' if i % 4 == 0 else None)
for k, i in enumerate((0, 2, 3, 5, 7, 8, 10)): ad.add(P.cross(100), ROW[i][0], ROW[i][1], PR('switched') + k * .06, 'slap', z=7, sfx='scratch' if k == 0 else 'tick')
ad.add(C.slip('7 of 12 switched off', 'poster', 56, 'ink', 'card', seed=56), 540, 1285, PR('off') - .1, 'slap', rot=-2, z=9)

# ---- 7. "Every agency gives you a number. We give you the account." --------------------------------------------------
P2 = lambda w, n=1: B(w, n, after=T('proof2') - .01)
ad.page(T('proof2') - .08, 'coal', 'bottom')
ad.add(C.slip('every agency gives you', 'typeb', 40, 'card', 'ink', seed=57), 540, 280, P2('Every'), 'pop', rot=-1, z=3)
ad.add(C.slip('A NUMBER', 'poster', 130, 'card', 'ink', seed=58), 540, 440, P2('number') - .1, 'slap', rot=-3, z=4, sfx='thud')
ad.add(C.slip('we give you', 'typeb', 40, 'yellow', 'ink', seed=59), 540, 630, P2('We'), 'pop', rot=1, z=3)
ad.add(C.clipping(A('motion_rmh603.jpg'), 300, 60, border=8), 240, 930, P2('account') - .3, 'left', rot=-3, z=5)
ad.add(C.clipping(A('pulse_koala_row.jpg'), 600, 61, border=8), 730, 790, P2('account') - .2, 'right', rot=2, z=6)
ad.add(C.clipping(ACCOUNT, 600, 62, border=8), 730, 940, P2('account') - .1, 'right', rot=-1, z=7)
ad.add(C.clipping(A('pulse_nov_rows.jpg'), 600, 63, border=8), 730, 1060, P2('account'), 'right', rot=1, z=8)
ad.word('THE ACCOUNT', 540, 1265, P2('account'), size=96, seed=12, rot=-2, per=.04, z=10)

# ---- 8. offer --------------------------------------------------------------------------------------------------------
end = S.offer(ad, A, T, B)

SCENES = dict(first=0.2, hook=hook_t, hist1_a=TAB - .04, hist1_b=T('hist1', end=True) + .15, hist2=T('hist2', end=True) + .15, villain_a=V('writers') - .1, villain_b=T('villain', end=True) + .15,
              product=PROOF - .04, proof=T('proof', end=True) + .15, proof2=T('proof2', end=True) + .25, offer=T('offer', end=True) + .1, end=end + .9)

if __name__ == '__main__':
    S.finish(ad, HERE, HOOK, SCENES, start=T('hist1'), bright=T('product'))
