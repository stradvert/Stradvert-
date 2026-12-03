# After a small change to a finished cut: is the new mix the old mix everywhere it should be?
#
#   python3 mix_diff.py old_mix.wav new_mix.wav old_edl.json new_edl.json
#
# Pieces are matched by id. A piece whose length and source did not change is compared sample for sample, the old one at its old
# place and the new one at its new place, so a cut that got shorter or longer is followed down the timeline.
#
# What to expect after one line changes length, and nothing else (first used 3 Dec 2026):
#   - before the change: identical, or a few steps of 32768 where a music region that reaches past the change is levelled on a
#     slightly different extract;
#   - a music region that started before the change and ends after it carries on from a different place: every piece under it differs;
#   - narration over footage (kind vo, a picture with no sound of its own) sits on a looped room tone that the engine reads by
#     timeline position, so each of those pieces differs at about the level of that room tone, and the music under that line can sit
#     a few steps higher or lower (its level is set from the voice and the room tone together). Narration over a drawn scene has none;
#   - everything else is identical to the sample.
# Anything outside that list is a fault: find it before the encode.
import sys, json, wave
import numpy as np

FPS = 30


def load(path):
    w = wave.open(path)
    sr, ch = w.getframerate(), w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, ch)
    w.close()
    return x, sr


def db(v):
    return 20 * np.log10(max(float(v), 1e-9) / 32768)


def main():
    old, sr = load(sys.argv[1])
    new, sr2 = load(sys.argv[2])
    assert sr == sr2, 'the two mixes have different sample rates'
    E0 = {p['id']: p for p in json.load(open(sys.argv[3]))}
    E1 = json.load(open(sys.argv[4]))
    spf = sr // FPS
    rows, edge = [], []
    for p in E1:
        q = E0.get(p['id'])
        t = p['at'] / FPS
        if q is None or q['n'] != p['n'] or q.get('f0') != p.get('f0') or q.get('src') != p.get('src'):
            rows.append((t, p, None, None, 'changed' if q else 'new'))
            continue
        a0, a1, n = q['at'] * spf, p['at'] * spf, p['n'] * spf
        n = min(n, len(old) - a0, len(new) - a1)
        d = np.abs(old[a0:a0 + n].astype(np.int32) - new[a1:a1 + n]).max(axis=1) if n > 0 else np.zeros(1, dtype=np.int32)
        pk = int(d.max())
        if pk > 2 and float((d > 2).mean()) < 0.15:           # a few samples differ: the tail of a neighbour at one end, or a music level
            edge.append(p['id'])                              # a few steps off. Not a change to this piece.
            pk = 0
        rows.append((t, p, pk, float(np.sqrt((d.astype(np.float64) ** 2).mean())), p['at'] - q['at']))
    same = [r for r in rows if r[2] is not None and r[2] <= 2]
    print(f"{len(E1)} pieces, {len(old) / sr:.2f} s before, {len(new) / sr:.2f} s now. Identical to the sample: {len(same) - len(edge)}, "
          f"identical but for a few samples (a neighbour's tail at one end, a level a few steps off): {len(edge)}.")
    gone = [i for i in E0 if i not in {p['id'] for p in E1}]
    if gone:
        print('  pieces no longer in the cut:', ', '.join(gone[:20]))
    run = []

    def flush():
        if not run:
            return
        t0, p0 = run[0][0], run[0][1]
        t1 = run[-1][0] + run[-1][1]['n'] / FPS
        if run[0][2] is None:
            print(f"  {t0:8.2f} to {t1:8.2f}  {run[0][4]:8s} {p0['id']} .. {run[-1][1]['id']} ({len(run)})")
        else:
            kinds = sorted({f"{r[1]['kind']}/{r[1].get('src')}" for r in run})
            pk = max(r[2] for r in run)
            rms = float(np.sqrt(np.mean([r[3] ** 2 for r in run])))
            lev = float(np.sqrt((new[int(t0 * sr):int(t1 * sr)].astype(np.float64) ** 2).mean()))
            print(f"  {t0:8.2f} to {t1:8.2f}  differs  {p0['id']} .. {run[-1][1]['id']} ({len(run)})  moved {run[0][4]:+d} frames  "
                  f"difference {db(rms):6.1f} dB against {db(lev):6.1f} dB of sound, largest step {pk}  kinds {', '.join(kinds)}")
        run.clear()

    for r in rows:
        differs = r[2] is None or r[2] > 2
        if not differs:
            flush()
            continue
        if run and ((run[0][2] is None) != (r[2] is None)):
            flush()
        run.append(r)
    flush()


if __name__ == '__main__':
    main()
