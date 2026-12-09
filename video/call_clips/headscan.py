"""headscan.py <spec> [<spec> ...] : b-roll that plays while a hook's headline is up, for every hook of each spec.
The glass panel covers the top of the picture, so each shot listed needs its own framing for that shape and hook.
Look at every one at full size, then again on the finished file with hl.py."""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng
for name in sys.argv[1:]:
    spec = importlib.import_module(name).SPEC
    for h, hk in spec['hooks'].items():
        if not hk.get('head'): continue
        t0, t1 = hk.get('head_t', (0.0, 4.2))
        plan = eng.make_plan(spec, h)
        hits = [b for b in plan['broll'] if b.get('clip') and b['o0'] < t1 and b['o1'] > t0]
        for b in hits:
            print(f"{spec['name']} hook {h}: {b['clip']} {b['o0']:.2f} to {b['o1']:.2f} s, headline {t0:.1f} to {t1:.1f} s, "
                  f"focus {b.get('focus', 'clip default')} zoom {b.get('zoom', 'clip default')}")
        if not hits: print(f"{spec['name']} hook {h}: no b-roll under the headline")
