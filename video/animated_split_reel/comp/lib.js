// Shared helpers: easing, seeded noise, word clock, layout timeline.
export const W = 1080, H = 1920, FPS = 30, PH = 900;
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const mix = (a, b, k) => a + (b - a) * k;
export const pr = (t, t0, d, e) => { const x = clamp((t - t0) / d); return e ? e(x) : x; };
export const E = {
  out3: (x) => 1 - (1 - x) ** 3,
  in3: (x) => x * x * x,
  inOut: (x) => (x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2),
  outBack: (x, s = 1.9) => { x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2; },
  outExpo: (x) => (x >= 1 ? 1 : 1 - 2 ** (-10 * x)),
  smooth: (x) => x * x * (3 - 2 * x),
};
// deterministic hash noise
export function rnd(...k) {
  let h = 2166136261;
  for (const v of k) { h ^= Math.floor(v * 1000) | 0; h = Math.imul(h, 16777619); h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); }
  return ((h >>> 0) % 100000) / 100000;
}
// characters move on twos (12 fps): the time a drawing holds
export const twos = (t, fps = 12) => Math.floor(t * fps) / fps;

export const norm = (s) => s.toLowerCase().replace(/[^a-z0-9$']/g, "");
export class Clock {
  constructor(words, segs) {
    this.words = words; this.segs = segs.segs; this.dur = segs.dur; this.nf = segs.nf;
    this.beats = {};
    for (const s of this.segs) {
      const b = (this.beats[s.beat] ??= { t0: s.t0, t1: s.t1 });
      b.t0 = Math.min(b.t0, s.t0); b.t1 = Math.max(b.t1, s.t1);
    }
  }
  // start time of the nth match of a word inside a beat
  w(beat, word, nth = 0, end = false) {
    const k = norm(word);
    let hits = this.words.filter((x) => x.beat === beat && norm(x.w) === k);
    if (!hits.length) hits = this.words.filter((x) => x.beat === beat && norm(x.w).startsWith(k));
    if (!hits.length) throw new Error(`word not found: ${beat}/${word}`);
    const x = hits[Math.min(nth, hits.length - 1)];
    return end ? x.e : x.s;
  }
  b(beat) { return this.beats[beat]; }
}

// Layout: how far the cartoon panel has pushed the talking head down (0 = full-frame face, 1 = split),
// and whether a full-screen cutaway covers everything.
export function layout(ck, t) {
  const B = ck.beats;
  const END = ck.dur;
  const keys = [
    [0, 1], [B.fix.t0, 0], [B.street.t0, 1], [B.origin.t0, 1], [B.proof.t0, 1],
  ];
  let k = 1;
  // split everywhere except the fix beat (full face, type below)
  if (t >= B.fix.t0 - 0.0 && t < B.street.t0) k = 1 - pr(t, B.fix.t0, 0.28, E.inOut);
  else if (t >= B.street.t0 && t < B.street.t0 + 0.28) k = pr(t, B.street.t0, 0.28, E.inOut);
  const cut = (t >= B.origin.t0 && t < B.origin.t1) || t >= END;
  return { k, cut };
}
