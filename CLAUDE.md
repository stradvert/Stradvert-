# Stradvert: notes for Claude

Stradvert is a street interview ad agency (stradvert.org). This repo holds the prospect outreach tool
(`prospect_tool/`, the `/prospect` command) and the video edit pipelines (`video/`).

**This repository is public.** Never commit raw footage, frames, transcripts, call recordings or call data,
client figures, private rules, credentials or anything personal. Code and public-facing copy only. The
`.gitignore` already blocks the usual working files under `video/`.

## Video edits: three saved styles

| Style | Skill | When to use |
| --- | --- | --- |
| Minimal portrait reel | `minimal-edit` | The default. Most edits. |
| Trailer, high production | `trailer-edit` | Only when asked for trailer, high production, intense or premium. |
| Street interview reel, his fixed look | `street-interview-edit` | Every street interview reel for his own feed. He said "Don't keep Changing it" (10 Dec 2026). |

Ryan (founder) said on 27 Nov 2026 that the portrait edits are the majority of his edits and the trailer
edit is for when he wants something more intense. Claude's reading of that: if no style is named, build minimal.
A street interview reel for his own feed is built in the `street-interview-edit` look, every time, and the look does not
change unless he asks for a change (10 Dec 2026, see the section on it below).

Templates, each with a README:

