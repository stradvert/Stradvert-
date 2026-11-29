# spec.py lives in the project folder, never in this repo: it quotes the footage. This file only shows the shape.
# Times are seconds on the raw timeline. A shot is (source, start[, hint 0..1 where to look when there is no face][, opts]).
# opts: {'fy': rows} sets the 16:9 window by hand, {'pan': (from, to)} tilts it, {'static': True} stops it following.
SEQ = []


def ch(title, label=None):
    SEQ.append(dict(k='ch', title=title, label=label))


def vo(id, text, shots, nat=0.05, note=None, dur=None):
    """a voiceover line: shown as a narration subtitle, picture from `shots` split evenly, their sound at `nat`"""
    SEQ.append(dict(k='vo', id=id, text=text, shots=shots, nat=nat, note=note, dur=dur))


def sync(id, near, first, last, text, n_after=0, cy=None, bleep=None, pad=(0, 0), src='V', gap=0.9, t=None, cap=None, ask=None, opts=None):
    """sound from the footage: found by its first and last words near a time, or placed by hand with t=[(a, b), ...].
    cap is the caption, word for word. ask='no' | 'yes' | 'name' counts it on the counter."""
    SEQ.append(dict(k='sync', id=id, near=near, first=first, last=last, text=text, n_after=n_after, cy=cy, bleep=bleep,
                    pad=pad, src=src, gap=gap, t=t, cap=cap, ask=ask, opts=opts))


def nat(id, src, t0, dur, cy=None, gain=0.45, text='', opts=None):
    SEQ.append(dict(k='nat', id=id, src=src, t0=t0, dur=dur, cy=cy, gain=gain, text=text, opts=opts))


def title(id, text, src, t0, dur, cy=None, sub=None, opts=None):
    """id 'END' is the end card. Title lines are split with | and `sub` is the word on the yellow block."""
    SEQ.append(dict(k='title', id=id, text=text, src=src, t0=t0, dur=dur, cy=cy, sub=sub, opts=opts))


ch('1. Cold open')
vo('VO-01', 'The first line of the script goes here, exactly as it will be read.', [('W', 120.0), ('V', 344.5, 0.2)])
sync('S1', 905, 'first words of the line', 'its last words', '', gap=0.75, ask='no', cap='The line as it is said on camera.')
sync('S2', None, None, None, '', t=[(1278.5, 1281.4), (1285.15, 1290.0)], cap='A line placed by hand.')
title('TITLE', 'THE TITLE|IN TWO LINES', 'W', 5224.0, 2.6, sub='TITLE')
ch('2. The next part', 'THE NEXT PART')
nat('N1', 'W', 344.2, 3.0)
title('END', 'stradvert.org', 'V', 1926.0, 3.2, opts={'pan': (300, 560)})
