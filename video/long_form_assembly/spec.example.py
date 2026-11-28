# spec.py lives in the project folder, never in this repo: it quotes the footage. This file only shows the shape.
# Times are seconds on the raw timeline. Shots are (source, start[, crop position 0 top to 1 bottom]).
SEQ = []


def ch(title):
    SEQ.append(dict(k='ch', title=title))


def vo(id, text, shots, nat=0.05, note=None):
    """voiceover placeholder: the line as guide text, picture from `shots` split evenly, their sound at `nat`"""
    SEQ.append(dict(k='vo', id=id, text=text, shots=shots, nat=nat, note=note))


def sync(id, near, first, last, text, n_after=0, cy=None, bleep=None, pad=(0, 0), src='V', gap=0.9, t=None):
    """sound from the footage: found by its first and last words near a time, or placed by hand with t=[(a, b), ...]"""
    SEQ.append(dict(k='sync', id=id, near=near, first=first, last=last, text=text, n_after=n_after, cy=cy,
                    bleep=bleep, pad=pad, src=src, gap=gap, t=t))


def nat(id, src, t0, dur, cy=None, gain=0.45, text=''):
    SEQ.append(dict(k='nat', id=id, src=src, t0=t0, dur=dur, cy=cy, gain=gain, text=text))


def title(id, text, src, t0, dur, cy=None, sub=None):
    SEQ.append(dict(k='title', id=id, text=text, src=src, t0=t0, dur=dur, cy=cy, sub=sub))


ch('1. Cold open')
vo('VO-01', 'The first line of the script goes here, exactly as it will be read.', [('W', 120.0), ('V', 344.5, 0.2)])
sync('S1', 905, 'first words of the line', 'its last words', '"The line as it is said on camera."', gap=0.75)
sync('S2', None, None, None, '"A line placed by hand."', t=[(1278.5, 1281.4), (1285.15, 1290.0)])
nat('N1', 'W', 344.2, 3.0, text='Where we are')
title('TITLE', 'THE TITLE', 'W', 5224.0, 2.6)
