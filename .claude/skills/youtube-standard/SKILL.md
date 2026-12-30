---
name: youtube-standard
description: In this ads session, use it for YouTube long form and Going Human work, and its motion graphics section (7b) for proof reels and promo edits; client ads and street reels use the repo's edit skills first. Ryan's YouTube standard for the Going Human series and any long-form video. Use EVERY time you script, title, package, plan a shoot for, or edit a YouTube video for Ryan. Built from transcript studies of Iman Gadzhi, School of Hard Knocks, Channel 5, Brandon Buckingham, Ryan's own channel and the 1of10 Outlier Report 2026 on titles, thumbnails, length and upload time, a library of 24 proven thumbnail formats, MrBeast's 10 storytelling principles via TubeLab, and a frame-by-frame motion graphics blueprint (content/youtube/study/). Use it too for any motion graphics, proof reel or promo edit. Overrides older scripts in content/youtube/.
---

# Ryan's YouTube standard

## In this ads session (read first)

- Ported on 30 Dec 2026 from the YouTube session (branch `origin/claude/sharp-meitner-g8i00a`). `/home/user/Stradvert-/CLAUDE.md` wins where the two disagree, unless a line here carries a newer dated word from Ryan. Kept as written apart from client figures, view counts, a personal link and his handle, which the public repo cannot hold.
- Newer dated words here that replace older CLAUDE.md long form notes for Going Human episodes: cardboard and marker graphics (27 Dec, over the glass look of 1 Dec), real recorded music changing about once a minute (27 Dec, over the no-tune default of 29 Nov), captions on other people only (27 Dec).
- CLAUDE.md still wins on: rule 2 (stradvert.org is the only link on screen, so the booking link, /proof and /apply go in the description, never on screen unless Ryan OKs the path for that video), rules 3, 5, 9 and 10, his fixed street interview look for reels on his feed, no progress bar, and music always a real track he picked by ear.
- Section 7b gives the accent yellow as #ffe600. The repo's templates and the doodle engine use his yellow #FCEF00 (CLAUDE.md, 12 Dec): match the template in hand and say which in the reply.
- The scoring tools are in `tools/youtube/`, the study files in `content/youtube/study/`, the pictogram engine in `tools/motion/pictogram/` (its numbers are placeholders in `FIG`: fill them per job from the proof vault).

Source studies live in `content/youtube/study/`. Read the one that matches the format before writing. Scoring tools live in `tools/youtube/` (hookscore.py, title.py, deadair.py, retention.py). They are rough word-pattern checks: a low score means look again, a high score proves nothing.

The audience is marketing managers and brand owners. The job is booked calls, not views. Every rule below serves that.

## 0. House style since 27 Dec 2026: dry humour quests (overrides anything below that clashes)

Ryan's call, from Dani's "I Secretly Made a Viral Game" (`content/youtube/study/dani-viral-game.md`, read it before scripting). Every Going Human episode is now a quest with skits, not a lecture or a plain interview reel.

- Start from something real somebody said. One rule, one deadline, one thing Ryan loses. The ending is decided on the day and the script covers both results.
- Each step is a tiny story: plan, it breaks, daft fix, next. Lessons only appear because the next step needs them.
- Dry, not loud: flat face, understatement, a one second hold instead of a scream or a zoom. The joke is always on Ryan, never a stranger.
- Running parts: Colin (a laptop in a tie, his lines are what the AI really typed), the client (Ryan in a gilet, in doorways), the wooden spoons (fifty bought in Episode 1, the count never resets), "Right. I'm going outside."
- All graphics are cardboard and black marker, filmed for real or stop motion. Ryan called the earlier glossy animation "absolutely terrible". Section 7b is for ads and proof reels only.
- One serious stretch per episode with no jokes and no music.
- Music is real recorded tracks cleared for YouTube, mostly serious classical under daft things, changing about once a minute. Ryan hears and approves each one first. No beatboxed score: he ruled it out on 27 Dec ("more effort than worth and irrelevant"). An odd mouth-made sound effect is fine.
- Ryan does the voices. His rule is "as long as it isn't cringey": good voice, boring words, ten seconds, never announced.
- The wide shot gag, up to three times: something looks or sounds expensive, go wide, it's just Ryan.
- He wears a hi-vis with HUMAN on the back all series, except when filming the actual ad.
- Rotate at least five looks: full body cut-out stood inside the thing, straight-on kitchen, a skit set, black screen phone call, cardboard on a table, the street. No look lasts more than about 15 seconds unless a stranger is talking.
- Take the talking out of the biggest turn in the story: 7 to 15 seconds, nothing said. Two or three of these per episode.
- Misdirection is the main joke. Four or five turns per episode where the viewer thinks they know what's coming, or that it's over, and it changes. Play the wrong version straight, let the music lie, turn. Fake endings are three or four seconds. Never mislead on a number, a result or a stranger's reaction.
- Keep the cast tiny and the premise sayable in one breath. Ryan said the first draft "didn't make sense" because it had too many characters and running gags. Show him pictures, not a long script.
- Captions on other people only, one colour each. One small background detail changes all episode and is never mentioned.
- The sell is one line at the end. Proof numbers appear once near the start and once near the end.
- hookscore.py marks story openings as weak. Ignore it for these.

