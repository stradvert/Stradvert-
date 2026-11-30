# mk_snd.py : run in the project folder. Writes snd.py for the vlog cut there, from ../snd_meme.py. A piece can set its own music level ('mg'), and the new cuts have sounds.
import os
B = os.getcwd()                                                   # the project folder
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # video/long_form_assembly


def patch(t, old, new, name=''):
    assert t.count(old) == 1, (name or old[:60], t.count(old))
    return t.replace(old, new)


t = open(R + '/snd_meme.py').read()
t = patch(t, "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'counter_reel'))",
          f"sys.path.insert(0, '{R}')\nsys.path.insert(0, '{R}/../counter_reel')", 'paths')
t = patch(t, "        if p['kind'] == 'sync' and p['src'] == 'C':\n            g = 0.0\n        level[a:b] = g",
          "        if p['kind'] == 'sync' and p['src'] == 'C':\n            g = 0.0\n        mg_ = (p.get('opts') or {}).get('mg', p.get('mg'))\n"
          "        if mg_ is not None:                                  # a piece, or a stretch, can set its own music level\n            g = mg_\n        level[a:b] = g", 'mg')
t = patch(t, "    if k == 'ask_no':\n        return ring.no_blip(), 0.7", '''    if k == 'cut':                                           # air on a hard cut
        return sy.whoosh(0.2, 0.7, 500, 5200), 0.55
    if k == 'stinger':                                       # a place title lands: a low hit under a short rush of air
        y = boom() * 0.8
        w_ = sy.whoosh(0.3, 0.8, 400, 4500)
        y[:len(w_)] += w_
        return y, 0.55
    if k == 'hit':
        return boom(), 0.7
    if k == 'ask_no':
        return ring.no_blip(), 0.7''', 'new cues')
open(B + '/snd.py', 'w').write(t)
print('snd.py', len(t.split('\n')), 'lines')
