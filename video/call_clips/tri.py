"""tri.py <out.jpg> <scale> <sheet.jpg> [...] : check sheets side by side at a smaller size (one look for a set of hooks)."""
import sys
from PIL import Image
s = float(sys.argv[2]); ims = []
for p in sys.argv[3:]:
    im = Image.open(p).convert('RGB'); ims.append(im.resize((int(im.width * s), int(im.height * s))))
m = Image.new('RGB', (sum(i.width for i in ims) + 8 * (len(ims) - 1), max(i.height for i in ims)), (60, 60, 60)); x = 0
for i in ims: m.paste(i, (x, 0)); x += i.width + 8
m.save(sys.argv[1], quality=88); print(sys.argv[1], m.size)
