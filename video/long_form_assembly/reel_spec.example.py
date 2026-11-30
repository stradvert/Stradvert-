# reel_spec.py (lives in the project folder): the cut of the promo reel. It runs inside promo_reel.py, so it can call
#   sync(start, end, [(word, start), ...], hit=(source time, 'no' or 'yes'), groups=[words on each caption line],
#        bleep=(from, to), crop=(zoom, centre x, centre y), subs=[(frames, picture time, crop), ...], lift=[(from, to, gain)],
#        stamp=(x, y))
#   vo_shots('<voiceover line id>', [(source, start, {options}), ...], cut=seconds)     options: hit, nat, dark, counter, mosaic, crop
#   add(kind=..., ...)                                                                   a held frame or the end card
# Times are seconds on the vertical raw. Get word times by transcribing each walk-up on its own few seconds (tight times),
# and read the level of the sound around each cut so it lands in a pause.
# cut= ends a recorded line early: end it on one of his pauses. Nothing here may resolve what the long form holds back.
# Every number on screen is one he says. Every hook has to exist in the footage, word for word.
#
# What he asked for after the first, one minute version: the hook was weak, so give variations, and make it thirty seconds,
# shorter cuts, fast and almost chaotic. Then: the best hooks have both people in shot, just walking up to a stranger, and one
# version can be his question cut across different walk-ups. So: one body, three first-four-seconds, picked with VARIANT=A|B|C,
# and every one opens on a walk-up with him and the stranger both in frame.
#   A  his question, heard once, while the picture jumps across walk-ups on his words. Then three no's
#   B  one walk-up from start to finish: the ask, the brush-off, his look
#   C  the walk-up that goes well, with its gag
# Before building: pull a strip of frames for every ask in the raw (two seconds before to four after) and pick the ones where
# the stranger is in frame. People are small in a wide walk-up, so crop in on the pair.
KINDS = ['no'] * 4 + ['yes']                                   # the asks of the count, in order
OUT = B + f'/reel_{VARIANT}/promo_30s_walkup_{VARIANT}.mp4'
MUSIC = {'first': ('track.mp3', 28, 1.0), 'second': ('track.mp3', 87, 1.0)}
CHAOS = True
SRC['B'] = B + '/ext/winner.mp4'                               # the posted video that won, shown pixelated
CHANNEL = dict(name='His Name', handle='@handle', avatar='reel/yt/avatar_crop.png', thumb='reel/yt/thumb_crop.png',
               title=('First line of the title', 'Second line'))          # cut both pictures out of his screenshot of the channel page
COMMENT_WORD = 'LINK'                                          # only once he has said which word he will answer

# every no has the stranger in the picture: (the moment the X lands, the crop that holds the pair)
NOPE = {'N1': (110.62, (1.15, 540, 1230)), 'N2': (241.42, (1.15, 650, 1250)), 'N3': (316.10, (1.10, 500, 1150)), 'N4': (364.45, (1.20, 650, 1190)),
        'N5': (445.15, (1.15, 650, 1190)), 'N6': (469.75, (1.25, 560, 1150))}


def NO(key, pre=0.25):
    th, crop = NOPE[key]
    return ('V', th - pre, {'hit': (pre, 'no'), 'nat': 0.30, 'crop': crop})


def hook_line(keys, cut=3.95):
    """his first line over a run of no's. The question has just been asked on camera, so the line stops before it"""
    vo_shots('VO-H1', [NO(k) for k in keys], cut=cut)


def tease():
    """the question, then the answer held behind a censor tone on a frozen frame"""
    global HOLD
    sync(502.00, 505.00, [('So', 502.10), ('what', 502.30), ('was', 502.55), ('it?', 502.80)], groups=[4])
    HOLD = add(kind='freeze', mode='freeze', src='V', t0=504.97, n=38)     # the last frame before he answers


def body():
    # a stranger's quiet line next to his loud one is lifted so it is heard over the music
    sync(600.0, 602.7, [('Is', 600.1), ('it', 600.3), ('the', 600.5), ('other', 600.8), ('one?', 601.2), ('Close', 601.9), ('though.', 602.3)], groups=[5, 2],
         lift=[(600.02, 601.70, 4.0)])
    vo_shots('VO-24', [('V', 700.0, {'dark': 0.5, 'counter': True})], cut=3.45, cy=1330)
    tease()
    vo_shots('VO-H4', [('B', 6.0, {'mosaic': True})], cut=4.28, cy=1000, tail=0.2)


if VARIANT == 'A':                                             # one take of the question, five walk-ups under it
    sync(361.12, 362.08, [('Excuse', 361.22), ('me,', 361.40), ('guys,', 361.58)], groups=[3],
         subs=[(14, 239.00, (1.25, 540, 1250)), (None, 442.45, (1.30, 500, 1200))])
    sync(362.30, 363.82, [('do', 362.36), ('you', 362.50), ('remember', 362.70), ('it?', 363.08)], groups=[4],
         subs=[(13, 468.75, (1.40, 386, 1160)), (11, 808.45, (1.30, 500, 1270)), (None, 156.45, (1.20, 560, 1250))])
    sync(241.26, 241.80, [('Sorry.', 241.38)], hit=(241.42, 'no'), crop=(1.15, 650, 1250))
    sync(110.50, 110.90, [('No?', 110.60)], hit=(110.62, 'no'), crop=(1.15, 540, 1230))
    sync(315.74, 316.93, [('No,', 315.84), ('I', 316.30), ('do', 316.42), ('not.', 316.68)], hit=(315.98, 'no'), crop=(1.10, 500, 1150))
    hook_line(['N6', 'N4', 'N5'])
elif VARIANT == 'B':                                           # one walk-up, start to finish
    sync(238.96, 242.60, [('Hello.', 239.06), ('Do', 239.36), ('you', 239.50), ('remember', 239.62), ('it?', 240.20), ('Sorry.', 241.38)], groups=[1, 4, 1],
         hit=(241.42, 'no'), crop=(1.20, 640, 1250), lift=[(241.27, 241.86, 3.6)])
    hook_line(['N1', 'N3', 'N6', 'N4', 'N5'])
else:                                                          # the walk-up that goes well
    sync(804.64, 805.84, [('Do', 804.74), ('you', 804.80), ('remember', 804.88), ('it?', 805.16)], groups=[4], crop=(1.40, 480, 1230))
    sync(808.40, 810.96, [('You', 808.48), ('remember', 808.56), ('it?', 808.76), ('Good.', 809.40)], groups=[3, 1],
         hit=(809.46, 'yes'), crop=(1.20, 450, 1250), stamp=(830, 500))
    hook_line(['N2', 'N1', 'N3', 'N6', 'N4'])
body()
CARD = add(kind='card', mode='card', src=None, t0=0, n=96)
CARD_SPEED = 0.6                                               # the card builds faster in a short cut
