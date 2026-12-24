# Live cuts: one real call, three looks

Built 23 Dec 2026 after Ryan's note on the three animated versions: only one needed to be animation, the rest should be other styles. Everything here is real footage, no cartoon worlds.

| Page | Look | What makes it work |
|---|---|---|
| `n1` | Mockumentary | Crash zooms with a focus hunt, deadpan black cards, serif lower thirds, sound that stops dead on every card |
| `n2` | Movie trailer | Letterbox, teal and amber grade, metal titles, braams, a poster made from his own cut-out, then a normal-looking scene after the credits |
| `n3` | Match analysis | Street raws, freeze frame, hand-drawn marker, a score bug and a hook / them / CTA strip |

Uses `lib.js`, `trk.py`, `matte.py`, `drive.js` and `enc.sh` from `tools/video/versus/`. Fonts are from the @fontsource packages (Cinzel, Libre Baskerville, Permanent Marker, Barlow Condensed).

Order: `edl_n.py` (cut list), `ext_n.sh` (frames), `speech_n.py` (voices, client pitched down), `trk.py`, `matte.py` for the shots with type behind his head, `audio_n.py`, `rn.sh`, `enc.sh`.

Rules learned:
- Never open on black. Frame 0 has the face and the hook on it.
- If a real recorded track is used, it sits about 20 dB under the voice.
- Follow the face with `trk.py` first, then place captions, or they land on his mouth.
- Do not name the client anywhere, and keep their voice changed.

## Rules added 24 Dec 2026

- **No generated music.** `audio_n.py` synthesises music and is retired. Use `mix_real.py`: voices, the location's own ambience (muffled during freezes) and the recorded effects pack.
- **Brand look:** Inter, black, white, yellow #F6EC12. `p1.js` is the reference for a branded breakdown. `brandEnd()` in `n1.js` and `n2.js` is the approved end card.
- `words_p.py` makes the word-by-word caption timing for `p1.js`.
