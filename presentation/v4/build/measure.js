// 1차 미리보기의 그림 상자(.fig) 크기를 슬라이드별로 잰다: node measure.js <preview.html>  → JSON
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + process.argv[2]);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const out = await p.evaluate(() => {
    const r = {};
    for (const s of document.querySelectorAll('section')) {
      r[s.id] = [...s.querySelectorAll('.fig')].map(e => { const b = e.getBoundingClientRect(); return [Math.floor(b.width), Math.floor(b.height)]; });
    }
    return r;
  });
  process.stdout.write(JSON.stringify(out));
  await b.close();
})();
