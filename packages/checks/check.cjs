// Opens the built site like a visitor would, and says in one sentence what is wrong.
const fs = require('fs'), path = require('path'), { chromium } = require('playwright'), { serve, DIST, ARGS, ready } = require('./serve.cjs');
const HEAVIEST = 5 * 1024 * 1024, WHOLE = 17 * 1024 * 1024, must = (ok, why) => { if (!ok) throw new Error(why); };
(async () => {
  const s = await serve(), b = await chromium.launch({ args: ARGS }); let failed = 0;
  const check = async (name, f) => { try { const x = await f(); console.log('ok    ' + name + (x ? '  ' + x : '')); } catch (e) { failed++; console.log('FAIL  ' + name + '  ' + e.message.split('\n')[0]); } };
  const open = async (o = {}) => { const p = await b.newPage({ viewport: { width: o.w || 1280, height: o.h || 800 }, reducedMotion: 'reduce', hasTouch: !!o.touch }); p.bad = []; p.on('pageerror', e => p.bad.push(e.message)); p.on('response', r => r.status() > 399 && r.url().startsWith(s.url) && p.bad.push('missing ' + r.url().replace(s.url, ''))); if (o.before) await p.addInitScript(o.before); await p.goto(s.url); await ready(p); return p; };
  const text = p => p.locator('#big').textContent(), toy = (p, n) => p.locator('.toy', { hasText: n }).click();

  await check('files', async () => {
    const all = fs.readdirSync(DIST, { recursive: true }).map(f => [f, fs.statSync(path.join(DIST, f))]).filter(f => f[1].isFile()), fat = all.filter(f => f[1].size > HEAVIEST).map(f => f[0]), sum = all.reduce((n, f) => n + f[1].size, 0);
    must(!fat.length, 'too heavy: ' + fat); must(sum < WHOLE, `the whole site is ${(sum / 1048576).toFixed(1)} MB, the limit is ${WHOLE / 1048576}`); return (sum / 1048576).toFixed(1) + ' MB in all';
  });
  await Promise.all([[360, 740], [768, 1024], [1440, 900]].map(([w, h]) => check(`page at ${w}`, async () => {
    const p = await open({ w, h, touch: w < 500 }); try {
      must(!await p.evaluate('window.__fail && String(window.__fail)'), 'the 3D house did not start');
      const r = await p.evaluate(() => ({ wide: document.documentElement.scrollWidth - innerWidth, small: [...document.querySelectorAll('body *')].filter(e => e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && e.offsetParent && parseFloat(getComputedStyle(e).fontSize) < 13).map(e => e.textContent.slice(0, 20)), toys: [...document.querySelectorAll('.toy')].every(t => { const q = t.getBoundingClientRect(); return q.left >= 0 && q.right <= innerWidth && q.bottom <= innerHeight; }) }));
      must(r.wide <= 0, `scrolls sideways by ${r.wide} px`); must(!r.small.length, 'text too small: ' + r.small); must(r.toys, 'a toy is off the screen'); must(!p.bad.length, p.bad.join('; '));
    } finally { await p.close(); }
  })));
  await check('the six toys', async () => {
    const p = await open({ w: 900, h: 700 }); try {
      await toy(p, 'Build'); must(await text(p) === 'Empty land', 'Build does not start at the empty land');
      await toy(p, 'Floors'); await p.waitForTimeout(600); must(await p.evaluate('__home.st.lift[3] > 15'), 'Floors does not pull the floors apart'); must(await p.evaluate('__home.st.built === 12'), 'the house stays half built after Build');
      await p.locator('.tabs button', { hasText: 'Ground' }).click(); await p.waitForTimeout(500); await toy(p, 'Names'); await p.waitForTimeout(300); must(await p.locator('#names div').count() > 8, 'Names shows no room names');
      await toy(p, 'Rooms'); await p.locator('#roomList button', { hasText: 'Kitchen' }).click(); await p.waitForFunction("big.textContent === 'Kitchen'", null, { timeout: 5000 }).catch(() => must(false, 'choosing Kitchen does not go to the kitchen'));
      await toy(p, 'Walk'); await toy(p, 'Day'); await p.waitForTimeout(900); must(await p.evaluate('__home.view.cam.fov < 30'), 'Day does not go back outside'); must(!p.bad.length, p.bad.join('; '));
    } finally { await p.close(); }
  });
  await check('dragging turns the house and stays sharp', async () => {
    const p = await open({ w: 900, h: 700 }); try { const a = await p.evaluate('__home.orb.az'); await p.mouse.move(400, 250); await p.mouse.down(); await p.mouse.move(520, 260, { steps: 4 }); const sharp = await p.evaluate('gl.width >= gl.clientWidth'); await p.mouse.up(); must(await p.evaluate('__home.orb.az') !== a, 'dragging does nothing'); must(sharp, 'the picture gets smaller, so blurry, while dragging'); } finally { await p.close(); }
  });
  await check('button sounds', async () => {
    const p = await open({ w: 900, h: 700 }); try { await p.waitForFunction('__home.sound.ready.length === 13', null, { timeout: 20000 }).catch(() => must(false, 'not every sound loaded')); await toy(p, 'Day'); must(await p.evaluate('__home.sound.played.length === 2'), 'a press and a release should both play'); await p.locator('#sound').click(); await p.evaluate('__home.sound.played.length = 0'); await toy(p, 'Build'); must(await p.evaluate('__home.sound.played.length === 0'), 'it still makes noise when muted'); } finally { await p.close(); }
  });
  await check('no 3D on this device', async () => {
    const p = await open({ before: () => { HTMLCanvasElement.prototype.getContext = () => null; } }); try { must(await p.locator('#fail').isVisible(), 'a visitor without 3D sees nothing'); must(await p.evaluate("document.querySelector('#fail img').decode().then(() => true, () => false)"), 'the picture for visitors without 3D is missing'); } finally { await p.close(); }
  });
  await b.close(); s.close(); console.log(failed ? `\n${failed} failed` : '\nall good'); process.exit(failed ? 1 : 0);
})();
