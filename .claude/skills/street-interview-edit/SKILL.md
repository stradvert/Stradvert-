---
name: street-interview-edit
description: Ryan's fixed look for street interview reels on his own feed, taken from Part 2 of the LimeWire New York series. Captions on a dark plate with the word being said on a yellow block, a white headline pill with a yellow key word and a bracket line under it through the hook, a red X with a red edge flash on each no, emoji stickers on reactions, a location tag, a thin yellow progress bar. Use for every street interview reel for his own feed unless he names another style. Do not change the look unless he asks.
---

# Street interview edit (his fixed look)

On 10 Dec 2026 Ryan sent his own posted reel, Part 2 of the LimeWire New York series (cut on 27 Nov 2026 with
`video/counter_reel/`), with two lines: "Remember this edit style" and "Don't keep Changing it". The street interview
reels before that message each came out in a different look (glass panels, a row of boxes in a panel, captions with
no plate). That is what he means.

- This is the look for every street interview reel on his own feed, whatever engine cuts the footage.
- Nothing is added to it and nothing is taken off it unless he asks. No glass, panels, counters in a panel, loading
  bars, pixelated teases, "coming up" tags or chips on clips.
- When he asks for a change to the look, make it, and write it into this file the same day so the next reel has it.
- The cut itself (the story, the order, what stays in or out) still follows the street interview notes in `CLAUDE.md`.

## The look (measured on the posted file and in `video/counter_reel/comp.html`)

- 1080x1920, 30 fps. Full-bleed vertical footage, jump cuts with punch-ins, a light vignette, a soft shade over the
  top 560 px.
- Montserrat: 800 for captions and the pill, 600 for the bracket line and tags, 900 italic for the series tag.
  Colours: `#111`, white, yellow `#FCEF00`, red `#FF3B30` for the X.
- **Captions:** one line of 2 to 4 words, 800 at 66 px, white on a dark rounded plate (`rgba(17,17,17,.88)`, radius
  26) whose top sits at 1250 px. The word being said sits on a yellow block (radius 14) with dark text and a small pop.
  Verbatim, punctuation kept, swears starred (`f***ing`). On bodies, never on a head.
- **Headline pill:** white with dark text, 800 at 50 px, radius 44, top 150 px, on screen from the first frame to the
  end of the hook. One key word on a yellow wipe (`**word**`). A first person line that says what the video is, in
  the words of the video ("I was filming for **LimeWire**").
- **Bracket line:** under the pill (top 340 px), 600 at 38 px, white on the dark plate, lowercase in brackets. It lands
  about half a second after the pill and teases the turn of the story ("(then a stranger asked for the owner)").
  Pill and bracket line leave together when the hook ends.
- **Hook only, never longer (his word, 1 Jan 2027):** "take off the text overlay because it's cutting people's heads off.
  Only have that in the hook and then take it off." The hook is the first exchange (the first ask and its answer, about
  3 to 5 seconds). The pill and the bracket line both end on the last frame of that first shot (`e` = the first shot's
  `t1` minus 0.03). After that the top of the frame is empty: no headline, no bracket line, nothing parked over the
  street. A free Bitcoin reel had gone out with the pill held for 17 seconds, and it sat on heads in the wide shots.
  Claude's reading: this covers every reel of his with a headline over the running video, not only this look.
- **End CTA off heads:** the closing freeze carries "Run a **brand**?" and "(DM STREET for a free concept)". Where a head
  sits under the top position, give both pills a `top` in the lower third (1230 and 1420 worked) so they land on bodies,
  and set their `e` past the last frame so the CTA holds to the end.
- **Location tag:** the bracket line's plate with a pin and the place ("📍 Times Square"), at the top (about 160 px),
  for a second and a half when the place first shows or just after the pill goes. Only a place said in the video.
- **X on each no:** a red X with a white outline stamped in (`noTiles: true`, `xScale` 0.8), a red edge flash and a
  short shake. No row of boxes and no count on screen. Placed off faces (`xPos`).
- **Emoji stickers:** three or four in a video, 150 px with a drop shadow, popping beside a head on a reaction: 🤷 on
  a shrug or a no, 😩 after rejections, 👀 on a turn, 🤯 on a surprise. Never on a face.
- **Progress bar:** none. It was part of this look until 12 Dec 2026, when he said "the yellow bar at the top is shit never
  do this again". The template hides it.
- **Series only:** a small yellow tilted tag above the pill ("PART 2"), and at the end the cliffhanger card: the last
  frame dimmed and blurred, a big yellow "PART 3" with a dark outline, a white pill under it ("(his answer)").
- **Not in this look:** glass, panels, rows of boxes, loading bars, pixel teases, "coming up" tags, chips, black and
  white drains, a logo, a link or an end card on an organic reel.

## Which look is his (2 Jan 2027: read this first)

He asked to "go back to my og style but make it better and more cinematic and professional", with "subtle motion graphics and
beautiful transitions". Claude built the example in the plate caption look below with a film finish. His answer: "No, I meant my
old style as in the one with the viral videos. I didn't mean this style here, but that was cool. But no."

- His "og style", "old style" and "my style" mean the look of his viral videos: `look: "top"` (full frame, one outlined caption
  word at a time at chest height, a plain hook box for the first 3 to 5 seconds, nothing else on the picture). It is the default
  for a street interview reel on his own feed now. "Don't keep Changing it" (10 Dec 2026) applies to this look.
- The plate caption look (dark plate, yellow word block, pill, X, stickers) is not what he means by his style. Build it only when
  he asks for it by name. Reels already booked in it stay unless he says to rebuild them.
