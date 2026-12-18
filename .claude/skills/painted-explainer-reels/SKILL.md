---
name: painted-explainer-reels
description: Make a "painted explainer" reel for Stradvert or a client, start to finish in code, in the style of the Deepstash reel Ryan sent (fixed tweet-style header, surreal oil paintings that melt into each other with no cuts, karaoke captions, a calm narrator who teaches one named idea and then says "That's what X is for"). Use when Ryan asks for a painted reel, an oil painting reel, a Deepstash style ad, a psychology or economics explainer that ends on the website, or another version or hook of ads/stradvert-painted-01.
---

# Painted explainer reels

Read `ads/PAINTED_STYLE.md` before anything else. It holds the frame-by-frame analysis of the reference, the
measured spec and the beat template. The first reel is `ads/stradvert-painted-01/` and its `AD.md` is the model
for the write-up. The build steps are in `ads/README.md` under "Make a painted reel".

## The shape (do not improvise on this)

| Share of runtime | Beat |
|---|---|
| Frame 0, never moves | The header: our own name, logo and site, then two lines in Ryan's overlay style. This is the Context beat |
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

## Rules that are specific to this style

- The paintings are illustration. Everything that has to be believed (a dashboard, the website, an ad
  thumbnail) is a real, unedited crop pasted into a painted phone, frame, billboard or ledger. Never paint a
  number.
- No generated people. Hands, hoods, masks, mannequins, figures from behind, objects. A robed statue reads as
  religious: do not use one.
- Painted labels and signs can come out looking like a real brand. Pick the seed with no lettering.
- Real numbers sit above or below the caption band (painting rows .505 to .57).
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

Ours are stills with a 3D camera drift and a liquid melt. The reference has movement inside each painting,
which needs a paid image-to-video model. Say so rather than pretend.
