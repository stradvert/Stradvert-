# music_plan_theme.example.py : a whole long form on one score (copy into the project folder as music_plan_<score>.py).
# One theme for the hook and for every montage cut on the beat, so it comes back like a theme. Under the asks: a quiet bed for each
# chapter, and the sneaky cue under a run of no's, cut dead by each yes. Every track is levelled on what a phone plays, ducked under
# every voice (DUCK in mp_common.py), and needs its credit line in the description.
# The ids are the cut list's own: a montage's first piece (TR1), an ask (B6), a line (L-12).
from mp_common import *
BT, B0 = 0.4689, 66.115                      # the theme: seconds a beat, and one beat's place in the file (beatgrid.py)
th = lambda a, target, near: f"file:theme.mp3@{off_for(a, target, BT, B0, near):.3f}"       # start so a beat lands on target's first cut
REGIONS = [
    (th('N1', 'TR1', 8.0), 'N1@s', 'MIC@s+0.25', 'ring', 1.25),                # the hook and the trip, stopping for a beat of natural sound
    ('impact', 'TITLE@s+0.3', 'TITLE@e+0.6', 'ring'),
    ('file:bed_day_one.mp3@0.5', 'L-12@s', 'RG1@s+0.1', 'ring', 1.0),           # under the first run of asks
    (th('RG1', 'RG1', 60.0), 'RG1@s', 'BK@s+0.1', 'cut', 1.25),                # the theme's loud section on a montage, cut dead by a gag
    ('file:sneaky.mp3@0.4', 'L-15@s', f"B6@s+{yes_in('B6') - 0.12:.2f}", 'cut', 1.2),   # the run of no's, cut dead by the yes
    ('file:sneaky.mp3@58.0', 'B7@s', f"B11@s+{yes_in('B11') - 0.12:.2f}", 'cut', 1.2),
    ('file:bed_lesson.mp3@0.0', 'L-21@s', 'L-31@e', 'fade', 1.1),               # space under his lines
    (f"file:theme.mp3@{191.0 - (t_of('END', end=True) - t_of('L-31b')) - 0.6:.3f}", 'L-31b@s', 'END@e', 'ring', 1.2),   # the track's own ending lands on the end card
]
LABELS = [('MUSIC B: "Theme" (what it is like)', 'N1@s', 'MIC@s')]              # for mux_aud.py: what is playing, and from where to where
