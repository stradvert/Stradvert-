// Beat 9: fully done for you, all you do is run the ads (Lemo-Opuscar "assembly-line-diagram" look: cream board, navy
// outline, a conveyor through labelled stations, little crew figures at work, one red button at the end).
import { createFrame, clearFrame, createFx, composite } from "./pixelfx/src/core/index.js";
import * as confetti from "./pixelfx/src/fx/ui/confetti.js";
import { PH, clamp, mix, pr, E, rnd } from "./lib.js";

const CREAM = "#f3ecdc", NAVY = "#1e2a4a", RED = "#e0473c", Y = "#fcef00", MID = "#c9d3e6", WHITE = "#ffffff";
function sh(ctx, fill, path, w = 5) { ctx.beginPath(); path(); ctx.fillStyle = fill; ctx.fill(); ctx.lineWidth = w; ctx.strokeStyle = NAVY; ctx.lineJoin = "round"; ctx.stroke(); }

function crew(ctx, x, y, t, ph, cap = Y, act = 0) {
  ctx.save(); ctx.translate(x, y);
  const a = Math.sin(t * 10 + ph) * act;
  ctx.lineCap = "round"; ctx.strokeStyle = NAVY; ctx.lineWidth = 12;
  ctx.beginPath(); ctx.moveTo(-10, -40); ctx.lineTo(-14, 0); ctx.moveTo(10, -40); ctx.lineTo(14, 0); ctx.stroke();
  sh(ctx, "#3b5bdb", () => ctx.roundRect(-24, -100, 48, 64, 14));
  ctx.lineWidth = 11; ctx.beginPath(); ctx.moveTo(18, -86); ctx.lineTo(46, -96 - a * 18); ctx.moveTo(-18, -86); ctx.lineTo(-40, -60 + a * 8); ctx.stroke();
  sh(ctx, "#f1c7a5", () => ctx.arc(0, -126, 24, 0, Math.PI * 2));
  sh(ctx, cap, () => { ctx.arc(0, -132, 25, Math.PI, 0); ctx.lineTo(36, -132); ctx.lineTo(25, -132); ctx.closePath(); }, 4);
  ctx.fillStyle = NAVY; ctx.beginPath(); ctx.arc(-8, -124, 3, 0, 7); ctx.arc(8, -124, 3, 0, 7); ctx.fill();
  ctx.restore();
}

const STATIONS = [["CONCEPTS", 150, "concepts"], ["FILMING", 410, "filming"], ["EDITING", 670, "editing"]];
const BADGES = [["UK", 150, "uk"], ["USA", 410, "usa"], ["BALI", 670, "bali"]];
const fxFrame = createFrame(270, 225), fxImg = new ImageData(270, 225), fxOff = new OffscreenCanvas(270, 225);
let conf = null;