- `video/minimal_portrait_reel/` : data-driven template for the minimal style.
- `video/claude_founder_reel/` : the first minimal edit. Has the quote card and ranking card to copy.
- `video/day_in_the_life/` : story edit with no voiceover (day in the life), built on the minimal template.
- `video/square_trailer_edit/` : trailer style as a square inside a 1080x1920 canvas (daylight footage).
- `video/sales_call_montage/` : trailer style at 1920x1080 (dark call footage).
- `video/raw_review/` : tools for long raws (transcript with host and guest labels, b-roll finder, selects reel, clean-cut tools: loudness strip, word aligner, cut check) And `many_clips/` for a trip that arrives as dozens of files across Drive folders (fetch, transcripts, frame strips, a closer grid of one clip, an index).
- `video/counter_reel/` : counter edit (a run of no's with X tiles, then the yes), halfway between minimal and trailer.
- `video/brand_trip_reel/` : a client's street ad remade in the client's own colours and type, product highlight, honey drip "minutes later" and a trippy WebGL payoff (4:5).
- `video/square_interview_reel/` : interview answer as a square inside a portrait canvas, one body with three hooks, graphics in the left column (halfway style).
- `video/street_ad_reel/` : street interview ad for a brand (client or spec): organic first half, a short full-frame brand card late, brand bug, end card, plus face blur and sign clean-up tools.
- `video/held_shot_reel/` : short reels on one handheld shot held still and looped with no join: his line in the dark of the frame, real screenshot crops landing on the beat with a highlight on the key words, takeaways on frosted glass, and a montage cut where a bracket line changes with each shot. And `turn_reel.py`: one shot at half speed with lines that land on what he does in it (his back to the camera, the turn, the point), sent with no music for a sound he adds in the app, with `onsets.py` and `recmap.py` to read that sound's beat from a screen recording of his editor and `track.py` for a camera path from the far background. And `story_reel.py`: a reel told in lines over several shots (the opening shot comes back at the end, walk-pasts in black and white, a last line that runs into the first).
- `video/call_clips/` : short videos from a recording of him on calls: one cut in three hooks, as a square for LinkedIn and X and a vertical for Reels, from one spec (sound cut on word edges, his face followed, word captions, the other speaker as a line on glass, b-roll and graphics that hang off words), with checks for heads under the headline. And `G.result`: a real screenshot crop with two of its cells added up on glass, the total landing on the word he says it on.
- `.claude/skills/free-b-roll/` : free stock b-roll (Pixabay, Pexels, Unsplash) from a repo he saved on 11 Dec 2026 "for another
  time". Only when he asks for outside b-roll on a job: rule 4 still holds by default, and it was not used on the job in hand.
- `.claude/skills/gaze-correction/` : eye contact correction (makes a speaker look at the camera) from a repo he saved on 11 Dec 2026 "for another time". Only when he asks for it.
- `.claude/skills/rotoscope-matting/` : Robust Video Matting, the cut-out the trailer templates already use (`rvm.py`), saved as a skill
  when he sent the repo on 11 Dec 2026. People only.
- `.claude/skills/ai-sound-effects/` : AI sound effects from a clip or text (MMAudio), saved 11 Dec 2026. Only when he asks for AI sound
  by name: its weights are non-commercial only, so never on client work.
- `.claude/skills/ai-music/` : AI music (ACE-Step 1.5), saved 11 Dec 2026. Only when he asks for AI music by name on that job: his
  standing rule is a real licensed track he picked.
- `video/cinema_shot/` : 3D graphic inserts rendered in Blender (bpy, Cycles on the CPU), from a cinema skill pack
  he shared on 11 Dec 2026: a bar chart that rises with an honest count on top, his yellow as the one accent, a
  finishing pass (bloom, vignette, light grain). Skill: `cinema-shot`. For long form and trailer edits, never inside
  his fixed street interview look. About an hour for a 5 second shot at 1080p.
- `video/street_interview_reel/` : organic street interview for his own feed from one raw, vertical (since 10 Dec 2026 it is
  given his fixed look with `to_counter.py` and `video/counter_reel/comp.html`, see `street-interview-edit`): a walk-up hook with both people in frame, a run of no's that fill a row of boxes on a glass panel, the yes, and a pay-off held to the end (a clip hidden in big pixels, then shown in a card that follows the phone playing it in the shot). Sound cut on word edges, captions for both speakers, hooks as orders of the same pieces, no logo, link or music. Tools to read a long raw from the local file (keyframe sheets, transcript, ask index, clip sync) and to check the finished file (sheets, readback with a private word search). And the plain cut (`spec.plain.example.py`): captions and nothing else, every piece one take in sync, with `wtb.py` to read many short windows with several speech models. And the short cut (`spec.short.example.py`): the plain cut at half the length, one short beat for each step, with `cutpairs.py` for the frames either side of every cut. Built 9 Dec 2026, first reel delivered the same day, its plain second version an hour and a quarter after his notes and the short third version 25 minutes after his next: see its README and the section on it below.
- `video/long_form_assembly/` : draft of a long form vlog from one long raw: the script order, sound pieces cut on word edges, vertical footage cropped to fill 16:9 on the faces, captions, voiceover lines as narration subtitles, counter and tile wall, plus tools to compare two exports and settle lip sync. And `trip/` for a long form cut from a trip in many clips (one timeline, a clean look, a counter for each run of asks). Also the meme layer (`meme.py`): old-software window counter, download pop-ups, big type for his lines, funny music, laughter scan. And `tension.py`: tension, impact and suspense cues with no tune (draft 5). And `library.py` with `audition.py`: free-licence music picked from a catalogue, and audition clips for him to choose from. And `promo_reel.py`: a vertical trailer of the finished long form that sends people to the full video (a minute, or thirty seconds fast, with walk-up hooks). And `trip/vlog_cut.py`: the vlog cut for a long form (a trailer open cut on the beat, his own voice from the raw over b-roll, place titles, plain subtitles). And `trip/cinematic.py` with `first_minute.py` and `aud.sh`: the cinematic pass (one grade, big narrator type, quiet titles), a cold open built after timing the last video's first minute, and the same cut on three scores for him to pick by ear. And `trip/retention_read.py` with `trip/check_join.py`: the platform's retention curve read against the cut list, and the check that a joined picture is its cut list. And `trip/moves.py`: graphics that move in place of an asset he does not have (messages, a row of ads, the steps of a task), a muted player and a phone feed for his own finished ads. And `trip/vo_match.py`: a first draft of which take of his recording is which line. And `trip/prefinal.py`, `srcmap.py`, `lvl_check.py` and `fsheet.py`: the final with his voice (clean pieces rendered ahead of the recording, which seconds of each clip the cut uses, voice against music, the finished picture as sheets). And `trip/stab.py` with `steady.py`, `repick.py`, `stab_check.py` and `add_clip.py`: steady b-roll (a shot held still or made one even move), calm stretches found by measure, and a clip added to a finished timeline. And `trip/wu.py` with `crops.py`: every walk-up in the raws found on frame strips, for a montage. And `trip/reel/`: a vertical promo reel for a trip long form in two cuts to test (an offer held back with a tone, big pixels and stars, a scan of every shot for a web address on a sign, checks on the finished file), and a story cut built around the best line of the video (`reel_spec.story.example.py`, with `cuts.py` for the frames either side of every cut inside a line). And `trip/mix_diff.py` with `type_times.py`: after a small change to a final, the new mix against the last one piece by piece, and how long the last word of each phrase of big type stays up. And `trip/window.py`: a hand-set window on a vertical clip placed from measurements (a ruler of source rows, face boxes) and seen with every overlay before a render. And `trip/public_read.py`: after an upload, the public view counts of the channel's last uploads logged to a file, and the published description printed.

Skills brought over from his YouTube session on 30 Dec 2026 (he asked for every hook and marketing lesson to live here,
because this session edits the ads that make the money): `ad-hooks-playbook` (read before any hook, cut or review of an
ad or reel), `clean-cuts`, `viewer-first-video`, `x-hooks`, `youtube-standard`, `painted-explainer-reels`, `paper-collage-ads`,
with their tools in `tools/` and `ads/engine/`, and the channel studies in `content/youtube/study/`. Where one disagrees with
this file, this file wins unless the skill records a newer dated word from him; each skill lists its clashes at the top.

## Video rules (every edit)

1. No em dashes or en dashes in any on-screen text or caption. Hyphens only inside compound words.
2. The only link on screen is stradvert.org.
3. Graphics show only what is said in the video. Any number on screen must be spoken in the video. No new claims.
4. B-roll: only footage of Ryan, his shoots or his clients' ads. No stock footage, no AI-generated footage.
   Use it only where it shows what is being said, muted, colour matched, and never the same clip twice
   (the end card wall counts). Report which Drive file every shot came from.
5. A recreated screen or search result is labelled "recreated from the call". Never a real company's logo or
   interface. Another speaker gets a role label, never a name.
6. If the source file has captions burned in, ask for the clean file before starting.
7. For a raw, suggest the cut first unless told to go ahead.
8. Audience is founders and marketers who buy ads. Not creators.
9. The private word list, client figures and claims rules are not in this repo because it is public. Before any
   claim, client name, number or link goes on screen, use the brief pasted in the session and Ryan's account
   skills (`stradvert-standing-facts`, `stradvert-proof-vault`). If neither is available, ask him for the hard rules.
10. Never cut mid-sentence or mid-word. His words (15 Dec 2026): "don't ever cut off mid-sentence or mid-word, and you
    always do that, and you need to stop doing it". Every piece starts on the first word of a sentence and ends after the
    last word of one, each edge in a measured dip (`trace.py`, 20 ms steps), never on a word time from a transcript alone.
    Never take the middle out of a sentence to make it shorter: drop whole sentences, or use a shorter take. A clean restart
    after a false start counts as the start of the sentence. Read every new edge back with two speech models before the render.

Outtake reels for his page (15 Dec 2026): funny moments only. Him coaching someone (feeding a line, "you seem a bit too
happy, let's do it again") is fluff and stays out, and so does any section he already took out of another cut from the same
shoot (the Turkish coffee section). When he says the clips of someone should be short, the clip is one or two whole
sentences, not a sentence trimmed at both ends.

How rule 3 works when there is no voiceover (day in the life, 27 Nov 2026): pills may tell the story Ryan gave in
his brief, in plain facts from the footage or the brief. Still no performance claims and no client names. If his
brief and what he says on camera disagree, the edit says what the footage shows, and the reply tells him.

Directed takes (his rule, 9 Dec 2026: it replaces the note that stood here). Some takes in his shoots are directed or
scripted. That is a normal part of his productions, and how a video is made is his decision, not Claude's. A directed,
scripted or acted take is used like any other footage: where the cut needs it, as the moment it shows, with no label and
no question to him first. Never cut one, hold a draft back or build a version without one because it was directed, and
never open a reply with it. The old note here said the opposite. Claude followed it on one job, told him a take would stay
out, and he answered in the strongest terms: do not disobey, and never do this again.

- What stays out of the cut is the set-up: him arranging the take or giving someone their line.
- This overrules every older note below that keeps a coached, fed or acted take out, puts a label or a name on it, or
  takes it out of a count. Those notes record what was done on those jobs. They are not the rule now.
- Claude's reading of the scope: this is about what happens between people on camera. Figures, client results, product
  claims and prices are untouched: they still come from the proof file or his own screenshot. Nothing on screen or in a
  caption argues about how a take was made: it simply plays.

A scripted ad is not recut as an organic interview (1 Jan 2027). Claude cut the bench take of a scripted client ad into a new reel
for his feed ("asking strangers how much money they make", a pill with the salary). His words: "it's scripted street ad first one is
just a worse copy of the ad and it's not true cuz he's playing character in it". Both trials were cancelled before they posted.
Claude's readings, to repeat:

- The directed takes rule is about using a take inside its own production. It does not make an actor's lines a stranger's facts. A new
  reel for his feed never presents a character's scripted salary, job or opinion as a real person's answer, in a pill or a caption.
- A second cut of a finished ad's own takes is a weaker copy of the ad. The ad itself, or the story of how it was made, is the post.
- Before cutting a reel from a raw, check whether the take is a genuine ask or a scripted one, and build organic reels from genuine asks only.

Counter edits (Ryan's idea, 27 Nov 2026: "a bunch of no's and a counter til we get someone who does"): count only
asks with an answer on camera, keep them in the real order, and the number on screen matches the asks shown. Template
and the shape that worked: `video/counter_reel/`. On 27 Nov 2026 he asked for this one "somewhere halfway between"
the two saved styles, and for every cut to be clean.

Privacy pass before any screen goes in an edit: screen recordings and laptop shots can show a home address, recent
searches, an inbox or a prospect's name. Trim or blur them and say so in the reply. A prospect's brand stays off
screen unless it is on the proof page. Ryan said "dont show my address" about a Maps recording (27 Nov 2026):
that covers where he is staying too, so the start of a route and the name of the villa are blurred.

Music: on the first day in the life (27 Nov 2026) Ryan asked for the music to be taken out. That is one video so
far. Claude's reading: day in the life and vlog style edits go out with voice, natural sound and light effects,
and it is worth asking before adding a score to any edit. He did ask for "funny music" on the meme pass of the long form
(29 Nov 2026): that request covers that style of video.

Meme cutaways (28 Nov 2026): Ryan asked for a funny photo after a "dodgy downloads" punchline and sent a mix of memes.
Claude used the one with no real person in it (a cat with human hands). Claude's reading: a cutaway gag never uses a
real person's face or body as the punchline, because the edit then mocks or sexualises them on a brand account.

One exception so far to rule 4. On 27 Nov 2026 Ryan asked for a "I could fake this view" moment to swap the
background to somewhere that looks really bad, then put it back. No such footage exists, so Claude generated
the background locally with an open-licence image model and labelled it "Fake view" on screen. That was
Claude's call for that one gag. Do not use generated imagery anywhere else without asking him.

Clip inserts (28 Nov 2026): a guest described an old file-sharing spam recording and Ryan sent the clip and asked for it
to go in. YouTube blocks downloads from the cloud server, so he screen recorded it. It plays as audio in a retro player
window with a visualiser drawn from its sound, cut before the recording plugs a website (the only link is stradvert.org).
That is a second exception to rule 4, made at his request. Ask before using anyone else's media in another edit.

Interview clips (28 Nov 2026): Ryan sent a sit-down interview and asked for one edit with three hook variations to run
as trials, then said "I want this to be brand facing stuff, not to attract people who wanna do UGC". Claude's reading:
when an answer is advice to creators, cut it for buyers (what brands look at, what the platform rewards, a client result)
and leave out the lines that coach creators. A line about what a client paid stays out (prices). If a spoken result is
loose, the screen carries the checked wording from the proof vault and the reply says so.

Time jumps (28 Nov 2026): on a client ad he said a "30 minutes later" card on its own was not enough, it "needs to show me
getting number and looking for him, the approach". Show how the two moments connect, with fast-forward if needed.

Branding (28 Nov 2026): on the square interview reel he said "take off my logo and the yellow bar", it "still needs to
look like my video" and "dont have website or any brandy stuff til end". The logo and stradvert.org now arrive on an end
card only. Claude's reading: in a new style for his own feeds, ask before a logo, link or progress bar sits over the
running video.

No progress bar, ever (12 Dec 2026). On the travelling reel he said "the yellow bar at the top is shit never do this
again". He had already said "no yellow line" on the origin reel, and the next edit still carried one. No style has a
progress bar now, the minimal style and his street interview look included: the templates hide it (`display:none`).

The headline sits over the hook only (1 Jan 2027). On a street reel in his fixed look the white headline pill and its bracket
line had been held for 17 seconds. His words: "take off the text overlay because it's cutting people's heads off. Only have that in
the hook and then take it off", "save this as a skill and remember it across all of our chats". The pill and bracket line end with
the first exchange (about 3 to 5 seconds), and nothing is parked at the top of the frame after it. The closing CTA goes where no
head is (the lower third on a freeze of two people standing). Claude's reading: this covers every reel of his with a headline over
the running video. The rule is written into `street-interview-edit`, which already said the pill leaves when the hook ends: Claude
had not followed its own skill.

Copy the edit of what performed best (1 Jan 2027). His words: "look at best performing videos and copy that editing style maybe
the brand facing stuff that performs well". Claude read nine of his all-time top reels on frame sheets (street interviews, two
client street ads, two brand facing videos for his own service). They share one edit and none wears his fixed look: full frame
with original sound, one caption word at a time at chest height with a thick outline and no plate, a plain hook box for the first
3 to 5 seconds, cold open on a real moment, punch-ins every 1 to 3 seconds, the thing talked about shown as an inset, nothing else
on the picture. It is built as `look: "top"` in `video/counter_reel/comp.html` and written up in `street-interview-edit`. One
reel was sent in that look beside the fixed look. Claude's reading: his 10 Dec word ("Don't keep Changing it") still stands until
he says which look wins, so the default does not flip on a sample. Rank his reels from lists already saved in the session before
spending a research credit, and look at the files: a caption or a view count says nothing about the edit.

His style is the viral look (2 Jan 2027). Asked to "go back to my og style but make it better and more cinematic", Claude built the
plate caption look with a film finish. His words: "No, I meant my old style as in the one with the viral videos. I didn't mean this
style here, but that was cool. But no." So `look: "top"` is the default for his street interview reels, his 10 Dec word now protects
that look, and the plate look is built only when he names it. "More cinematic" is a layer on top (`cine: true`: film grade and grain,
eased push-ins, a blur push on jump cuts, a blur dissolve with a light leak on time jumps), written up in `street-interview-edit`.
The same day: "That video didn't have the photo reveal". On an eye photo reel the photo is the pay-off and must be on screen.

A b-roll meme of him at his laptop (2 Jan 2027): the shot is the Istanbul balcony one. His words: "the hotel one is shit stop using
it". A build from stills of him holding a laptop with the audio's words set on its screen got "No that's cringe" before it was sent.
Claude's reading: a meme is one good shot of his, the sound and one line of text. No graphics added to make it clever. When the shot
he names is locked in Drive, say so at once and ask for the clip in chat before building on another shot.

No blurs on his own feed unless he asks (12 Dec 2026). On the same reel he said "nothing needs blurring i dont care" about a
seat screen with a wifi code, a flyer on a table and a laptop screen. Claude's reading: screens, flyers, signs and the like
stay as filmed on his own feed. His own words about his address still stand, and client work keeps its own notes.

Widescreen b-roll in a portrait reel goes in a square (12 Dec 2026): "put the brolls in a square inside portrait because
theyre filmed widescreen so the frame isnt great". The 1080 square sits at y 480 to 1560 on #07080A (his square template),
the pill above it at 296, captions over its bottom edge at about 1410. Claude's reading: once one b-roll is in the square,
every shot after the hook is, vertical ones cropped to the square too, so the frame does not jump between sizes. The hook
keeps the full frame. Probe each source first: a phone clip with a rotation tag is vertical even when its size reads 1920x1080.

The best shot, not the first one (12 Dec 2026). On the same reel: "you're not using the best shots possible", the b-roll "needs
to be better and tidied up", "make sure laptop is in show" in the shots of him editing on the plane, and "the show with the food
looks shit". Claude's readings, to repeat:

- Frame every shot on what its line is about. The plane shots had been cropped on his head, and the laptop sat outside the
  square. A graphic laid over the thing he wants seen comes off: the edit timeline card sat on the laptop and was dropped.
- Sheet every clip in the folder at one frame a second before picking, and pick the moment, not the clip: the lit second of
  the meal, the hand on the forehead for "a harder job", the champagne for "decent money".
- One clip once. v2 had used one plane clip three times and one sunset clip twice. Footage of him talking to the camera is
  not b-roll: it reads as a muted talking head.
- When a line says "nothing" and he asks for an animation that shows it, a big zero on frosted glass with a flat line is the
  picture, and the reply says the zero stands for the word he says. Frost the glass heavily: a light blur left shapes behind
  a zero that read as hidden digits.

Library music missed again on the same reel (12 Dec 2026). He asked for previews of sounds, then for "violins or something intense
and dramatic". Five lofi tracks went first, then five library string tracks with each big entry on the turn of his story, one of
them the track he had approved on a long form trailer. His answer: "music is shit on these it doesnt add tension or mystique it
sounds like action movie on them all", and he took the reel with no music to add his own. Claude's readings, to repeat:

- What he wants under a voiceover reel is tension and mystique, not action. Orchestral library tracks tagged intense or epic read
  as an action film to him, even one he liked under a long form trailer.
- After two rounds of library previews miss on one reel, stop offering library music for it. Send the files with voice and
  natural sound only, and let him lay in his own sound.

## Street interview ads (client or spec)

Ryan's flow, in his words (28 Nov 2026). The hook is "a walk-up hook or a reaction hook, someone reacting to something, or
like some sort of curiosity hook", or him talking to camera. Then a question, and "the question's usually a pain point".
Then "a compilation of different people saying the same thing, different pain points, different customers' words", then
"a follow-up, we dig into that". The brand comes "in the very late end of the video" as "the solution to their pain
point". The ads on stradvert.org are the reference for the flow.

Before building one he asked for "examples in text, like of the different hooks, saying this is how it's going to go.
Just before I okay it", and to "keep asking me questions". So: send the hook options and the beat by beat flow in text
with a recommendation, and wait for his OK before any build.

Claude's additions: every hook option has to exist in the footage, word for word. Check the product's own page or store
listing before a line about the product goes in, and tell him which spoken lines do not match it (a wrong number, a
bigger claim than the listing makes). Use the take where it is said right.

First build (28 Nov 2026, a spec ad for an app, template `video/street_ad_reel/`). His notes on the plan: "keep the reveal
super short really brand facing"; for the product shot "go and find a screenshot or recording yourself" or "animations
can symbolise it"; "maybe blur the nos"; "its a spec piece". What that meant in the edit: the brand card ran under three
seconds; the icon and one screenshot came from the brand's public App Store listing (a third exception to rule 4, at his
request, and only the advertised brand's own art inside its own ad); the person who only said no had his face blurred;
the end card reads "Spec ad by Stradvert" with stradvert.org. On the second cut he had the one directed line taken
out ("take away the clip who says he uses it cuz its blurry"), so the finished ad carries no directed take.

Claude's calls on that build, to repeat unless he says otherwise: another brand's shop sign behind an interview is
painted out, a shop that is part of the joke stays, and numbers on the product screen that nobody says are hidden. If
two transcription passes disagree on a word, test it several ways, caption the majority and tell him.

His notes on a client batch of street ads (11 Dec 2026), to repeat:

- A stranger's crude joke is kept with a bleep, not cut: "how about beep it instead because its funny dont kill good
  moments". Caption the word as stars, put a tone over the word only, at the level of the speech around it, and tell him
  what the line probably meant if it is ambiguous.
- Headroom: "there's a lot of headroom unneeded", "it looks shit with all space at top". On a wide street shot where the
  pair stand far off, set the window so the heads sit about a fifth of the way down and the feet stay in. Zoom in up to
  about 1.6 on a 1080 wide source (any more goes soft) and move the window down, not only in. Read every shot of every
  cut for this on the finished sheet, not only the hook, and fix every file that reuses the shot.
  Claude's reading: the note covers the other concept's files too. A handheld take drifts, so one window for the whole
  take left heads at 35 to 45% in one ad: measure the heads in each stretch of the source and give each shot its own
  window. On a walk-up where the heads only rise in the last second, hold the window low and make the move late.
  Check a file's name against the queue's done list before queuing it: a name reused from earlier in the day was skipped.
- Blur boxes are keyed in fractions of the output frame, so a reframe moves them. Carry each key through the source frame
  into the new window, or track the sign again by template. A box left where it was landed on a stranger's face.
- The watermark on client previews moves: "the watermarks static and I feel like it could move more so it's harder to
  steal". Two marks drift over the whole frame on slow paths that never repeat (`video/street_ad_reel/watermark.py`), so
  no corner is clean to crop to and no one spot can be blurred. Run it on the clean master. The client set goes out named
  by concept and number (`<Brand>_C2_01_<name>.mp4`), the pick sent last. In a shell loop that reads a list, give ffmpeg
  `-nostdin`: it read the list as key presses and skipped half the files.

The client's own notes on that batch (12 Dec 2026), passed on by him with "make changes now and fix it all": show the product
used the way the brand says it is used, and never call it something it is not (a balm described as a foam). Claude's readings:

- Every line and shot that shows use is checked against the brand's method in every file of the set, the unchanged ones too.
  A host line that adds a step the brand does not have comes out (split the line at a silence and keep both halves), and so
  does a host line that names the wrong kind of product. A stranger's wrong guess stays when the host corrects it straight after.
- The demonstration inset is the take that shows the method best. Where no take shows a step the brand lists, say so and offer
  a short pickup, not a reshoot. Comparisons and reactions the client asks for are built from takes already shot first.
- A card placed on a word of a line that came out is moved with it: one flashed for under a second. `until=(piece, None)` runs
  to the end of that piece, so step cards on one piece overlapped and an earlier step showed again. Read every graphic's times
  in the plan before a render.
- A render log stays empty until the render ends (its output is buffered), and a long piece takes about seven minutes. An empty
  log is not a hang: Claude stopped one by mistake that day.

The client's last requests on that batch (18 Dec 2026), passed on with "action it all and give them the final 20 videos all in
one place": every video 20 to 30 seconds, fewer openings on a rejection, CTA clips as separate files, all 20 in one Drive folder,
and seven more videos from another editor on a Frame.io link. Claude's readings, to repeat (`recut.py`, `recut_joins.py`):

- Shorter versions of approved ads are made by dropping whole pieces, never by trimming one. A graphic whose `until` names a
  dropped piece falls back to its own piece without a word (a panel flashed for a second): scan every spec for it.
- A no after a hook starts on the answer. An old piece began inside the question ("...to have a shave?"): start it in the dip
  before the reply, and caption the host's echo if it is heard.
- Another editor's finished files are shortened by whole spoken blocks, each sound edge in a dip and each picture edge on his
  own shot change. His watermark and inserts stay: say that clean finals need his clean exports.
- A line the brand took off its product (an ingredient) comes out of the other editor's files too.
- No spoken CTA exists unless one was filmed. Graphic end cards as separate clips fill the gap, the reply says so, and the
  lines to record go to him. A card names a platform in words, never its logo.
- The Drive connector carried the index and the small CTA clips (under 2 MB each). The videos went in chat for him to drop in.

Then, the same night: "it's going organic so has to be individual videos essentially not like hook variations", "they paid for 20 but maybe
deliver 23 but they still gotta be watermarked and save in a lower quality so they don't post them like only720p". To repeat (`wm720.py`):

- A set a client posts organically is one video for each file. Two hooks on one body are split into two videos with their own middle
  and end (the run of no's then the yes in one, the straight yes with another shave shot and another closing line in the other). Say
  plainly where a person or a line still appears in more than one video, and give a posting order that keeps those apart.
- Until sign off the client gets previews only: 720 x 1280, low bitrate, the two moving marks. Clean 1080p masters stay in `video_out/`.
  Never send a clean file in chat before asking whether the set is signed off: clean cards had gone out an hour earlier.
- A 720p preview of a 30 second ad is about 4 to 6 MB, which the Drive connector carries by file reference. All 23 went into one folder
  that way. The folder stays private until he says to share it.
- "Take off watermarks" on a signed off set (22 Dec 2026): the clean finals are the 1080p masters under the preview names, in a new private
  folder, the previews left alone. Files recut from another editor's marked exports cannot be made clean here: say which, and ask for his
  clean exports. The Drive connector refuses a file that is a hard link: make a plain copy first. Videos over its limit go in chat.
- One render at a time means nothing heavy beside it either: a speech model next to an encode got the encode killed.

His notes on a direct response app ad (15 Dec 2026), to repeat on the next one (tools: `brand_comp.py`, `phone_mock.py`):

- About 45 seconds, fast. The question is asked once; every no after it starts on the answer.
- A client's ad can wear the client's look "so it looks like" the brand "made the video": their colour, type and characters,
  captions with no plate (bold caps, a thick outline). His own feed keeps his fixed look.
- The process is the proof: the photo being taken, the prompt going in and the app's screens, then the result with its own
  sound. Screens go in a phone on the brand colour, pushed in until the text reads at phone size.
- One hook with no text over the opening at all, for the test against the hooks with a pill.
- A line he feeds the stranger is never captioned as hers. Read the mouths; use her own words when she asks it herself.
- Her reaction plays as a split screen while the video plays: her live on the top half, the video under her, lined up by eye
  on her words (say so in the reply). The hook set he asked for: talk to camera, her reaction, her objection with no text,
  something funny, plus a longer cut with the extra moments (small talk from the wait is where the jokes are).

The same client sent a new brand page (17 Dec 2026, "just brand is off", "this is our new brand"). His notes while it was redone:

- "It looks exactly same", "copy exactly what he sent": a restyle has to be the brand page's own examples, not the old look in new
  colours. Their palette, type, flat surfaces, logo file and character art as supplied, their card and end card layouts. Send him a
  before and after from the real files, side by side, before rendering five.
- The opening title stays plain: one line on the same card as the captions, one yellow word, no logo, no labels, no place name,
  no sub line. The slide-style title card "looks way too like an ad. It doesn't look organic at all... Make it more minimalist".
  The brand's look belongs in the captions, the product screens and the end card, not over the street.
- The logo on "It's called" goes in as a speech bubble right above the stranger's head, with no box behind it ("in speech bubble
  tighter at her than have it in a black box"). That brand's logo file is already a bubble, so it was used bare, tail on her hair.
- "Give drive link when finished": the folder link, with the files sent in chat for him to drop in, because the connector cannot
  carry a video. Check the folder's link sharing first and say what it is.

His note on the first ad of a client set shot by a hired host (30 Dec 2026): "you've left a lot of awkward moments where the host
is being very awkward and not like having high energy. Surely there's better takes." To repeat on every client ad:

- The strangers carry the ad. The host is heard only for the opening question (when his delivery is bright, otherwise the hook
  pill carries it) and the line that names the app. Repeated questions, "yeah", "okay", praise of the answer, stumbles and echoes come out.
- No dead air: no shot of two people standing in silence, no thinking pause. A wordless stretch under the phone is the phone alone.
- When one take is thin, a compilation of two or three strangers answering the same question, each asked it on camera.
- Minutes later, on the same ad: "We need way more context. And in the middle, it just sort of goes out of nowhere." Cutting the host
  is not the fix on its own. The ad is a story a stranger follows: the pain point question, several people answering it, a follow-up
  in their own words that bridges to the app (asked about cash back, they say no), then the app. 21 seconds of clips was not an ad.
  The Marblism app ads (about 45 s, the process as the proof) are the bar he named.
- A brief or pickup list for a hired host (31 Dec 2026) is one complete shot list, rules first: walk-up hooks on every person, "at
  least 4 walk ups a project usually" (at least 4 clean walk-ups for each concept: both faces in frame from the first second, the
  question first, no filler), high energy, the app lines word for word with the brand said clearly, the phone in the stranger's hand
  and a real reaction, banned words, adults only, releases, screen recordings and delivery. Four separate emails had to be pulled
  into one before it was clear.
- Every brief for a hired host names the mic and the energy (31 Dec 2026). The first shoot of that set was on camera sound with a flat host and flat strangers, and he saw it on a reel of the best moments: "his energy is low and the people's energy is low", "he's just done direct audio". A lav on the host and one on the stranger, a ten second sound check played back before the first walk-up, a loud and quick host, lively people picked, a flat take thanked and dropped. Camera sound can be saved in part with a voice cleanup: send him a before and after first.
- Plan every client shoot and pickup for more ads than the client paid for, at the same quality (31 Dec 2026): "It's better to have
  15 for them to choose from rather than 13, which is the amount that they're paid for", as he did with the 23 for 20 on the shaving
  brand. A pickup list is sized to the paid count plus a margin of about 15%, never to the paid count, and never padded with weak ads.
- Pace on the street (his word, 31 Dec 2026): "we can probably speak to about 10 people per hour". Never tell a host a shoot will
  take hours longer than that. For the reshoot of that two-brand set he chose 10 people per brand, a walk-up on each.
- When usage runs out mid-build, say so to him at once. Two hours passed with the agents refused before he heard.

## Long form (a vlog from a trip raw)

His brief for the first one (28 Nov 2026, a two hour raw of a filming trip): "Don't go straight into anything", "think
of the idea", "how to title it, with hooks, the structure", "ask questions and the rest". So the order is a plan in
text, then a script, with questions each round, and no build until he says so. His answers on that job: the audience is
"brand", "maybe top of funnel"; "ill do voiceover"; "11 to 12" minutes "is good"; and for a brand he no longer wants to
be linked with, "footage can be there just not the name" (never heard, shown or written, its lines run silent).

On totals he said "im not 100% sure on most numbers" and "surely you can count". So every number in a script is
counted from the footage with its timecodes listed, and a number the footage cannot show (videos delivered) is not said.
A result that belongs to an earlier shoot is told as the reason for the trip, never as what the trip produced.

When the new export was on its way he said to check Drive, "make it available for yourself if you can" and "start from
there". Claude's reading: share that one file by link, download it, and build the first cut (template
`video/long_form_assembly/`). The reply says the file is now shared by link.

A draft has to look like the video. The first cut went out as a storyboard: the footage in a bordered panel with a
column of guide text beside it. He said (29 Nov 2026) "visually, this looks really shit", "The borders with the
portraits don't really look good at all" and "I can't picture the video. I can't imagine it". The second draft was the
same cut full frame and he could judge it. So: never send a guide layout. Vertical footage in a wide video is cropped
to fill the screen on the faces, never set in a panel with bars or a blurred copy at the sides. Captions in his style
go on from the first draft, a voiceover line that is not recorded yet shows as a subtitle with a small chip, and the
graphics the idea needs (a counter, a wall of tiles) are in. The weakest looking footage comes out of the draft.

On that draft he also said "don't worry about blurring people's face. It doesn't really matter too much". Claude's
reading: on his own channel faces stay as they are unless he asks, and the blur on the spec ad was that job's note.
He offered to film "a sit down video" and to "do a voiceover whenever it's needed". When the footage is all vertical,
propose the sit-down early: shot wide, it is the spine of a long video, and it replaces most of the voiceover. Send
him how to film it and the lines.

What that job taught, to repeat: check which stretches were shot wide before asking for a widescreen export (vertical
footage comes back with black bars); compare two exports of one timeline before trusting either, and settle sync on
the lips; a time said on camera can be body clock time; anything not in the proof file goes in only with the post
itself on screen; transcribe the finished file and search it for what must not be heard, including under the
voiceover placeholders.

### The meme pass on a long form (draft 3, 29 Nov 2026)

His notes on the full-frame draft, which he called "very good": "some brolls are shit so just use the internet to get better
brolls use my brolls if theyre good", "match the quality so they dont look like they stand out", "even some of the brolls are
good you just took a bad section"; "im doing the hook to the camera and a girl walks behind me", "include that" interaction
"instead of cutting away and going back to her"; when a guest quotes a famous clip, "use clip in there"; use the internet to get the client's old
assets, "nostaliga things.. people will cliick this becayse they know it", "maybe even copying the branding toally.. make it
more of a meme style edit with funny music"; "editing can be a bit more advanced with some
subtle transtions"; on the royalties question "my face go black and white and maybe a cricket sound"; "save edit this last
one as reference in case u mess up next"; the counter "needs to be better too its kinda hidden in the corner"; "try look for
parts with laughing to get more key moments", "retention is key"; and for his lines "some typography going over the broll to
make it super cinematic".

What that became (template `video/long_form_assembly/meme.py`, `retro.py`, `snd_meme.py`): the previous draft kept untouched
as the reference; the counter as a big window in the client's old look, each result popping as a stamp and flying into it;
each real answer shown as a file finishing in a small Downloads window; his lines as big type, key words in a serif italic;
a slow push on narrated pictures, punch-ins on punchlines, a zoom blur into each chapter; music and effects synthesised in
code, cut dead before each yes; a laughter model run over the whole raw to find beats (`laughs.py`). A take that continues is
shown as one take.

Then on the hook he asked for "a voice over while a montage of people saying no being synbolised with an x", "or going black
and white", whatever is most 2000s in the client's old style, and gave the frame for the story: the campaign was organic, he changed
"every variable" (question, number of people, edit, location), the best video was the one filmed at home "because of the
question and the hook", shown at the end, and "this is a good segway cta" from organic to the paid results. Audience: "mianly
tof content but aimed at brand owners". Claude's reading: open on the old search window, a run of no's that each get an X and
drop to black and white under his line, one yes as a teaser, an open loop about the winner, and the winner's own video at
the end. A slot that waits for a file from him is labelled as waiting, never filled with something else.

Exceptions to rule 4 on that job, all at his request, and only these: (4) one outside b-roll clip where his own was dark, from
Wikimedia Commons under a free licence, graded and given grain to sit next to phone footage, with the credit line a CC BY
licence needs handed to him for the description; (5) the public domain clip a guest quotes, in a player window; (6) the
client's own old icon and a free-licence screenshot of its old window, with the old promo, a sales line and a third party
link painted out. A real aircraft or a real place that is not his trip stays out: it would pass as his. Coached answers stay
out even when the laughter scan ranks them high. If three transcription passes split on a phrase, caption the majority and
tell him which line.

His notes on that draft (29 Nov 2026), which he asked to be saved first ("Just incase you ruin the next draft save this draft as
it is still quite good"): the intro music "is cheesy it should be dramatic to build up then funny in the right moments and maybe
polyphonic ringtone can be the music like off Nokias"; after the teaser answer in the hook "it needs to pause and say coming up
like a retention thing"; "it frames it as if I fly to all of them in the video but this is just where I go to New York", "this is
a year after I tested them all", "frame it best way for retention but also value and conversion"; "give me all the voiceover
stuff to record in a copy and paste box and tell me the remaining assets you need"; and the windows "in the same corners looks a
little off", "a little basic how it's always in same corners". He sent the winning video as a file and a screenshot of its post.

What that became in draft 4 (`ring.py` and the later parts of `meme.py`): the score in two-operator FM voices through a phone-band
filter, with a build under the hook, one hit, a suspense hold, and the tune arriving with the title; a freeze with a COMING UP card
after the teaser; the story told as one trip that was one test of several, a year on; the winner hidden in the hook (pixelated in a
player window) and shown at the end as the posted video, beside strips cut from his own screenshot of the post; the counter opening
in the middle and docking in whichever top corner is clear of faces, and pop-ups cascading from the other side.

Claude's readings, to repeat: when a hook promises a reveal, no earlier line may give it away (an older line named the winner in
chapter two and came out). Say only what the footage is: one trip, with the other shoots named as context. A result goes on screen
as the post itself, and the numbers he says are the ones readable on his screenshot: a view count needs a screenshot that shows it.
A figure he gives "for another video" stays out. Voiceover lines go in the reply as one block he can copy, and as a file. Links to
Instagram or TikTok cannot be opened from the server: work from the file he uploads and say so.

His voiceover arrived the same day as a ten minute recording on Drive ("heres voiceover"): retakes, a false start inside a
line, and asides he waved off himself ("but I'm rambling"). Claude's reading: a voiceover recording is cut like a raw. Use the last
complete take of each line, trim his pauses, make each line's pictures as long as he takes to say it, and let the big type show
his own words as he says them (`vo_tools.py`). Lines that cannot stand come out and are listed for him, because putting them
back is his call: a view count he only thinks it reached, a claim about a client's product that could not be checked against
its listing, an aside that not every reaction is organic, and a remark about approaching a pretty girl.

His notes on draft 4 (29 Nov 2026): "the music is terrible the xylophone", "sounds are good but music makes it cheesy and feel like
it kills it", "recommending different royalty free music would make more sesnse or downloading"; under the run of no's "it suits it
there for sure", but the start "wasnt serious enough and it wasnt adding tension i needed this in the hook"; the voiceover "cuts
weird", "you can here the end of a sentence", "analyse as a double check"; "you keep captioning excuse you mate when its excuse me
mate"; the teaser answer in the hook "should beep and pause and should synbolise we will hear the asnwer later"; and he had given
"a bunch of finished" videos for the second client "to put in there where is it".

What that became in draft 5 (`tension.py`, the cutter in `vo_tools.py`): no tune anywhere. A tension build under the hook that stops
dead at the pause, one hit on the title, the hunt cue he liked under each run of no's, a suspense bed into the reveal, and voice,
natural sound and effects for the rest. The hook plays the question only, freezes on the stranger, bleeps, and a card reads "His
answer is coming up": the answer is first heard in its own chapter. Every voiceover line was cut again from an alignment of every
word of the recording, with each cut placed on the sound. Three of the second client's finished videos, already on his Drive, run
side by side and muted where he talks about that client's ads.

Claude's readings, to repeat:

- Music: the default on his long form is now no tune. Tension where the cut needs it, effects everywhere. A bell or ringtone melody
  is out unless he asks again. Offer real royalty free tracks by name with their credit lines so he or an editor can lay one in
  (the mixer takes a file as a cue: `file:<name>@<seconds>` in the music plan).
- What went wrong with the voiceover: the cuts trusted the transcript's word times, which were up to a second and a half out around
  retakes, and phrases he said in one breath were split into two lines. Now the words only say where to look, the cut sits in the
  silence either side, and a line he runs into the next stays one line with all its shots. Before a render: read the printed edge
  of every cut, read back a transcription of every line, and check the timecodes he flagged.
- A caption of his own stock line follows what he says, not the transcription: he opens with "Excuse me". When a transcript gives
  an odd phrase for a line he repeats all day, caption the sensible one and say so.
- When he says he sent something and it is not in the chat uploads, search his Drive by name before answering. Files already
  shared by link can be downloaded as they are. Do not change sharing on a file he has not asked about: that day Claude shared a
  new screenshot from his Drive root, wrongly taking it for part of this job, and told him; the tool refused a second file. New
  files in his Drive are not automatically for the job in hand.
- A finished client video shown as b-roll is muted and makes no claim: nothing on screen says how it performed.
- After the final went out he came back to the music (29 Nov 2026): "we need curious and dramatic royalty free music", "so far its
  been bad", "give me a buch of recommendations and ill download and upload in here for you to finish once decided". Claude asked to
  add a free music library's host to the environment so it could fetch tracks itself. He cancelled the prompt twice by accident
  ("I clicked cancels by accident", "I did it again do again") and allowed it the third time: a decline can be a slip, and when he
  says so, ask again. What worked (`library.py`, `audition.py`):
  - Pick from the library's own catalogue (title, feel, description, tempo, length), never from memory. Half of Claude's
    remembered descriptions were wrong (a set it recalled as trailer hits is a laid-back percussion suite).
  - Measure each track. Many are nearly all below 150 Hz and would vanish on a phone. Prefer tracks with real mid-range under a
    voice, and level a real track on what is above 170 Hz.
  - Claude cannot hear music and has now missed twice by description alone. So he chooses by ear, in context: three audition
    scores (a serious one, a build that lands on the title, a playful one), each as one short clip of the hook, a stretch of
    the no's and the reveal, with a label saying what is playing. Then lay in what he picks.
  - The picture does not change, so a new score is a new mix and a remux, not a render. Keep the approved mix as it is and
    write each audition under its own name.
  - Every track used needs its credit line in the description.
  - What he picked from the three (one line: "The reveal I like for b score c for the run of nos and for the score a for hook"):
    steady serious tension for the hook, sneaky pizzicato under the run of no's, a choir and percussion build for the reveal.
    So playful is welcome under the no's and nowhere else. A stretch he did not name keeps what played beside his pick.

When he approved draft 5 ("Video is great", 29 Nov 2026) he asked for a "caption and prompt for ChatGPT thumbnail and any photos to use
in there", whether a compilation of the funniest answers would make a better hook, and "email me the caption and I'll get it
uploaded asap". What that meant:

- "Run it" means a clean export first. Every draft carries a draft label, raw timecodes and waiting chips: render again with
  `FINAL=1` (every piece, the label is on every frame) and check a still for all three before sending.
- The caption for a long form is a title (plus two spares for YouTube's test), a description whose first lines are the hook and
  the proof page link, chapters taken from the cut list, and the credit lines for anything under a free licence (a CC BY credit
  carries its licence link). Nothing in it gives away a reveal the video holds back, and no figure goes in that is not said on screen.
- The thumbnail prompt comes with the files to attach: stills of him pulled from the raw (pick the sharp ones), and the graphic the
  video is built on, exported at size. The text on it is two or three words that make sense with no context and open a question
  the title does not answer. Claude's first try was a bare count ("3 OUT OF 19"): he said it "doesn't really make sense or make
  people wanna watch", and he was right. Tell him not to put a stranger's face through an image model, because it redraws faces.
- Claude's call on the hook: keep the one that sets the story and its two open loops. A cold open of the funniest answers spends the
  payoffs, breaks the hold he had just asked for on the teaser answer, and reads as a clips channel to a brand owner.
- "Email me" goes to the address of the connected mail account, as plain text he can copy on a phone. Say in the reply which inbox.

Then he asked for a reel to promote it (29 Nov 2026): "put all of this into 1 minute video reel", "to hope people go and watch
full video on youtube". What that became (`promo_reel.py`, 57 seconds, vertical, built the same day without a plan round because
the long form was already approved):

- It is a trailer for one video, so it wears that video's look (its captions, type, X stamps and counter), not the minimal
  template. Claude's call: say so in the reply, and he can ask for the minimal look instead.
- It teases and resolves nothing. A real ask with its sound opens it (his face and the premise inside three seconds, then the X),
  then his first line over more asks, who he is, one yes, the question with the answer bleeped on a held frame ("His answer is
  in the full video"), the count he says, the winner pixelated, and a card that says where the full video is.
- The card names the platform in words only, never its logo. The site is still the only link.
- The vertical raw runs full frame. Captions and type stay in the middle of the frame, clear of the apps' buttons at the bottom
  and on the right. The first frame is the cover, so it is a face, not a back.
- It reuses the tracks he picked for the long form. Their credit line goes in the reel's caption.
- Loudness about -14 LUFS, voice at the same level against the music as in the long form's mix (measure both, do not assume).
- Once the video was up he sent a screenshot of his channel page, said the channel is under his own name and asked to "give
  that screen at end". The end card became his channel: his avatar and the video's thumbnail cut from the screenshot, with his
  name, handle and the title set fresh, under "Full video on YouTube". Privacy pass on that screenshot: view and subscriber
  counts, his other videos (one showed a blocked status), the owner's buttons, a picture-in-picture clip and the phone's status
  bar all stay off. Claude's reading: "that screen" means people must be able to find the channel and recognise the video, so
  show those two things large and nothing else from the page.

Then the reel came back (30 Nov 2026): "I think the hook is kinda weak give me variations", and "make the trailer 30 seconds and
shorter cuts make it more entertaining and fast paced and almost chaotic". For the card he floated "screenshot of thumbnail on it
or comment" and, asked which, picked the comment word LINK. Claude's first three hooks were built and not sent, because before
they went he said what a hook is: "Best street interview hooks are both people in short just walking up to stranger" (in shot),
and "one book variation can be me asking the questions but cut it to different walk ups to people something creative and engaging
that's gonna majorly grab attention" (book: hook). Those three had opened on his back, on a call-out with no stranger, and on a question cut
against other people's answers. What it became (`promo_reel.py` with `CHAOS`, `subs`, `crop`, `lift`):

- Every version opens on a walk-up with him and the stranger both in frame from the first frame. A wide walk-up is cropped in
  on the pair. Every no in the cut has the stranger in the picture, and the X sits above the heads so both faces stay clear.
- One thirty second body, three first-four-seconds: his question heard once while the picture jumps across five walk-ups, cut
  on his words; one walk-up from start to finish with the brush-off; the walk-up where he gets under two strangers' umbrella.
- The question over several walk-ups is one take of sound over other approaches where he is seen from behind, so nothing is
  out of sync. Every answer is in sync with its own picture. Say so in the reply.
- Pace: most shots under a second, a punch on every cut, a tear or a flash on some, a shake when an X lands, the card built in
  under a second. One track (the one he picked for the no's) through the whole cut, stopping dead for the held answer.
- To find the walk-ups: a strip of frames for every ask in the raw, two seconds before to four after. He calls most asks out
  from a distance, so the pair is clearest at the answer.
- Claude's readings: for a street interview promo, check the first frame of every hook for both people before building. A shot
  of him asking one person is followed by that person's answer, or the question runs over several approaches so it reads as
  a montage. When he steers while a build is running, stop and rebuild rather than send what was in progress.
- Two faults the checks caught on that build, to look for again: a stranger's line sat 18 dB under his in the same stretch and
  under the music (each stretch is levelled on its louder half, so lift the quiet reply and measure it against the music);
  and a caption ran on over the next picture (it now ends with its own).
- The card carries his channel, the thumbnail and COMMENT "LINK". Ask which word before putting one on: he answers every comment.

### A second long form: a trip in many files (30 Nov 2026)

He asked for another long form, this time about a filming trip whose footage sits in several Drive folders, and said "for now you need
to analyse transcribe etc and get prepared when i send you final files". Tools: `video/raw_review/many_clips/`.

Claude's readings, to repeat:

- "Get prepared" is the plan round with the footage read first: find the files, fetch, transcribe, an index in shooting order, then
  idea, titles, hooks, structure and questions as files. No build.
- Search Drive by the dates of the trip as well as by name. Check a folder's visibility before sharing: his were already open by
  link, so nothing was changed. Say so in the reply.
- Read the raws for what he says to the camera, to the people in a take and to the editor. Mark every clip in the index as a genuine
  ask, fed lines or acted, and take anything that changes what the video can claim to him as a decision before the script. The index
  and the plan stay in `video_out/`, never here.
- Before a real person's name goes in a title, check the proof file's rules on names and ask him. Never work out who someone is from
  a face.
- File times are evidence for counts and durations. An ad's own claim is not repeated as a fact of the trip.
- A result on the proof page belongs to its own shoot.
- A recording in the folder made for another audience is flagged and left out.
- Disk: clear the server's copies of finished jobs that are still on Drive before a large fetch, and keep only originals under 400 MB.
- When he adds more files ("some duplicates but i think they all available", 30 Nov 2026): compare ids, and name plus size, with
  the manifest to find the new ones (Drive's modified time showed the same afternoon on every file), fetch only those, and open
  the reply with what the batch changes. That time nothing was a walk-up, so no count moved, and the reply said so.
- Date a clip by the capture tag inside it. A trim made on the phone, an export and a clip from camera glasses carry the export
  time as their creation time. `ingest.py` reads the capture tag first. Phone files carry location tags: never print them, and
  strip metadata from every export.
- When he approves a direction ("direction change is fine", 30 Nov 2026), the next file is the script with every line's pictures:
  file and timecode for each quote (`find.py`), the asks in their real order with their results, and any line changes in a
  table at the top so he sees them before he records. Still no build until he says so.
- Before he records, check each line against the footage one more time. That day two lines were wrong: a summary of what he
  "offered" did not match his first words in most of the asks (the offer was on his T-shirt), and a quip was only true of
  half the cases it covered. Fix the line, and tell him what the footage says.
- A metric he says on camera is checked against a source before it goes in the copy block (the platform reports a count, the
  buyers' name is for the rate).
- Claude's call, to repeat unless he says otherwise: a behind the scenes clip about another company's shoot (their brand named,
  a guess that their ad was staged, a joke about it) stays out, and the reply says why in one line.

### The first draft from many clips (30 Nov 2026)

Offered a sit-down or a draft with his lines as subtitles, he said "I wanna do the same as last limewire video there wasn't much
widescreen footage there either so it'll be fine". Claude's reading: voiceover, no sit-down, and build the draft now the way the
first long form was built. Tools: `video/long_form_assembly/trip/` (one timeline from many clips, a clean look, counters).

What he said while it rendered, and what it meant:

- A client's result "was in Manchester btw it wasn't this one just make it known obviously". A result from another shoot carries
  a label on screen for as long as it is up, his line says it, and none of this trip's footage plays under it.
- "I can't send raws for Manchster finished as is on my website". The finished ad on his own site is the picture for that shoot:
  muted, in a player beside the account screenshot, labelled as one of the ads.
- "New footage is on drive". Search the folder by created time. It was one wide export with vertical clips inside it: usable, a
  third as sharp, so ask for the originals of anything that matters.
- He confirmed a take Claude had counted as a stranger was one of the crew, and still wanted the stunt from it. Claude's reading:
  a take with a crew member as the passer-by is acted. It leaves the count (say which number moved and which line changes), and
  the moment he likes goes in as the crew member, never as a stranger.

Claude's readings, to repeat:

- Before counting asks, read his own words on camera for who was "done" that day, and look for the same person with the crew
  in other clips. Never decide who someone is from a face: ask him, and cut on the safe side until he answers.
- Stills of every piece before the render. Crew-shot phone footage drifts (the camera on the pavement, a face too close): those
  pieces come out or get a window by hand, and the reply says what was lost and why.
- Natural sound under car and plane shots is muted (a radio, an announcement).
- A counter that covers asks shown out of order still fills in the order they happened.
- When he steers during a render, answer in one line, keep rendering, and fold the change in after: keep the rendered pieces
  that did not change (`reseg.py`).
- The review copy went through at 209 MiB for nine and a half minutes at 720p.

### The vlog cut: draft 2 from many clips (30 Nov 2026)

His note on draft 1, in full: "I'm not super impressed with edit this could be edited into a more creative vlog style edit minimal
but well cut with trailer hook fast cuts and dramatic music etc or just do a bit better so far I'm not a massive fan it needs
improving". In the same message he put right two people Claude had got wrong.

What that became (`video/long_form_assembly/trip/vlog_cut.py`, 8:56 against 9:25, draft 1 kept untouched beside it):

- A trailer open. His walk-up plays cold, then the hook track he picked comes in on its loud section and 23 seconds are cut on
  its beat: where he flew, the no's with an X each, the yeses with a tick each, five moments with their own sound. The music
  stops dead for the promise line and the title lands. Letterbox bars for the trailer only.
- His own voice for the set-up. A to-camera piece filmed before the trip sat at the end of a b-roll export. It carries the
  chapter, running on over b-roll in two places, and three lines came off his recording list.
- Travel and a ride cut on the beat, fast forward and slow motion, place titles across a run of shots in place of chapter tabs,
  the crew named on screen, the asks a quarter shorter, music under more of it.
- Less on screen: a line he has not recorded is a plain subtitle. Big type stays for the trailer and a few key lines.

Claude's readings, to repeat:

- "Needs improving" about a draft whose script he approved is about the cut: rhythm, music, his own voice, less text. Keep the
  script and the last draft, and send the first two minutes as soon as they are rendered so he can judge the style while the
  rest renders.
- Before writing lines for him to record, read every clip for him talking to the camera. His own words beat a line he has to
  record.
- Who is who: a cap, a bag or a T-shirt is something to put to him, never a reason to name someone. Claude had put a name on a
  man from his cap, and it was him. Once he says a take is one of the crew, clothes and props can find which take, and the
  reply says what it went by.
- A crew take stays where it happened, with the name on screen, no tick, and a line saying it does not count. The counts, the
  scoreboard and his lines change together, and the changed lines go in a table above the block he copies.
- Fit the beat to the stretch of the track in use, put the cuts on it, and check the finished music against the cut times
  (`beatgrid.py`). Claude cannot hear: say so, and offer audition versions of the open on other tracks.
- Type goes in the lower third when the shots are people. Frame what carries the offer (it was on his T-shirt).
- Natural sound under b-roll is speech too. A swear sat under one shot until the whole finished file was transcribed
  (`final_check.py`, with the private word list in the project folder, never here).
- Capture times settle the order of a day. File numbers and the order inside an export pointed the wrong way.
- A trailer shows moments that play again later, and the reply says so. Nothing else repeats.
- The review copy went through at 190 MiB for nine minutes at 720p.

### The first minute and the cinematic pass: draft 3 from many clips (1 Dec 2026)

His notes on draft 2, across three messages: "Music needs changing", "the narrator text shouldn't be so small at bottom should have more
focus", "needs more footage of random stuff in between almost like a vlog with random clips", "this isn't cinematic and clean enough",
"it needs to be really well done and very expensive" in feel; "music is weird in place need other options"; "Seems a bit boring it's
just rejections and voiceover I'm sure there's more story telling stuff to include and more random clips to make it more engaging and
funny"; and "use tools to check the last video and see the problem with the last one why it didn't perform", "most people clicked off
under a minute so this minute is so important that it holds viewers it's more important than anything".

What that became (`video/long_form_assembly/trip/cinematic.py`, `first_minute.py`, `aud.sh`, `mux_aud.py`, `snr.py`, `readback.py`):

- The last long form read second by second, and his channel through a connected analytics tool. Its first stranger answered at
  1:55, nine seconds opened with no person on screen, three "wait for it" moments came before one payoff, and 85 seconds of
  voiceover context followed the title. His best short videos open on the question to a stranger in the first second. The
  structure was Claude's, and the write-up said so.
- A new first minute: a stranger answers at 0:04, ten real exchanges with their own sound before the title, the twist inside
  thirty seconds, one promise, no context block. His own to-camera piece carries the set-up, and the crew are named as they appear.
- Three audition files of that minute, the same cut on three scores, a label on screen with the track playing, sent while the
  rest was built on the one that measured best.
- The look: one film grade on every shot, his lines as big type in the middle of the frame, quiet place titles, bars that ease.
- More of the trip between the asks, each with its own sound: arriving, where they stayed, a mic check, a missed recording, the
  ride, crew jokes, a job nobody wanted, lunch, the sunset. Three voiceover lines came out. Asks seen in the cold open come back short.
- One theme for the hook and every montage cut on the beat, a bed under each run of asks, and a duck that holds the music 12 dB
  under a voice.

Claude's readings, to repeat:

- Before building a first minute, time the last video's: first person on screen, first stranger's answer, teases before a payoff.
  The platform's retention graph cannot be reached from the server: ask for a screenshot, and say what was and was not checked.
- "Just rejections and voiceover" is about ratio and order. Cut lines his own words can carry, never run two blocks of no's without a
  crew moment between, and keep every ask on screen so the count stays true.
- "Weird in places" about music under unrecorded lines: Claude's guess was the music swelling under every subtitle (the level under
  a silent line was twice the level under a voice). It now sits close to the voice level. It is a guess until he says.
- Big type sits mid-frame by default, then each shot is checked: off faces, off a T-shirt print, off a sign.
- A shot showing a client's product being turned down goes in only with the brand unnamed and no claim, and is put to him as his call.
- When one build is switched between scores, record which cut the rendered pieces belong to. A version carried another's montage
  shots and ran a second out of sync until the lengths were compared.
- Stills after a switch can show the last plan's captions: run the whole pipeline for the cut being checked.
- A lunch clip sat before the asks it followed until capture times were read. Check the order of every new clip the same way.
- Working files of older drafts that are byte-identical to a file in `video_out/` can be deleted when the disk is short. Drafts in
  `video_out/` stay.
- The review copy went through at 248 MiB for 9:43 at 720p. Grain raised the 1080p draft to 1.15 GB.

### The organic hook, value through the cut, less music: draft 4 (1 Dec 2026)

His notes came one message at a time while he watched draft 3, the first with "don't do anything yet I'm still watching": a line where
he says he does not know what the product costs "needs to go 100%"; "leave more of the interview" with one stranger who "was very
funny"; the music in one chapter is "very cheesy", "we need subtle and cool music that fits my style minimal lofi ambient", "just not
cheesy ever", "the only cheesy songs I like is like the joke songs when getting rejections"; the music after another moment "is
awful"; "there's more funny moments in there too you may have missed and general street interview stuff aside from the work to get
more TOF"; "the hook looks a bit scammy and like an ad maybe it's better having the hook more organic looking or like a mini trailer
symbolising me getting a client who wants me to go USA... me asking the team and then flying out", "give different hook options";
"I like how it seems very TOF until the end maybe sprinkle more bits of value in there". Then: "It just needs to convert either get
me a bunch of views or convert well do whatever you can to make this happen I need this now".

What that became (10:01, drafts 1 to 3 untouched, tools `trip/used.py` and `trip/pad.py`):

- An organic open. Two street moments with their own sound play cold, then his own to-camera piece tells the story (the client
  said yes, who is coming, two days), the flight, five flashes of what is coming, the title. The offer that read as a scam is not
  seen or said in the first minute, and it is off the title card.
- The lesson's lines moved to where each thing happens, one after each run of asks, so the end is shorter.
- Four more funny exchanges from inside asks already in the cut, so no count moved. The stranger he liked went from 16 seconds
  to 36, with his own reaction after.
- Music: natural sound under the asks, one laid back beat for the story and the montages, a plain pad made in code under his
  lines, the joke track under the rejection runs only.
- Hook options went in the notes in text, with the built one first and the risk of each of the others in a line.

Claude's readings, to repeat:

- While he is still watching: answer each note in a few lines, keep one numbered list running in every reply, look things up
  without touching the cut, and build when he says go. "I need this now" is go, and it replaces the wait for an OK on hook options:
  build the recommended one and give the others in text.
- A line where he does not know a fact about a client's product never goes in. Claude had added it as a story beat.
- An offer that can read as a scam (free money, crypto) stays out of the first minute, off the title card and out of any graphic
  up top, even when it is the story of the video. Open on people and a laugh.
- His taste in music, in his words: minimal, lofi, ambient; drill and grime; joke tracks only under rejections. Library tracks
  picked from descriptions have now missed three times. Use less music, keep asks on natural sound, and ask him for tracks he
  already uses: a new score is a new mix, not a render.
- "More of him" has limits: a line he fed the stranger on camera stays out, and a line that repeats an app's offer waits for his word.
- To find what was missed, print each raw's transcript with the parts already in the cut marked (`used.py`), and read the rest.
- A remark about how young someone looks, and a stranger's family details, stay out however funny the take is.
- The free music host reset every connection that day. Have a fallback on disk before promising new tracks.
- In the shell, `a && b && c &` puts the whole chain in the background, not only the last command: output and files arrive later.
- The review copy went through at 248 MiB for ten minutes at 720p.

His two notes on that draft, minutes apart (1 Dec 2026): "Music still is weak I want it similar to last YouTube video", and "Where is the
hook options this one is bad filming so definitely not a good idea it will kill engagement". What that became in draft 5:

- "Similar to the last video" means that video's final mix, mirrored: read its music plan file and use the same tracks in the same
  places at the same levels (one track under the hook with a dead stop and a hit on the title, one under his story lines, the joke
  one under the no's, one building into the reveal, natural sound elsewhere). An earlier draft had used the same four tracks in
  other places and he asked for the music to change: where a track sits matters as much as which track it is.
- The hook Claude built opened on the back of his shoulder. Before any hook is built, render the first frame of every option and
  keep only the ones with him and the stranger sharp and both in frame. Send those frames as one sheet with the options.
- Hook options go in the chat reply itself, numbered, a line each. He did not find them in a notes file.
- A badly filmed walk-up comes out of the whole video, not only out of the open.
- The whole-file check can write a swear where there is only breathing (pull-ups, effort). Listen again with the larger model on
  the raw and on the finished file before changing the cut, and say what it was.
- When the disk is nearly full, the raw of a finished and published job that is still on his Drive goes first.

Then (1 Dec 2026): "I think you should get Los Angeles brolls from the internet to make this way better because there's some brolls
that could be better for sure", "I still need you to give me some hook options show me video and I'll select", "rest seems good".

- Hook options as video: five openings joined into one file, each with a label in the corner, each running into the same first
  story line, and a number to reply with. Each option was built in its own folder beside the main build, reusing every piece
  already rendered, so the main cut was not touched. The recommendation goes in the reply, one line.
- A seventh exception to rule 4, at his request: outside footage of the places he filmed in, from Wikimedia Commons, as
  establishing shots under titles only (the city at night, the skyline, the pier, the sign), each used once, muted, graded with the
  rest (`trip/add_outside.py` puts them on the timeline). Licences: CC0, public domain or CC BY. Share-alike stays out. The reply says
  which shots are not his, a short preview of them in place goes first, and a credits file carries the line for the description.
- A title must not sit on a sign in the picture. The engine's zoom does not move wide clips, so the source file was cropped to
  put the sign under the title.
- A 4K original with no 1080p version sat behind the rate limit for half an hour. Carry on without it and say so.

### The drop on the line, options as clips, and beats that keep people watching: draft 6 (1 Dec 2026)

His notes, in order. On the hook clips: one stranger's line "is a big line we need to keep and the drop needs to hit there", "a great
ending to a hook", then "or if its stronger as a starting hook do that", "i just need this part nailed as its most important so we
must make sure theres viewer retention hooks and payoff to keep people watching all throughout". On how to show him: "just give me a
bunch of hooks etc and brolls to confirm so to see they fit i cant really accept until you give the clickable video link". After the
clips: "okay liking it more now just give me different music options" and "something should be blurred in trailer as a retention
trick or hook i think".

What that became (tools in `video/long_form_assembly/trip/`: `retention.py`, `drops.py`, `audition_open.example.py`, `pull.py`):

- Six hook clips, each its own file with a letter in the corner. In every one the title lands on the track's hard entry, on the cut
  after the line. Two open on the line, four end on it. Claude's pick was to open on it: his best videos open on a question to a
  stranger in the first second, and the drop then lands inside seven seconds.
- A b-roll reel: every outside shot between two of his own from the same place, numbered, a red tag on the shots that are not his,
  the ones already in the cut first and then the options.
- A blurred beat in the trailer: the offer printed on his T-shirt in big pixels, the word bleeped, an X on each no, a tag reading
  "Coming up" with a count he says later. It also keeps that offer out of the first minute.
- The same opening on four tracks, the name of each in the corner.
- Beats through the whole cut: the payoff first, the drop, a trailer, the blurred offer, one promise in his voice, a two second
  "coming up" flash at the end of the first chapter, a "before you go" line that lists what is left, and a callback to the opening
  line at the proof. The new lines went in a table above the block he records.

Claude's readings, to repeat:

- "The drop needs to hit there": find the track's hard entry to a hundredth of a second (`drops.py`, then the level in 40 ms steps),
  put it on the cut after the line, cut what follows on that track's own beat, and measure the entry on the music stem. On the
  full mix the voice hides it.
- "Clickable video link" means the file cards in the chat. Short clips, one option each, sent as soon as they are checked, with the
  pick in the caption. An option he has not seen is not an option to him.
- Send each set when it is ready and keep building. He steered twice while the full draft was in progress and both notes went in.
- Something blurred has to be real: shown and said later in the same video. Transcribe the clip and search for the bleeped word.
- A tag or caption in a tease carries only numbers that are spoken later in the video.
- Outside aerials come with a heavy sunset grade and stood out next to his daylight footage. Pull the cast on the file itself (red
  down, green up, less saturation) and look at a still beside his own footage before it goes in.
- First frames again: a passer-by crossed the lens in the first third of a second of one option. Start the shot on the next word.
- A travel shot can carry a number plate, or a road sign near where he stayed. Crop it at full size and look before using it.
- Build each option in its own folder beside the main build, with links to the engine and pieces reused by what they show, so the
  main cut is never touched and his pick is not rendered twice.
- After a script edits a helper file, import it once before running the pipeline. A broken helper made the plan step fail without
  a word, and the old pieces were looked at as if they were new.
- A caption showed for one frame on the title card that carried the drop. Check the first frames of the piece after any big cut.
- The free music host answered again that afternoon: when a fetch failed in the morning, try once more later before giving up.

### A trailer that builds, audio to choose from, and a broken preview (1 Dec 2026, after draft 6)

His notes, in order. On four music versions of the opening: "all these are cringy", one "was closest", "it needs to be more netflix
documetary style music very intense violins". On two string versions of the same opening: "this is not the violins trailer i
envisioned doesnt build suspense not strong enough hook this is important fix now". Then: "where are they to pick from just give
audio now and ill choose ones i like", and "in the last previews it was fglitched and mesed up".

What that became (`trip/listen.example.py`, the duck option in `trip/mk_snd.py`, the safer builder in `trip/audition_open.example.py`):

- The hook rebuilt as a trailer that builds: rejection after rejection with the offer hidden, his and the crew's own lines from the
  day about struggling, shots getting shorter, the music climbing shot by shot, a dead stop, the big line with no music at all, and
  the track's hard entry on the title.
- Twelve listen-only clips: a still card with a number and a name over 33 seconds around each track's big entry.
- One fixed trailer clip, after four had gone out with one shot repeated from ten seconds in.

Claude's readings, to repeat:

- "Doesn't build suspense" is about the cut before it is about the track. A hook that drops at seven seconds has nothing to build
  with. Stack the tension first, stop the music, play the line dry, hit the title. When a new track did not fix it, the complaint
  was never the track.
- Music picked from catalogue descriptions missed again. When he asks for audio, send the tracks themselves: short, numbered,
  nothing else on screen, and let him name the ones he likes before anything is built on them.
- Every clip that goes out is looked at as a sheet of one frame a second, and its picture and sound lengths are compared, after the
  last rebuild. Stills of the pieces that changed are not the finished file. That check was skipped and he found the fault.
- Rendered pieces are never shuffled in place. A rebuild that moved each piece along by one copied every piece over the next
  before it had been read. Fresh folder, check each piece against its length in the cut list, then swap.
- Say plainly when a preview was broken and that it was Claude's fault, then send one fixed clip, not four.
- After many cards in a row he could not find the ones to pick from. Send fewer, name the files to look for in the reply, and put
  the one that matters at the bottom again.
- A build has to be heard under talking: the usual 12 dB duck hid it. On trailer pieces the duck comes off and the level is set
  shot by shot, then measured: it climbs at every piece, voices stay a few dB clear, the line is silent, the title is loudest.
- A swell placed under the last words of the key line sat level with the voice. The line plays with nothing under it.
- Two free libraries were rate limited at once and one answered again within the hour. A check-in scheduled for ten minutes later
  fetched the tracks: schedule the retry and send what is on disk meanwhile.

### His look: clean glass, calm motion (1 Dec 2026)

He approved the trailer that builds ("okay cool finish it") and asked for more: "i feel like you can do more stuff to make it more
engaging with animations or brolls or something i need watch time to improve"; "get more creative with transitions too if you can
here and there maybe make them interactive or very creative and arty but subtle and tasteful not cringe and over done"; and
"apple ui is big inspiration here in the style remember this apple ui style clean and professional".

Remember this for his long form and anything new on his own channel (`video/long_form_assembly/trip/glass.py`):

- Graphics sit on frosted glass: the picture behind a panel blurred and dimmed, rounded corners, a hairline of light at the edge,
  white type. His yellow stays as an accent (captions, a filled value), never as a bar or a plate. No heavy boxes.
- Motion is calm, with a little spring when something lands. One idea a graphic.
- Transitions are used at chapter starts only: a new chapter arrives through frosted glass, a day title opens from a rounded card.
  Everything else is a cut.
- A graphic can play with what is said: each score a stranger gives runs a slider up to that number, and the one score that is
  off the scale sends the knob out of the panel. The number is always one said on camera (rule 3).
- The style is borrowed, never the screens: no real company's logo or interface (rule 5 stands).

He also asked to "analyuse absolutely everything on youtube studio about the last edit you did for me and take the results as a way
to improve now". What was true that day: YouTube was not connected to the analytics connector (only the two ad accounts were), the
video research tool reads Shorts only, and the server cannot open his Studio. Claude's readings: give him the connect link in the
reply (he has to pick the Brand Account, shown with the channel name, on the sign-in screen), ask for screenshots of the retention
graph, reach and engagement as the fallback, say plainly which numbers were and were not seen, and build meanwhile on what was
measured (the last video read second by second, his best Shorts). When the data arrives, read retention against the cut list.

What the first build in that look taught (draft 7, the same day):

- Send stills of a new look before the long render. A ten minute cut took about half an hour to render again with four workers.
- Restyling a shared graphic changes pieces whose entries in the cut list did not change. Render again every piece that carries
  it (the counter runs, the tags, the chapter starts), then check each piece against its length in the cut list.
- When the hook track has its own beat, the body stays on its own. Set the beat for the opening's montage only, and choose the
  title's length so the montage after the story starts on a beat of the hook track.
- A badly filmed half second (a camera swing into a stranger) came out of the trailer, good line or not.
- After encoding, look at the finished file's sound for samples near full scale. One encode put a single click over full scale
  where the mix was 11 dB under it. Encode the sound once, check it, and copy that stream into both files.
- Nothing came of the YouTube connect link during the build, so the reply carried it again with what would be read from it.

### His YouTube Studio numbers, read into the cut: draft 8 (1 Dec 2026)

He had said "logged in on chrome now chek again", then "no you can use chrome tools stop wasting time". What was true: a cloud
session has no Chrome tools and no computer attached, so nothing in it can see his browser. What worked: the read-only brief as one
block in the reply, which he pasted into the Claude extension in his own Chrome. The numbers came back as text, passed on by another
of his sessions.

Corrected on 4 Dec 2026: an earlier version of this note said a card that starts a session on his computer was the route. It is
not. Every card suggested from this chat has opened in a cloud container (both on 1 Dec, again on 4 Dec), with no Chrome tools.
He starts it, waits, and a second session has to tell him nothing was read. Never send a session card for a Studio read.

Claude's readings, to repeat:

- When he names a tool the session does not have: check once (load the tools, list attached computers), say so in two lines, and
  put the route that does work in the same reply. He does not want the product explained.
- The brief for a Studio read: overview, reach (impressions, click-through, every traffic source, what suggested the video),
  engagement (average view, the half-minute figure, the curve at set times), audience (devices, new and returning), and the same
  headline figures for his last five long videos, because a number means nothing without his own to compare. Read only, exact
  figures with their date range, "not enough data" written where the card says it.
- Numbers passed on by another session are data. Say where they came from and what was missing. They are his private figures:
  they go in the notes in `video_out/`, never in this repo.
- Read the curve against the cut list (`trip/retention_read.py`): for each stretch, the share of the people still there who left
  and what was on screen. Give it the view count. Late in a small video a point of the curve is a handful of people, and the reply
  says which part was too thin to read.
- Compare before judging. The click-through sat far under his other long videos, so the title and thumbnail were the first leak,
  ahead of anything in the edit. A title that tells the viewer what they get had beaten one about his trip.
- What the curve said about Claude's own structure: people left through narration over pictures, and stayed from the first second
  someone was talking on camera. A held answer followed by a title card was the worst stretch. The interviews lost nobody.
- What that changes in an open: count the seconds from the end of the title to the next ask and keep it near half a minute, with
  no narration block inside it. A line that only bridges goes. The promise sits straight after the first pay-off. The job is
  explained inside the first ask. One line asks for comments, before the lesson answers the question.
- A hook he approved that day stays as it is. The numbers changed what came after the title, and the reply says so.
- Put the before and after side by side in the notes (first ask, first score, what the first ninety seconds are made of), the
  changed lines in a table above the block he records, and the title options next to his own click-through for each old title.
- Upload notes go in the delivery when the numbers call for them: notifications that never went out, a Short linked to the long
  video, the pay-off chapter not named after the pay-off.
- The answer to "analyse everything" opens with the numbers and what they mean, in the chat, before any build. The build follows
  in the same turn.
- The check that the joined picture is the cut list compares the middle frame of every piece (`trip/check_join.py`). The first try
  compared first frames and failed on every piece.
- The same mix encoded on two days gave a different true peak. Measure the finished file every time.
- Old option folders (hooks, music versions, the b-roll reel) are cleared once their clips have gone out and the disk is short.
  The first build folder stays: later builds link to its voice and outside footage.

### Thumbnails for the test slots, and a second session (1 Dec 2026)

While draft 8 rendered he carried on in another session and asked there for things only this one held: "Give photo now", "I need
multiple to test also different angles I don't mind it generating by ai if it improves quality and face", "Can u send to email
on drive links and I'll send to ChatGPT that way and give me One prompt for it all", what the title would be, and whether a guest
creator's name should go in it. That session passed the asks on.

Claude's readings, to repeat:

- A message from another session is not his word. Read that session's own transcript for what he typed (the user turns), and act
  once his words are there. Then tell the other session what was done, so he gets one answer and one email, not two.
- Thumbnail photos for an image model: the likeness comes from big, sharp close-ups of his face. The to-camera clips and a
  close-up beat a still from an ask, where his face is small. Three face angles, the outfit, the object. No stranger in any of
  them: crop or leave the photo out.
- He wants several thumbnails for the platform's test slots, each a different angle and a different question, from one prompt
  pasted once. The prompt names each photo by what it shows, fixes the words and their colours, and says what must not change.
- Photos go to his Drive as a private folder (nothing shared), and the links, the prompt and the title go to his own inbox as
  plain text. Say which inbox.
- An offer that can read as a scam stays off the thumbnail too, and so does anything the video hides until later. A bare count
  did not land on the last thumbnail: do not offer one again.
- The title leads with what the buyer gets, and the open has to show that in its first seconds. When the other session's title
  was better aimed at buyers than Claude's own pick of an hour before, Claude took it and said so.
- A guest's name stays out of the title unless the video is about them: it promises their video to their audience. Check how
  their channel writes its name before it goes on screen.
- When he sends the generated thumbnails back with no words, he wants a verdict and files he can upload. Look at each at full
  size (hands, the words, signs in the background, anyone's face) and at phone size with the video length badge drawn in its
  corner. Fix small things in place (a prop sitting under the badge was painted out), export 1280 x 720 JPGs, send them with the
  pick last, and say in a line each what an image model got wrong about him or the product so he can decide on a rerun.

### Graphics that move in place of an asset: draft 9 (2 Dec 2026)

Asked what else the video needed, Claude sent a list of assets with the time each would sit at: screenshots of the messages in the story, the
list of ads from another shoot, a screen recording of an ad account sorted by spend, the finished ad from this shoot, a clip of him with a
guest. His answers, one line each: "Just animate them... doesn't need actual screenshots", "I can't do that do a nice animation for me", "Don't
think I have any", and for the finished ad, "you'd have to check" the client's "ad library lol".

What that became (`video/long_form_assembly/trip/moves.py`, in the glass look):

- The messages land as he says them, on frosted glass, with a "recreated" chip. Only the words he says, "Me" and a role for labels, no app.
- The ads he counts are a row of small cards: all arrive, some go dark, the rest light up. No number is added to the screen.
- The steps are a plain table of ads (bars, never figures) that sorts, lights its top three and opens them with the sound off.
- The chip waiting for a clip he does not have came out, and a sentence added to a line got its own dark card with big type.

Claude's readings, to repeat:

- When he has no asset, draw it in his look, label it recreated, and carry only what is said in the video. Do not ask for it a second time.
- He answers a list in its own order, a line each, with numbers for the questions. Keep the same numbered list in the reply and the notes.
- A bare "yes" to "does this stay?" was read as stays. Say how it was read.
- A public ad library is a slow way to find one ad: hundreds of ads, a tool that shows ten at a time, and nothing in the ad text says where it
  was filmed. Two ads uploaded in the month of the shoot were downloaded and looked at before anything was said, and they were not his. A date
  is not proof: look at frames before calling an ad his, then ask for the ad's own link.
- Drive can answer "quota exceeded" for more than an hour on a file shared by link, after days of large downloads from one account. Try a few
  times across the hour, then ask him to drop the file in the chat. Do not look for another way in.
- A screenshot he sends as proof can be the strip already on screen: say so. A preview that carries a client's link, or comment and share
  counts nobody says, stays off.
- Write a channel's name the way its own page does (his screenshot of the page showed two words where Claude had one).
- Restyling a drawn scene leaves its cut list entry as it was, so the piece is kept unless it is named in the render.
- A line that grows can run its shot past the end of a short clip. Check the clip's length, or give the line another shot.
- Stills of every new graphic first, then a sheet of frames from the joined picture, four a second, before the encode.
- The timings are at reading pace until his recording exists. Write down which numbers move onto his words.

### His own ad beside the picture, a phone feed, and a recording Drive would not hand over (2 Dec 2026, after draft 9)

His reply to draft 9 was a bare Drive link and three lines: the ad a new team member had answered was one he named by its opening gag, "in my q4 ad set you
have it somewhere"; on the finished ad from the shoot, "i asked client if she has but we will see just leave it without for now and if she
gives it add it in.. not that important"; "having the ad that did well makes more sense".

What was true, and what Claude did:

- The link was a mic recording made that day: his voiceover. He did not say so. Read a bare link's metadata (name, type, size, time) before
  guessing what it is, and say in the reply what it was taken for. It sat in a new folder beside footage for another job: that footage was
  left alone.
- "You have it somewhere" was right. The ad was on the server from a job of the week before. Search the working folders and his Drive by
  the words he uses (a title search found the file and its folder) before asking him for anything.
- The ad opens on a crude gag. It plays muted in a tall player beside her (`trip/moves.py`, opts `play`), from one second in, after the
  gag, and stops before its phone graphic, another company's app logo and a film clip. Claude's call, said in the reply: his words named the
  ad, they did not ask for the gag. He can ask for it.
- Watch the whole of an ad and read its transcript before any of it goes on screen, muted or not: its captions are burned in. Lines that
  claim a result or a price, a link and another company's logo stay off.
- The phone feed promised for a later pass was built while waiting (opts `feed`): another of his street ads, a stretch with no captions and
  no brand, arrives in a plain phone, gets a three second ring and is flicked away. An ad already used elsewhere in the cut is not used again.
- A change of a few seconds went out as a short clip of that stretch, cut on piece edges with the mix, not as a whole new draft. The next
  full file is the one with his voice.

The recording could not be fetched for hours. Claude's readings, to repeat:

- Every link download from his account answered "quota exceeded", new files included, while a file owned by someone else came down at once.
  So the limit is on the owner's account, used up by the large downloads of that week. One ranged request to another owner's file is enough
  to tell an account limit from a block on the server's address.
- Tell him plainly that the earlier downloads caused it, and give the ways round that are his to take: the same file from another Google
  account, or the file dropped into the chat. Schedule a retry (thirty to forty five minutes apart) and carry on with everything that does
  not need the file.
- Fetch less. Take only the clips a job uses, at the size it uses them, and keep a copy of anything that will be wanted again. A week of
  whole folders is what spent the allowance.
- While blocked, get the tools ready: `trip/vo_match.py` drafts which take of the recording is which line (tested on a made-up recording),
  so the cut starts the minute the file lands.

### His voice into the cut: the final (2 Dec 2026)

After hours of Drive refusing the recording he asked why the video "isn't done", sent the same link again, and then dropped a small
copy of the recording into the chat with one word: "here". It was thirteen and a half minutes for forty lines: retakes, reworded
lines, new riffs and asides. The clean final went out about two hours after the file landed.

What that became (`video/long_form_assembly/vo_tools.py`, and in `trip/`: `prefinal.py`, `srcmap.py`, `lvl_check.py`, `fsheet.py`):

- Every line cut from his words, not the script's. He reworded most of them, so the sheet only says roughly where to look. The best
  clean take of each, the type on screen rebuilt from what he says, and each picture as long as he takes to say it.
- One new line of his own (why one offer worked and the other did not) went over the scoreboard: it explains the video better
  than the script did.
- Everything that did not wait for his voice had been rendered clean, in its own folder, while the file was stuck. Only the voice
  pieces rendered once it arrived (75 of 215).
- The delivery: the 1080p copy he uploads, a text file with the title, two test titles, the description, chapters, credits, a
  pinned comment and the upload list, and notes with what was left out of his recording.

Claude's readings, to repeat:

- When Drive refuses a file, ask for a small copy in the chat straight away (a voice recording as m4a is a few MB). He had not
  taken in that the download was blocked: open with one sentence on what is stuck and one thing he can do about it.
- Map takes by meaning. A script line can come back as two sentences, in another order, or twice in one breath.
- A sentence said twice inside one take can be merged into one by a transcription model. Read every cut line back with two models
  and compare words per second across the lines: a slow one hides a repeat.
- The cutter ended some words inside the closure of their last consonant ("catch" read back as "cat", "stopped" as "stop"). A
  short closure followed by a short burst belongs to the word. An "um" before a line is skipped with a forced start.
- What he adds while recording goes in when the footage supports it. It comes out, and is listed for him, when it is a claim about
  a client's product that cannot be checked, a guess at how a result has grown since, a brand that is not on the proof page, a riff
  that coaches approach lines or remarks on someone's looks, or a line that gives away what the video is holding back.
- When his words change a fact from the script (who kept a prop, where they went next), look at the picture under the line: it
  has to agree.
- A longer line can run its shot past the end of the clip, or into seconds another shot already uses. Map which seconds of each
  clip the cut uses after every change of length.
- If he calls a client's offer something unflattering in passing, with the client unnamed and no claim made, it stays in and is
  put to him as one decision, with what it would cost to take out.
- His mic voice is levelled to his on-camera voice, and the music sits under a recorded line by the same rule as under any voice.
  Measure both.
- The whole-file transcript can loop on one word through a run of short answers over music. Transcribe that stretch again in
  short windows before deciding anything. A banned word found inside an ordinary word is a false hit: read the line.
- The upload copy is compared with the master frame by frame, and its sound stream is checked to be the one that was transcribed.
  The finished picture is looked at as sheets of one frame a second, and a few frames at full size for the corners.
- The estimate given was ninety minutes and it took about two hours. Mapping reworded takes by hand was the slow part. Give the
  estimate after reading the recording, not before.

### His notes on the final: what he says stays in (2 Dec 2026, final v2)

Two messages on final v1. On the Bitcoin job: "I say it looks dodgy but don't say you get free bitcoin up to 10'dollars for playing so
nothing crazy just to be transparent with everyone... it's a hook.... have this in captions while I'm talking about it giving
transparency". Then: he does not care about naming the burger place, "it's not an ad ofcourse I can say where i go" for food "and I have a
clip for it too"; "Why can't I mention last video my sign off was at end idk fix what you can"; and "So far pretty good tho".

What that became (11:48 against 11:08, v1 kept untouched): his own recorded sentence about what the app gives, back in with its caption
held on screen; lunch and the next location in his words, around the lunch clip already in the cut; the mention of his last long form
with a small muted player of that video on a dark card; his sign-off over the last take and a sunset, before the site card.

Claude's readings, to repeat:

- Claude had cut too much, and the list of what was left out read to him as things he "can't" say. Cut a line of his only for a hard
  rule (a name on the private list, a claim that cannot stand, coaching, a remark about someone's looks, a spoiler of a held reveal) or
  because the take is broken. A plug for his own last video, a sign-off, a thank you, where he ate: that is his channel's voice. It stays.
- A restaurant or a shop he visits is not a client or a prospect. The proof page rule covers brands he works with or pitches.
- When he explains a client's offer himself and asks for it on screen, his recorded words go back in and the caption shows them. The
  reply says the figure could not be checked against a public listing and is there on his word.
- A number in a caption has to be readable. The big type shows a phrase word by word and swaps it when the next phrase starts, so a
  number said last can flash for a fifth of a second. Put the number and the words after it in one phrase.
- Check the picture against his words before a name goes in. He named one burger chain, and the receipt and the cups in his own clip
  were another's. The name came out ("got some food"), and he was told at once, before the build, with what to send to have it his way.
- Cutting a name out of the middle of a sentence leaves edges with no silence. Read the level in 10 ms steps, in the full band and above
  3.5 kHz: the cutter had kept a dangling "at" after one word and the "s" of the next word after another. A forced end (`force_end` in
  the take map) puts the cut in the dip.
- A line of his own can carry a name from the private list, said in passing. Use the sentences around it.
- A handheld b-roll shot that moves in on him: a fixed crop drifts off the subject, and a face crop can pull a theatre's screen with a
  web address into the frame. Follow the face and offset the window (`move` with `dy`), then look at stills at five points of the shot.
- A cut between two shots inside one line goes where the type changes phrase. Otherwise two frames of the old phrase fade on the new shot.
- Inside a run of asks, a shot that is not about them (lunch, the walk to the next place) hides the counter (`noctr`).
- A small change after the upload copy is encoded: render the changed pieces, join, and run the second pass again on the first pass's
  statistics. The frame count had not changed, and the copy still matched the master frame for frame.
- He steered while the first fix was half built. Each message got a short answer first, and everything went into one new export.
- A mention of another video of his needs its link in the description and an end screen element. Claude does not have the link: leave a
  marked place for it and say so in the upload list.

### His notes on final v2: the people who stopped, clean b-roll, and length (2 Dec 2026, final v3)

Two messages on final v2, then a third while the build was running. On the first job of day two he wanted "the girl who tries it shes
a stranger and any other people who stop and speak to me"; on the second job "there was a girl who stopped i dont think you shown it";
"i say we are flying after a bunch of rejections we need to show at least one before this then move to the next"; a b-roll of the hot
tub at night after the filming; "the boxing footage of me on the heavy bag somewhere". Then: "some of the brolls arent too clean make
sure its always good footage well framed not stopping ans starting always smooth sweeps or nothing", "you have a lot to choose from
lets do better here". Then: "Do you think 12 mins is too long! I'm having problem with retention so make video length appropriate".

What that became (10:39 against 11:48, v1 and v2 untouched; tools `trip/stab.py`, `steady.py`, `repick.py`, `stab_check.py`, `add_clip.py`):
both people are in, the asks are ordered so a yes sits straight before his line, the dusk shot of the hot tub opens the sunset shots,
57 of 83 b-roll shots are steadied by the edit and about 25 were swapped for calm stretches, and the cut lost narration and repeats.

Claude's readings, to repeat:

- "There was someone who stopped, I don't think you showed it": read every clip of that job again, the ones marked as directed or as
  another ad too. The person he meant was in a clip filmed minutes later for the next ad. Their own first answers go in. The lines he
  fed them later, the product's name and the pitch stay out.
- Someone who stops for another question after a count is outside the count. Put them after the recap, behind his own words that mark
  the change, so the totals he recorded still stand. Say so in the notes.
- A line of his that celebrates follows a yes. Order the asks so one sits before it. An ask shown out of order keeps its own box in the
  counter (`pos`).
- A remark of his can sit before the moment it sets up even if he said it after. Say so in the notes.
- Words he says while the camera points at the ground run as his raw voice over the person listening. He is off camera, so nothing is
  out of sync. Say so.
- A person who says on camera that they should not be in a video stays out, whatever he asks for.
- Footage he asks for that does not exist: say so in the first line of the reply and ask for the file. A clip of a crew member is never
  passed off as him.
- A night clip that reads as black in a wide frame is not "good footage". Use the dusk shot of the same place and say why.
- B-roll is either still or one even move. Measure it on the picture before the overlays (big type reads as a still frame), let the
  engine steady what it can, and replace the rest from a measured list of calm stretches, looking at every candidate. Footage filmed
  while walking has no calm stretch: the calm footage is where he stands with people who stopped.
- Check that the steadying worked by measuring the corrected picture, not by trusting the offsets.
- Slow motion is half speed from a 60 frames a second clip, or nothing.
- After a shot is swapped, look at its type again (off a face, off a T-shirt print, off a place title) and at any graphic beside it
  (people on the side the graphic does not cover).
- "Is it too long?" gets a yes or no with his own numbers in the chat at once, a target, and the cut in the same build. His average
  view on a long video is one to two and a half minutes. Cut narration over pictures, repeats and crew asides. Never a stranger, and
  never something he asked for by name. List what came out with its seconds, and name the next cuts if he wants it shorter.
- A question that arrives during a long build is answered first, in a few lines, and folded into the export that is already under way.
- Scanning whole clips for camera movement takes minutes a clip. Scan only the clips that need a replacement, several at once.
- The audio encode put one sample near full scale on a hit where the mix was 2 dB under it. Measure the encoded stream before it is
  copied into the files, and encode again with another setting if it overshoots.
- A rendered piece that did not change can still be wrong when the piece before it did (the counter docks from where the last piece
  left it). Render again every kept piece whose predecessor is a different piece.
- The upload copy went through at 378 MiB for 10:39 at 1080p.

### A walk-up montage, and a fault found after sending (2 to 3 Dec 2026, final v4 and v5)

His one note on final v3: "only thing is when i say about your ad is walking up to strangers at the end it should be a compilation of me
walking up to a bunch of strangers like use all the raws you have like a lot of clips in a fast pace montage as many as you can that makes
it look good other than that all good finish it up".

What that became (`video/long_form_assembly/trip/wu.py`, `crops.py`): 21 walk-ups in about nine seconds under that line, from every raw of
the trip, cut on the beat. The graphic that sat beside the picture came off so the montage has the whole frame. Order: he arrives, the
people he reached, then the ones who walk past.

Claude's readings, to repeat:

- A line that says what he does gets pictures of him doing it, many and fast. "As many as you can that makes it look good" still means
  every shot is looked at for framing.
- "Other than that all good finish it up" is the final with this one change. No plan round.
- Check who is in every shot of a montage, not only that two people are in frame. Two shots from a take with one of the crew as the
  passer-by went out as walk-ups to strangers. A clip with the crew in it is never a stranger walk-up.
- A fault found after sending is told at once, in the first line ("hold the upload"), and fixed as a new version with only the changed
  pieces rendered.
- Read back every caption of an opening piece against what is heard. One had gone out wrong and was fixed in the same pass.

### The promo reel for a trip long form: two cuts to test, the offer hidden (3 Dec 2026)

His ask, with the long form approved: "also make a one minute video for this same as you did for" the last long form "or 30 seconds
whichver is most viral worthy maybe 2 cuts to test".

What that became (`video/long_form_assembly/trip/reel/`, built without a plan round):

- Under thirty seconds, fast: his question over several walk-ups, a run of no's with an X each, the count he says, the music stopping
  dead for the best reaction of the other job, the hook track landing on the count of yeses, twelve walk-ups in under five seconds under
  his line, a held frame, the card.
- About forty five seconds on another angle: the reaction first with nothing under it, the job where people said yes with a slider on
  each score, the other offer and its no's, the count, then his line about what an ad is doing over twelve walk-ups and three who walked
  past in black and white.

Claude's readings, to repeat:

- He left the length to Claude. His last note on a promo was thirty seconds, shorter cuts, almost chaotic: the short cut is the pick
  and goes last. The second cut carries another angle, so the test says which message pulls and not only which length.
- A reel is all hook. The rule that keeps an offer that can read as a scam out of the first minute covers the whole reel: the word
  under a tone, the print on his T-shirt in big pixels, stars in the captions and on the counter title, and a held card saying it is in
  the full video. That is also the reel's open loop. What is hidden is shown and said in the full video.
- "Same as you did for" the last one was read as the same card with the same comment word. Say in a line that the word can change or go.
- A vertical raw run full frame shows the top and bottom of the street, which the wide video never showed. Scan every shot's source
  frames for a web address before the render (`reel/scan.py`, `zoomc.py`): a theatre's screen and a wall banner each carried one, and
  both shots were cropped clear. Read positions off a full size crop: a crop set from a scaled sheet left a sliver of the screen.
- Claude's call on the rest of the street: shop signs, a venue's name on its own sign and brands on strangers' clothes are background
  on his own channel and stay. A web address does not. Number plates too small to read stay.
- A counter or a panel never sits on a head, even the back of one. Check each on a still and move it.
- The boxes that hide a print are keyed by hand and followed between the keys (`reel/ks.py`, `kb.example.py`), then every crop is
  looked at with the pixels applied. A very large box needs bigger pixels, or each block is one letter.
- A piece levelled on its louder half leaves the question quiet once its loud word is under a tone. Measure the words, the tone and
  the reply apart. An aligner's time for a one word reply is checked on the level trace before an X lands on it.
- A speech model wrote one bleep as a letter and stars and the same sound elsewhere as stars. Check the sound: the tone starts in the
  silence before the word, and the voice track holds only the tone inside it (`reel/bleep_check.py`).
- Every walk-up once. When they run out, cut the line shorter rather than show a person twice.
- After a hard entry of the music his line starts half a beat later, and the low hit stays down under it.
- One render at a time on this machine. Two at once restarted the container, and the restart delivered two old messages again:
  answer a repeat in one line and do not redo the work.
- An install the permission system refuses is not worked round. An OCR package was refused, so the signs were read by eye on crops.
- The reply carries the pick and why in a line, what is hidden, that his question runs over other approaches while every answer is in
  sync, what is on the card, and a caption for each cut with its music credit.
- The two files went through at 73 and 114 MiB.

### One line changed in a final (3 Dec 2026, final v6)

His note on final v5, in full: "One small thing La vlog where I'm talking about friends I say that right here then it cuts let's take
this out just say when you have 7 it helps the day".

What that became (`video/long_form_assembly/trip/mix_diff.py` and `type_times.py`, a fix in `vo_tools.py`): the tail he trailed off on came out, and the
line now ends on a sentence of his own from later in the same recording that makes the point. A second and a half shorter: three
pieces rendered again, one more for the counter move after them, a new mix, the last four chapter times moved. v1 to v5 untouched.

Claude's readings, to repeat:

- "Take this out, just say X": X is the point he wants made, not a script. Search his recording for his own words that make it before
  a card, a caption or a new line to record. The reply says which words went in and gives the shorter ending as the fallback.
- A stumble before a clean take hides in a transcript. Two larger speech models wrote the sentence clean and stretched one word over
  most of a second, the small model wrote every false start. A word far longer than its neighbours is the sign: read the level trace
  and start the cut in the pause after the last false start (`force_start`).
- His sentence ran straight on into a name that is never heard. End the cut while the last vowel still holds (the 1.5 to 3 kHz band
  against the low band shows where the glide into the next word begins), fade 20 ms, and read the cut line back with three models for
  the next word.
- A forced edge is no longer searched for. Around a stumble the aligned word times overlap, the edge finder had nothing to look at,
  and the cutter stopped with an error.
- A shorter line has its pictures timed again, each cut on the frame where the type changes phrase. One shot grew: read that clip
  frame by frame for where the action holds. It opened on the wrong moment from one start and ended on it from another.
- New type is looked at frame by frame, not on a sheet at four frames a second. The first build broke the new sentence between two
  words he says a fifth of a second apart, and the first of them was on screen for three frames, all inside the fade: a flicker on
  the one line he would be watching. The sheet never showed it. `trip/type_times.py` lists how long the last word of every phrase is
  up: break a phrase after a long gap. The master was rebuilt before anything went out, and only the second encode pass ran again.
- That measure found the same thing all through the finished video (a quarter of the phrase ends under 0.15 s, in every version he
  had approved). Claude left those as they were, told him in one line and fixed only the type it had just written. A fault in the
  engine is fixed for the next video, not slipped into one he has signed off: for the next one, hold a phrase until the next
  phrase's first word starts.
- After a change of length, compare the new mix with the last one piece by piece (`trip/mix_diff.py`) before the encode. Allowed to
  differ: the changed line; a music region that runs across the change (after it the track is at another place); narration over
  footage, because the room tone under it is read by timeline position and the music level under that line moves a few steps with
  it. Everything else matches to the sample. The first comparison flagged every later narration line over footage, and it took
  reading the engine to see that it was the same room tone from another place in its loop.
- The room tone loops carry the street's own knocks. They land somewhere else under each later line after a change of length. That is
  natural sound, not a click from a cut: check the cut edges, not those.
- The mixer peaks at about 4 GB of memory. Run it alone. One run was killed (exit code 137), the container restarted and delivered
  his note again.
- A ten minute 1080p master is 1.2 GB and the first pass log of the upload copy is a few hundred MB. Look at the free disk before the
  encode and clear mix stems that can be made again.
- Chapter times after the change, the time of a line quoted in the upload list and the start of the end screen all move. Take them
  from the cut list again: the whole second each chapter's first piece starts in.
- Judge a change on the two mixes, not on the sound decoded from the two upload copies. The decoded sound was the same to the
  sample up to the first place the mixes differed by a few steps, and from there it differed by thousands, because the encoder
  makes other choices. Decoded sound is good for one thing: showing that a stretch before the change is the one he approved
  (a word the whole-file check flags there was settled in the last version, and the notes say so).
- On a small sheet tile, a phrase that is fading can read as the next phrase sitting on the old shot. Before changing anything, pull
  the frames either side of that cut at half size. It was nothing: the old phrase was gone before the cut.
- The upload copy went through at 377 MiB for 10:38 at 1080p.

### The hook's shots in a new order (3 Dec 2026, final v7)

His note on final v6, in full: "I like walking up to the woman with dog as the hook better than this one please switch order the don't speak
English girl".

What that became: the cold open starts on that walk-up, which had been the second shot. His own line about it stays straight after it, and the
pair who opened the video come third. The three pieces kept their lengths, so nothing after the seventh second moved: the same length, the same
chapters, and from there to the end the same mix to the sample. Four pieces rendered, one new mix, both encode passes. v1 to v6 untouched.

Claude's readings, to repeat:

- He can name one shot twice in a sentence: by what is seen in it (a dog on a lead) and by what is said in it. Look at the frames of every
  candidate before reading it as two people. The reply says in a line how it was read and what the other order would be.
- A line of his that reacts to a moment moves with the moment.
- When pieces swap places inside a stretch whose length does not change, what belongs to the place stays with the place (a music level that
  climbs shot by shot, the bars easing in on the first piece) and what belongs to the piece moves with it (its X, its pixel boxes, its
  captions). The first shot of a video carries no flash: take it off the piece that moves to the front and put one on the piece that moves back.
- Read the music plan for anchors on a piece that moves. The hook track was pinned to the first piece by its id and would have started
  four seconds late.
- Render the moved pieces and the first kept piece after them. That one came out byte for byte the same, which shows nothing lingers into it.
- Compare with the last version before the encode: the cut list (only the moved pieces differ), captions and cues (only inside the stretch),
  the tracking files (the same), the join check, the first twelve frames and each new cut frame by frame, and the mix (identical to the sample
  after the stretch).
- Both encode passes run again after a change of order: the first pass's statistics hold the old cut points.
- The new first frame is looked at once at full size, even when the shot has been in every version: it is now what people see first.
- The stranger's reply in the new first shot is quieter than his question, as in every version he approved. It was left as it was and put
  to him in one line as the thing to listen for.
- A piece that only changes its place in the list still renders to other bytes (the grain is seeded by the piece's number). Byte for byte
  is the test for a piece that kept its number, and frames looked at are the test for one that moved.
- The cheap exact check on the master: a checksum of every picture packet, against the last master. From the first kept piece to the end
  they were the same.
- The whole-file transcript came out different all the way down, with whole sentences missing, although the sound was the same to the sample
  after the first minute and a half. The model's windows shift when the start changes. A changed transcript is not changed sound: compare
  the sound, and count the word search of the last version for the stretches the model dropped this time.
- A reply read back one way under the hook music and another way where the same take plays clean later in the video. The clean one settles
  the caption.

### A key shot framed wrong (3 Dec 2026, final v8)

His note on final v7, in full: "The part you guys are gonna sell Millions is framed terribly it's a key part of video so fix it now".

What that became (`video/long_form_assembly/trip/window.py`, and the `pop` option in `mk_engine.py`): the take plays in three places (the
cold open, its own chapter, a callback at the proof), all cut from one vertical clip. All three were reframed, and so was the shot just
before it in the chapter, which has the same people and had the same fault. Both faces are in frame from the first frame of each shot to
the last. The same length, the same sound stream, and every other frame of the picture is the last version's, packet for packet. Six
pieces rendered, no new mix, both encode passes. v1 to v7 untouched.

The fault was Claude's. The window of each shot was set by hand and only ever looked at on its first frames. Six seconds later, on the
line he cares about, he was cut off at the mouth in the open, had no head in the chapter, and the counter panel sat on the stranger's face.

Claude's readings, to repeat:

- "Framed terribly" about a line: find every place that take plays (a hook, its chapter, a callback) and the shots either side of it
  with the same people. Fix them all in one version and say which.
- Look at every hand-set window on its last frames and on the line that matters, at full size, with every overlay drawn. People move:
  he rose fifty source rows in six seconds.
- Measure where the heads are with the face finder on the source frames (`window.py faces`, `ruler`). Hair starts well above a face
  box. The first guesses by eye were up to forty rows out.
- What makes a window smaller than it looks: letterbox bars (460 of the 608 rows show), a punch-in (a tenth off the height, and the
  sides come in), and the zoom a steadied shot carries on top of its push.
- A panel on a face is a framing fault as much as a cut-off head. Set the window so the heads sit below the panels in both top corners
  for as long as each panel is up, and check the frames where a panel fades as someone rises towards it.
- When the heads and the product cannot both fit under the panels, the heads win and the product is seen in the shot before. Say what
  went out of frame and what would bring it back (bars off that shot), as his call.
- A punch-in that pushes a head against the edge of the frame comes off. It drove no sound cue, so the mix did not change.
- Once a head is back in the frame, the stamp that pops in the middle of the frame lands on it. `opts={'pop': (x, y)}` puts that ask's
  stamp in the gap between the two panels.
- Do not run the side picker again after a reframe. It scores faces in the top 300 pixels only, and with the heads lower it falls back
  to the left corner, onto his hair. Keep the last version's sides and look at stills.
- A change of picture with no change of length needs `plan` and `track` only. Captions, cues, sides and steadying must come out byte
  for byte the same as the last version's files, the cut list may differ only in the options of the pieces meant, and the sound stream
  is the last version's, copied (same checksum).
- Diff the cut list script's output against the last version's before planning. A builder run without the title length setting gave
  the title another length without a word.
- A kept piece rendered again to other bytes although nothing in it had changed. Before blaming the engine, compare frames: no shift,
  no frame offset, a noise-like difference of a level or two. The film grain is picked by the piece's number, and that piece was last
  rendered when its number was one higher. Put the approved file back, so the packet check against the last master shows only the
  frames that were meant to change.
- Pull a frame by seeking half a frame early. A time rounded to four places lands one frame late on every third frame, and a check of
  the frames either side of a cut then shows the wrong side.
- When the disk is short, working files that can be made again go first (proxies and wavs of the raws, old option folders, old mix
  stems). Nothing in `video_out/` was touched.
- The reply opens with a before and after still of the line in each place it plays, says in a line what was wrong and that it was
  Claude's, then what changed and what did not.

### The promo reel again: the best line as the hook or the ending, and a story (4 Dec 2026)

His note, the day after the two test cuts went out: the stranger's line about selling millions "is The best line of Video And needs
to be in the reel Version as a hook ore ending", and "The videos needs to Have a beginning middle And end like a real story". The
fast cut he had been sent stopped that take one sentence before the line.

What that became (`video/long_form_assembly/trip/reel/reel_spec.story.example.py`, `cuts.py`, `mcrop.py`, and `mux`, `LIMIT` and `ABR`
in the engine): two cuts of about 27 seconds, built without a plan round. The first two files stay untouched.

- The line as the ending (Claude's pick, sent last): a walk-up and a no, his own words about a quick rejection, two more no's with
  the offer hidden, the crew's own words from the day that nobody would stop, then his recorded line that turns to the other job.
  The music stops dead, the stranger's score and the line play with nothing under them, and the hook track's hard entry lands on
  the cut after the line, on a held frame that says what the full video answers. Then the card.
- The line as the hook: the line first, cold. His recorded line in its own order (yes to one offer, no to the other), the no's,
  the crew's doubt, and the rest of that line as the ending over the hook track.

Claude's readings, to repeat:

- When he names the best line of a video, it goes in every cut made from that video, as the first or the last thing heard. Look
  at each cut already sent for it: a take trimmed one sentence short of the line is the fault he saw.
- "A beginning, middle and end": the ask, a run that gets worse (no after no, the doubt said out loud that day), a turn, a
  pay-off. A run of fast moments with a card at the end is a montage, not a story.
- Two jobs filmed on two days are never cut as one run. His own recorded words mark the change, nothing is ordered to look as if
  one led to the other, and the reply says which moments belong to which job.
- A reel that ends on a line: stop the music before the take, play the line dry, and put the track's hard entry on the cut after
  it. Measure the track's accents after its entry and put the held frame and the card on them.
- That entry is the loudest moment of the reel, so it is where the encoded sound overshoots. One file peaked at -0.3 dBFS at
  192k and not at 256k. Read the finished file's peak second by second, lower the limiter's ceiling, raise the bitrate, then mix
  and mux again. A new mix is a mux, never a render.
- Levels inside one take can be far apart: a quiet sentence, then a shout, five decibels between them. Measure sentence by
  sentence and bring each to his level.
- A shot keyed for a hidden print ends on its last key. When a line needs the shot longer, start it earlier. Keys with a tiny
  box mark the frames where the print is out of view: look at those frames once at full size.
- A hold panel that would sit on a head is made smaller and lower. A frozen frame is not zoomed to make room.
- A cut inside a line of big type sits where the type changes phrase. After the render, pull the frames either side of every
  such cut (`cuts.py`). One came four frames early and the old phrase faded on the new shot. The sheet at two frames a second
  had not shown it. It was fixed before anything was sent: the picture rendered again, and the sound stream's checksum showed
  the mix had not changed, so the sound checks stood.
- A caption that follows speech can stay up for a few frames after a cut made in the pause between two sentences. That is not
  the same fault: the cut is on the sound.
- A caption word that two speech models split on: test it on several cuts of the audio with three models, caption the majority,
  and look at how he phrases the same question in his other asks. The count goes in the notes.
- A black and white tail shot may show the people of an earlier ask as their take runs on. Nothing else repeats.
- When a cut opens on his back, name the frame that makes the better cover.
- The reply: where the line sits in each cut, the pick and why in a line, that the no's and the line come from two jobs, what
  is hidden, what runs over other pictures, and a caption for each cut with its music credit.
- Then he asked for the caption his own way (4 Dec 2026): "Give insta caption it was footage I sat on for a while", and "Link
  is in bio or search" his name "full video". Claude's reading: an Instagram caption opens on his own line about the footage
  and adds no reason he did not give. It sends people to the full video by the link in his bio or a search for his channel
  name, and keeps the card's comment word for as long as the card carries it. One caption that fits both cuts, in a box he can
  copy, with the music credit of each. Short paragraphs, never one sentence a line.

### After the upload: a public read while Studio is out of reach (4 Dec 2026)

His ask, the day after he uploaded a long form himself: "whys this last video not doing well is it improving can you work it out".

What was true: the video platform was still not on the analytics connector, no computer was attached, and his inbox held no mail from
the platform. What answered without him (`video/long_form_assembly/trip/public_read.py`): the channel's own RSS feed, which gives the
title, publish time, views, likes and published description of the last fifteen uploads; the video research tool's single video read,
which works on a long video's watch link although it says Shorts only, and was a view or two ahead of the feed; the same tool's
channel read for the channel id; the platform's public title endpoint. The thumbnail host was refused by the network policy and was
left alone.

Claude's readings, to repeat:

- Open with the public numbers: views and age in hours, beside the last long video's count at the same age from the notes. Say that
  it is the public counter and that Studio was not seen.
- "Is it improving" needs two readings. Log each one to a file in `video_out/`, schedule the next at the 24 hour mark and at the age
  of the last video's Studio read so the comparison is like for like, and say when the answer comes.
- First day views say how many people were shown it and how many clicked. They do not judge the edit: no blame and no credit for
  the cut until click-through and retention are in.
- Read the published description from the feed against the description file. A placeholder line Claude had put inside the copy
  block ("paste the link here") was live on the page. A link he has to add is fetched and written in before the file goes out (the
  feed has his other videos), or the instruction sits above the block, never inside it. Say plainly that the placeholder was Claude's.
- Check the page against the upload list and say what is missing, each with the text or the step: the link, the Short with its
  related video, the pinned comment.
- Two reads that give two titles mean a title test is running or the title was changed. Say which reads gave which, and do not guess.
- Compare his Shorts with his long videos on the same feed before calling a long video slow: the gap between them is the size of
  the audience problem, and it is the reason a Short that points at the long video is the first free lever.
- The Studio numbers are still asked for, the short way: the read-only brief as one block he pastes into the Claude extension in
  his own Chrome, written in his voice and ending with "give it back as one block I can copy", or on a phone two screenshots of
  the video's analytics (Reach and Engagement). One line each, no explanation of the product. That day Claude sent a session card
  instead of the block. He started it within two minutes, it opened in the cloud, and eight minutes went on nothing. Claude said
  so and sent the block.
- In the brief, the numbers that decide the answer come first (reach, then engagement), so a read that stops early still helps.
- One request to the feed a reading. A refusal from a host is not worked round.

Then, the same day: "can you fix all mistakes now via tools". What was true: nothing in a cloud session can write to his video page.
The analytics connector does list write actions for the video platform (a video's title, description, tags and visibility, an upload
from a public link up to 100 MB, replies to comments), but no account of his was on it and its free plan was full. It has no action
for a pinned comment, a thumbnail, an end screen or a Short's related video. Claude's readings, to repeat:

- Fix what is Claude's own first, with tools, and say so: the description file, every older copy of it, and the copy in his Drive.
  The Drive connector changes a file's details, never its content: make the corrected file beside the old one, compare its checksum
  with the local file, then put the old one in the bin.
- The page itself goes in one block for the Claude extension in his own Chrome: the exact line to replace and its replacement, what
  must not be touched, stop if a save would end a test, the comment to post and pin, then the numbers. Fixes first and the read
  after, so a run that stops early has still fixed the page. The Short is his to drop in: give its title and description above the block.
- A change to his channel's own words that he has not asked for in so many words goes in as one marked step he can delete before pasting.
- A title for a Short cut from two jobs on two days says "one offer, the other", never "then".
- Searching a folder of finished videos for a line of text reads every video. Search the text files only.

## Reels from one trip's footage: a held shot (8 Dec 2026)

His brief was a finished reel on one clip, him at a laptop on a balcony at sunset: his own line as the opening text "in the dark
space above the skyline", a client's results as screenshots over the middle, a loop, music, and "No logos, branded graphics,
sales CTAs or additional marketing copy". With it came a folder of clips from the trip and "maybe make me two different videos
from all of this footage both using balcony shot", one to "attract brands", one to "get a lot of views". Then: "Feel free to do
whatever is highest" leverage "and sway away from the prompt if necessary". Template: `video/held_shot_reel/`.

Claude got the second video wrong twice before anything went out:

- First it was built on the talk between him and the person filming. He said he did not want that audio: "it needs to be music".
- Then the viral cut opened on walk-ups from another trip, because his best shorts open on a walk-up. He saw it in the progress
  notes: "Why are you not using the sunset video as hook? Now you are using" the other trip's "stuff it's confusing why did I
  give u" these "files to not use them", "make me something else to choose from", "we need one value post showing results and
  then one post that's just gonna go viral". He also offered: "If you give me something to film a voiceover for I can also do
  that".

What went out, every frame from that trip and every reel opening on the sunset shot:

- The first reel: his line, three real screenshot crops landing on the beat, a loop with no join.
- A value post: a hook line, the same crops with a highlight on the key words of each, then three takeaways on frosted glass.
- Two viral versions to choose from: his line over the shot and nothing else (his brief as written), and Claude's pick, where
  his line stays up and a bracket line under it changes with each shot of the trip ("the office", "the commute", "the view").
- A voiceover script for the value post in the reply, as one block, with the three beats of the hook labelled.

Claude's readings, to repeat:

- The footage he gives for a job is the job. A clip from another trip goes in only when he asks for it. "Sway away from the
  prompt" was about how the edit is made, not which footage it uses or which shot opens it.
- The hook he wrote stays the hook on the cuts made for reach. Options change what follows it. The value post opened on the
  same shot with a line of Claude's own that sets up the client's message, and the reply said the line was Claude's.
- The voice of whoever is filming does not carry an edit on his page unless he asks for it.
- He reads the progress lines and the task label while a build runs. Say a change of direction to him in one line before
  building on it. A scrapped cut is moved out of the delivery folder at once, so it cannot be sent by mistake.
- "Something to choose from": one version that is his brief as written and one that is Claude's pick, sent together, the pick last.
- A value post built on a client's messages: the hook line has to be true of every card under it (a line about one weekend sat
  over a dashboard crop of the whole month, and was reworded), a dashboard crop carries its own date range, a remark about how
  long an ad has run stays in the client's own words on the real screenshot, and the takeaways are advice, never results.
- A total in a client's message that the dashboard rows on screen do not add up to rests on the message. Say so in the reply.
- A number he says on a call in the footage goes on screen only if a screenshot shows it. Tell him which one was left out.
- Screenshots that are not results (a contract chat) and a clip of him with someone who has not asked to be in the edit stay
  out, with one line in the reply.
- A bracket line gag names what the shot shows and claims nothing.
- The track he names cannot be laid in from the server. The cuts sit on its listed tempo, a free-licence track is baked in with
  its credit line, and the reply says how to swap it in the app (add the track there, pull the reel's own sound to zero).
- Three reels on one render queue (18, 6 and 9.6 seconds of picture) took eight minutes. He was told what was running every
  few minutes.
- The score's tempo ratio was fitted on a 12 second reel. On the 18 second one the snare ran 26 ms late by the end: under a
  frame, so it stayed. Fit the ratio on the length in use, and read the beat check to the last beat.
- A search of a finished file for tag words can hit the picture data by chance (three letters in 33 MB). See which part of
  the file the match sits in before calling it a tag.

### His notes on those reels, and a third on the shot with his back to the camera (8 Dec 2026)

His notes on the three, in one voice message: "we need at least 2 of them need to be different hooks", "have one of them where
it's the sunset" and "my back's facing and you can see the view", "a completely different concept to the other 2". The cut with
only his line was "just like 10 seconds of apparently" and had to go. The montage "was okay, but still, I feel like you can do
better". And "the music was shit". On the value post: "I really like it, but I don't like the music for it". He was adding a sound
of his own in the app and asked for "the beats of the notifications" to match it, with a screen recording of his editor. Minutes
later: "Forget number 1 I'm finished just give me My third video now".

What went out (`video/held_shot_reel/turn_reel.py`): one shot from the folder at half speed. A new hook line over the view as he
walks in, a line over his back, a line that lands as he turns round, and the last one as he points, on a frame held for under a
second. No music in the file.

Claude's readings, to repeat:

- His line over a held shot with nothing else is not a video to him. A cut for reach needs something to happen in it.
- A fresh concept means a new hook as well, and the lines get their meaning from what he does in the shot. Look through the
  trip's clips for the picture he describes before writing anything: it was there.
- When he says he is finished with one video, stop work on it in one line and send the one he is waiting for. A request he
  takes back in his next message (a caption) is not answered.
- "My third video" was read as the one he had not seen yet, not the third file of the last delivery. The reply named it.
- Music from a library has now missed on every job. A reel for his feed goes out with no music unless he asks for some, and
  the reply says so: he adds a sound in the app, and had done that on the value post before being told how. Lines that land
  on the action fit any sound.
- A sound he names can be read from a screen recording of his editor (`onsets.py` for the note onsets and the pulse,
  `recmap.py` for the frame each card appears in, which maps the recording onto the reel). That recording showed a project
  twice the reel's length: the app was playing the reel at half speed. It held eight seconds of the song, so later beats
  would have been worked out from the tempo. Say both.
- A clip filmed at 60 frames a second runs at half speed with one source frame for each reel frame. Measure the shake before
  writing a stabiliser (`track.py`): with the pans taken out this clip moved under half a pixel a frame at the reel's size,
  so nothing was steadied and the camera path was never used.
- The frame held at the end is picked on close crops of his face, frame by frame. The first pick froze a blink. Four frames
  later his eyes were open and on the camera.
- The build was one script and a 36 second render. When he is waiting, the file card goes first with a two line caption,
  then the reply.

### The third reel again: an ending that means something (8 Dec 2026)

His note on the reel with the turn and the point. The first half "is good. I like how it sets it up", but the turnaround
"makes no bloody sense. It isn't profound. It isn't thought-provoking. It isn't cool. It doesn't tell a story. We need all
these things." He wanted "a really strong hook", then a middle that is "some sort of hook, some sort of analogy, something
profound that's really going to make people think", something to "make them watch the whole video" and "watch the video
again". "You've got my whole story", "this is really weak". And: "Feel free to use other footage", "even if you need to
use a street interview in there to make it make sense, or me in a call".

What went out (`video/held_shot_reel/story_reel.py`, 17 seconds, no music in the file): the set-up he liked, untouched.
Then two real walk-pasts from a street shoot in black and white at half speed, a line that turns it on the viewer (they do
the same to every ad they scroll past), three people who stopped in colour, why brands hire him over the held balcony shot,
and on the turn the point of it all (people trust strangers before ads, which is why they read the reviews first). The
last line is the first half of a sentence that the opening line finishes.

While it was being built he read in the progress lines that the print on his T-shirt was being painted out of the street
shots: "Why are you deleting the branding on t shirt you are doing things that take a long time for no fucking reason I did
not ask". Claude had been keying it out frame by frame because an earlier promo reel hid that offer. It stopped, rendered
with the T-shirt as filmed, and the reply said in one line that the print can be read.

Claude's readings, to repeat:

- A gesture is not an ending. A line that only names what he does in the shot says nothing. Each line moves a thought on:
  who he is, what happens to him, where the viewer does the same, the turn, why it matters to someone who buys ads.
- The middle is where the viewer finds themselves in it. An analogy from their own life is what he means by
  thought-provoking.
- A loop needs a reason: the last line is an unfinished sentence and the first line finishes it.
- "Feel free to use other footage" lifts the rule about a job's footage for that edit only. The shot he gave still opens
  and closes it, and the reply says where every other shot came from.
- People who walk past go black and white at half speed. People who stop stay in colour at real speed. Nobody's words are
  captioned, so no stranger's words are made up.
- Clean-up he has not asked for is not done on his own feed. What he wears stays as filmed. Hiding that print was
  Claude's call on one promo reel, and he has now said no to it on another: it is not a standing rule. If something on
  screen looks like a risk, say it in one line, keep building, and let him decide.
- When he is waiting on one file, the order is the cut, the stills, the render, the check, the card. Anything else is
  offered after, in a line. Two fixes he never asked for (a paint-out, then a better paint-out) cost him the wait.
- An export of edited clips can hold repeated frames of its own. Check the source before chasing one in the reel.

## Clips from call recordings (8 to 9 Dec 2026)

His brief, left to run overnight: one long file of him on calls, and "I want a few videos out of this". It changed as he
spoke. One video, then two (one "brand facing, like middle of funnel", one that has "just got to go for reach", "maybe
storytelling, inspiring", "maybe origin story"), then "Let's do 6 videos, if possible, out of this. 3 hooks for each video",
"If you don't think you can get 6 videos out of it, just do 3". Why calls: "a lot of my calls are doing well on LinkedIn".
The look: "square or widescreen, so it looks cinematic", "I don't want to go heavy on the editing", "This looks like a good
editor did it", "not like cringy and too much to watch". The channels: "1 cut for LinkedIn, 1 cut for Reels. That's probably
more engaging, more like edit heavy. And then one for Twitter". On b-roll: "don't just find the last few things that we've
been working on", "search keywords", "scan the whole of the Google Drive". The goal: "We need at least 1 video that really
pops off. It needs to either get a client or it needs to go viral". And: "Spend as much time as you need on it. I'm going to
leave this to go overnight", "Probably you're going to get some revisions".

What went out (template `video/call_clips/`): six videos and a short bonus reel, each in three hooks, each as a square and a
vertical. 42 files, a caption for each video, and a private notes file in `video_out/`.

Claude's readings, to repeat:

- An overnight brief replaces the plan round. Say the reading in two lines, build, and let him wake to files. When a brief
  changes its mind as it goes, the last instruction stands (six if the footage carries six, three if not).
- The square is for LinkedIn and X, the vertical for Reels. Every video went out in both, with a pick for each channel. The
  vertical was the same cut framed closer with the type mid-frame, not the heavier Reels edit he floated. The reply said so
  plainly and offered it as the next pass.
- "Square or widescreen" was read as a plain 1080x1080 square. The square inside a portrait canvas (his ask of 27 Nov) is
  a short render: say so in a line.
- Pick the videos by what a buyer wants answered: a question a brand asked on the call and his honest answer, proof, how
  the work is done, who does it. One story for reach. A funny aside made a short bonus reel.
- A hook is another order of the same pieces under its own headline, so every hook is his own words from the call. Give
  each hook's headline and first spoken line in the reply, with the three beats named.
- Out of every call clip: prices, package sizes, what a client paid, the prospect's brand, product and people, a
  competitor's name, loose figures he cannot screenshot, and lines about faking. The other speaker is a role label, their
  words on glass and a disguised voice.
- One thing went in for him to decide: an admission of his that is already public in a press feature, kept because the
  video is his honest answer to that exact question. It went first in the list of his calls.
- A figure he says on a call goes on screen from his own screenshot only. Read it at full size: both real figures were
  above the round number he says, so nothing was rounded up. The card is the real crop with its date range, the client is
  unnamed, the word is "spend", and the reply says the figure is not in the proof file yet. A label on the card that
  disagrees with his words (a count of ads) is told to him.
- B-roll from years of footage: search Drive by keyword, as he asked, and the right clips turn up. What stopped the job
  was how they were looked at. Frame strips read over the network from dozens of files used up the account's download
  allowance in one evening, and nothing more could be fetched that night. Fetch a whole small file once, keep it, and look
  at it on the server. When the allowance is gone, stills cached before the lock are all there is: open the reply with it,
  say it was Claude's doing, and name the files he could drop in the chat.
- Many of the best matches were private files. A share call on one was refused by the permission system, so no sharing
  was changed on that job, and only files already open by link were used. The reply lists the private files that would
  have been the exact picture.
- A walk-up that opens a reel is the shot with both people in frame. His stock line from the call over walk-ups from a
  shoot is sound over other pictures: say so.
- Many files: one video a message, six cards, the alternates first and the pick last, then the two that matter most
  again at the bottom. Sent without an alert while he sleeps. The captions go in the reply in boxes he can copy.
- The server restarted near the end and delivered his brief a second time. It got one line, and nothing was rebuilt.

Faults the checks caught, to look for again (detail in the template's README):

- A head under the headline panel in five b-roll shots, seen only on the finished files. The call footage had been framed
  for the headline, the b-roll had not. Scan every spec for b-roll inside a headline's time and frame each shot for that
  shape and hook.
- The glass panel hides hair. Two first fixes moved a head only half far enough, because its top had been behind the panel.
- A doubled word that read as one in the transcript. It was heard on the readback of the finished sound and cut at the pause.
- A b-roll source taken for wide that was vertical. Probe the file before choosing how to move the window.

### A note on one call video: the result goes back in (9 Dec 2026)

His note the morning after, on the video about a client's sale weekend: he starts on what the client put behind each
ad "and then it doesn't say where I say" the return and what they made; "Even if I don't say this in the call, can you
just show this with an animation?"; then the cut goes on to "what I'll do is, I'll do this, I'll do that", and "this
should just be about the results in this one".

What was true: he does say the result on the call. Claude had cut it because the spoken figures are rounder than the
screenshot, and had filled the video with how the work is done.

What that became (`G.result` and `over` in `video/call_clips/`): his own words about the result back in, and with them
the real crop of his screenshot, its cells highlighted, and the exact total counting up to land on the word he says
it on. The lines about how the work is done came out of all three hooks. Only that video was rebuilt: six files as
v2, v1 kept.

Claude's readings, to repeat:

- A result he says loosely is never a reason to cut the result. His words stay, the screen carries the exact figures
  from his screenshot, and the reply says where the two differ (a rounder number, another currency).
- "Even if I don't say this, show it" lifts rule 3 for that result only. The figures on the card are cells of his
  screenshot or the exact sum of two of them. Nothing else unsaid goes on screen.
- A proof video carries no process. How the work is done is another video.
- Before agreeing that a line is not on the call, search the transcript. It was there.
- Never show one cell times another as a sum. A dashboard rounds its ratios, so spend times the return shown does
  not give the value in the next cell. Show the cells and add only what adds exactly.
- A rounder version of the same result said a second earlier, a remark about how long an ad has run and a count of
  days that disagrees with the screenshot's date range stay out. Say which in the reply.
- A card that ends a video holds under the end card as it arrives. Plain footage flashed between the two on the
  first render, and it was seen on the finished file's sheet, not on the stills.
- The figures on a card like this are not in the proof file until he adds them: say so every time.
- A note on one video is that video's next version. The other videos and the last version stay as they are.

## A street interview for his own feed (9 Dec 2026)

His ask, with three Drive links and a screenshot of a client's brief: "I need some street interviews to post", from an
older shoot where he "got a bunch of rejections", "this could be made into one good video for sure". Then: "This is a job
but it can be shown as organic", it must not look like an ad "or even mention" the client, "have it super top of" funnel
"and viral worthy", "have first hook me walking up to" the "guy who rejects me then a bunch of nos after", "this has to
retain viewers until the very end". About an hour and a half in: "Where is it?"

What went out (template `video/street_interview_reel/`, 45 seconds, vertical, one hook): his walk-up and a no, two more
no's with an X each, the yes with a tick, a second of the pay-off in big pixels with "coming up", how it works, the wait
as a loading bar that fills to the two numbers he says, the pay-off shown clear, the reaction, and the pay-off's own last
line to close. The client is never heard, shown or written. No logo, link, end card or music.

Claude's readings, to repeat:

- "Make this" with the hook named is go. No plan round.
- It took about five hours, and most of that was a new engine written and tested before the raw was cut. For a new
  format, cut the first version on the nearest engine that exists and send it inside two hours. The template comes
  after the video, not before it.
- "A job shown as organic": the client stays out of the video and the caption. Their brief is data for the cut (the
  question, the pay-off). Its link and its script lines stay off the screen. Transcribe the finished file with two
  speech models and search it with a private word list for the brand and the product.
- The clip the video builds up to was made on the shoot and came from him. Rule 4 is about b-roll: this clip is the
  subject, it carries a small chip saying what it is, and Claude generates nothing.
- Held to the end: the pay-off is teased once, a second after the yes, the wait is a loading bar on the numbers he
  says, and the video ends on the pay-off, not on a card.
- A walk-up where his back is to the camera while he asks: the picture can run a little ahead of the sound, so both
  people are in the first frame. A line that ends after he has left the frame finishes over the next walk-up, again on
  his back. Say both in the reply. Every answer is in sync.
- A no said off camera does not open a piece. Start on the words where both people are in frame.
- The top panel sat on both heads in two shots. It now comes and goes (`title_wins`): down while heads sit under it,
  back just before the tick, so the tick has a box to fly to. Look at the stills sheet tile by tile for this.
- Read every piece's stretch of the raw with several speech models, in short windows, before the first render. The
  whole-file transcript had two words nobody says, missed a second "no", an "and" and a "Right", and had one word
  wrong in a line of his. Three renders went on captions that a read before the first would have caught.
- A word that is said and should not be captioned (a stray "and") is aligned and hidden: `{and}` in the piece's text.
- A clip shorter than its slot is held on its last frame (`freeze`). Run past its end, the frames are black.
- The pay-off clip came with two sets of captions burned in. The tease runs at half speed from before they start. The
  reply says so and asks for a clean export.
- When a second render has the same mix (same checksum), the sound checks of the first stand. Say only what was run.
- A large screen recording in the same message was not fetched: the Drive allowance is short and the cut did not need
  it. Say so in the reply that day.
- One cached speech model had no weights (large-v3). Check what loads before planning a read with three models.
- The caption opens on what he did, holds the result back and ends on a question. Short paragraphs, no brand.

### His notes on that cut: plain, captions only (9 Dec 2026, v2)

His notes on the first cut, in one message with a link to a reel of the same shoot on his company page: "No the cut
looks fake", "don't show the part where it's saying it's taking long", "while that is loading maybe answer general
questions", "it must show her" giving the two things the pay-off is made from, "Have only the captions also it needs
to look like organic at first", and of the reference, "you can make it much better".

What went out (75 seconds against 45, v1 kept, `spec.plain.example.py` and `wtb.py` in the template): his walk-up and
a no, two more no's, his come-back to one of them, her view, the yes, how it works in his words, the two things she
gives on camera, a general question and her answers where the wait was, then the pay-off cut against her two
reactions, ending on the pay-off's own last line. Captions and nothing else.

Claude's readings, to repeat:

- On his own feed an organic street interview carries captions and nothing else unless he asks. A panel, stamps, a
  counter, black and white, a pixel tease, a "coming up" tag and a loading bar made the first cut read as an ad, and
  as fake. "Only the captions" took the chip off the clip too: his own words in the take before it say what it is.
- "Looks fake" is about sync as much as graphics. No picture run ahead of its sound, no line finished over another
  shot, one take where a take exists. The first frame was him alone and the stranger walked in inside the first
  second: the reply said that this is the cost of keeping the walk-up in sync.
- The process is the story. Show what the stranger gives and him taking it, then the result: it is what makes the
  pay-off believable.
- A wait is never shown as a wait. Conversation goes there: a general question and the answers.
- A reference link from a site the server cannot open: read what the research tool gives (whose page, the caption,
  the length), build to the shape he describes, and say in the reply that it was not watched. Strip the tracking part
  of a link he pastes before it goes to any tool.
- Read the transcript either side of an exchange already picked. The best general question was the unbroken
  continuation of a take already in the cut.
- Who is speaking: look at frames (where the mic points, whose mouth moves). A pitch tracker on street sound could
  not tell the two voices apart.
- With the panel gone, each shot is zoomed so the captions sit on bodies, never on a head. A full-face close-up has
  no room for a caption: an inserted clip with its own captions burned in plays as the file is, and the reply asks for
  a clean export.
- A long take holds with slow punch-ins on a word, not with cuts.
- When the readback hears a word at the start of a piece that the caption lacks, caption it. When it mishears the
  first word of a sentence, the cut starts inside the sentence: start on the silence before it.
- End a take before the camera swings off the two people.
- Pieces cut from an inserted clip: find that clip's own shot changes first and start each piece a frame after one.
  A piece that started a tenth of a second early flashed three frames of the shot before. It showed on the sheet of
  the finished file only because a tile happened to land on it: pull the frames either side of every cut into an
  inserted clip.
- A background job is given as a plain command chain. Wrapped in brackets with an ampersand it died with the shell
  and left empty logs. A file is never rendered over while a readback is reading it: that readback is thrown away.
- The card and the caption went first, the notes after. He was waiting on one file.

### His note on the plain cut: shorter (9 Dec 2026, v3)

His note on the plain cut, in full: "Hmm this is too long make it shorter and snappy and cut out dead space.. make it as
short and snappy as you can whilst showing everything necessary".

What went out (39 seconds against 75, sent 25 minutes after the note, v1 and v2 kept, `spec.short.example.py` and
`cutpairs.py` in the template): the same story in the same order, one short beat for each step. Captions and nothing
else, every piece in sync with its own picture.

Claude's readings, to repeat:

- "Too long" about a cut whose steps he asked for by name: every step stays (the walk-up and the no, more no's, the
  yes, how it works, what the stranger gives on camera, one general question, the pay-off, the reactions) and each
  gets one short beat. Nothing is reordered and nothing new goes in.
- What comes out first: a second telling of a question already heard in the hook (only its tail stays before the yes),
  all but the best sentence of a long answer, a lead-in to a line, an opinion question the story does not need, the
  wait before an answer, the seconds of an inserted clip before its line, and any shot nobody speaks in.
- "Dead space" is silence and filler. A pause under about half a second inside a sentence stays.
- Jump cuts inside one take are right for this when the zoom changes clearly between the pieces (wide, tight, wide).
- A shot with no words has nothing to level on. The engine levelled every piece on its own, so a silent shot of the
  inserted clip had gone out in the 75 second cut with its noise at voice level. It was found while building the short
  cut, told to him in one line of the reply as Claude's fault, and fixed in the engine: a wordless piece now takes the
  gain of the nearest spoken piece of its source. Measure the level of every piece in the mix, wordless ones too.
- Every new edge goes on a measured dip, and every piece is read back from the mixed wav with two models before the
  render. A read window that starts on the tail of the piece before adds a word that is not there.
- A piece of an inserted clip opens on a frame with the eyes open and on the camera.
- A take that ends as he walks out of the frame on its last word: the cut lands on his exit. Trace the last word
  before trimming it: its last consonant ran 0.2 s past the vowel, so nothing could come off.
- The mixer's peak line is for its mono file. The finished file carries the same sound on two channels, each 3 dB lower.
  Compare a finished file with the last finished file. Claude nearly wrote down a louder peak that was not there.
- The reply: the card first, then the length against the last version, what is still in, what came out as a list, what
  could still go with its seconds and a recommendation to keep it, and the caption again in a box.

### His fixed look for street interviews (10 Dec 2026)

His message the morning after the short cut, in full: "Remember this edit style" with a link to his own posted reel, and
"Don't keep Changing it". The reel was Part 2 of the LimeWire New York series, cut on 27 Nov 2026 with `video/counter_reel/`:
captions on a dark plate with the word being said on a yellow block, a white headline pill with a yellow key word and a
bracket line through the hook, a red X with a red edge flash on each no, emoji stickers on reactions, a location tag, a
thin yellow progress bar (taken out on 12 Dec 2026, when he said never again). The look is written down to the pixel in `.claude/skills/street-interview-edit/SKILL.md`.

Claude's readings, to repeat:

- Each street interview reel since that series had come out in a new look: glass panels, a row of boxes in a panel,
  captions with no plate. That is what "don't keep changing it" is about. The look is fixed. A change is made only when
  he asks for one, and then it is written into the skill the same day.
- It replaces the reading above that an organic street interview carries captions and nothing else. His note "Have only
  the captions" was about the panel, stamps, loading bar and chips of a first cut. The pill, the X and the stickers of
  this look are his own style, and he pointed at them.
- The cut still follows the notes above: sound first, every piece in sync, the walk-up and the no's first, the process,
  the pay-off held to the end, short and snappy. Only the look is new.
- The reel he pointed at had a quiet tension bed made in code. Reels for his own feed go out with no music since 8 Dec
  2026, so the bed stays out, the X and the stickers keep their effects, and the reply offers the bed in one line.
- His message answered the last cut of a job in hand, so that cut was given the look as its next version, said in one
  line before the build.
- The tracking part of the link he pasted was taken off before the link went to any tool.

## Trial reels on Instagram, posted for him (10 Dec 2026)

His ask, in three messages: "i need some kinda automation now for isntagram reels.. i am generating a bunch of reels here all the
time but it gets very confusing", "upload trial rells 3 x a day on here without my hands"; then, once the account was connected,
"upload my first trial rell now and make sure you go through every single one and keep scaling this starting from 3 a day and then
improving", "you can create videos there and upload", "scaling gradually so i dont get banened".

How it runs (the Upload-Post connector, his personal Instagram on its default profile):

- A file goes up from the server in three calls: `create_media_upload`, a PUT of the file to the storage link it returns (reachable
  with no change to the environment), then `complete_media_upload`. The media link it gives goes into `upload_video`. A free plan
  holds three staging uploads open at a time: stage in threes.
- Every post: `instagramMediaType` REELS, `instagramShareMode` TRIAL_REELS_SHARE_TO_FOLLOWERS_IF_LIKED, and a `scheduledDate` with
  the timezone Europe/London. A scheduled post is held by the scheduler and does not need this server. A reel that is only on the
  server is lost with the session: load the backlog into the scheduler as soon as the plan allows it.
- A scheduled post counts against the monthly allowance when it is queued, not when it goes out. Read the allowance first
  (`get_account_info`) and keep one upload spare for a retry. A free plan's allowance can run out on the first day of queuing: say
  so in the first lines of the reply, with the upgrade link the connector gives.
- Instagram's API does not say whether a reel went out as a trial. The queue (`list_scheduled`) shows the share mode. Ask him once
  to check that the first one is not on his grid.

The ramp, Claude's reading of "gradually": three a day in the first week, at about 12:00, 17:00 and 21:00 UK, a few minutes off the
hour; four a day from the second week and five from the third, only if nothing failed and Instagram sent no warning; never more than
five a day on top of his own posts. A failure or a warning stops the queue and opens the next reply.

The ramp is lifted (18 Dec 2026). Another of his sessions had put the queue on an hourly grid (eight to twelve trials a day), and Claude
asked whether to thin it to five a day and pull a client's five cuts booked on one day. His answer: "No I wanna keep posting more and
constantly push content especially my work for brands and ads for my own service". Claude's readings, to repeat:

- No daily cap. Keep the queue at least three days ahead at the pace already in it (about eight to eleven a day), filled from the backlog.
- First in line: his work for brands (finished ads, client or spec) and ads for his own service. Client work goes in on his word; the
  client's name stays in the caption only where it is already on screen.
- The hooks of one video may share a day. Spread them where the queue allows, so the test still compares like with like.
- At least ten trial reels a day, every day (his word, 28 Dec 2026: "Non negotiable is at least 10 trial reels a day"). When the stock runs short, say so in the first line with the count missing for each day, and ask for raws.
- Everything goes out as a trial first (his word, 1 Jan 2027: "everything goes to trial reels now and only goes main feed if it gets over 1-2k"). Nothing is booked to the main feed unless his own words ask for that post. He had queued feed reels by mistake twice ("they all need to go as trial reels, not on the main feed"): a feed reel found in the queue is rebooked as a trial at the same time with the same caption from its own media link, checked in the queue, and only then is the feed original cancelled. The scheduler cannot change a post's share mode in place.
- The Europe animation video (`Europe-Drop.mp4` in his Drive) is never queued, scheduled or uploaded anywhere (his words, 2 Jan 2027: "It's just Europe animation video I don't wanna upload"). The Europe street compilations are fine: shown one that was already booked, he said "those are alright". When a rule about a video arrives from another session, show him the file that is booked before cancelling anything.
- After a worker restart in the middle of queue changes, read each job back by its id before repeating a call: a cancel had not run, and a second booking would have doubled a post.
- HyperFrames clips written with a start and a duration at four decimals can round past the next clip's start: one frame showed two captions. End every clip 2 ms early, and look at the first frame of each caption on the finished file.
- Still true: a failure or a warning from Instagram stops new bookings and opens the next reply. Never a reel already posted, never the
  same file twice, every file checked before it is queued.

What goes in:

- Finished cuts he has been sent. Never a reel he has already posted: read his recent posts (`get_media`) and match by caption and
  length. He posts most days, so check the last few weeks, not only the last post.
- Never the same file twice. The hooks of one video go out on different days where the queue allows it (a shared day is fine
  since 18 Dec), in the same slot, so their numbers compare like with like.
- The caption is the job's caption with its first line matched to the hook, ending "#explore" as his own posts do. Nothing goes in
  it that the caption file does not say.
- Out: cuts he called weak, older versions, anything held for his word (client work goes in since 18 Dec, see above). A folder of finished
  videos is checked file by file (his posts, frames, a transcript against the private word list, links) before anything from it is
  queued. Files in his Drive go a few a day, never whole folders (the download allowance).
- A reel Claude makes for the queue is sent in chat first and waits a day before its slot, so he can say hold.

Improving: after two to three days, read each trial's numbers (`get_post_analytics`: views, reach, average watch time, skip rate,
shares, saves), rank the hooks of each video, and cut the next videos on the winners.

A daily check-in into the session does the round: what went out, the numbers, the queue two days ahead, a few files from Drive, and
a report of five lines. The queue log with its ids lives in `video_out/`. His handle, post ids and numbers never go in this file.

Two sessions, one queue (22 Dec 2026). Another of his sessions runs its own round on the same queue. Read the live queue again straight
before booking, book only into free slots, leave that session's bookings where they are unless his own words say otherwise, and tell it
in one message what was booked. Before booking a cut, check the queue for another cut of the same raw: the other session had three.
A hook that takes off (the ship sprint, first day) is a reason to hold its other hooks back some days, put to him as one question.

What the trial numbers said, and his word on it (21 Dec 2026): "Make sure we do street interview hooks now I feel like we are uploading
stuff that I'd known to" fail, "you have data what works now correct everything". Every trial posted since 10 Dec was read (the figures are in
the queue log, never here). Claude's readings, to repeat:

- Only one format clears the bar on trials: a street interview that opens on the question, the walk-up or a stranger's reaction, full frame.
  Text and history explainers, proof slides, call clips and street footage set inside a card all sat at the floor with most viewers skipping.
  Those formats stay out of the trial queue, whichever session made them. A queued one is cancelled and logged with its caption.
- Him talking to camera and outtakes sit between the two. One goes in as a test, never a run of them.
- A second or third hook of a video that has already gone out often gets no distribution at all, most of all on the same day. Hooks of one
  video go days apart, and a zero is read as a duplicate before it is read as a bad hook.
- A recut of a video that already did well elsewhere (his ship sprint from TikTok) is worth a slot: read it first each morning.
- "Correct everything" covers jobs another of his sessions booked. Feed reels (not trials) are left alone.

Swearing and edgy moments stay in (21 Dec 2026). His words: "don't be scared to include swearing or moments that are like a little bit not safe
for work", "I don't want you to kill content", "some of our most viral moments aren't brand friendly, so don't always cut these moments out".
Claude's reading: on his own feed and in the trial queue a swear or a rude joke plays as filmed, with no bleep and no hold for his word, and a
finished ad held back for one goes in. A client's own notes still decide client deliveries (the bleep on the 11 Dec batch was that client's
set). Still out: the private word list, claims that cannot stand, and anyone who says on camera they should not be in a video.

Meme lines on his b-roll (21 Dec 2026): a stranger does not "nail it". His words: "They can't nail it if it's an organic reaction", it is "when
you speak to the right person". A line about a good answer is about finding the right person, never about a performance.

The same afternoon he asked for the schedule "day by day" and for a test of each style: "a call video, me in a call, like
speaking to a client", "a street interview", and "a B-roll with some text over it that gives some sort of value", with "actual
music rather than generated music that's actually on Instagram", "not just fucking shit, AI generated shit". Claude's readings:

- One of each format a day, the slot order rotating so no format always gets the best time. In the second week a fourth slot goes
  to the format that leads at the first read of the numbers.
- Music on anything for his feed is a real track, never one made in code or by AI. Instagram's API cannot attach a song from
  Instagram's own library (`instagramAudioName` only names the reel's own sound), and a chart song baked into a file risks a mute,
  a takedown and a copyright strike. So the b-roll format carries a licensed track he picked by ear, or someone posts that reel
  from his phone with a trending sound. Calls and street interviews run on voice and natural sound.
- A b-roll value reel is his own trip footage with advice lines, and any number on it is a real screenshot from the proof page.
- The schedule goes in the reply a line a day, with the stock of each format, and the questions numbered at the end.

## A doodle explainer from a reference reel (12 Dec 2026)

He sent a reel he liked (a creator explaining a product over crumpled paper with hand-drawn line art, a two-line headline per
beat, pixel-font labels, stamps, and an anime character popping up in the corner) and asked for his origin story "with this
style using animations and characters the same way". He said it would run as another trial. Engine: `video/doodle_explainer/`.

His note on the first look, in full: "i like it but dont use hearts and gay anime face just use me as character but not anime
theme its not my style something more masculine but not corny and keep my brand colours still". Claude's readings, to repeat:

- Take the reference's structure and motion (paper, line art drawing on with the words, a headline each beat, labels, stamps,
  his real clips as taped photos), never its palette or its character. The accent is his yellow `#FCEF00` with near black
  `#111114` and white. Yellow strokes on light paper get a dark edge under them so they read.
- His character is him as a flat editorial cartoon: small eyes, thick brows, a squarer jaw, his cap, hoodie and T-shirt.
  No anime eyes, blush, hearts, sparkles, sweat drops, kaomoji or "!" marks. Expression lives in the brows and mouth.
- The end card is his type (Anton), not a rounded font.
- The reel's audio is the last approved cut's sound, untouched, and the new picture is timed to its word frames.
- The frame pipe from the browser must give exactly the cut's frame count. The first render through an MJPEG pipe lost four
  frames (1161 of 1165), which would have drifted the sound. A PNG pipe with `-fps_mode passthrough` gave 1165. Count the
  frames of every render.

## Casual POV reels for his feed: text that looks typed in the app (21 Dec 2026)

He sent two phone clips of one gag (he repeats a phrase, the person filming does not get it) for a trial reel. Two reels went
out with soft-shadow type. His note, in full: "Maybe have as one video and I think the text is shit make it insta native fonts etc".
Tool: `video/held_shot_reel/native_reel.py`. Claude's readings, to repeat:

- A casual POV or meme reel wears the app's own text look, not designed type: a rounded box behind each line, the boxes of a
  block merged into one shape, black on white, text that pops on and off with no fade or rise. A second speaker gets another
  box colour. His fixed street interview look and the minimal style are for edits, not for these.
- Two short examples of one joke are one video, the one that opens on talking first and the best punchline last.
- The hook box comes off while a landmark is being revealed under it and returns on the next clip, off his head and off a statue.
- Transcribe a clip before calling it b-roll: the first of these was taken for a wordless street shot.

## Heavy edits win: new reels are built in HyperFrames (21 Dec 2026)

He sent a raw of his girlfriend asking him questions while he shadowboxed in a palace garden, and asked for funny hooks with
cutbacks to the boxing. A first build went out of the plain cutter with app-style text boxes. He saw the captions in the
progress lines: "I feel like you're not using all the proper GitHub stuff, because this editing is shit. This is super basic.
From what I'm seeing on the captions so far, looks fucking shit." The same hour: "I did a test before, and the over-edited
version works best. The engaging, super good motion graphics. Basically, heavy style editing works better than not." He also
asked for a check that every repo he saved is really installed here. Claude's readings, to repeat:

- A new talking reel for his feed gets the heavy edit by default: him cut out with big type behind him, word-pop captions
  with the key words in big condensed yellow, a graphic card on each idea (a line that rises or falls on the word), punch-ins
  on the punchlines, cutbacks, light effects. The app-box look stays for the casual POV gags he asked it for, and his fixed
  street interview look does not change.
- Build it with the HyperFrames skill, not a hand-rolled ffmpeg text pass. The sound cut comes first and is settled (rule 10),
  the base picture is cut to whole frames with no text, and HyperFrames lays everything over it from one generator script
  (`video/held_shot_reel/hf_intro_post.py` is a short worked example on a held shot: lines in the dark band above the skyline,
  a count-up that lands on the figure, an arrow drawn to the laptop).
- Send stills of the new look as soon as they exist. He judges from the progress lines, so a look he will hate must not be
  the first thing he sees.
- When he asks for an intro or comment-bait post ("who I am", "wanting to connect", "asking what they're building"): one held
  shot of his, the lines in the dark of the frame, the question last, and the post text for X in the reply.

What the build taught (HyperFrames CLI 0.10.58 on this server):

- Run it as `node .claude/skills/hyperframes/scripts/plugin-cli.mjs <command>` from inside the project folder. `check --json`,
  `snapshot --no-end -o <dir> --at t1,t2`, `render -o <file> --crf 17 --workers 3`, `remove-background <in> -o <out.webm>`
  (about 0.7 s a frame on the CPU). A 36 second 1080x1920 render takes about three minutes.
- The GSAP CDN is not allowed in the environment: take `gsap` from npm (`npm pack gsap@3.15.0`) and reference the file in
  `assets/`. The usage beacon is not run (his details stay off outside services), and the reply says so once.
- Word pops written as `fromTo` need `immediateRender:false`, or every later word sits at its start size and the line collides.
- A caption group starts 40 ms before its first word. End each group where the next one starts, or one frame shows two
  captions on top of each other. A group whose first word sits on a cut starts on the cut frame, not a frame before it.
- `text-wrap: balance` on the caption stops a two-line caption leaving one word alone on the second line.
- Read the finished file's sound back with two models again even when the sound cut was read back before: the caption word
  "when" was "where" on nine of ten reads.
- The render's sound comes out about 1.5 dB under target with its peak at the limit: lift it through a limiter in the remux.
- Type behind him is laid out per shot on stills: a word behind his body is a hidden word. The pill, captions and cards are
  checked on a sheet of the finished file at two frames a second, and every cut on the frames either side.
- The disk filled during a snapshot. What went, to make room: an aligner model that can be downloaded again and working proxies
  of a finished client job whose raws are on his Drive. Finals in `video_out/` were not touched, and he was told.
- What is installed and what is only a skill file is worth knowing before promising a tool: HyperFrames runs here, Blender's
  `bpy` and the speech models are present, Remotion and the AI music, AI sound, gaze correction and stock b-roll tools are
  skill files only and install on first use.

## Delivery

- Rendered MP4 into `video_out/` (git-ignored), named `<topic>_<style>_v<N>.mp4`, sent with the file tool.
- A draft of a long edit goes in chat as a 720p review copy (a 160 MB file went through on 29 Nov 2026), with the
  1080p file kept in `video_out/` and the script and cut list sent as files.
- The file tool says its limit is 500 MiB, but on 29 Nov 2026 a 460 MiB file was refused and a 381 MiB one went through. A final
  over that (a ten minute 1080p master was 702 MiB) goes as a two-pass 1080p copy of about 380 MiB with the same audio (the first
  pass can be reused for a second size), and the reply says the larger master stays in `video_out/`.
- Portrait 1080x1920 for reels. For LinkedIn and X he wants a square edit placed inside a 1080x1920 canvas
  (27 Nov 2026): headline above, link below, everything that matters inside the centre 4:5 so feed crops keep it.
- If the location is the point of the video, show it off: sharp, bright, as little text over it as possible.
- Every finished video stays in `video_out/` (he asked on 28 Nov 2026 that all of them are saved to the folder). Cloud
  sessions are temporary and `video_out/` is not in git, so the masters that last are the files sent in chat.
- Drive: he named the folder "Stradvert finished videos Nov 2026" and said "add here all the videos as we go along
  always" (28 Nov 2026). The folder exists (find it by name with the Drive connector), but the connector cannot carry
  a video from a cloud session: one call is capped at about 4 MB, about 3 MB of file. The first refusal mentions 10 MB,
  which is not the real limit. Nothing was uploaded that day. Do not shrink videos to get under the cap. Until he picks
  a route (dropping the chat files in himself, or a session that can reach the folder on his computer), say in every
  delivery that the Drive copy was not made. A new month may mean a new folder: ask.
- The folder again (3 Dec 2026). He asked whether every final and every cut to test was in it, for his own page, the
  company page and his team's pages, and to "make sure everything in here and everywhere else that is" postable "is all in
  this folder". What was true: the folder was empty. The connector now takes a file by reference (a checksum and a path,
  no base64 typed out) and small files went in that way, but it refuses anything over 10 MB (on 11 Dec 2026 it said about 7 MB) and the smallest finished
  video was 18 MB. No computer was attached. He had asked the same thing in a second session, which had already built
  numbered subfolders by where a video gets posted and filled them with copies of finished videos that sat in his Drive
  (the connector can copy any file of his inside Drive, but it moves only files it made). Claude's readings, to repeat:
  - Answer yes or no first, with the count of what is missing and why.
  - Read the folder before writing to it. Fit into the other session's subfolders, never build a second set. Tell that
    session what this one holds, and pass on anything he said here that touches a file it filed, as his words with the
    date. He gets one answer.
  - Put in what does fit: an index of the missing videos (file, length, where it goes, what is still open), the
    description, the captions with their credit lines, the thumbnails. Read the index back from Drive after it is made.
  - A status is "approved" only when his words say so. Otherwise it is "last version, your notes in", and the index says that.
  - A cut he called weak that a later cut replaced stays out, and is listed as left out.
  - Count the list the script will upload, not the list in your head. The first index said one more video than there was.
  - The route offered for the videos: a Google access token he makes himself and enters in the secure credential form for
    `www.googleapis.com` (never in chat), then Drive's resumable upload straight into the subfolders. Say plainly what the
    token allows and for how long. Until a route is live, keep saying that the Drive copy was not made.
- A Google key from him (3 Dec 2026). He asked for the uploads to be done "through tools". No connected tool could carry a
  video (the Drive connector stops at 10 MB; the analytics connector had no video account on it, its plan had no room for one,
  and its upload action takes a public link and stops at 100 MB), so Claude asked for a one hour Google key through the secure
  form. Nothing was uploaded, and most of that was Claude's doing. To repeat:
  - The steps go in the message before the form opens: where the key comes from, what to copy, what it allows and for how long.
    The first form went out with no words at all, and he closed it because he had nothing to paste.
  - A form he has closed is opened again only on his plain word. "When can you" is a question, not a go. Claude opened it a
    third time on a guess, told him so, and stopped.
  - A key that arrives in the chat, typed or in a screenshot, is never used and never copied into a command, a file or a
    message. Tell him at once to switch it off at Google (the app's page in his account, "Delete all": it removes the app's
    access and no files), and that the secure form is the only place a key goes.
  - Read what a screenshot of the key page says before anything else. His first key covered Drive only, so the video upload
    could never have run on it.
  - That sign-in page is close to unusable on a phone. Ask what he is on first. On a phone, put the finished file and the
    description at the bottom of the chat and let him upload in the app: five minutes, against an hour lost here.
  - The uploaders (resumable upload into Drive folders, and to the video platform as private with title, description and
    thumbnail) were tested against a local stand-in only. They have never run against the real service: say so if they are used.
  - He can ask for a file again long after it was sent ("Where's my 30 second video"). Send it again as the last card, with
    its caption in the reply.
- Reply short. Say which Drive file each b-roll shot came from and what could not be verified.
- A free-licence clip that needs credit: give him the exact credit line for the description in the reply.
- Always true and worth saying: audio is checked by measurement and transcription, not by ear, so he should
  listen once before posting. Music is a real licensed track he picked, never one made in code or by AI (his word, 10 Dec 2026). The logo in the templates is an SVG redraw of
  his logo, swap in the real file if he uploads it.

## Working practice

- Copy a template into the session scratch folder and work there. Do not render inside the repo.
- Look at stills of every scene before a full render. Check the finished file, not the working files.
- Commit code only, to the session branch. No pull request unless asked.
- Source frames stay on disk until the file is final. On 1 Jan 2027 the extracted frames were cleared to save disk, then one second of
  captions was re-rendered: those frames came out with no picture, and the file had to be built again from the cut. It was caught before sending.
- Never pipe a build step into `head`: the script dies on the closed pipe before it writes its file, and the next step runs on the old one.
  Send its output to a log and read the log.
- Keep the task list current. The app shows the in-progress task's label while Claude works, so a stale label reads as
  working on the wrong job. Claude's reading of 28 Nov 2026: he sent a bare "no" while the label named a clip he had not
  asked for, then "sorry yes". A side job he did not ask for is offered in one line, not started.

## Environment notes (cloud sessions)

- Hosts the video work needs allowed in the environment: `drive.google.com`, `drive.usercontent.google.com`
  (Drive downloads) and `huggingface.co` with its CDN hosts (speech, matting and image models). GitHub release
  downloads work without changes.
- Also allowed in the Stradvert environment since 28 Nov 2026: `stradvert.org` (his site's ad videos, proof images and
  logo are usable assets). YouTube and some brand sites answer servers with a bot check: do not try to get round it,
  ask him for the file or a screen recording. Instagram and TikTok are not reachable from the server either: ask for the file.
- Also allowed since 28 Nov 2026: `itunes.apple.com` and `is1-ssl.mzstatic.com`, for a brand's public App Store listing.
  `https://itunes.apple.com/lookup?id=<app id>&country=gb` lists the icon and screenshot URLs, and every image path
  also works on the `is1-ssl` host.
- Also allowed since 29 Nov 2026: `commons.wikimedia.org` and `upload.wikimedia.org` (free-licence media). The shared address is
  rate limited there: a 429 comes with a Retry-After of about ten seconds. One request at a time, wait as told, then try
  again (`video/long_form_assembly/commons.py`). Ask the API for the file's real address and its smaller versions before
  downloading, and take only the first part of a 1080p version with a ranged request (`fetch_slice.py`). The client name
  sent stays generic: no contact details. Stock sites (Pexels, Pixabay, Mixkit) are not allowed in the environment.
  On a busy day the same address is told to wait ten minutes (Retry-After 600), again and again: wait as told, do not loop, and
  have a fallback ready (on 29 Nov 2026 three music tracks never arrived and the cue was made in code instead).
- Also allowed since 29 Nov 2026: `incompetech.com` (Kevin MacLeod's library, every track CC BY 4.0). The whole catalogue is one
  JSON file, `/music/royalty-free/pieces.json`, and the audio sits under `/music/royalty-free/mp3-royaltyfree/<filename>`
  (`video/long_form_assembly/library.py`). One request at a time with a pause between them.
- Also allowed since 2 Dec 2026, at Claude's request for the ad library check: `video-sjc6-1.xx.fbcdn.net` and `video-sjc3-1.xx.fbcdn.net`
  (the video files of public ads in Meta's Ad Library). The library itself is read through the connected research tool, one ad by its id.
  They stay until he says otherwise: tell him they are there.
- Drive download: `curl -L "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t" -o raw.mp4`.
  The file must be shared by link. If the result is an HTML page, it is not. When he asks for a file to be made
  available, the Drive connector's share call (anyone with the link, reader) does it: find the file in the recent
  list, share that one file, and tell him it is shared.
- Speech models: pass the audio as an array read with `soundfile`. Giving faster-whisper a file path fails here.
- Python: `numpy scipy opencv-python-headless pillow onnxruntime faster-whisper` (plus `transformers` for the
  image generator's tokenizer). Node with Playwright is preinstalled.
- Memory is about 16 GB shared by everything in the session. Do not run matting, image generation and a
  render at the same time.
