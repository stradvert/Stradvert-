# brand_comp.py <out.html> [accent #FFD20A] [ink #111111] [font file name in fonts/, e.g. anton-latin-400-normal.woff2]
# A copy of counter_reel/comp.html in a client's look, for an ad that should read as the brand's own video:
# no caption plate (bold condensed caps, thick outline, hard offset shadow, the word being said in the accent colour),
# pills as accent panels with a black border and a hard shadow, white tags, cards with black borders, the X outlined in black.
# The layout, timing and data.json format are the same as comp.html, so chunk_build.py drives it unchanged (gfx.COMP).
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
acc = sys.argv[2] if len(sys.argv) > 2 else '#FFD20A'
ink = sys.argv[3] if len(sys.argv) > 3 else '#111111'
font = sys.argv[4] if len(sys.argv) > 4 else 'anton-latin-400-normal.woff2'
s = open(f'{HERE}/../counter_reel/comp.html').read()
rep = [
    ("@font-face{font-family:MI;font-weight:900;font-style:italic;src:url(fonts/montserrat-latin-900-italic.woff2)}",
     "@font-face{font-family:MI;font-weight:900;font-style:italic;src:url(fonts/montserrat-latin-900-italic.woff2)}\n"
     f"@font-face{{font-family:A;src:url(fonts/{font})}}"),
    (".pill{position:absolute;left:50%;top:150px;background:#fff;color:#111;border-radius:44px;padding:22px 44px 24px;font-weight:800;font-size:50px;line-height:1.18;letter-spacing:-.2px;text-align:center;white-space:nowrap;box-shadow:0 18px 50px rgba(0,0,0,.35);opacity:0;z-index:20}",
     f".pill{{position:absolute;left:50%;top:150px;background:{acc};color:{ink};border:7px solid {ink};border-radius:20px;padding:12px 34px 16px;font-family:A;font-weight:400;font-size:66px;line-height:1.12;letter-spacing:.6px;text-transform:uppercase;text-align:center;white-space:nowrap;box-shadow:12px 12px 0 {ink};opacity:0;z-index:20}}"),
    (".hl i{position:absolute;left:-8px;right:-8px;top:4px;bottom:2px;background:#FCEF00;border-radius:9px;z-index:-1;transform-origin:left center}",
     f".hl i{{position:absolute;left:-10px;right:-10px;top:2px;bottom:0;background:#fff;border:5px solid {ink};border-radius:12px;z-index:-1;transform-origin:left center}}"),
    (".sub{position:absolute;left:50%;top:340px;background:rgba(17,17,17,.88);border-radius:30px;padding:12px 30px 14px;font-weight:600;font-size:38px;white-space:nowrap;box-shadow:0 12px 34px rgba(0,0,0,.3);opacity:0;z-index:20}",
     f".sub{{position:absolute;left:50%;top:340px;background:#fff;color:{ink};border:6px solid {ink};border-radius:16px;padding:6px 26px 9px;font-family:A;font-size:44px;letter-spacing:.6px;text-transform:uppercase;white-space:nowrap;box-shadow:8px 8px 0 {ink};opacity:0;z-index:20}}"),
    (".ov{position:absolute;opacity:0;z-index:23;border:10px solid #fff;border-radius:14px;background:#fff;box-shadow:0 22px 50px rgba(0,0,0,.5)}",
     f".ov{{position:absolute;opacity:0;z-index:23;border:9px solid {ink};border-radius:22px;background:{ink};box-shadow:14px 14px 0 {ink}}}"),
    ("#cap{position:absolute;left:50%;top:1250px;border-radius:26px;padding:12px 16px;font-weight:800;font-size:66px;letter-spacing:.2px;white-space:nowrap;opacity:0;background:rgba(17,17,17,.88);box-shadow:0 16px 44px rgba(0,0,0,.35);z-index:25}",
     f"#cap{{position:absolute;left:50%;top:1240px;padding:0;font-family:A;font-weight:400;font-size:96px;line-height:1.1;letter-spacing:1.5px;text-transform:uppercase;white-space:nowrap;opacity:0;color:#fff;-webkit-text-stroke:15px {ink};paint-order:stroke fill;text-shadow:7px 8px 0 {ink};z-index:25}}"),
    ("#cap span{display:inline-block;padding:6px 14px;margin:0 1px;border-radius:14px}", "#cap span{display:inline-block;padding:0 9px;margin:0}"),
    ("#cap span.on{background:#FCEF00;color:#111}", f"#cap span.on{{color:{acc}}}"),
    ('stroke="#fff" stroke-width="96"/><path d="M95 95L345 345M345 95L95 345" stroke="#FF3B30" stroke-width="66"/>',
     f'stroke="{ink}" stroke-width="100"/><path d="M95 95L345 345M345 95L95 345" stroke="#FF3B30" stroke-width="64"/>'),
    ("'150px \"Noto Color Emoji\"']", "'150px \"Noto Color Emoji\"','60px A']"),
]
for a, b in rep:
    if s.count(a) != 1: raise SystemExit(f'comp.html changed, cannot find: {a[:70]}')
    s = s.replace(a, b)
open(out, 'w').write(s); print('wrote', out)
