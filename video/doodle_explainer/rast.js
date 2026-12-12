// rasterise SVG files to transparent PNGs with Playwright: node rast.js out_dir file1.svg file2.svg ...
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const out = process.argv[2]; const files = process.argv.slice(3);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 600, height: 610 } });
  for (const f of files) {
    const svg = fs.readFileSync(f, 'utf8');
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
    await p.screenshot({ path: path.join(out, path.basename(f).replace('.svg', '.png')), omitBackground: true });
  }
  await b.close();
})();
