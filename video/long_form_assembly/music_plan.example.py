# music_plan.py (draft 5): where each cue plays and how loud things sit. Edges are 'ID@s' or 'ID@e' (start or end of a piece,
# line or group), 'yes2' (the second yes on the counter) or 'ev:error:1' (the first cue of that kind), plus an offset in seconds.
# His notes on draft 4: the tune was cheesy and killed the video, the effects are good, the cue under the run of no's suits it,
# and the hook needs tension. So: no tune anywhere. Tension under the hook, one hit on the title, the hunt cue under each run
# of no's, and a suspense bed into the reveal. Everything else is voice, natural sound and effects.
# A real track can stand in for any cue: put the file in music/ and name the cue 'file:<name>@<seconds into it>'.
# The ringtone cues of draft 4 (build, hold, theme, happy, soft in ring.py) still exist. He did not like them: ask before using one.
GAIN = {'sync': 0.20, 'voice': 0.30, 'vo': 0.62, 'title': 1.0, 'nat': 0.42, 'freeze': 0.0}     # music level under each kind of piece (voice = a recorded voiceover line)
CUE_GAIN = {'tension': 1.25, 'impact': 1.2, 'suspense': 1.2, 'sneak': 0.9}
HP = {'tension': 45, 'impact': 30, 'suspense': 45}          # these keep their low end (the others are cut at 240 Hz)
MUSIC_GAIN = 1.0
FX_GAIN = 0.62
REGIONS = [
    ('tension', 'VO-H1@s+0.6', 'COMING@s', 'cut'),           # the hook: builds under the tease, dead at the pause
    ('impact', 'TITLE@s+0.05', 'TITLE@e+0.6', 'ring'),       # one hit on the title
    ('sneak', 'VO-20@s', 'yes1', 'cut'),                     # the hunt, cut by the first yes
    ('sneak', 'VO-23@s', 'yes2', 'cut'),
    ('sneak', 'N18@s', 'yes3', 'cut'),
    ('suspense', 'VO-30@s', 'WINNER@s', 'cut'),              # held until the winner plays with its own sound
]


def extra(P, EV, when):
    return []
