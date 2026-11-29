# reel_spec.py (lives in the project folder): the cut of the promo reel. It runs inside promo_reel.py, so it can call
#   sync(start, end, [(word, start, end), ...], hit=(source time, 'no' or 'yes'), groups=[words on each caption line])
#   vo_shots('<voiceover line id>', [(source, start, {options}), ...])     options: hit, nat, dark, counter, mosaic
#   add(kind=..., ...)                                                      a held frame or the end card
# Times are seconds on the vertical raw. Word times come from the long form's caption file, mapped back to the source.
# The order that worked: a real ask with its sound (his face and the premise inside three seconds, then the X), his first
# line over more asks, who he is, one yes and the question with the answer held back, the count, the winner hidden, the card.
# Nothing here may resolve what the long form holds back. Every number on screen is one he says.
KINDS = ['no'] * 4 + ['yes']                                   # the asks of the count, in order
OUT = B + '/reel/promo_reel_v1.mp4'
MUSIC = {'hook': ('hook_track.mp3', 1.0), 'reveal': ('reveal_track.mp3', 0.8)}
TITLE_LINES = ('I ASKED STRANGERS', 'IF THEY REMEMBER')
BRAND_WORD = 'THE BRAND'
SRC['B'] = B + '/ext/winner.mp4'                               # the posted video that won, shown pixelated

X = {'hit': (0.55, 'no'), 'nat': 0.30}                         # the no lands 0.55 s into the shot: an X, and it drops to black and white
sync(100.00, 102.90, [('Excuse', 100.10, 100.30), ('me,', 100.32, 100.40), ('do', 100.90, 100.95), ('you', 101.00, 101.08), ('remember', 101.10, 101.40),
                      ('it?', 101.50, 101.80), ('No.', 102.40, 102.70)], hit=(102.45, 'no'), groups=[2, 4, 1])
vo_shots('VO-H1', [('V', 200.0, X), ('V', 215.0, X), ('V', 230.0, X)], tail=0.12)
vo_shots('VO-02', [('V', 300.0, {}), ('V', 320.0, {})])
sync(400.00, 401.60, [('Wait,', 400.10, 400.30), ('yeah.', 400.90, 401.20)], hit=(400.90, 'yes'), groups=[2])
sync(402.00, 405.00, [('So', 402.10, 402.20), ('what', 402.30, 402.50), ('was', 402.55, 402.70), ('it?', 402.80, 403.20)], groups=[4])
HOLD = add(kind='freeze', mode='freeze', src='V', t0=404.97, n=72)        # the last frame before he answers
vo_shots('VO-24', [('V', 500.0, {'dark': 0.5, 'counter': True})], cy=1330)
vo_shots('VO-H4', [('B', 6.0, {'mosaic': True})], cy=1000, tail=0.25)
CARD = add(kind='card', mode='card', src=None, t0=0, n=135)                 # long enough to read the channel name
# Once the video is up he sends a screenshot of his channel page. Cut the avatar and the video's thumbnail out of it and the
# card shows where to go. Leave out counts, other videos, owner buttons and the phone's status bar.
# CHANNEL = dict(name='His Name', handle='@handle', avatar='reel/yt/avatar_crop.png', thumb='reel/yt/thumb_crop.png',
#                title=('First line of the title', 'Second line'))
