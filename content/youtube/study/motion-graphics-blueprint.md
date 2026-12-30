# Motion graphics blueprint (from the View Mint breakdown)

Source: a 25 second, 16:9, 24 fps promo for "View Mint", posted on X by @vfxproxima as a breakdown with a 14 step skill list, the tool behind each step, and the NLE timeline. Ryan sent it on 21 Dec 2026 as the standard for every motion graphics piece from now on. Studied frame by frame at 12 fps and 24 fps, cut points measured by frame differencing, audio measured with librosa (tempo, onsets, loudness and brightness per second).

This is the house standard for motion graphics. It does not replace section 7 of the youtube-standard skill for street (format A) and inside (format B) episodes, which stay raw. Use this for: reels built around proof, ad promos for Stradvert, YouTube proof sequences (format C re-hooks), end cards, and any intro or outro.

## 1. The shape (25 seconds)

| Time | Share | What happens | Speed |
|---|---|---|---|
| 0.0 to 3.3 | 13% | Dark setup. One object with a light tracing its edge, small text word by word, a flat chart line. The problem, quietly. | Slow. Nearly black. |
| 3.3 | | Hard cut to the brightest frame of the video (mean luma jumps from 5 to 88 of 255). Lands on a beat with a hit. | One frame. |
| 3.3 to 14.0 | 43% | Acceleration. Shots of about 0.3 s. Flash bursts of 1 to 2 frames per shot. Payoff line, then proof: a line pulling away, counters stepping every 2 frames, a dashboard, a collage, a light trail. | Fastest. |
| 14.0 to 16.6 | 11% | Breather. A dark wall of thousands of faces and one line of text held about 2 s. | Slow again. |
| 16.6 to 18.0 | 6% | Fly-through of the wall, accelerating into a radial zoom blur. | Climax. |
| 18.0 to 22.0 | 16% | End card lines, word by word, 2 to 3 words a second. | Slow. |
| 22.0 | | One white flash frame (2 frames). | |
| 22.0 to 25.0 | 12% | Logo hold. | Still. |

The rule underneath: **slow, fast, slow, climax, slow**. Over a quarter of the runtime is the ending (end cards plus logo). The fast middle only feels fast because the start and end are slow.

## 2. The 14 moves (and Ryan's version of each)

| # | Move | Their instruction | Stradvert version |
|---|---|---|---|
| 01 | Logo flash | | Brand arrow flash, 2 frames |
| 02 | Rim lighting | Let the light trace the edge. | A light running around the edge of an "ad" card on black |
| 03 | Chart reveal | Draw the axes before the line. | Axes draw first, then a flat grey line: "trust in ads" |
| 04 | Close-up | Sweep light across the recessed marks. | Slow push on the bright street shot after the hard cut |
| 05 | Camera angle | Pull back to show the whole button. | Punch in on a face, then pull back to the full street |
| 06 | Flash cuts | Keep the button in one place. | One fixed frame in the centre, a new street face behind it every 2 frames |
| 07 | Growth curve | Let the orange line pull away. | The client's other ads (grey) against our street ad (yellow), figures from the screenshot |
| 08 | View count | Move in as the numbers climb. | Counter climbing with the camera pushing in |
| 09 | Dashboard | Follow the chart across the screen. | Score ring (the ROAS on the screenshot) and trend lines, camera pans |
| 10 | Counters | Hold the total in the centre. | A client total from the screenshot, counted, held dead centre |
| 11 | Light trails | Carry the glow along the curve. | Glow running along the line and the logo arrow |
| 12 | Photo wall | Fly between the pictures. | Wall of street faces from Ryan's raws, flown through |
| 13 | End cards | Slow down for the final lines. | Two lines, word by word |
| 14 | Logo hold | Leave the logo on screen. | Stradvert logo and stradvert.org (on screen, stradvert.org only by CLAUDE.md rule 2; /proof goes in the caption unless Ryan approves the path), held in near silence |

## 3. Pacing numbers

