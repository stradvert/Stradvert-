# Music in these ads: what it is and whether it is cleared

The audio files themselves are not in this checkout (the repo is public and keeps no media). Fetch each one again
from the dataset URL below into `ads/music/pd/` or `ads/music/cc0/` under the file name given.

Rule for this folder: real recordings only. Nothing here is generated, and nothing goes in a paid ad unless the
composition AND the recording are both provably free to use. A blank rights field is not clearance.

All seven files were pulled from the Hugging Face dataset `SoundSafari/Public-Domain-Music`
(dataset licence field: `cc0-1.0`), which mirrors the public domain and CC0 section of the Free Music Archive.
Direct file URL pattern: `https://huggingface.co/datasets/SoundSafari/Public-Domain-Music/resolve/main/<file name>`

## pd/odjb_clarinet_marmalade_blues_1918.mp3

- Identifier: `Original Dixieland Jazz Band - Clarinet Marmalade Blues.mp3` in the dataset above.
  Original page (from the file's own comment tag): http://freemusicarchive.org/music/Original_Dixieland_Jazz_Band/Antique_Phonograph_Music_Program_092209/Clarinet_Marmalade_Blues
- Year: recorded 17 July 1918 in New York, Victor 18513, matrix B-22066
  (Discography of American Historical Recordings: https://adp.library.ucsb.edu/index.php/objects/refer/13433).
- What it is: a five-piece New Orleans jazz band flat out on an acoustic 78. Clarinet lead, cornet, trombone, piano, drums.
  No singing. Loud from the first bar, surface crackle and all. 2 min 37.
- Rights, recording: public domain in the US. Recordings first published before 1923 entered the public domain on
  1 January 2022 (Music Modernization Act). File tag `copyright` reads "Public Domain:
  http://creativecommons.org/choose/publicdomain-2", curator WFMU (Antique Phonograph Music Program, 22 Sep 2009).
- Rights, composition: Larry Shields and Henry Ragas, published 1918. US public domain (published before 1931).
  UK and EU run on life plus 70 years: Ragas died 1919, Shields died 1953, so clear there since 1 January 2024.
  **unverified**: both death years are from memory, not re-checked this session.
- Verdict: cleared for paid use. This is the only track here I would call fully proven.

## cc0/holiznacc0_make_funk.mp3, holiznacc0_back_in_the_80s.mp3, holiznacc0_life_on_cassette.mp3, holiznacc0_advertisements.mp3

- Identifiers: `HoliznaCC0 - Make Funk.mp3`, `HoliznaCC0 - Back In The 80s.mp3`, `HoliznaCC0 - Life On Cassette.mp3`,
  `HoliznaCC0 - Advertisements.mp3` in the dataset above. Artist page: https://freemusicarchive.org/music/holiznacc0
- Year: 2022 (file `date` tags: 16 June, 10 June, 2 May, 15 June 2022).
- What they are: one independent musician who releases everything as CC0.
  - Make Funk: bass guitar and live-sounding drum kit, mid tempo funk groove, no vocals. 2 min 43.
  - Back In The 80s: synth pads and drum machine, quiet for the first 8 seconds. 4 min 00.
  - Life On Cassette: warm organ and tape wobble, gets going around 14 seconds in. 2 min 16.
  - Advertisements: slow hip hop keys and drums, low and flat, good under a "problem" section. 3 min 03.
- Rights: CC0 1.0 Universal (no rights reserved, commercial use allowed, no credit required) according to the artist's
  Free Music Archive catalogue, where every track page I could find reads "licensed under a CC0 1.0 Universal License"
  and the artist's own note is "CC0 use how you want". The dataset licence field says the same.
  **unverified**: the four track pages themselves were not opened (the site is blocked from this workspace), and
  the MP3 files carry no rights tag at all. Treat as "very likely cleared, not yet proven".
- Verdict: fine for a test. Before real spend goes behind the ad, open the four track pages, screenshot the licence
  line and drop the screenshots in this folder. Two minutes. If any page says something other than CC0, swap the track.

## cc0/holiznacc0_swingin_richards.mp3

- Identifier: `HoliznaCC0 - Swingin' Richards.mp3` in the dataset above. Same artist page as the four above.
- Year: modern recording by the same musician (the file carries no date tag). **unverified**: exact release date.
- What it is: an upbeat swing instrumental, brass and a walking rhythm section, no vocals. It takes about 12
  seconds to get going, so the ad starts it 13 seconds in. 2 min 14. Used for 1952.
  Checked by a sound classifier (tags: swing music, jazz, brass instrument; no singing found), not by ear.
- Rights: same position as the four tracks above. CC0 per the artist's catalogue and the dataset licence field.
  **unverified**: the track page was not opened and the MP3 has no rights tag.
- Verdict: fine for a test. Screenshot the licence line on its track page before real spend, as above.

## cc0/johnbartmann_above_the_clouds.mp3

- Identifier: `John Bartmann - above-the-clouds-master.mp3` in the dataset above.
  Artist site (from the file's own comment tag): https://johnbartmann.com
- Year: **unverified**. The file has no date tag. Album tag: "100 Ambient Atmospheric Soundtracks".
- What it is: a slow ambient piece, soft sustained pads, no drums, no singing. It starts almost silent and rises
  steadily for the first minute and a half. 4 min 04. The painted reel (`stradvert-painted-01`) starts it 28
  seconds in and keeps it low. Described from measurement (almost no percussive energy, most of the sound
  below 500 Hz), not by ear.
- Rights: CC0 according to the dataset licence field, and the composer is known for releasing his catalogue
  as CC0. **unverified**: the track's own page was not opened, the MP3 carries no rights tag, and "known for"
  is from memory.
- Verdict: fine for an organic trial reel. Before any spend goes behind it, open the track page on
  johnbartmann.com or the Free Music Archive, screenshot the licence line and drop it in this folder. If it says
  anything other than CC0, swap the track.

## What is NOT possible, so nobody goes looking

- A real 1932 recording: still in copyright. US recordings from 1923 onward clear on a rolling schedule
  (1925 recordings cleared on 1 January 2026). The 1918 record stands in for the wireless era.
- A real 1975 or 1985 hit: owned outright, never use one. The funk and synth tracks are modern CC0 pieces in the
  style of the year, played by a person.
- The upgrade, if a client wants the exact period sound: a licensed library track picked by ear.

## Editor brief, one line per clip

Times are for hook a of each angle. Hooks b and c shift everything after the hook by a second or two; the music
follows the script lines, not the clock.

Angle 1 (stradvert-vox-01):
- 0:00 to 0:14 hook and 1932: ODJB "Clarinet Marmalade Blues" (1918) from the top of the track.
- 0:14 to 0:19 "By 1975, Pepsi": HoliznaCC0 "Make Funk".
- 0:19 to 0:23 "ten years later" (1985): HoliznaCC0 "Back In The 80s", skipping its quiet intro.
- 0:23 to 0:28 villain: HoliznaCC0 "Advertisements", low-passed so it sounds like next door's radio.
- 0:28 to end: ODJB again, picked up where it would have been if it had never stopped.

Angle 2 (stradvert-vox-02):
- 0:00 to 0:15 hook and 1921: ODJB "Clarinet Marmalade Blues" (1918) from the top of the track.
- 0:15 to 0:21 "By 1952": HoliznaCC0 "Swingin' Richards" from 0:13 of the track.
- 0:21 to 0:26 "Ad styles have come and gone": HoliznaCC0 "Make Funk".
- 0:26 to end, proof and offer: HoliznaCC0 "Life On Cassette" from 0:15 of the track.

Angle 3 (stradvert-vox-03):
- 0:00 to 0:22 hook, 1907 and the ox: ODJB "Clarinet Marmalade Blues" (1918) from the top of the track.
- 0:22 to 0:27 "Ads are the same": HoliznaCC0 "Make Funk".
- 0:27 to end, product, proof and offer: ODJB again, picked up where it would have been.

Angle 4 (stradvert-vox-04):
- 0:00 to 0:05 hook: ODJB "Clarinet Marmalade Blues" (1918) from the top of the track.
- 0:05 to 0:14 "Back in 1947": HoliznaCC0 "Swingin' Richards" from 0:13 of the track.
- 0:14 to 0:25 "And in 2010" and the bridge: HoliznaCC0 "Make Funk".
- 0:25 to end, product, proof and offer: ODJB again, picked up where it would have been.

Angle 5 (stradvert-vox-05):
- 0:00 to 0:04 hook: ODJB "Clarinet Marmalade Blues" (1918) from the top of the track.
- 0:04 to 0:18 "Back in 1975" and the television years: HoliznaCC0 "Make Funk".
- 0:18 to 0:26 villain: HoliznaCC0 "Advertisements", low-passed so it sounds like next door's radio.
- 0:26 to end, from "So Stradvert found another way": ODJB again, picked up where it would have been.

Every change of track is covered by a quarter second of dial static (synthesised noise, not music).
