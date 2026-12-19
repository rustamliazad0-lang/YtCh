// node raster.js a.svg b.svg — PNG с прозрачным фоном рядом с каждым SVG (для манга-обработки фонов)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const f of process.argv.slice(2)) {
    await p.setContent(`<html><body style="margin:0;overflow:hidden;background:transparent">${fs.readFileSync(f, 'utf8')}</body></html>`);
    await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 30)))));
    await p.screenshot({ path: f.replace(/\.svg$/, '.png'), omitBackground: true, timeout: 180000 });
  }
  await b.close();
})();
