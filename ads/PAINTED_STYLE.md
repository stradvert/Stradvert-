# The painted explainer reel: the reference, frame by frame, and how we build our own

Reference: instagram.com/reel/DcdDBWsgtJG by @polymaths.unite, a paid promo for the Deepstash app.
Published 25 August 2026. 9,923,902 views and about 230,300 likes when read on 18 December 2026.
65.1 seconds, 30 frames a second, measured on a 720x1280 copy.

Our first reel in this style is `ads/stradvert-painted-01/`. It carries client figures, so it is not in this checkout: read it with `git show origin/claude/eager-volta-79j5eh:ads/stradvert-painted-01/script.json` (and `AD.md`). The renderer is `ads/engine/painted.py`.

## What it is in one line

A calm narrator teaches one named idea over oil paintings that turn into each other with no cuts, under a
fixed tweet-style header, and only at 59% of the runtime says "That's what Deepstash is for."

## The layout (never changes for 65 seconds)

| Part | Measured | Notes |
|---|---|---|
| Header band | Top 17.5% of the frame, black | A fake tweet: avatar, "CR7>>Messi" with a tick, a username, then white text "They lied to you! THIS is how you learn how the world works:". A red spell-check underline was left in, so it reads like a screenshot |
| Picture | The other 82.5%, about 2:3, to the bottom edge | One painting at a time. No b-roll, no stock, no face to camera |
| Captions | Centred at about 63% of the frame height | Heavy geometric capitals (Montserrat ExtraBold or close), 1 to 4 words a card, dark outline. The word being spoken is yellow-green (#DDF01C), the rest white |
| Cuts | Zero | About 28 to 30 paintings. Each holds 1.5 to 2.5 s with real movement inside it, then morphs into the next over 0.6 to 0.8 s |
| Voice | Calm male narrator, about 158 words a minute | About 170 words. Pauses of 0.4 to 0.6 s between sentences |
| Music | A quiet low bed, about 13 to 20 dB under the voice | It swells from about 38 s, exactly where the product arrives |
| Loudness | -14.1 LUFS, peak -2.0 dBFS | |

The header does a job: it is the Context beat. The viewer knows what the video is ("this is how you learn how
the world works") before the narrator has said a word, so the voice can open straight on the paradox.

## Frame by frame

| Time | Narrator | Picture |
|---|---|---|
| 0.0 to 2.7 | Feed a man bread every day and he hates you. | A wall of bread loaves behind a man in a blue uniform at a table. A hand sets a loaf in front of him. By 2 s he shoves the plate away, scowling |
| 3.2 to 7.1 | Starve a man for a month and he loves you the day you finally feed him. | The bread wall melts into a bare cell: he sits on the floor by an empty bowl, a wall calendar of crossed-off days behind him. Then outdoors, gaunt, clutching a bread roll, looking up at a hand reaching down |
| 7.6 to 10.7 | In psychology they call this the baseline trap. | A pale blueprint: a white mannequin standing on a clamp, technical drawings around it. A glow starts at its feet. "BASELINE TRAP" is highlighted as one card, the only two-word highlight so far |
| 11.5 to 16.0 | Feelings aren't based on what's given, they're based on the distance from the expectation. | A blue hand lowers a gold bar onto an old weighing scale. Then a dark plain with a tape measure stretched between two stone markers |
| 16.6 to 19.3 | Raise the bar and you become a slave to it. | The markers under a brighter sky, then a man seen from behind in a doorway of light, chains hanging from a beam to his wrists |
| 19.4 to 23.2 | The better you are at something, the more dangerous it becomes to disappoint. | A golden wall of trophies many storeys high, a tiny figure at its foot. A spotlight finds him |
| 23.8 to 26.8 | If Steph Curry drops 20 points, it's underwhelming. | A tightrope walker over a vast crowd, then a basketball player walking off court under a scoreboard reading 20, the crowd flat |
| 26.8 to 30.0 | If a bench player does the same, it's a career night. | Team-mates in orange run in, then mob one player under the same 20. Same number, opposite picture |
| 30.5 to 33.8 | Most people go their whole life without knowing why that is. | An old man in a cardigan by a window, a closed book on the table. Slow push in |
| 34.1 to 37.9 | Not because they're not smart, because nobody ever hands them the idea. | A dark desk, a pen over a drawing, then an empty open palm under a shaft of light |
| 38.3 to 39.9 | That's what Deepstash is for. | A glowing card drifts down into the open hand. The product arrives as light, not as a logo |
| 40.2 to 43.7 | It's a feed that looks like TikTok, scrolls like TikTok, | The card in the hand, then a painted phone, a thumb scrolling |
| 44.0 to 49.8 | except every post is a real idea from a real book, a real thinker, a real expert. | Two phones side by side. Then a stone "Thinker" bust by an open book, ribbons of light running from the book into a glowing card |
| 50.8 to 53.4 | Psychology, philosophy, productivity, business. | A painted tablet with four icons: a head, a column, an hourglass, a rising chart. The caption names each as it is said |
| 53.4 to 59.9 | The best ideas from the greatest minds condensed into something you can actually scroll through and remember. | A hand taps the tablet. Then the glowing card is slipped into a jacket pocket above a stack of books, and that shot holds |
| 60.4 to 63.4 | Some call it the TikTok for people who still want to think. | The pocket melts into a hand holding a phone |
| 63.9 to 64.5 | Try it today. | The phone shows the Deepstash logo, "FREE" and an Install button, a thumb about to press. The first and only time the brand is shown as text |

## Why it works, in our own frameworks

**Triple hook.**
- Context: the header. "THIS is how you learn how the world works."
- Pull (contradiction): "Feed a man bread every day and he hates you." Everyone believes generosity earns gratitude.
- Whiplash: "Starve a man for a month and he loves you the day you finally feed him." The viewer expects the
  hook to be explained. It gets mirrored and made worse instead.

**The seven laws.**
1. One vein: the baseline trap, nothing else, for 38 seconds.
2. Demand anchor: universal (being loved, being taken for granted). The hook is observable: bread, a plate, a face.
3. Supply: one borrowed idea from psychology, one famous example.
4. Logic chain: paradox, name, mechanism, consequence for you, famous example, "most people never learn why",
   "nobody hands them the idea", product. Every line is the reason for the next.
5. Terms defined: "the baseline trap" is defined in the very next sentence.
6. Operationalised: weak. "Try it today" and an Install button. It works for a free app, it would not for us.
7. Polish: 170 words, no filler, no line a stranger could not follow.

**Ron's five decisions.**
| Decision | Their answer |
|---|---|
| Buyer | Someone who scrolls a lot and feels a bit guilty about it |
| Hero product | The Deepstash app, sold by analogy: "looks like TikTok, scrolls like TikTok, except..." |
| History | A named idea from psychology plus a famous example stands in for the history section |
| Villain | "Nobody ever hands them the idea." Not the viewer's fault |
| Offer | Free install, shown on the last frame |

**The structure, as a template.**

| Share of runtime | Beat |
|---|---|
| 0 to 11% | Two mirrored sentences. A paradox |
| 11 to 17% | "In [field] they call this [name]." |
| 17 to 36% | The mechanism, then it is turned on the viewer |
| 36 to 46% | One famous, checkable example |
| 46 to 59% | The bridge: most people never learn this, and it is not their fault |
| 59% | "That's what [product] is for." |
| 59 to 92% | The product by analogy and contrast: "It looks like X, except every Y is a real Z." |
| 92 to 98% | A tagline somebody else might say about you |
| 98 to 100% | The call to action |

Two things to copy exactly: the product is never mentioned in the first half, and when it arrives it is the
answer to the idea, not a change of subject.

What I could not measure: which tool made the paintings and the morphs. It looks like an image generator plus
an image-to-video model run between a first and a last frame. That is a guess.

## What we do not copy: the header (decided 18 December 2026)

The reference sits under a fake tweet. That works for a faceless quote page. With our logo and our address in
it, it read as a sponsored link card: an ad inside an ad. On paid it is worse, because Meta already frames the
video with the page name and "Sponsored". So ours is full screen.

We then put the Context beat on as a plain two-line text overlay over the hook. Ryan took that off too ("take
off the text overlay in the hook"). So the hook is the painting, the narrator and the captions, nothing else.
The engine still has `title` in `script.json` for a reel where he asks for one. Leave it out otherwise.

## What we do not copy: the morphs (decided 18 December 2026)

The reference never cuts. Each painting turns into the next. We tried that twice and Ryan threw both out:

| Attempt | What it was | Ryan |
|---|---|---|
| One | Soft melts (dissolves) between paintings | "The transitions were really shit" |
| Two | Painted morphs (six in-between paintings per change, tweened along optical flow), plus camera pushes and whip pans | "The transitions are even worse just make them simple" |

So the rule is: **every change is a straight cut, on the word the narrator says.** No effect between paintings.
The life in the reel comes from movement inside each painting, which he asked for and kept. Do not bring a
morph, a push or a whip pan back unless he asks for one by name. The code for them is still in the engine and
is off by default.

## How we build ours

Everything runs locally, so a reel costs nothing in credits.

| Step | Tool | Notes |
|---|---|---|
| Paintings | SDXL Lightning (2 steps, OpenVINO, on the processor), about 13 s each | Licence openrail++. No people's faces: hands, hoods, masks, statues, objects |
| Sharpness | Real-ESRGAN general x4v3 (BSD 3) | Each painting is enlarged twice, so the camera can push in without going soft. Paintings only, never a screenshot |
| Object and plate | IS-Net general use and Depth Anything V2 small (both Apache 2.0) | `painted.py matte` cuts the main object out. The hole behind it is filled, so the object and the background are two layers |
| Camera | `cam` in `script.json` | A slow move in, out, across or up inside the one painting, with real parallax: near things slide and grow faster than far ones |
| Movement inside | `fg.anim`, `sky`, `glints`, `glow`, `sand` | The object moves on its own (a hand lifts, balloons rise, a curtain opens, a ribbon crosses). Skies drift, gold glints, lights pulse, dust and blown sand cross the frame |
| Transitions | Nothing to run | A straight cut on the spoken word. It is the default, so a key needs no `in` at all |
| Real things | Pasted into a painted phone, frame, billboard or ledger | Dashboards and the website are always real screenshots, never painted, never run through a model. A real number is never bent, blurred or garbled |
| Proof that moves | `paste` with `on`, `appear`, `scroll`, `head`, `ring` | Tiles arrive on the word that names them, the real page scrolls inside the phone under its own sticky bar, and a red marker rings the number as it is said |
| Captions | Montserrat ExtraBold capitals, the spoken word in #DDF01C, at 70% of the height | Timed from the narrator's own word times. Lower than the reference, to leave the middle for the proof |
| Voice | The same narrator as the collage ads, word-checked against the script | `ads/engine/vo.py` |
| Music | One real recording, low, lifted at the reveal | Rights in `ads/music/CREDITS.md` |

```bash
python ads/engine/variants.py ads/<reel>
```

```bash
python ads/engine/vo.py full ads/<reel>/a
```

```bash
python ads/engine/painted.py matte ads/<reel>
```

```bash
python ads/engine/painted.py build ads/<reel>/a <name>a
```

```bash
python ads/engine/check.py ads/<reel>/a ads/<reel>/a/out/<name>a_share.mp4
```

The last three commands are run for `a`, `b` and `c`.

A reel is one body and three hooks. The master `script.json` holds the body once and the openings under
`"hooks"`, and `python ads/engine/variants.py ads/<reel>` writes a ready-to-build folder for each (`a/`, `b/`,
`c/`) that shares the paintings, the real images and the narrator's takes. Build and check each folder.

`script.json` holds the lines and a `keys` list: one painting per entry, cued to the start
of a line or to a word in it, with a camera, what moves inside it, and any real images pasted
into a four-corner area. Every field is listed at the top of `ads/engine/painted.py`.

Four things to know before changing a scene:

- Put each cut on the word that names the next picture (`"line"` plus `"word"`). A cut that lands between
  words reads as a mistake. A cut on the word reads as an edit.
- Captions cover frame rows .68 to .72. In painting coordinates that band is the camera's centre y plus .17 to
  .23, divided by the zoom. Real numbers stay out of it.
- A drifting sky only works when nothing with a soft edge floats in it. Leave `sky` off those paintings.
- A page on a phone must be there on the first frame after the cut: give its paste `"on": -0.4`. Left at the
  default it fades on a few frames late and the blank painted screen shows. Tiles, cards and rings that are
  meant to arrive on a word keep their own `on`.

## Where ours is weaker than the reference, honestly

- Theirs never cuts: each painting turns into the next. Ours cuts. Both of our attempts at their kind of change
  looked worse than a cut. Doing it at their level needs a paid image-to-video model run between two paintings.
- Their figures act (a man shoves a plate away, a crowd jumps). Ours move as cut-outs: a hand lifts, balloons
  rise, a curtain opens, the camera travels through layers. Acting needs the same paid model.
- Their painter is better. Ours is a small free model: good landscapes and objects, weaker hands.
- Our rule is no generated people, so there are no faces. Theirs leans on faces for emotion.
