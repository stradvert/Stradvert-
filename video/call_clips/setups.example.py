# setups.example.py : the camera set-ups in one recording. Copy to setups.py and measure each one (peek.py <seconds>
# prints the face box over a ruler). A spec carries them as SPEC['setups'].
#   rng    seconds of the recording the set-up covers
#   win    height of the window in source rows, for each shape (sq 1080x1080, v 1080x1920, w 1920x1080)
#   off    window centre minus face centre, in source px
#   grade  the fix for this set-up, before the shared finish
#   punch  the zoom on every second piece (1.1 if left out)
SETUPS = {
    'A': dict(rng=(0, 600), win={'sq': 940, 'v': 1080, 'w': 1010}, off={'sq': (40, 5), 'v': (10, 70), 'w': (250, 80)},
              grade=dict(black=6, white=250, gamma=1.0, sat=1.04, temp=0)),
    'B': dict(rng=(600, 1e9), win={'sq': 760, 'v': 1000, 'w': 900}, off={'sq': (-40, 40), 'v': (0, 150), 'w': (-200, 80)},
              grade=dict(black=26, white=236, gamma=0.92, sat=1.12, temp=6), punch=1.16),   # a backlit set-up: lifted
}
