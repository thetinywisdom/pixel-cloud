// Test helper: opens a page from this package (and the generator's kit) in Chromium, no server needed.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const PKG = path.resolve(__dirname, '..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json', '.css': 'text/css' };
async function openPage(browser, url, roots = {}, viewport = { width: 1200, height: 900 }) {
  const ctx = await browser.newContext({ viewport });
  await ctx.route('http://pkg.test/**', (route) => {
    const u = new URL(route.request().url()); let file = null;
    for (const [prefix, dir] of Object.entries(roots)) if (u.pathname.startsWith(prefix)) file = path.join(dir, u.pathname.slice(prefix.length));
    file = file ?? path.join(PKG, u.pathname);
    if (!fs.existsSync(file) || fs.statSync(file).isDirectory()) return route.fulfill({ status: 404, body: 'not found' });
    route.fulfill({ status: 200, body: fs.readFileSync(file), contentType: TYPES[path.extname(file)] || 'application/octet-stream' });
  });
  await ctx.route(/^https?:\/\/(?!pkg\.test)/, (r) => r.abort());
  const page = await ctx.newPage(); page.errors = [];
  page.on('pageerror', (e) => page.errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') page.errors.push(m.text()); });
  await page.goto('http://pkg.test' + url);
  return page;
}
module.exports = { openPage, chromium };
