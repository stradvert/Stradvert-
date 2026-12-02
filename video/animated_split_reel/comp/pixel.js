// The pixel game beats (Lemo-Opuscar "pixel-rpg" grammar: a native framebuffer scaled by whole pixels, a limited
// palette, dialog boxes that type, HP bars, KO blinks). Effects come straight from the pixelfx library.
import { createFrame, clearFrame, createFx, composite, hex } from "./pixelfx/src/core/index.js";
import { rasterText, FONTS, textWidth } from "./pixelfx/src/core/font.js";
import * as poof from "./pixelfx/src/fx/spawn/poof.js";
import * as shield from "./pixelfx/src/fx/holy/divine-shield.js";
import * as chest from "./pixelfx/src/fx/pickups/chest-open.js";
import * as coins from "./pixelfx/src/fx/ui/coin-collect.js";
import * as quest from "./pixelfx/src/fx/ui/quest-complete.js";
import * as loot from "./pixelfx/src/fx/pickups/loot-beam.js";
import * as hearts from "./pixelfx/src/fx/pickups/heart-pickup.js";
import { PH, clamp, mix, pr, E, rnd } from "./lib.js";

export const PW = 270, PHN = 225, SC = 4;           // native 270x225, x4 = 1080x900
const C = Object.fromEntries(Object.entries({
  ink: "#181425", navy0: "#0b0e2a", navy1: "#1b1f4a", navy2: "#262b6e", navy3: "#3a44a0", sky: "#86e0ff", white: "#ffffff",
  silver: "#c0cbdc", grey: "#8b93af", dgrey: "#5a6988", red: "#e43b44", dred: "#9e2835", green: "#63c74d", dgreen: "#3e8948",
  gold: "#fee761", orange: "#feae34", skin: "#f2c39b", skinD: "#c28569", blond: "#f6dc8c", blondD: "#c9a55a", brown: "#733e39",
  pink: "#f6757a", purple: "#b55088", teal: "#2ce8f5", cyan: "#0099db", ground: "#3b2a28", groundL: "#5d3f35", grass: "#265c42",
}).map(([k, v]) => [k, hex(v)]));
export { C as PAL };

// --- framebuffer ---------------------------------------------------------------------------------------------
const buf = new Uint32Array(PW * PHN);
const frame = createFrame(PW, PHN);
const img = new ImageData(PW, PHN);
const off = new OffscreenCanvas(PW, PHN), octx = off.getContext("2d");
const B = {
  clear(c) { buf.fill(c); },
  px(x, y, c) { x |= 0; y |= 0; if (x >= 0 && y >= 0 && x < PW && y < PHN) buf[y * PW + x] = c; },
  rect(x, y, w, h, c) { for (let j = Math.max(0, y | 0); j < Math.min(PHN, (y + h) | 0); j++) for (let i = Math.max(0, x | 0); i < Math.min(PW, (x + w) | 0); i++) buf[j * PW + i] = c; },
  // ordered (Bayer) dither between two colours, k = share of b
  dither(x, y, w, h, a, b, k) {
    const M = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
    for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) if (i >= 0 && j >= 0 && i < PW && j < PHN)
      buf[j * PW + i] = (M[(j & 3) * 4 + (i & 3)] + 0.5) / 16 < (typeof k === "function" ? k(i, j) : k) ? b : a;
  },
  text(s, x, y, c, font = "mini", shadow = C.ink, scale = 1) {
    if (shadow != null) rasterText(s, font, (px, py) => B.rect(x + px * scale + 1, y + py * scale + 1, scale, scale, shadow));
    rasterText(s, font, (px, py) => B.rect(x + px * scale, y + py * scale, scale, scale, c));
  },
  tw: (s, font = "mini", scale = 1) => textWidth(s, font) * scale,
  sprite(s, x, y, flash = false, k = 2) {
    for (let j = 0; j < s.h; j++) for (let i = 0; i < s.w; i++) { const c = s.px[j * s.w + i]; if (c) B.rect(x + i * k, y + j * k, k, k, flash ? C.white : c); }
  },
};
export { B };

