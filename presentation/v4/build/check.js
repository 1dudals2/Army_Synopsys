// 미리보기 레이아웃 점검 + 슬라이드별 스크린샷: node check.js <preview.html> <shots_dir> [id,id]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [preview, shots, onlyArg] = process.argv.slice(2);
  const only = onlyArg ? onlyArg.split(',') : null;
  fs.mkdirSync(shots, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + preview);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(600);
  const report = await page.evaluate(() => {
    const out = [];
    for (const s of document.querySelectorAll('section')) {
      const sr = s.getBoundingClientRect();
      const probs = [];
      const foot = s.querySelector('.foot');
      const panel = s.querySelector('.panel');
      const panelX = panel ? panel.getBoundingClientRect().left - sr.left : 1920;
      const rightLimit = panel ? panelX - 40 : 1792;
      for (const el of s.querySelectorAll('*')) {
        if (el.closest('aside')) continue;
        const cs = getComputedStyle(el);
        const r = el.getBoundingClientRect();
        if (r.width === 0 && r.height === 0) continue;
        const x0 = r.left - sr.left, y0 = r.top - sr.top, x1 = r.right - sr.left, y1 = r.bottom - sr.top;
        const inFoot = !!el.closest('.foot');
        const inPanel = !!el.closest('.panel');
        const tag = el.tagName.toLowerCase();
        const label = tag + (typeof el.className === 'string' && el.className ? '.' + el.className.split(' ').join('.') : '') + ' "' + (el.textContent || '').trim().slice(0, 28) + '"';
        if (!inFoot && !inPanel) {
          if (y1 > 921) probs.push(`below 920: y1=${Math.round(y1)} ${label}`);
          if (x1 > rightLimit + 1) probs.push(`right of ${Math.round(rightLimit)}: x1=${Math.round(x1)} ${label}`);
          if (x0 < 127) probs.push(`left of 128: x0=${Math.round(x0)} ${label}`);
        }
        if (el.classList.contains('foot') && r.height > 34) probs.push(`footer wraps: h=${Math.round(r.height)}`);
        if (['p', 'h1', 'h2', 'h3', 'td', 'th', 'span'].includes(tag)) {
          if (el.scrollWidth > el.clientWidth + 2 && cs.display !== 'inline') probs.push(`text overflow x: ${el.scrollWidth}>${el.clientWidth} ${label}`);
          if (el.scrollHeight > el.clientHeight + 2 && cs.display !== 'inline' && cs.overflow !== 'visible') probs.push(`text overflow y: ${label}`);
          const fsz = parseFloat(cs.fontSize);
          if (fsz < 24 && (el.textContent || '').trim()) probs.push(`font < 24: ${fsz} ${label}`);
        }
        if (tag === 'img' && !inPanel) {
          if (!el.complete || el.naturalWidth === 0) probs.push(`image missing: ${el.getAttribute('src').slice(-40)}`);
        }
        if (tag === 'img' && inPanel && (!el.complete || el.naturalWidth === 0)) probs.push(`panel image missing: ${el.getAttribute('src').slice(-40)}`);
      }
      // 텍스트 블록끼리 겹침(형제 수준) 대략 점검
      const blocks = [...s.querySelectorAll('h1,h2,h3,p,.chip,table,.box,img')].filter(e => !e.closest('aside') && !e.closest('.panel') && !e.closest('.foot'));
      const rects = blocks.map(e => ({ e, r: e.getBoundingClientRect() }));
      for (let i = 0; i < rects.length; i++) for (let j = i + 1; j < rects.length; j++) {
        const a = rects[i], b = rects[j];
        if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
        const ix = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
        const iy = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
        if (ix > 4 && iy > 4) {
          const ta = (a.e.textContent || a.e.tagName).trim().slice(0, 18), tb = (b.e.textContent || b.e.tagName).trim().slice(0, 18);
          if (!(a.e.closest('.box') && b.e.closest('.box') && a.e.closest('.box') === b.e.closest('.box'))) probs.push(`overlap: "${ta}" × "${tb}"`);
        }
      }
      const boxes = s.querySelectorAll('*').length;
      out.push({ id: s.id, probs: [...new Set(probs)], boxes });
    }
    return out;
  });
  let bad = 0;
  for (const r of report) {
    if (only && !only.includes(r.id)) continue;
    if (r.probs.length) bad++;
    console.log(`## ${r.id} (elements ${r.boxes})` + (r.probs.length ? '' : ' OK'));
    for (const p of r.probs.slice(0, 10)) console.log('   ' + p);
  }
  console.log(`slides with problems: ${bad}/${report.length}`);
  const ids = report.map(r => r.id).filter(id => !only || only.includes(id));
  for (const [i, id] of ids.entries()) {
    const el = await page.$('#' + id);
    await el.screenshot({ path: `${shots}/${String(i + 1).padStart(2, '0')}_${id}.png` });
  }
  await browser.close();
})();
