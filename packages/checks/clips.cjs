// Films the site one frame at a time, so clips are smooth even on a slow machine. Needs ffmpeg. Writes docs/<name>.mp4, some with a .gif
// node clips.cjs film        only this one.   SIZE=1920x1080 FPS=30 node clips.cjs film   for the big version
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), { chromium } = require('playwright'), { serve, ARGS, all } = require('./serve.cjs');
const DOCS = path.join(__dirname, '../../docs'), TMP = path.join(__dirname, '../../.clips'), only = process.argv.slice(2), [W, H] = (process.env.SIZE || '1280x720').split('x').map(Number), FPS = +process.env.FPS || 24, CREW = +process.env.CREW || 3;
const CLIPS = { // seconds, what to do first, what second t shows, make a gif?
  film: ['FILM', `__home.st.film = { t: 0 }; document.body.classList.add('film')`, `__home.st.film.t = Math.max(0, t - .001); __home.frame(1e9)`, 0],
  evening: [6, `await __home.go('court', true)`, `const k = Math.min(1, Math.max(0, (t - .8) / 3.8)), e = k * k * (3 - 2 * k); __home.st.t = __home.st.tt = e; __home.V.time(e); const x = __home.st.room.exp; __home.st.exp = x[0] + (x[1] - x[0]) * e; __home.V.relight(); __home.frame(1e9)`, 1],
  walk: [6, `await __home.go('foyer', true); __home.walkTo(-3.2, -12.6, .46)`, `__home.frame(1e9 + t * 1000)`, 1],
};
(async () => {
  const s = await serve(), b = await chromium.launch({ args: ARGS });
  for (const [name, [len, start, each, gif]] of Object.entries(CLIPS)) {
    if (only.length && !only.includes(name)) continue; const dir = path.join(TMP, name); fs.mkdirSync(dir, { recursive: true }); let secs = len, n = 0;
    const seat = async k => { const p = await b.newPage({ viewport: { width: W, height: H } }); await p.addInitScript(() => { window.__hold = true; }); await p.goto(s.url + '?fast'); await all(p); await p.addStyleTag({ content: 'nav,#hint,#stick,#here,#line{display:none!important}' }); if (len === 'FILM') secs = await p.evaluate('__home.FILM'); n = Math.round(secs * FPS); await p.evaluate(`(async () => { ${start}; __home.V.touch(); __home.frame(1e9); })()`); return p; };
    const crew = name === 'walk' ? 1 : CREW, pages = []; for (let k = 0; k < crew; k++) pages.push(await seat(k));   // the walk goes in order; the others can be shared out
    await Promise.all(pages.map(async (p, k) => { for (let i = Math.floor(n * k / crew); i < Math.floor(n * (k + 1) / crew); i++) { const f = `${dir}/${String(i).padStart(5, '0')}.jpg`; if (name !== 'walk' && process.env.KEEP && fs.existsSync(f)) continue; await p.evaluate(`{ const t = ${i / FPS}; __home.V.touch(); ${each} } 0`); await p.screenshot({ path: f, quality: 93, type: 'jpeg' }); if (i % 100 === 0) console.log(name, i, 'of', n); } await p.close(); }));
    const input = ['-y', '-v', 'error', '-framerate', String(FPS), '-i', `${dir}/%05d.jpg`, '-frames:v', String(n)];
    execFileSync('ffmpeg', [...input, '-c:v', 'libx264', '-preset', 'slow', '-crf', process.env.CRF || '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', `${DOCS}/${name}.mp4`]);
    if (gif) execFileSync('ffmpeg', [...input, '-filter_complex', 'fps=10,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', `${DOCS}/${name}.gif`]); console.log(name, 'done');
  }
  await b.close(); s.close();
})();
