# reel_spec.example.py (copy to reel_spec.py) : the cuts of a promo reel for a trip long form. trip_reel.py runs this file: it
# calls sync(), vo(), hold() and card(), and sets the card, MUSIC and HITS. VARIANT=A: under thirty seconds, fast. VARIANT=B: the
# longer one, on another angle, so a test of the two says which message pulls.
#
# The clip names, words and line ids below are placeholders, and the times only show the shape. Take yours from the long form's
# cut list (pcs.py), the words as heard (tw.py) and the level trace (runs.py, env.py).
#
# When the offer has to stay hidden through the reel: the word goes under a tone (bleep), a print on a T-shirt goes in big
# pixels (mos: boxes keyed by hand with ks.py and kb.py, saved to mos.json), and the captions and the counter title show stars.
# What is hidden has to be shown and said in the full video the card points to.
import json as _json
MOS = _json.load(open(HERE + '/mos.json')) if os.path.exists(HERE + '/mos.json') else {}
CHANNEL = dict(name='Channel name', handle='@handle', avatar=HERE + '/assets/avatar.png', thumb=HERE + '/assets/thumbnail.jpg',
               title=('First line of the title', '(second line)'))
COMMENT_WORD = None                   # a word to comment for the link: ask him which before one goes on, he answers every comment
HID = '*******'
JOB_B = ['no'] * 5 + ['yes'] + ['no'] * 4 + ['yes', 'no']      # the asks of that job in their real order, as the long form counts them
JOB_A = ['yes', 'no'] + ['yes'] * 6
CTR_AT, CTR_SC = (540, 360), 1.22
STAMP_AT = (540, 440)                 # an X lands above the heads: check each ask on a still and move it where a head is in the way
RATE_AT, RATE_S = (195, 185), 1.15    # the slider sits clear of any sign in the picture


def hook_run():
    """his question, heard once, over other approaches (his mouth is not in view in them), then the real one in sync with its answer"""
    return sync('jobB1', 54.40, 57.58,
                words=[('Excuse', 54.47), ('me.', 54.69), ('Have', 55.41), ('you', 55.49), ('got', 55.81), ('any', 55.91),
                       (HID + '?', 56.05), ('No,', 56.87), ('sorry.', 57.27)],
                groups=[2, 5, 2], hit=(56.90, 'no'), bleep=[(56.09, 56.57)],      # the tone starts in the silence before the word
                lift=[(56.74, 57.58, 3.6)],                                        # a quiet reply next to his loud question
                subs=[(19, 'jobB2', 212.20, None, MOS.get('pair_close')), (12, 'jobB1', 67.60, None, MOS.get('wall')),
                      (12, 'jobB2', 19.20, None, MOS.get('third')), (None, 'jobB1', 55.8333, None, MOS.get('hook'))])


def nos_run():
    sync('jobB1', 43.06, 45.05, words=[('Have', 43.11), ('you', 43.21), ('got', 43.25), ('any', 43.35), (HID + '?', 43.45), ('Nope.', 44.42)],
         groups=[5, 1], hit=(44.44, 'no'), bleep=[(43.46, 43.87)], mos=MOS.get('ask2'), stamp=(330, 430), mlev=0.25)
    sync('jobB1', 128.80, 129.58, words=[('Busy.', 129.22)], hit=(129.27, 'no'), gain=0.75, mos=MOS.get('ask3'), stamp=(770, 320), mlev=0.23)


def count_b():
    # a banner at the left edge of this shot carries a web address: the window sits clear of it (zoom, centre x, centre y)
    # the counter sits mid-frame here: at the top it was on the back of his head
    return vo('L-16', [('jobB1', 62.30, dict(mos=MOS.get('walkaway'), crop=(1.16, 620, 960))), ('jobB1', 76.00, dict(mos=MOS.get('pair')))],
              counter=dict(kinds=JOB_B, title='Free ' + HID, total=12, at=(540, 1000), scale=CTR_SC, over=1.7, **{'from': 0.25}), mlev=0.28)


def rave():
    """the best reaction of the other job, with nothing under it: the music stops dead before it"""
    sync('jobA1', 241.14, 242.54, words=[('Marks', 241.20), ('out', 241.46), ('of', 241.58), ('ten?', 241.71)])
    sync('jobA1', 243.18, 243.84, words=[('Eleven.', 243.27)])
    sync('jobA1', 245.14, 246.40, words=[('Off', 245.22), ('the', 245.34), ('scale.', 245.66)],
         rate=(11, 245.24), rate_at=RATE_AT, rate_s=RATE_S)                      # the slider runs to a score said on camera


