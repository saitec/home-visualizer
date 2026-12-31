// The page: loading, walking, the buttons, and the short film.
import { Vector3, CatmullRomCurve3 } from 'three';
import { View } from './view.js';
import { Walk } from './walk.js';
import { load as loadClicks, press, release, sound } from './build/clicks.js';

const $ = s => document.querySelector(s), body = document.body, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ease = t => t * t * (3 - 2 * t), phone = matchMedia('(pointer: coarse)').matches;
const FLOOR = { '-1': 'Outside', 0: 'Ground floor', 1: 'First floor', 2: 'Second floor', 3: 'Terrace' }, EYE = 1.6, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const home = await (await fetch('home/plan.json')).json(), params = new URLSearchParams(location.search);

// ---------- loading: the ground floor draws itself ----------
const plant = p => p.map(([x, z, r]) => `<circle cx="${x}" cy="${z}" r="${r}"/>`).join('');
const drawing = f => `<path class="wa" pathLength="1" d="${f.w}"/><path class="wi" pathLength="1" d="${f.win}"/><path class="fu" pathLength="1" d="${f.f}"/><g class="pl">${plant(f.p)}</g>`;
$('#sketch').innerHTML = drawing(home.floors[0]);
let done = 0, want = 15; const step = () => { done++; paint(); }, paint = () => { const p = Math.min(1, done / want); $('#sketch').style.setProperty('--p', p); $('#count').textContent = Math.round(p * 100); };
const fail = e => { console.error(e); body.classList.add('failed'); $('#load').classList.add('off'); window.__fail = String(e && e.message || e); };

let V; try { V = await View($('#gl'), { phone }); } catch (e) { fail(e); throw e; } step();
const walk = await Walk(V.J.walk); step();
try { await Promise.all([...['f0', 'out', 'f1', 'f2', 'f3'].map(z => V.shell(z, step)), V.zone('f0', step), V.skyPic().then(step)]); if (new URLSearchParams(location.search).has('evening')) await Promise.all([V.skyEve(), V.rest()]); } catch (e) { fail(e); throw e; }

// ---------- where you are ----------
const rooms = home.rooms.map(r => ({ ...r, lo: new Vector3(r.b[0], r.y[0], r.b[2]), hi: new Vector3(r.b[1], r.y[1], r.b[3]), at: new Vector3((r.b[0] + r.b[1]) / 2, r.y[0] + 1.5, (r.b[2] + r.b[3]) / 2) }));
const garden = rooms.at(-1); garden.at.set(-6.5, 3, 9); garden.exp = [-.15, 1.15]; rooms.at(-2).exp = [-.45, 1.2]; rooms.at(-2).at.set(5, 13, -8); for (const r of rooms) { r.exp ||= [3.5, 1.85]; if (r.n === 'Courtyard') { r.exp = [3.4, 1.8]; r.at.set(-1.2, 1.9, -9.8); } if (r.n === 'Sit-out') r.exp = [2.9, 1.8]; if (r.n === 'Foyer') r.exp = [4.1, 2.1]; if (r.n === 'Pooja') r.at.set(-5.4, 1.9, -5.2); if (/Bath/.test(r.n)) r.exp = [4, 2.2]; const by = { Office: 2.7, 'Long table': 3.05, 'Back bedroom': 3, Pooja: 3.1, Living: 3.8, Dining: 3.1, Gallery: r.f === 2 ? 2.4 : 2.9 }[r.n]; if (by) r.exp[0] = by; }
const roomAt = p => rooms.find((r, i) => i < rooms.length - 1 && p.x >= r.b[0] && p.x <= r.b[1] && p.z >= r.b[2] && p.z <= r.b[3] && p.y > r.y[0] - .1 && p.y < (r.n === 'Courtyard' ? 4.1 : r.y[1] + .2)) || garden;
if (!window.__noseen) fetch('home/g/seen.json').then(r => r.ok ? r.json() : null).then(s => s && V.useSeen(s, p => st.film?.plan ? null : rooms.indexOf(roomAt(p)))).catch(() => { });   // what each room can see; without it everything is drawn
const st = { p: new Vector3(), yaw: 0, pitch: 0, wy: 0, wp: 0, vx: 0, vz: 0, y: 0, path: null, room: null, exp: 3.5, t: 0, tt: 0, film: null, ready: false };
const keys = new Set(), stick = { x: 0, y: 0 }, cut = { v: 0 };

