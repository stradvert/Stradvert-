# ingest.py : a trip in many files. Fetch each file from Drive (it must be shared by link), read its details, pull the sound (16 kHz mono),
# make a small review copy (960 px, 15 fps), and drop the original if it is large: disk on a cloud session is a fixed allowance.
# Resumable: a finished file has info/<key>.json. Run in the background from the project folder; transcribe.py follows the wav folder.
# The creation time in info/ is UTC: it gives the shooting order, the day, and how long a shoot really took.
import os, sys, re, json, subprocess, time
sys.path.insert(0, os.getcwd())
from manifest import FILES, LOCAL
S = os.getcwd()                        # run from the project folder: it gets dl/ wav/ proxy/ info/
KEEP_UNDER = 400e6                     # originals smaller than this stay on disk
for d in ('dl', 'wav', 'proxy', 'info'):
    os.makedirs(f'{S}/{d}', exist_ok=True)


def key(group, title):
    return group + '__' + re.sub(r'[^A-Za-z0-9]+', '_', os.path.splitext(title.strip())[0]).strip('_')


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path], capture_output=True, text=True)
    return json.loads(r.stdout or '{}')


def shot(p):
    """When the clip was filmed, in UTC. A trimmed or exported phone clip, and a clip from camera glasses, carries the export time as
    its creation_time: the capture time is in the QuickTime creationdate tag. Location tags are never read or kept."""
    d = (p.get('format', {}).get('tags') or {}).get('com.apple.quicktime.creationdate')
    if not d:
        return None
    try:
        from datetime import datetime, timezone
        x = datetime.fromisoformat(d.replace('Z', '+00:00') if d.endswith('Z') else d[:-5] + d[-5:-2] + ':' + d[-2:] if re.search(r'[+-]\d{4}$', d) else d)
        return x.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000000Z')
    except Exception:
        return None


def fetch(fid, path, size):
    for attempt in range(4):
        subprocess.run(['curl', '-s', '-L', '--max-time', '3000', '-A', 'Mozilla/5.0', f'https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t', '-o', path])
        got = os.path.getsize(path) if os.path.exists(path) else 0
        if got == size or (got > 1e6 and abs(got - size) / size < 0.01):
            return True
        head = open(path, 'rb').read(300) if got else b''
        print('   retry', attempt, 'got', got, 'want', size, head[:60], flush=True)
        time.sleep(5 * (attempt + 1))
    return False


def work(group, title, path, size, k):
    info = {'key': k, 'group': group, 'title': title, 'bytes': size}
    ext = os.path.splitext(title)[1].lower()
    if ext in ('.jpg', '.jpeg', '.png'):
        info['kind'] = 'image'
        return info
    p = probe(path)
    v = next((s for s in p.get('streams', []) if s['codec_type'] == 'video'), None)
    a = next((s for s in p.get('streams', []) if s['codec_type'] == 'audio'), None)
    if not v:
        info['kind'] = 'unknown'
        return info
    rot = 0
    for sd in v.get('side_data_list', []) or []:
        if 'rotation' in sd:
            rot = int(sd['rotation'])
    w, h = int(v['width']), int(v['height'])
    if abs(rot) in (90, 270):
        w, h = h, w
    num, den = (v.get('avg_frame_rate') or '30/1').split('/')
    info.update(kind='video', dur=float(p['format'].get('duration', 0)), w=w, h=h, fps=round(float(num) / max(1.0, float(den)), 2), vcodec=v.get('codec_name'),
                made=shot(p) or (p['format'].get('tags') or {}).get('creation_time') or (v.get('tags') or {}).get('creation_time'), audio=bool(a),
                pix=v.get('pix_fmt'), trc=v.get('color_transfer'))
    if a:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', f'{S}/wav/{k}.wav.part.wav'])
        os.replace(f'{S}/wav/{k}.wav.part.wav', f'{S}/wav/{k}.wav')
    sc = 'scale=-2:960' if h >= w else 'scale=960:-2'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', path, '-vf', f'{sc},fps=15,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '29', '-threads', '3']
    cmd += (['-c:a', 'aac', '-b:a', '64k', '-ac', '1'] if a else ['-an']) + [f'{S}/proxy/{k}.mp4']
    subprocess.run(cmd)
    info['proxy'] = os.path.exists(f'{S}/proxy/{k}.mp4') and os.path.getsize(f'{S}/proxy/{k}.mp4')
    return info


jobs = [(g, t, f'{S}/dl/{key(g, t)}{os.path.splitext(t)[1] or ".mp4"}', n, fid, key(g, t)) for g, t, fid, n in FILES]
jobs.sort(key=lambda j: j[3])                                   # small files first: the index fills in quickly
jobs = [(g, t, f'{d}/{t}', os.path.getsize(f'{d}/{t}'), None, key(g, t)) for g, d in LOCAL.items() for t in sorted(os.listdir(d))] + jobs
for g, t, path, size, fid, k in jobs:
    if os.path.exists(f'{S}/info/{k}.json'):
        continue
    t0 = time.time()
    if fid and not (os.path.exists(path) and os.path.getsize(path) == size):
        if not fetch(fid, path, size):
            print('FAILED', k, flush=True)
            continue
    info = work(g, t, path, size, k)
    info['kept'] = True
    if fid and size > KEEP_UNDER and info.get('proxy'):
        os.remove(path)
        info['kept'] = False
    json.dump(info, open(f'{S}/info/{k}.json', 'w'))
    print(f"{k}: {info.get('kind')} {info.get('dur', 0):.0f}s {info.get('w')}x{info.get('h')} {size / 1e6:.0f} MB in {time.time() - t0:.0f}s kept={info['kept']}", flush=True)
open(f'{S}/INGEST_DONE', 'w').write('done')
print('INGEST_DONE', flush=True)
