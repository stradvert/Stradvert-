"""One body, several hooks: write a ready-to-build ad folder for each hook of an angle.

    python ads/engine/variants.py <angle_dir>

<angle_dir>/script.json holds the body once ("lines") and the openings under "hooks":
    "hooks": {"a": {"pull": "proof", "say": "...", "show": "..."}, "b": {...}, "c": {...}}
For each hook this writes <angle_dir>/<id>/script.json = that hook as the first line + the body, with the voice takes
shared in <angle_dir>/takes, so the body is read once and every variant carries the very same read.
Then each <angle_dir>/<id> is an ordinary ad folder: vo.py, build.py <id>, mix.py and check.py all work on it.
A second hook on the same body is a new ad to the platform, so this is the cheap way to test openings.
"""
import json, os, sys


def main():
    angle = sys.argv[1]; m = json.load(open(os.path.join(angle, 'script.json'))); hooks = m.pop('hooks')
    for hid, h in hooks.items():
        cfg = dict(m); cfg['takes'] = '../takes'
        cfg['lines'] = [dict(id='hook', say=h['say'], show=h['show'])] + m['lines']
        d = os.path.join(angle, hid); os.makedirs(d, exist_ok=True)
        json.dump(cfg, open(os.path.join(d, 'script.json'), 'w'), indent=1, ensure_ascii=False)
        print(f"{d}: {sum(len(L['show'].split()) for L in cfg['lines'])} words · hook: {h['show']}")


if __name__ == '__main__':
    main()