function label(r) { const a = st.as, n0 = a && a.f === r.f && Math.hypot(st.p.x - a.x, st.p.z - a.z) < 1.3 && !st.film ? a.n : r.n; if (r === st.room && n0 === st.name) return; st.room = r; st.name = n0; $('#floor').textContent = FLOOR[r.f];  const n = $('#room'); n.textContent = n0; n.classList.remove('in'); void n.offsetWidth; n.classList.add('in'); document.querySelectorAll('#places [data-k]').forEach(b => b.classList.toggle('here', b.dataset.n === n0 && +b.dataset.f === r.f)); }
function stand(x, z, y, yaw, pitch) { const s = walk.near(x, z, y, 2.5); if (s) { st.p.set(s.x, s.y, s.z); st.y = s.y; } st.yaw = st.wy = yaw; st.pitch = st.wp = pitch; st.vx = st.vz = 0; st.path = null; V.touch(); }
let hop = 0; async function go(k, quick) {   // a soft cut to another room
  const p = home.places.find(q => q.k === k); if (!p) return; stopFilm(); const me = ++hop; await need(p.f); if (me !== hop) return; if (!quick) { $('#cut').classList.add('on'); await wait(260); if (me !== hop) return; }
  stand(p.p[0], p.p[2], p.p[1] - EYE, p.yaw, clamp(p.pitch, -.35, .3)); st.as = { n: p.n, f: p.f, x: st.p.x, z: st.p.z }; const r = roomAt(eyeAt()); st.exp = goal(r); label(r); V.shine(r, true); hint(false); await wait(40); $('#cut').classList.remove('on');
}
const wait = ms => new Promise(r => setTimeout(r, ms)), eyeAt = () => new Vector3(st.p.x, st.y + EYE, st.p.z), goal = r => r.exp[0] + (r.exp[1] - r.exp[0]) * st.t;
const got = { f0: 1 }; const bring = z => got[z] ||= V.zone(z).then(() => V.rest()); const need = async f => { if (f < 0) await bring('out'); if (f >= 1) { const t = setTimeout(() => $('#cut').classList.add('on', 'busy'), 200); await Promise.all([bring('f1'), f >= 2 && bring('f2'), f >= 2 && bring('f3')]); clearTimeout(t); $('#cut').classList.remove('busy'); } };

