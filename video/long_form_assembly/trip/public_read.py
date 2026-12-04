# public_read.py : one public reading of a channel's RSS feed (title, publish time, views and likes of its last fifteen uploads),
# appended to a CSV. No sign-in and nothing from Studio: it is what anyone can see. Use it the day after an upload, when the
# question is "is it improving" and Studio is out of reach. Two readings some hours apart answer that. One cannot.
#   python3 -I public_read.py <channel id (UC...)> <out.csv> [video id to watch ...]
#   python3 -I public_read.py <channel id (UC...)> - <video id> --description     (print the published description, write nothing)
# With video ids, only those rows are written, plus any Short of the last four days (a new Short may be the promo for the long
# video). The feed's counter can sit a few views behind the live one. Read the printed description against the description
# file before saying an upload is right: a placeholder line from the file went live once.
# The CSV holds his figures: write it under video_out/, never in the repo. One request a reading, no more often than hourly.
import sys, re, csv, os, subprocess, datetime, html, tempfile

args = [a for a in sys.argv[1:] if not a.startswith('--')]
if len(args) < 2:
    sys.exit(__doc__ or 'usage: public_read.py <channel id> <out.csv or -> [video id ...] [--description]')
CH, OUT, WATCH = args[0], args[1], set(args[2:])
DESC = '--description' in sys.argv
if not re.fullmatch(r'UC[\w-]{22}', CH):
    sys.exit('the channel id looks like UC followed by 22 characters')

dl = tempfile.mkdtemp(prefix='public_read_')                    # the download sits in its own empty folder
f = os.path.join(dl, 'feed.xml')
r = subprocess.run(['curl', '-sS', '-m', '40', '-o', f, '-w', '%{http_code}', f'https://www.youtube.com/feeds/videos.xml?channel_id={CH}'],
                   capture_output=True, text=True)
if r.stdout.strip() != '200':
    sys.exit(f'the feed did not answer: http {r.stdout.strip()} {r.stderr.strip()[:200]}')       # a refusal is not worked round
now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
x = open(f, encoding='utf-8', errors='replace').read()
os.remove(f)
os.rmdir(dl)

rows = []
for e in re.findall(r'<entry>(.*?)</entry>', x, re.S):
    g = lambda p: (re.search(p, e, re.S) or [None, ''])[1]
    vid = g(r'<yt:videoId>(.*?)</yt:videoId>')
    short = '/shorts/' in g(r'<link rel="alternate" href="(.*?)"')
    pub = datetime.datetime.fromisoformat(g(r'<published>(.*?)</published>'))
    age = (now - pub).total_seconds() / 3600
    if DESC:
        if vid in WATCH:
            print(f'===== {vid}  published {pub.isoformat()}  edited {g(r"<updated>(.*?)</updated>")}')
            print(html.unescape(g(r'<media:description>(.*?)</media:description>')))
        continue
    if WATCH and vid not in WATCH and not (short and age < 96):
        continue
    rows.append(dict(read_at_utc=now.isoformat(), kind='short' if short else 'long', video_id=vid, hours_since_publish=round(age, 2),
                     views=g(r'<media:statistics views="(\d+)"'), likes=g(r'<media:starRating count="(\d+)"'),
                     title=html.unescape(g(r'<title>(.*?)</title>'))))
if DESC:
    sys.exit(0)
for w_ in rows:
    print(f"{w_['read_at_utc']}  {w_['kind']:5}  {w_['hours_since_publish']:8.2f} h  views {w_['views']:>7}  likes {w_['likes']:>4}  {w_['video_id']}  {w_['title'][:60]}")
if OUT != '-':
    new = not os.path.exists(OUT)
    with open(OUT, 'a', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['read_at_utc', 'kind', 'video_id', 'hours_since_publish', 'views', 'likes', 'title'])
        if new:
            w.writeheader()
        w.writerows(rows)
    print(OUT, len(rows), 'rows added')
