# Held shot reel

Short vertical reels built on one handheld shot that is held still on its background and played as a loop
with no join. His line sits in the dark of the frame, and everything else lands on the beat over it.
Made for a casual flex on his own feed: no logo, no link, no call to action.

Three reels came out of the first job (a balcony at sunset, footage of one trip only):

| Spec | Length | What it is |
| --- | --- | --- |
| `flex_reel.py` | 12 s | His line, then three real screenshot crops land on the beat and leave. Loops. |
| `reel_set.py value` | 18 s | A value post: the crops, a highlight on the key words of each, then three takeaways on frosted glass. Loops. |
| `reel_set.py loop` | 6 s | His line over the shot and nothing else. Loops. |
| `reel_set.py mont` | 9.6 s | His line stays up and a bracket line under it changes with each shot of the trip, cut on the beat. Loops. |

## How the shot is held

1. `derot.py clip.mov out.json t_ref t_start t_end` fits the camera's rotation for every frame from features on
   the far background (the masks at the top are set by hand for the shot: sky rows, window bars left out).
   The sideways sway stays in as parallax on the near objects, so it still reads as handheld.
2. `plate.py` shows a window of the held frame at a chosen zoom, and converts a phone's wide-gamut colour
   to standard colour in linear light. No grade is added.
3. The loop: the shot plays out and back over a stretch where the subject is still (`spos` in `flex_reel.py`).
   One end is a moment where the camera is at rest, the other is eased, and the frames between are blended.
   A reel whose length is a multiple of the period has no join. Check it with `check_reel.py file sheet.jpg loop`.

## Screenshot crops

`cards.py` cuts each card from the real screenshot: nothing is redrawn. A chat bubble is masked by its own
colour, a dashboard crop carries its own date range so the period is on the card. Screenshots never go in
this repo: point `CARD_SRC` at their folder.

A highlight is laid on the crop before the tilt and shadow, so it sits on the words. Read word edges with
`wordgaps.py` (and `srcgrid.py` for a ruler): a box set by eye touched the word beside it.

Before a crop goes on screen: names, photos, other ads' names and any filter chip stay out of the crop, and
every figure is one the screenshot itself shows.

## The montage cut

`reel_set.py mont` keeps his two lines in one place for the whole reel and swaps a bracket line under them on
each cut. Each shot is listed with its start, speed (real, or half speed from a 60 fps clip), a slow push and the
point it pushes about. Two rules that the stills caught:

- The type never touches a head or a landmark. A shot where the camera drifts up pushes in about the top edge,
  so the subject moves down and away from the type.
- White type over stone or a sunlit wall gets a soft darkening at the top of that shot only.

## Sound

`score_cut.py` cuts a stretch of one track onto the reel's beat grid and levels it. `beatcheck.py` prints how
early or late the hits sit at every beat: measure the track's real tempo this way, a listed tempo was a
percent out and the cuts drifted. Every landing in the reels sits on a beat of the grid.

## Checks before sending

Stills of every moment first (`stills`), read at full size for the type, heads and edges. Then on the finished
file: one frame a second as a sheet, picture against sound length, loudness and peak of the encoded sound,
and the last frame against the first for a loop.

## One shot at half speed, lines on the action (`turn_reel.py`)

A fourth kind of reel on the same footage, for when one shot has something happening in it: he walks in with
his back to the camera, stands in front of the view, turns round and points. The lines land on those moments,
the last picture is held for under a second with a slow push so the last line can be read, and no music is
laid in (he adds a sound in the app).

    python3 -I turn_reel.py clip.mov plan
    python3 -I turn_reel.py clip.mov stills out_dir [t ...]
    python3 -I turn_reel.py clip.mov render out.mp4

- The clip has to be 60 frames a second: one source frame for each reel frame is half speed with nothing made up.
- `K0` and `K1` are the first and last source frames. Pick the last one on close crops of his face, frame by
  frame: a blink is four frames long and a held blink reads as a mistake.
- `T2`, `T3` and `T4` are the reel times of the moments the lines land on. Read them off a strip of the clip.
- Measure the shake before steadying anything. `track.py` gives the camera path from the far background (the
  skyline band): take the pans out and look at what is left. Under half a pixel a frame at the reel's size
  needs nothing done.

## A sound he adds in the app

When he names a sound and sends a screen recording of his editor: `onsets.py` reads the note onsets and the
pulse from the recording's sound, and `recmap.py` finds the frame each card first appears in, which maps the
recording's clock onto the reel's. Check the project length in the recording against the reel's length (the
app can be playing the reel at half speed), and say how many seconds of the song the recording holds: beats
after that are worked out from the tempo.

## A story in lines over several shots (`story_reel.py`)

For a reel that has to say something: a hook, a middle where the viewer finds themselves in it, a turn, a point, and a
last line that is the first half of a sentence the opening line finishes, so the loop has a reason. No voice and no
music in the file. One script, a JSON spec, three modes:

    python3 -I story_reel.py spec.json plan
    python3 -I story_reel.py spec.json stills out_dir [t ...]
    python3 -I story_reel.py spec.json render out.mp4

