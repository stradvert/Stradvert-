# add_clip.py : put one more clip of the trip on the end of the timeline, with its sound and its words, without moving anything already there.
# Use it when a note sends you back to a raw that was left out of the first timeline (mk_timeline.py lays the first set).
#   python3 add_clip.py <name> <key> <kind v|g|w|p> [<name> <key> <kind> ...]        (run in the project folder, after mk_timeline.py)
# It appends a slot to slots.json, appends the clip's sound to the three sound masters in place (no second copy of the masters is written),
# and adds the clip's transcript to tr.json shifted to its place. A clip already on the timeline is refused.
import os, sys, json, glob, struct, subprocess
import numpy as np
B = os.getcwd()                    # the project folder
sys.path.insert(0, B)
import project
LA = project.INGEST                # the folder the many_clips ingest wrote (dl/, info/, tr/)
RN = project.RNNOISE


def path(key):
    f = glob.glob(f'{LA}/dl/{key}.*')
    for d in getattr(project, 'EXTRA_DIRS', []) if not f else []:          # raws kept somewhere else: looked up by the name after the group
        f = f or glob.glob(f"{d}/{key.split('__')[-1]}.*")
    return os.path.abspath(f[0])


def pcm(src, sr, af=None):
    f = 'aresample=48000:async=1:min_hard_comp=0.01:first_pts=0' + (',' + af if af else '')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-af', f, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.int16)


def grow(wav, sr, start, x, total):
    """write x at `start` seconds of a 44-byte-header mono s16 wav, growing the file to `total` seconds, and put the new sizes in the header"""
    with open(wav, 'r+b') as f:
        hdr = f.read(44)
        assert hdr[:4] == b'RIFF' and hdr[36:40] == b'data', wav + ': not a plain 44 byte header'
        f.seek(0, 2)
        have = (f.tell() - 44) // 2
        need = int(round(total * sr))
        a = int(round(start * sr))
        assert need >= have, 'the timeline can only grow'
        if a < have:                                         # the old tail is padding: it has to be silence
            f.seek(44 + 2 * a)
            assert not np.frombuffer(f.read(2 * (have - a)), dtype=np.int16).any(), 'the new clip would land on sound that is already there'
            f.seek(0, 2)
        f.write(np.zeros(need - have, dtype=np.int16).tobytes())
        f.seek(44 + 2 * int(round(start * sr)))
        f.write(x.tobytes())
        f.seek(4); f.write(struct.pack('<I', 36 + 2 * need))
        f.seek(40); f.write(struct.pack('<I', 2 * need))


args = sys.argv[1:]
assert args and len(args) % 3 == 0, __doc__ or 'name key kind'
slots = json.load(open(B + '/slots.json'))
tr = json.load(open(B + '/tr.json'))
for name, key, kind in zip(args[0::3], args[1::3], args[2::3]):
    assert not any(s['name'] == name for s in slots), name + ' is already on the timeline'
    info = json.load(open(f'{LA}/info/{key}.json'))
    t = float(int(slots[-1]['start'] + slots[-1]['dur'] + 2.999))
    p = path(key)
    total = float(int(t + info['dur'] + 2.999)) + 5
    n = int(round(info['dur'] * 48000)) + 4800
    x = pcm(p, 48000)[:n]
    grow(B + '/an/master48.wav', 48000, t, x, total)
    grow(B + '/an/master48_dn.wav', 48000, t, pcm(p, 48000, f'arnndn=m={RN}')[:n], total)
    grow(B + '/an/master16.wav', 16000, t, pcm(p, 16000)[:n // 3], total)
    slots.append(dict(name=name, key=key, kind=kind, path=p, start=t, dur=info['dur'], w=info['w'], h=info['h'], fps=info['fps'], pix=info.get('pix')))
    words = 0
    f = f'{LA}/tr/{key}.json'
    if os.path.exists(f):
        for g in json.load(open(f)):
            tr.append(dict(s=round(g['s'] + t, 2), e=round(g['e'] + t, 2), t=g['t'], w=[[w[0], round(w[1] + t, 2), round(w[2] + t, 2), w[3]] for w in g['w']]))
            words += len(g['w'])
    print(f"{name:8s} at {t:7.1f}  {len(x) / 48000:7.2f} s of sound, {words} words, timeline now {total:.0f} s")
tr.sort(key=lambda g: g['s'])
json.dump(slots, open(B + '/slots.json', 'w'), indent=1)
json.dump(tr, open(B + '/tr.json', 'w'))
