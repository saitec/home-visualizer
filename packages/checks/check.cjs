// Opens the built site like a visitor would, and says in one sentence what is wrong.
// node check.cjs            everything
// node check.cjs walk film  only the checks with these words in their name
const fs = require('fs'), path = require('path'), { chromium } = require('playwright'), { serve, DIST, ARGS, ready, all } = require('./serve.cjs');
const MB = 1048576, HEAVIEST = 8, FIRST = 13, WHOLE = 95, only = process.argv.slice(2), must = (ok, why) => { if (!ok) throw new Error(why); };
(async () => {
  const s = await serve(), b = await chromium.launch({ args: ARGS }); let failed = 0;
  const check = async (name, f) => { if (only.length && !only.some(o => name.includes(o))) return; const t = Date.now(); try { const x = await f(); console.log(`ok    ${name}${x ? '  ' + x : ''}  (${((Date.now() - t) / 1000).toFixed(0)} s)`); } catch (e) { failed++; console.log('FAIL  ' + name + '  ' + e.message.split('\n')[0]); } };
  const open = async (o = {}) => {
    const p = await b.newPage({ viewport: { width: o.w || 900, height: o.h || 600 }, reducedMotion: 'reduce', hasTouch: !!o.touch, isMobile: !!o.touch }); p.bad = []; p.bytes = 0;
    p.on('pageerror', e => p.bad.push(e.message)); p.on('console', m => m.type() === 'error' && /GL_INVALID|shader/i.test(m.text()) && p.bad.push(m.text().slice(0, 160)));
    p.on('response', r => { if (!r.url().startsWith(s.url)) return; if (r.status() > 399) p.bad.push('missing ' + r.url().replace(s.url, '')); else r.finished().then(() => r.request().sizes()).then(x => p.open || (p.bytes += x.responseBodySize), () => { }); });
    if (o.before) await p.addInitScript(o.before); await p.goto(s.url + (o.q ?? '?fast')); if (!o.raw) { await ready(p); p.open = true; must(!await p.evaluate('window.__fail'), 'the 3D house did not start: ' + await p.evaluate('window.__fail')); } return p;
  };
  const using = (o, f) => async () => { const p = await open(o); try { const x = await f(p); must(!p.bad.length, p.bad.slice(0, 3).join('; ')); return x; } finally { await p.close(); } };
  // Most checks share one page that has finished loading, so they test the house and not the speed of this machine
  let one; const inside = f => async () => {
    if (!one) { one = await open({ w: 720, h: 480 }); await all(one); } one.bad.length = 0;
    await one.evaluate("(async()=>{ window.__hold = false; const H = __home; H.stopFilm && H.st.film && H.stopFilm(); document.querySelectorAll('[aria-expanded=true]').forEach(e => e.click()); H.st.t = H.st.tt = 0; H.V.time(0); await H.go(H.places[0].k, true); })()"); await one.waitForTimeout(300);
    const x = await f(one); must(!one.bad.length, one.bad.slice(0, 3).join('; ')); return x;
  };
  const until = (p, js, why) => p.waitForFunction(js, null, { timeout: 45000 }).catch(() => must(false, why));
  const at = p => p.evaluate('({x:__home.st.p.x,y:__home.st.p.y,z:__home.st.p.z,yaw:__home.st.yaw,room:__home.st.room.n,f:__home.st.room.f})');

  await check('files', async () => {
    const list = fs.readdirSync(DIST, { recursive: true }).map(f => [f, fs.statSync(path.join(DIST, f))]).filter(f => f[1].isFile()), fat = list.filter(f => f[1].size > HEAVIEST * MB).map(f => f[0]), sum = list.reduce((n, f) => n + f[1].size, 0) / MB;
    must(!fat.length, `too heavy, over ${HEAVIEST} MB: ` + fat); must(sum < WHOLE, `the whole site is ${sum.toFixed(1)} MB, the limit is ${WHOLE}`); return sum.toFixed(1) + ' MB in all';
  });
  await check('nothing personal', async () => {
    const root = path.join(DIST, '../../..'), skip = /node_modules|\.git[\\/]|[\\/]dist[\\/]|house-data|button-sounds|package-lock/, bad = [];
    for (const f of fs.readdirSync(root, { recursive: true })) { if (skip.test(f) || !/\.(md|js|cjs|mjs|py|html|css|json|yml)$/.test(f)) continue; const t = fs.readFileSync(path.join(root, f), 'utf8'); if (/[\w.]+@(gmail|yahoo|outlook|hotmail)\.\w+/i.test(t) || /(\+91[ -]?|(?<![\w.,-])0?)[6-9]\d{4}[ -]?\d{5}(?![\w.])/.test(t)) bad.push(f); }
    must(!bad.length, 'an email or phone number is in ' + bad);
  });
  await check('first room comes quickly', using({ q: '' }, async p => { const mb = p.bytes / MB; must(mb < FIRST, `${mb.toFixed(1)} MB before you can walk, the limit is ${FIRST}`); return mb.toFixed(1) + ' MB before you can walk'; }));
  for (const [w, h] of [[360, 740], [768, 1024], [1440, 900]]) await check(`page at ${w}`, using({ w, h, touch: w < 800 }, async p => {
    const look = () => p.evaluate(() => {
      const seen = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width && c.visibility === 'visible' && +c.opacity > .1; }, box = e => e.getBoundingClientRect(), bs = [...document.querySelectorAll('nav button')].filter(seen);
      const out = bs.filter(e => { const r = box(e); return r.left < 0 || r.right > innerWidth + .5 || r.top < 0 || r.bottom > innerHeight + .5; }).map(e => e.id), on = []; const parts = [...bs, ...['#hint', '#here h2'].map(q => document.querySelector(q)).filter(e => e && seen(e))];
      for (const a of parts) for (const c of parts) if (a !== c && a.compareDocumentPosition(c) & 4) { const r = box(a), q = box(c); if (r.left < q.right - 1 && q.left < r.right - 1 && r.top < q.bottom - 1 && q.top < r.bottom - 1) on.push((a.id || 'room name') + ' and ' + (c.id || 'room name')); }
      const small = [...document.querySelectorAll('body *')].filter(e => !e.closest('svg') && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && e.offsetParent && parseFloat(getComputedStyle(e).fontSize) < 13).map(e => e.textContent.slice(0, 20)); return { wide: document.documentElement.scrollWidth - innerWidth, out, on, small };
    });
    await all(p); for (const what of ['', '#bPlaces', '#bPlans']) { if (what) { await p.locator(what).click(); await p.waitForTimeout(400); } const r = await look(); must(r.wide <= 0, `scrolls sideways by ${r.wide} px`); must(!r.out.length, 'off the screen: ' + r.out); must(!r.on.length, 'on top of each other: ' + r.on); must(!r.small.length, 'text too small: ' + r.small); }
  }));
  await check('walk with keys, look by dragging, stay sharp', inside(async p => {
    const a = await at(p); await p.keyboard.down('w'); await until(p, `Math.hypot(__home.st.p.x - ${a.x}, __home.st.p.z - ${a.z}) > .5`, 'holding W does not walk'); await p.keyboard.up('w'); const c = await at(p);
    await p.mouse.move(400, 300); await p.mouse.down(); await p.mouse.move(560, 310, { steps: 4 }); const sharp = await p.evaluate('gl.width >= gl.clientWidth * Math.min(devicePixelRatio, 1)'); await p.mouse.up(); await until(p, `Math.abs(__home.st.yaw - ${c.yaw}) > .1`, 'dragging does not turn your head'); must(sharp, 'the picture gets smaller, so blurry, while dragging');
  }));
  await check('walls are solid', inside(async p => {
    const r = await p.evaluate(() => { const H = __home, W = H.walk, out = []; for (let k = 0; k < 24; k++) { let q = { x: H.st.p.x, y: H.st.p.y, z: H.st.p.z }; const a = k * Math.PI / 12; for (let i = 0; i < 1200; i++) q = W.slide(q.x, q.z, q.y, Math.sin(a) * .04, Math.cos(a) * .04); out.push([q.x, q.z]); } return out; });
    must(r.every(([x, z]) => Math.abs(x) < 9.4 && z > -23.6 && z < .8), 'you can walk through an outside wall'); must(r.some(([x, z]) => Math.abs(x) > 5 || z < -15), 'you cannot get out of the first room');
  }));
  await check('click the floor to walk there', inside(async p => { const a = await at(p); await p.mouse.click(400, 330); await until(p, `Math.hypot(__home.st.p.x - ${a.x}, __home.st.p.z - ${a.z}) > .4`, 'clicking the floor does nothing'); }));
  await check('every place opens in the right room', inside(async p => {
    await all(p); const bad = await p.evaluate(async () => { const H = __home, bad = []; for (const q of H.places) { await H.go(q.k, true); H.frame(performance.now()); if (H.st.room.f !== q.f) bad.push(q.n + ' lands on floor ' + H.st.room.f); const e = Math.hypot(H.st.p.x - q.p[0], H.st.p.z - q.p[2]); if (e > .8) bad.push(`${q.n} is ${e.toFixed(1)} m off`); } return bad; }); must(!bad.length, bad.join('; '));
    await p.locator('#bPlaces').click(); await p.locator('#tabs button').nth(1).click(); await p.waitForTimeout(300); must(await p.locator('#strip button:visible').count() > 1, 'Places shows nothing on the first floor'); const img = await p.locator('#strip button:visible img').first().evaluate(i => i.decode().then(() => i.naturalWidth)); must(img > 100, 'the little pictures in Places are missing');
    await p.locator('#strip button:visible').first().click(); await p.waitForFunction('__home.st.room.f === 1', null, { timeout: 15000 }).catch(() => must(false, 'choosing a place upstairs does not take you there'));
  }));
  await check('something to see everywhere', inside(async p => {   // a hole in the house, or a room without light, shows up as a flat or black picture
    await all(p); const bad = await p.evaluate(async () => { window.__hold = true; const H = __home, bad = [], c = document.createElement('canvas'); c.width = 48; c.height = 32; const x = c.getContext('2d', { willReadFrequently: true }); for (const night of [0, 1]) { H.st.t = H.st.tt = night; H.V.time(night); for (const q of H.places) { await H.go(q.k, true); H.V.touch(); for (let i = 0; i < 4; i++) H.frame(performance.now() + i * 900); x.drawImage(document.querySelector('#gl'), 0, 0, 48, 32); const d = x.getImageData(0, 0, 48, 32).data; let m = 0, dark = 0; for (let i = 0; i < d.length; i += 4) { const l = (d[i] + d[i + 1] + d[i + 2]) / 3; m += l; if (l < 6) dark++; } m /= 1536; dark /= 1536; if (m < 22 || m > 235 || dark > .5) bad.push(`${q.n}${night ? ' in the evening' : ''} is ${m < 22 || dark > .5 ? 'black' : 'washed out'} (${m.toFixed(0)}, ${(dark * 100).toFixed(0)}% dark)`); } } return bad; }); must(!bad.length, bad.join('; '));
  }));
  await check('morning and evening', inside(async p => { await p.locator('#bSun').click(); await p.waitForFunction('__home.st.t === 1', null, { timeout: 60000 }).catch(() => must(false, 'the evening never comes')); must(await p.locator('#bSun').innerText() === 'Evening', 'the button still says Morning'); }));
  await check('plans show where you are', inside(async p => { await p.locator('#bPlans').click(); await p.waitForTimeout(300); must(await p.locator('#planSvg text').count() > 6, 'the plan has no room names'); must(/translate/.test(await p.locator('#me').getAttribute('transform') || ''), 'the plan does not show you'); await p.locator('#planTabs button').nth(2).click(); must(/Second/.test(await p.locator('#planTabs [aria-selected=true]').innerText()), 'the floors on the plan do not change'); }));
  await check('the film plays to the end', inside(async p => {
    await all(p); await p.locator('#bFilm').click(); await p.waitForFunction('__home.st.film', null, { timeout: 20000 }); must(await p.evaluate('__home.FILM >= 30 && __home.FILM <= 60'), 'the film should last 30 to 60 seconds'); await p.evaluate('__home.st.film.t = __home.FILM - .2; 0'); await p.waitForFunction('!__home.st.film', null, { timeout: 20000 }).catch(() => must(false, 'the film never ends')); must(await p.evaluate('__home.st.t === 1 && __home.st.room.f === -1'), 'the film should leave you outside, in the evening');
    await p.locator('#bFilm').click(); await p.waitForFunction('__home.st.film', null, { timeout: 20000 }); await p.keyboard.press('Escape'); must(await p.evaluate('!__home.st.film'), 'Escape does not stop the film');
  }));
  await check('button sounds', inside(async p => { await p.locator('#bPlaces').click(); await p.waitForFunction("fetch && __home.sound.ready.length > 0", null, { timeout: 20000 }).catch(() => must(false, 'the sounds did not load')); await p.locator('#bSound').click(); const n = await p.evaluate('__home.sound.played.length'); await p.locator('#bPlaces').click(); must(await p.evaluate('__home.sound.played.length') === n, 'sounds play when they are off'); }));
  await check('no 3D on this device', async () => { const p = await open({ raw: 1, before: () => { HTMLCanvasElement.prototype.getContext = () => null; } }); try { await p.locator('#fail').waitFor({ timeout: 20000 }).catch(() => must(false, 'a visitor without 3D sees nothing')); must(await p.evaluate("document.querySelector('#fail img').decode().then(() => true, () => false)"), 'the picture for visitors without 3D is missing'); } finally { await p.close(); } });
  await check('the build-it page', async () => { const p = await open({ raw: 1, q: 'build/' }); try { await ready(p); must(!await p.evaluate('window.__fail'), 'the build-it page did not start'); await p.locator('.toy', { hasText: 'Build' }).click(); must(await p.locator('#big').textContent() === 'Empty land', 'Build does not start at the empty land'); must(await p.locator('a[href="../"]').count(), 'there is no way back to the house'); must(!p.bad.length, p.bad.join('; ')); } finally { await p.close(); } });
  await b.close(); s.close(); console.log(failed ? `\n${failed} failed` : '\nall good'); process.exit(failed ? 1 : 0);
})();
