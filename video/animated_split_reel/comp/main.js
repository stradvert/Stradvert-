import { W, H, FPS, PH, Clock, layout, clamp, mix, pr, E, norm } from "./lib.js";
import { hook } from "./hose.js";
import { dies, fix, street, faces, proof, offer, cta } from "./hose2.js";

const cv = document.getElementById("c"), ctx = cv.getContext("2d");
const panel = new OffscreenCanvas(W, PH), pctx = panel.getContext("2d");
const Y = "#fcef00", INK = "#050506";

const [words, segs, onsets, takes] = await Promise.all(["../words_cut.json", "../segs.json", "../onsets.json", "../takeover.json"].map((u) => fetch(u).then((r) => r.json())));
const FIX = { "romeless,": "Roamless,", "164k": "$164K", "esim": "eSIM" };
for (const w of words) { const k = w.w.toLowerCase(); if (FIX[k]) w.w = FIX[k]; }
const ck = new Clock(words, segs);
ck.tallyTimes = onsets.tally;
const shot = new Image(); shot.src = "proof_koala.jpeg"; await shot.decode();
await Promise.all(["400 60px Anton", "800 60px AX", "60px Shrikhand", "60px Fell", "60px PlayfairSC"].map((f) => document.fonts.load(f)));
const END = ck.dur, TOTAL = Math.round((END + 1.0) * FPS);

// ---- captions: short groups of the spoken words, the word being said lights up ----------------------------------
const groups = [];
{
  let g = [];
  const push = () => { if (g.length) groups.push(g); g = []; };
  words.forEach((w, i) => {
    const prev = words[i - 1];
    const len = g.reduce((a, x) => a + x.w.length + 1, 0);
    if (g.length && (w.beat !== prev.beat || w.s - prev.e > 0.3 || /[,.?]$/.test(prev.w) && g.length >= 2 || len + w.w.length > 22)) push();
    g.push(w);
  });
  push();
  groups.forEach((g, i) => { g.t0 = g[0].s - 0.04; g.t1 = groups[i + 1] ? Math.min(groups[i + 1][0].s - 0.04, g[g.length - 1].e + 0.6) : g[g.length - 1].e + 0.5; });
}
const isNum = (s) => /\d/.test(s);
function captions(t, y, style = "seam") {
  const g = groups.find((g) => t >= g.t0 && t < g.t1);
  if (!g) return;
  const period = style === "intertitle";
  const size = period ? 58 : 62;
  ctx.font = period ? `${size}px Fell` : `800 ${size}px AX`;
  const parts = g.map((w) => (period ? w.w.replace(/[,.]$/, "") : w.w.toUpperCase()));
  const sp = ctx.measureText(" ").width, ws = parts.map((p) => ctx.measureText(p).width);
  const total = ws.reduce((a, b) => a + b, 0) + sp * (parts.length - 1);
  const sc = Math.min(1, 980 / total);
  ctx.save();
  if (!period) { ctx.fillStyle = "rgba(5,5,6,0.9)"; ctx.fillRect(0, y - 52, W, 104); ctx.fillStyle = Y; ctx.fillRect(0, y + 48, W, 6); }
  ctx.translate(540, y); ctx.scale(sc, sc);
  if (period) {
    ctx.fillStyle = "#0c0a08"; ctx.fillRect(-total / 2 - 50, -62, total + 100, 124);
    ctx.strokeStyle = "#e9e1cf"; ctx.lineWidth = 3; ctx.strokeRect(-total / 2 - 38, -50, total + 76, 100); ctx.strokeRect(-total / 2 - 30, -42, total + 60, 84);
  }
  let x = -total / 2;
  ctx.textBaseline = "middle"; ctx.lineJoin = "round";
  g.forEach((w, i) => {
    const on = t >= w.s - 0.03, cur = on && (i === g.length - 1 || t < g[i + 1].s - 0.03);
    const pop = pr(t, w.s - 0.03, 0.12, E.outBack);
    ctx.save(); ctx.translate(x + ws[i] / 2, 0); const s = on ? 0.9 + 0.1 * pop : 0.9; ctx.scale(s, s);
    ctx.globalAlpha = on ? 1 : 0.0;
    if (!period) { ctx.lineWidth = 14; ctx.strokeStyle = INK; ctx.strokeText(parts[i], -ws[i] / 2, 4); }
    ctx.fillStyle = period ? "#efe8d8" : cur || isNum(parts[i]) ? Y : "#ffffff";
    ctx.fillText(parts[i], -ws[i] / 2, 4);
    ctx.restore();
    x += ws[i] + sp;
  });
  ctx.restore();
}

