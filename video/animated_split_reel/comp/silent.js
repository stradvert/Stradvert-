// Beat 7, the origin story, as a 1920s silent film (Lemo-Opuscar "silent-film" rules: a print in a gate between
// velvet curtains, silver greys with a little sepia, motion hand-cranked at 16 fps while flicker and grain change every
// frame, iris transitions, the subtitle as an intertitle plate).
import { clamp, mix, pr, E, rnd } from "./lib.js";

const GX = 60, GY = 290, GW = 960, GH = 1280;          // the gate, 3:4
const INK = "#16130f", K = (v) => { const c = Math.round(v * 255); return `rgb(${c},${c * 0.97 | 0},${c * 0.92 | 0})`; };
const SKIN = K(0.78), HAIR = K(0.9), TEE = K(0.93), PANTS = K(0.22), SHOE = K(0.08);

let grain = null;
function grainTiles() {
  grain = [];
  for (let k = 0; k < 4; k++) {
    const c = new OffscreenCanvas(480, 640), x = c.getContext("2d"), d = x.createImageData(480, 640);
    let s = 1234 + k * 999;
    for (let i = 0; i < d.data.length; i += 4) { s = (s * 1103515245 + 12345) & 0x7fffffff; const v = (s >> 8) & 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
    x.putImageData(d, 0, 0); grain.push(c);
  }
}

function lw(ctx, w = 5) { ctx.lineWidth = w; ctx.strokeStyle = INK; ctx.lineCap = "round"; ctx.lineJoin = "round"; }
function shape(ctx, fill, path, w = 5) { ctx.beginPath(); path(); ctx.fillStyle = fill; ctx.fill(); lw(ctx, w); ctx.stroke(); }
function limb(ctx, x0, y0, x1, y1, x2, y2, wid, col) {
  ctx.lineCap = "round"; ctx.lineJoin = "round";
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(x1, y1, x2, y2); ctx.strokeStyle = INK; ctx.lineWidth = wid + 10; ctx.stroke();
  ctx.strokeStyle = col; ctx.lineWidth = wid; ctx.stroke();
}

// cartoon Ryan: swept blond hair, white tee, dark trousers. p: { arms: [[ex,ey,hx,hy],[...]], legs, lean, mouth, eyes, mic }
export function ryan(ctx, x, y, s, p) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s * (p.flip ? -1 : 1), s); ctx.rotate(p.lean ?? 0);
  const [lA, rA] = p.arms, [lL, rL] = p.legs;
  // legs (hip at 0,-150, feet near 0)
  limb(ctx, -18, -150, lL[0], lL[1], lL[2], lL[3], 26, PANTS); limb(ctx, 18, -150, rL[0], rL[1], rL[2], rL[3], 26, PANTS);
  for (const L of [lL, rL]) shape(ctx, SHOE, () => ctx.ellipse(L[2] + 12, L[3] + 4, 26, 13, 0, 0, Math.PI * 2), 4);
  // back arm, body, front arm
  limb(ctx, -34, -290, lA[0], lA[1], lA[2], lA[3], 22, TEE);
  shape(ctx, TEE, () => { ctx.moveTo(-46, -300); ctx.quadraticCurveTo(0, -318, 46, -300); ctx.lineTo(40, -150); ctx.quadraticCurveTo(0, -140, -40, -150); ctx.closePath(); });
  shape(ctx, PANTS, () => ctx.roundRect(-42, -162, 84, 30, 8), 4);
  // head
  ctx.save(); ctx.translate(0, -320); ctx.rotate(p.tilt ?? 0);
  shape(ctx, SKIN, () => ctx.rect(-12, 0, 24, 18), 4);
  shape(ctx, SKIN, () => ctx.ellipse(0, -52, 44, 54, 0, 0, Math.PI * 2));
  shape(ctx, SKIN, () => ctx.ellipse(-44, -48, 9, 14, 0, 0, Math.PI * 2), 4);
  // the swoop: hair swept up and over to one side
  shape(ctx, HAIR, () => { ctx.moveTo(-46, -50); ctx.bezierCurveTo(-60, -120, 10, -150, 58, -112); ctx.bezierCurveTo(70, -100, 56, -84, 40, -92);
    ctx.bezierCurveTo(30, -80, 10, -96, -6, -84); ctx.bezierCurveTo(-24, -74, -34, -70, -40, -40); ctx.closePath(); });
  lw(ctx, 3); ctx.beginPath(); ctx.moveTo(-20, -116); ctx.quadraticCurveTo(14, -132, 46, -110); ctx.stroke();
  // face
  ctx.fillStyle = INK;
  if (p.eyes === "shut") { lw(ctx, 4); ctx.beginPath(); ctx.moveTo(-22, -54); ctx.lineTo(-8, -54); ctx.moveTo(10, -54); ctx.lineTo(24, -54); ctx.stroke(); }
  else for (const ex of [-15, 17]) { ctx.beginPath(); ctx.ellipse(ex, -54, 5, p.eyes === "wide" ? 9 : 7, 0, 0, Math.PI * 2); ctx.fill(); }
  lw(ctx, 4); ctx.beginPath(); ctx.moveTo(-26, -70); ctx.lineTo(-8, p.brow === "sad" ? -64 : -72); ctx.moveTo(8, p.brow === "sad" ? -64 : -72); ctx.lineTo(28, -70); ctx.stroke();
  ctx.beginPath();
  if (p.mouth === "o") { ctx.ellipse(2, -22, 9, 12, 0, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill(); }
  else if (p.mouth === "sad") { ctx.arc(2, -12, 14, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); }
  else { ctx.arc(2, -32, 18, 0.25, Math.PI - 0.25); ctx.stroke(); }
  ctx.restore();
  limb(ctx, 34, -290, rA[0], rA[1], rA[2], rA[3], 22, TEE);
  for (const A of [lA, rA]) shape(ctx, SKIN, () => ctx.arc(A[2], A[3], 14, 0, Math.PI * 2), 4);
  if (p.mic) { const [mx, my] = p.mic === "L" ? [lA[2], lA[3]] : [rA[2], rA[3]]; mic(ctx, mx, my, p.micAng ?? -0.8, 1); }
  ctx.restore();
}
export function mic(ctx, x, y, ang, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s);
  shape(ctx, K(0.15), () => ctx.roundRect(-8, -6, 16, 62, 6), 4);
  shape(ctx, K(0.55), () => ctx.arc(0, -18, 20, 0, Math.PI * 2), 4);
  lw(ctx, 2); ctx.beginPath(); for (let i = -12; i <= 12; i += 6) { ctx.moveTo(i, -34); ctx.lineTo(i, -2); } ctx.stroke();
  ctx.restore();
}
export const walk = (ph, amp = 1) => {
  const a = Math.sin(ph) * 34 * amp, b = -a;
  return [[-18 + a * 0.4, -80, -14 + a, -2 + Math.max(0, -Math.cos(ph)) * -10], [18 + b * 0.4, -80, 18 + b, -2 + Math.max(0, Math.cos(ph)) * -10]];
};
export const STAND = [[-20, -80, -26, -2], [20, -80, 26, -2]];

