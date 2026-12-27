// Takes every picture in docs/shots from the built site. Run it again whenever the house changes.
const path = require('path'), { chromium } = require('playwright'), { serve, ARGS, ready } = require('./serve.cjs');
const OUT = path.join(__dirname, '../../docs/shots'), day = h => `__home.hour=${h}`, walk = t => `__home.setMode('walk');__home.seek(${t})`, build = b => `__home.setMode('build');__home.st.built=${b};__home.light();__home.sync()`, floor = f => `__home.hour=10;__home.setMode('floors');__home.setFloor(${f})`;
const WIDE = [['sunrise', day(7)], ['noon', day(12.5)], ['golden', day(17.6)], ['night', day(20)], ['back', day(20) + ';__home.orb.az=205;__home.camera()'], ['frame', build(4.6)], ['brick', build(6.6)], ['plaster', build(8.3)], ['apart', floor(1)], ['ground', floor(2) + ";__home.setMode('names')"], ['second', floor(4) + ";__home.setMode('names')"], ['rooms', "__home.setMode('rooms')"], ['porch', walk(9.2)], ['foyer', walk(26.4)], ['pooja', walk(36.6)], ['hall', walk(46.2)], ['courtyard', walk(54.8)], ['dining', walk(63.4)], ['office', walk(105)], ['front', walk(0)]];
const PHONE = [['phone-day', day(9)], ['phone-night', day(20)], ['phone-floors', floor(4) + ";__home.setMode('names')"], ['phone-walk', walk(0)]];
(async () => {
  const s = await serve(), b = await chromium.launch({ args: ARGS });
  const take = async (list, o) => { for (const [name, js] of list) { const p = await b.newPage({ ...o, reducedMotion: 'reduce' }); await p.goto(s.url); await ready(p); await p.evaluate(js + ';0'); await p.waitForTimeout(1500); await p.screenshot({ path: `${OUT}/${name}.jpg`, quality: 84, type: 'jpeg' }); console.log(name); await p.close(); } };
  const wide = { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1.5 }, n = Math.ceil(WIDE.length / 3);
  if (process.argv[2] !== 'preview') await Promise.all([take(WIDE.slice(0, n), wide), take(WIDE.slice(n, 2 * n), wide), take(WIDE.slice(2 * n), wide), take(PHONE, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 })]);
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, reducedMotion: 'reduce', deviceScaleFactor: 1.5 }); await p.goto(s.url); await ready(p); await p.addStyleTag({ content: '#dock{opacity:0}#sound,header{display:none}' }); await p.evaluate("__home.orb.d=52;__home.hour=9;0"); await p.evaluate("__home.orb.y=10.5;__home.camera();0"); await p.waitForTimeout(1200); await p.screenshot({ path: path.join(__dirname, '../../apps/web/src/home.jpg'), quality: 82, type: 'jpeg' });
  await b.close(); s.close();
})();
