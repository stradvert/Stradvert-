# prefinal.py : render, with FINAL=1 (no draft label, no timecode, no chips), every piece that does not wait for his voice, into this folder's seg/.
# The voiceover cut then only has to render the pieces that changed: match by what a piece shows (the same key as reseg.py).
import os, sys, json
os.environ['FINAL'] = '1'
import la
assert la.FINAL
la.TL = la.Timeline()
la.TR = json.load(open(la.B + '/tracks.json')) if os.path.exists(la.B + '/tracks.json') else {}
sel = [p['i'] for p in la.TL.P if not (p['kind'] == 'vo' and not p.get('snd'))]
sel = [i for i in sel if not os.path.exists(f"{la.B}/seg/{i:04d}.mp4")]
print('to render', len(sel), 'of', len(la.TL.P), 'frames', sum(la.TL.P[i]['n'] for i in sel), flush=True)
from multiprocessing import Pool
with Pool(4) as pool:
    for k, _ in enumerate(pool.imap_unordered(la.render_piece, sel)):
        if k % 15 == 0:
            print('rendered', k, 'of', len(sel), flush=True)
print('PREFINAL_DONE', flush=True)