## 1. Pick the format first

| Format | Use for | Model |
|---|---|---|
| A. Street episode | Trade shows, business districts, "asking X" videos | School of Hard Knocks + Channel 5 |
| B. Inside episode | A visit with stakes: an HQ, a client, an event | Brandon Buckingham |
| C. Talking head with proof | Lessons, results, breakdowns | Iman Gadzhi |

Do not mix formats inside one video. A personal-story vlog is not a format: story only appears as one failure beat inside A, B or C.

## 1b. The story engine (every format, from content/youtube/study/mrbeast-10-storytelling-principles.md)

Before writing a script, fill in these seven lines. If one is blank, the video isn't ready to film.

1. **One-line sell:** setup, rule and prize in one sentence. It is the title said out loud and the first line of the video.
2. **Ladder:** the order the video climbs in, smallest or cheapest first, each step bigger (founders by turnover, stands by cost, street then office then founder).
3. **Counter:** one number on screen that tracks the challenge and changes often (founders asked, yeses, total wasted, total spent).
4. **Stakes:** what someone gives up, said out loud. Show them thinking. Let them say why.
5. **Prediction:** Ryan's bet, said to camera in the first minute and paid off in the last (the house daily format, which beat his usual views several times over).
6. **Twist at about 65% of runtime:** when the pattern gets predictable, change who wins or what's at stake. Plan one; keep the real one if the day gives you a better one.
7. **Biggest moment last:** the best answer is the final scene before a close under 45 seconds. Tease it in the first minute and remind people at the midpoint.

Opening order for every format: payoff first, then the plan, then the first step on screen before 0:20 to 0:35. The format is the star: build on a rule anyone could play with strangers, never on a guest list. Titles are statements or orders, never questions.

## 2. Title and thumbnail (all formats)

Data source for this section: `content/youtube/study/1of10-outlier-report-2026.md` (105,509 outlier videos, 2026). Where it disagrees with an older rule here, it wins.

