# reel_spec.story.example.py (copy to reel_spec.py) : a promo reel told as a story, built around the best line of the long form.
# trip_reel.py runs this file. VARIANT=E: the line is the ending. VARIANT=H: the line is the hook. Two cuts, so a test says where
# the line pulls harder.
#
# The clip names, words and line ids below are placeholders, and the times only show the shape. Take yours from the long form's
# cut list (pcs.py), the words as heard (tw.py) and the level trace (runs.py, env.py).
#
#   E: no after no with the offer hidden, the doubt said that day, his own recorded line that turns to the other job, the music
#      stops dead, the pay-off plays with nothing under it, and the hook track's hard entry lands on the cut after the line, on a
#      held frame that says what the full video answers.
#   H: the line first, cold. Then his recorded line in its own order (yes to one offer, no to the other), the no's, the doubt, and
#      the rest of that line as the ending.
#
# Two jobs filmed on two days are never cut as one run. Here the no's are job B and the line is about job A: his own recorded
# words mark the change in both cuts, and nothing is ordered to look as if one led to the other.
import json as _json
MOS = _json.load(open(HERE + '/mos.json')) if os.path.exists(HERE + '/mos.json') else {}
CHANNEL = dict(name='Channel name', handle='@handle', avatar=HERE + '/assets/avatar.png', thumb=HERE + '/assets/thumbnail.jpg',
               title=('First line of the title', '(second line)'))
COMMENT_WORD = None                   # a word to comment for the link: ask him which before one goes on
HID = '*******'
CHAOS = True                          # a punch on every cut, a flash on some, a shake when an X lands
CARD_SPEED = 0.6
STAMP_AT = (540, 440)                 # an X lands above the heads: check each ask on a still and move it where a head is in the way
RATE_AT, RATE_S = (195, 185), 1.15    # the slider sits clear of any sign in the picture


def ask1(**o):
    """the walk-up that opens the long form: his question, the answer, the X"""
    return sync('jobB1', 26.88, 29.42, words=[('Have', 26.95), ('you', 27.05), ('got', 27.15), ('any', 27.27), (HID + '?', 27.39),
                                              ('Not', 28.54), ('today,', 28.66), ('thanks.', 28.86)],
                groups=[5, 3], hit=(28.80, 'no'), bleep=[(27.40, 27.86)], lift=[(28.38, 29.42, 6.0)], gain=0.62, mos=MOS.get('ask1'), stamp=(560, 415), **o)


def aside(**o):
    """a line of his from that day over another moment at half speed. The sub shot carries the option: only from a 60 fps clip"""
    return sync('other', 30.21, 31.74, words=[('That', 30.26), ('was', 30.34), ('quick.', 30.50)], groups=[3],
                subs=[(None, 'slow60', 11.5, None, None, dict(speed=0.5))], **o)


def ask2(**o):
    return sync('jobB1', 55.40, 57.58, words=[('Have', 55.41), ('you', 55.49), ('two', 55.65), ('got', 55.81), ('any', 55.91), (HID + '?', 56.05),
                                              ('No,', 56.87), ('sorry.', 57.27)],
                groups=[6, 2], hit=(56.90, 'no'), bleep=[(56.09, 56.57)], lift=[(56.74, 57.58, 3.6)], mos=MOS.get('ask2'), **o)


def doubt(**o):
    """said that day off camera, over him walking on. Each shot ends on its last box key: the engine holds the last box after it"""
    return sync('crew', 15.42, 18.40, words=[('Nobody', 15.50), ('is', 15.90), ('stopping.', 16.20), ('Not', 17.05), ('one.', 17.43)],
                groups=[3, 2],
                lift=[(15.42, 16.90, 1.3), (16.94, 18.40, 0.75)],          # a quiet sentence, then a shout: measured apart, both brought to his level
                subs=[(45, 'jobB1', 62.30, (1.16, 620, 960), MOS.get('walk1')), (None, 'jobB1', 125.90, None, MOS.get('walk2'))], **o)


def payoff(line):
    """the score, with nothing under it. With line: on into the best line of the video"""
    sync('jobA', 241.14, 242.54, words=[('What', 241.20), ('would', 241.46), ('you', 241.58), ('rate', 241.71), ('it?', 241.87)], groups=[5])
    if not line:
        return sync('jobA', 245.14, 246.40, words=[('Off', 245.22), ('the', 245.66), ('scale.', 245.96)], rate=(10, 245.24), rate_at=RATE_AT, rate_s=RATE_S)
    return sync('jobA', 245.14, 248.27, words=[('Off', 245.22), ('the', 245.66), ('scale.', 245.96), ('The', 247.20), ('best', 247.44), ('line.', 247.86)],
                groups=[3, 3], rate=(10, 245.24), rate_at=RATE_AT, rate_s=RATE_S)


