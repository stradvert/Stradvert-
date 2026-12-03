// The whole story in one world: the 1930s rubber hose cartoon from the hook (Lemo-Opuscar "rubber-hose" rules:
// greyscale only, constant ink line, pie eyes, noodle limbs, white gloves, everything breathing on the beat, characters
// on twos, film damage, period title cards). One cast carries it: the bored viewer on his sofa, the ads that die,
// cartoon Ryan with his microphone.
import { INK, WHITE, G1, G2, G3, G4, G5, G6, ink, blob, noodle, glove, pieEye, room, sofa, damage } from "./hose.js";
import { ryan, mic, walk, STAND } from "./silent.js";
import { PH, clamp, mix, pr, E, rnd, twos } from "./lib.js";

const VIS = 790;                                 // the caption strip covers the panel below this line
const breath = (t) => Math.cos(twos(t) * Math.PI * 4) * 0.025;
function stage(ctx, t, draw) {
  const f = Math.floor(t * 30), wx = Math.sin(f * 0.7) * 1.2 + (rnd(f, 5) > 0.97 ? 3 : 0);
  ctx.save(); ctx.translate(wx, Math.cos(f * 0.5)); draw(); ctx.restore();
  damage(ctx, t);
}
function title(ctx, text, x, y, size, k = 1, wave = 0, t = 0) {
  // Shrikhand, white face, heavy ink outline, ink drop shadow; letters can hop in a travelling wave
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
  ctx.font = `${size}px Shrikhand`; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
  const w = ctx.measureText(text).width; let cx = -w / 2;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i], cw = ctx.measureText(ch).width, hop = wave ? Math.max(0, Math.sin(twos(t) * 9 - i * 0.6)) * wave : 0;
    ctx.fillStyle = INK; ctx.fillText(ch, cx + size * 0.06, size * 0.08 - hop);
    ctx.lineWidth = size * 0.14; ctx.strokeStyle = INK; ctx.strokeText(ch, cx, -hop);
    ctx.fillStyle = WHITE; ctx.fillText(ch, cx, -hop);
    cx += cw;
  }
  ctx.restore();
}
function plate(ctx, text, x, y, size = 34, k = 1) {
  // a small period label plate: near-black with a white double rule
  if (k <= 0.01) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
  ctx.font = `${size}px Shrikhand`; const w = ctx.measureText(text).width + size * 1.1, h = size * 1.6;
  ctx.fillStyle = "#151311"; ctx.fillRect(-w / 2, -h / 2, w, h);
  ctx.strokeStyle = WHITE; ctx.lineWidth = 2.5; ctx.strokeRect(-w / 2 + 6, -h / 2 + 6, w - 12, h - 12); ctx.strokeRect(-w / 2 + 11, -h / 2 + 11, w - 22, h - 22);
  ctx.fillStyle = WHITE; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(text, 0, 2);
  ctx.restore();
}
function iris(ctx, r, cx = 540, cy = 400) {
  if (r >= 1) return;
  ctx.save(); ctx.fillStyle = INK; ctx.beginPath(); ctx.rect(0, 0, 1080, PH); ctx.arc(cx, cy, Math.max(0.5, r * 800), 0, Math.PI * 2, true); ctx.fill("evenodd"); ctx.restore();
}
function zzz(ctx, t, x, y) {
  ctx.fillStyle = WHITE; ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.textAlign = "center";
  for (let i = 0; i < 3; i++) {
    const u = (t * 0.7 + i / 3) % 1; ctx.globalAlpha = clamp(Math.sin(u * Math.PI) * 1.4); ctx.font = `${36 + u * 34}px Shrikhand`;
    ctx.strokeText("Z", x + u * 70 + Math.sin(u * 7) * 10, y - u * 170); ctx.fillText("Z", x + u * 70 + Math.sin(u * 7) * 10, y - u * 170);
  }
  ctx.globalAlpha = 1;
}
function stars(ctx, x, y, r, k, t) {
  // ink stars bursting out
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + 0.3, d = r * k, sx = x + Math.cos(a) * d, sy = y + Math.sin(a) * d * 0.8, sz = 18 * (1 - k * 0.6);
    ctx.save(); ctx.translate(sx, sy); ctx.rotate(t * 4 + i);
    ctx.beginPath(); for (let j = 0; j < 10; j++) { const rr = j % 2 ? sz * 0.45 : sz; ctx.lineTo(Math.cos(j * Math.PI / 5) * rr, Math.sin(j * Math.PI / 5) * rr); }
    ctx.closePath(); ctx.fillStyle = i % 2 ? WHITE : G1; ctx.fill(); ink(ctx, 3); ctx.stroke(); ctx.restore();
  }
}