**Title**
- 6 or 7 words (Ryan's 25 to 44 audience peaks there), under 45 characters. The subject must survive a 40-character mobile cut.
- First person: "I" or "we" (+30% over no person). "You" titles are the weakest unless the angle is fear or desire.
- A statement, never a question (questions -14%). Negative tension beats positive (+20%): refusal, loss, a problem. It must be true.
- Punctuation: an ellipsis is the only mark that helps (+21%). No pipes or colons (-15%), no year (-19%), no emoji, no exclamation mark. A number only when the number is the whole hook (numbers -11% on average).
- No trade words (UGC, creatives, agency, ROAS, retainer). Iman's trade titles are his worst performers.
- Format A: "I Asked [specific, enviable group] [one question]". A vague group loses.
- Format B: the tension in first person, place named in the words, not after a pipe ("They Sell AI... Then They Hired Me").
- Format C: a first-person statement of the result or the refusal. Number only if it is the hook.
- Write ten titles, run `tools/youtube/title.py`, show Ryan the top three with the issue on each.
- Known flop on Ryan's channel: "Why Brands Pay Me To Talk to Strangers" (one of his weakest). Do not reuse the "X pays me to Y" shape.

**Thumbnail**
- Start from a proven format, never a blank canvas. Library of 24 with how-to for each: `content/youtube/study/thumbnail-formats-24.md`. Take formats from outside business and marketing so Ryan doesn't look like every other business channel.
- Ryan's formats, in order: Handwritten Sign (cardboard, marker, one word, on a street), Street Sandwich (interviewee left, Ryan with mic right, their best 3 to 5 words between them, one phrase in a red box; the default for Format A), Face-Off (small Ryan with a mic against a giant AI face or screen), Split-Reality or Two-Word Contrast (AI face against a stranger), Sticker Callout (one red confession tag, 1 to 2 words), Cinematic Portrait (no text, hard grade). A small "GOING HUMAN 1" episode badge, same corner every episode, is allowed; it is not a logo.
- Ship three. Every episode gets three thumbnails from three different formats, run in YouTube Studio's Test & Compare (it picks by watch time). Shoot all three on the day.
- No text is the default. If text, one word, at the top, in black, white or red, saying something the title does not. The quote in a Street Sandwich and the Serif Statement (2 to 4 words) are the only longer exceptions. Never a question, never yellow.
- Two or more faces, Ryan plus the guest or a crowd (one face is the weakest). Biggest face 25 to 35% of the frame. A face reacting to the thing beats the thing alone.
- Expression: a clear reaction to the subject, shocked, doubtful or worried. Never blank, and never a cartoon scream (only 5% of breakout thumbnails use one).
- Blur the thing the viewer wants to see (+30%). No logos (-21%), borders, red X or tick, emoji, money signs.
- Dominant colour cyan, orange or green. Check it at 120 pixels wide: if you can't tell what's happening at thumb size, simplify.

**Length and upload**
- Nothing between 4 and 10 minutes (the dead zone). Formats A and B: 15 to 25 minutes. Format C: at least 12 minutes.
- Publish 10:00 to 11:00 UK in winter, 11:00 to 12:00 in summer (10am to 12pm UTC).

## 3. The first 90 seconds

**Format C (talking head):**
- "You" in the first sentence.
- The title said back as a numbered promise before 0:16.
- First real value before 0:55, inside 200 words. No "quick context" block, no channel intro.
- Credential as one clause with a number, undercut within 10 seconds.

**Format A (street):**
- 0:00 to 0:45: montage of the best answers, mostly numbers, question audible, ending on a cut-off answer. Never open on Ryan talking to camera.
- 0:45 to 1:15: two-sentence promise to camera.
- First full interview starts by 1:30.

**Format B (inside):**
- Open on the ending or a contradiction.
- Then in order: place, stakes, question, promise. Under 90 seconds, ending on the words of the title.
- Third-party proof inside 20 seconds. Stakes are numbers, dates and names, and they must be true.

Write five hooks, run `tools/youtube/hookscore.py`, show Ryan the top two.

## 4. Body structure

**Format C:**
- Three or four numbered sections of 90 to 160 seconds. Repeat the title phrase in every transition.
- Each section: the rule in 10 words or fewer, "here's what I mean", the common mistake, a story with numbers, the rule again as an instruction.
- A re-hook about every 60 seconds. One open loop planted before 1:10 that pays off after halfway.
- One failure story with a number and a feeling at 35 to 45% of runtime, before the win.
- Every "I" story ends on "you". Target at least as many "you" as "I".

**Format A:**
- One spine question asked of everyone.
- Two tiers: 3 or 4 anchor interviews of 60 to 180 seconds, plus 12 to 20 bites of 5 to 20 seconds.
- A number inside the first 30 seconds of each interview, repeated back.
- Recap to camera for 15 to 20 seconds after each anchor.
- Keep one rejection in. Tease the best guest in the intro.
- Final act in a new location with a shift from funny to sincere. End on an interviewee's line that calls back to the cold open.

**Format B:**
- Narration is about a fifth of runtime: 5 to 20 seconds every 60 to 90 seconds. Silence at the peak.
- Introduce each person with name, role and one striking fact.
- Ryan is the outsider: keep one mistake in.
- End on reflection.

## 5. Interviewing (formats A and B)

- Question first, pitch second. Then "one quick minute?"
- Questions under 12 words. Ryan speaks 10 to 16% of the words.
- Follow-ups: "Why?", their last phrase repeated, "Give me a range", "Break that down", "So what you're saying is...".
- Stay deadpan and take everyone seriously. Interviewees are prospects, never a spectacle.
- Leave pauses in.
- Always finish by taking the business name and contact details to send the clip. That contact is a lead.
- Standard question list: `content/youtube/study/school-of-hard-knocks.md`, section 7.

## 6. Close

- Under 45 seconds. One destination, one specific question for the comments. No subscribe ask. On screen, stradvert.org only (CLAUDE.md rule 2). /proof, /apply and the booking link go in the caption or description unless Ryan OKs the path on screen (ad-hooks-playbook section 11 item 3); he can say the path out loud.

## 7. Edit rules

- Talking head is cut to 230 to 250 words a minute. Run `tools/youtube/deadair.py` on the transcript first; trim gaps from the middle so both sides keep a breath.
- Something new on screen at every re-hook: a number, a screenshot, a street clip. A talking head with nothing to look at is a podcast.
- Sound effects land on the cut, never before or after it. Check sync by rendering and watching the whole file, not by sampling frames.
- No motion-graphics template look for formats A and B: raw footage, hard cuts, burned-in captions, one music bridge between acts.
- Script length check: spoken words divided by 240 equals minutes. A 12-minute Format C video needs about 2,900 words of talking head, or street footage to fill the gap.

## 7b. Motion graphics (content/youtube/study/motion-graphics-blueprint.md)

The house standard for any motion graphics: proof reels, Stradvert promos, format C re-hooks, intros, end cards. Read the blueprint before building. In short:

- Shape: slow dark setup (about 13%), hard cut to the brightest frame on a beat, fast proof section (about 43%), breather on a face wall (about 11%), fly-through climax, slow word-by-word end cards and a held logo (over 25% together).
- Grid: 24 fps, 144 BPM, so one beat is 10 frames. Every cut on the grid. Flash bursts of 1 to 2 frames. Counters step every 2 frames.
- Look: near black, one accent (Stradvert yellow #ffe600), green glow only for money going up, grey for the old way. Tiny sentences, giant glowing numbers. Black and white threshold collages.
- Sound: a hit on the first frame, sub drone under the setup, a hit on every cut, a tick on every counter step, drop to sub before the end line, the biggest impact on the final line, near silence on the logo.
- Proof rails from section 9 apply to every number on screen.
- Second style, the pictogram explainer (blueprint section 8, engine in `tools/motion/pictogram/`): monochrome pawn figures, pills, ticking counters and typed boxes on a dark dot grid, one new element per narrated phrase. Use it to turn a clip that got views into a brand-owner video: proven hook in colour, footage shrinks into a card, live numbers, three reasons it held, one proof number, stradvert.org on screen (rule 2: /proof in the description unless Ryan OKs it on screen). Ryan's voice for narration; an AI voice is a placeholder only.

## 8. After publishing

- At 48 hours and 7 days, get the retention export from YouTube Studio and run `tools/youtube/retention.py`. Name the single biggest leak and change one thing in the next video.

## 9. Rails (never break)

- Banned claim words, the client that is never named and each client's claims wording are in the account skills `stradvert-standing-facts` and `stradvert-proof-vault` (CLAUDE.md rule 9). Read them before any claim, name or number.
- Every number is screenshot-able, said in the video (CLAUDE.md rule 3), and worded exactly as `stradvert-proof-vault` words it for that client.
- Links: on screen, stradvert.org only (CLAUDE.md rule 2). In descriptions and captions: stradvert.org/proof and the booking link in `stradvert-standing-facts` only.
- No em dashes or en dashes in anything written for Ryan.

## 10. Ryan's own channel

The full study (`content/youtube/study/ryan-own-channel.md`) holds his channel's figures, so it is not in this checkout. Read it on branch `origin/claude/sharp-meitner-g8i00a` with `git show`.

His one hit (many times his median) had the same pace and delivery as one of his weakest videos. What differed: a broad audience, the result as a number in line one, the same number in the title, and a first minute about the viewer. That breadth is also why it brought one client, so carry over the structure, never the audience.

- Open on one approved figure inside seven seconds, with "you" in the sentence and the screenshot on screen. Always film this as an alternative opening.
- Rule out what the buyer distrusts in the same breath (no studio, no influencers).
- Say the sceptic's line by 0:30.
- One promise, paid off inside five seconds. Never "stay till the end", never "this video is not for you".
- Named proof with the ad account on screen before 2:00. One figure per screen, one currency, no converting out loud.
- Ryan's own story stays under 25 seconds per beat and sits after the first proof.
- Voice: "So," and "Look," openers, 15 to 17 word sentences then a short stop ("Easy as."), northern British as spoken ("quid", "fella", "flipping heck"), show then tell, own mistake then the fix, dry asides, mild swearing only.
- One large revenue figure he has quoted in the past is unverified. Do not use it until Ryan confirms the client and a screenshot.
- Expect hundreds to low thousands of views from buyers, and judge a video on calls booked.

## 11. Limits of this standard

It was built from transcripts and title data only. Camera work, zoom timing, colour and sound design in the reference videos were not seen, except for motion graphics, which were studied frame by frame (section 7b). When Ryan supplies reference video files, study them frame by frame and extend section 7.
