// Every frame drawn by the library must equal the generator's exported PNG sheets, pixel for pixel.
const { openPage, chromium } = require('./serve.cjs');
(async () => {
  const b = await chromium.launch();
  const path = require('path'), A = path.resolve(__dirname, '../assets');
  const p = await openPage(b, '/test/blank.html', { '/kit/': path.join(A, 'default'), '/kit/tiny/': path.join(A, 'tiny') });
  const res = await p.evaluate(async () => {
    const { createCloud } = await import('/src/cloud.js');
    const out = [];
    for (const [size, kit] of [['default', '/kit/'], ['tiny', '/kit/tiny/']]) {
      const meta = await (await fetch(kit + 'png/sheets.json')).json();
      for (const color of ['babyblue', 'lavender', 'cocoa']) {
        let checked = 0, bad = [];
        for (const [sheet, def] of Object.entries(meta.sheets)) {
          if (sheet.endsWith('-pebble')) continue;
          const img = new Image(); img.src = `${kit}png/${color}/${sheet}.png`; await img.decode();
          const sc = new OffscreenCanvas(img.width, img.height), sg = sc.getContext('2d'); sg.drawImage(img, 0, 0);
          for (const row of def.rows) {
            const cloud = createCloud({ size, color, now: () => 0 });
            const name = row.name === 'turn' && sheet === 'face-8dir' ? 'turn' : row.name;
            cloud.play(name, { once: false, restart: true });
            let t = 0;
            for (let i = 0; i < row.frames; i++) {
              const f = cloud.frame(t + 1);
              const fg = new OffscreenCanvas(meta.frameWidth, meta.frameHeight).getContext('2d'); fg.drawImage(f, 0, 0);
              const a = fg.getImageData(0, 0, meta.frameWidth, meta.frameHeight).data;
              const e = sg.getImageData(i * meta.frameWidth, row.row * meta.frameHeight, meta.frameWidth, meta.frameHeight).data;
              let diff = 0; for (let k = 0; k < a.length; k++) if (a[k] !== e[k]) { diff++; }
              if (diff) bad.push(`${sheet}/${row.name}#${i}: ${diff}`);
              checked++; t += row.durationsMs[i];
            }
          }
        }
        out.push({ size, color, checked, bad: bad.slice(0, 5), badCount: bad.length });
      }
    }
    return out;
  });
  for (const r of res) console.log(`${r.size} ${r.color}: ${r.checked} frames, ${r.badCount} differ`, r.bad.join(' | '));
  console.log('errors', p.errors);
  await b.close();
  process.exit(res.every((r) => r.badCount === 0) && !p.errors.length ? 0 : 1);
})();
