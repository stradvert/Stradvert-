# music_plan.py (draft 4): where each cue plays and how loud things sit. Edges are 'ID@s' or 'ID@e' (start or end of a piece,
# line or group), 'yes2' (the second yes on the counter) or 'ev:error:1' (the first cue of that kind), plus an offset in seconds.
# His note on draft 3: the intro music was cheesy. It should build, be funny in the right moments, and sound like a polyphonic ringtone.
GAIN = {'sync': 0.17, 'voice': 0.24, 'vo': 0.62, 'title': 0.9, 'nat': 0.42, 'freeze': 0.0}     # music level under each kind of piece (voice = a recorded voiceover line)
CUE_GAIN = {'build': 1.25, 'hold': 1.0, 'theme': 0.9, 'sneak': 0.9, 'happy': 0.9, 'soft': 0.95}
MUSIC_GAIN = 1.0
FX_GAIN = 0.62
REGIONS = [
    ('build', 'VO-H1@s+1.0', 'VO-H4@s', 'hit'),              # the hook: a build under the search and the run of no's
    ('hold', 'VO-H4@s', 'HY@s', 'cut'),                      # one hit, then suspense under "one video beat every other one"
    ('theme', 'TITLE@s+0.35', 'ev:error:1', 'cut'),          # the tune arrives with the title, cut off by the error box
    ('soft', 'VO-03.2@s', 'VO-10@e', 'fade'),
    ('happy', 'VO-11@s', 'VO-14@e', 'fade'),
    ('soft', 'VO-16@s', 'S7@s', 'cut'),
    ('sneak', 'VO-18@s', 'VO-19@e', 'fade'),
    ('sneak', 'VO-20@s', 'yes1', 'cut'),                     # the hunt, cut by the first yes
    ('happy', 'Y1b@s', 'GREAT@s', 'fade'),
    ('sneak', 'VO-23@s', 'yes2', 'cut'),
    ('happy', 'yes2+0.9', 'CLIP@e', 'fade'),
    ('sneak', 'N18@s', 'yes3', 'cut'),
    ('theme', 'VO-24@s', 'SIX@s', 'fade'),                   # the wall of tiles
    ('happy', 'VO-25@s', 'VO-27@e', 'fade'),
    ('happy', 'VO-28@s', 'ROYAL@s', 'cut'),                  # cut by the question he does not answer
    ('soft', 'VO-29@s', 'VO-30@e', 'fade'),
    ('hold', 'VO-35@s', 'WINNER@s', 'cut'),                  # the pick, then the winner plays with its own sound
    ('soft', 'VO-36@s', 'END@s', 'fade'),
    ('theme', 'END@s', 'END@e', 'fade'),
]


def extra(P, EV, when):
    return []
