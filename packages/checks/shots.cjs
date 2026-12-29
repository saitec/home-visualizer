// Takes every picture in docs/shots from the built site, and the preview people see in a chat. Run it again whenever the house changes.
// node shots.cjs             all of them
// node shots.cjs court night only names with these words
const path = require('path'), fs = require('fs'), { chromium } = require('playwright'), { serve, ARGS, ready, all } = require('./serve.cjs');
const OUT = path.join(__dirname, '../../docs/shots'), only = process.argv.slice(2), want = n => !only.length || only.some(o => n.includes(o));
// draws until the light, the reflections and the brightness have settled
const SETTLE = `for (let i = 0; i < 6; i++) { __home.V.touch(); __home.frame(performance.now() + i * 900); }`, NIGHT = `__home.st.t = __home.st.tt = 1; __home.V.time(1); __home.V.relight(); __home.setNight(true);`;
(async () => {
  const s = await serve(), b = await chromium.launch({ args: ARGS }); fs.mkdirSync(OUT, { recursive: true });
  const open = async (o, q = '?fast') => { const p = await b.newPage({ reducedMotion: 'reduce', ...o }); await p.addInitScript(() => { window.__hold = true; }); await p.goto(s.url + q); await all(p); await p.evaluate(`document.querySelector('#hint').classList.remove('on')`); return p; };
  const snap = (p, name, file) => p.screenshot({ path: file || `${OUT}/${name}.jpg`, quality: 86, type: 'jpeg' }).then(() => console.log(name));
  const rooms = async (o, pre, names, night) => { const list = names.filter(n => want(pre + n + (night ? '-evening' : ''))); if (!list.length) return; const p = await open(o); if (night) await p.evaluate(NIGHT); for (const n of list) { await p.evaluate(`(async () => { await __home.go('${n}', true); ${SETTLE} })()`); await p.waitForTimeout(400); await snap(p, pre + n + (night ? '-evening' : '')); } await p.close(); };
  const wide = { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1.5 }, phone = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true };
  const places = JSON.parse(fs.readFileSync(path.join(__dirname, '../../apps/web/src/home/plan.json'), 'utf8')).places.map(p => p.k);
  await rooms(wide, '', places); await rooms(wide, '', ['court', 'hall', 'dining', 'pooja', 'bed', 'terrace', 'front'], true); await rooms(phone, 'phone-', ['court', 'kitchen', 'front']); await rooms(phone, 'phone-', ['court'], true);
  for (const [pre, o] of [['', wide], ['phone-', phone]]) for (const [n, id] of [['places', '#bPlaces'], ['plans', '#bPlans']]) if (want(pre + n)) { const p = await open(o); await p.evaluate(SETTLE); await p.locator(id).click(); await p.waitForTimeout(900); await snap(p, pre + n); await p.close(); }
  if (want('loading')) { const p = await b.newPage({ ...wide }); await p.route(/f1_shell/, r => new Promise(() => { })); await p.goto(s.url); await p.waitForTimeout(6000); await snap(p, 'loading'); await p.close(); }
  if (want('preview')) { const p = await open({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 }); await p.addStyleTag({ content: 'nav,#here,#hint,#stick{display:none!important}' }); await p.evaluate(`(async () => { await __home.go('front', true); ${NIGHT} ${SETTLE} })()`); await p.waitForTimeout(400); await snap(p, 'preview', path.join(__dirname, '../../apps/web/src/home.jpg')); await p.close(); }
  await b.close(); s.close();
})();
