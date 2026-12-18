# Stradvert Painted 01: where the money went (stradvert.org)

Three reels (one body, three hooks) that send people to the website, in the style of the Deepstash reel
(instagram.com/reel/DcdDBWsgtJG). The full frame-by-frame analysis of that reel is in `ads/PAINTED_STYLE.md`.

**This is version five (18 December 2026).** Same body, same voice, same paintings throughout.

| Version | What it did | Ryan |
|---|---|---|
| One | Post header with our logo and address on top, soft melts between paintings, still pictures with a slow drift | "It looks like an ad inside an ad", "the transitions were really shit", "it needs to be more animation" |
| Two | Header gone, movement inside every scene, and every change was a painted morph, a camera push or a whip pan | "The transitions are even worse just make them simple" |
| Three | Header gone, movement inside every scene kept, and every change is a straight cut on the spoken word. No effect between paintings at all | "Take off the text overlay in the hook" |
| Four | Version three with the hook overlay removed. The only words on screen are the captions and the real screenshots | "Yeah make 3 variations and add to trial queue" |
| Five (this one) | Version four three times: the same body under three hooks, one pull type each, all in the trial queue | |

| File | What it is |
|---|---|
| `a/out/stradvert_painted_01a_share.mp4` | Hook A, contradiction. 63.5 s, 173 words |
| `b/out/stradvert_painted_01b_share.mp4` | Hook B, proof. 68.8 s, 168 words |
| `c/out/stradvert_painted_01c_share.mp4` | Hook C, dark. 65.5 s, 182 words |
| `*/out/*_share_sheet.jpg` | One frame per painting, for a ten second look |
| `script.json` | The master: the body once (`lines`, `keys`) and the three openings under `hooks`, each with its own lines and its own paintings. For every painting: when it arrives, the camera, what moves, and the real images in it |
| `a/`, `b/`, `c/` | Written by `ads/engine/variants.py` from the master. Each is one hook plus the body, with its own narrator track (`vo/`) and render (`out/`). Do not edit these by hand: change the master and run `variants.py` again |
| `keys/` | The 40 paintings (26 for the body, 4 for hook A, 5 each for hooks B and C), and for 32 of them the cut-out of the main object (`*_fg.png`) |
| `assets/` | The real things pasted into them: crops of the published screenshots and two unedited strips of the live stradvert.org/proof page |
| `vo/takes/` | The narrator's checked reads, one file per line, shared by the three hooks, so the body is the very same read in all three |

All three: 1080x1920, 30 fps, straight cuts, no header, no text overlay.

## What was copied from the reference, and what was changed

| | Reference | Ours |
|---|---|---|
| Header | A borrowed-looking tweet with a tick | None, and no text overlay either. Full-screen picture, captions only |
| Picture | About 29 paintings, no cuts, each morphs into the next, figures act inside them | 30 paintings and 29 straight cuts, each on the word that names the next picture. No morphs (your call). Objects, skies and the camera move inside every one |
| Captions | Capitals, spoken word in #DDF01C, at 63% height | The same, at 70% height so the middle of the frame is free for the proof |
| Voice | Calm narrator, 158 words a minute | The approved narrator, clean (no radio effect), 168 words a minute |
| Idea named | "In psychology they call this the baseline trap" at 12% | "Economists call this revealed preference" at 9% |
| Famous example | Steph Curry | New Coke, 1985 |
| Product arrives | "That's what Deepstash is for" at 59% | "That's what stradvert.org is for" at 52% |
| Product by analogy | "looks like TikTok, except every post is a real idea from a real book" | "looks like any agency's results page, except every number is a real screenshot from a real client's ad account" |
| Tagline | "the TikTok for people who still want to think" | "Every agency gives you a number. We give you the account." (the line on the site) |
| Call to action | "Try it today" | "Go to stradvert.org, tap Proof, and read the spend column yourself" |
| What is shown as proof | A painted app | Real screenshots only, arriving on the words that name them. Nothing believable is painted |

## The five decisions

| Decision | Answer |
|---|---|
| Buyer | A brand that is comparing agencies and has been shown numbers it could not check |
| Hero product | stradvert.org, specifically the proof page: the client ad accounts, published |
| History | New Coke, 1985. Nearly 200,000 taste tests said yes. 79 days later the old recipe was back and outselling it |
| Villain | Being told. Every agency says its ads work, and what people say costs them nothing |
| Offer | Go to stradvert.org, tap Proof, read the spend column yourself. No form, no call, in this reel |

## The three hooks

No Context beat is on screen in any of them (Ryan: "take off the text overlay in the hook"). The post caption
carries it. Each hook runs straight into "Economists call this revealed preference."

