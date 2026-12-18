---
name: painted-explainer-reels
description: Make a "painted explainer" reel for Stradvert or a client, start to finish in code, in the style of the Deepstash reel Ryan sent (full-screen surreal oil paintings that turn into each other with no cuts, movement inside every scene, karaoke captions, a calm narrator who teaches one named idea and then says "That's what X is for"). Use when Ryan asks for a painted reel, an oil painting reel, a Deepstash style ad, a psychology or economics explainer that ends on the website, or another version or hook of ads/stradvert-painted-01.
---

# Painted explainer reels

Read `ads/PAINTED_STYLE.md` before anything else. It holds the frame-by-frame analysis of the reference, the
measured spec, the beat template and how ours is built. The first reel is `ads/stradvert-painted-01/` and its
`AD.md` is the model for the write-up. The build steps are in `ads/README.md` under "Make a painted reel". Every
`script.json` field is listed at the top of `ads/engine/painted.py`.

## The shape (do not improvise on this)

| Share of runtime | Beat |
|---|---|
| Frame 0 to the end of the hook | The Context beat as a plain two-line text overlay in Ryan's style (a statement, then a bracketed lowercase line). No post header, no logo, no address |
| 0 to 10% | Pull, then Whiplash: two short mirrored sentences |
| about 10% | "[Field] call this [name]." One named, real, sourced idea |
| to 20% | The idea in plain words |
| 20 to 40% | One famous, checkable example with a number and a date |
| 40 to 52% | Turn it on the buyer's world, then the question they should be asking |
| 50 to 60% | "That's what [product] is for." Never earlier |
| to 85% | The product by analogy and contrast: "It looks like X, except every Y is a real Z." Then the proof |
| to 92% | The tagline |
| to 100% | A call to action a thumb can do in three taps. The address stays on screen after the last word |

About 170 words for a minute. One painting per clause, about 30 in all, each on screen 1.3 to 4 seconds.

## What Ryan rejected in the first version (18 December 2026), so never again

- **A post header with our logo and address.** "It looks like an ad inside an ad." The reference gets away with
  a fake tweet because it is a faceless quote page. Ours is full screen.
- **Dissolves and melts between paintings.** "The transitions were really shit." Every change is a real morph
  (`painted.py morph` paints the in-between pictures), with two or three pushes or whip pans at the turns in
  the argument.
- **Still pictures with a slow drift.** "It needs to be more animation." Every scene has a camera that travels,
  an object that moves on its own layer, and something alive in the air (sky, glints, dust, sand).

## Rules that are specific to this style

- The paintings are illustration. Everything that has to be believed (a dashboard, the website, an ad
  thumbnail) is a real, unedited crop pasted into a painted phone, frame, billboard or ledger. Never paint a
  number, and never run a screenshot through a model (no upscaling, no repainting).
- Proof moves too: tiles arrive on the word that names them, the real page scrolls inside the phone, a red
  marker rings the number as it is said. Ring only numbers the narrator says.
- A real image is never on screen while a morph is running (the engine fades it out first), because a morph
  bends every pixel and a bent number looks faked. Where the proof must hold through a change, use a push.
- Captions sit at 70% of the height. Real numbers stay out of that band (the maths is in `PAINTED_STYLE.md`).
- Give every key a `p` (what the painting shows). The in-between paintings are prompted with it.
- Check every scene on a start and end frame, and every transition on a strip
  (`painted.py strip <reel> <t0> <t1> 9 out.jpg`), before the full render. Ghost edges next to an object mean
  the sky layer or the cut-out is wrong: fix the scene, do not ship it.
- No generated people. Hands, hoods, masks, mannequins, figures from behind, objects. A robed statue reads as
  religious: do not use one.
- Painted labels and signs can come out looking like a real brand. Pick the seed with no lettering.
- Other people's faces are cropped out of any dashboard crop that is not our own ad.
- The named idea and the example are searched and sourced before the script is locked, and the sources go in
  `AD.md`.
- All the Stradvert rails in `paper-collage-ads`, `stradvert-proof-vault` and `stradvert-standing-facts` apply
  unchanged. No dashes, ever.
- Painting and rendering are free and local. Do not spend Lovable or Virlo credits on images or video without
  asking Ryan first.
- Tell Ryan every time: the pictures are AI paintings, so the Instagram AI label goes on, and it sits next to
  "Really filmed. No AI." His call.

## Honest limits

Objects move as cut-outs and the camera has parallax, but figures do not act (nobody turns their head or walks).
The reference has that, and it needs a paid image-to-video model. Say so rather than pretend, and ask before
spending.
