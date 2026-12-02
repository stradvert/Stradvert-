// Beat 5: every face is different, so every cut is a brand new ad (Lemo-Opuscar "pip-simulation" look: a flat cream
// board, a crowd of small round characters, each one an individual, sorted by the story).
import { PH, clamp, mix, pr, E, rnd } from "./lib.js";

const CREAM = "#efe7d6", INK = "#22202a", Y = "#fcef00";
const SKIN = ["#f6d3b8", "#eab48f", "#d39a72", "#b87a52", "#8d5a3b", "#6b4029", "#f1c7a5", "#c68863"];
const HAIR = ["#1d1a1a", "#4a2f22", "#7a4a2a", "#c9963d", "#e6cf84", "#a33b2a", "#8a8a8a", "#2b2b3a"];
const SHIRT = ["#e4573d", "#3d7be4", "#2fb37b", "#f2b134", "#8d5ad6", "#ec6ba3", "#2ab4c6", "#5a5f73", "#ffffff", "#1f2a44"];
const N = 60, COLS = 6, ROWS = 10;

const people = Array.from({ length: N }, (_, i) => ({
  skin: SKIN[Math.floor(rnd(i, 1) * SKIN.length)], hair: HAIR[Math.floor(rnd(i, 2) * HAIR.length)],
  shirt: SHIRT[Math.floor(rnd(i, 3) * SHIRT.length)], style: Math.floor(rnd(i, 4) * 6), glasses: rnd(i, 5) > 0.75,
  mouth: Math.floor(rnd(i, 6) * 3), x: 70 + rnd(i, 7) * 940, y: 260 + rnd(i, 8) * 520, s: 0.8 + rnd(i, 9) * 0.35, ph: rnd(i, 10) * 6.28,
}));
people.sort((a, b) => a.y - b.y);

function face(ctx, p, x, y, s, t, talk) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.lineWidth = 4; ctx.strokeStyle = INK; ctx.lineJoin = "round";
  // shoulders
  ctx.beginPath(); ctx.ellipse(0, 48, 40, 26, 0, Math.PI, 0); ctx.fillStyle = p.shirt; ctx.fill(); ctx.stroke();
  // head
  ctx.beginPath(); ctx.arc(0, 0, 30, 0, Math.PI * 2); ctx.fillStyle = p.skin; ctx.fill(); ctx.stroke();
  ctx.fillStyle = p.hair; ctx.beginPath();
  if (p.style === 0) { ctx.arc(0, -4, 31, Math.PI * 1.05, Math.PI * 1.95); ctx.fill(); }
  else if (p.style === 1) { ctx.arc(0, -2, 32, Math.PI * 0.95, Math.PI * 2.05); ctx.lineTo(32, 26); ctx.lineTo(24, 26); ctx.lineTo(22, 0); ctx.lineTo(-22, 0); ctx.lineTo(-24, 26); ctx.lineTo(-32, 26); ctx.fill(); }
  else if (p.style === 2) { ctx.arc(0, -6, 30, Math.PI, 0); ctx.fill(); ctx.beginPath(); ctx.arc(0, -36, 11, 0, Math.PI * 2); ctx.fill(); }
  else if (p.style === 3) { ctx.fillStyle = p.shirt; ctx.arc(0, -8, 31, Math.PI, 0); ctx.fill(); ctx.fillRect(-33, -10, 66, 8); }
  else if (p.style === 4) { for (let k = -3; k <= 3; k++) { ctx.moveTo(k * 9 + 9, -22); ctx.arc(k * 9, -22, 9, 0, Math.PI * 2); } ctx.fill(); }
  if (p.style !== 5) { ctx.beginPath(); ctx.arc(0, 0, 30, 0, Math.PI * 2); ctx.stroke(); }
  // eyes, glasses, mouth
  ctx.fillStyle = INK; for (const ex of [-10, 10]) { ctx.beginPath(); ctx.arc(ex, 2, 3.4, 0, Math.PI * 2); ctx.fill(); }
  if (p.glasses) { ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(-10, 2, 8, 0, Math.PI * 2); ctx.moveTo(18, 2); ctx.arc(10, 2, 8, 0, Math.PI * 2); ctx.moveTo(-2, 2); ctx.lineTo(2, 2); ctx.stroke(); }
  ctx.lineWidth = 3.5; ctx.beginPath();
  const open = talk ? Math.abs(Math.sin(t * 14 + p.ph)) : 0;
  if (open > 0.3) { ctx.ellipse(0, 15, 7, 3 + open * 5, 0, 0, Math.PI * 2); ctx.fillStyle = "#7a2a2a"; ctx.fill(); ctx.stroke(); }
  else if (p.mouth === 0) { ctx.arc(0, 11, 9, 0.2, Math.PI - 0.2); ctx.stroke(); }
  else if (p.mouth === 1) { ctx.moveTo(-7, 16); ctx.lineTo(7, 16); ctx.stroke(); }
  else { ctx.arc(0, 18, 6, Math.PI + 0.3, -0.3); ctx.stroke(); }
  ctx.restore();
}

