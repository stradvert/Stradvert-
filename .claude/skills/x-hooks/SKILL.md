---
name: x-hooks
description: Ryan's tweet-writing standard and a library of 500 proven X hook templates in 19 styles. Use EVERY time Ryan asks for tweets, X posts, threads, a tweet batch, hooks for X, or LinkedIn one-liners built from the same hooks. Covers which hook style to pair with which Stradvert proof point, how to fill the slots with verified numbers only, X formatting, and the rails. The full template list is in hooks.md in this folder.
---

# X hooks for Ryan

## In this ads session (read first)

- Ported on 30 Dec 2026 from the YouTube session (branch `origin/claude/sharp-meitner-g8i00a`). `/home/user/Stradvert-/CLAUDE.md` wins where the two disagree, unless a line here carries a newer dated word from Ryan.
- This skill is for posts on X and LinkedIn, not for on-screen text. Text on a video still follows CLAUDE.md: rule 2 (stradvert.org is the only link on screen), rule 3 (a number on screen is said in the video) and rule 9.
- The hook styles also feed the opening lines of ads and reels: a line taken from `hooks.md` is filled only with words that exist in the footage (CLAUDE.md, street interview ads).
- The client figures, names and claims rules this skill used to carry are in the account skills `stradvert-proof-vault` and `stradvert-standing-facts`. Read them before any number goes in a post.

The job of Ryan's X account is inbound from brand owners and marketing managers who spend on ads. Not views, not creators, not coaching. Every tweet either shows a checkable result, teaches a buyer something that makes them trust him, or starts a conversation with a marketer.

`hooks.md` holds 500 hook templates in 19 styles (source: William Salim on X, 21 December 2026). They are first lines only. The hook earns the second line, the proof earns the follow.

## 1. How to write a batch

1. Pick the proof point first, then the hook. Never start from a template and invent a story to fit it.
2. Pull the number from the proof vault skill (`stradvert-proof-vault`). If a figure is not in the vault, it does not go in a tweet.
3. Choose a style from the table in section 2 and open `hooks.md` at that style.
4. Fill the slots, then cut every word that is not doing work. First line under 12 words.
5. Run the checks in section 5.
6. Deliver each tweet with its hook number, so winners can be traced back to a style.

A batch is 15 to 20 tweets across at least 8 styles. Never two tweets in a row from the same style or the same proof point.

## 2. Which style carries which proof

| Style (hook numbers) | Best paired with |
|---|---|
| 06 Exact Numbers and Receipts (134 to 160) | The proof vault's headline account figures: one client's budget split across its ads, another client's purchases and cost per purchase. This is the default style |
| 15 Behind-the-Scenes and Case Studies (371 to 396) | A shoot where most of the ads were switched off and a few carried the account (counts from `stradvert-proof-vault`). Taking a proven angle and putting it in a street format |
| 11 Nobody Talks About Secrets (267 to 292) | The hit rate. The category running on numbers nobody can check |
| 04 Contrarian and Unpopular Takes (081 to 107) | UGC saturation. The host is the least important person on the shoot |
| 12 Comparisons and Before/After (293 to 318) | Showreel against ad account. One winner against a bench of five |
| 02 Expensive Mistakes (028 to 054), 07 Hard-Won Lessons (161 to 186) | Sales lessons: not asking who raises the PO, replying four days after a yes, discounting instead of cutting scope |
| 03 Turning Points (055 to 080) | Repositioning from content creator to performance agency, same contact replied inside a day |
| 10 Callouts and Pattern Interrupts (240 to 266) | Brands spending on Meta whose creative dies in three weeks |
| 13 Questions That Start Debates (319 to 344) | Pure engagement with marketers. No proof needed, never fake a stat to set one up |
| 14 Bold Predictions and Shifts (345 to 370) | AI-generated creative flooding feeds, really filmed becoming the premium |
| 18 Authority and Borrowed Credibility (449 to 474) | A client's published quotes. Press rankings, always attributed (both in `stradvert-proof-vault`) |
| 09 Lists and Frameworks (214 to 239), 08 Step-by-Step How-Tos (187 to 213) | Questions to ask any creative agency. How to test street ads from zero |
| 19 Short Punchy Openers (475 to 500) | One-line versions of any of the above |

Use sparingly, because they need personal history Ryan has not put on record: 01 Transformation Stories, 16 Advice to Your Younger Self, 17 Relatable Struggles. Never fill an [age], an income, a follower count or a "years ago" slot with a guess. Ask Ryan or pick another style.

## 3. Format for X

- One idea per tweet. Under 280 characters unless Ryan asks for a long post.
- Line breaks between beats. The first line must stand alone in the feed.
- No hashtags, no emojis, no "thread" labels, no "here's why it matters".
- No link in the tweet itself. The link goes in the first reply: `stradvert.org/proof`. Only reply with it on tweets that carry a result.
- Numbers as digits with the currency sign, in the currency each client's dashboard shows (listed in `stradvert-proof-vault`).
- British spelling. Ryan's voice: direct, casual, a bit cheeky, never corporate.
- End on the strongest line. No question tacked on for engagement unless the tweet is a style 13 question.

## 4. Rails (never break)

- Banned claim words, the client that is never named and each client's claims wording are in the account skills `stradvert-standing-facts` and `stradvert-proof-vault` (CLAUDE.md rule 9). Read them before any claim, name or number.
- A press ranking is always attributed and never sits in the same tweet as account numbers.
- A long-running client ad: confirm the current month count with Ryan before quoting it.
- Prospects and lost deals are never named.
- Links: stradvert.org/proof and the booking link in `stradvert-standing-facts` only. /apply only once Ryan confirms it is live.
- No em dashes or en dashes. Scan before sending.

## 5. Checks before delivering

- Every number traced to the proof vault.
- Character count under 280 for each tweet.
- Search the batch for the banned words in section 4 and for dash characters.
- Read the first lines on their own as a list. Any that would not stop a marketing manager gets rewritten.

## 6. After posting

Log which hook numbers were posted and their views at 48 hours in `video_out/x/` (git-ignored: post numbers never go in the public repo). When five or more results exist for a style, rank the styles and write the next batch from the top three.

Past batches: `content/x/` on branch `origin/claude/sharp-meitner-g8i00a` (read with `git show`). They are not in this checkout because they carry client figures.
