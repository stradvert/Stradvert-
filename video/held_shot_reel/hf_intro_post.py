# HyperFrames index.html for the balcony intro post.
# One held shot. Lines land in the dark band above the skyline, so he, the tower and the sun stay clear.
# Motion: words pop in, the number counts up to the figure, an arrow draws down to the laptop, a ring marks him.
# gen_intro.py <project dir>
import sys, html
PROJ = sys.argv[1]
DUR = 14.0
Y = '#FCEF00'
S0, S1 = 1.12, 1.18          # picture scaled from the top edge: the dark band grows and the tower drops clear of the type
TOP = 268                    # first line starts under the apps' top bar
RX, RY, RR = 690, 1260, 170  # ring on him (output px, at the time his name lands)
AX, AY, AROT = 840, 1440, 20 # arrow tip, just above the laptop, and the head's rotation
QX, QY = 512, 640            # the small arrow under the last line

# (start, end, rows) ; a row is (text, size px, colour, font)
BEATS = [
    (0.20, 2.70, [("I'M RYAN.", 214, '#fff', 'lg'), ("I walk up to strangers for a living.", 41, '#fff', 'mo')]),
    (2.85, 5.55, [("STREET INTERVIEW ADS", 128, '#fff', 'lg'), ("FOR {n} BRANDS.", 160, Y, 'lg')]),
    (5.70, 8.30, [("ALL RUN FROM", 120, '#fff', 'lg'), ("THIS LAPTOP.", 170, Y, 'lg')]),
    (8.45, 11.00, [("LOOKING TO CONNECT WITH", 110, '#fff', 'lg'), ("PEOPLE BUILDING THINGS.", 122, Y, 'lg')]),
    (11.15, DUR, [("WHAT ARE YOU", 112, '#fff', 'lg'), ("BUILDING?", 184, Y, 'lg'), ("tell me in the comments", 40, '#fff', 'mo')]),
]
clips, js, auds = [], [], []
def sfx(name, t, vol, dur):
    auds.append('<audio id="s%d" class="clip" data-start="%.3f" data-duration="%.2f" data-track-index="%d" data-volume="%.2f" src="assets/sfx/%s.mp3"></audio>' % (len(auds), t, dur, 20 + len(auds) % 4, vol, name))

for i, (t0, t1, rows) in enumerate(BEATS):
    inner, k = '', 0
    last = i == len(BEATS) - 1
    for r, (text, size, col, font) in enumerate(rows):
        words = ''
        for w in text.split(' '):
            w_html = '<span id="num">0</span>+' if w == '{n}' else html.escape(w)
            words += '<span id="b%dw%d" class="w">%s</span> ' % (i, k, w_html)
            at = t0 + 0.04 + k * (0.085 if font == 'lg' else 0.045) + r * 0.14
            js.append('tl.fromTo("#b%dw%d",{opacity:0,y:40,scale:1.2},{opacity:1,y:0,scale:1,duration:0.2,ease:"back.out(2.4)"},%.3f);' % (i, k, at))
            k += 1
        inner += '<div class="row %s" style="font-size:%dpx;color:%s">%s</div>' % (font, size, col, words)
    clips.append('<div id="b%d" class="clip beat" data-start="%.3f" data-duration="%.3f" data-track-index="2" style="z-index:10"><div id="b%di" class="stack" style="top:%dpx">%s</div></div>' % (i, t0, t1 - t0, i, TOP, inner))
    if not last: js.append('tl.to("#b%di",{opacity:0,y:-26,duration:0.15,ease:"power2.in"},%.3f);' % (i, t1 - 0.16))
    sfx('whoosh-short', max(0, t0 - 0.05), 0.30, 0.55)
    sfx('pop', t0 + (1.10 if i == 1 else 0.45), 0.34, 0.70)

# the number counts up and lands on the figure
c0 = BEATS[1][0] + 0.48
js.append('const cnt={v:0}; tl.to(cnt,{v:200,duration:0.62,ease:"power2.out",onUpdate:function(){document.getElementById("num").textContent=Math.round(cnt.v);}},%.3f);' % c0)
js.append('tl.fromTo("#num",{scale:1.25},{scale:1,duration:0.22,ease:"back.out(3)",immediateRender:false},%.3f);' % (c0 + 0.62))

