// Usage:
//   node render.cjs preview 3.5 7.5 ...   -> preview_<t>.png contact images
//   node render.cjs frames <outdir> [fps] -> numbered JPEG frames for ffmpeg
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const [mode, ...args] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.evaluate(() => document.fonts.ready);

  if (mode === 'preview') {
    const out = args.shift();
    fs.mkdirSync(out, { recursive: true });
    for (const t of args) {
      await page.evaluate(x => window.render(x), +t);
      await page.screenshot({ path: path.join(out, `preview_${t}.png`) });
    }
  } else if (mode === 'frames') {
    const out = args[0], fps = +(args[1] || 30);
    fs.mkdirSync(out, { recursive: true });
    const total = await page.evaluate(() => window.DURATION);
    const n = Math.round(total * fps);
    for (let i = 0; i < n; i++) {
      await page.evaluate(x => window.render(x), i / fps);
      await page.screenshot({ path: path.join(out, `f${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 94 });
      if (i % 150 === 0) console.log(`frame ${i}/${n}`);
    }
  }
  await browser.close();
})();
