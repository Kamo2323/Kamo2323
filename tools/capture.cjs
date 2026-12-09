// Deterministic frame capture of an animated SVG: pauses every CSS animation and seeks it.
// node tools/capture.cjs <file.svg> <outDir> <fps> <seconds> [scale] [startSeconds]
// node tools/capture.cjs <file.svg> <out.png> still <atSeconds> [scale]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');

(async () => {
  const [svg, out, fpsArg, secArg, scaleArg, startArg] = process.argv.slice(2);
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const src = fs.readFileSync(svg, 'utf8');
  const m = src.match(/viewBox="0 0 (\d+) (\d+)"/);
  const [w, h] = [+m[1], +m[2]];
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +(scaleArg || 1) });
  const page = await ctx.newPage();
  await page.goto('file://' + path.resolve(svg));
  await page.evaluate(() => document.fonts && document.fonts.ready);
  await page.waitForTimeout(300);
  const seek = async (t) => {
    await page.evaluate((ms) => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; } }, t * 1000);
  };
  if (fpsArg === 'still') {
    await seek(+secArg);
    await page.screenshot({ path: out, omitBackground: true });
  } else {
    fs.mkdirSync(out, { recursive: true });
    const fps = +fpsArg, n = Math.round(+secArg * fps), t0 = +(startArg || 0);
    for (let i = 0; i < n; i++) {
      await seek(t0 + i / fps);
      await page.screenshot({ path: path.join(out, String(i).padStart(5, '0') + '.png'), omitBackground: true });
    }
  }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