// ---------- hands ----------
const gl = $('#gl'); let drag = null;
gl.addEventListener('pointerdown', e => { if (drag) return; gl.setPointerCapture(e.pointerId); gl.focus({ preventScroll: true }); drag = { id: e.pointerId, x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: e.timeStamp, far: 0 }; closeAll(); });
gl.addEventListener('pointermove', e => { if (!drag || e.pointerId !== drag.id) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.far = Math.max(drag.far, Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy)); if (drag.far > 5) { if (st.film) stopFilm(); const k = V.cam.fov * Math.PI / 180 / V.size[1] * 1.15; st.wy += dx * k; st.wp = clamp(st.wp + dy * k, -1.25, 1.25); st.turning = true; hint(false); V.touch(); } });
gl.addEventListener('pointerup', e => { if (!drag || e.pointerId !== drag.id) return; if (drag.far < 7 && e.timeStamp - drag.t < 450) tap(e.clientX, e.clientY); drag = null; });
gl.addEventListener('pointercancel', () => { drag = null; });
gl.addEventListener('wheel', e => { e.preventDefault(); if (st.film) stopFilm(); const f = clamp(-e.deltaY, -60, 60) / 60; st.vx -= Math.sin(st.yaw) * f * .9; st.vz -= Math.cos(st.yaw) * f * .9; st.path = null; hint(false); }, { passive: false });
function tap(x, y) { if (st.film) return stopFilm(); const r = gl.getBoundingClientRect(), w = V.pick(x - r.left, y - r.top); if (!w) return; const s = walk.near(w.x, w.z, w.y, 1.6); if (!s) return; const path = walk.path(st.p.x, st.p.z, st.y, s); if (path) { st.path = path; st.turning = false; ring(s); hint(false); } else if (Math.hypot(s.x - st.p.x, s.z - st.p.z) < 14) { ring(s); $('#cut').classList.add('on'); setTimeout(() => { stand(s.x, s.z, s.y, st.yaw, st.pitch); $('#cut').classList.remove('on'); }, 260); } }
let mark = null; function ring(s) { mark = { ...s, t: performance.now() }; }
const KEY = { KeyW: 'f', ArrowUp: 'f', KeyS: 'b', ArrowDown: 'b', KeyA: 'l', KeyD: 'r', ArrowLeft: 'tl', ArrowRight: 'tr', KeyQ: 'tl', KeyE: 'tr' };
addEventListener('keydown', e => { if (e.target.closest?.('input,select')) return; if (e.key === 'Escape') { closeAll(); stopFilm(); } if (e.metaKey || e.ctrlKey || e.altKey) return; const k = KEY[e.code]; if (e.key === 'Shift') keys.add('run'); if (!k) return; e.preventDefault(); if (st.film) stopFilm(); keys.add(k); st.path = null; hint(false); });
addEventListener('keyup', e => { if (e.key === 'Shift') keys.delete('run'); const k = KEY[e.code]; if (k) keys.delete(k); }); addEventListener('blur', () => keys.clear());
const pad = $('#stick'), knob = $('#stick i'); let pid = null; const push = e => { const r = pad.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left) / R - 1, y = (e.clientY - r.top) / R - 1; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } stick.x = x; stick.y = y; knob.style.translate = `${x * R * .55}px ${y * R * .55}px`; };
pad.addEventListener('pointerdown', e => { pid = e.pointerId; pad.setPointerCapture(pid); if (st.film) stopFilm(); st.path = null; hint(false); push(e); }); pad.addEventListener('pointermove', e => e.pointerId === pid && push(e)); for (const n of ['pointerup', 'pointercancel']) pad.addEventListener(n, () => { pid = null; stick.x = stick.y = 0; knob.style.translate = ''; });

