---
name: clean-cuts
description: Never cut off a word or a sentence in any video of Ryan's. Use EVERY time you cut, trim, re-edit, render or queue any video with a voice in it (reels, street interviews, b-roll with voice, proof videos, YouTube, client ads), and before sending any video to Ryan. Also sets the closing call to action every reel must have.
---

# Clean cuts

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
2. **Word check:** `tools/reels/word_edges.py`. Place the cut in a real quiet gap. A flag means look at the waveform. This check alone is not enough: it passes half sentences, and it misses quiet last words.
3. **Listen back to the finished file:** `python3 .claude/skills/clean-cuts/sentence_check.py --final video.mp4`. Read it top to bottom as a stranger would. Every line must make sense on its own.

Word timings stretch across pauses, so a first word shown in BEFORE may really be inside the clip. The finished file settles it.

Changed one cut? Run all three again on that clip.

## Client street ads: the benchmark (Ryan, 31 December 2026)

He rejected a set of client edits as the worst yet. The cause: 16 to 19 tiny slices per video, some 0.3 seconds, spliced inside sentences, with a phone floating over faces. Build client ads this way instead:

1. **6 to 9 voice clips in 20 to 30 seconds.** Question, full answer, next. Change framing inside a long take, never the sound.
2. **Never use a line Ryan fed to the person** ("say, I need to give this a go or something like that"). Use the person's own take that follows it, and check the feed line is not in the clip.
3. **Nothing covers a face, ever.** App or product goes on the bottom half of a split screen, people on the top half. Titles and captions sit on the chest or lower.
4. **The app plays in real time with the reaction.** Find the offset between the camera and the screen recording once, then use it for every shot.
5. **The host says less.** If a line of the host's is not a question, the setup or the joke, cut the whole line.
6. **Say numbers in full.** Check the seconds before every price: "six thousand" was once clipped off "six thousand seven hundred and fifty" and the caption hid it.
7. **Copy the cutting, never the branding.** Each client gets their own look. One client's caption style, colours or end card never goes on another client's ad. Default captions: white Inter capitals, black outline, one yellow word per phrase. End card in the client's own colours and logo.
8. **Every reveal gets shown.** If someone reacts to a result on a screen, the viewer sees that result. No recording of it? Say so and ask for it. Never mock one up, and never pass off a different result as that one.
9. Compare a contact sheet with the last client edit he liked before sending.

## Every reel ends on a call to action

Rotate three kinds and write the line to suit the joke in that video. Text over fresh footage from the same shoot, music up, at least 3 seconds:

- **Ad reveal:** "This was for an ad. Didn't look like one." then "That's street interview adverts", with stradvert.org underneath the whole time. Only when the footage really was shot for an ad.
- **Like goal:** a number that belongs to the joke ("Like goal: 1,707. Get it there early").
- **Follow:** a reason to follow ("Follow along until someone gets weird").

Never end on an empty frame. Never cover a face. Log which kind was used in `content/ads/ad-inventory.md`.

## Making the ending land (Ryan rejected one for this)

- The ending finishes the video's own joke. "Turns out the mic only needs one arm" leads to "So does the follow button".
- Same outfit, same place, same story as the shot before it. Never cut to a different shoot.
- Read once and got. No sums, no explaining ("100 for every day I lasted" was rejected).
