---
name: paper-collage-ads
description: Make a "Vox style" paper-collage documentary ad (hook, history, villain, product, offer) for Stradvert or a client, start to finish in code. Use when Ryan asks for an AI ad, a paper ad, a Vox ad, a documentary style ad, a new hook variant of one of the existing collage ads, or wants an ad built from a case study, a dashboard screenshot or old street footage. Covers the 5 decisions, the script rules, the Stradvert rails, the old-radio voice, era-switching real music with a rights gate, and the render and check pipeline in ads/engine.
---

# Paper-collage explainer ads

Source: Ecom Ron's video and his "Paper-Collage Explainer Ad" playbook, adapted for Stradvert on 17 December 2026.
The format: a 35 to 50 second vertical video that teaches a piece of history, animated as paper cut-outs on
parchment with one narrator. It reads as a mini documentary, so people do not scroll past it by habit, and the
offer only shows up after they already believe.

Working examples live in `ads/stradvert-vox-01` (the 290x allocation story) and `ads/stradvert-vox-02`
(the Black Friday longevity story). Copy one of those folders to start a new ad.

## 1. The five decisions come first. No script until they are locked.

AI makes the ad. It does not make it sell. These five are where the money is, and one weak answer kills the ad
however good it looks.

| Decision | Question | Stradvert default |
|---|---|---|
| Buyer | Who is it for, and what problem are they living with? Be specific. | A DTC brand or app spending £10,000+ a month on Meta whose creative burns out in about three weeks and whose UGC all looks the same |
| Hero product | Which ONE thing is the ad about? Never the whole range. | Street interview ads. Not "content", not the packages |
| History | What true, surprising story sits behind it? Three fast facts from different times or places. | Asking strangers on the street is older than TV (Vox Pop radio 1932, the Pepsi Challenge 1975, New Coke 1985), or ads that outlived everyone's expectations (Tootsie Pop 1970, the Discount Tire ad 1975) |
| Villain | What changed, so people forgot? A what, not a who, where possible. | Ads moved indoors: a phone, a ring light, a discount code, anyone can make it so everyone did. Or: online ads burn out in weeks |
| Offer | The exact deal, word for word, and what it covers. | A free written concept in two working days (the question, four hooks, the angle) at stradvert.org/apply |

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

- 35 to 50 seconds. 110 to 140 words. About 3 words a second.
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
(62.69% thumbstop on RMH603), so always put real frames inside the collage.

## 3. Research before writing (Ron's method)

1. In an ad spy tool, filter a competitor's ads by impressions or rank. Ignore anything outside the top 5 percent.
2. Look for new ads (under two weeks) already in the top slice. That is the window.
3. Pull the transcript of the reference ad and break it into the five decisions. Copy the format, never the
   words, the history or the artwork.

## 4. Stradvert rails. These override everything above.

- No em dashes or en dashes anywhere, including on-screen text, captions, file comments and commit messages.
- Hybrid rule: paper props are drawn in code, people are never synthesised. Faces come only from real Stradvert
  footage, numbers only from real dashboard screenshots. The safe claim is "Really filmed. No AI." about the
  street footage, never about the collage itself.
- Never on screen or in the voice: unscripted, no actors, real reactions, pioneered, nice guy, Fiverr, any price.
- No anti-actor argument. No guarantee language. "This is what it did for that client."
- Only name clients on the proof page: Real Mad Honey, DOT Trading, Pulse of Potential. Otherwise "one client".
- Every number must be one Ryan can screenshot. Never round up. Check `stradvert-proof-vault` AND the live
  page at stradvert.org/proof before quoting; where they disagree the live page wins and Ryan gets told.
- Real Mad Honey figures are spend, never "made". The 290x claim compares against the client's OTHER video ads
  (which got €225 to €372 each), not a "next best" ad. Ryan corrected this on 17 Dec 2026.