// ---------- each frame ----------
function move(dt) {
  const f = (keys.has('f') - keys.has('b')) - stick.y * 1.0, s = (keys.has('r') - keys.has('l')) + stick.x; st.wy += (keys.has('tl') - keys.has('tr')) * dt * 1.7;
  const run = keys.has('run') ? 3.6 : 1.75, l = Math.max(1, Math.hypot(f, s)), sy = Math.sin(st.yaw), cy = Math.cos(st.yaw); let tx = (-sy * f + cy * s) / l * run, tz = (-cy * f - sy * s) / l * run;
  if (st.path) { let q = st.path[0]; while (q && Math.hypot(q.x - st.p.x, q.z - st.p.z) < (st.path.length > 1 ? .4 : .05)) { st.path.shift(); q = st.path[0]; }
    if (!q) st.path = null; else { let left = 0, a = st.p; for (const b of st.path) { left += Math.hypot(b.x - a.x, b.z - a.z); a = b; } const d = Math.hypot(q.x - st.p.x, q.z - st.p.z), v = Math.min(2.3, .25 + left * 1.7); tx = (q.x - st.p.x) / d * v; tz = (q.z - st.p.z) / d * v; if (!st.turning && left > .8) { const w = Math.atan2(-tx, -tz); let e = w - st.wy; e = Math.atan2(Math.sin(e), Math.cos(e)); st.wy += e * Math.min(1, dt * 2.2); st.wp += (-.03 - st.wp) * Math.min(1, dt * 1.2); } } }
  const k = 1 - Math.exp(-dt * 9); st.vx += (tx - st.vx) * k; st.vz += (tz - st.vz) * k; const v = Math.hypot(st.vx, st.vz);
  if (v > .004) { const n = Math.ceil(v * dt / .05), h = dt / n; for (let i = 0; i < n; i++) { const a = walk.slide(st.p.x, st.p.z, st.p.y, st.vx * h, st.vz * h); st.p.set(a.x, a.y, a.z); } V.touch(); }
  st.y += (st.p.y - st.y) * (1 - Math.exp(-dt * 11)); if (Math.abs(st.y - st.p.y) > .001) V.touch();
  const q = 1 - Math.exp(-dt * 22), a = st.wy - st.yaw, b = st.wp - st.pitch; if (Math.abs(a) + Math.abs(b) > 1e-4) { st.yaw += a * q; st.pitch += b * q; V.touch(); } V.cam.position.set(st.p.x, st.y + EYE, st.p.z); V.cam.rotation.set(st.pitch, st.yaw, 0);
}
let last = 0, slow = 0; function frame(now, forced) {
  const dt = clamp((now - last) / 1000, .001, .12); last = now; if (!st.ready) return;
  if (st.t !== st.tt && !st.film) { st.t += clamp(st.tt - st.t, -dt / 1.6, dt / 1.6); if (Math.abs(st.t - st.tt) < .004) st.t = st.tt; V.time(ease(st.t)); if (st.t === st.tt) V.relight(); }
  if (st.film) { filmStep(dt); if (!st.film) return; } else move(dt); const r = st.film ? st.film.room : roomAt(V.cam.position); label(r); V.shine(r, !!st.film); const g = goal(r); if (!st.film && Math.abs(g - st.exp) > .004) { st.exp += (g - st.exp) * (1 - Math.exp(-dt * 2.2)); V.touch(); } V.expose(st.exp); drawMark(now); V.lens(st.film ? 21 : phone ? 23 : 21); return V.draw(now);
}
const expose = V.expose; let lastExp; V.expose = e => { if (Math.abs(e - lastExp) < .001) return; lastExp = e; expose(e); }; const lens = V.lens; let lastLens; V.lens = m => { const k = m + ':' + V.cam.aspect; if (k === lastLens) return; lastLens = k; lens(m); };
const tick = n => { if (!window.__hold) frame(n); requestAnimationFrame(tick); };
const m = $('#mark'); function drawMark(now) { if (!mark) return; const k = (now - mark.t) / 900; if (k > 1) { mark = null; m.style.opacity = 0; return; } const v = new Vector3(mark.x, mark.y, mark.z).project(V.cam); if (v.z > 1) { m.style.opacity = 0; return; } const d = Math.hypot(mark.x - st.p.x, mark.z - st.p.z), s = clamp(150 / (d + .6), 18, 110) * (.6 + .4 * ease(Math.min(1, k * 2))); m.style.opacity = 1 - k; m.style.transform = `translate(${(v.x + 1) / 2 * V.size[0]}px,${(1 - v.y) / 2 * V.size[1]}px) translate(-50%,-50%) scale(${s / 100},${s / 100 * .42})`; }