export function offer(ctx, t, ck) {
  const b = ck.b("offer"), tfully = ck.w("offer", "fully"), trun = ck.w("offer", "run");
  ctx.fillStyle = CREAM; ctx.fillRect(0, 0, 1080, PH);
  ctx.fillStyle = "rgba(30,42,74,0.05)"; for (let x = 0; x < 1080; x += 40) for (let y = 0; y < PH; y += 40) ctx.fillRect(x, y, 2, 2);
  // header
  const hk = pr(t, tfully - 0.1, 0.35, E.outBack);
  if (hk > 0) { ctx.save(); ctx.translate(540, 92); ctx.scale(hk, hk); ctx.fillStyle = NAVY; ctx.font = "82px Anton"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("FULLY DONE FOR YOU", 0, 0); ctx.restore(); }
  // conveyor belt with turning rollers
  const BY = 640;
  sh(ctx, MID, () => ctx.roundRect(20, BY, 1040, 46, 23));
  for (let x = 50; x < 1060; x += 70) { ctx.save(); ctx.translate(x, BY + 23); ctx.rotate(-t * 6); sh(ctx, WHITE, () => ctx.arc(0, 0, 15, 0, Math.PI * 2), 4); ctx.beginPath(); ctx.moveTo(-12, 0); ctx.lineTo(12, 0); ctx.stroke(); ctx.restore(); }
  for (const lx of [80, 1000]) sh(ctx, NAVY, () => ctx.rect(lx, BY + 46, 20, 150), 0);
  // ad boxes riding the belt: a blank card picks up a bulb, a frame, a cut as it passes each station
  const speed = 170;
  for (let i = 0; i < 6; i++) {
    let x = ((t - b.t0) * speed + i * 190) % 1140 - 60;
    if (t >= trun && i === 5) continue;
    const stage = STATIONS.filter(([, sx]) => x > sx).length;
    sh(ctx, WHITE, () => ctx.roundRect(x - 44, BY - 70, 88, 70, 10), 4);
    if (stage >= 1) { ctx.fillStyle = Y; ctx.beginPath(); ctx.arc(x - 18, BY - 44, 11, 0, 7); ctx.fill(); }
    if (stage >= 2) { ctx.fillStyle = NAVY; ctx.fillRect(x + 2, BY - 56, 28, 20); }
    if (stage >= 3) { ctx.fillStyle = RED; ctx.beginPath(); ctx.moveTo(x - 10, BY - 26); ctx.lineTo(x + 6, BY - 18); ctx.lineTo(x - 10, BY - 10); ctx.fill(); }
  }
  // stations, light up when he names them
  for (const [name, sx, w] of STATIONS) {
    const on = t >= ck.w("offer", w) - 0.05, k = pr(t, ck.w("offer", w) - 0.05, 0.3, E.outBack);
    sh(ctx, on ? Y : WHITE, () => ctx.roundRect(sx - 110, 300, 220, 230, 18));
    sh(ctx, NAVY, () => ctx.rect(sx - 30, 530, 60, 110), 0);
    ctx.save(); ctx.translate(sx, 410); ctx.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k); ctx.lineWidth = 7; ctx.strokeStyle = NAVY; ctx.fillStyle = on ? WHITE : MID;
    if (name === "CONCEPTS") { ctx.beginPath(); ctx.arc(0, -16, 38, 0.75 * Math.PI, 0.25 * Math.PI); ctx.lineTo(16, 40); ctx.lineTo(-16, 40); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.fillRect(-14, 44, 28, 10); }
    else if (name === "FILMING") { ctx.beginPath(); ctx.roundRect(-52, -36, 76, 64, 8); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(24, -8); ctx.lineTo(56, -28); ctx.lineTo(56, 22); ctx.lineTo(24, 4); ctx.closePath(); ctx.fill(); ctx.stroke(); if (on && Math.floor(t * 3) % 2) { ctx.fillStyle = RED; ctx.beginPath(); ctx.arc(-36, -20, 7, 0, 7); ctx.fill(); } }
    else { ctx.beginPath(); ctx.arc(-24, 26, 14, 0, 7); ctx.arc(24, 26, 14, 0, 7); ctx.stroke(); const s = on ? Math.sin(t * 14) * 0.2 : 0; ctx.beginPath(); ctx.moveTo(-16, 14); ctx.lineTo(30 + s * 20, -40); ctx.moveTo(16, 14); ctx.lineTo(-30 - s * 20, -40); ctx.stroke(); }
    ctx.restore();
    ctx.fillStyle = NAVY; ctx.font = "44px Anton"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(name, sx, 268);
    crew(ctx, sx + 96, 620, t, sx, Y, on ? 1 : 0.3);
  }
  // where the crew are
  for (const [lab, bx, w] of BADGES) {
    const k = pr(t, ck.w("offer", w) - 0.05, 0.3, E.outBack);
    if (k <= 0) continue;
    ctx.save(); ctx.translate(bx + 96, 452 - 50); ctx.scale(k, k);
    sh(ctx, RED, () => ctx.roundRect(-52, -30, 104, 60, 30));
    ctx.fillStyle = WHITE; ctx.font = "40px Anton"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(lab, 0, 2);
    ctx.restore();
  }
  // the client and the one button
  const press = pr(t, trun - 0.08, 0.12, E.out3) * (1 - pr(t, trun + 0.25, 0.2));
  sh(ctx, NAVY, () => ctx.rect(920, 520, 80, 120), 0);
  ctx.save(); ctx.translate(960, 520 + press * 10);
  sh(ctx, "#8f2a22", () => ctx.ellipse(0, 10, 58, 22, 0, 0, Math.PI * 2));
  sh(ctx, RED, () => ctx.ellipse(0, 0, 54, 20 - press * 8, 0, 0, Math.PI * 2));
  ctx.restore();
  ctx.save(); ctx.translate(960, 420);
  ctx.font = "40px Anton"; const lw2 = ctx.measureText("RUN THE ADS").width;
  sh(ctx, Y, () => ctx.roundRect(-lw2 / 2 - 16, -30, lw2 + 32, 60, 10), 4);
  ctx.fillStyle = NAVY; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("RUN THE ADS", 0, 3);
  ctx.restore();
  ctx.save(); ctx.translate(1040, 0); ctx.scale(-1, 1); crew(ctx, 0, 640, t, 7, "#ffffff", press > 0 ? 1 : 0); ctx.restore();
  // pixel confetti from the pixelfx library when the button goes down
  if (t >= trun) {
    if (!conf || t < conf.t) conf = { fx: createFx(confetti, { x: 240, y: 150, seed: 3 }), t: trun };
    while (conf.t < t - 1e-6) { const d = Math.min(1 / 30, t - conf.t); conf.fx.update(d); conf.t += d; }
    clearFrame(fxFrame); conf.fx.draw(fxFrame);
    composite(fxFrame, fxImg.data, null); fxOff.getContext("2d").putImageData(fxImg, 0, 0);
    ctx.imageSmoothingEnabled = false; ctx.drawImage(fxOff, 0, 0, 1080, 900);
    // the finished ad flies off the end of the belt
    const k = pr(t, trun, 0.6, E.in3);
    sh(ctx, WHITE, () => ctx.roundRect(960 - 44 + k * 40, 560 - 70 - k * 600, 88, 70, 10), 4);
    ctx.fillStyle = Y; ctx.beginPath(); ctx.arc(942 + k * 40, 534 - k * 600, 11, 0, 7); ctx.fill();
  }
}
