# Where the words sit on one line of a card source: runs of text columns, split at gaps wide enough to be a space.
import sys, numpy as np
from PIL import Image
sys.path.insert(0, sys.argv[1])
import cards as C
U = C.U
def srcs():
    wa = Image.open(U + C.FILES['msg_a']).convert('RGB'); box = (30, 0, 1035, 242); a = wa.crop(box)
    mA = C.bubble_mask(a, (400 - box[0], 30 - box[1])); ys, xs = np.where(mA > 0); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    m50 = Image.open(U + C.FILES['msg_c']).convert('RGB'); mC = C.bubble_mask(m50, (500, 30)); ys, xs = np.where(mC > 0); bc = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    d = Image.open(U + C.FILES['dash']).convert('RGB'); tbl = d.crop((582, 852, 1110, 1064)); chip = d.crop((662, 97, 994, 149))
    B = Image.new('RGB', (tbl.width, chip.height + tbl.height), (255, 255, 255)); B.paste(chip, (2, 0)); B.paste(tbl, (0, chip.height))
    return {'A': a.crop(bb), 'B': B, 'C': m50.crop(bc)}
SR = srcs()
for key, y0, y1, gap in (('A', 30, 86, 9), ('A', 96, 152, 9), ('C', 94, 152, 9), ('B', 127, 158, 7), ('B', 208, 239, 7)):
    arr = np.array(SR[key]).astype(np.int16)[y0:y1]
    bg = np.median(arr.reshape(-1, 3), 0); col = (np.abs(arr - bg).max(2) > 70).sum(0) > 0
    xs = np.where(col)[0]; runs = []; s = xs[0]; p = xs[0]
    for x in xs[1:]:
        if x - p > gap: runs.append((int(s), int(p))); s = x
        p = x
    runs.append((int(s), int(p)))
    print(key, 'rows', y0, y1, 'words', runs)