// --- shots -----------------------------------------------------------------------------------------------------
function ship(ctx, ts, t, lit, tOff) {
  // night sky, moon, sea
  const sky = ctx.createLinearGradient(0, 0, 0, 700); sky.addColorStop(0, K(0.12)); sky.addColorStop(1, K(0.32));
  ctx.fillStyle = sky; ctx.fillRect(0, 0, GW, GH);
  shape(ctx, K(0.92), () => ctx.arc(780, 150, 60, 0, Math.PI * 2), 4);
  for (let i = 0; i < 30; i++) { ctx.fillStyle = K(0.85); ctx.fillRect(rnd(i, 1) * GW, rnd(i, 2) * 500, 3, 3); }
  // funnel with smoke (stops when the lights go out)
  shape(ctx, K(0.3), () => { ctx.moveTo(130, 430); ctx.lineTo(160, 180); ctx.lineTo(300, 180); ctx.lineTo(330, 430); ctx.closePath(); });
  shape(ctx, K(0.75), () => ctx.rect(152, 220, 156, 40), 4);
  const puff = lit ? 1 : clamp(1 - (t - tOff) * 1.5);
  for (let i = 0; i < 5; i++) {
    const u = ((ts * 0.35 + i / 5) % 1);
    ctx.globalAlpha = 0.85 * puff * (1 - u); shape(ctx, K(0.6), () => ctx.arc(230 + u * 140 + Math.sin(u * 6) * 20, 170 - u * 200, 30 + u * 40, 0, Math.PI * 2), 4);
  }
  ctx.globalAlpha = 1;
  // deck, rail, hull with portholes
  shape(ctx, K(0.45), () => ctx.rect(-10, 700, GW + 20, 40));
  lw(ctx, 6); ctx.beginPath(); ctx.moveTo(0, 620); ctx.lineTo(GW, 620); ctx.stroke();
  for (let x = 20; x < GW; x += 60) { ctx.beginPath(); ctx.moveTo(x, 620); ctx.lineTo(x, 700); ctx.stroke(); }
  shape(ctx, K(0.2), () => { ctx.moveTo(-10, 740); ctx.lineTo(GW + 10, 740); ctx.lineTo(GW - 40, 1000); ctx.lineTo(40, 1000); ctx.closePath(); });
  for (let i = 0; i < 9; i++) {
    const on = lit || t < tOff + i * 0.09;
    shape(ctx, on ? K(0.95) : K(0.12), () => ctx.arc(110 + i * 92, 840, 22, 0, Math.PI * 2), 4);
  }
  // sea
  for (let r = 0; r < 5; r++) {
    ctx.fillStyle = K(0.16 + r * 0.04); ctx.beginPath(); ctx.moveTo(0, GH);
    for (let x = 0; x <= GW; x += 20) ctx.lineTo(x, 980 + r * 60 + Math.sin(x * 0.02 + ts * 2.4 + r) * 14);
    ctx.lineTo(GW, GH); ctx.fill();
  }
  // stage
  shape(ctx, K(0.4), () => ctx.rect(430, 680, 420, 30), 4);
}
function shotShip(ctx, ts, t, ck) {
  const tOff = ck.w("origin", "died") - 0.25;
  const lit = t < tOff;
  ship(ctx, ts, t, lit, tOff);
  // spotlight
  if (lit) { const g = ctx.createLinearGradient(0, 0, 0, 700); g.addColorStop(0, "rgba(255,250,235,0.0)"); g.addColorStop(1, "rgba(255,250,235,0.32)");
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(600, 0); ctx.lineTo(700, 0); ctx.lineTo(820, 690); ctx.lineTo(460, 690); ctx.fill(); }
  const beat = Math.floor(ts * 4) % 2;
  const sad = pr(t, tOff + 0.2, 0.4, E.out3);
  ryan(ctx, 640, 682, 1.05, {
    arms: lit ? [[-70, -250, -40, -330 + beat * 8], [70, -250, 30, -360 + beat * 6]] : [[-50, -230, -46, -170], [50, -230, 40 + 20 * (1 - sad), -180 - 80 * (1 - sad)]],
    legs: lit ? [[-24, -80, -40 + beat * 6, -2], [24, -80, 40 - beat * 6, -2]] : STAND,
    mic: "R", micAng: lit ? -2.4 : -2.4 + sad * 2.2, mouth: lit ? (beat ? "o" : "smile") : "sad", eyes: lit ? "shut" : "open", brow: lit ? "" : "sad",
    tilt: lit ? (beat ? 0.06 : -0.04) : 0.12 * sad,
  });
  if (lit) {
    // beatbox rings out of the mic
    for (let i = 0; i < 3; i++) {
      const u = (ts * 2 + i / 3) % 1; ctx.globalAlpha = 1 - u; lw(ctx, 6);
      ctx.beginPath(); ctx.arc(690, 300, 40 + u * 220, -0.9, 0.5); ctx.stroke();
    }
    ctx.globalAlpha = 1;
    // audience heads bobbing on the beat
    for (let i = 0; i < 7; i++) {
      const bx = 80 + i * 130, by = 1180 - (Math.floor(ts * 4 + i) % 2) * 12;
      shape(ctx, K(0.1), () => { ctx.arc(bx, by, 52, Math.PI, 0); ctx.lineTo(bx + 52, GH + 10); ctx.lineTo(bx - 52, GH + 10); ctx.closePath(); }, 3);
    }
  }
}
function shotHome(ctx, ts, t, ck) {
  ctx.fillStyle = K(0.62); ctx.fillRect(0, 0, GW, GH);
  for (let x = 0; x < GW; x += 80) { ctx.fillStyle = K(0.58); ctx.fillRect(x, 0, 40, 800); }
  shape(ctx, K(0.85), () => ctx.rect(560, 120, 300, 340));
  lw(ctx, 6); ctx.beginPath(); ctx.moveTo(710, 120); ctx.lineTo(710, 460); ctx.moveTo(560, 290); ctx.lineTo(860, 290); ctx.stroke();
  ctx.fillStyle = K(0.38); ctx.fillRect(0, 800, GW, GH - 800);
  // desk and laptop
  shape(ctx, K(0.32), () => ctx.rect(120, 760, 720, 40));
  for (const lx of [150, 790]) shape(ctx, K(0.32), () => ctx.rect(lx, 800, 24, 300), 4);
  shape(ctx, K(0.2), () => { ctx.moveTo(470, 760); ctx.lineTo(740, 760); ctx.lineTo(760, 770); ctx.lineTo(450, 770); ctx.closePath(); }, 4);
  shape(ctx, K(0.2), () => ctx.rect(490, 560, 230, 200), 4);
  // the screen flicks through every way of making money online
  const ic = Math.floor(ts * 6) % 6;
  ctx.fillStyle = K(0.95); ctx.fillRect(504, 574, 202, 172);
  ctx.save(); ctx.translate(605, 660); lw(ctx, 6); ctx.fillStyle = INK;
  if (ic === 0) { ctx.font = "120px PlayfairSC"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("$", 0, 6); }
  else if (ic === 1) { ctx.beginPath(); ctx.moveTo(-60, -30); ctx.lineTo(-40, -30); ctx.lineTo(-20, 30); ctx.lineTo(50, 30); ctx.lineTo(60, -10); ctx.lineTo(-30, -10); ctx.stroke(); ctx.beginPath(); ctx.arc(-10, 48, 9, 0, 7); ctx.arc(40, 48, 9, 0, 7); ctx.fill(); }
  else if (ic === 2) { ctx.strokeRect(-55, -35, 80, 60); ctx.beginPath(); ctx.moveTo(25, -10); ctx.lineTo(60, -30); ctx.lineTo(60, 30); ctx.lineTo(25, 10); ctx.stroke(); }
  else if (ic === 3) { ctx.beginPath(); ctx.moveTo(-60, 40); ctx.lineTo(-20, 0); ctx.lineTo(10, 20); ctx.lineTo(60, -40); ctx.stroke(); }
  else if (ic === 4) { ctx.strokeRect(-60, -35, 120, 70); ctx.beginPath(); ctx.moveTo(-60, -35); ctx.lineTo(0, 10); ctx.lineTo(60, -35); ctx.stroke(); }
  else { ctx.beginPath(); ctx.arc(0, 0, 45, 0, 7); ctx.stroke(); ctx.font = "60px PlayfairSC"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("?", 0, 4); }
  ctx.restore();
  const fast = Math.floor(ts * 8) % 2;
  ryan(ctx, 330, 1060, 1.0, {
    arms: [[-40, -200, 120 + fast * 20, -280 + fast * 10], [40, -260, 150, -300 + (1 - fast) * 12]],
    legs: [[-10, -60, 60, -40], [20, -60, 90, -30]], mouth: "o", eyes: "wide", tilt: 0.05 * (fast ? 1 : -1),
  });
  shape(ctx, K(0.25), () => ctx.rect(230, 900, 160, 26), 4);
}
function shotStreet(ctx, ts, t, ck) {
  const tst = ck.w("origin", "stumbled"), tsi = ck.w("origin", "street");
  const sky = ctx.createLinearGradient(0, 0, 0, 600); sky.addColorStop(0, K(0.82)); sky.addColorStop(1, K(0.7));
  ctx.fillStyle = sky; ctx.fillRect(0, 0, GW, GH);
  // shop fronts with striped awnings
  for (let i = 0; i < 3; i++) {
    const x = -40 + i * 340;
    shape(ctx, K(0.5 + (i % 2) * 0.1), () => ctx.rect(x, 140, 320, 700));
    shape(ctx, K(0.25), () => ctx.rect(x + 40, 480, 240, 300), 4);
    for (let s = 0; s < 8; s++) { ctx.fillStyle = s % 2 ? K(0.9) : K(0.3); ctx.beginPath(); ctx.moveTo(x + 10 + s * 38, 400); ctx.lineTo(x + 48 + s * 38, 400); ctx.lineTo(x + 52 + s * 38, 460); ctx.lineTo(x + 6 + s * 38, 460); ctx.fill(); }
    lw(ctx, 4); ctx.strokeRect(x + 10, 400, 304, 60);
  }
  ctx.fillStyle = K(0.55); ctx.fillRect(0, 840, GW, 60); ctx.fillStyle = K(0.4); ctx.fillRect(0, 900, GW, GH - 900);
  lw(ctx, 4); ctx.beginPath(); for (let x = 0; x < GW; x += 160) { ctx.moveTo(x, 840); ctx.lineTo(x - 40, 900); } ctx.stroke();
  // lamp post
  shape(ctx, K(0.15), () => ctx.rect(820, 300, 18, 560), 4); shape(ctx, K(0.85), () => ctx.ellipse(829, 290, 34, 26, 0, 0, Math.PI * 2), 4);
  // the microphone lying on the pavement until he trips on it
  const pick = t >= tst + 0.35;
  if (!pick) mic(ctx, 520, 880, 1.45, 1.1);
  const t0 = ck.w("origin", "and", 1);
  let x, pose;
  if (t < tst) {
    const u = pr(t, t0, tst - t0, (q) => q); x = mix(80, 460, u);
    pose = { arms: [[-30, -230, -40 + Math.sin(ts * 8) * 30, -160], [30, -230, 40 - Math.sin(ts * 8) * 30, -160]], legs: walk(ts * 8), mouth: "smile", eyes: "open" };
  } else if (t < tst + 0.5) {
    // the stumble: pitched forward, arms out, one foot hooked
    const k = pr(t, tst, 0.3, E.out3); x = 470 + k * 40;
    pose = { lean: 0.7 * k, arms: [[-70, -300, -120, -330], [70, -300, 130, -320]], legs: [[-24, -80, -60, -20], [24, -80, 10, -60]], mouth: "o", eyes: "wide" };
  } else {
    // back up, mic raised to a passer-by
    const k = pr(t, tst + 0.5, 0.3, E.outBack); x = 520;
    pose = { lean: 0.7 * (1 - k), arms: [[-40, -230, -46, -170], [80, -260, 140, -330]], legs: STAND, mic: "R", micAng: -0.3, mouth: "smile", eyes: "wide" };
  }
  ryan(ctx, x, 980, 1.0, pose);
  if (t >= tsi - 0.2) {
    // a passer-by walks in to answer
    const u = pr(t, tsi - 0.2, 0.7, E.out3), px = mix(GW + 120, 760, u);
    ctx.save(); ctx.translate(px, 980);
    shape(ctx, K(0.25), () => ctx.roundRect(-46, -300, 92, 220, 30));
    shape(ctx, K(0.78), () => ctx.ellipse(0, -360, 40, 48, 0, 0, Math.PI * 2));
    shape(ctx, K(0.15), () => { ctx.ellipse(0, -400, 70, 14, 0, 0, Math.PI * 2); });
    shape(ctx, K(0.15), () => ctx.roundRect(-36, -450, 72, 52, 12));
    for (const lx of [-20, 20]) limb(ctx, lx, -90, lx, -40, lx + Math.sin(ts * 8 + lx) * 14 * (1 - u), -2, 22, K(0.2));
    ctx.fillStyle = INK; for (const ex of [-14, 12]) { ctx.beginPath(); ctx.arc(ex, -362, 5, 0, 7); ctx.fill(); }
    ctx.restore();
  }
}