- 24 fps. Every cut sits on the frame grid and almost every cut lands on a beat.
- Music measured at 143.5 BPM (a beat every 0.42 s). House version: **144 BPM, which is exactly 10 frames a beat at 24 fps**, so every cut is a multiple of 10 frames.
- Fast section: most shots 6 to 8 frames. Flash bursts: 1 to 2 frames per image, 4 to 8 images per burst, 4 bursts in 25 s.
- Counters step every 2 frames (38M, 57M, 77M, 96M; 38K, 57K, 76K, 95K, 114K, 133K). Never a smooth roll: discrete steps read as "ticking".
- Text appears word by word at 2 to 3 words a second in the slow parts. Never a whole sentence at once.
- Holds: the setup line about 2.5 s, the breather line about 2 s, each end card line about 2 s, logo about 3 s.

## 4. Look

- Background near black, about #0b0c10. Most frames sit at a mean luma of 15 to 30 of 255. Brightness is a weapon: it is used once, on the hard cut.
- One accent colour. Theirs is orange (#ff5a1f). **Ours is the Stradvert yellow (#ffe600)**. A second colour only for money going up: glowing green (#2bff88).
- Grey (#6b7280) for "the old way" on every chart. The accent line is always "us".
- Type: small neutral sans (Inter) for sentences, about 3% of frame height, centred, off-white. Numbers are huge, heavy and glowing. Nothing in between: tiny words, giant numbers.
- Photos are treated: high contrast black and white threshold for collages and walls, full colour only for the hero shots.
- Glitch and smear only as transitions, 1 to 3 frames.
- Camera never sits still on graphics: slow push in, slow pan, or follow the line.

## 5. Sound design (measured)

| Moment | What you hear | Measured |
|---|---|---|
| 0.0 to 0.9 | One hit and whoosh on the first frame | Loudest onset in the first second, -5.8 dB |
| Setup | Quiet sub drone, almost nothing else | -14 to -16 dB, brightness centroid 488 Hz |
| Hard cut | Hit exactly on the cut | Onset 9.8 at 4.04 s |
| Fast section | Pulse on every beat, whoosh and glitch on flash cuts | -9 to -12 dB |
| Counters | High ticks, one per step | Centroid 2.4 to 2.6 kHz |
| Breather | Drop to sub, a breath | -16.5 to -17 dB, centroid 590 Hz |
| Before the end line | Sub only | -20.9 dB, 240 Hz |
| End line reveal | The biggest impact of the video | Strongest onset of the whole piece |
| White flash | A hit | |
| Logo hold | Near silence, a tail | -26 to -36 dB |

The rules: every cut has a sound, every counter step has a tick, the loudest moment is the final line not the opening, and the last three seconds are almost silent.

## 6. Build pipeline (what works in this cloud container)

1. Plan the edit on a 10 frame grid (144 BPM at 24 fps). Write the beat sheet before any code.
2. Render graphics and footage together in an HTML canvas page, frame by frame, driven by Node Playwright. Serve the page and the extracted footage frames from a local http server so the canvas is not tainted.
3. Footage: extract the frames needed with ffmpeg as JPEGs, load them per frame inside the page.
4. Sound: build the music bed and sound design in numpy at 48 kHz on the same grid (kick, hats, sub, ticks, whooshes, impacts, the SFX library in the scratchpad `sfx/` folder). Duck the bed under speech by about 8 dB.
5. Mux with ffmpeg (H.264, yuv420p, AAC 192k), then watch the whole file and check frames at every cut.

## 6b. What makes it look expensive (learned on the Stradvert piece, v1 against v2)

Ryan's verdict on v1 (flat 2D canvas, cards and text cut together): good, but it did not move like the reference. What fixed it in v2:

1. **One hero object, built in 3D, used as the anchor.** They use a button; ours is a reporter mic with a yellow Stradvert mic flag. It opens the video in the dark, holds still while street faces flash behind it, and returns as the constant. Lit like a product shot: almost no environment light, one warm rim light moving behind it so the light traces the edge.
2. **Everything lives in one 3D world.** Charts, dashboards, footage cards and ad cards are planes in space, tilted, with the camera flying over them. No flat layouts.
3. **The camera never stops.** Crane up from the mic to the chart, follow the head of the line as it climbs, whip pan between footage cards, pan across a tilted dashboard, fly through a wall of faces.
4. **Real motion blur.** Each frame is the average of 5 subframes (8 on whips and the fly-through). The smears and radial streaks in the reference come from this, not from a filter. Too few subframes shows as ghost copies.
5. **Match cuts.** The fly-through lands on a tile of Ryan's face, which cuts to the same framing of his live shot.
6. **Lens finish.** Bloom only on what should glow (counters, the light trail, lit cards), shallow depth of field on the hero shots, light grain, vignette, chromatic aberration as a pulse on counter steps and glitches only. Keep chromatic aberration subtle: strong settings look cheap.
7. **Text stays out of the 3D pass.** Captions, counters and labels are drawn as a sharp overlay, words revealing with a blur-in. Depth of field must never soften readable text.

Tools (cloud container, no GPU): Three.js in headless Chromium with SwiftShader, EffectComposer with RenderPass, BokehPass, UnrealBloomPass, OutputPass and a custom lens shader. About 1 second per subframe at 1080x1920; run two render processes in parallel.

## 7. Rails that still apply

- Every number on screen is screenshot-able and labelled the way the proof page labels it.
- Banned claim words, the client that is never named and each client's claims wording are in the account skills `stradvert-standing-facts` and `stradvert-proof-vault` (CLAUDE.md rule 9). Read them before any claim, name or number.
- No em dashes or en dashes in any on-screen text.
- One destination at the end: stradvert.org on screen (CLAUDE.md rule 2). /proof goes in the caption or description unless Ryan approves the path on screen.

## 8. Second style: the pictogram explainer (studied 21 Dec 2026)

Source: a 69 second, 720x1280, 30 fps reference Ryan sent ("The youngest sibling usually ends up making the most money"), all 2,071 frames reviewed. Use this style when a narrator explains WHY something works. Use sections 1 to 6 for proof reels and promos.

**Look**
- Monochrome only. Near-black background, faint dot grid, one soft radial light behind the subject. No accent colour.
- People are pawns: sphere head, bell body, grey gradient. The one that matters is pure white with bloom. Variations: tie, arms up, pointing arm.
- A dashed ground line under every figure group, tiny tracked uppercase labels under figures.
- Content sits in the upper 55% of the frame. The bottom stays empty for the app UI.

**Elements (each arrives with a 5 frame blur-in)**
- White rounded pill labels that resolve from a blurred bar. One per scene, it names the beat.
- A tiny tracked label above a bold ticking counter (money, age, percent).
- Outlined rounded boxes with typed text and a blinking cursor.
- Checklist cards: white header band, rows that light up, circle ticks.
- Outlined speech and thought bubbles.
- Money stacks that grow with the counter, a figure on top.
- Spotlight cones, marionette strings, a graph whose curve draws on with a glowing point.
- The last line as bold text blurring in at the top.

**Pacing**
- Scene change every 3 to 7 seconds: the whole scene dims and blurs out over about 5 frames, the next fades up over 8 to 10.
- Slow constant camera drift (about 3% zoom per scene).
- A new element every 0.5 to 1 second, each landing on the narrator's word for it.

**How Ryan uses it (the cruise template)**
1. 0 to 3.5 s: the proven hook in full colour, full frame, with the hook pill. Open on the strongest visual, not the first shot of the original.
2. The footage shrinks into a rounded card inside the pictogram world and keeps playing while the numbers build around it.
3. Live numbers from the post (views, average watch time, percent who did not skip).
4. Three reasons it held attention, as a ticking checklist.
5. Bridge: "it's the exact structure we film for brands".
6. One proof number from the vault, shown against the weaker creatives in the same account.
7. One instruction to the viewer, then stradvert.org (rule 2: a path such as /proof only on screen when Ryan approves it, otherwise in the caption).

Narration is about 150 words for 44 seconds. Crop footage cards above any burned-in captions.

**Rails specific to this style**
- An AI narrator contradicts the "zero AI in our ads" posts. Ryan's own voice is the default; an AI voice is a placeholder only. Never put "no AI" on screen in a video with an AI voice.
- Every stat on screen comes from live analytics pulled that day or the proof vault.

Engine: `tools/motion/pictogram/`.
