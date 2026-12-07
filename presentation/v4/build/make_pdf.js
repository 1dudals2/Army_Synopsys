// 미리보기를 1920×1080 PDF 로: node make_pdf.js <preview.html> <out.pdf>
const { chromium } = require('playwright');
(async () => {
  const [preview, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + preview);
  await p.addStyleTag({ content: '@page { size: 1920px 1080px; margin: 0 } section { break-after: page; } section:last-of-type { break-after: auto; }' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(800);
  await p.pdf({ path: out, width: '1920px', height: '1080px', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