// ---------- the film: a walk from the plan to the front at dusk ----------
export const SHOTS = [   // each shot: seconds, and how the camera moves in it. a and b are [x, y, z, look x, look y, look z]
  { s: 4.2, plan: 1, a: [-.9, 24, -9.5, -.9, 0, -9.6], b: [-.9, 9.5, -9.2, -1.0, 0, -9.7] },
  { s: 6.2, a: [-.5, 2.0, -5.2, -1.3, 2.2, -13], b: [-.75, 2.05, -7.6, -1.6, 2.35, -13.5] },
  { s: 4.6, a: [-4.0, 2.0, -12.9, -8, 1.8, -8.6], b: [-4.6, 1.95, -12.0, -8.2, 1.6, -8.4] },
  { s: 4.6, a: [-4.3, 1.95, -11.4, -7.6, 1.6, -16.5], b: [-5.3, 1.9, -12.0, -7.4, 1.5, -17] },
  { s: 4.4, a: [-4.9, 2.05, -18.9, -7.8, 1.7, -22], b: [-5.4, 2.0, -18.6, -8.1, 1.6, -21.5] },
  { s: 5.0, a: [-4.7, 2.0, -2.7, -8.7, 1.75, -4.8], b: [-5.7, 1.95, -3.2, -8.8, 1.75, -4.6] },
  { s: 4.6, a: [2.75, 2.0, -9.2, 8, 1.75, -6.9], b: [3.4, 1.95, -8.9, 8.2, 1.7, -6.9] },
  { s: 4.8, a: [2.6, 6.0, -15.6, -2.4, 4.4, -10.8], b: [2.6, 5.9, -13.4, -2.9, 4.5, -11.6] },
  { s: 4.4, a: [.9, 5.75, -7.3, -1.8, 5.4, -1.5], b: [-.2, 5.7, -6.8, -1.5, 5.4, -1.5] },
  { s: 4.4, a: [4.3, 9.4, -17.4, 8.0, 8.9, -21], b: [4.6, 9.35, -18.2, 8.2, 8.9, -20.8], t: .0 },
  { s: 10.5, a: [-9.5, 2.6, 13.0, -1.2, 4.6, 0], b: [-7.6, 3.4, 19.5, -.3, 5.6, 0], t0: 0, t1: 1 }];
const FILM = SHOTS.reduce((a, s) => a + s.s, 0);
function filmAt(t) { let i = 0; while (i < SHOTS.length - 1 && t >= SHOTS[i].s) t -= SHOTS[i++].s; const s = SHOTS[i], k = clamp(t / s.s, 0, 1), e = i === 0 ? k * k * (3 - 2 * k) : .5 * k + .5 * ease(k), L = s.a.map((v, j) => v + (s.b[j] - v) * e), veil = i && t < .35 ? 1 - t / .35 : s.s - t < .35 && i < SHOTS.length - 1 ? 1 - (s.s - t) / .35 : i === 0 && t < .5 ? 1 - t * 2 : i === SHOTS.length - 1 && s.s - t < 1.1 ? 1 - (s.s - t) / 1.1 : 0; return { i, L, veil: ease(veil), plan: s.plan, light: s.t1 ? ease(clamp((k - .12) / .55, 0, 1)) : 0 }; }
let shot = -1; function filmPose(t) {
  const f = filmAt(t), [x, y, z, a, b, c] = f.L; V.cam.position.set(x, y, z); const dx = a - x, dy = b - y, dz = c - z; V.cam.rotation.set(f.plan ? -Math.PI / 2 + .02 : Math.atan2(dy, Math.hypot(dx, dz)), f.plan ? 0 : Math.atan2(-dx, -dz), 0);
  if (f.i !== shot) { shot = f.i; for (const q of ['f1', 'f2', 'f3']) if (V.zones[q]) V.zones[q].visible = !f.plan; topOff(!!f.plan); const s = SHOTS[f.i].b; st.film.plan = f.plan; st.film.room = f.plan ? rooms.find(q => q.n === 'Courtyard') : roomAt(new Vector3(s[0], s[1], s[2])); }
  st.exp = f.plan ? 3 : goal(st.film.room);
  if (f.light !== st.t) { st.t = f.light; st.exp = goal(st.film.room); V.time(ease(st.t)); if (f.light === 1) V.relight(); } $('#cut').style.opacity = f.veil; $('#cut').style.transition = 'none'; V.touch();
}
const topOff = off => { V.U.uShine.value = off ? .06 : 1; V.relight();   // from above there's no room to mirror
  for (const o of V.all) if (o.userData.zone === 'f0' && /^(ceil\w*|soffit|bulb)$/.test(o.material.name || '')) o.layers.set(off ? 5 : 0); };
