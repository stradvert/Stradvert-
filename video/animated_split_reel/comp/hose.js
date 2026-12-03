// Beat 1, the hook, as a 1930s rubber hose cartoon (Lemo-Opuscar "rubber-hose" rules: greyscale only, ink outline
// constant width, pie eyes, noodle limbs, white four-finger gloves, everything breathing on the beat, characters on
// twos, film damage over the top).
import { PH, clamp, mix, pr, E, rnd, twos } from "./lib.js";

export const INK = "#141210", WHITE = "#f7f5f0", G1 = "#d9d5cc", G2 = "#b3aea4", G3 = "#8f8a80", G4 = "#6c675f", G5 = "#4a4640", G6 = "#2e2b27";
const LW = 6;

export function ink(ctx, w = LW) { ctx.lineWidth = w; ctx.strokeStyle = INK; ctx.lineJoin = "round"; ctx.lineCap = "round"; }
export function blob(ctx, fill, path, w = LW) { ctx.beginPath(); path(); ctx.fillStyle = fill; ctx.fill(); ink(ctx, w); ctx.stroke(); }

// a noodle limb: constant width tube with one smooth bend, ink edge
export function noodle(ctx, x0, y0, cx, cy, x1, y1, wid, fill = INK) {
  ctx.lineCap = "round";
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(cx, cy, x1, y1);
  ctx.strokeStyle = INK; ctx.lineWidth = wid + LW * 2; ctx.stroke();
  if (fill !== INK) { ctx.strokeStyle = fill; ctx.lineWidth = wid; ctx.stroke(); }
}
export function glove(ctx, x, y, s, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  const parts = () => {
    ctx.moveTo(-14, 6); ctx.ellipse(0, 0, 17, 15, 0, 0, Math.PI * 2);
    for (const [fx, fy, a] of [[-12, -14, -0.5], [-2, -19, -0.15], [9, -16, 0.25]]) { ctx.moveTo(fx + 7, fy); ctx.ellipse(fx, fy, 6.5, 10, a, 0, Math.PI * 2); }
    ctx.moveTo(22, 4); ctx.ellipse(16, 4, 7, 5.5, 0.6, 0, Math.PI * 2);
  };
  ctx.beginPath(); parts(); ctx.lineWidth = LW * 2 / s; ctx.strokeStyle = INK; ctx.stroke();
  ctx.beginPath(); parts(); ctx.fillStyle = WHITE; ctx.fill();
  ctx.beginPath(); ctx.ellipse(0, 18, 15, 6, 0, 0, Math.PI * 2); ctx.fillStyle = WHITE; ctx.fill(); ink(ctx, 4 / s); ctx.stroke();
  ctx.lineWidth = 2 / s; ctx.beginPath(); for (const sx of [-6, 0, 6]) { ctx.moveTo(sx, -6); ctx.lineTo(sx, 4); } ctx.stroke();
  ctx.restore();
}
// pie eye: white oval, black pupil with a wedge cut; lid 0 = open, 1 = shut
export function pieEye(ctx, x, y, rx, ry, lid, look = 0) {
  ctx.save();
  ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); ctx.fillStyle = WHITE; ctx.fill(); ink(ctx, 4); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); ctx.clip();
  const px = x + look * rx * 0.25, py = y + ry * 0.12;
  ctx.beginPath(); ctx.ellipse(px, py, rx * 0.64, ry * 0.74, 0, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill();
  ctx.beginPath(); ctx.moveTo(px, py); ctx.arc(px, py, rx, -1.35, -0.75); ctx.closePath(); ctx.fillStyle = WHITE; ctx.fill();
  if (lid > 0.01) {
    ctx.fillStyle = WHITE; ctx.fillRect(x - rx - 2, y - ry - 2, rx * 2 + 4, ry * 2 * lid + 2);
    ctx.beginPath(); ctx.moveTo(x - rx, y - ry + ry * 2 * lid); ctx.lineTo(x + rx, y - ry + ry * 2 * lid); ink(ctx, 4); ctx.stroke();
  }
  ctx.restore();
}

