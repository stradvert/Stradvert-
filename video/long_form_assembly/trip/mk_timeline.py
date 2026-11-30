# mk_timeline.py : lay the clips of a many-file trip on one timeline, so the long form engine (one raw, one sound master) can cut from them.
# Writes slots.json (where each clip sits), an/master48.wav, an/master48_dn.wav, an/master16.wav and tr.json (every transcript, shifted).
import os, sys, json, glob, subprocess, wave
import numpy as np
B = os.getcwd()                    # the project folder
sys.path.insert(0, B)
import project
LA = project.INGEST                # the folder the many_clips ingest wrote (dl/, info/, tr/)
RN = project.RNNOISE
SR = 48000
CLIPS = project.CLIPS        # [(name used in the spec, key from the many_clips ingest, kind)]: v vertical, g glasses 3:4, w wide, p vertical inside a wide export
MUTE = set(getattr(project, 'MUTE', []))          # picture only: nothing said in these clips goes in the video


def path(key):
    f = glob.glob(f'{LA}/dl/{key}.*') or [getattr(project, 'ELSEWHERE', {})[key]]      # a clip kept in another folder is named in project.ELSEWHERE
    return os.path.abspath(f[0])


slots, t = [], 10.0
for name, key, kind in CLIPS:
    info = json.load(open(f'{LA}/info/{key}.json'))
    slots.append(dict(name=name, key=key, kind=kind, path=path(key), start=t, dur=info['dur'], w=info['w'], h=info['h'], fps=info['fps'], pix=info.get('pix')))
    t = float(int(t + info['dur'] + 2.999))
total = t + 5
print('timeline', round(total / 60, 1), 'minutes,', len(slots), 'clips')
json.dump(slots, open(B + '/slots.json', 'w'), indent=1)

master = np.zeros(int(total * SR), dtype=np.int16)
for s in slots:
    if s['name'] in MUTE:
        continue
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', s['path'], '-vn', '-af', 'aresample=48000:async=1:min_hard_comp=0.01:first_pts=0', '-ac', '1', '-ar', '48000',
                        '-f', 's16le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.int16)
    a = int(round(s['start'] * SR))
    n = min(len(x), int(round(s['dur'] * SR)) + SR // 10)
    master[a:a + n] = x[:n]
    print(f"  {s['name']:8s} at {s['start']:7.1f}  {len(x) / SR:7.2f}s of sound (clip {s['dur']:.2f}s)", flush=True)
os.makedirs(B + '/an', exist_ok=True)
w = wave.open(B + '/an/master48.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(master.tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/an/master48.wav', '-af', f'arnndn=m={RN}', '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le',
                '-bitexact', '-map_metadata', '-1', B + '/an/master48_dn.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + '/an/master48.wav', '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', '-bitexact', '-map_metadata', '-1',
                B + '/an/master16.wav'], check=True)
for f in ('master48.wav', 'master48_dn.wav', 'master16.wav'):
    hdr = open(B + '/an/' + f, 'rb').read(44)
    print(f, os.path.getsize(B + '/an/' + f), 'bytes, data tag at', hdr.find(b'data'))

segs = []
for s in slots:
    p = f"{LA}/tr/{s['key']}.json"
    if s['name'] in MUTE or not os.path.exists(p):
        continue
    for g in json.load(open(p)):
        segs.append(dict(s=round(g['s'] + s['start'], 2), e=round(g['e'] + s['start'], 2), t=g['t'], w=[[x[0], round(x[1] + s['start'], 2), round(x[2] + s['start'], 2), x[3]] for x in g['w']]))
segs.sort(key=lambda g: g['s'])
json.dump(segs, open(B + '/tr.json', 'w'))
print('words', sum(len(g['w']) for g in segs))