// ---- a rubber hose bean: body, pie eyes, noodle limbs, gloves, big shoes ------------------------------------------
function bean(ctx, x, y, s, t, o = {}) {
  const tt = twos(t), b = breath(t + (o.ph || 0));
  const H = o.h || 260, Wd = o.w || 120, fill = o.fill || WHITE;
  ctx.save(); ctx.translate(x, y); ctx.scale(s * (1 + b), s * (1 - b)); ctx.rotate(o.lean || 0);
  // legs
  const lp = o.walk ? walk(tt * 9, 0.8) : null;
  for (const [i, sd] of [[0, -1], [1, 1]]) {
    const fx = lp ? sd * 26 + (lp[i][2] - sd * 18) * 0.9 : sd * 34, fy = lp ? lp[i][3] : 0;
    noodle(ctx, sd * 26, -60, sd * 32, -30, fx, fy - 8, 18, INK);
    ctx.beginPath(); ctx.ellipse(fx + sd * 10, fy, 34, 17, 0, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill();
    ctx.beginPath(); ctx.ellipse(fx + sd * 20, fy - 6, 8, 4, 0, 0, Math.PI * 2); ctx.fillStyle = WHITE; ctx.fill();
  }
  // body
  const top = -H, bw = Wd / 2;
  const path = () => { ctx.moveTo(0, top); ctx.bezierCurveTo(bw * 1.15, top, bw * 1.2, top + H * 0.45, bw, -70); ctx.bezierCurveTo(bw * 0.9, -40, -bw * 0.9, -40, -bw, -70); ctx.bezierCurveTo(-bw * 1.2, top + H * 0.45, -bw * 1.15, top, 0, top); };
  ctx.beginPath(); path(); ctx.fillStyle = fill; ctx.fill();
  ctx.save(); ctx.beginPath(); path(); ctx.clip(); ctx.fillStyle = "rgba(0,0,0,0.12)"; ctx.fillRect(bw * 0.45, top - 10, bw, H); ctx.restore();
  ink(ctx); ctx.beginPath(); path(); ctx.stroke();
  // face
  const ey = top + H * 0.28, lid = o.lid ?? 0;
  if (o.dead) {
    ink(ctx, 5); for (const ex of [-22, 22]) { ctx.beginPath(); ctx.moveTo(ex - 11, ey - 11); ctx.lineTo(ex + 11, ey + 11); ctx.moveTo(ex + 11, ey - 11); ctx.lineTo(ex - 11, ey + 11); ctx.stroke(); }
  } else { pieEye(ctx, -22, ey, 17, 24, lid, o.look || 0); pieEye(ctx, 22, ey, 17, 24, lid, o.look || 0); }
  ink(ctx, 5); ctx.beginPath(); const my = top + H * 0.5;
  const m = o.mouth || "smile";
  if (m === "o" || (m === "talk" && Math.sin(tt * 18) > 0)) { ctx.ellipse(0, my, 11, 15, 0, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill(); }
  else if (m === "flat") { ctx.moveTo(-20, my); ctx.lineTo(20, my); ctx.stroke(); }
  else if (m === "grin") { ctx.moveTo(-34, my - 8); ctx.quadraticCurveTo(0, my + 34, 34, my - 8); ctx.closePath(); ctx.fillStyle = INK; ctx.fill(); ctx.stroke(); }
  else { ctx.moveTo(-28, my - 6); ctx.quadraticCurveTo(0, my + 22, 28, my - 6); ctx.stroke(); }
  // hats
  if (o.hat === "bowler") { blob(ctx, INK, () => { ctx.ellipse(0, top + 4, 70, 14, 0, 0, Math.PI * 2); }); blob(ctx, INK, () => ctx.ellipse(0, top - 22, 44, 34, 0, Math.PI, 0)); }
  if (o.hat === "top") { blob(ctx, INK, () => ctx.ellipse(0, top + 4, 66, 12, 0, 0, Math.PI * 2)); blob(ctx, INK, () => ctx.rect(-36, top - 92, 72, 94)); ctx.fillStyle = WHITE; ctx.fillRect(-36, top - 22, 72, 12); }
  if (o.hat === "flower") { blob(ctx, G2, () => ctx.ellipse(0, top + 2, 60, 12, 0, 0, Math.PI * 2)); blob(ctx, G2, () => ctx.ellipse(0, top - 14, 38, 26, 0, Math.PI, 0)); for (let i = 0; i < 5; i++) blob(ctx, WHITE, () => ctx.arc(30 + Math.cos(i * 1.256) * 9, top - 30 + Math.sin(i * 1.256) * 9, 7, 0, Math.PI * 2), 3); }
  if (o.beard) { blob(ctx, WHITE, () => { ctx.moveTo(-40, my - 14); ctx.quadraticCurveTo(-30, my + 70 * o.beard, 0, my + 110 * o.beard); ctx.quadraticCurveTo(30, my + 70 * o.beard, 40, my - 14); ctx.quadraticCurveTo(0, my + 8, -40, my - 14); }, 4); }
  // arms
  const [la, ra] = o.arms || [[-90, -150], [90, -150]];
  noodle(ctx, -bw + 6, -H * 0.55, -bw - 30, -H * 0.45, la[0], la[1], 15, INK);
  noodle(ctx, bw - 6, -H * 0.55, bw + 30, -H * 0.45, ra[0], ra[1], 15, INK);
  if (o.holdR) o.holdR(ctx, ra[0], ra[1]);
  glove(ctx, la[0], la[1], 0.85, -0.4); glove(ctx, ra[0], ra[1], 0.85, 0.4);
  ctx.restore();
}

// ---- an ad: a little phone-shaped character with a screen for a face -------------------------------------------
function adGuy(ctx, x, y, s, t, o = {}) {
  const tt = twos(t), b = breath(t + (o.ph || 0)) * (o.dead ? 0 : 1);
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  if (o.fall) { ctx.translate(-60 * o.fall, 0); ctx.rotate(-Math.PI / 2 * o.fall); }
  ctx.scale(1 + b, 1 - b);
  const dance = o.dance ? Math.sin(tt * 10 + (o.ph || 0)) : 0, tired = o.tired || 0;
  // legs and shoes
  for (const sd of [-1, 1]) {
    const kick = o.dance ? Math.max(0, sd * dance) * 26 : 0;
    noodle(ctx, sd * 24, -40, sd * 30, -20, sd * (32 + kick), -6 - kick * 0.6, 16, INK);
    ctx.beginPath(); ctx.ellipse(sd * (40 + kick), -2 - kick * 0.6, 28, 14, 0, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill();
  }
  // the phone body
  blob(ctx, G6, () => ctx.roundRect(-62, -230, 124, 196, 22));
  blob(ctx, o.old ? G1 : WHITE, () => ctx.roundRect(-50, -216, 100, 150, 12), 4);
  ctx.fillStyle = G4; ctx.beginPath(); ctx.arc(0, -50, 7, 0, Math.PI * 2); ctx.fill();
  // face on the screen
  const lid = o.dead ? 0 : clamp(tired * 0.6 + (o.old ? 0.45 : 0));
  if (o.dead) { ink(ctx, 5); for (const ex of [-20, 20]) { ctx.beginPath(); ctx.moveTo(ex - 10, -176); ctx.lineTo(ex + 10, -156); ctx.moveTo(ex + 10, -176); ctx.lineTo(ex - 10, -156); ctx.stroke(); } }
  else { pieEye(ctx, -20, -166, 14, 19, lid); pieEye(ctx, 20, -166, 14, 19, lid); }
  ink(ctx, 4); ctx.beginPath();
  if (o.dead) { ctx.moveTo(-14, -112); ctx.quadraticCurveTo(0, -124, 14, -112); ctx.stroke(); }
  else if (tired > 0.5 || o.old) { ctx.moveTo(-16, -114); ctx.lineTo(16, -118); ctx.stroke(); }
  else { ctx.moveTo(-22, -126); ctx.quadraticCurveTo(0, -100, 22, -126); ctx.stroke(); }
  if (o.icon) o.icon(ctx);
  if (o.old) {
    // a long white beard, wrinkles, a cane
    blob(ctx, WHITE, () => { ctx.moveTo(-34, -118); ctx.quadraticCurveTo(-30, -40 * o.old, 0, -20 - 60 * o.old); ctx.quadraticCurveTo(30, -40 * o.old, 34, -118); ctx.quadraticCurveTo(0, -104, -34, -118); }, 4);
    ink(ctx, 2.5); for (const wy of [-198, -192]) { ctx.beginPath(); ctx.moveTo(-18, wy); ctx.quadraticCurveTo(0, wy - 5, 18, wy); ctx.stroke(); }
  }
  if (o.top) { blob(ctx, INK, () => ctx.ellipse(0, -232, 56, 11, 0, 0, Math.PI * 2)); blob(ctx, INK, () => ctx.rect(-30, -310, 60, 80)); ctx.fillStyle = WHITE; ctx.fillRect(-30, -250, 60, 10);
    blob(ctx, INK, () => { ctx.moveTo(0, -60); ctx.lineTo(-24, -72); ctx.lineTo(-24, -48); ctx.closePath(); ctx.moveTo(0, -60); ctx.lineTo(24, -72); ctx.lineTo(24, -48); ctx.closePath(); }, 3); }
  // arms
  const up = o.dead ? 0 : (o.dance ? 0.5 + 0.5 * dance : 0) * (1 - tired);
  const la = o.armsL || [-110, -150 - up * 90], ra = o.armsR || [110, -150 - (o.dance ? 0.5 - 0.5 * dance : 0) * 90 * (1 - tired)];
  noodle(ctx, -60, -150, -90, -150, la[0], la[1], 14, INK); noodle(ctx, 60, -150, 90, -150, ra[0], ra[1], 14, INK);
  if (o.cane) { ink(ctx, 9); ctx.beginPath(); ctx.moveTo(ra[0], ra[1]); ctx.lineTo(ra[0] + 10, -2); ctx.stroke(); ctx.beginPath(); ctx.arc(ra[0] - 10, ra[1], 18, Math.PI * 1.1, 0); ctx.stroke(); }
  glove(ctx, la[0], la[1], 0.8, -0.4); glove(ctx, ra[0], ra[1], 0.8, 0.4);
  if (o.dead && o.flower) { ink(ctx, 4); ctx.beginPath(); ctx.moveTo(la[0], la[1]); ctx.lineTo(la[0] + 6, la[1] - 50); ctx.stroke(); for (let i = 0; i < 5; i++) blob(ctx, WHITE, () => ctx.arc(la[0] + 6 + Math.cos(i * 1.256) * 10, la[1] - 54 + Math.sin(i * 1.256) * 10, 8, 0, Math.PI * 2), 3); }
  ctx.restore();
}
function ghost(ctx, x, y, s, k) {
  // the ad's ghost: a pale copy with a halo, floating up and fading
  if (k <= 0 || k >= 1) return;
  ctx.save(); ctx.globalAlpha = 0.75 * Math.sin(Math.PI * k); ctx.translate(x, y - 260 * k * s); ctx.scale(s, s);
  blob(ctx, WHITE, () => { ctx.moveTo(-48, -40); ctx.lineTo(-48, -200); ctx.quadraticCurveTo(0, -250, 48, -200); ctx.lineTo(48, -40); for (let i = 0; i < 4; i++) ctx.quadraticCurveTo(36 - i * 24, -20, 24 - i * 24, -40); ctx.closePath(); }, 4);
  ink(ctx, 4); ctx.beginPath(); ctx.ellipse(0, -262, 36, 10, 0, 0, Math.PI * 2); ctx.stroke();
  ctx.fillStyle = INK; for (const ex of [-16, 16]) { ctx.beginPath(); ctx.ellipse(ex, -170, 6, 9, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}
const ICONS = {
  ugc: (ctx) => { ink(ctx, 4); ctx.strokeRect(-12, -98, 24, 26); ctx.beginPath(); ctx.arc(0, -86, 6, 0, Math.PI * 2); ctx.stroke(); },
  head: (ctx) => { blob(ctx, G2, () => ctx.arc(0, -86, 13, 0, Math.PI * 2), 3); },
  studio: (ctx) => { blob(ctx, INK, () => ctx.rect(-16, -96, 32, 20), 2); ctx.fillStyle = WHITE; for (let i = 0; i < 4; i++) ctx.fillRect(-14 + i * 8, -94, 4, 6); },
  ai: (ctx) => { ctx.fillStyle = INK; ctx.beginPath(); for (let j = 0; j < 8; j++) { const r = j % 2 ? 5 : 15; ctx.lineTo(Math.cos(j * Math.PI / 4) * r, -86 + Math.sin(j * Math.PI / 4) * r); } ctx.fill(); },
};

// ===== beat 2: every creative dies in about three weeks: UGC, talking head, studio, AI =========================
export function dies(ctx, t, ck) {
  const b = ck.b("dies"), tc = ck.w("dies", "creative"), tth = ck.w("dies", "three");
  const week = t >= tth ? 3 : t >= mix(tc, tth, 0.5) ? 2 : 1, tired = pr(t, tc, (tth + 0.6) - tc);
  stage(ctx, t, () => {
    const br = breath(t);
    room(ctx, br);
    // wall calendar counting the weeks
    blob(ctx, G6, () => ctx.rect(60, 60, 300, 230)); blob(ctx, WHITE, () => ctx.rect(74, 92, 272, 184), 4);
    ctx.fillStyle = INK; ctx.fillRect(74, 92, 272, 48);
    ctx.fillStyle = WHITE; ctx.font = "34px Shrikhand"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("WEEK", 210, 117);
    ctx.fillStyle = INK; ctx.font = "120px Shrikhand"; ctx.fillText(String(week), 210, 212);
    const flip = t - (week === 3 ? tth : week === 2 ? mix(tc, tth, 0.5) : b.t0);
    if (flip < 0.3 && week > 1) { const u = flip / 0.3; ctx.save(); ctx.translate(210, 140); ctx.scale(1, 1 - u); ctx.fillStyle = G1; ctx.fillRect(-136, 0, 272, 136); ink(ctx, 4); ctx.strokeRect(-136, 0, 272, 136); ctx.restore(); }
    // the viewer, still on his sofa, unimpressed
    ctx.save(); ctx.translate(880, 0); ctx.scale(0.62, 0.62); ctx.translate(-710, 300); sofa(ctx, br * 0.6);
    bean(ctx, 710, 600, 1, t, { lid: 0.55, mouth: t > tth ? "o" : "flat", arms: [[-70, -110], [70, -110]] }); ctx.restore();
    // the four ads perform, tire as the weeks go by, and keel over as he names them
    const ads = [["ugc", "UGC"], ["talking", "TALKING HEAD"], ["studio", "STUDIO"], ["ai", "AI"]];
    ads.forEach(([w, lab], i) => {
      const td = ck.w("dies", w), x = 110 + i * 170, enter = pr(t, b.t0 + i * 0.12, 0.45, E.outBack);
      const fall = pr(t, td + 0.15, 0.28, E.in3);
      const xx = mix(-150, x, enter);
      adGuy(ctx, xx, 670, 0.95, t, { dance: t < td, tired: t < td ? tired : 0, dead: t >= td + 0.15, fall, flower: true, ph: i * 1.3, icon: ICONS[w === "talking" ? "head" : w] });
      ghost(ctx, x - 40, 640, 0.75, pr(t, td + 0.4, 1.3));
      plate(ctx, lab, x, i % 2 ? 360 : 420, lab.length > 6 ? 30 : 40, pr(t, td - 0.05, 0.25, E.outBack));
    });
  });
}

// ===== beat 3: the fix isn't better ads, it's ads that don't get old =============================================
export function fix(ctx, t, ck) {
  const b = ck.b("fix"), tf = ck.w("fix", "fix"), tb = ck.w("fix", "actually"), ta = ck.w("fix", "ads"), tf2 = ck.w("fix", "fix", 1);
  stage(ctx, t, () => {
    if (t < tf2 - 0.1) {
      room(ctx, breath(t));
      plate(ctx, "THE FIX", 540, 110, 62, pr(t, tf - 0.05, 0.3, E.outBack));
      // a fancy BETTER AD struts in... and gets old on the spot
      const k = pr(t, tb - 0.1, 0.5, E.outBack), old = pr(t, ta + 0.15, 0.5, E.out3);
      if (k > 0) {
        adGuy(ctx, mix(1250, 600, k), 690, 1.15, t, { top: old < 0.5, old: old > 0 ? old : 0, cane: old > 0.3, dance: old < 0.1, ph: 2,
          armsL: [-150, -260], icon: null });
        // the sign it carries
        ctx.save(); ctx.translate(mix(1250, 600, k) - 175, 690 - 330 * 1.15 + old * 60); ctx.rotate(-0.08 - old * 0.35);
        blob(ctx, G1, () => ctx.rect(-150, -60, 300, 110)); ink(ctx, 7); ctx.beginPath(); ctx.moveTo(0, 50); ctx.lineTo(0, 150); ctx.stroke();
        ctx.fillStyle = INK; ctx.font = "54px Shrikhand"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("BETTER ADS", 0, -4);
        if (old > 0.4) { ink(ctx, 14); const x = pr(t, ta + 0.35, 0.2); ctx.beginPath(); ctx.moveTo(-140, -50); ctx.lineTo(-140 + 280 * x, -50 + 90 * x); if (x > 0.99) { ctx.moveTo(140, -50); ctx.lineTo(-140, 40); } ctx.stroke(); }
        ctx.restore();
        if (old > 0) ctx.globalAlpha = 1;
      }
      iris(ctx, 1 - pr(t, tf2 - 0.38, 0.28, E.in3), 600, 420);
    } else {
      // the title card, words landing as he says them, two fresh young ads dancing either side
      ctx.fillStyle = G5; ctx.fillRect(0, 0, 1080, PH);
      for (let i = 0; i < 1080; i += 60) { ctx.fillStyle = (i / 60) % 2 ? "#433f3a" : "#4d4943"; ctx.fillRect(i, 0, 60, PH); }
      blob(ctx, "#151311", () => ctx.rect(150, 160, 780, 400), 8);
      ctx.strokeStyle = WHITE; ctx.lineWidth = 4; ctx.strokeRect(172, 182, 736, 356); ctx.strokeRect(184, 194, 712, 332);
      for (const [cx, cy] of [[172, 182], [908, 182], [172, 538], [908, 538]]) { ctx.beginPath(); ctx.arc(cx, cy, 14, 0, Math.PI * 2); ctx.fillStyle = WHITE; ctx.fill(); ctx.beginPath(); ctx.arc(cx, cy, 7, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill(); }
      // lay each line out by measured word widths, so the words never run together
      const lines = [[["ADS", "ads", 1], ["THAT", "that", 0]], [["DON'T", "don't", 0], ["GET", "get", 0], ["OLD", "old", 0]]];
      const size = 78; ctx.font = `${size}px Shrikhand`; const gap = size * 0.34;
      lines.forEach((ln, li) => {
        const ws = ln.map(([txt]) => ctx.measureText(txt).width), total = ws.reduce((a, b) => a + b, 0) + gap * (ln.length - 1);
        let x = 540 - total / 2;
        ln.forEach(([txt, w, nth], i) => { const tw = ck.w("fix", w, nth); title(ctx, txt, x + ws[i] / 2, li ? 430 : 290, size, pr(t, tw - 0.04, 0.22, E.outBack), 10, t); ctx.font = `${size}px Shrikhand`; x += ws[i] + gap; });
      });
      adGuy(ctx, 90, 760, 0.75, t, { dance: true, ph: 0.4, icon: ICONS.ugc }); adGuy(ctx, 990, 760, 0.75, t, { dance: true, ph: 2.1, icon: ICONS.head });
      iris(ctx, pr(t, tf2 - 0.1, 0.32, E.out3), 540, 360);
    }
  });
}

// ===== beat 4: street interviews, real people, real streets, asking questions ========================================
function street_set(ctx, t, ck) {
  ctx.fillStyle = G2; ctx.fillRect(0, 0, 1080, 560);
  // shop fronts
  const fronts = [[0, G3, "#857f76"], [360, G4, "#5f5a53"], [720, G3, "#857f76"]];
  fronts.forEach(([x, c1, c2], i) => {
    blob(ctx, c1, () => ctx.rect(x, 40, 360, 540));
    for (let y = 60; y < 300; y += 22) { ctx.strokeStyle = "rgba(20,18,16,0.25)"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 360, y); ctx.stroke(); }
    blob(ctx, G1, () => ctx.rect(x + 60, 330, 240, 220), 5);
    for (let s = 0; s < 9; s++) { ctx.fillStyle = s % 2 ? WHITE : c2; ctx.beginPath(); ctx.moveTo(x + 20 + s * 36, 300); ctx.lineTo(x + 56 + s * 36, 300); ctx.lineTo(x + 60 + s * 36, 350); ctx.lineTo(x + 16 + s * 36, 350); ctx.fill(); }
    ink(ctx, 5); ctx.strokeRect(x + 16, 300, 328, 50);
  });
  const ts = ck.w("street", "street");
  plate(ctx, "STREET INTERVIEWS", 600, 90, 50, pr(t, ts - 0.05, 0.3, E.outBack));
  // pavement
  for (let r = 0; r < 4; r++) for (let c = -1; c < 16; c++) { ctx.fillStyle = (r + c) % 2 ? G4 : G5; ctx.fillRect(c * 80 - r * 8, 580 + r * 60, 80, 60); }
  blob(ctx, G6, () => ctx.rect(-10, 566, 1100, 18), 4);
  // lamp post, breathing
  const br = breath(t);
  ctx.save(); ctx.translate(990, 580); ctx.scale(1 - br, 1 + br);
  blob(ctx, INK, () => ctx.rect(-9, -470, 18, 470), 3); blob(ctx, G1, () => ctx.roundRect(-34, -540, 68, 74, 14));
  ctx.restore();
}
export function street(ctx, t, ck) {
  const b = ck.b("street");
  const people = [{ x: 520, fill: G1, hat: "bowler", h: 250, w: 120 }, { x: 700, fill: WHITE, hat: "flower", h: 230, w: 140 }, { x: 870, fill: G2, hat: null, h: 280, w: 110 }];
  const cues = [ck.w("street", "real"), ck.w("street", "real", 1), ck.w("street", "asking"), ck.w("street", "problem")];
  let who = -1; cues.forEach((c, i) => { if (t >= c - 0.05) who = Math.min(i, 2); });
  if (t >= cues[3] - 0.05) who = 0;
  stage(ctx, t, () => {
    street_set(ctx, t, ck);
    people.forEach((p, i) => {
      const enter = pr(t, b.t0 + 0.3 + i * 0.25, 0.6, E.out3);
      const talking = i === who;
      bean(ctx, mix(1250 + i * 120, p.x, enter), 700, 0.82, t, { fill: p.fill, hat: p.hat, h: p.h, w: p.w, walk: enter < 1, ph: i,
        mouth: talking ? "talk" : "smile", look: -0.6, arms: talking ? [[-80, -170], [-30, -200]] : [[-80, -110], [80, -110]] });
    });
    // cartoon Ryan with the mic: the arm stretches rubber-hose style to whoever is talking
    const tx = who >= 0 ? people[who].x - 70 : 330;
    const k = who >= 0 ? pr(t, cues[Math.max(0, Math.min(who, 3))] - 0.05, 0.3, E.outBack) : 0;
    const handX = mix(80, (tx - 230) / 0.82, k), handY = -320;
    ryan(ctx, 230, 700, 0.82, { arms: [[-40, -230, -46, -170], [80 + handX * 0.4, -300, handX, handY]], legs: STAND, mic: "R", micAng: -0.2, mouth: "smile", eyes: "open" });
    // the one question
    const tq = ck.w("street", "questions"), kq = pr(t, tq - 0.05, 0.25, E.outBack) * (1 - pr(t, tq + 1.2, 0.2));
    if (kq > 0) { ctx.save(); ctx.translate(110, 250); ctx.scale(kq, kq); blob(ctx, WHITE, () => ctx.ellipse(0, 0, 70, 58, 0, 0, Math.PI * 2)); blob(ctx, WHITE, () => ctx.arc(30, 70, 14, 0, Math.PI * 2), 4); ctx.fillStyle = INK; ctx.font = "84px Shrikhand"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("?", 0, 4); ctx.restore(); }
    const tp = ck.w("street", "problem"), kp = pr(t, tp - 0.05, 0.25, E.outBack);
    if (kp > 0) { ctx.save(); ctx.translate(people[0].x + 40, 300); ctx.scale(kp, kp); blob(ctx, WHITE, () => ctx.ellipse(0, 0, 60, 50, 0, 0, Math.PI * 2)); ctx.fillStyle = INK; ctx.font = "80px Shrikhand"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("!", 0, 4); ctx.restore(); }
  });
}

// ===== beat 5: every face is different, the format cannot fatigue ================================================
const FACE_STYLES = Array.from({ length: 24 }, (_, i) => ({ hat: ["bowler", "flower", null, "top"][i % 4], fill: [WHITE, G1, G2, "#c9c4ba"][Math.floor(i / 4) % 4], eyes: 0.6 + rnd(i, 1) * 0.5, mouth: ["grin", "o", "smile"][i % 3], glasses: i % 5 === 2 }));
function miniFace(ctx, st, x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  blob(ctx, st.fill, () => ctx.ellipse(0, 0, 60, 70, 0, 0, Math.PI * 2));
  pieEye(ctx, -20, -10, 13 * st.eyes, 18 * st.eyes, 0); pieEye(ctx, 20, -10, 13 * st.eyes, 18 * st.eyes, 0);
  if (st.glasses) { ink(ctx, 4); ctx.beginPath(); ctx.arc(-20, -10, 20, 0, Math.PI * 2); ctx.moveTo(40, -10); ctx.arc(20, -10, 20, 0, Math.PI * 2); ctx.stroke(); }
  ink(ctx, 5); ctx.beginPath();
  if (st.mouth === "o") { ctx.ellipse(0, 32, 9, 12, 0, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill(); } else { ctx.moveTo(-24, 24); ctx.quadraticCurveTo(0, 50, 24, 24); ctx.stroke(); }
  if (st.hat === "bowler") { blob(ctx, INK, () => ctx.ellipse(0, -62, 62, 12, 0, 0, Math.PI * 2)); blob(ctx, INK, () => ctx.ellipse(0, -80, 38, 28, 0, Math.PI, 0)); }
  if (st.hat === "top") { blob(ctx, INK, () => ctx.ellipse(0, -62, 58, 10, 0, 0, Math.PI * 2)); blob(ctx, INK, () => ctx.rect(-30, -130, 60, 68)); }
  if (st.hat === "flower") { for (let i = 0; i < 5; i++) blob(ctx, WHITE, () => ctx.arc(34 + Math.cos(i * 1.256) * 10, -58 + Math.sin(i * 1.256) * 10, 9, 0, Math.PI * 2), 3); }
  ctx.restore();
}
export function faces(ctx, t, ck) {
  const b = ck.b("faces"), tfat = ck.w("faces", "fatigue"), tcut = ck.w("faces", "cut");
  stage(ctx, t, () => {
    const br = breath(t); room(ctx, br);
    // the fatigue gauge on the wall, needle parked at zero
    const kg = pr(t, tfat - 0.1, 0.3, E.outBack);
    ctx.save(); ctx.translate(200, 230); ctx.scale(0.7 + 0.3 * kg, 0.7 + 0.3 * kg);
    blob(ctx, G6, () => ctx.arc(0, 0, 130, Math.PI, 0)); blob(ctx, WHITE, () => ctx.arc(0, 0, 110, Math.PI, 0), 4);
    ink(ctx, 4); for (let i = 0; i <= 8; i++) { const a = Math.PI + (i / 8) * Math.PI; ctx.beginPath(); ctx.moveTo(Math.cos(a) * 92, Math.sin(a) * 92); ctx.lineTo(Math.cos(a) * 108, Math.sin(a) * 108); ctx.stroke(); }
    const na = Math.PI + 0.12 + Math.sin(t * 22) * 0.04; ink(ctx, 8); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(na) * 88, Math.sin(na) * 88); ctx.stroke();
    ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(0, 0, 14, 0, Math.PI * 2); ctx.fill();
    ctx.font = "34px Shrikhand"; ctx.textAlign = "center"; ctx.fillText("FATIGUE", 0, 46);
    ctx.restore();
    sofa(ctx, br);
    // the viewer is wide awake now, leaning in, a new face on his phone at every cut
    const lean = pr(t, b.t0, 0.5, E.out3);
    const n = Math.floor(Math.max(0, t - b.t0) / 0.33);
    ctx.save(); ctx.translate(710, 600); ctx.rotate(0.06 * lean);
    bean(ctx, 0, 0, 1.0, t, { mouth: "grin", lid: 0, look: 0.6, arms: [[-100, -150], [130, -230]] });
    // the phone held out to his side
    ctx.save(); ctx.translate(210, -300); ctx.rotate(0.12);
    blob(ctx, INK, () => ctx.roundRect(-75, -110, 150, 210, 16), 4);
    ctx.fillStyle = WHITE; ctx.fillRect(-62, -96, 124, 182);
    ctx.save(); ctx.beginPath(); ctx.rect(-62, -96, 124, 182); ctx.clip();
    const pop = 1 - pr(t, b.t0 + n * 0.33, 0.12);
    miniFace(ctx, FACE_STYLES[n % FACE_STYLES.length], 0, 0 + pop * 20, 0.85);
    ctx.restore(); ctx.restore();
    glove(ctx, 130, -230, 0.9, -0.5);
    ctx.restore();
    if (t >= tcut) stars(ctx, 920, 300, 150, pr(t, tcut, 0.6, E.out3), t);
  });
}

// ===== beat 6: one hour in Manchester, $164k in the first 30 days ================================================
function train(ctx, x, y, t) {
  const tt = twos(t);
  ctx.save(); ctx.translate(x, y);
  for (let i = 0; i < 4; i++) { const u = (tt * 1.4 + i / 4) % 1; ctx.globalAlpha = 1 - u; blob(ctx, G1, () => ctx.arc(-40 - u * 120, -250 - u * 120, 26 + u * 30, 0, Math.PI * 2), 4); }
  ctx.globalAlpha = 1;
  blob(ctx, G5, () => ctx.rect(-260, -170, 240, 130)); blob(ctx, G4, () => ctx.rect(-80, -230, 120, 190));
  blob(ctx, G3, () => ctx.roundRect(-20, -150, 160, 110, 30));
  blob(ctx, INK, () => ctx.rect(-60, -260, 40, 40)); blob(ctx, INK, () => ctx.rect(-70, -270, 60, 14));
  pieEye(ctx, 70, -110, 16, 22, 0, 0.3); pieEye(ctx, 112, -110, 16, 22, 0, 0.3);
  ink(ctx, 5); ctx.beginPath(); ctx.moveTo(60, -70); ctx.quadraticCurveTo(95, -52, 128, -72); ctx.stroke();
  for (const wx of [-220, -120, 40, 110]) { ctx.save(); ctx.translate(wx, -30); ctx.rotate(t * 10); blob(ctx, G6, () => ctx.arc(0, 0, 30, 0, Math.PI * 2)); ink(ctx, 4); ctx.beginPath(); ctx.moveTo(-26, 0); ctx.lineTo(26, 0); ctx.moveTo(0, -26); ctx.lineTo(0, 26); ctx.stroke(); ctx.restore(); }
  ctx.restore();
}
function clockGuy(ctx, x, y, s, t, turn) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  for (const sd of [-1, 1]) { blob(ctx, INK, () => ctx.arc(sd * 60, -128, 22, 0, Math.PI * 2)); noodle(ctx, sd * 30, -20, sd * 36, 10, sd * 40, 30, 12, INK); }
  blob(ctx, WHITE, () => ctx.arc(0, -70, 80, 0, Math.PI * 2));
  ink(ctx, 4); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; ctx.beginPath(); ctx.moveTo(Math.cos(a) * 64, -70 + Math.sin(a) * 64); ctx.lineTo(Math.cos(a) * 74, -70 + Math.sin(a) * 74); ctx.stroke(); }
  const am = -Math.PI / 2 + turn * Math.PI * 2, ah = -Math.PI / 2 + turn * Math.PI / 6;
  ink(ctx, 7); ctx.beginPath(); ctx.moveTo(0, -70); ctx.lineTo(Math.cos(am) * 58, -70 + Math.sin(am) * 58); ctx.stroke();
  ink(ctx, 9); ctx.beginPath(); ctx.moveTo(0, -70); ctx.lineTo(Math.cos(ah) * 38, -70 + Math.sin(ah) * 38); ctx.stroke();
  ctx.restore();
}
export function proof(ctx, t, ck) {
  const b = ck.b("proof"), tm = ck.w("proof", "manchester"), th = ck.w("proof", "one"), tp = ck.w("proof", "pulse"), tg = ck.w("proof", "generated");
  const td = ck.w("proof", "dollars", 0, true), t30 = ck.w("proof", "30");
  stage(ctx, t, () => {
    if (t < tg - 0.15) {
      ctx.fillStyle = G2; ctx.fillRect(0, 0, 1080, PH);
      for (let i = 0; i < 6; i++) blob(ctx, G1, () => ctx.ellipse(120 + i * 200 + Math.sin(t + i) * 10, 90 + (i % 2) * 40, 80, 34, 0, 0, Math.PI * 2), 4);
      blob(ctx, G3, () => { ctx.moveTo(0, 560); for (let x = 0; x <= 1080; x += 60) ctx.lineTo(x, 520 - Math.sin(x * 0.01) * 50); ctx.lineTo(1080, 900); ctx.lineTo(0, 900); ctx.closePath(); });
      blob(ctx, G5, () => ctx.rect(-10, 640, 1100, 30), 4);
      for (let x = 0; x < 1080; x += 50) { ctx.fillStyle = INK; ctx.fillRect(x, 670, 20, 16); }
      // the station sign, then the client's banner
      const ks = pr(t, tm - 0.05, 0.3, E.outBack);
      if (ks > 0) { ctx.save(); ctx.translate(870, 640); ctx.scale(ks, ks); blob(ctx, INK, () => ctx.rect(-8, -260, 16, 260), 3); plate(ctx, "MANCHESTER", -40, -280, 46); ctx.restore(); }
      const tx = mix(-300, 640, pr(t, b.t0, tm + 0.5 - b.t0, E.inOut));
      train(ctx, tx, 650, t);
      // one hour on an alarm clock with a face
      const kc = pr(t, th - 0.1, 0.3, E.outBack);
      if (kc > 0) { clockGuy(ctx, 160, 330, 0.9 * kc, t, pr(t, th, 1.2, E.inOut)); plate(ctx, "1 HOUR", 160, 395, 44, kc); }
      const kp = pr(t, tp - 0.05, 0.35, E.outBack);
      if (kp > 0) { ctx.save(); ctx.translate(540, 110); ctx.scale(kp, kp); plate(ctx, "PULSE OF POTENTIAL", 0, 0, 54); ctx.restore(); }
    } else {
      // a cash register with a face fills up
      room(ctx, breath(t));
      const kk = pr(t, tg - 0.15, 0.35, E.outBack), v = Math.round(164 * pr(t, tg, Math.max(0.4, td - tg), E.out3));
      ctx.save(); ctx.translate(560, 690); ctx.scale(kk, kk);
      for (const sd of [-1, 1]) { noodle(ctx, sd * 120, -10, sd * 130, 10, sd * 140, 20, 16, INK); blob(ctx, INK, () => ctx.ellipse(sd * 152, 26, 34, 15, 0, 0, Math.PI * 2)); }
      blob(ctx, G4, () => ctx.roundRect(-200, -200, 400, 190, 20));
      blob(ctx, G2, () => { ctx.moveTo(-170, -200); ctx.lineTo(-120, -360); ctx.lineTo(120, -360); ctx.lineTo(170, -200); ctx.closePath(); });
      blob(ctx, "#151311", () => ctx.rect(-110, -470, 220, 100));
      ctx.fillStyle = WHITE; ctx.font = "72px Shrikhand"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(`$${v}K`, 0, -418);
      for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) blob(ctx, WHITE, () => ctx.roundRect(-110 + c * 56, -330 + r * 50, 44, 36, 8), 3);
      pieEye(ctx, -50, -120, 20, 28, 0, 0.2); pieEye(ctx, 50, -120, 20, 28, 0, 0.2);
      ink(ctx, 6); ctx.beginPath(); ctx.moveTo(-60, -66); ctx.quadraticCurveTo(0, -20, 60, -66); ctx.closePath(); ctx.fillStyle = INK; ctx.fill(); ctx.stroke();
      ctx.restore();
      // money bags hop out and pile up
      const nb = Math.floor(pr(t, tg, Math.max(0.4, td - tg)) * 8);
      for (let i = 0; i < nb; i++) {
        const bx = i % 2 ? 860 + (i >> 1) * 30 : 250 - (i >> 1) * 30, by = 720 - (i >> 1) * 70, hop = 1 - pr(t, tg + (i * (td - tg)) / 8, 0.25, E.outBack);
        ctx.save(); ctx.translate(bx, by - hop * 120);
        blob(ctx, G1, () => { ctx.moveTo(-34, 0); ctx.quadraticCurveTo(-46, -60, -12, -70); ctx.lineTo(12, -70); ctx.quadraticCurveTo(46, -60, 34, 0); ctx.closePath(); });
        ctx.fillStyle = INK; ctx.font = "40px Shrikhand"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("$", 0, -30); ctx.restore();
      }
      if (t >= t30 - 0.05) plate(ctx, "30 DAYS", 540, 100, 58, pr(t, t30 - 0.05, 0.3, E.outBack));
      if (t >= td) stars(ctx, 560, 260, 230, pr(t, td, 0.7, E.out3), t);
    }
  });
}

// ===== beat 7: we handle the concepts, filming, editing; all you do is run the ads ===============================
export function offer(ctx, t, ck) {
  const b = ck.b("offer"), trun = ck.w("offer", "run");
  const st = [["CONCEPTS", 170, "concepts"], ["FILMING", 430, "filming"], ["EDITING", 690, "editing"]];
  stage(ctx, t, () => {
    const br = breath(t); room(ctx, br);
    // conveyor belt with rollers
    blob(ctx, G6, () => ctx.roundRect(20, 600, 1040, 50, 25));
    for (let x = 50; x < 1060; x += 70) { ctx.save(); ctx.translate(x, 625); ctx.rotate(-t * 6); blob(ctx, G2, () => ctx.arc(0, 0, 16, 0, Math.PI * 2), 4); ink(ctx, 3); ctx.beginPath(); ctx.moveTo(-14, 0); ctx.lineTo(14, 0); ctx.stroke(); ctx.restore(); }
    for (let i = 0; i < 6; i++) {
      const x = ((t - b.t0) * 170 + i * 190) % 1140 - 60; if (t >= trun && i === 5) continue;
      const done = st.filter(([, sx]) => x > sx).length;
      blob(ctx, done >= 3 ? WHITE : G1, () => ctx.roundRect(x - 40, 530, 80, 70, 10), 4);
      if (done >= 1) { ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(x - 14, 556, 9, 0, Math.PI * 2); ctx.fill(); }
      if (done >= 3) { ctx.fillStyle = INK; ctx.beginPath(); ctx.moveTo(x + 2, 548); ctx.lineTo(x + 20, 560); ctx.lineTo(x + 2, 572); ctx.fill(); }
    }
    // the stations: machines with faces, each wakes up as he names it, cartoon crew at work
    st.forEach(([lab, sx, w], i) => {
      const tw = ck.w("offer", w), on = t >= tw - 0.05, k = pr(t, tw - 0.05, 0.3, E.outBack);
      ctx.save(); ctx.translate(sx, 520); ctx.scale(1 + (on ? breath(t + i) * 2 : 0), 1 - (on ? breath(t + i) * 2 : 0));
      blob(ctx, on ? G1 : G4, () => ctx.roundRect(-90, -250, 180, 200, 20));
      blob(ctx, G6, () => ctx.rect(-26, -50, 52, 80));
      pieEye(ctx, -32, -170, 16, 22, on ? 0 : 0.8); pieEye(ctx, 32, -170, 16, 22, on ? 0 : 0.8);
      ink(ctx, 5); ctx.beginPath(); if (on) { ctx.moveTo(-34, -120); ctx.quadraticCurveTo(0, -84, 34, -120); } else { ctx.moveTo(-24, -110); ctx.lineTo(24, -110); } ctx.stroke();
      if (on) {
        ctx.save(); ctx.translate(0, -300); ctx.scale(k, k);
        if (lab === "CONCEPTS") { blob(ctx, WHITE, () => { ctx.arc(0, -10, 34, Math.PI * 0.8, Math.PI * 0.2); ctx.lineTo(14, 34); ctx.lineTo(-14, 34); ctx.closePath(); }); blob(ctx, G4, () => ctx.rect(-14, 34, 28, 14), 3); }
        else if (lab === "FILMING") { blob(ctx, G5, () => ctx.roundRect(-44, -30, 64, 56, 8)); blob(ctx, G5, () => { ctx.moveTo(20, -6); ctx.lineTo(48, -24); ctx.lineTo(48, 22); ctx.lineTo(20, 6); ctx.closePath(); }); blob(ctx, WHITE, () => ctx.arc(-26, -44, 16, 0, Math.PI * 2), 3); blob(ctx, WHITE, () => ctx.arc(4, -44, 16, 0, Math.PI * 2), 3); }
        else { const sn = Math.sin(t * 16) * 0.25; ink(ctx, 8); ctx.beginPath(); ctx.moveTo(-10, 10); ctx.lineTo(36, -36 - sn * 20); ctx.moveTo(10, 10); ctx.lineTo(-36, -36 - sn * 20); ctx.stroke(); blob(ctx, WHITE, () => ctx.arc(-18, 22, 13, 0, Math.PI * 2), 4); blob(ctx, WHITE, () => ctx.arc(18, 22, 13, 0, Math.PI * 2), 4); }
        ctx.restore();
      }
      ctx.restore();
      plate(ctx, lab, sx, 140, 34, k);
    });
    // the viewer at the big plunger: all he does is run the ads
    const press = pr(t, trun - 0.1, 0.12, E.out3) * (1 - pr(t, trun + 0.3, 0.2));
    blob(ctx, G5, () => ctx.rect(890, 470, 140, 130));
    blob(ctx, G6, () => ctx.rect(950, 380 + press * 60, 20, 100), 4);
    blob(ctx, WHITE, () => ctx.roundRect(910, 360 + press * 60, 100, 34, 12));
    plate(ctx, "RUN THE ADS", 930, 240, 36, pr(t, trun - 0.6, 0.3, E.outBack));
    bean(ctx, 1000, 700, 0.62, t, { mouth: t >= trun ? "grin" : "smile", arms: [[-90 - press * 10, -380 + press * 90], [60, -150]], ph: 3 });
    if (t >= trun) { stars(ctx, 960, 420, 260, pr(t, trun, 0.7, E.out3), t);
      const k = pr(t, trun, 0.7, E.in3); blob(ctx, WHITE, () => ctx.roundRect(880 - k * 100, 530 - k * 600, 80, 70, 10), 4); }
  });
}

// ===== beat 8: book a call, we'll turn up with a free concept ====================================================
export function cta(ctx, t, ck) {
  const tb = ck.w("cta", "book"), tcall = ck.w("cta", "call"), tturn = ck.w("cta", "turn"), tfree = ck.w("cta", "free");
  stage(ctx, t, () => {
    const br = breath(t); room(ctx, br); sofa(ctx, br);
    // the candlestick telephone rings and hops
    const ring = t >= tb - 0.1 && t < tcall + 0.15, hop = ring ? Math.abs(Math.sin(t * 28)) * 18 : 0;
    ctx.save(); ctx.translate(250, 600 - hop); ctx.rotate(ring ? Math.sin(t * 40) * 0.08 : 0);
    blob(ctx, G6, () => ctx.ellipse(0, 0, 70, 20, 0, 0, Math.PI * 2)); blob(ctx, G5, () => ctx.rect(-14, -220, 28, 220));
    blob(ctx, G4, () => ctx.ellipse(0, -230, 44, 30, 0, 0, Math.PI * 2));
    pieEye(ctx, -16, -232, 10, 14, 0); pieEye(ctx, 16, -232, 10, 14, 0);
    const lifted = t >= tcall;
    if (!lifted) { blob(ctx, G6, () => ctx.rect(30, -180, 22, 90), 4); }
    ctx.restore();
    if (ring) { ink(ctx, 5); for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.arc(250, 380, 60 + i * 28, -0.9, -0.3); ctx.stroke(); ctx.beginPath(); ctx.arc(250, 380, 60 + i * 28, Math.PI + 0.3, Math.PI + 0.9); ctx.stroke(); } }
    // the viewer answers
    bean(ctx, 640, 600, 1.0, t, { mouth: lifted ? "talk" : "o", lid: 0, look: -0.5,
      arms: lifted ? [[-120, -290], [80, -120]] : [[-80, -110], [80, -110]],
      holdR: null });
    if (lifted) { ctx.save(); ctx.translate(640 - 120, 600 - 290); blob(ctx, G6, () => ctx.rect(-10, -40, 20, 80), 4); ctx.restore(); }
    // the door opens on cartoon Ryan with a gift box
    const kd = pr(t, tturn - 0.2, 0.35, E.out3);
    blob(ctx, G6, () => ctx.rect(860, 150, 200, 480));
    ctx.save(); ctx.translate(860, 150); ctx.scale(1 - kd * 0.8, 1); blob(ctx, G4, () => ctx.rect(0, 0, 200, 480)); ctx.restore();
    if (kd > 0.3) {
      ryan(ctx, 960, 640, 0.95, { arms: [[-60, -240, -40, -220], [60, -240, 40, -220]], legs: STAND, mouth: "smile", eyes: "open" });
      const kb = pr(t, tfree - 0.1, 0.3, E.outBack);
      ctx.save(); ctx.translate(960, 410);
      blob(ctx, WHITE, () => ctx.rect(-70, -60, 140, 110)); ink(ctx, 6); ctx.beginPath(); ctx.moveTo(0, -60); ctx.lineTo(0, 50); ctx.stroke();
      ctx.save(); ctx.translate(-80, -60); ctx.rotate(-1.2 * kb); blob(ctx, G1, () => ctx.rect(0, -24, 160, 24)); ctx.restore();
      ctx.restore();
      if (kb > 0) {
        // the scroll unrolls out of the box
        ctx.save(); ctx.translate(820, 330 - kb * 150);
        blob(ctx, G1, () => ctx.rect(-170, -50 * kb, 340, 100 * kb), 5);
        blob(ctx, WHITE, () => ctx.ellipse(-170, 0, 18, 56 * kb + 4, 0, 0, Math.PI * 2), 4); blob(ctx, WHITE, () => ctx.ellipse(170, 0, 18, 56 * kb + 4, 0, 0, Math.PI * 2), 4);
        if (kb > 0.6) { ctx.fillStyle = INK; ctx.font = "50px Shrikhand"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("FREE CONCEPT", 0, 4); }
        ctx.restore();
        stars(ctx, 820, 180, 200, pr(t, tfree, 0.6, E.out3), t);
      }
    }
  });
}