| Hook | Pull | Words | Whiplash | Paintings | Length of the hook |
|---|---|---|---|---|---|
| A | Contradiction | Ask a man what he wants, and he'll lie to you. | Watch where his money goes, and he can't. | A hooded figure, a hand lifting a mask, a trail of coins, the mask dropped among coins | 5.6 s |
| B | Proof | Same account. Same year. One ad got €372. Another got €107,958. | Nobody chose that. | A vault door, an hourglass, a small card on a post with the real row on it (Spend € 371,66, ringed), a monolith with the real row on it (Spend € 107.958,82, ringed), an empty armchair | 10.9 s |
| C | Dark | Every agency you've hired showed you a number you had no way to check. | The number that matters is one they never show you: where the budget went. | Empty suits on a rail, a hand holding a sealed envelope, a ledger in chains, a shut safe, a golden path leading away | 7.7 s |

- A: the viewer expects the next line to explain why people lie. It turns to money instead, and money is the
  whole ad.
- B: the viewer expects a brag about the bigger ad. "Nobody chose that" takes the credit away from us and gives
  it to the money, which is the idea the body then names. It is the hook ranked first in the proof vault. It is
  also the longest, because the big number takes four seconds to say.
- C: the riskiest, and the most likely to get shared by other agency owners. It names no agency.

The body repeats hook B's two figures at 47 to 60 seconds with the full screenshots. That is on purpose: the
hook opens the question, the proof section answers it.

## What moves

| | What it is | Where |
|---|---|---|
| Transitions | A straight cut, on the word the narrator says. No dissolve, no morph, no push, no whip pan | All 29 changes |
| Camera | Every painting has a slow move in, out, across or up with real parallax: the object in front slides and grows faster than what is behind it | All 30 |
| Objects | Cut out onto their own layer. In 10 paintings the object also moves by itself: the mask lifts, the curtain opens, balloons rise, the scale and the megaphone sway, the phone rises into frame and floats, the ribbon of coins crosses the sky, the card is held out | 23 paintings on layers, 10 with their own movement |
| Air | Skies drift, gold glints, the sun pulses, the old television flickers, dust floats, sand blows across | Most paintings |
| Proof | Account tiles pop in one by one on "every", "number", "real". The four other ads arrive on "one", "client's", "other", "videos" and each spend figure is ringed in red on "a few hundred euros". Our ad card wipes in, then on the cut its spend row pops and gets ringed on "107,000" | The proof section |
| The site | The real proof page is on the painted phone from the first frame and scrolls under its own sticky bar. In the call to action "Proof" is ringed on "tap", then a cut to the screen close up, where the page scrolls from the account screenshot's spend rows to "What Meta did with the budget" and the client's own words | Three phone scenes |

## Logic chain

1. People lie about what they want. Their money cannot.
2. That has a name: revealed preference.
3. In plain words: what people say is free, what they pay for is the truth.
4. It cost Coca-Cola: 200,000 people said yes to a new recipe, and 79 days later the old one was back and outselling it.
5. Advertising has the same problem: every agency says its ads work.
6. So ask a different question: not "did they work" but "where did the money go".
7. That is what stradvert.org is for: every number is a screenshot from a client's ad account.
8. The evidence: other videos got a few hundred euros each, one of ours got over 107,000, and nobody chose that.
9. The line: every agency gives you a number, we give you the account.
10. The action: go, tap Proof, read the spend column.

## The script, word for word

The first two rows are hook A. Times are hook A's: the body starts 5.4 s later in hook B and 2.2 s later in
hook C.

