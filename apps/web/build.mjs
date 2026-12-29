// Copies the page into dist/ and puts three.js next to it, so the finished site needs no other server.
import { cpSync, rmSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const src = path.join(here, 'src'), dist = path.join(here, 'dist');
const three = path.dirname(createRequire(import.meta.url).resolve('three'));

rmSync(dist, { recursive: true, force: true }); cpSync(src, dist, { recursive: true });
mkdirSync(path.join(dist, 'lib'), { recursive: true });
for (const f of ['three.module.js', 'three.core.js']) cpSync(path.join(three, f), path.join(dist, 'lib', f));
// the reader for the packed pictures, with its imports pointed at the copies here
const jsm = path.join(three, '../examples/jsm'), take = (from, to) => writeFileSync(path.join(dist, 'lib', to), readFileSync(path.join(jsm, from), 'utf8').replace(/from '(\.\.?\/)+(?:[\w-]+\/)*([\w.-]+\.js)'/g, "from './$2'"));
for (const [a, b] of [['loaders/KTX2Loader.js', 'KTX2Loader.js'], ['utils/WorkerPool.js', 'WorkerPool.js'], ['math/ColorSpaces.js', 'ColorSpaces.js'], ['libs/ktx-parse.module.js', 'ktx-parse.module.js'], ['libs/zstddec.module.js', 'zstddec.module.js']]) take(a, b);
mkdirSync(path.join(dist, 'lib/basis'), { recursive: true }); for (const f of ['basis_transcoder.js', 'basis_transcoder.wasm']) cpSync(path.join(jsm, 'libs/basis', f), path.join(dist, 'lib/basis', f));
writeFileSync(path.join(dist, '.nojekyll'), '');

const html = readFileSync(path.join(dist, 'index.html'), 'utf8');
if (!html.includes('./lib/three.module.js')) throw new Error('index.html no longer points at lib/three.module.js');
console.log('built apps/web/dist');