END_MUSIC = (1.30, 0.85)              # the hook track on the held frame and on the card: nobody is talking, so it is the loudest thing in the reel

if VARIANT == 'E':
    # ---- the line is the ending
    HOLD_LINES = ('What changed', 'IS IN THE', 'FULL VIDEO')
    ask1(mlev=0.17)                   # the music climbs piece by piece
    aside(mlev=0.21)
    ask2(mlev=0.26)
    doubt(mlev=0.46)
    # the turn, in his own recorded words: what follows is another job. Each picture changes with the phrase
    vo('LINE-TURN', [('jobA', 691.0, {}), ('jobA', 55.5, {}), ('jobA', 363.0, {})], a=0.0, b=3.42, frames=[45, 28, 36], mlev=0.50)
    t_dry = now()                     # the music stops dead: the pay-off plays with nothing under it
    last = payoff(True)
    last['mlev'] = END_MUSIC[0]       # nothing plays here: it only keeps the level flat into the entry
    t_in = now()                      # the hook track's hard entry lands on the cut after the line
    # hs, cy: a smaller panel, lower, so it sits under the heads in the frozen frame. Two beats of the track, so the card lands on one
    hold('jobA', 248.30, 49, cy=1290, hs=0.85, mlev=END_MUSIC[0])
    card(102)
    CARD['mlev'] = END_MUSIC[1]
    # the quiet part of the hook track under the build, ending just before its big entry
    MUSIC = [dict(file='hook_track.mp3', off=51.0 - t_dry, s=0.0, e=t_dry, fi=0.05, fo=0.02),
             dict(file='hook_track.mp3', off=51.90, s=t_in, e=now(), fi=0.004, fo=0.8)]
    HITS = [(t_in, 0.5)]
    # A hard entry straight after a dry line can overshoot once the sound is encoded. Read the finished file's peak second by
    # second: if the entry sits near full scale, lower the ceiling, raise the bitrate, then `audio` and `mux` (no render).
    LIMIT, ABR = 0.74, '256k'
else:
    # ---- the line is the hook
    HOLD_LINES = ('What I offered', 'IS IN THE', 'FULL VIDEO')
    sync('jobA', 246.48, 248.27, words=[('The', 247.20), ('best', 247.44), ('line.', 247.86)], groups=[3], mlev=0.30)
    t_ctx = now()
    # his recorded line in its own order: yes to one offer, then the other. bw on a shot: the ones who walk on are in black and white
    vo('LINE-BOTH', [('jobA', 127.0, {}), ('jobA', 460.0, {}), ('jobB2', 206.30, dict(mos=MOS.get('far'))),
                     ('jobB2', 212.10, dict(mos=MOS.get('close'), bw=1)), ('jobB1', 67.55, dict(mos=MOS.get('wall'), bw=1))],
       a=0.0, b=4.40, frames=[48, 29, 33, 22, 16], lead=0.40, mlev=0.30)
    ask1()
    ask2()
    last = doubt()
    last['mlev'] = 0.36
    t_in = now()                      # the hook track's hard entry; he starts half a beat after it
    # The track's accents sit on whole beats after its entry (measure them: 24 frames a beat here). His first word half a beat in,
    # the held frame on beat 6 and the card on beat 8. Each picture changes where the type changes phrase: after a render, pull
    # the frames either side of every cut inside the line. A cut that comes a few frames early leaves the old phrase fading on
    # the new shot. Here the third shot starts on the frame after ask2 ended, so it lasts until its phrase has left the screen
    # and still ends on its last box key.
    vo('LINE-BOTH', [('jobB1', 42.95, dict(mos=MOS.get('ask3'), mopen=(0.30, 0.62))), ('jobB2', 1.90, dict(mos=MOS.get('back'), crop=(1.15, 540, 1090))),
                     ('jobB1', 57.55, dict(mos=MOS.get('ask2'), bw=1)), ('jobB1', 29.43, dict(mos=MOS.get('ask1'), bw=1)), ('jobB2', 19.10, dict(mos=MOS.get('third'), bw=1))],
       a=4.70, b=9.14, frames=[53, 33, 26, 19, 13], lead=0.30, mlev=0.17)
    hold('jobB1', 36.0, 48, mos=MOS.get('hold'), mlev=END_MUSIC[0])
    card(102)
    CARD['mlev'] = END_MUSIC[1]
    MUSIC = [dict(file='nos_track.mp3', off=0.4, s=t_ctx, e=t_in, fi=0.03, fo=0.02),
             dict(file='hook_track.mp3', off=51.90, s=t_in, e=now(), fi=0.004, fo=0.8)]
    HITS = [(t_ctx, 0.45), (t_in, 0.5)]
