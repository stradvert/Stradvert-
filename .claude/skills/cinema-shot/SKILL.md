---
name: cinema-shot
description: Cinematic 3D graphic inserts rendered in Blender for Stradvert edits - a bar chart that rises, a versus card, a count shown as people, a route on a real map, a phone with messages, a lower third, a kinetic quote, a title or logo card. Use when Ryan asks for a cinematic shot, a 3D or motion graphic, an animated chart, or types /cinema-skill, or when a long form or trailer edit needs one graphic shot to carry a number or an idea. Not for cutting footage, and not inside his fixed street interview look unless he asks.
---

# Cinema shot

Ryan shared a cinema skill pack on 11 Dec 2026 ("skills to learn and utilise in your editing"). This is
that method, adapted to this server and to his rules. Template and render times: `video/cinema_shot/`.

The method in one line: **agree on one picture, build to it, prove it with one still, then render.**

## Where it goes in his edits

- **Long form** (his glass look): proof numbers he says, a trip route, chapter title cards, a location
  lower third. This is the main use.
- **Trailer edit**: a stat or comparison shot where the old 2D count-up was the weak frame.
- **Minimal edit**: one proof shot at most.
- **Street interview reels**: no. That look is fixed ("Don't keep Changing it", 10 Dec 2026).
- **Call clips**: the real screenshot crop stays the proof. A chart can follow it, never replace it.

## Before building: seven answers

Write these down. If his brief does not answer one, choose and say what was chosen.

1. The one idea the viewer gets in the first second.
2. The subject, and whether a model or asset exists for it.
3. The hero moment: the one frame that works as a still.
4. What is behind the subject (never a 3D object on black).
5. Where the light comes from, and the colour (his: dark charcoal, white type, yellow `#FCEF00` as the one accent).
6. The one camera move, and why (push in = this matters; drift = depth; orbit = show form).
7. Every word on screen, and when. Each number is said in the video (rule 3) and is in the proof file.

Then the brief, in this layout:

```
Shot: <name>, <seconds> s (<frames> frames), 1920x1080 or 1080x1920, 30 fps, Cycles
Design: what is in frame, where, all on-screen text in quotes
Animation: each move as a bullet with its frame numbers
Lighting: key, rim, fill, the pool on the backdrop
Finish: bloom on brights, gentle vignette, very light grain
Assets: which of his files are used, and for what
Output: where the frames and the MP4 go
```

## The reference picture

The pack generates the reference frame with an image model. Here there is no image generator, and his
rule keeps generated imagery out of his videos unless he asks. So the reference is his screenshot of a
look he likes, or the test still itself. Never put a generated image inside a shot without asking him.

## Build rules

**Pacing (30 fps)**
- One idea a shot. Widgets 3 s (90 frames), a shot 4 to 6 s, a slow reveal 8 s.
- Reveal one thing after another: 3 to 6 frames apart, the whole group inside about a second.
- Pop-in 8 to 12 frames, past the target by 5 to 10 percent, settle in 4 to 6. Exits are quicker than entrances.
- Ease everything in and out. Nothing starts or stops at full speed unless it is meant to snap.
- Hold text long enough to read twice: about a second for a label.
- At most four things moving at once. Decide what the eye follows.
- End on about a second of stillness, so the edit has somewhere to cut.
- Slow down at the moment that matters (the tall bar rises last and slowest).

**Camera**
- It always moves, slowly: a push with a slight drift. One move, eased. Three moves at once is seasick.
- Long lens (85 mm) for charts, products and anything whose shape or ratio must not distort.
- Leave quiet space for the title; the subject sits off centre when a title shares the frame.

**Look**
- A filmed scene, not a 3D demo: a backdrop sweep that catches light, one clear key, a rim, a little fill.
- Texture in every surface (noise in roughness and bump). One flat value per object reads as plastic.
- No flat halo glow. A thin bright edge (the plinth line) and bloom on bright parts only.
- Very little grain. A gentle vignette. Heavy grain was the first mistake in the pack.
- Real haze (a volume) costs five to ten times the render time here. Fake it with a soft pool of
  light on the backdrop behind the subject.
- Standard view transform when his yellow must be exact. AgX shifts it.

**Text**
- Real text objects, never type inside an image. Title: Inter Display Light. Sub-line: Inter Bold, grey.
- Every label inside the frame at the first, middle and last frame of the camera move.
- Labels on or beside the data, never a legend.
- Numbers: one text object per step of a count, visibility keyed, the last one exact. Money rounded
  down, never up. A count rides the thing it measures and never shows more than the final value.

**Data**
- Geometry from the numbers in code, baseline zero. Print each value beside its height before rendering.
- One accent colour, on the one thing the shot is about.
- A tiny value stays a tiny sliver. Never give it a minimum height: that lies about the ratio.

**Originality and his rules**
- No real company's logo or interface (rule 5). A recreated phone screen carries "recreated".
- Real places come from a real map source, never drawn from memory. Ask him if none is on the server.
- Shots are silent. Sound comes from the edit, and never music made in code or by AI.
- No em or en dashes in any text on screen.

## Render here

- `pip install --no-cache-dir bpy==5.3.1` (Blender 5.3 as a Python module). CPU only, 4 cores.
- 1080p, 8 samples, denoised, 4 bounces: about 20 to 30 s a frame, so about an hour for 5 s. Not 4K.
- Render the hero still first and look at it yourself. Fix in this order: composition, light,
  materials, atmosphere, finish. One change at a time. Then show him the still if the shot is new to him.
- Render PNG frames, not a movie, so a stopped render keeps its frames. One render at a time.
- `finish.py` adds bloom, vignette and grain and writes the H.264. Overlays that sit on footage are
  RGBA PNG frames (or ProRes 4444), with no backdrop, vignette or grain baked in.
- Check the finished clip as a frame sheet, and the frames either side of each count step.

## When a still will not come right after two rounds

Remove elements, shrink the camera move, go darker, change the weak part's treatment (silhouette,
frosted glass, soft focus), shorten the shot, or switch to another structure. Tell him what was
simplified and why. Never render a clip from a still that was not good.
