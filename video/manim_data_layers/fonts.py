# Brand fonts (woff2, OFL) -> static TTFs in ~/.fonts so Manim (Pango) can load them by family name.
# usage: python3 fonts.py ../square_trailer_edit/fonts      then: fc-cache -f
import os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

src = sys.argv[1] if len(sys.argv) > 1 else "../square_trailer_edit/fonts"
dst = os.path.expanduser("~/.fonts")
os.makedirs(dst, exist_ok=True)


def rename(f, fam):
    for rec in f["name"].names:
        if rec.nameID in (1, 4, 16):
            rec.string = fam
        elif rec.nameID in (2, 17):
            rec.string = "Regular"
        elif rec.nameID == 6:
            rec.string = fam.replace(" ", "")
    return f


a = TTFont(f"{src}/anton-latin-400-normal.woff2")
a.flavor = None
rename(a, "Anton").save(f"{dst}/Anton.ttf")
for fam, wght, wdth in (("Archivo XB", 800, 100), ("Archivo SB", 600, 100), ("Archivo XBC", 800, 80)):
    f = TTFont(f"{src}/archivo-latin-wdth-normal.woff2")
    f.flavor = None
    f = instancer.instantiateVariableFont(f, {"wght": wght, "wdth": wdth})
    rename(f, fam).save(f"{dst}/{fam.replace(' ', '')}.ttf")
print("saved to", dst, ": Anton, Archivo XB, Archivo SB, Archivo XBC. Now run: fc-cache -f")
