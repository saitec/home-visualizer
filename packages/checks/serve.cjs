// A small file server. `npm start` uses it, and so do the checks. SUB serves the site under a folder, the way GitHub Pages does.
const http = require('http'), zlib = require('zlib'), fs = require('fs'), path = require('path');
const DIST = path.join(__dirname, '../../apps/web/dist'), SUB = '/home-visualizer/';
const TYPE = { json: 'application/json', wasm: 'application/wasm', html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', webp: 'image/webp', jpg: 'image/jpeg' };
const serve = (port = 0) => new Promise(done => {
  const s = http.createServer((q, r) => {
    let u = decodeURIComponent(q.url.split('?')[0]); if (!u.startsWith(SUB)) { r.statusCode = u === '/' ? 302 : 404; r.setHeader('location', SUB); return r.end(); }
    const f = path.join(DIST, u.slice(SUB.length) + (u.endsWith('/') ? 'index.html' : ''));
    if (!f.startsWith(DIST) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.statusCode = 404; return r.end(); }
    r.setHeader('content-type', TYPE[path.extname(f).slice(1)] || 'application/octet-stream'); const b = fs.readFileSync(f), small = /\.(html|js|css|json|wasm)$/.test(f); if (small) r.setHeader('content-encoding', 'gzip'); r.end(small ? zlib.gzipSync(b) : b);   // GitHub Pages squeezes these too
  }).listen(port, () => done({ url: `http://localhost:${s.address().port}${SUB}`, close: () => s.close() }));
});
// These machines draw 3D without a graphics card, so the browser needs telling
const ARGS = ['--ignore-gpu-blocklist', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const ready = p => p.waitForFunction('window.__home || window.__fail', null, { timeout: 180000 });
const all = p => p.waitForFunction('window.__fail || window.__home && window.__home.all', null, { timeout: 300000 });   // every floor is in
module.exports = { serve, DIST, ARGS, ready, all };
if (require.main === module) serve(+process.env.PORT || 4173).then(s => console.log('open ' + s.url));
