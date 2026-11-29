# fetch_slice.py "File:..." out.webm megabytes : the first part of the 1080p version of a Commons video (one ranged request, paced)
import sys, os, json
import commons as c
title, out, mb = sys.argv[1], sys.argv[2], float(sys.argv[3])
res = json.load(open('search.json'))
hit = [o for v in res.values() for o in v if o['title'] == title][0]
src = [u for h, u in hit['derivs'] if h == 1080][0]
data = c.get(src, tries=30, rng=f'bytes=0-{int(mb * 1e6) - 1}')
if not data:
    print('FAILED rate limited')
    sys.exit(1)
open(out, 'wb').write(data)
log = json.load(open('sources.json')) if os.path.exists('sources.json') else []
rec = dict(file=out.split('/')[-1], title=title, licence=hit['lic'], artist=hit['artist'], page='https://commons.wikimedia.org/wiki/' + title.replace(' ', '_'),
           used='first part of the 1080p version')
json.dump([x for x in log if x['file'] != rec['file']] + [rec], open('sources.json', 'w'), indent=1)
print('SLICE_OK', out, round(len(data) / 1e6, 1), 'MB', hit['lic'], '|', hit['artist'])
