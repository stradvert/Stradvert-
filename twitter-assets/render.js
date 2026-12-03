// Renders each HTML file in this folder to a 2160x2700 PNG (4:5, sized for X).
// Usage: node render.js
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  const files = fs.readdirSync(__dirname).filter(f => f.endsWith(".html")).sort();
  for (const f of files) {
    await page.goto("file://" + path.join(__dirname, f));
    await page.evaluate(() => document.fonts.ready);
    const overflow = await page.evaluate(() => {
      const p = document.querySelector(".page");
      return { scrollH: p.scrollHeight, scrollW: p.scrollWidth };
    });
    const out = path.join(__dirname, f.replace(".html", ".png"));
    await page.screenshot({ path: out });
    console.log(f, "->", path.basename(out), JSON.stringify(overflow));
  }
  await browser.close();
})();