export function faces(ctx, t, ck) {
  const b = ck.b("faces"), tcut = ck.w("faces", "cut"), tfat = ck.w("faces", "format");
  ctx.fillStyle = CREAM; ctx.fillRect(0, 0, 1080, PH);
  ctx.strokeStyle = "rgba(34,32,42,0.06)"; ctx.lineWidth = 2;
  for (let x = 0; x < 1080; x += 60) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, PH); ctx.stroke(); }
  for (let y = 0; y < PH; y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(1080, y); ctx.stroke(); }
  // the crowd walks in, then every face jumps into its own ad tile
  const tw = 1080 / COLS, th = 82;
  people.forEach((p, i) => {
    const enter = pr(t, b.t0 + (i % 12) * 0.03, 0.4, E.outBack);
    const go = pr(t, tcut - 0.2 + (i / N) * 0.9, 0.42, E.inOut);
    const col = i % COLS, row = Math.floor(i / COLS);
    const gx = col * tw + tw / 2, gy = 150 + row * th;
    const bob = Math.sin(t * 7 + p.ph) * 4 * (1 - go);
    const x = mix(p.x, gx, go), y = mix(p.y + (1 - enter) * 500, gy + 8, go) + bob;
    const s = mix(p.s * 1.05, 0.62, go);
    if (go > 0.02) {
      // tile: a little ad card with a play mark
      const k = go;
      ctx.save(); ctx.globalAlpha = k;
      ctx.fillStyle = "#ffffff"; ctx.strokeStyle = INK; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.roundRect(gx - tw / 2 + 10, gy - th / 2 + 6, tw - 20, th - 8, 10); ctx.fill(); ctx.stroke();
      ctx.fillStyle = Y; ctx.strokeStyle = INK; ctx.beginPath(); ctx.moveTo(gx + 44, gy - 12); ctx.lineTo(gx + 62, gy - 2); ctx.lineTo(gx + 44, gy + 8); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.restore();
    }
    face(ctx, p, x - (go > 0.5 ? 18 * go : 0), y, s, t, go < 0.1 && t > b.t0 + 0.3);
  });
  // a fatigue meter that never moves
  const m = pr(t, tfat - 0.1, 0.3, E.outBack);
  if (m > 0) {
    ctx.save(); ctx.translate(540, 70); ctx.scale(m, m);
    ctx.fillStyle = INK; ctx.beginPath(); ctx.roundRect(-300, -46, 600, 92, 46); ctx.fill();
    ctx.fillStyle = "#ffffff"; ctx.font = "800 44px AX"; ctx.textBaseline = "middle"; ctx.fillText("FATIGUE", -270, 2);
    ctx.fillStyle = "#3a3846"; ctx.beginPath(); ctx.roundRect(-40, -16, 310, 32, 16); ctx.fill();
    const wob = 6 + Math.sin(t * 20) * 3;
    ctx.fillStyle = Y; ctx.beginPath(); ctx.roundRect(-40, -16, wob * 2, 32, 16); ctx.fill();
    ctx.restore();
  }
}

