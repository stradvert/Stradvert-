# How long does the last word of each phrase of big type stay on screen?
#
#   python3 type_times.py [seconds=0.15] [line id ...]      (in the project folder, after `plan`)
#
# The big type shows a recorded line phrase by phrase, each word as he says it, and swaps a phrase a tenth of a second before the
# first word of the next one. When he runs straight on, the last word of a phrase is cut short: at a fifth of a second between two
# words it is on screen for three frames, all inside the fade, and reads as a flicker (first measured 3 Dec 2026, on a line whose
# ending had just been rewritten: a quarter of the phrase ends in the finished video were under 0.15 s).
#
# So: break a phrase after a long gap, never between two words he says in one breath. This prints every phrase end under the limit,
# shortest first, with the gap after each word of the line so a better break can be read off. Reads edl.json and vo_words.json.
import sys, json

FPS, LEAD = 30, 0.10          # the engine swaps a phrase LEAD seconds before the next phrase's first word


def clean(x):
    return x.replace('*', '').replace('!', '').split()


def main():
    args = sys.argv[1:]
    limit = float(args.pop(0)) if args and args[0].replace('.', '', 1).isdigit() else 0.15
    words = json.load(open('vo_words.json'))
    lines = {}
    for p in json.load(open('edl.json')):
        if p['kind'] == 'vo' and p.get('va') and p.get('ty'):
            lines.setdefault(p['vo'], (p['at'] / FPS, p['ty']))
    rows, total = [], 0
    for vid, (at, ph) in lines.items():
        if args and vid not in args:
            continue
        wt = words.get(vid) or []
        if len(wt) != sum(len(clean(x)) for x in ph):
            print(f"{vid:8s} the type has {sum(len(clean(x)) for x in ph)} words and {len(wt)} were heard: it is timed by share, not by word")
            continue
        k = 0
        for j, x in enumerate(ph):
            n = len(clean(x))
            if j + 1 < len(ph):
                up = wt[k + n][1] - LEAD - wt[k + n - 1][1]
                total += 1
                rows.append((up, vid, at, wt[k + n - 1][0], x))
            k += n
        if args:
            print(vid, 'gap after each word:', '  '.join(f"{w[0]} {wt[i + 1][1] - w[1]:.2f}" for i, w in enumerate(wt[:-1])))
    rows.sort()
    for up, vid, at, w, x in rows:
        if up < limit:
            print(f"{vid:8s} {int(at) // 60}:{int(at) % 60:02d}  '{w}' at the end of '{x}' is up for {max(up, 0):.2f} s")
    print(f"{len([r for r in rows if r[0] < limit])} of {total} phrase ends are up for under {limit:.2f} s")


if __name__ == '__main__':
    main()