export function room(ctx, br) {
  // wall: wallpaper stripes with a small diamond motif, in the middle greys
  ctx.fillStyle = G3; ctx.fillRect(0, 0, 1080, 650);
  for (let x = 0; x < 1080; x += 54) { ctx.fillStyle = (x / 54) % 2 ? "#878279" : "#938e85"; ctx.fillRect(x, 0, 54, 650); }
  ctx.fillStyle = "rgba(60,56,50,0.18)";
  for (let y = 40; y < 640; y += 80) for (let x = (y / 80) % 2 ? 27 : 0; x < 1080; x += 108) {
    ctx.beginPath(); ctx.moveTo(x, y - 9); ctx.lineTo(x + 7, y); ctx.lineTo(x, y + 9); ctx.lineTo(x - 7, y); ctx.fill();
  }
  // floor: checker, squashed toward the wall
  for (let r = 0; r < 6; r++) {
    const y0 = 650 + r * 44 + r * r * 2, h = 44 + r * 4;
    for (let c = -1; c < 16; c++) { ctx.fillStyle = (r + c) % 2 ? G4 : G5; ctx.fillRect(c * 74 - r * 6, y0, 74, h); }
  }
  ctx.fillStyle = G6; ctx.fillRect(0, 636, 1080, 16); ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, 652); ctx.lineTo(1080, 652); ctx.stroke();
}

