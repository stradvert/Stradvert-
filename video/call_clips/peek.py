"""peek.py t [t ...] : source frames of the calls file with the face box and a ruler, as one sheet."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng, numpy as np, cv2
from PIL import Image, ImageDraw
ts = [float(x) for x in sys.argv[1:]]
ims = []
for t in ts:
    r = eng.Reader(eng.SRC, t); fr = r.read(); r.close()
    fc = eng.faces_in(eng.SRC, t, t + 0.4, fps=6)
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    for y in range(0, 1080, 100): d.line([0, y, 30, y], fill=(255, 255, 0), width=3); d.text((34, y - 6), str(y), fill=(255, 255, 0))
    for x in range(0, 1920, 200): d.line([x, 0, x, 30], fill=(255, 255, 0), width=3); d.text((x + 4, 32), str(x), fill=(255, 255, 0))
    for f in fc[:1]:
        print(t, f)
    ims.append(im.resize((960, 540), Image.LANCZOS))
cols = 2; rows = (len(ims) + 1) // 2
sh = Image.new('RGB', (cols * 960, rows * 540))
for k, im in enumerate(ims): sh.paste(im, ((k % cols) * 960, (k // cols) * 540))
o = eng.C + '/out/st/peek_%d.jpg' % int(ts[0]); sh.save(o, quality=85); print(o)
