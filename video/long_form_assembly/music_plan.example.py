# music_plan.py: where each cue plays and how loud things sit. Edges are 'ID@s' or 'ID@e' (start or end of a piece, line or group),
# 'yes2' (the second yes on the counter) or 'ev:error:1' (the first cue of that kind), plus an offset in seconds.
GAIN = {'sync': 0.20, 'vo': 0.72, 'title': 1.0, 'nat': 0.5, 'freeze': 0.0}     # music level under each kind of piece
CUE_GAIN = {'keygen': 0.8, 'sneaky': 1.0, 'bounce': 1.0, 'chill': 1.0}
MUSIC_GAIN = 1.0
FX_GAIN = 0.62
REGIONS = [
    ('sneaky', 'VO-H2@s', 'HY@s', 'cut'),                    # the hook creeps under the run of no's, then stops for the one yes
    ('keygen', 'TITLE@s+0.35', 'ev:error:1', 'cut'),         # title and the old desktop, cut off by the error box
    ('chill', 'VO-03.2@s', 'VO-10@e', 'fade'),
    ('bounce', 'VO-11@s', 'VO-14@e', 'fade'),
    ('chill', 'VO-16@s', 'S7@s', 'cut'),
    ('sneaky', 'VO-18@s', 'VO-19@e', 'fade'),
    ('sneaky', 'VO-20@s', 'yes2', 'cut'),                    # the hunt, cut by the first yes (yes1 is the one in the hook)
    ('bounce', 'Y1b@s', 'GREAT@s', 'fade'),
    ('sneaky', 'VO-23@s', 'yes3', 'cut'),
    ('bounce', 'yes3+0.9', 'CLIP@e', 'fade'),
    ('sneaky', 'N18@s', 'yes4', 'cut'),
    ('keygen', 'VO-24@s', 'SIX@s', 'fade'),                  # the wall of tiles
    ('bounce', 'VO-25@s', 'VO-27@e', 'fade'),
    ('bounce', 'VO-28@s', 'ROYAL@s', 'cut'),                 # cut by the question he does not answer
    ('chill', 'VO-29@s', 'END@s', 'fade'),
    ('keygen', 'END@s', 'END@e', 'fade'),
]


def extra(P, EV, when):
    return []