| Time | Line | Painting |
|---|---|---|
| 0.1 | Ask a man what he wants, and he'll lie to you. | A hooded figure under a pale sun, then a hand lifting a white mask |
| 3.0 | Watch where his money goes, and he can't. | A trail of gold coins across the sand, then the mask lying dropped among coins |
| 5.7 | Economists call this revealed preference. | Ledgers and a quill by a window, then a red curtain drawn back on a gold coin |
| 8.6 | What people say is free. What they pay for is the truth. | Balloons drifting off over a crowd, then a brass scale with a feather on top and gold in the pans |
| 12.7 | In 1985, Coca-Cola ran nearly 200,000 taste tests. | An old television in the desert, then a long table of paper cups |
| 17.3 | People said they preferred a new recipe, so Coke launched it. | A hand pointing at one cup, then a bottle the size of a tower |
| 20.7 | 79 days later the old one was back, and it outsold the new one. | An old bottle on a red cushion, then a bottle on a rock heaped with coins |
| 25.5 | Advertising has the same problem. Every agency says its ads work. | A blank billboard in the desert, then four masked figures in suits |
| 29.5 | So don't ask if the ads worked. Ask where the money went. | A megaphone half buried in sand, then coins leading away to the horizon |
| 33.1 | That's what stradvert.org is for. | A hand holding a phone. The real proof page is on it and scrolls |
| 35.8 | It looks like any agency's results page, except every number is a real screenshot from a real client's ad account. | A gallery of gilt frames, then a board in the desert where the three real account tiles pop in one by one |
| 42.4 | In one account, the client's other videos got a few hundred euros of budget each. | A gilt frame. The four real rows arrive one by one (€371.66, €316.77, €312.35, €225.38), then each spend figure is ringed in red |
| 47.2 | One of our street interview ads got over €107,000. | A frame on a pile of coins where the real ad card wipes in, then a cut to a billboard where the real row pops in and is ringed: Spend € 107.958,82 |
| 51.2 | Nobody chose that. Meta moved the money on its own. | An empty boardroom in the desert, then a ribbon of gold coins crossing the sky by itself |
| 54.2 | Every agency gives you a number. We give you the account. | A hand holding out one small card, then an open ledger: the four small rows land on the left page, our row on the right, ringed |
| 57.7 | Go to stradvert.org, tap Proof, and read the spend column yourself. | A phone with a finger about to tap, "Proof" ringed on the real page. Then the screen close up, where the page scrolls from the spend rows of the account screenshot to "What Meta did with the budget" and the client's quote. "STRADVERT.ORG/PROOF" stays up to the end |

## Operationalised takeaway

1. Go to stradvert.org.
2. Tap Proof.
3. Read the spend column.

Three steps a viewer can do with one thumb before the reel loops.

## Polish check

- One vein: yes. Money is the only honest answer, start to finish.
- Terms defined: "revealed preference" is defined in the next sentence. "Spend column" is on screen in four paintings before it is said.
- No filler: 173 words with hook A, 168 with B, 182 with C. Nothing can be cut without breaking the chain.
- Reads aloud: the narrator's final audio matches the script word for word on a speech-to-text check.
- Stranger-proof: no client is named out loud, no jargon before the product arrives.
- Rails: no "unscripted", "no actors" or "real reactions". No guarantee. No prices. No ranking. No urgency. The claim is about how Meta allocated budget, not a fair test. The home page is never shown, because its headline uses a word you do not say on screen.

## The proof, as published on stradvert.org/proof (read 18 December 2026)

Every dashboard on screen is an unedited crop of a screenshot published on the proof page. Each crop is one
piece of the original, never rearranged inside itself.

| On screen | From |
|---|---|
| Purchases 31,809.00, ROAS 2.67, Ad spend €863,979.71 | The Real Mad Honey account overview. The revenue tile is left off on purpose: the page shows it for account size, not as money we made |
| RMH058M 1.18 € 371,66. RMH762 1.78 € 316,77. RMH070 1.74 € 312,35. RMH625 1.68 € 225,38 | The four other video ads in the same account, same 365 days. Their thumbnails are cropped off so nobody else's face is in our ad |
| RMH603, ROAS 2.77, Spend € 107.958,82, with its thumbnail | Our street interview ad, the Motion card |
| Hook B only: the RMH058M row (Spend € 371,66) on the card, then the RMH603 row (Spend € 107.958,82) on the monolith | The same two crops the body uses later, each with its spend figure ringed as the number is said |
| Two strips of the proof page, scrolled inside the painted phone | Captured from the live site on 18 December 2026, phone layout, unedited. The first is the top of the page. The second starts at the metric rows of the embedded account screenshot (ROAS and spend for our four biggest ads) and runs through "What Meta did with the budget" to the client's two quotes. It starts below the row of ad thumbnails on purpose: one of those thumbnails is a split screen with a famous podcast, and a celebrity's face and show logo do not belong in our own ad |

Spoken claims against the page:
- Hook B, "One ad got three hundred and seventy-two euros": €371.66, said to the nearest euro, exactly as the
  proof vault's own hook words it. The screenshot on screen shows € 371,66.
- Hook B, "Another got one hundred and seven thousand, nine hundred and fifty-eight euros": €107,958.82. Not
  rounded up.
- "a few hundred euros of budget each": €225.38 to €371.66.
- "over one hundred and seven thousand euros": €107,958.82. Not rounded up.
- "Nobody chose that. Meta moved the money on its own.": the page says "Meta allocated the budget automatically, nobody chose it."
- "Every agency gives you a number. We give you the account.": the line on the site.

The script and the screenshots are in euros, the currency the account reports in. The words on the site are
now in US dollars ($117,188, $244 to $404), with a note that the screenshots are in euros. The phone in the
reel shows that dollar copy in the first phone scene, small. Every number that is ringed or large on screen is
in euros, the same as the narration. Nothing contradicts, but a sharp viewer will see both currencies.

