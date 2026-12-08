# The three card sources before the tilt, at native size with a ruler, to read where a phrase sits.
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, sys.argv[1])
import cards as C
out = sys.argv[2]
U = C.U
wa = Image.open(U + C.FILES['msg_a']).convert('RGB'); box = (30, 0, 1035, 242); a = wa.crop(box)
mA = C.bubble_mask(a, (400 - box[0], 30 - box[1])); ys, xs = np.where(mA > 0); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); A = a.crop(bb)
m50 = Image.open(U + C.FILES['msg_c']).convert('RGB'); mC = C.bubble_mask(m50, (500, 30)); ys, xs = np.where(mC > 0); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); Cc = m50.crop(bb)
d = Image.open(U + C.FILES['dash']).convert('RGB'); tbl = d.crop((582, 852, 1110, 1064)); chip = d.crop((662, 97, 994, 149))
B = Image.new('RGB', (tbl.width, chip.height + tbl.height), (255, 255, 255)); B.paste(chip, (2, 0)); B.paste(tbl, (0, chip.height))
for nm, im in (('A', A), ('B', B), ('C', Cc)):
    sc = 2 if im.width < 700 else 1
    g = im.resize((im.width * sc, im.height * sc), Image.LANCZOS); dr = ImageDraw.Draw(g)
    for x in range(0, im.width, 50):
        dr.line([(x * sc, 0), (x * sc, g.height)], fill=(255, 0, 255) if x % 100 == 0 else (0, 200, 255), width=1); dr.text((x * sc + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(0, im.height, 25):
        dr.line([(0, y * sc), (g.width, y * sc)], fill=(255, 0, 255) if y % 50 == 0 else (0, 200, 255), width=1); dr.text((2, y * sc + 1), str(y), fill=(255, 255, 0))
    g.save(out + 'src_%s.png' % nm); print(nm, im.size, 'scale', sc)
    # text rows and columns: where the pixels differ most from the background
    arr = np.array(im).astype(np.int16); bg = np.median(arr.reshape(-1, 3), 0); df = np.abs(arr - bg).max(2) > 60
    rows = np.where(df.sum(1) > 3)[0]; runs = []; s = None; p = None
    for r in rows:
        if s is None: s = r
        elif r != p + 1: runs.append((s, p)); s = r
        p = r
    if s is not None: runs.append((s, p))
    print('  text rows', runs)
