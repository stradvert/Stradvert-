---
name: paper-collage-ads
description: Make a "Vox style" paper-collage documentary ad (hook, history, villain, product, offer) for Stradvert or a client, start to finish in code. Use when Ryan asks for an AI ad, a paper ad, a Vox ad, a documentary style ad, a new collage angle, new hook variants of one of the existing collage ads, or wants an ad built from a case study or a dashboard screenshot. Not for street interview ads cut from real footage (client or his own), which use ad-hooks-playbook, street-interview-edit and video/street_ad_reel. Covers the 5 decisions, the spoken-script rules, the Stradvert rails, the human-sounding old-radio narrator, era-switching real music with a rights gate, hook variants on one body, and the render and check pipeline in ads/engine.
---

# Paper-collage explainer ads

## In this ads session (read first)

- Ported on 30 Dec 2026 from branch `origin/claude/eager-volta-79j5eh`. `/home/user/Stradvert-/CLAUDE.md` wins where the two disagree, unless a line here carries a newer dated word from Ryan.
- The narrator is synthetic and the props are drawn in code. CLAUDE.md rule 4 bans AI footage as b-roll: this format is Ryan's request of 17 Dec 2026 (newer than the 27 Nov note on generated imagery), and it holds for collage ads only. People and street footage stay real, as section 4 says.
- Music: CLAUDE.md asks for a real licensed track he picked by ear. The era stand-ins here are real recordings chosen by analysis, so they are drafts until he hears them.
- Links: CLAUDE.md rule 2 says stradvert.org is the only link on screen. The offer card in `ads/stradvert.py` now shows stradvert.org by default (`url=`); a path such as /apply goes on only when he approves it for that ad, and the page must load.
- Scheduling: "only when Ryan asks" (section 8) is older than his standing word of 18 and 28 Dec 2026 in CLAUDE.md (keep the trial queue full, at least ten a day). CLAUDE.md wins.
- The client names, figures and claims rules this skill used to quote are in `stradvert-proof-vault`. Read it, and the live proof page, before any number goes on screen.

Source: Ecom Ron's video and his "Paper-Collage Explainer Ad" playbook, adapted for Stradvert on 17 December 2026.
The format: a 35 to 50 second vertical video that teaches a piece of history, animated as paper cut-outs on
parchment with one narrator. It reads as a mini documentary, so people do not scroll past it by habit, and the
offer only shows up after they already believe.

Working examples (five angles, `ads/stradvert-vox-01` to `-05`, each with an `AD.md`): `ads/stradvert-vox-01` (street interviews in advertising since 1932, then how Meta allocated one client's
budget) and `ads/stradvert-vox-02` (street interviews in the press since 1921, then two 2025 ads still on top
on Black Friday 2026). Each is one angle with three hooks (folders `a`, `b`, `c`). Copy an angle folder to start a
new one. The five angle folders carry client figures and media, so they are not in this checkout: read them with
`git show origin/claude/eager-volta-79j5eh:ads/stradvert-vox-02/build.py` (and `script.json`, `AD.md`), copy them into a working folder, and keep
client figures out of anything that comes back into the repo.

Ryan's standing notes (17 Dec 2026): the history must be examples of STREET INTERVIEWS through history, in every
angle. He preferred that to the "ad fatigue" history (long-running TV ads), which was dropped. Ship angles in
sets: 2 angles, 3 hook variations each.

## 1. The five decisions come first. No script until they are locked.

AI makes the ad. It does not make it sell. These five are where the money is, and one weak answer kills the ad
however good it looks.

