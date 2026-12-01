# mp_common.py : shared by the audition music plans. Times come from the cut (edl.json), so a region can start a track at the
# file second that puts one of its beats on the first cut of a montage.
import json, os
B = os.getcwd()
P = json.load(open(B + '/edl.json'))
GAIN = {'sync': 0.30, 'voice': 0.32, 'vo': 0.46, 'title': 1.0, 'nat': 0.45, 'freeze': 0.0}     # 'vo': a line with no voice yet. It was 0.66: the music swelled under every subtitle
RAMP = 0.4              # seconds the music takes to move between levels
CUE_GAIN = {'impact': 1.2}
HP = {'impact': 30}
MUSIC_GAIN = 1.0
FX_GAIN = 0.55
DUCK = 12                # dB the music sits under a voice in the speech band


def t_of(pid, end=False):
    ps = [p for p in P if p['id'] == pid or p.get('base') == pid or p.get('vo') == pid]
    return ((ps[-1]['at'] + ps[-1]['n']) if end else ps[0]['at']) / 30


def off_for(start_id, target_id, beat, beat_at, near):
    """the file second to start a track at start_id so one of its beats (beat_at + k x beat) falls on the start of target_id. near = the second wanted"""
    dt = t_of(target_id) - t_of(start_id)
    k = round((near + dt - beat_at) / beat)
    return max(0.0, beat_at + k * beat - dt)


def extra(P_, EV, when):
    ev = [dict(t=when(P_, EV, 'TITLE@s') - 1.3, k='riser', d=1.5), dict(t=when(P_, EV, 'TITLE@s') + 0.33, k='slam')]
    return ev


def yes_in(pid):
    """seconds from the start of an ask to its yes stamp (events.json is written by 'la.py cues')"""
    ev = json.load(open(B + '/events.json'))
    a, b = t_of(pid), t_of(pid, end=True)
    ts = [e['t'] for e in ev if e['k'] == 'ask_yes' and a <= e['t'] < b]
    return ts[0] - a