function filmStep(dt) { st.film.t += dt; $('#line i').style.scale = `${st.film.t / FILM} 1`; if (st.film.t >= FILM) return stopFilm(true); filmPose(st.film.t); }
async function startFilm() { closeAll(); hint(false); await Promise.all([need(2), dusk]); st.film = { t: 0 }; st.path = null; shot = -1; st.tt = 0; body.classList.add('film'); }
function stopFilm(end) { if (!st.film) return; const p = V.cam.position.clone(), yaw = V.cam.rotation.y, night = st.t > .5; st.film = null; body.classList.remove('film'); $('#cut').style.opacity = ''; $('#cut').style.transition = ''; for (const q in V.zones) V.zones[q].visible = true; topOff(false); st.tt = night ? 1 : 0; setNight(night, true);
  if (end) { stand(...FRONT); } else { const s = walk.near(p.x, p.z, p.y - EYE, 6) || walk.near(-.8, -8, .46, 3); stand(s.x, s.z, s.y, yaw, 0); } V.relight(); }
const F = home.places.find(p => p.k === 'front'), FRONT = [F.p[0], F.p[2], F.p[1] - EYE, F.yaw, F.pitch];

// ---------- buttons ----------
const closeAll = () => { for (const [b, p] of [['#bPlaces', '#places'], ['#bPlans', '#plans']]) { $(p).classList.remove('on'); $(p).inert = true; $(b).setAttribute('aria-expanded', 'false'); } body.classList.remove('open'); };
const toggle = (b, p) => { const on = !$(p).classList.contains('on'); closeAll(); if (on) { $(p).classList.add('on'); $(p).inert = false; $(b).setAttribute('aria-expanded', 'true'); body.classList.add('open'); if (p === '#plans') plan(Math.max(0, Math.min(2, st.room?.f ?? 0))); else tab(st.room?.f ?? 0); } };
$('#bPlaces').onclick = () => toggle('#bPlaces', '#places'); $('#bPlans').onclick = () => toggle('#bPlans', '#plans'); $('#bFilm').onclick = () => st.film ? stopFilm() : startFilm();
function setNight(on, quiet) { if (!quiet) st.tt = on ? 1 : 0; $('#bSun').setAttribute('aria-pressed', on); $('#bSun span').textContent = on ? 'Evening' : 'Morning'; } $('#bSun').onclick = async () => { if (st.film) stopFilm(); await dusk; setNight(st.tt < .5); };
$('#bFull').onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.(); if (!document.documentElement.requestFullscreen) $('#bFull').hidden = true;
$('#bSound').onclick = () => { sound.on = !sound.on; $('#bSound').setAttribute('aria-pressed', sound.on); }; $('#bSound').setAttribute('aria-pressed', sound.on);
addEventListener('pointerdown', e => { const b = e.target.closest('button'); if (b) { (window.__c ||= loadClicks()); press(b.dataset.s ? 'raddy-medium' : 'uhk-soft'); addEventListener('pointerup', () => release(b.dataset.s ? 'raddy-medium' : 'uhk-soft'), { once: true }); } }, true);
const tabs = [0, 1, 2, 3, -1]; $('#tabs').innerHTML = tabs.map(f => `<button type="button" role="tab" data-f="${f}">${FLOOR[f]}</button>`).join('');
$('#strip').innerHTML = home.places.map(p => `<button type="button" data-k="${p.k}" data-n="${p.n}" data-f="${p.f}"><img src="home/p/${p.k}.webp" alt="" loading="lazy" width="320" height="200"><b>${p.n}</b></button>`).join('');
const tab = f => { document.querySelectorAll('#tabs button').forEach(b => b.setAttribute('aria-selected', +b.dataset.f === f)); document.querySelectorAll('#strip button').forEach(b => b.hidden = +b.dataset.f !== f); $('#strip').scrollLeft = 0; };
$('#tabs').onclick = e => { const b = e.target.closest('button'); if (b) tab(+b.dataset.f); }; $('#strip').onclick = e => { const b = e.target.closest('button'); if (b) { closeAll(); go(b.dataset.k); } };
let pf = 0; function plan(f) { pf = f; const r = home.rooms.filter(q => q.f === f); $('#planSvg').innerHTML = drawing(home.floors[f]) + `<g class="nm">${r.map(q => `<text x="${(q.b[0] + q.b[1]) / 2}" y="${(q.b[2] + q.b[3]) / 2}">${q.n}</text>`).join('')}</g><g id="me"><path d="M0 0L-1.3 -2.6A2.900 2.900 0 0 1 1.300 -2.600Z"/><circle r=".42"/></g>`; document.querySelectorAll('#planTabs button').forEach(b => b.setAttribute('aria-selected', +b.dataset.f === f)); dot(); }
const dot = () => { const d = $('#me'); if (!d || !$('#plans').classList.contains('on')) return; const f = st.room?.f; d.style.display = f === pf || (f === -1 && pf === 0) ? '' : 'none'; d.setAttribute('transform', `translate(${clamp(V.cam.position.x, -9.6, 9.6)} ${clamp(V.cam.position.z, -23.5, .6)}) rotate(${-V.cam.rotation.y * 180 / Math.PI})`); }; setInterval(dot, 60);
$('#planTabs').innerHTML = [0, 1, 2].map(f => `<button type="button" role="tab" data-f="${f}">${FLOOR[f]}</button>`).join(''); $('#planTabs').onclick = e => { const b = e.target.closest('button'); if (b) plan(+b.dataset.f); };
$('#planSvg').onclick = async e => { const s = $('#planSvg'), q = new DOMPoint(e.clientX, e.clientY).matrixTransform(s.getScreenCTM().inverse()), y = [.457, 4.115, 7.772][pf]; const w = walk.near(q.x, q.y, y, 1.6); if (!w) return; closeAll(); await need(pf); $('#cut').classList.add('on'); await wait(260); stand(w.x, w.z, w.y, st.yaw, 0); await wait(40); $('#cut').classList.remove('on'); };
const hint = on => { if (!on && !st.ready) return; $('#hint').classList.toggle('on', on); }; $('#hint').innerHTML = phone ? '<b>Swipe</b> to look <i></i> <b>Tap the floor</b> to walk' : '<b>Drag</b> to look <i></i> <b>Click the floor</b> or use <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> to walk';