// Beat 4: real people on real streets, one question. A flat street; the mic hops from person to person as he talks.
const STREET = [
  { x: 150, s: 1.6, p: people[3] }, { x: 350, s: 1.75, p: people[17] }, { x: 560, s: 1.6, p: people[29] },
  { x: 760, s: 1.75, p: people[41] }, { x: 950, s: 1.6, p: people[52] },
];
export function street(ctx, t, ck) {
  const b = ck.b("street");
  const sky = ctx.createLinearGradient(0, 0, 0, PH); sky.addColorStop(0, "#bfe3f2"); sky.addColorStop(1, "#eaf4f2");
  ctx.fillStyle = sky; ctx.fillRect(0, 0, 1080, PH);
  // buildings and shop fronts
  const cols = ["#e8a87c", "#c38d9e", "#85cdca", "#e27d60", "#f2c14e", "#7ea8be"];
  for (let i = 0; i < 6; i++) {
    const x = i * 190 - 20, h = 330 + (i % 3) * 70;
    ctx.fillStyle = cols[i]; ctx.strokeStyle = INK; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.rect(x, 560 - h, 190, h); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "rgba(255,255,255,0.7)";
    for (let r = 0; r < 3; r++) for (let c = 0; c < 2; c++) { ctx.fillRect(x + 30 + c * 80, 560 - h + 40 + r * 80, 46, 50); ctx.strokeRect(x + 30 + c * 80, 560 - h + 40 + r * 80, 46, 50); }
    for (let s = 0; s < 6; s++) { ctx.fillStyle = s % 2 ? "#ffffff" : cols[(i + 2) % 6]; ctx.fillRect(x + s * 32, 470, 32, 40); }
    ctx.strokeRect(x, 470, 190, 40);
  }
  ctx.fillStyle = "#d6d0c4"; ctx.fillRect(0, 560, 1080, PH - 560);
  ctx.strokeStyle = "rgba(34,32,42,0.25)"; ctx.lineWidth = 3;
  for (let x = -200; x < 1080; x += 120) { ctx.beginPath(); ctx.moveTo(x, 560); ctx.lineTo(x - 120, PH); ctx.stroke(); }
  // who has the mic: it hops on each phrase
  const hops = [b.t0, ck.w("street", "real"), ck.w("street", "streets"), ck.w("street", "question"), ck.w("street", "problem")];
  let who = 0; hops.forEach((h, i) => { if (t >= h - 0.05) who = i; });
  const hp = pr(t, hops[who] - 0.05, 0.22, E.outBack);
  STREET.forEach((q, i) => {
    const enter = pr(t, b.t0 + i * 0.05, 0.35, E.outBack);
    face(ctx, q.p, q.x, 640 + (1 - enter) * 400 + Math.sin(t * 6 + i) * 3, q.s, t, i === who);
  });
  // the interviewer's arm and mic come in from the bottom
  const from = STREET[Math.max(0, who - 1)], to = STREET[who];
  const mx = mix(who ? from.x : to.x, to.x, hp) + 40, my = 640 + 40;
  ctx.strokeStyle = INK; ctx.lineCap = "round"; ctx.lineWidth = 46; ctx.beginPath(); ctx.moveTo(mx + 120, PH + 30); ctx.quadraticCurveTo(mx + 90, my + 140, mx, my + 40); ctx.stroke();
  ctx.strokeStyle = "#1f2a44"; ctx.lineWidth = 36; ctx.stroke();
  ctx.save(); ctx.translate(mx, my); ctx.rotate(-0.25);
  ctx.fillStyle = INK; ctx.beginPath(); ctx.roundRect(-11, 0, 22, 110, 8); ctx.fill();
  ctx.fillStyle = Y; ctx.beginPath(); ctx.roundRect(-30, 30, 60, 48, 8); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.stroke();
  ctx.fillStyle = "#3a3846"; ctx.beginPath(); ctx.arc(0, -6, 30, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();
  // speech bubble with the one question
  const tq = ck.w("street", "question"), kq = pr(t, tq - 0.05, 0.25, E.outBack) * (1 - pr(t, tq + 1.1, 0.2));
  if (kq > 0) {
    ctx.save(); ctx.translate(STREET[3].x, 380); ctx.scale(kq, kq);
    ctx.fillStyle = "#ffffff"; ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.roundRect(-70, -70, 140, 120, 30); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-10, 50); ctx.lineTo(0, 90); ctx.lineTo(20, 50); ctx.fill();
    ctx.fillStyle = INK; ctx.font = "100px Anton"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("?", 0, -6);
    ctx.restore();
  }
  // chips for the spoken words
  [["REAL PEOPLE", ck.w("street", "people"), 300, 120], ["REAL STREETS", ck.w("street", "streets"), 780, 120]].forEach(([lab, tl, x, y]) => {
    const k = pr(t, tl - 0.05, 0.3, E.outBack); if (k <= 0) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.font = "62px Anton"; const tw = ctx.measureText(lab).width;
    ctx.fillStyle = Y; ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.roundRect(-tw / 2 - 24, -42, tw + 48, 84, 14); ctx.fill(); ctx.stroke();
    ctx.fillStyle = INK; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(lab, 0, 4); ctx.restore();
  });
}
