#!/usr/bin/env python3
"""title.py - lint a YouTube title and thumbnail pairing before you publish it.

    python3 title.py --title "..." --thumb "AI RAN IT"
    python3 title.py titles.txt            # one per line, ranked
    python3 title.py --title "..." --json

The pairing is the unit, not the title. A title that repeats the thumbnail text wastes half the
click surface, and that is the single most common mistake this checks for.

Rules from the 1of10 Outlier Report 2026 (content/youtube/study/1of10-outlier-report-2026.md):
first person +30%, negative tone +20%, ellipsis +21%; questions -14%, colon or pipe -15%, year -19%,
emoji -18%, exclamation -9%, numbers -11%. Thumbnails: no text safest, one word +42% over a phrase.

Length: YouTube truncates around 60 characters on desktop search and around 40 on a mobile home
feed. Both limits are reported because they are different failures - a desktop truncation loses the
tail, a mobile one can lose the subject.
"""
import json, re, sys, os

DESKTOP, MOBILE, HARD = 60, 40, 100
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","ultimate","best","powerful",
         "secret","revolutionary","mindblowing","epic","perfect","complete","everything"}
STOP = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my","i",
        "this","that","it","how","what","why"}

FIRST = {"i","i'm","i've","i'll","we","we're","we've","my","me","our","us"}
SECOND = {"you","your","you're","yours"}
NEG = {"never","no","not","can't","cannot","won't","don't","didn't","refuse","refused","stop","fake","lie","lied",
       "lies","wrong","fail","failed","lost","lose","banned","worst","broke","quit","dead","hate","nobody","without","instead"}

def words(t): return re.findall(r"[a-z0-9']+", t.lower())

def check(title, thumb=None):
    t = title.strip()
    n = len(t)
    issues, good = [], []
    if n > HARD: issues.append(("length", f"{n} characters - YouTube's hard limit is {HARD}"))
    elif n > DESKTOP: issues.append(("length", f"{n} characters - desktop search cuts near {DESKTOP}"))
    else: good.append(f"{n} characters, inside the {DESKTOP}-character desktop cut")
    if n > MOBILE:
        head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("mobile", f'a mobile feed shows about "{head}..." - check the subject survives'))
    caps = [w for w in t.split() if len(w) > 2 and w.isupper()]
    if len(caps) > 2: issues.append(("shouting", f"{len(caps)} all-caps words - two is the ceiling before it reads as spam"))
    elif caps: good.append(f"{len(caps)} all-caps word for emphasis")
    v = [w for w in words(t) if w in VAGUE]
    if v: issues.append(("vague", f"{', '.join(sorted(set(v)))} - swap for a number, a name or a date"))
    w = words(t)
    if 4 <= len(w) <= 7: good.append(f"{len(w)} words, inside the 4 to 7 sweet spot")
    elif len(w) > 9: issues.append(("wordy", f"{len(w)} words - views fall steadily past 7"))
    nums = re.findall(r"\d[\d,.]*%?", t)
    if re.search(r"\b20[2-3]\d\b", t): issues.append(("year", "a year in the title - linked to 19% fewer median views"))
    elif nums: issues.append(("number", f"carries a number ({', '.join(nums[:3])}) - numbers average 11% fewer views; keep it only if it is the hook"))
    if "?" in t: issues.append(("question", "question titles get the fewest views (-14%) - make it a statement"))
    if re.search(r"[:|]", t): issues.append(("colon-pipe", "colon or pipe - linked to 15% fewer views; put the place in the sentence"))
    if "!" in t: issues.append(("exclaim", "exclamation mark - linked to 9% fewer views"))
    if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", t): issues.append(("emoji", "emoji - linked to 18% fewer views"))
    if "..." in t or "\u2026" in t: good.append("ellipsis, the one punctuation mark linked to more views (+21%)")
    if set(w) & FIRST: good.append("first person (I/we), the strongest point of view (+30%)")
    elif set(w) & SECOND: issues.append(("you-title", "second person is the weakest point of view unless the angle is fear or desire"))
    if set(w) & NEG: good.append("negative tension (negative titles average 20% more views)")
    front = [w for w in words(t)[:3] if w not in STOP]
    if not front: issues.append(("front-load", "the first three words are all filler - move the subject forward"))
    if thumb:
        tw, hw = set(words(t)) - STOP, set(words(thumb)) - STOP
        shared = tw & hw
        if shared:
            issues.append(("duplicate", f"thumbnail repeats the title on {', '.join(sorted(shared))} - "
                                        "the thumbnail should say what the title does not"))
        else:
            good.append("thumbnail and title carry different words")
        if len(words(thumb)) > 1:
            issues.append(("thumb-length", f"{len(words(thumb))} words on the thumbnail - one word gets 42% more views than a phrase; no text is safest"))
        if "?" in thumb: issues.append(("thumb-question", "a question on the thumbnail performs worst of all text types"))
    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good}

def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} chars   score {r['score']}/100")
    for k, m in r["issues"]: print(f"    x  {k:<12} {m}")
    for m in r["good"]:      print(f"    ok              {m}")

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    thumb = a[a.index("--thumb") + 1] if "--thumb" in a else None
    if "--title" in a:
        rows = [check(a[a.index("--title") + 1], thumb)]
    elif a and os.path.exists(a[0]):
        rows = [check(l, thumb) for l in open(a[0]).read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1)
    rows.sort(key=lambda r: -r["score"])
    if as_json: print(json.dumps(rows, indent=1)); return
    for r in rows: show(r)
    print()

if __name__ == "__main__":
    main()