// iris: a black mask with a circular hole, r in 0..1 of the gate diagonal
function iris(ctx, r, cx = GW / 2, cy = GH / 2) {
  if (r >= 1) return;
  ctx.save(); ctx.fillStyle = INK; ctx.beginPath(); ctx.rect(0, 0, GW, GH); ctx.arc(cx, cy, Math.max(0.1, r * 820), 0, Math.PI * 2, true); ctx.fill("evenodd"); ctx.restore();
}

export function origin(ctx, t, ck) {
  if (!grain) grainTiles();
  const b = ck.b("origin");
  const ts = Math.floor(t * 16) / 16;                       // hand-cranked
  // the picture house: velvet curtains, a valance, footlight spill
  const cur = ctx.createLinearGradient(0, 0, 1080, 0);
  for (let i = 0; i <= 12; i++) cur.addColorStop(i / 12, i % 2 ? "#3a0d12" : "#5e1820");
  ctx.fillStyle = cur; ctx.fillRect(0, 0, 1080, 1920);
  const val = ctx.createLinearGradient(0, 0, 0, 220); val.addColorStop(0, "#2a080c"); val.addColorStop(1, "#6a1c25");
  ctx.fillStyle = val; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(1080, 0); ctx.lineTo(1080, 180);
  for (let x = 1080; x >= 0; x -= 90) ctx.quadraticCurveTo(x - 45, 250, x - 90, 180); ctx.fill();
  ctx.fillStyle = "#c9a24a"; ctx.fillRect(0, 196, 1080, 8);
  const spill = ctx.createRadialGradient(540, GY + GH / 2, 300, 540, GY + GH / 2, 980);
  spill.addColorStop(0, "rgba(255,240,210,0.18)"); spill.addColorStop(1, "rgba(0,0,0,0.55)"); ctx.fillStyle = spill; ctx.fillRect(0, 0, 1080, 1920);
  // the print
  const f = Math.floor(t * 30), jump = rnd(f, 11) > 0.985 ? 6 : 0;
  ctx.save(); ctx.translate(GX + Math.sin(f * 0.9) * 1.5, GY + Math.cos(f * 0.6) * 1.5 + jump);
  ctx.beginPath(); ctx.roundRect(0, 0, GW, GH, 28); ctx.clip();
  const tHome = ck.w("origin", "and", 0) - 0.15, tSt = ck.w("origin", "and", 1) - 0.12;
  const zoom = (z, fx, fy, draw) => { ctx.save(); ctx.translate(GW / 2, GH / 2); ctx.scale(z, z); ctx.translate(-fx, -fy); draw(); ctx.restore(); };
  if (t < tHome) zoom(1.32, 600, 620, () => shotShip(ctx, ts, t, ck));
  else if (t < tSt) zoom(1.3, 420, 820, () => shotHome(ctx, ts, t, ck));
  else zoom(1.28, 560, 760, () => shotStreet(ctx, ts, t, ck));
  // iris transitions between the three shots, and out at the end
  const [o0, c0] = t < tHome ? [b.t0, tHome] : t < tSt ? [tHome, tSt] : [tSt, b.t1];
  const irisR = Math.min(pr(t, o0, 0.32, E.out3), 1 - pr(t, c0 - 0.3, 0.28, E.in3));
  iris(ctx, irisR, t >= tSt ? 600 : GW / 2, t >= tSt ? 620 : GH / 2);
  // print pass: sepia, flicker, grain, scratches, dust, vignette
  ctx.globalCompositeOperation = "multiply"; ctx.fillStyle = "rgb(255,236,205)"; ctx.fillRect(0, 0, GW, GH);
  ctx.globalCompositeOperation = "overlay"; ctx.globalAlpha = 0.22;
  const gt = grain[f % 4]; ctx.drawImage(gt, -(rnd(f, 1) * 200), -(rnd(f, 2) * 200), 1440, 1920);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over";
  const fl = (rnd(f, 3) - 0.5) * 0.12; ctx.fillStyle = fl > 0 ? `rgba(255,250,240,${fl})` : `rgba(0,0,0,${-fl})`; ctx.fillRect(0, 0, GW, GH);
  for (let i = 0; i < Math.floor(rnd(Math.floor(t * 5), 4) * 3); i++) {
    const x = rnd(Math.floor(t * 5), i, 8) * GW; ctx.strokeStyle = rnd(i, f) > 0.5 ? "rgba(255,255,245,0.4)" : "rgba(20,15,10,0.4)"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 3, GH); ctx.stroke();
  }
  for (let i = 0; i < 7; i++) { ctx.fillStyle = rnd(f, i, 5) > 0.5 ? "rgba(15,12,10,0.75)" : "rgba(255,255,245,0.6)"; ctx.beginPath(); ctx.arc(rnd(f, i, 6) * GW, rnd(f, i, 7) * GH, 1.5 + rnd(f, i, 9) * 3, 0, 7); ctx.fill(); }
  const vg = ctx.createRadialGradient(GW / 2, GH / 2, 380, GW / 2, GH / 2, 900); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.7)");
  ctx.fillStyle = vg; ctx.fillRect(0, 0, GW, GH);
  ctx.restore();
  lw(ctx, 10); ctx.strokeStyle = "#0a0806"; ctx.beginPath(); ctx.roundRect(GX - 4, GY - 4, GW + 8, GH + 8, 30); ctx.stroke();
}
export const ORIGIN_GATE = { GX, GY, GW, GH };
