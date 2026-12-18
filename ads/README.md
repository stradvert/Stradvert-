# Stradvert collage ads

Paper-collage documentary ads ("Vox style"), built entirely in code. No editor, no animator, no generated people.
The method, the rules and the Stradvert rails are in `.claude/skills/paper-collage-ads/SKILL.md`. Read that first.

## What is here

Five angles, three hooks each: fifteen ads. Every angle opens on a true piece of history about asking ordinary
people, then lands on a client's ad account. All fifteen are scheduled as Instagram trial reels: see
`TRIAL_QUEUE.md`.

| Path | What it is |
|---|---|
| `stradvert-vox-01/` | Angle 1. Street interviews in advertising: a 1932 radio stunt, the Pepsi Challenge, New Coke, then Meta putting roughly 290 times more budget behind our street ad in Real Mad Honey's account |
| `stradvert-vox-02/` | Angle 2. Street interviews in the press: a 1921 newspaper column, Jackie Kennedy's first job, then two ads filmed in 2025 still on top in Pulse of Potential's account on Black Friday 2026 |
| `stradvert-vox-03/` | Angle 3. Twelve in an hour: the crowd guessing the weight of an ox in 1907, then twelve street ads filmed in one hour for Pulse of Potential, seven switched off, five survived |
| `stradvert-vox-04/` | Angle 4. A third of the account: a hidden microphone on radio in 1947, Humans of New York, then five street ads carrying a third of Real Mad Honey's spend for a year |
| `stradvert-vox-05/` | Angle 5. We give you the account: the Pepsi taste test of 1975, agency numbers nobody can verify, then the published client ad accounts |
| `stradvert-painted-01/` | A different style: the painted explainer reel. Revealed preference and New Coke, then stradvert.org as the place where every number is a screenshot. One body, three hooks (`a/`, `b/`, `c/`), in the trial queue |
| `PAINTED_STYLE.md` | The reference reel for that style analysed frame by frame, the measured spec, and how ours is built |
| `TRIAL_QUEUE.md`, `trial_queue.json` | What is scheduled on Instagram as trial reels, when, with which caption, and how to read the result |
| `*/a`, `*/b`, `*/c` | One folder per hook. Same body, different opening |
| `*/*/out/*_share.mp4` | The file to watch and upload (1080x1920, 30 fps) |
| `*/*/out/*_sheet.jpg` | One frame per scene, for a ten second visual check |
| `*/AD.md` | The five decisions, the three hooks, the script, sources, proof used, open questions |
| `*/script.json` | The master script: the body once, the hooks under `"hooks"` |
| `*/takes/` | The narrator's checked reads, one file per line, shared by the three hooks |
| `stradvert.py` | What every Stradvert ad shares: the product page and the offer page |
| `engine/` | The renderer: `collage.py`, `props.py`, `render.py`, the narrator `voice.py` and `vo.py`, `variants.py`, `mix.py`, `check.py` |
| `engine/painted.py`, `engine/paint.py` | The painted style: the renderer (straight cuts on the word, cameras with parallax, moving objects, timed proof, karaoke captions, sound) and the local painter |
| `voice/storyteller.wav` | The clip the narrator takes its tone from. Synthetic, nobody's real voice |
| `music/` | Real recordings only, with rights notes in `music/CREDITS.md` |
| `setup.sh` | One-time install of the voice models, fonts and python packages |

## Make a new angle

```bash
bash ads/setup.sh
```

```bash
cp -r ads/stradvert-vox-02 ads/<new-angle> && rm -rf ads/<new-angle>/{a,b,c,takes}
```

1. Lock the five decisions with Ryan (buyer, hero product, history, villain, offer). Write them in `AD.md`.
   The history is street interviews through history by default. Angles 03 and 05 use a crowd guess and a public
   taste test: still strangers being asked, and still true and sourced.
2. Edit `script.json`. Each line is one or two full spoken sentences (`show` is the caption, `say` is how the
   voice should read it when numbers or symbols need spelling out). Three hooks under `"hooks"`.
3. `python ads/engine/variants.py ads/<new-angle>` writes `a/`, `b/`, `c/`.
4. `python ads/engine/vo.py full ads/<new-angle>/a` (then `b`, `c`). Every line must come back word for word.
5. Edit `build.py`: each piece is cued to a spoken word. `python ads/<new-angle>/build.py a stills full`, look at
   every still.
