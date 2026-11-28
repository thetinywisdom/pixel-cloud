const { openPage, chromium } = require('./serve.cjs');
const OUT = process.env.OUT || require('os').tmpdir();
(async () => {
  const b = await chromium.launch();
  let p = await openPage(b, '/examples/index.html');
  await p.waitForTimeout(800);
  console.log('gallery clouds', await p.locator('pixel-cloud').count());
  await p.selectOption('#color', 'peach');
  await p.waitForTimeout(300);
  await p.screenshot({ path: OUT + '/gallery.png', fullPage: false });
  console.log('gallery errors', p.errors);
  if (p.errors.length) { await b.close(); process.exit(1); }
  p = await openPage(b, '/examples/game.html', {}, { width: 900, height: 520 });
  await p.waitForTimeout(400);
  const k = async (key, ms) => { await p.keyboard.down(key); await p.waitForTimeout(ms); await p.keyboard.up(key); };
  await k('ArrowRight', 700); await k('ArrowDown', 300);
  const state = () => p.evaluate(() => document.title);
  await p.screenshot({ path: OUT + '/game1.png' });
  // walk onto the pebble at (90, 70) and pick it up
  await p.evaluate(() => {}); 
  await k('ArrowRight', 300);
  await p.keyboard.press(' ');
  await p.waitForTimeout(1500); await p.screenshot({ path: OUT + '/game2.png' });
  await p.waitForTimeout(2200); await p.keyboard.press('k'); await p.waitForTimeout(1600);
  await p.screenshot({ path: OUT + '/game3.png' });
  await p.keyboard.press('t'); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/game4.png' });
  console.log('game errors', p.errors);
  const failed = p.errors.length > 0;
  await b.close();
  if (failed) process.exit(1);
})();
