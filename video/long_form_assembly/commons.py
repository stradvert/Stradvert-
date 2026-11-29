# commons.py "search words" ... : paced lookups on Wikimedia Commons (videos with their licence and smaller versions). One request at a time, and when the server says wait (429 + Retry-After) it waits.
import json, urllib.request, urllib.parse, urllib.error, time, sys, re
UA = {'User-Agent': 'video-edit-tool/1.0 (free licence media lookup)'}


def get(url, tries=8, rng=None):
    h = dict(UA)
    if rng:
        h['Range'] = rng
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=600).read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(float(e.headers.get('Retry-After') or 10) + 3)
    return None


def api(params):
    params.update({'format': 'json'})
    r = get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params))
    return json.loads(r) if r else {}


def search(q, n=10):
    r = api({'action': 'query', 'generator': 'search', 'gsrnamespace': 6, 'gsrsearch': q + ' filetype:video', 'gsrlimit': n, 'prop': 'videoinfo',
             'viprop': 'url|size|mime|extmetadata|derivatives', 'viextmetadatafilter': 'LicenseShortName|Artist'})
    out = []
    for p in (r.get('query', {}).get('pages', {}) or {}).values():
        vi = (p.get('videoinfo') or [{}])[0]
        em = vi.get('extmetadata', {})
        dv = [(d.get('height'), d.get('src')) for d in vi.get('derivatives', []) if 'webm' in (d.get('type') or '') and d.get('height')]
        out.append(dict(title=p['title'], w=vi.get('width'), h=vi.get('height'), mb=round(vi.get('size', 0) / 1e6, 1), dur=vi.get('duration'),
                        lic=em.get('LicenseShortName', {}).get('value'), artist=re.sub('<[^>]+>', '', em.get('Artist', {}).get('value', '') or '').strip()[:50],
                        url=vi.get('url'), derivs=sorted(dv)))
    return out


if __name__ == '__main__':
    res = {}
    for q in sys.argv[1:]:
        try:
            res[q] = search(q)
        except Exception as e:
            print('ERR', q, e)
            continue
        print('==', q, flush=True)
        for o in res[q]:
            if (o['h'] or 0) >= 720 and (o['dur'] or 0) >= 6:
                print(f"  {o['title'][:86]:86s} {o['w']}x{o['h']} {o['mb']}MB {round(o['dur'] or 0)}s {o['lic']} | {o['artist'][:28]} | {[h for h, _ in o['derivs']]}", flush=True)
        time.sleep(4)
    json.dump(res, open('search.json', 'w'))
