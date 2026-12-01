# spec_helpers.example.py : the top of a vlog cut list (copy into the project's spec.py, the cut itself follows). A time is T('clip', seconds inside that clip): see slots.json.
# V = vertical clips (glasses clips are padded: picture in rows 240 to 1680), W = wide clips, G = a drawn scene.
# A shot is (source, time[, hint 0..1 where to look when there is no face][, opts]).
# New in this draft: grid() puts every cut that is not speech on the music's beat, st() sets a state for the pieces after it
# (letterbox bars, the music level), vo(..., snd=(a, b)) plays his own voice from the raw over other pictures,
# opts: flash, kick, speed, over (a place title across shots), tag (a name), cine (the film look), mg (music level), cue.
# Also hide=[(part, x, y, w, h), ...]: big pixels over something shown later (retention.py), with bleept on the word and a tag.
from project import at as T
SEQ = []
BEAT = 0.6381                      # from beatgrid.py, for the stretch of the track the fast cuts sit on
# Auditioning several scores on one cut (aud.sh): let the environment pick the beat, so each version's montages follow its own track.
# import os
# SCORE = os.environ.get('SCORE', 'B')
# BEAT = {'A': 0.4895, 'B': 0.4689, 'C': 0.5602}[SCORE]


def ch(title, label=None, hard=False):
    SEQ.append(dict(k='ch', title=title, label=label, hard=hard))


def st(**kw):
    SEQ.append(dict(k='st', set=kw))


def grid(beat=None, div=1):
    SEQ.append(dict(k='grid', beat=beat, div=div))


def bt(n):
    return n * BEAT


def vo(id, text, shots, nat=0.05, note=None, dur=None, ty=None, style=None, snd=None):
    SEQ.append(dict(k='vo', id=id, text=text, shots=shots, nat=nat, note=note, dur=dur, ty=[x.strip() for x in ty.split(' / ')] if ty else None, style=style,
                    snd=snd))


def sync(id, near, first, last, cap, n_after=0, cy=None, bleep=None, pad=(0, 0), src='V', gap=0.9, t=None, ask=None, opts=None,
         hit=None, toast=None, punch=None, boom=None, sfx=None, z=None, bleept=None, hask=None, ctr=None, pos=None, lift=None):
    SEQ.append(dict(k='sync', id=id, near=near, first=first, last=last, text='', n_after=n_after, cy=cy, bleep=bleep, pad=pad, src=src, gap=gap,
                    t=t, cap=cap, ask=ask, opts=opts, hit=hit, toast=toast, punch=punch, boom=boom, sfx=sfx, z=z, bleept=bleept, hask=hask,
                    ctr=ctr, pos=pos, lift=lift))


def nat(id, src, t0, dur, cy=None, gain=0.45, text='', opts=None):
    SEQ.append(dict(k='nat', id=id, src=src, t0=t0, dur=dur, cy=cy, gain=gain, text=text, opts=opts))


def title(id, text, src, t0, dur, cy=None, sub=None, opts=None):
    SEQ.append(dict(k='title', id=id, text=text, src=src, t0=t0, dur=dur, cy=cy, sub=sub, opts=opts))


def freeze(id, src, t, dur, face=None, z=(1.0, 1.7), look='bw'):
    SEQ.append(dict(k='freeze', id=id, src=src, t=t, dur=dur, face=face, z=z, look=look))


def mont(pre, shots, gain=0.0, **common):
    """a run of silent shots, one piece each: (source, time, beats[, opts]). used on a grid, so each lands on the beat"""
    for q, s in enumerate(shots):
        o = dict(common)
        o.update(s[3] if len(s) > 3 else {})
        nat(f'{pre}{q + 1}', s[0], s[1], bt(s[2]), gain=o.pop('gain', gain), opts=o)


GL = {'fy': 1072}                              # glasses clips: the bottom of the picture
NO = {'hit': 0.30, 'hk': 'no'}                 # a no: the X lands just after the cut, and the picture drops to black and white
YES = {'hit': 0.30, 'hk': 'yes'}
K = {'kick': 0.07}                             # the picture lands big and settles
FK = {'kick': 0.09, 'flash': 0.8}              # a flash and a kick: the first shot of a new thought


# ---------------------------------------------------------------- how a trailer open is written with these
# ch('1. Trailer', None)
# sync('H1', ...)                                 the walk-up, cold, no music
# st(bars=True, mg=1.0)                           letterbox bars from here, music full while his lines are not recorded (then 0.5)
# grid(BEAT, 2)                                   cuts on the half beat
# vo('L-01', 'line', [(src, t, None, dict(FK, w=2)), (src, t, None, dict(K, w=1)), ...], nat=0.0, dur=bt(8), ty='4|first phrase / 4|second')
# vo('L-02', 'line', [(src, t, None, dict(FK, w=2)), (src, t, None, dict(NO, w=1)), ...], dur=bt(8))        a no a beat, an X on each
# sync('M1', None, None, None, 'a quick line', t=[(a, b)], opts={'mg': 0.28})                               moments with their own sound
# vo('M2', 'his line', [(src, t, None, {'mg': 0.28})], nat=0.02, snd=(a, b))                                 his voice over another picture
# nat('M3', src, t, bt(2), gain=0.0, opts={'focus': (x, y), 'focus2': (x2, y2), 'zoom': 1.45})              a moving close-up
# grid(None); st(mg=None)
# vo('L-04', 'the promise', [...])                the music stops dead a beat before this
# title('TITLE', 'LINE ONE|LINE TWO', src, t, 3.4)                                                          the bars open on the title
# st(bars=None)

# ---------------------------------------------------------------- the cinematic pass (cinematic.py) adds to a shot's opts
# 'ty': (y, size)                 where this shot's big type sits. Default is the middle of the frame: move it off faces, and off any
#                                 print or sign in the picture. (y, size, 'big', x, width) puts it to one side.
# 'open': 0.15                    lifts a dark shot (an interior at night) before the grade
# ty='!4|Place title words / !4|more of them / 2|First words shown'     a hidden phrase ('!') holds its beats while a place title is up

# ---------------------------------------------------------------- how a cold open that holds is written
# sync('H1', None, None, None, 'the question, and the first answer', t=[(a, b)], hask='no', hit='No?')     a stranger answers inside five seconds
# sync('N1', ...) to sync('N4', ...)              three or four more asks, each a few seconds, with their own sound and an X each
# vo('L-02', 'what was offered, and the count', [...], ty=...)                                              two short lines of his, big
# sync('Y1', ...) to sync('Y5', ...)              the other offer landing, a tick each
# vo('L-04', 'one promise', [('G', 'score:hook'), ...])                                                    then the title
# Who the crew are, and how the trip came about, come after the title, in his own voice where he said it to camera, and in pieces.