The spec (`story_spec.example.json`) has two lists.

`shots`, in order. Each has `id`, `path`, `fps` of the clip, `k0` (first source frame) and `n` (frames). One source frame
plays for each reel frame, so a 60 frames a second clip runs at half speed and a 30 one at real speed. Optional:
`zoom`, `cx`, `top` (a crop, in pixels of the upright 1080 x 1920 frame), `bw` (black and white), `con` (a little more
contrast), `sat`, `warm`, `grad` (a darker top for the type), `hold` (frames to hold the last picture, with `push` and
`push_c` for a slow move in), and `range: "rgb"` for a piece that is already full range RGB.

`lines`: `[text, size, weight, y, centre x, in, out]`. `in` and `out` are seconds, or `[shot id, seconds after its
start]`, or `[shot id, seconds, "hold"]` for seconds after its hold begins. `null` for `in` means there from the first
frame, `null` for `out` means to the end. A line that ends 0.14 s before a cut is gone on the cut.

What worked on the first one:

- The opening shot comes back for the ending, so the reel starts and ends in the same place.
- People who walk past are black and white at half speed. People who stop are in colour at real speed, half a second each.
- Nobody's words are captioned. The lines are his, the pictures show what happened.
- `plan` prints the box of every line. Keep them inside x 60 to 960 and off heads, hands and a raised arm.
- `steady_piece.py` turns the held shot (see `plate.py`, `derot.py`) into a short steady piece with one slow push that
  the script reads like any other clip.
- After the render: a sheet of two frames a second, the two frames either side of every cut, picture against sound
  length. An export of edited clips can hold repeated frames of its own: check the source before chasing one.

## B-roll line reel (`broll_line.py`)

One vertical b-roll clip at real speed with two lines of type: a statement over the opening and a bracket line
that lands on the reveal (a tilt up from his feet to the street). No music in the file: a track from Instagram's
own library is attached when the reel is booked (`instagramAudioId`), with the clip's own sound turned down.

    python3 -I broll_line.py clip.mov out.mp4 --l1 "First line|second line" --l1t 0.2,2.35 --l1y 540 \
        --l2 "(bracket line)" --l2t 3.6,8.1 --l2y 1500 --still 0.6,3.7,5.5,7.8 stills/

Render the stills first. The first try put the bracket line on the heads of people walking ahead and the type
was too small to read on a phone: 86 px for the statement, 76 px for the bracket line, the bracket line low
enough to sit on bodies and clear of any landmark, a soft darkening behind type over pale stone or cobbles.
Metadata is stripped (phone clips carry location tags).

## Line reel from a spec (`line_reel.py`)

One vertical clip with any number of timed lines, from a JSON spec: a hook line that holds and captions for two
speakers in two colours (white for one, his yellow for the other). Built on 21 Dec 2026 for a POV gag where one
person repeats a phrase and the other does not get it.

    python3 -I line_reel.py spec.json --still 0.5,3.0,6.9 stills/   # look first
    python3 -I line_reel.py spec.json

Spec: `src`, `out`, `lufs`, `sharpen` (for a soft source), `dur`, and `items`, each with `text` (`|` breaks a line),
`t` (start, end), `y` (centre), `size`, `color`, `align` (`center` or `left` with `x`), `dark`, `fin`, `fout`.

What the first build taught:

- A whole-file read of a quiet phone clip missed the short replies ("Huh?", "Hmm?", "Yeah."). Read the loudness
  normalised file as well, then short padded windows with two models, and place each caption on the speech band
  level trace. The first version captioned only the repeated phrase, so the joke had no second speaker.
- A clip that looks like b-roll can carry a conversation. Transcribe every clip before calling it wordless.
- When someone walks up to the lens, end the hook line before the head reaches it, and move the last caption
  down onto the chest. Check the last second on stills, not only the middle.
- A chat upload is a few hundred pixels wide. Fetch the original when it exists and say so when it does not.

## Native reel (`native_reel.py`)

One or more vertical clips joined, with text that looks typed in the app: a rounded box behind each line (the
boxes of a block merged into one shape by a blur and a threshold), black on white for the hook and one speaker,
another box colour for a second speaker, no fades. Each clip is brought to the same loudness with a plain gain,
then the join is limited. Built on 21 Dec 2026 when soft-shadow type on a POV gag was turned down.

    python3 -I native_reel.py spec.json --still 0.4,4.6,9.1,12.1 stills/   # look first
    python3 -I native_reel.py spec.json

Spec: `out`, `font` (a bold sans file, for example Figtree Bold from Google Fonts), `lufs`, `clips` (`src`, `ss`,
`t`, `sharpen`), and `items` on the joined timeline: `text` (`|` breaks a line), `t`, `y` (centre), `size`, `bg`,
`fg`, `align` (`center`, or `left` with `x`). Check the hook box on stills of every clip: off a head, off a
landmark, and gone before someone walks up to the lens.