- The cinematic layer goes on top of the viral look with `cine: true` in `data.json`, and changes no caption or headline:
  - the film grade is `'cine'` in `cut.py` (`GR`), with light grain in the encode (`noise=c0s=4:c0f=t+u`)
  - eased push-ins inside a shot (give a shot a second framing step on the key word)
  - `tr: "push"` on a shot: a short blur push on a jump cut inside one take
  - `tr: "dissolve"` on a shot: a blur dissolve with a warm light leak, for a jump in time
  - a soft vignette, and the hook box arrives out of a blur
  - `look: "cine"` is the plate look with that finish (glass plate, gliding block): the one he said no to
- A pill takes `x` (the centre, in px) so the hook box can sit off a head.
- The reveal is the pay-off. On an eye photo reel the photo itself has to be seen ("That video didn't have the photo reveal", the
  same day). If the raw never shows the photo and the file is not there, ask for the photo before sending the example.
- Engine bug fixed that day: a shot start rounded to the millisecond left the first frame of a shot in the last shot's framing
  (one wrong frame at a cut). Shots are now picked by frame. Reels rendered before 2 Jan 2027 may carry it: look at the frame
  on each cut.

## The top reels look (`look: "top"`: his style since 2 Jan 2027)

His word on 1 Jan 2027: "look at best performing videos and copy that editing style maybe the brand facing stuff that performs
well". Nine of his all-time top reels were read on frame sheets (street interviews, two client street ads, two brand facing
videos for his own service). Every one shares the same edit, and none of them wears the fixed look above:

- Full frame, real footage, original sound. No plate, panel, vignette, stamp, edge flash, sticker, location tag or end card.
- Captions are one word at a time (two or three at most), at chest height in the middle of the frame (about 45 to 50% down),
  bold rounded type, white or yellow with a thick black outline. Never a two line caption on a dark plate at the bottom.
- The hook text is the app's own look (a plain white box with black type, or white type with a shadow), two lines, up for the
  first 3 to 5 seconds only.
- They open cold on a real moment (the payoff, a reaction, a walk-up), and the picture jumps between the wide pair and a
  punch-in on whoever speaks every 1 to 3 seconds.
- The thing being talked about is shown as an inset in the lower middle (the photo, the screenshot), with a tick or a red
  circle drawn on it.
- The brand facing ones: a street clip with a POV hook box for about 4 seconds, a flash cut, then him tight to camera with a
  mic, punch-ins, street b-roll, a real screenshot as the proof, one ask at the end.

How to build it: set `look: "top"` in `data.json` (`video/counter_reel/comp.html`). It draws one outlined word at a time at
880 px, the stranger in yellow and him in white (from `who`, Claude's choice so two voices read apart), a plain hook box, no
vignette. Leave `xs`, `stickers` and `cues` empty, and mix with `SG=-90` so no stamp sound plays. The hook-only rule for the
headline and the CTA in the lower third still hold. Check every caption still for a word on a face, and use `capTop` for a
close-up.

Status: a sample of one reel was sent beside the fixed look for him to judge. The fixed look stays the default until he says
to switch. When he does, rewrite the section above the same day.

## Sound

- Voice and natural sound on top, about -14 LUFS.
- The look's effects: a buzzer under each X and a pop under each sticker (`snd_cues.py` cues `buzzer` and `pop`).
- Part 2 also had a quiet tension bed made in code. Since 8 Dec 2026 a reel for his own feed goes out with no music
  unless he asks (he adds a sound in the app), so the bed stays out and the reply says in one line that it can go back.

## How to build

Two routes to the same picture:

1. **Cut in the street interview engine** (`video/street_interview_reel/`, sound first, every piece in sync), then
   `python3 -I to_counter.py <spec> <hook> <outdir>` from the job's `eng/` folder. It writes the engine's clean frames
   (framed and graded, nothing drawn on them) and a `data.json` with the shots, the caption words and times and the X
   times. Fill in by hand: `pills` (the headline with `s` below 0, the bracket line with `sub`, the location tag with
   `sub` and `top`), `xs` and `xPos`, `stickers`, `cues`. Copy `video/counter_reel/` and the fonts from
   `video/minimal_portrait_reel/fonts/` into a scratch folder with the frames, look at stills
   (`node render.js 0,150,300 test`), then `node render.js`.
2. **Cut with `video/counter_reel/cut.py`**, as the series was cut (steps in its README).

Sound: the engine's mix (`run.py <spec> audio <hook>`) is the voice; `snd_cues.py data.json music.wav sfx.wav` gives the
effects; lay the effects under the voice (about 6 dB down) and bring the whole to -14 LUFS. Encode the frames with that
sound with metadata stripped (`-map_metadata -1`). `snd_cues.py` imports `synth` from its own folder, so it runs without
`-I`, and a cue's kind goes under the key `type`.

## Checks before sending

The street interview README's checks on the finished file: picture against sound length, a sheet of frames, the frames
either side of every cut (`cutpairs.py`), the two-model readback with the private word search. In this look also: the
pill, the bracket line, every X and every sticker off faces; each caption phrase matches what is heard; the first frame
has the pill on it; no frame after the first shot has a headline or bracket line on it (read `data.json`: every pill but
the CTA ends at or before the first shot's `t1`), and the CTA covers no head.

What the first reel in this look taught (10 Dec 2026):

- Look at stills of every X and sticker before the full render. A sticker set beside a head landed on it, an X landed on
  a stranger, and one sticker hung in empty sky after the man had walked out of the shot.
- Everything ends before the next cut. An X stays up for `xHold` plus 0.14 s after it lands, a sticker for `d` plus
  0.16 s, a pill or the tag until its `e`. The cut check found two X's and a sticker running a few frames onto the next
  shot and the tag a quarter of a second into it. `xHold` 0.18 s, an X a few frames earlier and the tag's `e` on the cut
  fixed it. Render again only the frames that changed, then check those cuts again on the new file.