WALK_UPS = [('jobA1', 674.6, {}), ('jobC1', 172.3, {}), ('jobA1', 296.6, {}), ('jobC2', 1.4, {}), ('jobA1', 100.4, {}), ('jobC1', 1.3, {}),
            ('jobA1', 17.3, {}), ('jobC3', 41.5, {}), ('jobA1', 550.0, {}), ('jobC4', 30.0, {}), ('jobA1', 600.9, {}), ('jobC1', 104.75, {})]
# every walk-up once, strangers only: a take with one of the crew as the passer-by is never a walk-up

if VARIANT == 'A':
    CHAOS = True                      # a punch on every cut, a flash on some, a shake when an X lands
    CARD_SPEED = 0.6
    hook_run()
    nos_run()
    count_b()
    t_dry = now()                     # the music stops dead here
    rave()
    t_in = now()                      # the hook track's hard entry lands on this cut, with nothing over it
    vo('L-13', [('jobA1', 127.0, dict(mopen=(0.36, 0.62))), ('jobA1', 460.0, {}), ('jobA1', 691.0, {})], frames=[24, 24, 24],
       lead=0.40, mlev=0.17,          # his line starts half a beat after the drop
       counter=dict(kinds=JOB_A, title='First offer', total=8, at=CTR_AT, scale=CTR_SC, over=1.2, **{'from': 0.45}))
    vo('L-11', WALK_UPS, a=4.50, b=9.16, frames=[12] * 12, mlev=0.25)
    t_hold = now()
    hold('jobB1', 36.0, 51, mos=MOS.get('hold'))
    t_card = now()
    card(102)
    MUSIC = [dict(file='under_the_nos.mp3', off=0.4, s=0.03, e=t_dry, fi=0.04, fo=0.02),
             dict(file='hook_track.mp3', off=51.90, s=t_in, e=t_hold, fi=0.004, fo=0.03)]       # off: the track's hard entry (drops.py)
    HITS = [(t_in, 0.5), (t_card, 0.8)]                 # the low hit has a long tail: kept down where his line follows it
else:
    CARD_SPEED = 0.8
    rave()                            # the reaction first, dry
    t_in = now()
    vo('L-11', [('jobA1', 55.5, dict(mopen=(0.36, 0.62))), ('jobA1', 363.0, {})], a=0.0, b=1.97, frames=[36, 36], lead=0.40, mlev=0.17)
    sync('jobA1', 144.50, 145.92, words=[('An', 144.55), ('eight.', 144.67)], rate=(8, 144.58), rate_at=RATE_AT, rate_s=RATE_S, mlev=0.26)
    vo('L-13', [('jobA1', 460.0, {}), ('jobA1', 691.0, {})], frames=[36, 36], mlev=0.33,
       counter=dict(kinds=JOB_A, title='First offer', total=8, at=CTR_AT, scale=CTR_SC, over=1.0, **{'from': 0.2}))
    t_no = now()                      # the hook track is cut dead; the track for the no's starts
    # a screen above him shows a web address for the first second of this shot: the window starts below it
    vo('L-11', [('jobB2', 1.95, dict(mos=MOS.get('back'), crop=(1.15, 540, 1090))), ('jobB1', 125.95, dict(mos=MOS.get('back2')))],
       a=1.97, b=4.50, frames=[42, 42], mlev=0.30)
    hook_run()
    nos_run()
    count_b()
    t_why = now()
    _bt = 11.25                       # frames a beat of the last track (beatgrid.py)
    _fr = lambda beats: [int(round(b * _bt)) - int(round(a * _bt)) for a, b in zip([0] + beats[:-1], beats)]
    # twelve walk-ups on the beat, then the ones who walked past, in black and white
    vo('L-24', WALK_UPS + [('jobB1', 57.65, dict(mos=MOS.get('hook'), bw=1)), ('jobB1', 44.80, dict(mos=MOS.get('ask2'), bw=1))],
       frames=_fr([2, 3, 4, 5, 6, 8, 9, 10, 12, 13, 15, 17]) + [23, 21], mlev=0.32)
    t_hold = now()
    hold('jobB1', 36.0, 51, mos=MOS.get('hold'))
    t_card = now()
    card(105)
    MUSIC = [dict(file='hook_track.mp3', off=51.90, s=t_in, e=t_no, fi=0.004, fo=0.03),
             dict(file='under_the_nos.mp3', off=0.4, s=t_no, e=t_why, fi=0.04, fo=0.02),
             dict(file='last_track.mp3', off=33.015, s=t_why, e=t_hold, fi=0.006, fo=0.03)]
    HITS = [(t_in, 0.5), (t_card, 0.8)]