// a window: ink, white, silver border, dithered dark blue fill
export function win(x, y, w, h) {
  B.rect(x, y, w, h, C.ink); B.rect(x + 1, y + 1, w - 2, h - 2, C.white); B.rect(x + 2, y + 2, w - 4, h - 4, C.silver);
  B.dither(x + 3, y + 3, w - 6, h - 6, C.navy1, C.navy2, (i, j) => 0.15 + 0.6 * ((j - y) / h));
}
// a dialog box that types at ~38 characters a second
export function say(text, t0, t, y = 184) {
  if (t < t0) return;
  const n = Math.min(text.length, Math.floor((t - t0) * 38));
  win(6, y, PW - 12, PHN - y - 6);
  B.text(text.slice(0, n), 14, y + 10, C.white, "big");
  if (n >= text.length && Math.floor(t * 4) % 2) B.rect(PW - 20, PHN - 16, 5, 3, C.white);
}
export function hpBar(x, y, w, k) {
  B.rect(x - 1, y - 1, w + 2, 5, C.ink); B.rect(x, y, w, 3, C.dgrey);
  const col = k > 0.5 ? C.green : k > 0.25 ? C.orange : C.red;
  B.rect(x, y, Math.round(w * clamp(k)), 3, col);
}

// --- sprites built from shapes, then a 1 px ink outline --------------------------------------------------------
function sprite(w, h, draw) {
  const px = new Uint32Array(w * h);
  const S = {
    set: (x, y, c) => { if (x >= 0 && y >= 0 && x < w && y < h) px[(y | 0) * w + (x | 0)] = c; },
    rect: (x, y, ww, hh, c) => { for (let j = y; j < y + hh; j++) for (let i = x; i < x + ww; i++) S.set(i, j, c); },
    oval: (cx, cy, rx, ry, c) => { for (let j = -ry; j <= ry; j++) for (let i = -rx; i <= rx; i++) if ((i * i) / (rx * rx + 0.6) + (j * j) / (ry * ry + 0.6) <= 1) S.set(cx + i, cy + j, c); },
  };
  draw(S);
  const out = new Uint32Array(px);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (!px[y * w + x]) {
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + dx, Y = y + dy; if (X >= 0 && Y >= 0 && X < w && Y < h && px[Y * w + X]) { out[y * w + x] = C.ink; break; } }
  }
  return { w, h, px: out };
}
const person = (hair, shirt, extra) => sprite(20, 26, (S) => {
  S.rect(7, 20, 3, 5, C.navy3); S.rect(11, 20, 3, 5, C.navy3);            // legs
  S.rect(5, 12, 11, 9, shirt);                                            // body
  S.oval(10, 7, 5, 5, C.skin); S.rect(7, 12, 7, 1, C.skinD);
  S.rect(5, 1, 11, 4, hair); S.rect(5, 4, 2, 4, hair); S.set(8, 7, C.ink); S.set(12, 7, C.ink);
  if (extra) extra(S);
});
export const SPR = {
  ugc: person(C.brown, C.pink, (S) => { S.rect(16, 6, 2, 8, C.skin); S.rect(15, 2, 4, 6, C.ink); S.rect(16, 3, 2, 4, C.sky); }),
  head: sprite(22, 26, (S) => {
    S.rect(4, 19, 14, 7, C.purple); S.oval(11, 10, 8, 9, C.skin); S.rect(3, 1, 16, 5, C.ink); S.rect(3, 5, 3, 6, C.ink);
    S.set(8, 9, C.ink); S.set(14, 9, C.ink); S.rect(9, 14, 5, 3, C.dred); S.rect(10, 15, 3, 1, C.pink);
  }),
  studio: sprite(24, 26, (S) => {
    S.rect(11, 14, 2, 11, C.dgrey); S.rect(5, 23, 14, 2, C.dgrey); S.rect(8, 20, 2, 4, C.dgrey); S.rect(14, 20, 2, 4, C.dgrey);
    S.rect(4, 5, 14, 10, C.grey); S.rect(4, 5, 14, 2, C.silver); S.oval(19, 10, 3, 4, C.dgrey); S.oval(19, 10, 1, 2, C.sky);
    S.oval(7, 2, 3, 3, C.dgrey); S.oval(14, 2, 3, 3, C.dgrey); S.set(6, 8, C.red);
  }),
  ai: sprite(20, 26, (S) => {
    S.rect(9, 0, 2, 3, C.grey); S.set(9, 0, C.red); S.rect(4, 3, 12, 9, C.silver); S.rect(6, 6, 3, 2, C.teal); S.rect(11, 6, 3, 2, C.teal);
    S.rect(7, 10, 6, 1, C.dgrey); S.rect(5, 13, 10, 8, C.grey); S.rect(8, 15, 4, 3, C.teal); S.rect(6, 21, 3, 4, C.dgrey); S.rect(11, 21, 3, 4, C.dgrey);
  }),
  hero: person(C.blond, C.white, (S) => { S.rect(4, 0, 12, 2, C.blond); S.rect(14, 2, 3, 3, C.blondD); }),
  heroCam: person(C.blond, C.white, (S) => { S.rect(4, 0, 12, 2, C.blond); S.rect(14, 2, 3, 3, C.blondD); S.rect(14, 11, 6, 5, C.dgrey); S.set(19, 13, C.sky); }),
  phone: sprite(22, 34, (S) => {
    S.rect(1, 0, 20, 34, C.navy0); S.rect(3, 3, 16, 26, C.sky); S.rect(3, 3, 16, 4, C.white);
    for (let j = 0; j < 7; j++) S.rect(8, 11 + j, Math.max(1, 7 - Math.abs(3 - j) * 2), 1, C.red);
    S.rect(5, 22, 12, 2, C.white); S.rect(5, 25, 8, 1, C.white); S.rect(9, 31, 4, 1, C.grey);
  }),
  scroll: sprite(26, 18, (S) => { S.rect(3, 3, 20, 12, C.gold); S.oval(3, 9, 3, 7, C.orange); S.oval(23, 9, 3, 7, C.orange); for (let i = 0; i < 4; i++) S.rect(7, 6 + i * 2, 12 - (i % 2) * 4, 1, C.brown); }),
  sign: sprite(14, 22, (S) => { S.rect(6, 6, 2, 16, C.brown); S.rect(0, 0, 14, 8, C.groundL); S.rect(1, 1, 12, 6, C.orange); }),
  hourglass: sprite(12, 16, (S) => { S.rect(0, 0, 12, 2, C.brown); S.rect(0, 14, 12, 2, C.brown); S.oval(6, 5, 4, 3, C.sky); S.oval(6, 11, 4, 3, C.sky); S.rect(5, 7, 2, 2, C.sky); }),
};

