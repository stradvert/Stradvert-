// node render.js stills OUTDIR f1,f2,...   |   node render.js video OUT.mp4 [f0 f1]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const mode = process.argv[2], out = process.argv[3];
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('console', m => console.log('page:', m.text()));
  p.on('pageerror', e => console.log('pageerror:', e.message));
  await p.goto('file://' + path.resolve(__dirname, '../page.html'));
  await p.evaluate(() => window.ready);
  const shot = async f => { await p.evaluate(f => window.seek(f), f); return p.screenshot({ type: mode === 'stills' ? 'jpeg' : 'png', ...(mode === 'stills' ? { quality: 94 } : {}), clip: { x: 0, y: 0, width: 1080, height: 1920 } }); };
  if (mode === 'stills') {
    const fs = require('fs');
    for (const f of process.argv[4].split(',').map(Number)) fs.writeFileSync(path.join(out, `f${String(f).padStart(4, '0')}.jpg`), await shot(f));
  } else {
    const f0 = +(process.argv[4] || 0), f1 = +(process.argv[5] || 1165);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png', '-i', '-',
      '-fps_mode', 'passthrough', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let f = f0; f < f1; f++) {
      const buf = await shot(f);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 100 === 0) console.log('frame', f, ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await b.close();
})();
