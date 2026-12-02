# vo_match.py [words.json] : a first draft of vomap.py from his recording. For every line he was given, find each take in the word stream,
# keep the last complete one, and print what he said against what was written. The times only point at the words (vo_tools.py cut puts
# the cut on the sound), and the draft is read by eye before anything is cut: a line he reworded gets its type in his own words.
# words.json: [[word, start, end], ...] (vo_align.json from vo_tools.py words) or {'words': [[start, end, word], ...]} (a transcript).
import sys, os, re, json, difflib
B = os.getcwd()
sys.path.insert(0, B)
NUM = {'0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine', '10': 'ten', '12': 'twelve'}


def norm(w):
    w = re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))
    return NUM.get(w, w)


def load(path):
    d = json.load(open(path))
    if isinstance(d, dict):
        return [[w, s, e] for s, e, w in d['words']]
    return d


def lines():
    import importlib
    spec = importlib.import_module('spec')
    return [(it['id'], it['text'], ' / '.join(it['ty']) if it.get('ty') else None) for it in spec.SEQ if it.get('k') == 'vo' and not it.get('snd')]


def takes(lw, sw, lo=0.62):
    """every place the line is said: (score, first word index, last word index)"""
    n, out = len(lw), []
    have = set(lw)
    i = 0
    while i < len(sw):
        if sw[i] not in have:
            i += 1
            continue
        best = (0, None)
        for m in sorted({max(2, int(n * 0.7)), n, int(n * 1.3) + 1}):
            seg = sw[i:i + m]
            sm = difflib.SequenceMatcher(None, lw, seg, autojunk=False)
            r = sm.ratio()
            if r > best[0]:
                mb = [b for b in sm.get_matching_blocks() if b.size]
                best = (r, (i + mb[0].b, i + mb[-1].b + mb[-1].size - 1, mb[0].a, mb[-1].a + mb[-1].size - 1)) if mb else best
        if best[1] and best[0] >= lo:
            out.append((best[0],) + best[1])
        i += 1
    out.sort(key=lambda t: -t[0])                               # keep the best of each overlapping group
    keep = []
    for t in out:
        if all(t[2] < k[1] or t[1] > k[2] for k in keep):
            keep.append(t)
    return sorted(keep, key=lambda t: t[1])


def main():
    W = load(sys.argv[1] if len(sys.argv) > 1 else B + '/vo_align.json')
    sw = [norm(w[0]) for w in W]
    out, used = [], []
    for vid, text, ty in lines():
        lw = [norm(w) for w in text.split()]
        lw = [w for w in lw if w]
        tk = takes(lw, sw)
        if not tk:
            out.append((vid, None, text, ty, []))
            continue
        top = max(t[0] for t in tk)
        full = [t for t in tk if t[0] >= max(0.72, top - 0.10) and t[4] >= len(lw) - 2 and t[3] <= 1]      # says the line from its start to its end
        pick = (full or [max(tk, key=lambda t: t[0])])[-1]                                                # the last complete take
        out.append((vid, pick, text, ty, tk))
    print('words in the recording:', len(W), ' lines:', len(out), ' not found:', [o[0] for o in out if o[1] is None])
    with open(B + '/vomap_draft.py', 'w') as f:
        f.write('# drafted by vo_match.py: read every line against the recording before cutting. parts are (start of first word, end of last word).\nVOMAP = {\n')
        for vid, pick, text, ty, tk in out:
            if pick is None:
                print(f'{vid:7s} NOT FOUND   | {text}')
                f.write(f"    # {vid}: not found in the recording\n")
                continue
            r, i, j = pick[0], pick[1], pick[2]
            said = ' '.join(w[0] for w in W[i:j + 1])
            flag = 'ok ' if r >= 0.93 else ('CHK' if r >= 0.8 else 'LOW')
            print(f"{vid:7s} {flag} {r:.2f}  {W[i][1]:7.2f} to {W[j][2]:7.2f}  takes {len(tk)} at {[round(W[t[1]][1]) for t in tk]}")
            if r < 0.93:
                print(f"          written: {text}\n          said:    {said}")
            ty_ = ty if (ty and r >= 0.93) else None
            f.write(f"    {vid!r}: dict(parts=[({W[i][1]:.2f}, {W[j][2]:.2f})],\n            ty={ty_!r}),          # {flag} {r:.2f}: {said}\n")
            used.append((W[i][1], W[j][2], vid))
        f.write('}\n')
    used.sort()
    order = [u[2] for u in used]
    print('order in the recording:', ' '.join(order))
    print('wrote vomap_draft.py')


if __name__ == '__main__':
    main()
