// Copies the page into dist/ and puts three.js next to it, so the finished site needs no other server.
import { cpSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const src = path.join(here, 'src'), dist = path.join(here, 'dist');
const three = path.dirname(createRequire(import.meta.url).resolve('three'));

cpSync(src, dist, { recursive: true });
mkdirSync(path.join(dist, 'lib'), { recursive: true });
for (const f of ['three.module.js', 'three.core.js']) cpSync(path.join(three, f), path.join(dist, 'lib', f));
writeFileSync(path.join(dist, '.nojekyll'), '');

const html = readFileSync(path.join(dist, 'index.html'), 'utf8');
if (!html.includes('./lib/three.module.js')) throw new Error('index.html no longer points at lib/three.module.js');
console.log('built apps/web/dist');