// ---------- open the door ----------
const START = params.get('at') && home.places.some(p => p.k === params.get('at')) ? params.get('at') : 'court'; if (params.has('evening')) { st.t = st.tt = 1; V.time(1); setNight(true); }
closeAll(); tab(0); { const p = home.places.find(q => q.k === START); if (p.f) await need(p.f); stand(p.p[0], p.p[2], p.p[1] - EYE, p.yaw, clamp(p.pitch, -.35, .3)); } const r0 = roomAt(eyeAt()); st.exp = goal(r0); st.ready = true; last = performance.now(); frame(last); done = want; paint();
window.__home = { V, st, sound, go, walk, rooms, places: home.places, startFilm, stopFilm, filmPose, FILM, frame, setNight, need, bring, eye: EYE, walkTo: (x, z, y) => { const s = walk.near(x, z, y, 1.5); st.path = s && walk.path(st.p.x, st.p.z, st.y, s); return !!st.path; } };
requestAnimationFrame(tick); setTimeout(() => { $('#load').classList.add('off'); body.classList.add('in'); hint(true); setTimeout(() => hint(false), 9000); }, params.has('fast') ? 0 : 500);
const dusk = Promise.all([bring('out'), V.skyEve(), V.plantTrees().catch(e => console.warn(e)), V.rest()]);
(async () => { await dusk; for (const z of ['f1', 'f2', 'f3']) { await wait(params.has('fast') ? 0 : 900); try { await bring(z); } catch (e) { console.warn('could not load', z, e); delete got[z]; } } V.relight(); window.__home.all = true; })();
if (params.has('film')) startFilm();