export function chart(ctx, t, ck, br) {
  // a framed chart on the wall: CPA climbing
  const x = 70, y = 70, w = 330, h = 250;
  ctx.save(); ctx.translate(x + w / 2, y + h); ctx.scale(1 + br * 0.6, 1 - br * 0.6); ctx.translate(-(x + w / 2), -(y + h));
  blob(ctx, G6, () => ctx.rect(x - 14, y - 14, w + 28, h + 28));
  blob(ctx, G1, () => ctx.rect(x, y, w, h), 4);
  ctx.fillStyle = INK; ctx.font = "54px Shrikhand"; ctx.textBaseline = "top"; ctx.fillText("CPA", x + 18, y + 10);
  ink(ctx, 4); ctx.beginPath(); ctx.moveTo(x + 22, y + 82); ctx.lineTo(x + 22, y + h - 22); ctx.lineTo(x + w - 18, y + h - 22); ctx.stroke();
  const pts = [[0, 0.1], [0.12, 0.16], [0.22, 0.12], [0.34, 0.28], [0.45, 0.24], [0.56, 0.42], [0.66, 0.38], [0.76, 0.6], [0.86, 0.66], [1, 0.95]];
  const g = Math.max(pr(t, ck.w("hook", "climbing"), 1.2, E.out3) * 0.55, pr(t, ck.w("hook", "climbing", 1), 1.4, E.out3));
  const n = g * (pts.length - 1);
  ctx.beginPath(); ink(ctx, 7);
  let ex = 0, ey = 0;
  for (let i = 0; i <= Math.ceil(n); i++) {
    const k = Math.min(1, n - (i - 1)), p = pts[i], q = pts[Math.max(0, i - 1)];
    const u = i === 0 ? 1 : clamp(k);
    ex = x + 34 + mix(q[0], p[0], u) * (w - 70); ey = y + h - 30 - mix(q[1], p[1], u) * (h - 120);
    i === 0 ? ctx.moveTo(ex, ey) : ctx.lineTo(ex, ey);
  }
  ctx.stroke();
  if (g > 0.02) { ctx.beginPath(); ctx.arc(ex, ey, 9, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill(); }
  ctx.restore();
}

export function tally(ctx, t, ck, br) {
  const x = 720, y = 70, w = 300, h = 230;
  ctx.save(); ctx.translate(x + w / 2, y + h); ctx.scale(1 + br * 0.6, 1 - br * 0.6); ctx.translate(-(x + w / 2), -(y + h));
  blob(ctx, G5, () => ctx.rect(x - 14, y - 14, w + 28, h + 28));
  blob(ctx, "#2b2a27", () => ctx.rect(x, y, w, h), 4);
  ctx.fillStyle = WHITE; ctx.font = "40px Shrikhand"; ctx.textBaseline = "top"; ctx.fillText("SEEN", x + 18, y + 8);
  // marks land on his syllables between "seen" and the end of "times" (times precomputed in main from librosa onsets)
  const marks = ck.tallyTimes;
  const n = marks.filter((m) => t >= m).length;
  const t4 = ck.w("hook", "fourth");
  for (let i = 0; i < n; i++) {
    const grp = Math.floor(i / 5), j = i % 5, gx = x + 28 + grp * 92, gy = y + 76;
    const dim = t >= t4 && i !== 3 ? 0.35 : 1;
    ctx.globalAlpha = dim;
    ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.lineCap = "round"; ctx.beginPath();
    const pop = pr(t, marks[i], 0.12, E.out3);
    if (j < 4) { ctx.moveTo(gx + j * 17, gy); ctx.lineTo(gx + j * 17 + rnd(i, 1) * 4, gy + 120 * pop); }
    else { ctx.moveTo(gx - 10, gy + 100); ctx.lineTo(gx - 10 + 82 * pop, gy + 100 - 84 * pop); }
    ctx.stroke(); ctx.globalAlpha = 1;
  }
  if (t >= t4) {
    // chalk ring round the fourth mark
    const a = pr(t, t4, 0.35, E.out3), cx = x + 28 + 3 * 17, cy = y + 136;
    ctx.strokeStyle = WHITE; ctx.lineWidth = 6; ctx.beginPath();
    for (let i = 0; i <= 40 * a; i++) { const an = -1.6 + (i / 40) * Math.PI * 2.15, r = 46 + Math.sin(i * 1.7) * 2; ctx.lineTo(cx + Math.cos(an) * r * 0.62, cy + Math.sin(an) * r); }
    ctx.stroke();
  }
  ctx.restore();
}

export function robot(ctx, t, ck, br) {
  // the algorithm: a little box robot on a side table that shrugs "not me"
  const ta = ck.w("hook", "algorithm"), sh = pr(t, ta - 0.1, 0.25, E.out3) * (1 - pr(t, ta + 1.1, 0.3));
  const shake = Math.sin(twos(t) * 26) * 0.16 * sh;
  // table
  blob(ctx, G5, () => ctx.rect(110, 545, 220, 26));
  for (const lx of [130, 290]) blob(ctx, G5, () => ctx.rect(lx, 571, 18, 90), 5);
  ctx.save(); ctx.translate(220, 545); ctx.scale(1 + br, 1 - br); ctx.rotate(shake);
  // arms up on the shrug
  const up = sh;
  noodle(ctx, -48, -70, -86, -70 - 40 * up, -92, -40 - 70 * up, 12, INK);
  noodle(ctx, 48, -70, 86, -70 - 40 * up, 92, -40 - 70 * up, 12, INK);
  glove(ctx, -94, -44 - 70 * up, 0.95, -0.4 - up * 0.6); glove(ctx, 94, -44 - 70 * up, 0.95, 0.4 + up * 0.6);
  blob(ctx, G2, () => ctx.roundRect(-58, -128, 116, 120, 18));
  blob(ctx, G1, () => ctx.roundRect(-44, -112, 88, 64, 10), 4);
  pieEye(ctx, -18, -80, 13, 17, sh > 0.3 ? 0.35 : 0, -shake * 3);
  pieEye(ctx, 18, -80, 13, 17, sh > 0.3 ? 0.35 : 0, -shake * 3);
  ink(ctx, 4); ctx.beginPath();
  if (sh > 0.3) { ctx.moveTo(-14, -34); ctx.lineTo(14, -38); } else { ctx.moveTo(-14, -36); ctx.quadraticCurveTo(0, -26, 14, -36); }
  ctx.stroke();
  ink(ctx, 5); ctx.beginPath(); ctx.moveTo(0, -128); ctx.lineTo(0, -156); ctx.stroke();
  ctx.beginPath(); ctx.arc(0, -162, 9, 0, Math.PI * 2); ctx.fillStyle = WHITE; ctx.fill(); ink(ctx, 4); ctx.stroke();
  ctx.restore();
}

export function sofa(ctx, br) {
  ctx.save(); ctx.translate(710, 700); ctx.scale(1 + br * 0.5, 1 - br * 0.5); ctx.translate(-710, -700);
  blob(ctx, G6, () => ctx.roundRect(430, 360, 560, 230, 60));
  ctx.fillStyle = "#3b3834"; for (const bx of [520, 620, 720, 820, 920]) { ctx.beginPath(); ctx.arc(bx, 430, 7, 0, Math.PI * 2); ctx.fill(); }
  blob(ctx, "#3b3834", () => ctx.roundRect(440, 540, 540, 110, 30));
  blob(ctx, G5, () => ctx.roundRect(395, 470, 90, 200, 40));
  blob(ctx, G5, () => ctx.roundRect(935, 470, 90, 200, 40));
  for (const lx of [450, 950]) blob(ctx, G6, () => ctx.rect(lx, 660, 22, 36), 5);
  ctx.restore();
}

export function viewer(ctx, t, ck, br) {
  const marks = ck.tallyTimes, n = marks.filter((m) => t >= m).length;
  const tb = ck.w("hook", "bored"), t4 = ck.w("hook", "fourth");
  const tt = twos(t);
  const asleep = t >= tb;
  const bored = n >= 4 ? (n >= 8 ? 0.62 : 0.4) : 0;
  const lid = asleep ? 1 : bored;
  const slump = pr(t, tb - 0.15, 0.5, E.out3);
  const cx = 710, base = 580;
  ctx.save(); ctx.translate(cx, base); ctx.scale(1 + br * 1.2, 1 - br * 1.2); ctx.rotate(-0.1 * slump);
  // legs dangling off the seat, big shoes
  for (const s of [-1, 1]) {
    const sw = Math.sin(tt * 6 + s) * 6 * (1 - slump);
    noodle(ctx, s * 44, -10, s * 60, 40, s * 70 + sw, 108, 20, INK);
    ctx.beginPath(); ctx.ellipse(s * 86 + sw, 118, 44, 22, s * 0.1, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill();
    ctx.beginPath(); ctx.ellipse(s * 98 + sw, 110, 10, 5, 0, 0, Math.PI * 2); ctx.fillStyle = WHITE; ctx.fill();
  }
  // bean body
  const stretch = 1 + Math.cos(tt * Math.PI * 4) * 0.02;
  ctx.save(); ctx.scale(1, stretch);
  blob(ctx, WHITE, () => { ctx.moveTo(0, -300); ctx.bezierCurveTo(120, -300, 130, -150, 110, -60); ctx.bezierCurveTo(95, 10, -95, 10, -110, -60); ctx.bezierCurveTo(-130, -150, -120, -300, 0, -300); });
  ctx.save(); ctx.beginPath(); ctx.moveTo(0, -300); ctx.bezierCurveTo(120, -300, 130, -150, 110, -60); ctx.bezierCurveTo(95, 10, -95, 10, -110, -60); ctx.bezierCurveTo(-130, -150, -120, -300, 0, -300); ctx.clip();
  ctx.fillStyle = G1; ctx.fillRect(58, -320, 90, 340); ctx.restore();
  ink(ctx); ctx.beginPath(); ctx.moveTo(0, -300); ctx.bezierCurveTo(120, -300, 130, -150, 110, -60); ctx.bezierCurveTo(95, 10, -95, 10, -110, -60); ctx.bezierCurveTo(-130, -150, -120, -300, 0, -300); ctx.stroke();
  // face
  const lookDown = asleep ? 0 : -0.4;
  pieEye(ctx, -34, -210, 26, 36, lid, lookDown);
  pieEye(ctx, 34, -210, 26, 36, lid, lookDown);
  ink(ctx, 5); ctx.beginPath();
  if (asleep) { ctx.moveTo(-20, -142); ctx.quadraticCurveTo(0, -134, 20, -142); }
  else if (n >= 8) { ctx.ellipse(0, -140, 16, 22 + Math.sin(tt * 3) * 4, 0, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill(); }
  else if (n >= 4) { ctx.moveTo(-30, -142); ctx.lineTo(30, -146); }
  else { ctx.moveTo(-46, -152); ctx.quadraticCurveTo(0, -102, 46, -152); ctx.moveTo(-52, -158); ctx.lineTo(-40, -148); ctx.moveTo(52, -158); ctx.lineTo(40, -148); }
  ctx.stroke();
  ctx.restore();
  // arms holding the phone (drops when asleep)
  const drop = slump;
  const px = 0, py = -96 + 60 * drop;
  noodle(ctx, -96, -120, -110, -60 + 30 * drop, px - 40, py + 10, 16, INK);
  noodle(ctx, 96, -120, 110, -60 + 30 * drop, px + 40, py + 10, 16, INK);
  ctx.save(); ctx.translate(px, py); ctx.rotate(0.12 * drop);
  blob(ctx, INK, () => ctx.roundRect(-36, -64, 72, 118, 12), 4);
  const glow = 0.85 + 0.15 * Math.sin(tt * 9);
  ctx.fillStyle = `rgba(247,245,240,${glow})`; ctx.fillRect(-28, -54, 56, 94);
  ctx.fillStyle = INK; ctx.font = "30px Shrikhand"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("AD", 0, -16);
  ctx.beginPath(); ctx.moveTo(-8, 10); ctx.lineTo(10, 20); ctx.lineTo(-8, 30); ctx.fill();
  ctx.restore();
  glove(ctx, px - 42, py + 14, 0.9, 0.6); glove(ctx, px + 42, py + 14, 0.9, -0.6);
  ctx.restore();
  // Z's float up once he is asleep
  if (asleep) {
    ctx.fillStyle = WHITE; ctx.strokeStyle = INK; ctx.lineWidth = 8; ctx.font = "64px Shrikhand"; ctx.textAlign = "center";
    for (let i = 0; i < 3; i++) {
      const u = ((t - tb) * 0.7 + i / 3) % 1, zx = cx + 130 + u * 90 + Math.sin(u * 7) * 12, zy = base - 330 - u * 200;
      ctx.globalAlpha = clamp(Math.sin(u * Math.PI) * 1.4); ctx.font = `${44 + u * 40}px Shrikhand`;
      ctx.strokeText("Z", zx, zy); ctx.fillText("Z", zx, zy); ctx.globalAlpha = 1;
    }
  }
}

// film damage: weave, flicker, dust, scratches, vignette (greyscale, changes every output frame)
export function damage(ctx, t) {
  const f = Math.floor(t * 30);
  const fl = (rnd(f, 3) - 0.5) * 0.08;
  ctx.fillStyle = fl > 0 ? `rgba(255,255,250,${fl})` : `rgba(0,0,0,${-fl})`; ctx.fillRect(0, 0, 1080, PH);
  for (let i = 0; i < 6; i++) {
    const x = rnd(f, i, 1) * 1080, y = rnd(f, i, 2) * PH, r = 1 + rnd(f, i, 3) * 3.5;
    ctx.fillStyle = rnd(f, i, 4) > 0.5 ? "rgba(20,18,16,0.7)" : "rgba(250,250,245,0.6)"; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  }
  const sc = Math.floor(rnd(Math.floor(t * 4), 9) * 3);
  for (let i = 0; i < sc; i++) {
    const x = rnd(Math.floor(t * 4), i, 7) * 1080 + Math.sin(t * 3 + i) * 6;
    ctx.strokeStyle = "rgba(240,240,235,0.35)"; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 4, PH); ctx.stroke();
  }
  const g = ctx.createRadialGradient(540, PH / 2, 260, 540, PH / 2, 760);
  g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,0.6)"); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, PH);
}

export function hook(ctx, t, ck) {
  const tt = twos(t);
  const br = Math.cos(tt * Math.PI * 4) * 0.025;            // breathing, one extreme per half second
  const f = Math.floor(t * 30), wx = Math.sin(f * 0.7) * 1.2 + (rnd(f, 5) > 0.97 ? 3 : 0);
  ctx.save(); ctx.translate(wx, Math.cos(f * 0.5) * 1);
  room(ctx, br); chart(ctx, t, ck, br); tally(ctx, t, ck, br); robot(ctx, t, ck, br); sofa(ctx, br); viewer(ctx, t, ck, br);
  ctx.restore();
  damage(ctx, t);
}
