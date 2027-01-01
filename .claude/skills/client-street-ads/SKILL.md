---
name: client-street-ads
description: The standard for every paid street interview ad Stradvert delivers to a client. Use EVERY time you plan, brief, cut, re-edit, check or deliver a client ad (street interviews, app demos, product reactions), and before any client file is shown to Ryan or put in a client folder. Covers story, pacing, showing and explaining the product, app sync, hooks, end cards, the shoot checklist and the independent sign-off gate. Use with clean-cuts.
---

# Client street ads

Written after a client rejected a full batch outright. Ten videos, all signed off by us. None of it was bad luck. Every fault was visible on a first watch.

## What went wrong, so it never does again

| The client saw | The real cause | The rule now |
|---|---|---|
| Sentences cut off | Checked words, not sentences | Run all three checks in `clean-cuts` |
| Random scenes | Clips and animations added to hide a gap | If a shot is not this moment of this story, it is out. Never patch a gap with filler |
| Jumps from one person to another | Different guests spliced into one story | One person, one story, in order |
| Bad pacing and narrative | Built from best lines, not from a story | Write the story in one sentence before cutting |
| Product not shown or explained | The explanation was cut as "host talking too much" | A stranger must know what it is within 6 seconds |
| Results cut in cold, or frozen stills | No live screen in sync | Live screen from choice to result, never a held still |
| Same guest in six videos | Chasing a number of files | One video per real story. Two great ads beat ten weak ones |
| No call to action | Never asked for it | Get the exact line and code before editing |

## 1. Before cutting

1. Ask the client for two or three ads they love. Study them frame by frame: first 3 seconds, cut rhythm, layout, captions, title, sound level, ending. Write the format down. That is the target, not our own taste.
2. Get the exact call to action, offer code, banned words and music rules in writing.
3. Read the whole raw transcript. List each guest's complete story: who, the stake, the choice, the result, the reaction.
4. Match each guest to THEIR OWN screen recording: same product choice, same timings, same result as the words say. If the host reads out one result and the recording shows another, it does not match. A general recording is not a match.
5. No matching recording means that guest is on hold. Say so and ask for the file. Never stand in another result and never mock one up.
6. Count honest stories and tell Ryan that number before editing. Do not stretch one guest into several videos.

## 2. The structure that works

1. **0 to 1.5 s: the payoff.** The guest's biggest real reaction, full frame, with a short title. Lift it from later in the same video.
2. **1.5 to 6 s: the stake and the product.** What this is and what could happen, in the host's own words.
3. **Choice to result, continuous.** People on top, live screen below, from picking to the reveal. What they say and what the screen does must match to the tenth of a second. Let the suspense breathe.
4. **Reaction.** Full frame, tighter shots of the same guest. Keep the real line, never just the host.
5. **Payoff line,** plus the one practical fact a buyer needs (what they can do with the result).
6. **End card, 3 to 4 s:** download, logo, offer, code, spoken as well as written.

Length 25 to 38 seconds.

## 3. Pacing

- New framing every 1 to 2.5 seconds, always the same people in the same moment. Change framing on a sentence start. Never touch the sound to do it.
- Cut waiting, stumbles and repeats at clean pauses. When time is removed, remove the same time from the people and the screen together.
- Tension is not dead air. Keep the beat before a reveal, and the beat of silence after it if the face is doing something.
- Nothing frozen for more than 0.7 seconds.
- Host talk gets the shortest version that still makes sense. Explaining the product is not waffle.

## 4. Look and sound

- The client's own fonts, colours, logo and end card style. Never another client's look.
- Captions 1 to 4 words, exactly what is said, one key word coloured, host and guest in different colours. Never over a face, a price or the product.
- Faces big enough to read on a phone, headroom above, nobody cropped. Skip any moment where a passer-by blocks the shot.
- Hide the phone's clock, battery and notifications.
- Voices clear over the street, even in level, no robotic cleaning. Match the loudness of the client's own ads.
- Light street sound under every join. Effects land on the action. Only music cleared for paid ads.

## 5. The gate: who checks is never who edited

Minimum three separate checkers who did not edit, each with one job, each starting from "this fails until proven otherwise":

1. **The client.** Watches against the client's own ads side by side. Would they run it? Would a stranger understand it in 6 seconds?
2. **Words and sound.** Transcribes the finished file, compares both sides of every join with the raw, looks at the waveform.
3. **Continuity and picture.** Steps through every cut and every quarter second: random shots, sync, frozen screens, faces, captions, notifications.

Run `python3 .claude/skills/client-street-ads/gate.py final.mp4 outdir` first. It makes the frame sheets, finds frozen and black stretches, measures loudness and writes the transcript. It finds evidence. It does not pass a video.

Then:

- One blocker fails the video. Fix it, and check the WHOLE file again, not just the changed part.
- Put the client's past comments in a list and answer each one against the new file.
- A fault we know about is told to Ryan in plain words before he opens the file. Never "minor, should be fine".
- A video that only passes because there was nothing better gets dropped.
- Nothing goes in a client folder or message until Ryan has seen it and said yes.

## 6. The shoot checklist (most of this is won or lost here)

Before leaving:
- Screen recording ON before the walk-up and left on. Notifications off, full battery, brightness up. Say the guest's name or number out loud at the start of each so files can be matched.
- Record the original file at full quality and send the original, never a copy through a chat app.
- Test sound: one mic on each person if possible. Watch ten seconds back.

With every guest, in this order:
1. Walk up, camera rolling, and ask.
2. Say what the product is in one breath.
3. Say the stake.
4. THEY choose, and they do the tapping. Hands off.
5. Stay quiet during the suspense. Camera tight on their face.
6. Wait three full seconds after the result before speaking.
7. Ask one short question: "What would you do with it?"
8. Say the call to action to camera with the exact code, twice.

Also: at least eight different guests per location, a mix of ages (all adults) and looks, different backgrounds. Get a wide and a tight of each. Redo a guest if someone walks across the result. File name per guest: NAME_camera, NAME_screen.

Never tell a guest what to say.
