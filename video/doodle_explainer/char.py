# Ryan as a flat editorial cartoon (not anime): squarer jaw, small eyes, thick brows, navy cap, black hoodie, cream T-shirt.
# Brand colours for the accents: black and his yellow. Expressions are carried by brows and mouth only.
import sys, os
INK = '#111114'; SK = '#f3d2bb'; SK2 = '#e2b499'; SK3 = '#d9a98c'; HAIR = '#e9cf8a'; HAIR2 = '#c9a95e'
CAP = '#1f2b47'; CAP2 = '#162036'; HOOD = '#232327'; HOOD2 = '#18181b'; TEE = '#eee5d2'; BROW = '#8a6a3a'
SW = 6

def body():
    return f'''
  <path d="M20,610 C30,520 80,476 168,458 C210,450 238,440 252,424 L348,424 C362,440 390,450 432,458 C520,476 570,520 580,610 Z" fill="{HOOD}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M104,610 C110,556 128,516 160,494" fill="none" stroke="{HOOD2}" stroke-width="12" stroke-linecap="round"/>
  <path d="M496,610 C490,556 472,516 440,494" fill="none" stroke="{HOOD2}" stroke-width="12" stroke-linecap="round"/>
  <path d="M250,428 C262,468 280,520 284,610 L316,610 C320,520 338,468 350,428 Z" fill="{TEE}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M182,452 C206,474 236,474 252,430" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linecap="round"/>
  <path d="M418,452 C394,474 364,474 348,430" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linecap="round"/>
  <path d="M238,474 L234,566" stroke="#d8d4cc" stroke-width="6" stroke-linecap="round"/>
  <path d="M362,474 L366,566" stroke="#d8d4cc" stroke-width="6" stroke-linecap="round"/>
  <path d="M252,370 L252,438 C276,452 324,452 348,438 L348,370 Z" fill="{SK}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M254,380 C280,410 320,410 346,380 L346,400 C320,428 280,428 254,400 Z" fill="{SK2}"/>
'''

def head():
    return f'''
  <path d="M182,214 L180,300 C178,316 186,318 192,312 Z" fill="{HAIR}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M418,214 L420,300 C422,316 414,318 408,312 Z" fill="{HAIR}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M176,282 C160,276 156,300 160,318 C164,338 178,344 188,338 Z" fill="{SK}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M424,282 C440,276 444,300 440,318 C436,338 422,344 412,338 Z" fill="{SK}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M186,214 L188,300 C190,358 214,408 256,430 C282,442 318,442 344,430 C386,408 410,358 412,300 L414,214 Z" fill="{SK}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M190,336 C196,376 222,412 258,428 C282,438 318,438 342,428 C378,412 404,376 410,336 C396,382 360,408 300,410 C240,408 204,382 190,336 Z" fill="{SK3}" opacity="0.45"/>
  <path d="M188,232 C230,250 370,250 412,232 L414,214 L186,214 Z" fill="{SK2}" opacity="0.9"/>
  <path d="M187,240 L212,246 L206,298 L189,304 Z" fill="{HAIR}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <path d="M413,240 L388,246 L394,298 L411,304 Z" fill="{HAIR}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <path d="M300,318 L290,364 C294,372 304,374 314,368" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
'''

def eye(cx, cy, look=0, open_=1.0, lid=0.0):
    h = 13 * open_
    ix = cx + look * 6
    top = cy - h + lid * h
    return f'''
  <path d="M{cx-24},{cy} C{cx-14},{cy-h} {cx+14},{cy-h} {cx+24},{cy-1} C{cx+14},{cy+h*0.75} {cx-14},{cy+h*0.75} {cx-24},{cy} Z" fill="#fbf8f2"/>
  <clipPath id="c{cx}"><path d="M{cx-24},{cy} C{cx-14},{cy-h} {cx+14},{cy-h} {cx+24},{cy-1} C{cx+14},{cy+h*0.75} {cx-14},{cy+h*0.75} {cx-24},{cy} Z"/></clipPath>
  <g clip-path="url(#c{cx})"><circle cx="{ix}" cy="{cy}" r="10.5" fill="#33496b"/><circle cx="{ix}" cy="{cy}" r="5" fill="#0d1018"/><circle cx="{ix-3}" cy="{cy-4}" r="2.4" fill="#fff"/>
  <rect x="{cx-26}" y="{cy-h-4}" width="52" height="{lid*h*1.2+4}" fill="{SK2}"/></g>
  <path d="M{cx-26},{cy+1} C{cx-14},{top-2} {cx+14},{top-2} {cx+26},{cy-1}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'''