// ---- beat 4: two phones playing real street interviews (the video goes in behind, from the compositor) -----------
function streetPanel(c, t, screens) {
  const b = ck.b("street");
  c.fillStyle = "#101014"; c.fillRect(0, 0, W, PH);
  c.strokeStyle = "rgba(252,239,0,0.08)"; c.lineWidth = 2; for (let x = -PH; x < W; x += 46) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x + PH, PH); c.stroke(); }
  [[80, b.t0], [570, b.t0 + 0.12]].forEach(([x, t0], i) => {
    const k = pr(t, t0, 0.42, E.outBack), y = 60 + (1 - k) * -900;
    c.fillStyle = "#050506"; c.beginPath(); c.roundRect(x, y, 430, 776, 46); c.fill();
    c.strokeStyle = "#3a3a42"; c.lineWidth = 4; c.stroke();
    c.clearRect(x + 16, y + 16, 398, 744);
    // round the screen corners: mask outside the rounded screen
    c.save(); c.beginPath(); c.rect(x + 16, y + 16, 398, 744); c.roundRect(x + 16, y + 16, 398, 744, 32); c.fillStyle = "#050506"; c.fill("evenodd"); c.restore();
    screens.push({ x: x + 16, y: y + 16, w: 398, h: 744, clip: i });
    const lab = i ? "REAL STREETS" : "REAL PEOPLE", tl = i ? ck.w("street", "streets") : ck.w("street", "people");
    const kk = pr(t, tl - 0.05, 0.3, E.outBack);
    if (kk > 0) {
      c.save(); c.translate(x + 215, y + 690); c.scale(kk, kk);
      c.font = "54px Anton"; const tw = c.measureText(lab).width;
      c.fillStyle = Y; c.beginPath(); c.roundRect(-tw / 2 - 22, -38, tw + 44, 76, 12); c.fill();
      c.fillStyle = INK; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(lab, 0, 3); c.restore();
    }
  });
}

// ---- beat 8b: the real screenshot -------------------------------------------------------------------------------
function screenshotPanel(c, t, t0) {
  c.fillStyle = "#0c0c10"; c.fillRect(0, 0, W, PH);
  const k = pr(t, t0, 0.35, E.out3), push = 0.96 + 0.08 * pr(t, t0, 4.6, E.inOut);
  c.save(); c.translate(540, 430); c.scale(push, push);
  const w = 1000, h = w * shot.height / shot.width;
  c.globalAlpha = k; c.shadowColor = "rgba(252,239,0,0.35)"; c.shadowBlur = 40;
  c.fillStyle = "#ffffff"; c.beginPath(); c.roundRect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28, 18); c.fill(); c.shadowBlur = 0;
  c.drawImage(shot, -w / 2, -h / 2, w, h);
  c.restore(); c.globalAlpha = 1;
  const ta = ck.w("proof", "actual");
  const kk = pr(t, ta - 0.05, 0.3, E.outBack);
  if (kk > 0) {
    c.save(); c.translate(540, 700); c.scale(kk, kk); c.font = "64px Anton"; c.textAlign = "center"; c.textBaseline = "middle";
    const tw = c.measureText("ACTUAL SCREENSHOT").width; c.fillStyle = Y; c.beginPath(); c.roundRect(-tw / 2 - 26, -46, tw + 52, 92, 14); c.fill();
    c.fillStyle = INK; c.fillText("ACTUAL SCREENSHOT", 0, 4); c.restore();
  }
}

