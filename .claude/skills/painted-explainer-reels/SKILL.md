---
name: painted-explainer-reels
description: Make a "painted explainer" reel for Stradvert or a client, start to finish in code, in the style of the Deepstash reel Ryan sent (full-screen surreal oil paintings, a straight cut on the spoken word, movement inside every scene, karaoke captions, a calm narrator who teaches one named idea and then says "That's what X is for"). Use when Ryan asks for a painted reel, an oil painting reel, a Deepstash style ad, a psychology or economics explainer that ends on the website, or another version or hook of ads/stradvert-painted-01. Not for street interview ads cut from real footage (client or his own), which use ad-hooks-playbook, street-interview-edit and video/street_ad_reel.
---

# Painted explainer reels

## In this ads session (read first)

- Ported on 30 Dec 2026 from branch `origin/claude/eager-volta-79j5eh`. `/home/user/Stradvert-/CLAUDE.md` wins where the two disagree, unless a line here carries a newer dated word from Ryan.
- The paintings and the narrator are AI. CLAUDE.md rule 4 bans AI footage as b-roll and its 27 Nov note says no generated imagery without asking. Ryan asked for this style and its variations on 18 Dec 2026 (newer), so it stands for painted reels only. Never bring a painting or the synthetic narrator into a street interview ad, a client delivery or his own feed edits without his word.
- Music: real recordings only, and he judges by ear (CLAUDE.md: a real licensed track he picked). Library picks have missed on his feed before: offer the reel with the voice alone as well.
- Links: CLAUDE.md rule 2 says stradvert.org is the only link on screen. The proof and apply pages are paths on it: check with him before a path shows, and the address on the last frame is the site.
- The trial queue now runs at ten or more a day on his standing word (CLAUDE.md, 18 and 28 Dec 2026), not only when he asks.
- The engine is in `ads/engine/` (`painted.py`, `paint.py`, `variants.py`, `vo.py`, `check.py`). `ads/setup.sh` installs the models once. Media, keys and takes never go in git.

Read `ads/PAINTED_STYLE.md` before anything else. It holds the frame-by-frame analysis of the reference, the
measured spec, the beat template and how ours is built. The first reel is `ads/stradvert-painted-01/` and its
`AD.md` is the model for the write-up. That folder carries client figures and media, so it is not in this checkout: read
it with `git show origin/claude/eager-volta-79j5eh:ads/stradvert-painted-01/AD.md` (and `script.json`). The build steps are in `ads/README.md` under "Make a painted reel". Every
`script.json` field is listed at the top of `ads/engine/painted.py`.

## The shape (do not improvise on this)

| Share of runtime | Beat |
|---|---|
| Frame 0 | The painting, the narrator and the captions. No post header, no logo, no address, no text overlay |
| 0 to 10% | Pull, then Whiplash: two short mirrored sentences |
| about 10% | "[Field] call this [name]." One named, real, sourced idea |
| to 20% | The idea in plain words |
| 20 to 40% | One famous, checkable example with a number and a date |
| 40 to 52% | Turn it on the buyer's world, then the question they should be asking |
| 50 to 60% | "That's what [product] is for." Never earlier |
| to 85% | The product by analogy and contrast: "It looks like X, except every Y is a real Z." Then the proof |
| to 92% | The tagline |
| to 100% | A call to action a thumb can do in three taps. The address stays on screen after the last word |

About 170 words for a minute. One painting per clause, about 30 in all, each on screen 1 to 4 seconds.

## Three hooks, every time

A painted reel ships as three reels: one body, three openings, one pull type each (Ryan, 18 December 2026:
"make 3 variations and add to trial queue"). The master `script.json` holds the body once and the openings
under `"hooks"` (`a`, `b`, `c`), each with its own lines and its own four or five paintings.
`python ads/engine/variants.py ads/<reel>` (the reel folder lives in the session scratchpad, never inside the
repo: `ads/<reel>` means `$W/<reel>`, run from the repo root with `PYTHONPATH=$PWD`) writes `a/`, `b/` and `c/`, which share the paintings, the real
images and the narrator's takes, so the body is the same read in all three. Then all three go in the trial
queue (the queue log in `video_out/`, per CLAUDE.md; the old `ads/TRIAL_QUEUE.md` holds his handle and job ids, so it
stays on branch `origin/claude/eager-volta-79j5eh`): same time of day on three days running, Instagram's AI label on.

A proof hook says numbers, so its paintings carry the real crops with the figure ringed, same as the proof
section. Every hook must run straight into the body's first line without a join showing.

## What Ryan has rejected (18 December 2026), so never again

- **A post header with our logo and address.** "It looks like an ad inside an ad." The reference gets away with
  a fake tweet because it is a faceless quote page. Ours is full screen.
- **Any effect between paintings.** Version one dissolved: "The transitions were really shit." Version two
  morphed (in-between paintings tweened along optical flow), pushed and whip panned: "The transitions are even
  worse just make them simple." So every change is a **straight cut on the word the narrator says**. That is
  the engine's default: a key needs no `in`. The reference never cuts, and we do not copy that. Do not bring a
  morph, a push, a whip pan or a dissolve back unless Ryan asks for one by name.
- **A text overlay over the hook.** We had a two-line Context overlay in his usual style. "Take off the text
  overlay in the hook." So no `title` in `script.json` unless he asks for one. The only words on screen are the
  captions and the real screenshots. The Context beat goes in the post caption.
- **Still pictures with a slow drift.** "It needs to be more animation." Every scene has a camera that travels,
  an object that moves on its own layer, and something alive in the air (sky, glints, dust, sand). This is
  where the animation lives. Keep it.

## Rules that are specific to this style

- The paintings are illustration. Everything that has to be believed (a dashboard, the website, an ad
  thumbnail) is a real, unedited crop pasted into a painted phone, frame, billboard or ledger. Never paint a
  number, and never run a screenshot through a model (no upscaling, no repainting).
- Proof moves too: tiles arrive on the word that names them, the real page scrolls inside the phone, a red
  marker rings the number as it is said. Ring only numbers the narrator says.
- A real number is never bent, blurred or garbled. A page inside a phone is on from the first frame after the
  cut (`"on": -0.4` on its paste), so the blank painted screen is never seen.
- Put each cut on the word that names the next picture. A cut between words reads as a mistake.
- Captions sit at 70% of the height. Real numbers stay out of that band (the maths is in `PAINTED_STYLE.md`).
- Check every scene on a start and end frame, and every cut on a strip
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

Objects move as cut-outs and the camera has parallax, but figures do not act (nobody turns their head or walks),
and paintings cut where the reference's turn into each other. Matching the reference on either needs a paid
image-to-video model. Say so rather than pretend, and ask before spending.