// --- effects: created at their start time and stepped forward on the frame clock -----------------------------------
const live = new Map();
function fxAt(key, mod, opts, t0, t, layer = null) {
  if (t < t0) return;
  let e = live.get(key);
  if (!e || t < e.t) { e = { fx: createFx(mod, opts), t: t0 }; live.set(key, e); }
  while (e.t < t - 1e-6) { const d = Math.min(1 / 30, t - e.t); e.fx.update(d); e.t += d; }
  if (!e.fx.done()) e.fx.draw(frame, layer);
}

function present(ctx) {
  composite(frame, img.data, buf);
  octx.putImageData(img, 0, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(off, 0, 0, PW * SC, PHN * SC);
}

function bg(night = false) {
  B.dither(0, 0, PW, 140, night ? C.navy0 : C.navy1, night ? C.navy1 : C.navy2, (i, j) => j / 140);
  for (let i = 0; i < 40; i++) B.px(rnd(i, 1) * PW, rnd(i, 2) * 120, rnd(i, 3) > 0.7 ? C.white : C.grey);
  B.rect(0, 140, PW, 3, C.grass); B.rect(0, 143, PW, 82, C.ground);
  B.dither(0, 143, PW, 40, C.ground, C.groundL, 0.25);
}
const ko = (t, tk) => t >= tk && t < tk + 0.24 && Math.floor((t - tk) * 15) % 2 === 0;

// ===== beat 2: every creative dies in about three weeks ==========================================================
export function dies(ctx, t, ck) {
  B.clear(C.navy0); clearFrame(frame); bg();
  const tc = ck.w("dies", "creative"), tth = ck.w("dies", "three"), tw = ck.w("dies", "weeks", 0, true);
  const kos = [["ugc", "UGC", SPR.ugc, ck.w("dies", "ugc")], ["head", "TALKING", SPR.head, ck.w("dies", "talking")],
    ["studio", "STUDIO", SPR.studio, ck.w("dies", "studio")], ["ai", "AI", SPR.ai, ck.w("dies", "ai")]];
  const names2 = { head: "HEAD" };
  const week = t >= tth ? 3 : t >= tc + (tth - tc) * 0.5 ? 2 : 1;
  win(6, 6, 74, 24); B.text(`WEEK ${week}`, 14, 14, C.gold, "big");
  const hp = 1 - 0.88 * pr(t, tc, tw - tc + 0.2, E.inOut);
  kos.forEach(([k, name, spr, tk], i) => {
    const x = 33 + i * 66, feet = 150;
    const gone = t >= tk + 0.24;
    if (!gone) {
      const bob = Math.floor(t * 4 + i) % 2;
      B.sprite(spr, x - spr.w, feet - spr.h * 2 - bob, ko(t, tk));
      hpBar(x - 20, feet - spr.h * 2 - 10, 40, t >= tk ? 0 : hp);
    }
    B.text(name, x - (B.tw(name) >> 1), 156, gone ? C.dgrey : C.white);
    if (names2[k]) B.text(names2[k], x - (B.tw(names2[k]) >> 1), 163, gone ? C.dgrey : C.white);
    fxAt(`poof${i}`, poof, { x, y: feet, seed: 21 + i }, tk + 0.2, t);
  });
  say("EVERY CREATIVE DIES.", ck.w("dies", "every"), t);
  present(ctx);
}

// ===== beat 6: one Roamless ad, 16 months and still running ======================================================
export function roam(ctx, t, ck) {
  B.clear(C.navy0); clearFrame(frame); bg(true);
  const t0 = ck.b("roam").t0, tf = ck.w("roam", "filmed"), tm = ck.w("roam", "months", 0, true), ts = ck.w("roam", "still");
  const drop = pr(t, t0, 0.45, E.outBack);
  const px = 135, feet = 150;
  win(70, 6, 130, 34);
  B.text("ROAMLESS", 135 - (B.tw("ROAMLESS", "big") >> 1), 12, C.white, "big");
  B.text("ESIM AD", 135 - (B.tw("ESIM AD") >> 1), 27, C.sky);
  // the month counter: one page tears off per month
  const m = Math.max(1, Math.min(16, 1 + Math.floor(15 * pr(t, tf, Math.max(0.3, tm - tf), (x) => x))));
  win(8, 56, 58, 48); B.text("MONTH", 37 - (B.tw("MONTH") >> 1), 64, C.silver);
  B.text(String(m), 37 - (B.tw(String(m), "big", 2) >> 1), 76, C.gold, "big", C.ink, 2);
  const tick = tf + (Math.max(0.3, tm - tf) * (m - 1)) / 15;
  if (m > 1 && t - tick < 0.4) { const u = (t - tick) / 0.4; B.rect(66 + u * 40, 60 + u * u * 70, 10, 12, C.white); B.rect(67 + u * 40, 61 + u * u * 70, 8, 2, C.red); }
  if (t >= t0) {
    fxAt("shield", shield, { x: px, y: feet + 2, seed: 3, light: 1.2 }, t0 + 0.35, t, "back");
    B.sprite(SPR.phone, px - 22, Math.round(feet - 68 - (1 - drop) * 160));
    fxAt("shieldF", shield, { x: px, y: feet + 2, seed: 3, light: 1.2 }, t0 + 0.35, t, "front");
    hpBar(px - 20, feet + 6, 40, 1);
  }
  say("STILL RUNNING", ts, t);
  present(ctx);
}

// ===== beat 8a: one hour in Manchester, $164k in the first 30 days ================================================
export function proof(ctx, t, ck) {
  B.clear(C.navy0); clearFrame(frame); bg();
  const t0 = ck.b("proof").t0, tp = ck.w("proof", "pulse"), tg = ck.w("proof", "generated"), td = ck.w("proof", "dollars", 0, true);
  const t30 = ck.w("proof", "30"), tdays = ck.w("proof", "days", 0, true), tand = ck.w("proof", "we", 1);
  if (t < tand) {
    // walk to the Manchester sign with a camera; an hourglass marks the hour
    const u = pr(t, t0, tp - t0 + 0.4, E.inOut), hx = mix(10, 150, u);
    B.sprite(SPR.sign, 214, 106); win(150, 70, 110, 26); B.text("MANCHESTER", 160, 80, C.white, "big");
    const step = Math.floor(t * 8) % 2;
    B.sprite(SPR.heroCam, Math.round(hx), 98 - (u < 1 ? step : 0));
    win(6, 6, 80, 30); B.sprite(SPR.hourglass, 12, 9, false, 1); B.text("1 HOUR", 30, 15, C.gold, "big");
    if (t >= tp) { const k = pr(t, tp, 0.2, E.out3); win(40, 36 + (1 - k) * 10, 190, 26); B.text("PULSE OF POTENTIAL", 135 - (B.tw("PULSE OF POTENTIAL", "big") >> 1), 45 + (1 - k) * 10, C.white, "big"); }
  } else {
    fxAt("chest", chest, { x: 135, y: 160, seed: 4 }, tand, t);
    fxAt("coins", coins, { x: 135, y: 160, count: 12, seed: 5 }, tg + 0.3, t);
    const v = Math.round(164 * pr(t, tg, Math.max(0.4, td - tg), E.out3));
    win(6, 6, 96, 30); B.text(`$${v}K`, 14, 12, C.gold, "big", C.ink, 2);
    if (t >= t30) { win(196, 6, 68, 24); B.text("30 DAYS", 203, 14, C.white, "big"); }
    fxAt("quest", quest, { x: 135, y: 74, text: "$164K", seed: 8 }, t30 - 0.1, t);
  }
  present(ctx);
}

// ===== beat 10: book a call, free concept ==========================================================================
export function cta(ctx, t, ck) {
  B.clear(C.navy0); clearFrame(frame); bg(true);
  const t0 = ck.b("cta").t0, tb = ck.w("cta", "book"), tfree = ck.w("cta", "free"), tev = ck.w("cta", "even");
  B.sprite(SPR.hero, 40, 98 - (Math.floor(t * 3) % 2));
  if (t < tev) fxAt("chest2", chest, { x: 165, y: 160, seed: 9 }, tfree - 0.6, t);
  if (t >= tfree) {
    fxAt("loot", loot, { x: 165, y: 160, seed: 2 }, tfree, t, "back");
    const k = pr(t, tfree + 0.2, 0.5, E.outBack), sy = mix(140, 70, k);
    if (t < tev) B.sprite(SPR.scroll, 139, Math.round(sy - 10));
  }
  if (t >= tev) {
    // the hero holds the scroll up, hearts pop
    B.sprite(SPR.scroll, 38, 62);
    fxAt("heart", hearts, { x: 64, y: 70, seed: 1 }, tev + 0.3, t);
  }
  say(t >= tfree ? "FREE CONCEPT" : "BOOK A CALL", t >= tfree ? tfree : tb, t);
  present(ctx);
}