## Sources

- Revealed preference: introduced by Paul Samuelson in a 1938 article in Economica. The idea that
  preferences can be read from what people buy.
  https://en.wikipedia.org/wiki/Revealed_preference ,
  https://people.ischool.berkeley.edu/~hal/Papers/2005/revpref.pdf
- New Coke: nearly 200,000 taste tests preferred the new formula. Launched 23 April 1985. The original came
  back on 11 July 1985, 79 days later, as Coca-Cola Classic, and soon outsold New Coke.
  https://www.history.com/this-day-in-history/April-23/new-coke-debuts-one-of-the-biggest-product-flops-in-history ,
  https://www.history.com/news/why-coca-cola-new-coke-flopped ,
  https://abc7.com/post/new-coke-ii-coca-cola-classic-history-of/5266029/ ,
  https://www.ajc.com/news/business/coca-cola-made-its-biggest-flub-40-years-ago-new-coke/LVY627A4YFBWNK3O5LZK3JGRBE
- The bottles are generic. No Coca-Cola logo, script lettering, red disc or contour bottle shape is used.

## Voice and music

- Voice: the same narrator as the collage ads (a synthetic voice, nobody's real one), read clean with no
  radio effect, because the reference is a clean calm read. 2.8 words a second.
- Music: John Bartmann, "Above the Clouds", a slow ambient piece. It sits low under the idea and comes up a
  little when the website arrives, as the reference does. A real recording, not generated.
  Rights in `ads/music/CREDITS.md`: CC0 by every sign, licence page **unverified**.
- Loudness: -14.3 LUFS, peak -1.1 dBFS. The music dips 8 dB while the narrator speaks and comes back in the
  pauses, so the brand name stays crisp. With the music held flat, the speech checker misheard "Stradvert" once.

## Captions for the posts

Each ends with the standard three lines (apply link, proof link, `#explore`). The full text is in
`ads/trial_queue.json`.

Hook A:

```
Ask a man what he wants and he'll lie to you. Watch where his money goes and he can't.

Coca-Cola learned it in 1985. Nearly 200,000 taste tests said yes. 79 days later the old recipe was back.
Ad budgets work the same way. The number that matters is where the money went.

When an agency shows you results, do you get a number or the account?
```

Hook B:

```
Same account. Same year. One ad got €372. Another got €107,958.

Nobody chose that. Meta moved the money on its own. Economists have a name for it: revealed preference.
What people say is free. What they pay for is the truth.

Which of the two would you have backed?
```

Hook C:

```
Every agency you've hired showed you a number you had no way to check.

The number that matters is where the budget went. In one client's account, their other videos got a few
hundred euros each and one of our street ads got over €107,000. The screenshots are on the site.

Has an agency ever shown you the ad account?
```

## Ryan to decide

1. The pictures are AI paintings. That is the style you asked for, and it sits next to "Really filmed. No AI."
   My line: the paintings are illustration, every piece of evidence is a real screenshot, and no person is
   generated (hands, hoods, masks, objects only). Turn on Instagram's AI label when it is posted. If you want it
   said on screen, one small line fits at the end: "Illustrations painted by AI. Our ads are really filmed."
2. Listen once. I cannot hear audio. Check "stradvert dot org" in the last line (the checker heard a soft
   "t") and whether the music is where you want it.
3. Coca-Cola, Coke and Meta are said out loud. True and sourced, no trade dress. Fine for organic. For paid,
   your call.
4. Real Mad Honey's dashboard is on screen (RMH codes, and the client's name is readable in the small print on
   the phone). Settled: Ryan confirmed on 18 December 2026 that Martijn's permission covers this use.
5. Real people and names on screen, all from your public proof page: the still of our RMH603 ad (the man being
   interviewed) on the ad card, and on the last phone the words "Real Mad Honey", "Martijn" and his two quotes.
   Covered by the same confirmation as point 4. The thumbnail row with the podcast split screen is
   deliberately never shown.
6. Where ours differs from the reference: theirs has no cuts (each painting turns into the next) and their
   figures act (a man shoves a plate away, a crowd jumps). Ours cuts, because both attempts at their kind of
   transition looked worse than a cut, and our figures move as cut-outs with the camera travelling through
   layers, but nobody turns their head. Matching theirs properly needs a paid image-to-video tool. I did not
   spend your credits on it.
7. All three are in the trial queue (`ads/TRIAL_QUEUE.md`): hook A Mon 21 Dec, hook B Tue 22 Dec, hook C Wed 23
   Dec, each at 19:05 UK, as trial reels with the AI label on. Each can be edited or cancelled in Upload-Post
   until the minute it goes out.
