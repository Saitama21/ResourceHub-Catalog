const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium, webkit, devices} = require('playwright');

(async () => {
  const isWebKit = process.env.BROWSER_ENGINE === 'webkit';
  const browser = await (isWebKit ? webkit : chromium).launch({
    executablePath: process.env.BROWSER_PATH || process.env.CHROMIUM_PATH || undefined,
  });
  try {
    const file = pathToFileURL(path.resolve(process.env.RESOURCEHUB_ROOT || path.join(__dirname, '..'), 'index.html')).href;
    const context = await browser.newContext({
      ...devices['iPhone 14 Pro'],
      offline: !isWebKit, // WPE blocks file: navigation in offline mode; intercept HTTP below instead.
    });
    await context.route(/^https?:/, route => route.abort());
    const page = await context.newPage();
    const requests = [], errors = [];
    page.on('request', r => { if (/^https?:/.test(r.url())) requests.push(r.url()); });
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(file);
    assert.equal(await page.evaluate(() => window.innerWidth), 393);
    const count = await page.evaluate(() => window.ResourceHubSeed.length);
    assert.ok(count > 0);
    assert.equal(await page.locator('#count').innerText(), count + ' / ' + count + ' ресурсов');
    const search = page.locator('#search');
    const card = page.locator('.resource').filter({has:page.getByRole('heading', {name:'Minimal Gallery', exact:true})});
    const measurements = async () => {
      await search.fill('Minimal Gallery');
      return card.evaluate(el => {
        const mark = el.querySelector('.resource-mark').getBoundingClientRect();
        const rect = el.getBoundingClientRect();
        const action = el.querySelector(':scope > a').getBoundingClientRect();
        return {
          mark: mark.width, height: rect.height, padding: parseFloat(getComputedStyle(el).paddingLeft),
          actionBefore: action.left - rect.left, actionAfter: rect.right - action.right,
          pageOverflow: document.documentElement.scrollWidth - innerWidth,
          text: el.querySelector('p').textContent,
          target: el.querySelector(':scope > a').href,
        };
      });
    };
    function expectOrientation(grid, list, theme) {
      assert.notDeepEqual(list, grid, theme + ': tap must change rendered card geometry');
      assert.ok(list.mark < grid.mark && list.height < grid.height, theme + ': list must render a denser row');
      assert.ok(Math.abs(grid.actionBefore - grid.padding - 1) < 2, theme + ': grid action must stay at the leading edge');
      assert.ok(Math.abs(list.actionAfter - list.padding - 1) < 2, theme + ': list action must move to the trailing edge');
      assert.ok(list.actionBefore >= 0 && list.actionAfter >= 0, theme + ': list action must remain inside the card');
      assert.equal(grid.pageOverflow, 0);
      assert.equal(list.pageOverflow, 0);
      assert.equal(grid.text, list.text);
      assert.equal(grid.target, list.target);
    }
    for (const theme of ['dark', 'light']) {
      if (await page.locator('html').getAttribute('data-theme') !== theme) await page.locator('.mobile-theme').tap();
      assert.equal(await page.locator('html').getAttribute('data-theme'), theme);
      await page.locator('#tiles').tap();
      const grid = await measurements();
      await page.locator('#list').tap();
      const list = await measurements();
      assert.equal(await page.locator('#list').getAttribute('aria-pressed'), 'true');
      assert.equal(await page.evaluate(() => localStorage.getItem('resourcehub.v1.view')), 'list');
      expectOrientation(grid, list, theme);
      await page.reload();
      assert.deepEqual(await measurements(), list, theme + ': reload must restore the rendered list');
      assert.equal(await page.locator('#list').getAttribute('aria-pressed'), 'true');
      await page.locator('#tiles').tap();
      assert.deepEqual(await measurements(), grid, theme + ': reverse tap must restore the rendered grid');
      await page.reload();
      assert.deepEqual(await measurements(), grid, theme + ': reload must restore the rendered grid');
      assert.equal(await page.locator('#tiles').getAttribute('aria-pressed'), 'true');
      console.log(`${theme} 393 px: grid ${grid.height}px → list ${list.height}px → grid; reload in both modes OK`);
    }
    assert.deepEqual(requests, []);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode=1; });