| Decision | Question | Stradvert default |
|---|---|---|
| Buyer | Who is it for, and what problem are they living with? Be specific. | A DTC brand or app spending £10,000+ a month on Meta whose creative burns out in about three weeks and whose UGC all looks the same |
| Hero product | Which ONE thing is the ad about? Never the whole range. | Street interview ads. Not "content", not the packages |
| History | What true, surprising story sits behind it? Two or three fast facts from different times or places. | Street interviews through history, always. In advertising: Vox Pop radio 1932, the Pepsi Challenge 1975, New Coke 1985. In the press: the New York Daily News "Inquiring Fotographer" from 1921, Jacqueline Bouvier as the Washington Times-Herald's "Inquiring Camera Girl" by 1952. Still unused: TV vox pops, election night street polls |
| Villain | What changed, so people forgot? A what, not a who, where possible. | Ads moved indoors: a phone and a discount code, so everybody made the same one. Or the softer bridge: ad styles have come and gone, a stranger answering a question never looks dated |
| Offer | The exact deal, word for word, and what it covers. | Apply at stradvert.org/apply, and after a 30 minute call you get a free written concept within two working days, whether we work together or not (the apply page's own words) |

Tell Ryan which answers are weak before building. Do not quietly fix a weak one and move on.

History first or benefits first: put the benefit inside the hook, go to history, then come back to the benefit
with the reason it happens.

## 2. The script

| Section | Seconds | Job |
|---|---|---|
| Hook | 0 to 5 | A question that ties an ordinary or old thing to the result the buyer wants |
| History | 5 to 16 | Two or three fast, true facts, one sentence each |
| Villain | 16 to 20 | What changed and why people forgot |
| How it works | 20 to 32 | Each benefit with a plain "because" or "so" |
| Product | 32 to 40 | What it is. For Stradvert this is where the real dashboard goes |
| Offer | 40 to 47 | The deal, what it covers, stated once |

Rules to hold:

- Write it to be SPOKEN. Ryan's note on the first drafts: "the speech isn't very human and needs to be said like
  spoke. Sentences instead of choppy." So no fragments ("Houston. Two ad salesmen..."), no one-word sentences, no
  colon lists. Each script line is one or two full sentences joined the way a person talks ("Back in 1932, ...",
  "By 1975, ...", "and ten years later ..."). Read it out loud before recording: if you would not say it to a
  friend in that order, rewrite it.
- 35 to 50 seconds. 125 to 137 words is what fits at a human pace (about 2.9 words a second). Numbers cost more
  than they look: a six figure sum said exactly takes five to eight spoken words. A hook made of two big figures runs about 7.5 seconds.
- Something new on screen every 1 to 2 seconds, each piece landing on the word it illustrates.
- Product (or logo, or a real street frame) small in the hook, big near the end.
- Offer once, at the end. No fake urgency. A deadline only if it is real.
- Every benefit gets a because.
- First frame: a colour, an object, a face. Never a blank page.
- Keep important content out of the top tenth and bottom fifth of the frame.
- Never let AI generate the product. For Stradvert that means never generate a person, a street scene or a dashboard.

Hook formula: "Could a [humble or old thing] explain / still be [result the buyer wants]?"
The test: if the viewer can answer it instantly, or reply "obviously", it is a bad hook. Write ten, half naming
one result and half stacking three short ones, questions only, then pick one and say why.

Why the format works (use this to judge a draft): it does not look like an ad; the hook is a question they
cannot leave open; history is a fact where "we are great" is a claim; the villain answers "why have I not heard
of this"; the offer arrives after belief.

Skip the format when the thing sells on looks alone, when there is no honest history, or when a real human
face would sell it better. For Stradvert the last point matters: the real street clip is the strongest asset
(a client's street ad holds the best thumbstop rate in `stradvert-proof-vault`), so always put real frames inside the collage.

## 3. Research before writing (Ron's method)

1. In an ad spy tool, filter a competitor's ads by impressions or rank. Ignore anything outside the top 5 percent.
2. Look for new ads (under two weeks) already in the top slice. That is the window.
3. Pull the transcript of the reference ad and break it into the five decisions. Copy the format, never the
   words, the history or the artwork.

## 4. Stradvert rails. These override everything above.

- No em dashes or en dashes anywhere, including on-screen text, captions, file comments and commit messages.
- Hybrid rule: paper props are drawn in code, people are never synthesised. Faces come only from real Stradvert
  footage, numbers only from real dashboard screenshots.
- Banned claim words, the client that is never named and each client's claims wording are in the account skills
  `stradvert-standing-facts` and `stradvert-proof-vault` (CLAUDE.md rule 9). Read them before any claim, name or number.
- Every number must be one Ryan can screenshot. Never round up. Check `stradvert-proof-vault` AND the live
  page at stradvert.org/proof before quoting; where they disagree the live page wins and Ryan gets told.
- Every number on screen is said in the voice (CLAUDE.md rule 3).
- On screen: stradvert.org only (CLAUDE.md rule 2). /proof and /apply go in the post caption or description unless
  Ryan approves a path for that ad. Verify any path loads before shipping.
- History facts need a source in the ad's notes file. If a fact cannot be sourced, cut it.
- Brand and personal names in the voice (Pepsi, Coca-Cola, Meta, Jackie Kennedy) are Ryan's call. Flag them each
  time. A real person from history is named in words only: no photo, no likeness, a generic drawn silhouette.
- The offer on screen is only what the apply page says. The old "question, four hooks, angle" list was my wording
  and is gone.

## 5. Voice

Ryan's direction: an old man, close to an old wireless announcer (17 Dec 2026), and it has to sound human, said
the way someone speaks, not line by line (same day, after hearing the first voice).

- Narrator: Chatterbox Turbo (Resemble AI, MIT licence) run offline in `ads/engine/voice.py`. It reads a whole
  script line (one or two sentences) in one breath, so the sentences run into each other naturally.
  `script.json`: `"engine": "chatterbox"`, `"ref": "ads/voice/storyteller.wav"`, `"tempo": 1.08`, `"gap": 0.24`,
  `"voice_fx": {"radio": 0.7}`. The wav is not in this checkout (no media in the public repo): make it once with
  `python ads/engine/vo.py ref ads/voice/storyteller.wav`.
- The narrator takes its tone from the `ref` clip. Ours is itself synthetic (Kokoro, two British voices blended
  and pitched down 1.5 semitones: `python ads/engine/vo.py ref <out.wav>`), so nobody's real voice is copied.
  Never point `ref` at a recording of a real person without that person's say-so. For Ryan's own voice, ask him.
- Every line is listened back to by a speech-to-text model and compared word for word. A take that drops,
  changes or adds a word is thrown away and read again. This matters: about one take in fifteen drifts (it once
  started reciting the reference clip instead of the hook). Clean takes are kept in `<angle>/takes`, so the body
  is read once and all hooks share the very same read.
- Pace: the natural read is about 2.7 words a second. `tempo` up to 1.08 is safe; past that, cut words instead.
- The radio effect is at 0.7 (was 0.85) so the more natural voice is not buried. 0 gives a clean studio voice.
- Still the upgrade: Ryan (or a hired older voice) reads the script into a phone, then
  `python ads/engine/vo.py align <ad_dir> <recording.wav>` re-times every piece to the take.
- Claude cannot hear. Voice checks are measurements (words heard, pace, pitch), so say that every time and ask
  Ryan to listen for two things in particular: how it says "Stradvert", and whether it sounds old enough.
- `"engine": "kokoro"` is the old line-by-line reader, kept for quick scratch tests only.

## 6. Music

Ryan's direction: music switches to the year being talked about, and nothing AI-generated.

- Real recordings only, listed with rights in `ads/music/CREDITS.md`. The mixer never synthesises music. The tracks are
  not in this checkout: fetch them again from the dataset URL in `CREDITS.md`.
- `script.json` takes a list: one entry per stretch, each starting on a line id or on a mark that `build.py` saves
  (`"from": "y1985"` switches mid-sentence, on the word). `"start": "auto"` skips a quiet
  intro, `"resume"` picks a track back up as if it never stopped, `"tone": "wall"` muffles it for the villain.
  A quarter second of dial static covers each change.
- Clearance gate for paid ads: the composition AND the recording must both be provably free, or licensed.
  US recordings published before 1923 are public domain, later years clear on a rolling schedule (1925 cleared
  on 1 January 2026). A blank rights field is not clearance. Anything unproven is marked unverified.
- So a real 1930s to 1980s recording is not available. Stand-ins: a pre-1923 78 for the wireless era, CC0 tracks
  by a real musician for later decades. A licensed library track chosen by ear is the proper upgrade.
- Source that works from this workspace: the Hugging Face dataset `SoundSafari/Public-Domain-Music`
  (the Free Music Archive public domain and CC0 set). archive.org and freemusicarchive.org are blocked here.
- Claude cannot hear. Tracks are vetted by analysis (instrument tags, vocals, tempo, level). Say so every time
  and ask Ryan to judge by ear.

## 7. Build pipeline

One angle = one folder with `script.json` (the body once, the openings under `"hooks"`), `build.py`, `assets/`.
The folder lives in the session scratchpad, never inside the repo (CLAUDE.md: "Do not render inside the repo"):
below, `ads/<angle>` means `$W/<angle>` with `W=<scratchpad>/ads`, run from the repo root with `PYTHONPATH=$PWD`.
The narrator's reference wav and the music files go in the scratchpad too (point `ref` and `music` in
`script.json` there). `.gitignore` blocks angle folders and media under `ads/` as a backstop.

```bash
bash ads/setup.sh                                       # once per machine: models (about 3.8 GB), fonts, python packages
python ads/engine/variants.py ads/<angle>               # script.json -> a/ b/ c/, one ad folder per hook
python ads/engine/vo.py full ads/<angle>/a              # the voice: each line read whole, checked, kept
python ads/<angle>/build.py a stills                    # one frame per scene, look at every one before rendering
python ads/<angle>/build.py a                           # full render, about 3 minutes
python ads/<angle>/build.py a marks                     # scene and cue times for the mixer and the checker
python ads/engine/mix.py ads/<angle>/a <name>           # voice + foley + era music, mastered to -14 LUFS
python ads/engine/check.py ads/<angle>/a ads/<angle>/a/out/<name>.mp4
```

`build.py` is a list of pieces, each cued to a spoken word: `ad.add(sprite, x, y, B('word'), 'slap')`.
`T('word')` listens to the whole ad, `B('word')` only to the body after the hook, so body cues land on the same
word whichever hook is in front. `B('word', 2)` is the second time. Matching is "starts with", so "ad" also hits
"ads". Each hook is one small function (`hook_a`, `hook_b`, `hook_c`) in the same file.
`ads/stradvert.py` holds what every Stradvert ad shares: the product page and the offer page. Change the offer
there once. It loads `logo_card.png` from the angle's `assets/` folder: put his real logo file there.
Sprites come from `ads/engine/collage.py` (paper, torn clippings, polaroids, stamps, ransom letters, typed
slips) and `ads/engine/props.py` (radio, microphone, newspaper, press camera, TV, calendar, phone, ox, guess ticket, magnifier, DSLR, clock, tick
and so on, all
drawn in code).

Report these checks to Ryan every time, with the result of each:

1. Format: 1080x1920, 30 fps, 48 kHz audio, length matches the voiceover.
2. Loudness: -14 LUFS plus or minus 1.
3. Words: the FINAL mixed audio transcribes to the script word for word (not just the dry voice).
4. One frame from every scene looked at, and the offer scene shows the exact offer and URL.
5. Every number on screen traced to a screenshot.

## 8. Review and variations

- Ryan watches on his phone, with sound, twice, and gives notes with timestamps ("at 0:12 the stamp is too
  small"). Change only what the notes name and re-render only the affected scenes.
- Speed changes in small steps: 5 percent, not 10.
- A second hook on the same body is a new ad. So is flipping history and benefits. Ship three hooks per body
  and let Meta pick: add an entry under `"hooks"` in `script.json`, a `hook_x` function in `build.py`, run
  `variants.py`, and only the new hook line is recorded. Use `triple-hook-scripting` for the alternates, and give
  each hook a different pull (the multiplier, the two raw figures, a contradiction, a famous name).
- Organic test before spend: finished reels go out as Instagram trial reels through Upload-Post, on a grid
  where each angle keeps one time of day and the hooks rotate across days. The schedule, captions, settings and
  how to read the result lived in `ads/TRIAL_QUEUE.md` and `ads/trial_queue.json` on branch `origin/claude/eager-volta-79j5eh` (they hold
  his handle and job ids, so they are not in this checkout); the live queue log is in `video_out/`. Scheduling is only done when
  Ryan asks for it. The AI label goes on while the narrator is synthetic.
- Every ad folder keeps an `AD.md`: the five decisions, the hook options and the pick, the script, the facts with
  sources, the proof used, and anything Ryan still has to decide.

## 9. Practical traps

- Large Google Drive files: `curl -L "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`.
- A dashboard thumbnail blown up looks cheap. Ask for a real frame of the ad and drop it in `assets/`.
- Small line-opening words get buried by page-turn sounds. The mixer dips foley and music for a third of a
  second at each line start; keep that in if the mixer is changed.
- Brand colours for Stradvert: black, yellow, white. Offer scene shows the logo, "after a quick call", FREE,
  "written concept", "whether we work together or not" and stradvert.org. A number on the card (a call length, a
  number of days, a spend level) goes on only if the voice says it (CLAUDE.md rule 3), and a path after
  stradvert.org only if Ryan approves it for that ad (rule 2).
- A cue word that is also a line id returns the line's time: `T('why')` in an ad with a line called "why" lands
  thirty seconds late. Cue the next word instead.
- A speech-to-text model fed a whole 50 second ad can lose its place where its windows meet and invent a phrase.
  `vo.py` and `check.py` therefore listen line by line. If a check fails on words nobody could have said, suspect
  the listener before the voice.
- The narrator says "Stradvert" cleanly before an "f" word ("Stradvert films", "Stradvert found another
  way") and slurs it before "published", "did" or "fixed", or after "at". Give the product sentence its own
  short line so a bad take costs five seconds to redo, and try three takes of any new phrasing before locking it.
- Years are read "nineteen oh seven", and the listener writes "nine pounds" as a pound sign and a 9. `vo.py`
  handles both. If a line fails on a homophone ("guess" heard as "guest"), reword the line, do not alias it.
- Lettering near a ringed polaroid must end left of the ring, and a stamp needs a colour that contrasts with
  the page under it (a blue stamp on a blue sheet disappears).
- The face goes on screen from frame 0 in every hook. A hook that opens on props alone loses the scroll.
- The contact sheet samples just after each line ends, so it sometimes catches the next page sliding in. Check
  the `still_<scene>.jpg` files before calling it a layout fault.
- The listener cannot spell "Stradvert" (it hears Str advert, Stradverd, Stradford). Those spellings are accepted
  through `heard_as` in `script.json`. Do not add an alias for anything that would sound wrong out loud.
