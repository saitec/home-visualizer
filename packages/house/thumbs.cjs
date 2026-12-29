// Takes the little pictures for the Places button from the finished page. node packages/house/thumbs.cjs
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'); const { serve, ARGS, all } = require('../checks/serve.cjs');
const OUT = path.join(__dirname, '../../apps/web/src/home/p');
(async () => {
  const s = await serve(), b = await chromium.launch({ args: ARGS }), p = await b.newPage({ viewport: { width: 560, height: 350 } }); fs.mkdirSync(OUT, { recursive: true });
  await p.addInitScript(() => { window.__hold = true; }); await p.goto(s.url + '?fast'); await all(p);
  const names = await p.evaluate(() => window.__home.places.map(q => q.k));
  for (const k of names) { const d = await p.evaluate(async k => { const H = window.__home; await H.go(k, true); H.V.touch(); for (let i = 0; i < 5; i++) H.frame(performance.now() + i * 900); return document.querySelector('#gl').toDataURL('image/webp', .8); }, k); fs.writeFileSync(`${OUT}/${k}.webp`, Buffer.from(d.split(',')[1], 'base64')); }
  console.log(names.length + ' pictures in apps/web/src/home/p'); await b.close(); s.close();
})();
