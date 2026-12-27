// Films the site frame by frame, so clips are smooth even on a slow machine. Needs ffmpeg. Writes docs/<name>.mp4 and .gif
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), { chromium } = require('playwright'), { serve, ARGS, ready } = require('./serve.cjs');
const DOCS = path.join(__dirname, '../../docs'), TMP = path.join(__dirname, '../../.clips'), only = process.argv.slice(2);
const CLIPS = { // frames, then what frame i shows (k runs 0 to 1)
  day: [96, "__home.setMode('day')", "__home.hour=5.4+k*15.4;__home.orb.az=30+k*40;__home.camera()"],
  build: [96, "__home.setMode('build')", "__home.st.built=Math.min(12,k*13);__home.orb.az=36+k*30;__home.light();__home.sync();__home.camera()"],
  floors: [72, "__home.setMode('floors');__home.setFloor(0)", "const e=k<.4?0.5-Math.cos(k/.4*Math.PI)/2:k<.65?1:0.5+Math.cos((k-.65)/.35*Math.PI)/2;for(let i=0;i<4;i++)__home.st.lift[i]=e*5.2*i;__home.st.apart=e;Object.assign(__home.orb,{y:4.6+8.9*e,d:68+38*e,el:11+11*e,az:30+k*50});__home.view.apply();__home.camera()"],
  walk: [110, "__home.setMode('walk')", "__home.seek(14+k*44)"],
};
(async () => {
  const s = await serve(), b = await chromium.launch({ args: ARGS });
  await Promise.all(Object.entries(CLIPS).filter(c => !only.length || only.includes(c[0])).map(async ([name, [n, start, each]]) => {
    const dir = path.join(TMP, name); fs.mkdirSync(dir, { recursive: true });
    const p = await b.newPage({ viewport: { width: 960, height: 640 }, reducedMotion: 'reduce' }); await p.goto(s.url); await ready(p); await p.evaluate(start + ';0'); await p.waitForTimeout(1200);
    for (let i = 0; i < n; i++) { await p.evaluate(`{const k=${i}/${n - 1};${each}}new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(0))))`); await p.screenshot({ path: `${dir}/${String(i).padStart(4, '0')}.jpg`, quality: 92, type: 'jpeg' }); }
    await p.close(); const input = ['-y', '-v', 'error', '-framerate', '16', '-i', `${dir}/%04d.jpg`, '-frames:v', String(n)];
    execFileSync('ffmpeg', [...input, '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', `${DOCS}/${name}.mp4`]);
    execFileSync('ffmpeg', [...input, '-filter_complex', 'fps=10,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', `${DOCS}/${name}.gif`]); console.log(name);
  }));
  await b.close(); s.close();
})();
