# Street ad reel: a street interview ad where the brand arrives late

First used 28 Nov 2026 for a spec ad for an app, cut from one 19 minute raw. Ryan's flow for these is in the repo
`CLAUDE.md`: a walk-up, reaction or curiosity hook, the question as a pain point, different people saying the same
thing, a follow-up that digs in, and the brand "in the very late end of the video" as "the solution to their pain
point". His notes on the plan for this one: "keep the reveal super short really brand facing", for the product shot
"go and find a screenshot or recording yourself" or "animations can symbolise it", "maybe blur the nos", and "its a
spec piece".

Output is 1080x1920. No footage, frames, transcripts, edit lists or `data.json` live in this repo.

## Shape that worked (38 s)

1. **Hook, 6 s.** The question as he walks up, and the first answer is already the confession. The headline pill is on
   from frame one with a bracketed line under it. Punch in on the answer.
2. **The pain in their words, 11 s.** Three more people, one line each (one of them a "no", blurred), the dig ("takes a
   lot of time, doesn't it?") and one number from a customer that lands as a chip.
3. **The brand, under 3 s.** The chip holds on a freeze under his first words, then a full-frame card in the brand's
   colour: the mark pops, the name wipes on as he says it, the one spoken claim is the headline, the brand's own app
   screen sits in a phone, and a badge rides in showing the old number and flips to the new one on its word.
4. **After the brand, 16 s.** A reaction, the objection with his answer to it, one user line, then the payoff that
   closes the hook and "check it out". A small brand bug sits at the top and the lit caption word switches from yellow
   to the brand colour.
5. **End card, 2 s.** Mark, name, the claim, a download button, and "Spec ad by Stradvert" with stradvert.org when the
   brand did not commission the ad.

The name first lands at 45 percent of the runtime. Everything after it is reaction, objection, proof and payoff.

## Files

- `comp.html`, `render.js`: composition and renderer (`node render.js 15,75,125 test` for stills, `node render.js "" out 4` for all).
- `brand_assets.py`: mark, icon and cut-out phone from the brand's public store listing (icon and one screenshot).
- `blur.py`: blurs one face across a run of frames from a few hand keyframes.
- `signs.py`: paints another brand's shop sign out of the background (run with `test` first and look at the crops).
- `score.py`: sparse plucked bed before the brand, a riser and a hit as it lands, a fuller groove after, thinner under
  the objection, a hit on the end card. Uses `../counter_reel/synth.py`.
- `fonts/`: Poppins for the brand card (open licence). Copy Montserrat from `../minimal_portrait_reel/fonts/`.
- Cut, level and mix with `../counter_reel/` (`cut.py` needs a grade preset for the footage, `level.py`, `mix.sh`),
  place cuts with `../raw_review/strip.py`, check with `../raw_review/cutcheck.py`.

## data.json

| field | meaning |
| --- | --- |
| `nf`, `total` | frames in `frames/` and frames to render |
| `shots` | `{t0, t1, z0, z1, fx, fy, sx, sy, pop, steps}`: zoom from `z0` to `z1`, the point `fx, fy` of the source sits at `sx, sy` on screen. `steps` reframe inside a shot on a word |
| `caps`, `capEnd`, `capY` | caption groups `[[word, time], ...]`, an optional end time per group, an optional top position per group (640 while the brand card is up) |
| `pills` | the hook headline `{text, s, e, wipe}` (`**word**` gets the yellow wipe) and its bracketed line `{text, s, e, sub}` |
| `stickers`, `chips` | emoji `{e, s, d, x, y, r}` and a spoken number as a chip `{text, emoji, s, e, x, y, rot}` |
| `brand` | `{s, e, iconAt, nameAt, headAt, badgeAt, color, name, head: [lines], old, big, unit, mark, icon, phone}`: the card. `old` is the customer's number, `big` and `unit` the brand's, both spoken |
| `accentAt` | when the lit caption word switches to the brand colour |
| `bug` | `{s, e}`: the small mark and name at the top after the card |
| `end` | `{s, head, cta, foot1, foot2}`: the end card |
| `whips`, `flashes`, `thin` | zoom-blur cuts, white flashes, and the window where the drums drop out |

## Steps

1. Plan first: hook options and the beat by beat flow in text, and wait for his OK.
2. Transcribe, then re-transcribe the chosen stretches with the stronger model and align the final words (`../raw_review/`).
3. Place every cut on the loudness strip, write the edit list, `../counter_reel/cut.py`, then `cutcheck.py` on the voice.
4. Frame fixes after every cut: `blur.py`, `signs.py`, and overwrite a piece's frames with the previous shot's last
   frame when its voice should run over a freeze.
5. `brand_assets.py`, `data.json`, stills of every scene, then the full render.
6. `level.py`, `score.py`, `mix.sh`, `cutcheck.py` on the mix, encode, and check the finished file.

## Checks that mattered

- **Check the product's own listing before a line about it goes in.** Three spoken lines did not match it (a wrong
  number of minutes in one take, a bigger library than the listing gives, "has all of them" after answers the product
  does not cover). Only the takes that match were used, and the reply said which were dropped.
- **A slang word can transcribe two ways.** Run the stretch through two models, raw and noise reduced, at several
  window lengths, and go with the clear majority. Say in the reply that the caption differs from the plan.
- **Who says a short "no".** The host repeats answers ("No?") and his echo is the loud one. On the strip a quiet "no"
  then a loud one is guest then host. Only a "no" that can be heard from the person counts.
- **Numbers on the product screen.** Pass boxes to `brand_assets.py` for small counts, and let the badge sit over
  anything else with a number that nobody says.
- **Another brand's sign behind an interview.** Framing alone could not lose it without crowding the headline, so the
  letters and logo are painted out. A shop that is part of the joke stayed.
- **No gap in the audio where the reveal starts.** Cut on the 20 ms dip with `ain` and a short fade, then check the
  piece and the full pass.
- **Guests are quiet next to the host.** Level each person's lines separately, and split two lines by the same person
  if one is much quieter.

## Shortening someone else's finished video (`recut.py`, `recut_joins.py`)

For a client who wants every ad at 20 to 30 seconds when some of the set came from another editor as finished files
(18 Dec 2026). There is no project file, so the cut keeps whole spoken blocks of the finished video:

- Transcribe the file, pick the blocks to keep as whole sentences, and give `recut.py` each block's first and last word time.
  The words only say where to look: each sound edge goes to the quietest 20 ms near it.
- The picture starts or ends on the editor's own shot change when one sits just inside the sound edge, and a cloned frame
  holds the difference, so sync is kept and no frame of the shot before flashes.
- `plan` prints every edge with its level. `render` writes the file. `recut_joins.py` makes a sheet of the two frames
  either side of every join, plus the first and last frame.
- Read every result back with two speech models: each piece starts and ends on a whole sentence, and the lines that had to
  go (a claim the brand took off its product) are gone from every file.
- The other editor's graphics, inserts and watermark are his: they stay as they are, and the reply says clean finals need
  his clean exports. The same cut list reruns on those in minutes if they are the same edit.
