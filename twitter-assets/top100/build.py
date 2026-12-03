"""Builds ../03-dtc-top100.html from brands.json.

brands.json rows: [display name, active ad count, domain, source]
  source "v" = Meta Ad Library read via Virlo, "a" = via AdWhispr live check.
A brand shows its logo when logos/<domain>.png exists, otherwise a monogram tile.
Run: python3 build.py && (cd .. && NODE_PATH=/opt/node-tools/node_modules node render.js)
"""
import html
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
PULLED = "3 Dec 2026"
CHECKED = "120+"

rows = json.load(open(os.path.join(HERE, "brands.json")))
rows.sort(key=lambda r: -r[1])
top = rows[:100]
assert len(top) == 100, len(top)

TIERS = [
    ("No. 1", 1, "#f43f5e"), ("2 to 5", 4, "#f97316"), ("6 to 10", 5, "#f59e0b"),
    ("11 to 20", 10, "#eab308"), ("21 to 30", 10, "#84cc16"), ("31 to 40", 10, "#22c55e"),
    ("41 to 50", 10, "#14b8a6"), ("51 to 60", 10, "#06b6d4"), ("61 to 70", 10, "#3b82f6"),
    ("71 to 80", 10, "#6366f1"), ("81 to 90", 10, "#8b5cf6"), ("91 to 100", 10, "#d946ef"),
]
MONO = ["#1f2937", "#7c2d12", "#14532d", "#1e3a8a", "#581c87", "#831843", "#134e4a", "#713f12", "#374151", "#312e81"]


def tile(name, dom):
    logo = os.path.join(HERE, "logos", dom + ".png")
    if os.path.exists(logo):
        return f'<div class="logo"><img src="top100/logos/{dom}.png" alt=""></div>'
    words = [w for w in name.replace(".", " ").replace("\\", " ").split() if w[0].isalnum()]
    ini = (words[0][0] + words[1][0]) if len(words) > 1 else words[0][:2]
    colour = MONO[sum(map(ord, name)) % len(MONO)]
    return f'<div class="logo mono" style="background:{colour}">{html.escape(ini.upper())}</div>'


cells, bands, i = [], [], 0
for r, (label, n, colour) in enumerate(TIERS, start=1):
    bands.append(f'<div class="band" style="grid-row:{r};background:{colour}14"></div>')
    bands.append(f'<div class="tier" style="grid-row:{r};background:{colour}33;color:#1a1a1a"><b style="background:{colour}"></b>{label}</div>')
    for c in range(n):
        name, ads, dom, _ = top[i]
        i += 1
        cells.append(
            f'<div class="cell" style="grid-row:{r};grid-column:{c + 2}">{tile(name, dom)}'
            f'<div class="nm">{html.escape(name)}</div><div class="ct">{ads:,}</div></div>'
        )

first, nxt = top[0], top[1:4]
median = int(statistics.median(r[1] for r in top))
callout = f"""
<div class="callout">
  <div class="big">{first[1]:,}</div>
  <div class="txt"><b>live ads at {html.escape(first[0])}.</b> More than #2, #3 and #4 combined ({sum(r[1] for r in nxt):,}).</div>
  <div class="rule"></div>
  <div class="txt">Every brand in the top 10 has <b>{(top[9][1] // 100) * 100:,}+ ads</b> live. The median across all 100 is <b>{median:,}</b>.</div>
</div>"""

page = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1080px; height: 1350px; background: #f4f3ef; color: #141414; font-family: Inter, sans-serif; -webkit-font-smoothing: antialiased; }}
  .page {{ width: 1080px; height: 1350px; padding: 34px 30px 22px; display: flex; flex-direction: column; overflow: hidden; }}
  .head {{ display: flex; justify-content: space-between; align-items: flex-start; }}
  h1 {{ font-family: "Inter Display", Inter, sans-serif; font-weight: 800; font-size: 41px; line-height: 1.05; letter-spacing: -0.02em; }}
  .sub {{ font-size: 15.5px; color: #6b6a66; margin-top: 9px; font-weight: 500; }}
  .badge {{ flex: none; margin-top: 4px; font-size: 13px; font-weight: 700; padding: 8px 13px; border-radius: 999px; background: #141414; color: #f4f3ef; white-space: nowrap; }}
  .grid {{ flex: 1; margin-top: 18px; display: grid; grid-template-columns: 92px repeat(10, 1fr); grid-template-rows: repeat(12, 1fr); row-gap: 5px; column-gap: 0; position: relative; }}
  .band {{ grid-column: 2 / 12; border-radius: 0 12px 12px 0; }}
  .tier {{ grid-column: 1; border-radius: 12px 0 0 12px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; font-weight: 800; font-size: 15px; letter-spacing: -0.01em; }}
  .tier b {{ width: 22px; height: 4px; border-radius: 2px; display: block; }}
  .cell {{ display: flex; flex-direction: column; align-items: center; justify-content: center; min-width: 0; padding: 0 3px; }}
  .logo {{ width: 44px; height: 44px; border-radius: 11px; background: #fff; border: 1px solid #e2e0da; overflow: hidden; display: flex; align-items: center; justify-content: center; }}
  .logo img {{ width: 100%; height: 100%; object-fit: contain; }}
  .logo.mono {{ border: 0; color: #fff; font-weight: 800; font-size: 16px; letter-spacing: -0.02em; }}
  .nm {{ margin-top: 5px; font-size: 11.5px; font-weight: 700; line-height: 1.1; max-width: 100%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .ct {{ margin-top: 2px; font-size: 11.5px; font-weight: 500; color: #6b6a66; font-variant-numeric: tabular-nums; }}
  .callout {{ grid-column: 8 / 12; grid-row: 1 / 4; margin: 8px 8px 8px 0; background: #141414; color: #f4f3ef; border-radius: 16px; padding: 20px 22px; display: flex; flex-direction: column; justify-content: center; z-index: 2; }}
  .callout .big {{ font-family: "Inter Display", Inter, sans-serif; font-weight: 800; font-size: 60px; line-height: 1; letter-spacing: -0.03em; color: #ffd60a; }}
  .callout .txt {{ font-size: 15.5px; line-height: 1.35; margin-top: 8px; color: #cfcdc6; font-weight: 500; }}
  .callout .txt b {{ color: #fff; font-weight: 700; }}
  .callout .rule {{ height: 1px; background: #3a3a3a; margin-top: 14px; }}
  .foot {{ display: flex; justify-content: space-between; align-items: center; margin-top: 12px; font-size: 12.5px; color: #6b6a66; font-weight: 500; }}
  .foot .by {{ color: #141414; font-weight: 800; letter-spacing: 0.06em; display: flex; align-items: center; gap: 8px; }}
  .foot .by i {{ width: 10px; height: 10px; border-radius: 50%; background: #ffd60a; border: 1px solid #141414; display: block; }}
</style>
</head>
<body>
<div class="page">
  <div class="head">
    <div>
      <h1>The DTC brands running the most Meta ads right now</h1>
      <div class="sub">Ranked by active ads in the Meta Ad Library, all countries. {CHECKED} DTC brands checked, top 100 shown.</div>
    </div>
    <div class="badge">Data: Meta Ad Library · {PULLED}</div>
  </div>
  <div class="grid">
    {''.join(bands)}
    {''.join(cells)}
    {callout}
  </div>
  <div class="foot">
    <div>Active ad counts read live from the Meta Ad Library on {PULLED}. Counts move daily. Number under each brand = ads live.</div>
    <div class="by"><i></i>RYAN TREVIS · STRADVERT</div>
  </div>
</div>
</body>
</html>
"""
out = os.path.join(HERE, "..", "03-dtc-top100.html")
open(out, "w").write(page)
print("wrote", os.path.normpath(out))
print("top 5:", [(r[0], r[1]) for r in top[:5]])
print("#100:", top[99][0], top[99][1], "| median", median, "| left out:", [(r[0], r[1]) for r in rows[100:]])
