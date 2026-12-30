---
name: clean-cuts
description: Never cut off a word or a sentence in any video of Ryan's. Use EVERY time you cut, trim, re-edit, render or queue any video with a voice in it (reels, street interviews, b-roll with voice, proof videos, YouTube, client ads), and before sending any video to Ryan. Also sets the closing call to action every reel must have.
---

# Clean cuts

## In this ads session (read first)

- Ported on 30 Dec 2026 from the YouTube session (branch `origin/claude/sharp-meitner-g8i00a`). `/home/user/Stradvert-/CLAUDE.md` wins where the two disagree, unless a line here carries a newer dated word from Ryan.
- The cut rule is the same as CLAUDE.md rule 10 (15 Dec 2026). Run both: the three checks below, and the measured dip on every edge (`video/street_interview_reel/trace.py` or `video/call_clips/trace.py`, 20 ms steps) with the readback by two speech models.
- The call to action section is for reels on his own feed and the trial queue. Client deliveries follow the client's notes (separate CTA card clips, no spoken CTA unless one was filmed), and a client job shown as organic never gets the "This was for an ad" reveal: the client stays out of the video (CLAUDE.md, 9 and 18 Dec 2026).
- Music: follow ad-hooks-playbook section 7 and section 11 item 1 (his own tracks by default on his reels since 25 to 30 Dec, fitted to the mood, none where he says none, never generated). Client ads follow the brief. The end card can have music when the reel has music. The logo and stradvert.org arrive on an end card only, and stradvert.org is the only link on screen (rule 2).
- CLAUDE.md (9 Dec) says no end card on organic street interview reels. His 28 Dec word puts a CTA on every new reel, with the exceptions in ad-hooks-playbook section 8. Newer word used here. The 28 Dec CTA rule is not yet in CLAUDE.md: the main session should add it there, dated, so the two stop disagreeing.
- His fixed street interview look (`street-interview-edit`) does not change for the CTA: build the end card inside that look.

Ryan has asked for this many times. A video with a cut-off sentence does not get sent, and never gets queued.

## The rule

1. Every voice clip starts at the start of a sentence and ends at the end of one. Whole thoughts, not just whole words.
2. "What part of England are" is a fail, even though no word is clipped. So is "I understand how".
3. If a sentence is too long, choose a different sentence. Never trim the middle or the end off.
4. A dangling extra is a fail too: "you know," or "and then" left hanging at the end.
5. If the next person answers, keep enough of the answer to finish it.
6. Change framing as often as you like, but never touch the sound inside a sentence.
7. The caption must match what is actually said in that moment.
8. The only exceptions: outtakes where the speaker stops, or where Ryan asks for the cut.

## The three checks, all of them, every time

1. **Sentence check on the raw** (the one that was missing):
   `python3 .claude/skills/clean-cuts/sentence_check.py raw.mp4:START:END ...`
   It prints what is said BEFORE, INSIDE and AFTER each cut. Read all three together. If BEFORE holds the start of the sentence, or AFTER holds the end of it, move the cut.
2. **Word check:** `python3 tools/reels/word_edges.py raw.mp4:START:END ...` (or `from word_edges import ok` with `tools/reels` on the path). 'CUT' in a result means move that edge; the exit code is 1 if any edge is flagged. Place the cut in a real quiet gap. A flag means look at the waveform. This check alone is not enough: it passes half sentences, and it misses quiet last words.
3. **Listen back to the finished file:** `python3 .claude/skills/clean-cuts/sentence_check.py --final video.mp4`. Read it top to bottom as a stranger would. Every line must make sense on its own.

Word timings stretch across pauses, so a first word shown in BEFORE may really be inside the clip. The finished file settles it.

Changed one cut? Run all three again on that clip.

## Every reel ends on a call to action

Rotate the kinds in ad-hooks-playbook section 8 (the CTA rules and the cringe list live there) and write the line to suit the joke in that video. Text over fresh footage from the same shoot, music up when the reel has music, at least 3 seconds:

- **Ad reveal:** "This was for an ad. Didn't look like one." then "That's street interview adverts", with stradvert.org underneath the whole time. Only when the footage really was shot for an ad.
- **Follow:** a reason to follow ("Follow along until someone gets weird").
- **DM:** his approved line, "Run a brand? DM STREET for a free concept". The default DM type.
- **None:** where he said none (the country compilations, the Giga Chad reel).

No like goal: he called it "shit" (27 Dec) and rejected one with maths (28 Dec), and an unsaid number on screen breaks CLAUDE.md rule 3. Only if he asks for one, and then its number is said in the video.

Never end on an empty frame. Never cover a face. Log which kind was used in the job's notes in `video_out/` (git-ignored: the repo is public, so the ad inventory stays out of it).

## Making the ending land (Ryan rejected one for this)

- The ending finishes the video's own joke. "Turns out the mic only needs one arm" leads to "So does the follow button".
- Same outfit, same place, same story as the shot before it. Never cut to a different shoot.
- Read once and got. No sums, no explaining ("100 for every day I lasted" was rejected).
