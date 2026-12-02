// Drives the canvas page in headless Chromium: renderFrame(f) for each frame, saves the RGBA layer as PNG and the
// layout (split amount, cutaway, phone screens) as JSON. usage: node render.mjs <port> <outdir> all|<f,f,f> [from] [to]
import { createRequire } from "module";
const { chromium } = createRequire(import.meta.url)("playwright");
import fs from "fs";
const [port, out, which, from, to] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
const errs = [];
p.on("pageerror", (e) => errs.push(String(e))); p.on("console", (m) => { if (m.type() === "error") errs.push(m.text()); });
await p.goto(`http://127.0.0.1:${port}/comp/index.html`);
await p.waitForFunction(() => window.ready === true || window.__err, null, { timeout: 60000 }).catch(() => {});
if (errs.length) { console.log("ERRORS", errs.join("\n")); }
const total = await p.evaluate(() => window.TOTAL);
const frames = which === "all" ? Array.from({ length: total }, (_, i) => i).slice(+(from || 0), to ? +to : total) : which.split(",").map(Number);
const lay = {};
let n = 0;
for (const f of frames) {
  const [L, url] = await p.evaluate((f) => { const L = window.renderFrame(f); return [L, document.getElementById("c").toDataURL("image/png")]; }, f);
  fs.writeFileSync(`${out}/${String(f).padStart(5, "0")}.png`, Buffer.from(url.split(",")[1], "base64"));
  lay[f] = L;
  if (++n % 200 === 0) console.log("frame", f, errs.length ? "errors " + errs.length : "");
}
fs.writeFileSync(`${out}/layout_${frames[0]}.json`, JSON.stringify(lay));
console.log("done", frames.length, "frames of", total, errs.length ? "ERRORS:\n" + errs.slice(0, 5).join("\n") : "");
await b.close();