function endCard(t) {
  ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  const k = pr(t, END, 0.45, E.outBack), k2 = pr(t, END + 0.25, 0.4, E.out3);
  ctx.save(); ctx.translate(540, 880); ctx.scale(k, k);
  ctx.font = "170px Anton"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = Y; ctx.fillText("STRADVERT", 0, 0);
  ctx.restore();
  ctx.globalAlpha = k2; ctx.font = "800 64px AX"; ctx.textAlign = "center"; ctx.fillStyle = "#ffffff"; ctx.fillText("stradvert.org", 540, 1030); ctx.globalAlpha = 1;
  ctx.fillStyle = Y; ctx.fillRect(540 - 300 * k2, 960, 600 * k2, 8);
}

// ---- takeovers: wherever he looks away from the lens, the face panel cuts to a cartoon close-up of the same scene ---
// (re-drawn crisp at the zoom, not an upscaled bitmap). takeover.json holds [t0, t1, beat, focus x, focus y] in cut time.
const close = new OffscreenCanvas(W, H - PH), cctx = close.getContext("2d");
function drawScene(c, beat, t) {
  if (beat === "fix") fix(c, t, ck);
  else if (beat === "hook") hook(c, t, ck);
  else if (beat === "dies") dies(c, Math.min(t, ck.b("dies").t1 - 0.01), ck);
  else if (beat === "street") street(c, t, ck);
  else if (beat === "faces") faces(c, t, ck);
  else if (beat === "proof") proof(c, t, ck);
  else if (beat === "offer") offer(c, t, ck);
  else if (beat === "cta") cta(c, t, ck);
}
function takeover(t, beat) {
  const tk = takes.find(([a, b]) => t >= a && t < b);
  if (!tk) return false;
  const [a, b, , fx0, fy0, fx1, fy1, z0] = tk, CH = H - PH;
  // a hard cut in, a small rubber punch on the first frames, then a slow push (and a pan where the action moves)
  const z = z0 * (0.9 + 0.1 * pr(t, a, 0.22, E.outBack)) + 0.03 * (t - a);
  const ww = W / z, hh = CH / z, u = E.inOut(pr(t, a, b - a));
  const fx = clamp(mix(fx0, fx1, u), ww / 2, W - ww / 2), fy = clamp(mix(fy0, fy1, u), hh / 2, 885 - hh / 2);
  cctx.setTransform(1, 0, 0, 1, 0, 0); cctx.fillStyle = "#141210"; cctx.fillRect(0, 0, W, CH);
  cctx.setTransform(z, 0, 0, z, W / 2 - fx * z, CH / 2 - fy * z);
  drawScene(cctx, beat, t);
  cctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.drawImage(close, 0, PH);
  return true;
}

function beatAt(t) {
  for (const [name, b] of Object.entries(ck.beats)) if (t >= b.t0 && t < b.t1) return name;
  return "cta";
}

window.renderFrame = (f) => {
  const t = f / FPS;
  ctx.clearRect(0, 0, W, H);
  const L = layout(ck, t), screens = [];
  if (t >= END) { endCard(t); return { k: 0, cut: true, screens }; }
  const beat = beatAt(t);
  const k = L.k;
  if (k > 0.001) {
    pctx.clearRect(0, 0, W, PH);
    drawScene(pctx, beat, t);
    // a white pop on every new beat
    // each new beat irises in, the way a 1930s cartoon changes scene
    const b = ck.b(beat), ir = pr(t, b.t0, 0.3, E.out3);
    if (ir < 1 && beat !== "hook" && beat !== "fix") { pctx.save(); pctx.fillStyle = "#141210"; pctx.beginPath(); pctx.rect(0, 0, W, PH); pctx.arc(540, 420, Math.max(0.5, ir * 820), 0, Math.PI * 2, true); pctx.fill("evenodd"); pctx.restore(); }
    const dy = PH * k - PH;
    ctx.drawImage(panel, 0, dy);
    for (const s of screens) s.y += dy;
  }
  const tko = takeover(t, beat);
  captions(t, PH - 52);
  return { k, cut: false, screens, takeover: tko };
};
window.TOTAL = TOTAL;
window.ready = true;