# a ring on him as his name lands
clips.append('<div id="ring" class="clip beat" data-start="0.550" data-duration="1.900" data-track-index="3" style="z-index:9"><svg width="1080" height="1920" viewBox="0 0 1080 1920"><circle id="rc" cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="9" stroke-dasharray="100 120" pathLength="100" transform="rotate(-90 %d %d)"/></svg></div>' % (RX, RY, RR, Y, RX, RY))
js.append('tl.fromTo("#rc",{strokeDashoffset:110},{strokeDashoffset:0,duration:0.45,ease:"power2.out"},0.560);')
js.append('tl.to("#rc",{opacity:0,duration:0.25},2.150);')

# an arrow from the line down to the laptop
a0 = BEATS[2][0] + 0.75
path = 'M 925 600 C 1040 800, 1030 1180, %d %d' % (AX, AY)
clips.append('<div id="arr" class="clip beat" data-start="%.3f" data-duration="%.3f" data-track-index="3" style="z-index:9"><svg id="arrs" width="1080" height="1920" viewBox="0 0 1080 1920"><path id="ap" d="%s" fill="none" stroke="%s" stroke-width="10" stroke-dasharray="100 120" pathLength="100"/><path id="ah" d="M -34 -30 L 0 0 L 30 -36" fill="none" stroke="%s" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" transform="translate(%d %d) rotate(%d)"/></svg></div>' % (a0, BEATS[2][1] - a0, path, Y, Y, AX, AY, AROT))
js.append('tl.fromTo("#ap",{strokeDashoffset:110},{strokeDashoffset:0,duration:0.5,ease:"power2.inOut"},%.3f);' % (a0 + 0.02))
js.append('tl.fromTo("#ah",{opacity:0},{opacity:1,duration:0.08},%.3f);' % (a0 + 0.46))
js.append('tl.to("#arrs",{opacity:0,duration:0.15},%.3f);' % (BEATS[2][1] - 0.16))
sfx('click-soft', a0 + 0.48, 0.40, 0.40)

# the last line: a small arrow that nudges down towards the comments
q0 = BEATS[4][0]
clips.append('<div id="qarr" class="clip beat" data-start="%.3f" data-duration="%.3f" data-track-index="3" style="z-index:11"><svg id="qa" style="position:absolute;left:%dpx;top:%dpx" width="56" height="56" viewBox="0 0 56 56"><path d="M28 5 V44 M11 28 L28 46 L45 28" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg></div>' % (q0 + 0.90, DUR - q0 - 0.90, QX, QY, Y))
js.append('tl.fromTo("#qa",{opacity:0,y:-16},{opacity:1,y:0,duration:0.22,ease:"power2.out"},%.3f);' % (q0 + 0.92))
for n in range(3): js.append('tl.to("#qa",{y:14,duration:0.2,ease:"power1.inOut",yoyo:true,repeat:1},%.3f);' % (q0 + 1.25 + n * 0.5))

# slow push, held from the top edge
js.append('tl.fromTo("#cam",{scale:%.3f},{scale:%.3f,duration:%.2f,ease:"none"},0);' % (S0, S1, DUR))

page = """<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; font-family: 'Montserrat', sans-serif; }
#cam { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 540px 0px; }
.full { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }
#shade { position: absolute; left: 0; top: 0; width: 1080px; height: 900px; background: linear-gradient(to bottom, rgba(0,0,0,.82), rgba(0,0,0,.6) 52%, rgba(0,0,0,0)); z-index: 5; }
.beat { position: absolute; inset: 0; }
.stack { position: absolute; left: 40px; width: 1000px; text-align: center; }
.row { line-height: .97; white-space: nowrap; }
.row.lg { font-family: 'League Gothic'; letter-spacing: 1.5px; text-shadow: 0 6px 28px rgba(0,0,0,.75); }
.row.mo { font-weight: 700; margin-top: 16px; text-shadow: 0 3px 14px rgba(0,0,0,.9); }
.w { display: inline-block; margin: 0 5px; }
#num { display: inline-block; }
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="@DUR@" data-width="1080" data-height="1920">
<div id="cam" style="z-index:1"><video id="base" class="clip full" data-start="0" data-duration="@DUR@" data-track-index="0" src="assets/base.mp4" muted playsinline></video></div>
<div id="shade"></div>
@CLIPS@
@AUDS@
</div>
<script>
const tl = gsap.timeline({ paused: true });
@JS@
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body></html>
"""
page = page.replace('@DUR@', '%.3f' % DUR).replace('@CLIPS@', '\n'.join(clips)).replace('@AUDS@', '\n'.join(auds)).replace('@JS@', '\n'.join(js))
open(PROJ + '/index.html', 'w').write(page)
print('balcony intro', DUR, 's,', len(clips), 'clips', len(auds), 'sounds')