def brows(l, r):
    # each brow: (inner y, outer y) offsets from the default line
    li, lo = l; ri, ro = r
    return f'''
  <path d="M{218},{290+lo} C{232},{282+lo} {256},{280+li} {274},{286+li}" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>
  <path d="M{218},{290+lo} C{232},{282+lo} {256},{280+li} {274},{286+li}" fill="none" stroke="{BROW}" stroke-width="7" stroke-linecap="round"/>
  <path d="M{382},{290+ro} C{368},{282+ro} {344},{280+ri} {326},{286+ri}" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>
  <path d="M{382},{290+ro} C{368},{282+ro} {344},{280+ri} {326},{286+ri}" fill="none" stroke="{BROW}" stroke-width="7" stroke-linecap="round"/>'''

def mouth(kind):
    if kind == 'neutral':
        return f'<path d="M274,396 Q300,404 326,394" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>'
    if kind == 'smirk':
        return f'<path d="M276,400 Q298,404 318,396 Q326,392 332,384" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>'
    if kind == 'open':
        return f'<path d="M282,390 Q300,386 318,390 Q318,414 300,416 Q282,414 282,390 Z" fill="#5a2228" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    if kind == 'grin':
        return f'''<path d="M266,386 Q300,396 334,386 Q328,414 300,416 Q272,414 266,386 Z" fill="#fbf8f2" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>
  <path d="M272,400 Q300,406 328,400" fill="none" stroke="{INK}" stroke-width="2.5" opacity="0.5"/>'''
    if kind == 'set':
        return f'<path d="M276,398 L324,396" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/><path d="M322,396 Q330,393 334,388" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
    return ''

def cap():
    return f'''
  <path d="M168,222 C164,128 226,72 300,72 C374,72 436,128 432,222 Z" fill="{CAP}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  <path d="M300,74 L300,210" stroke="{CAP2}" stroke-width="5"/>
  <path d="M232,92 C214,128 206,176 208,216" fill="none" stroke="{CAP2}" stroke-width="5"/>
  <path d="M368,92 C386,128 394,176 392,216" fill="none" stroke="{CAP2}" stroke-width="5"/>
  <ellipse cx="300" cy="74" rx="15" ry="7" fill="{CAP2}" stroke="{INK}" stroke-width="4"/>
  <path d="M272,158 C280,138 294,140 292,154 C290,168 306,168 312,148 C316,138 326,138 326,148 C326,158 336,160 342,150" fill="none" stroke="#f1eee6" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M146,216 C210,226 390,226 454,216 C466,234 454,258 432,264 C372,282 228,282 168,264 C146,258 134,234 146,216 Z" fill="{CAP2}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
'''

EXPR = {   # eyes (look, open, lid), brows ((inner, outer) left, right), mouth
    'neutral':   dict(eyes=(0, 1.0, 0.15), brows=((0, 0), (0, 0)), mouth='neutral'),
    'surprised': dict(eyes=(0, 1.4, 0.0), brows=((-7, -5), (-7, -5)), mouth='open'),
    'grin':      dict(eyes=(0, 0.85, 0.2), brows=((-4, -2), (-4, -2)), mouth='grin'),
    'smirk':     dict(eyes=(1, 0.8, 0.45), brows=((5, 4), (-8, -5)), mouth='smirk'),
    'focused':   dict(eyes=(0, 0.85, 0.35), brows=((10, -2), (10, -2)), mouth='set'),
    'smile':     dict(eyes=(0, 0.95, 0.2), brows=((-2, 0), (-2, 0)), mouth='smirk'),
}

def svg(name):
    e = EXPR[name]; look, op, lid = e['eyes']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 610" width="600" height="610">
{body()}{head()}{eye(250, 322, look, op, lid)}{eye(350, 322, look, op, lid)}{brows(*e['brows'])}{mouth(e['mouth'])}{cap()}
</svg>'''

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k in EXPR: open(f'{out}/char_{k}.svg', 'w').write(svg(k))