6. `python ads/<new-angle>/build.py a`, then `build.py a marks`, then
   `python ads/engine/mix.py ads/<new-angle>/a <name>`.
7. `python ads/engine/check.py ads/<new-angle>/a ads/<new-angle>/a/out/<name>.mp4`. Format, loudness and words
   must all pass before it goes to Ryan.

## Make a painted reel

The second style: full-screen oil paintings, a straight cut on the spoken word, movement inside every scene,
karaoke captions, a calm narrator who teaches one named idea and only then says "That's what stradvert.org is for."
Read `PAINTED_STYLE.md` first: it has the template with the share of runtime for each beat. Every `script.json`
field is listed at the top of `engine/painted.py`.

1. Write `script.json` in a new folder: the body's lines, `lead`, `tail`. No post header and no `title` overlay
   over the hook (Ryan took both off). The openings go under `"hooks"`: `a`, `b`, `c`, each with its own `lines`
   and its own `keys` (three hooks is the standard, one pull type each).
2. `python ads/engine/variants.py ads/<reel>` writes `ads/<reel>/a`, `b` and `c`: each is that hook plus the body,
   sharing the paintings, the real images and the narrator's takes. Run it again after any change to the master.
   Then `python ads/engine/vo.py full ads/<reel>/a` (and `b`, `c`). Every line must come back word for word.
3. Paint. One picture per clause, three or four seeds each: `python ads/engine/paint.py run jobs.json <dir>`,
   then `paint.py sheet` and copy the best of each to `<reel>/keys/`. No faces.
4. Add the `keys` lists (the body's at the top level, each hook's under its hook): which painting arrives on
   which line or word, a `p` (what it shows), a `cam` (from and
   to), and what moves: `fg` with an `anim` for the main object, `sky`, `glints`, `glow`, `sand`. Every change
   is a straight cut, which is the default, so leave `in` out. No morphs, pushes, whip pans or dissolves: Ryan
   rejected all of them.
5. `python ads/engine/painted.py matte ads/<reel>` cuts out the object in every key that has an `fg`, hooks
   included.
6. Anything that has to be believed is a real image. `python ads/engine/painted.py grid <painting> <out.jpg>`
   gives a labelled grid: read the four corners of the phone screen or the frame off it and add a `paste`
   entry, timed with `on` to the word that names it. A page can `scroll`, and a spoken number can get a `ring`.
   A page on a phone gets `"on": -0.4` so it is there on the first frame after the cut.
   Keep real numbers out of the caption band (frame rows .68 to .72).
7. Look before rendering: `python ads/engine/painted.py still ads/<reel>/a <seconds> out.jpg` for one frame,
   `python ads/engine/painted.py strip ads/<reel>/a <t0> <t1> 9 out.jpg` for a move or a cut.
8. `python ads/engine/painted.py build ads/<reel>/a <name>a`, and the same for `b` and `c`.
9. `python ads/engine/check.py ads/<reel>/a ads/<reel>/a/out/<name>a_share.mp4`, and the same for `b` and `c`.

## Put them in the trial queue

Ryan tests organically before spending: every finished reel goes out as an Instagram trial reel through
Upload-Post. The grid, the captions, the job ids, the settings and how to judge the result are in
`TRIAL_QUEUE.md`. Caption style: the hook as a statement, two lines of detail, one question, then the apply and
proof links and `#explore`. No client names, no prices, every number one that is on the proof page.

## New hook on an existing angle

Add an entry under `"hooks"` in `script.json` and a `hook_<id>` function in `build.py`, then run steps 3 to 7
for that id. Only the new opening line is recorded: the body reads are reused from `takes/`.
A second hook on the same body is a new ad to Meta.

## Swap in a real voice

Record the script on a phone in one take, then:

```bash
python ads/engine/vo.py align ads/<angle>/<hook> path/to/recording.wav
```

Re-run steps 5 to 7. Every piece re-times itself to the new take. Set `"voice_fx": {"radio": 0}` in `script.json`
for a clean voice, or leave it at 0.7 for the old wireless sound.

To keep the narrator but change its tone, point `"ref"` in `script.json` at a different 10 to 15 second clip.
Only use a real person's voice there with that person's say-so.