- Pulse of Potential: five of twelve survived, never one ad. The Black Friday story: Sloth (filmed June 2025)
  and Uni Street Interview (filmed October 2025) were the account's top two ads by spend in November 2026
  (€48,467.11 and €36,923.86, €85,390.97 together) and again 27 to 30 November (€17,663.28 and €17,119.47,
  €34,782.75 together). "Nobody briefed them for the sale. Meta chose them."
- Only two URLs may appear: stradvert.org/proof and stradvert.org/apply. Verify /apply loads before shipping.
- History facts need a source in the ad's notes file. If a fact cannot be sourced, cut it.
- Brand names in the voice (Pepsi, Coca-Cola, Meta, Tootsie Pop, Guinness) are Ryan's call. Flag them each time.

## 5. Voice

Ryan's direction (17 Dec 2026): an old man, close to an old wireless announcer, to match the old-fashioned
material.

- Scratch voice: Kokoro (offline). Current setting in `script.json`: `"voice": "bm_lewis*0.6+am_santa*0.4"`,
  `"pitch": -1.0`, speed about 1.22, and `"voice_fx": {"radio": 0.85}` which the mixer turns into a narrow band,
  valve grit, slow AM flutter, hiss and crackle.
- This is a stand-in. The real upgrade is Ryan (or a hired older voice) reading the script into a phone:
  `python ads/engine/vo.py align <ad_dir> <recording.wav>` re-times every piece to the new take.
- One flowing take, no pauses between sentences. Transcribe the take and compare to the script word for word.
- Kokoro traps: speed is not linear (1.27 dropped words where 1.25 was fine), and a line that opens with a small
  word ("A", "In", "Then") can lose it. Slow that one line with a per-line `"speed"`.

## 6. Music

Ryan's direction: music switches to the year being talked about, and nothing AI-generated.

- Real recordings only, listed with rights in `ads/music/CREDITS.md`. The mixer never synthesises music.
- `script.json` takes a list: one entry per stretch, each starting on a line id. `"start": "auto"` skips a quiet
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

```bash
bash ads/setup.sh                                   # once per machine: models, fonts, python packages
python ads/engine/vo.py full ads/<ad>               # voiceover + word timestamps, checked against the script
python ads/<ad>/build.py stills full                # one frame per scene, look at every one before rendering
python ads/<ad>/build.py                            # full render, about 2.5 minutes
python ads/<ad>/build.py marks                      # scene and cue times for the mixer and the checker
python ads/engine/mix.py ads/<ad> <name>            # voice + foley + era music, mastered to -14 LUFS
python ads/engine/check.py ads/<ad> ads/<ad>/out/<name>.mp4
```

`build.py` is a list of pieces, each cued to a spoken word: `ad.add(sprite, x, y, T('word'), 'slap')`.
`T('word', 2)` is the second time the word is said. Matching is "starts with", so "ad" also hits "ads".
Sprites come from `ads/engine/collage.py` (paper, torn clippings, polaroids, stamps, ransom letters, typed
slips) and `ads/engine/props.py` (radio, microphone, TV, calendar, phone, shopfront and so on, all drawn in code).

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
- A second hook on the same body is a new ad. So is flipping history and benefits. Ship two or three hooks per
  body and let Meta pick. Use `triple-hook-scripting` for the alternates.
- Every ad folder keeps an `AD.md`: the five decisions, the hook options and the pick, the script, the facts with
  sources, the proof used, and anything Ryan still has to decide.

## 9. Practical traps

- Large Google Drive files: `curl -L "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`.
- A dashboard thumbnail blown up looks cheap. Ask for a real frame of the ad and drop it in `assets/`.
- Small line-opening words get buried by page-turn sounds. The mixer dips foley and music for a third of a
  second at each line start; keep that in if the mixer is changed.
- Brand colours for Stradvert: black, yellow, white. Offer scene shows the logo, FREE, "written concept",
  "2 WORKING DAYS", the three deliverables and stradvert.org/apply.
