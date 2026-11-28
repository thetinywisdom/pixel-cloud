// Playback rules and item drawing.
const { openPage, chromium } = require('./serve.cjs');
(async () => {
  const b = await chromium.launch();
  const path = require('path'), A = path.resolve(__dirname, '../assets');
  const p = await openPage(b, '/test/blank.html', { '/kit/': path.join(A, 'default'), '/kit/tiny/': path.join(A, 'tiny') });
  const r = await p.evaluate(async () => {
    const { createCloud, directionFor, animationNames } = await import('/src/cloud.js');
    const out = {}; let t = 0; const now = () => t;
    const c = createCloud({ size: 'tiny', now });
    const step = (ms) => { t += ms; const g = new OffscreenCanvas(40, 30).getContext('2d'); c.draw(g, 18, 28); };
    out.start = c.animation;
    c.play('jump'); out.jumpBusy = c.busy; step(1700); out.afterJump = c.animation;
    c.play('pickup', { then: 'show-item' }); step(3400); out.afterPickup = c.animation;
    c.play('keep-item', { then: 'carry-item' }); step(1300); out.afterKeep = c.animation;
    out.walk = c.move(1, 1); out.walkAnim = c.animation; out.stop = (c.move(0, 0), c.animation);
    c.face('down'); out.faceDown = c.animation;
    let called = false; c.play('wave', { once: true, then: () => { called = true; } }); step(1300); out.thenFn = called;
    // carrying: keep -> walks and stands with it on the head; take + put-down -> empty-handed again
    const k = createCloud({ size: 'default', now, item: 'pebble' }); const kstep = (ms) => { t += ms; k.draw(new OffscreenCanvas(60, 40).getContext('2d'), 30, 38); };
    k.play('pickup'); kstep(3400); out.afterPickupDefault = k.animation;
    out.waitsWhileShowing = (k.move(1, 0), k.animation);
    k.play('keep-item'); kstep(1300); out.afterKeepDefault = k.animation; out.carrying = k.carrying;
    out.carryWalk = (k.move(-1, 0), k.animation); out.carryHead = k.anchor();
    out.carryStop = (k.move(0, 0), k.animation);
    k.play('take-item', { then: () => k.play('put-down') }); kstep(1400); out.afterTake = k.animation; kstep(3300);
    out.afterPutDown = k.animation; out.carryingAfter = k.carrying; out.walkAfter = (k.move(0, 1), k.animation);
    out.dirs = [[0, 1], [1, 0], [0, -1], [-1, 0], [1, 1], [-1, -1]].map(([x, y]) => directionFor(x, y));
    out.counts = { default: animationNames('default').length, tiny: animationNames('tiny').length, emotes: animationNames('tiny', 'emote') };
    // items: drawing the pebble through the library must equal the kit's pebble sheet
    out.items = {};
    for (const [size, kit] of [['default', '/kit/'], ['tiny', '/kit/tiny/']]) {
      const meta = await (await fetch(kit + 'png/sheets.json')).json(), def = meta.sheets['pickup-pebble'];
      const img = new Image(); img.src = `${kit}png/babyblue/pickup-pebble.png`; await img.decode();
      const sg = new OffscreenCanvas(img.width, img.height).getContext('2d'); sg.drawImage(img, 0, 0);
      let bad = 0, n = 0;
      for (const row of def.rows) {
        let tt = 0; const cl = createCloud({ size, item: 'pebble', now: () => tt }); cl.play(row.name.replace('-pebble', ''), { once: false, restart: true });
        for (let i = 0; i < row.frames; i++) {
          const g = new OffscreenCanvas(meta.frameWidth, meta.frameHeight).getContext('2d');
          cl.draw(g, meta.frameWidth / 2, meta.frameHeight, { time: tt + 1 });
          const a = g.getImageData(0, 0, meta.frameWidth, meta.frameHeight).data, e = sg.getImageData(i * meta.frameWidth, row.row * meta.frameHeight, meta.frameWidth, meta.frameHeight).data;
          for (let k = 0; k < a.length; k++) if (a[k] !== e[k]) { bad++; break; }
          n++; tt += row.durationsMs[i];
        }
      }
      out.items[size] = `${n} frames, ${bad} differ`;
    }
    return out;
  });
  console.log(JSON.stringify(r, null, 1), '\nerrors', p.errors);
  await b.close();
})();
