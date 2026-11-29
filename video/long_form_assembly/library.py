# library.py: free-licence music from incompetech.com (Kevin MacLeod, CC BY 4.0), chosen from the library's own catalogue.
# The host has to be allowed in the environment. Run from the project folder.
#   python3 library.py catalogue                      fetch the catalogue (music_dl/pieces.json): title, feel, description, bpm, length
#   python3 library.py find suspenseful driving       list tracks whose feel has every word given (add -word to leave a feel out)
#   python3 library.py get "Rising Tide" "Decisions"  download tracks by exact title into music/ and measure them
# Read the description and the feel before picking. Do not trust a memory of what a track sounds like: on the first try
# half of the remembered descriptions were wrong. The measure step prints how each track's energy splits across the bands:
# a track that is nearly all below 150 Hz will not be heard on a phone. One request at a time, a pause between them.
import sys, os, re, json, time, subprocess, urllib.parse
import numpy as np

HOST = 'https://incompetech.com/music/royalty-free/'
UA = 'media-fetch/1.0 (video editing; one request at a time)'
D = os.getcwd() + '/music_dl/'


def fetch(url, out):
    r = subprocess.run(['curl', '-s', '-L', '-m', '180', '-A', UA, '-o', out, '-w', '%{http_code}', url], capture_output=True, text=True)
    time.sleep(2.5)
    return r.stdout.strip()


def pieces():
    return json.load(open(D + 'pieces.json'))


def catalogue():
    os.makedirs(D, exist_ok=True)
    print(fetch(HOST + 'pieces.json', D + 'pieces.json'), len(pieces()), 'tracks')


def find(words):
    want = [w.lower() for w in words if not w.startswith('-')]
    skip = [w[1:].lower() for w in words if w.startswith('-')]
    for p in sorted(pieces(), key=lambda p: str(p.get('uploaded')), reverse=True):
        feel = [x.strip().lower() for x in str(p.get('feel') or '').split(',')]
        if all(w in feel for w in want) and not any(w in feel for w in skip):
            print(f"{str(p['title'])[:30]:30s}|{str(p.get('bpm') or ''):>4s}|{str(p.get('length') or '')[3:]}|{str(p.get('feel'))[:44]:44s}|{str(p.get('description'))[:90]}")


def measure(path):
    from scipy.signal import butter, sosfilt
    sr = 22050
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout,
                      dtype=np.float32).astype(np.float64)
    n = sr * 2
    e = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(axis=1))
    db = 20 * np.log10(e + 1e-6)
    q = np.clip(np.round((db - (np.percentile(db, 95) - 27)) / 3), 0, 9).astype(int)
    tot = (x ** 2).sum()
    band = lambda lo, hi: (sosfilt(butter(4, [lo, hi], btype='band', fs=sr, output='sos'), x) ** 2).sum() / tot
    return len(x) / sr, ''.join(map(str, q[:30])), [round(band(a, b), 2) for a, b in ((30, 150), (150, 800), (800, 3000), (3000, 10000))]


def get(titles):
    os.makedirs('music', exist_ok=True)
    by = {p['title']: p for p in pieces()}
    credits = []
    for title in titles:
        p = by.get(title)
        if not p:
            print('not in the catalogue:', title)
            continue
        name = re.sub(r'[^a-z0-9]+', '_', title.lower()).strip('_') + '.mp3'
        code = fetch(HOST + 'mp3-royaltyfree/' + urllib.parse.quote(p['filename']), 'music/' + name)
        if code != '200':
            print(title, 'answered', code)
            continue
        dur, env, bands = measure('music/' + name)
        print(f"{name:28s} {dur:4.0f} s  bpm {p.get('bpm')}  loudness every 2 s {env}  bands {bands}  feel: {p.get('feel')}")
        credits.append(f'"{title}" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0. https://creativecommons.org/licenses/by/4.0/')
    print('\ncredit lines for the description:\n' + '\n'.join(credits))


if __name__ == '__main__':
    {'catalogue': catalogue, 'find': lambda: find(sys.argv[2:]), 'get': lambda: get(sys.argv[2:])}[sys.argv[1]]()
