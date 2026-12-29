// Six toys, one bar of controls, one camera.
import * as THREE from 'three';
import { createView } from './view.js';
import { Stage } from './toys.js';
import { load, press as down, release as up, tap, sound, ratchet } from './clicks.js';
import { pose, AT, LENGTH, STOPS } from './walk.js';
import { ROOMS } from './rooms.js';

const $ = id => document.getElementById(id), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t < .5 ? 4 * t * t * t : 1 - (2 - 2 * t) ** 3 / 2;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
// every toy is a different real button
const VOICE = { walk: 'ps5-snappy', build: 'kvm-switch', names: 'hi75-space', rooms: 'camera-latch', floors: 'lock-open', day: 'raddy-medium' };
const TOYS = [['walk', 'Walk', 'Walk through the house'], ['build', 'Build', 'Watch the house get built'], ['names', 'Names', 'Show room names'], ['rooms', 'Rooms', 'Go to a room'], ['floors', 'Floors', 'Pull the floors apart'], ['day', 'Day', 'Move the sun']];
const STAGES = [['Empty land', 'Red soil and the trees around it.'], ['Marking and digging', 'String lines go up and the pits are dug.'], ['Footings', 'Concrete feet, then the raised base.'], ['Ground floor', 'Columns and a slab with a gap for the courtyard.'], ['First floor', 'The frame repeats, one floor up.'], ['Second floor and roof', 'The last slab closes the frame.'], ['Brick walls', 'Walls fill the frame and the arch takes shape.'], ['Plaster', 'Grey plaster, with scaffolding all round.'], ['Stone and windows', 'Pebbles on the centre bay and the first windows.'], ['Colour and tiles', 'White, terracotta and red roof tiles.'], ['Railings and screens', 'Doors, dark fins and cut metal screens.'], ['Garden and gates', 'Paving, plants, furniture and cars.'], ['Home', 'Lamps on, kolam at the door.']];
const clock = h => { const m = Math.round(h * 12) * 5, H = Math.floor(m / 60); return `${(H + 11) % 12 + 1}:${String(m % 60).padStart(2, '0')} ${H < 12 ? 'am' : 'pm'}`; };
const word = h => h < 6 ? 'First light' : h < 7.2 ? 'Sunrise' : h < 11 ? 'Morning' : h < 15 ? 'Midday' : h < 17 ? 'Afternoon' : h < 18.2 ? 'Golden hour' : h < 19.3 ? 'Dusk' : 'Night';
const ICON = { play: '<svg viewBox="0 0 16 16"><path d="M4 2.600v10.800a.8.8 0 001.200.7l9-5.400a.8.8 0 000-1.400l-9-5.400a.8.8 0 00-1.200.7z"/></svg>', pause: '<svg viewBox="0 0 16 16"><rect x="3" y="2" width="3.600" height="12" rx="1.200"/><rect x="9.400" y="2" width="3.600" height="12" rx="1.200"/></svg>', back: '<svg viewBox="0 0 24 24"><path d="M14.500 5.500L8 12l6.500 6.500"/></svg>', next: '<svg viewBox="0 0 24 24"><path d="M9.500 5.500L16 12l-6.500 6.500"/></svg>' };
const FLOORS = [['Whole', 'The whole house', 'Drag to turn it.'], ['Apart', 'Every floor', 'Lifted off the one below.'], ['Ground', 'Ground floor', 'Pooja, courtyard, kitchen and a bedroom.'], ['First', 'First floor', 'Laid out like the second floor.'], ['Second', 'Second floor', 'Study, balcony and bedrooms.'], ['Terrace', 'Terrace', 'Clay tiles and the glass roof.']];

let view, S, st, mode = '', names = false, playing = false, hour = 9, floor = 0, t = 0, anim = [], look = { yaw: 0, pitch: 0 }, walking = false, hop = null;
/* ---------- camera: a long lens round the model, a wide one on foot ---------- */
const HOME = { x: -.6, y: 4.6, z: -7.5, az: 30, el: 11, d: 68 }, orb = { ...HOME }, aim = { ...HOME }, vel = { az: 0, el: 0 };
const eye = new THREE.Vector3(), to = new THREE.Vector3(), q0 = new THREE.Quaternion(), m4 = new THREE.Matrix4(), UP = new THREE.Vector3(0, 1, 0); let fov = 24, blend = 0, free = [0, 0, 1, 1];
const fit = () => { const w = free[2] - free[0], h = free[3] - free[1]; return Math.max(1, 1.42 / (w / h)) * innerHeight / h; };
function placeOrbit(p, q) { const a = orb.az * Math.PI / 180, e = orb.el * Math.PI / 180, d = orb.d * fit(); to.set(orb.x, orb.y, orb.z); p.set(orb.x + Math.sin(a) * Math.cos(e) * d, orb.y + Math.sin(e) * d, orb.z + Math.cos(a) * Math.cos(e) * d); m4.lookAt(p, to, UP); q.setFromRotationMatrix(m4); }
function placeWalk(p, q) { const w = pose(t); p.set(w.x, w.y, w.z); const y = w.yaw + look.yaw, e = clamp(w.pitch + look.pitch, -1.2, 1.2); to.set(w.x + Math.sin(y) * Math.cos(e), w.y + Math.sin(e), w.z + Math.cos(y) * Math.cos(e)); m4.lookAt(p, to, UP); q.setFromRotationMatrix(m4); return w; }
const pA = new THREE.Vector3(), qA = new THREE.Quaternion(), pB = new THREE.Vector3(), qB = new THREE.Quaternion();
function camera() {
  const c = view.cam, W = innerWidth, H = innerHeight, b = ease(blend), shift = ((free[1] + free[3]) / 2 - H / 2) * (1 - b * .55);
  placeOrbit(pA, qA); if (b > 0) placeWalk(pB, qB); c.position.lerpVectors(pA, b > 0 ? pB : pA, b); c.quaternion.slerpQuaternions(qA, b > 0 ? qB : qA, b); fov = lerp(24, W < H ? 78 : 58, b); c.fov = fov; c.near = lerp(4, .08, b); c.setViewOffset(W, H, 0, -shift, W, H); view.touch();
}
const tween = (o, goal, ms, fn, done) => { if (calm) ms = 1; anim = anim.filter(a => a.o !== o || !Object.keys(goal).some(k => k in a.goal)); const from = {}; for (const k in goal) from[k] = o[k]; anim.push({ o, goal, from, t: 0, ms, fn, done }); };
const go = (goal, ms = 1100) => { vel.az = vel.el = 0; goal.az = orb.az + wrap(((goal.az ?? orb.az) - orb.az) * Math.PI / 180) * 180 / Math.PI; tween(orb, goal, ms); };

/* ---------- words ---------- */
const say = (a, b) => { if ($('big').textContent !== a) $('big').textContent = a; if ($('sub').textContent !== b) $('sub').textContent = b; };
function words() {
  if (mode === 'walk') { const w = pose(t), s = STOPS[w.stop]; say(s.name, s.line); }
  else if (mode === 'day') say(clock(hour), word(hour)); else if (mode === 'build') { const i = Math.min(12, Math.floor(st.built + .001)); say(...STAGES[i]); }
  else if (mode === 'floors') say(FLOORS[floor][1], FLOORS[floor][2]); else say('Rooms', 'Pick one to stand in it.');
}
function light() { const w = walking || blend > .5 ? pose(t) : null; if (w) { st.hour = w.hour; st.inside = w.inside; st.wall = w.wall; st.doors = w.doors; } else { st.hour = hour; st.inside = 0; st.wall = 1; st.doors = [0, 0, 0]; } view.apply(); const b = view.bg, dark = b.r * .3 + b.g * .6 + b.b * .1 < .3; document.body.classList.toggle('dark', dark && !walking); document.body.classList.toggle('walk', walking); words(); }

/* ---------- the bar above the toys ---------- */
const btn = (cls, label, inner, fn) => { const b = document.createElement('button'); b.type = 'button'; b.className = cls; b.innerHTML = inner; if (label) b.setAttribute('aria-label', label); b.onclick = fn; return b; };
let slider, playB, out;
const slide = (label, min, max, step, on, teeth) => { const d = document.createElement('div'); d.className = 'sl'; const i = document.createElement('input'); Object.assign(i, { type: 'range', min, max, step }); i.setAttribute('aria-label', label); d.append(i); i.oninput = () => { stop(); on(+i.value); }; ratchet(i, teeth); slider = i; return d; };
const show = (v, text) => { if (!slider) return; if (document.activeElement !== slider || playing) slider.value = v; slider.parentNode.style.setProperty('--p', (v - slider.min) / (slider.max - slider.min)); if (text) { slider.setAttribute('aria-valuetext', text); if (out) out.textContent = text; } };
const icon = () => { if (playB) { playB.innerHTML = (playing ? ICON.pause : ICON.play) + (playing ? 'Pause' : 'Play'); } };
function stop() { if (hop) { anim = anim.filter(a => a.o !== hop); hop = null; } if (playing) { playing = false; icon(); } }
const play = () => { if (!playing) stop(); playing = !playing; if (playing) { if (mode === 'walk' && t >= LENGTH - .2) seek(0); if (mode === 'day' && hour >= 21) hour = 5.4; if (mode === 'build' && st.built >= 12) st.built = 0; look0(); } icon(); };
const look0 = () => tween(look, { yaw: 0, pitch: 0 }, 700);
const tabs = (list, at, fn) => { const d = document.createElement('div'); d.className = 'tabs'; const p = document.createElement('i'); d.append(p); const set = k => [...d.querySelectorAll('button')].forEach((b, i) => { b.setAttribute('aria-pressed', i === k); if (i === k) { p.style.transform = `translateX(${b.offsetLeft}px)`; p.style.width = b.offsetWidth + 'px'; b.scrollIntoView({ block: 'nearest', inline: 'center' }); } }); list.forEach((n, i) => d.append(btn('', '', n, () => { set(i); fn(i); }))); d.set = () => set(at()); requestAnimationFrame(d.set); document.fonts?.ready.then(d.set); return d; };
function bar() {
  const B = $('bar'); B.replaceChildren(); slider = playB = out = null; const P = () => playB = btn('go w', '', '', play), O = () => out = document.createElement('output');
  if (mode === 'walk') B.append(P(), btn('step', 'Previous room', ICON.back, () => hopTo(pose(t).stop - 1)), slide('Place on the walk', 0, LENGTH, .1, seek, 60), btn('step', 'Next room', ICON.next, () => hopTo(pose(t).stop + 1)));
  else if (mode === 'day') B.append(P(), slide('Time of day', 5.2, 21, .05, h => { hour = h; light(); sync(); }, 32), O());
  else if (mode === 'build') B.append(P(), slide('Building stage', 0, 12, .02, b => { st.built = b; light(); sync(); }, 12), O());
  else if (mode === 'floors') B.append(tabs(FLOORS.map(f => f[0]), () => floor, setFloor));
  else if (mode === 'rooms') { const s = document.createElement('span'); s.className = 'hint'; s.textContent = '18 places, inside and out'; B.append(s); }
  icon(); sync();
}
function sync() { if (mode === 'walk') show(t, STOPS[pose(t).stop].name); else if (mode === 'day') show(hour, clock(hour)); else if (mode === 'build') show(st.built, `${Math.min(12, Math.floor(st.built + .001)) + 1} of 13`); }

/* ---------- what each toy does ---------- */
function seek(v) { t = clamp(v, 0, LENGTH); light(); sync(); camera(); }
const veil = async f => { const v = $('veil'); v.style.background = '#' + view.bg.getHexString(); v.classList.add('on'); await new Promise(r => setTimeout(r, calm ? 20 : 290)); f(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); v.classList.remove('on'); };
// next door: walk there quickly. Further away: a short fade
function hopTo(i, far) { i = clamp(i, 0, STOPS.length - 1); const goal = AT[i] + .02; stop(); look0(); if (!far && Math.abs(goal - t) < 14) { const o = { t }; tween(o, { t: goal }, Math.min(2600, 700 + Math.abs(goal - t) * 170), () => seek(o.t)); hop = o; } else veil(() => seek(goal)); }
const foot = on => { if (on === walking) return; const deep = !on && STOPS[pose(t).stop].f !== null; if (deep) { walking = false; veil(() => { blend = 0; light(); camera(); }); return; } walking = on; const o = { b: blend }; tween(o, { b: on ? 1 : 0 }, 1500, () => { blend = o.b; light(); camera(); }); };
const LIFTS = [[0, 0, 0, 0], [0, 5.2, 10.4, 15.6], [0, 80, 80, 80], [0, 0, 80, 80], [0, 0, 0, 80], [0, 0, 0, 0]], LOOK = [HOME, { x: -1, y: 13.5, z: -9.5, az: 34, el: 22, d: 106 }, { x: -.8, y: 1, z: -9.5, az: 14, el: 56, d: 88 }, { x: -.8, y: 4.5, z: -9.5, az: 14, el: 56, d: 88 }, { x: -.8, y: 8, z: -9.5, az: 14, el: 56, d: 88 }, { x: -.8, y: 11, z: -11, az: 24, el: 42, d: 78 }];
function setFloor(f, move = true) { floor = f; tween(st.lift, { ...LIFTS[f] }, 1300, () => { st.apart = clamp(st.lift[f > 1 && f < 5 ? f - 1 : 3] / 12); view.apply(); }); if (f === 0 || f === 5) tween(st, { apart: 0 }, 900, () => view.apply()); if (move) go({ ...LOOK[f] }); if (names) label(); words(); }
function setMode(m) {
  if (m === 'names') { names = !names; if (names && mode !== 'floors') { setMode('floors'); return; } press(); label(); return; }
  if (m === mode && m !== 'rooms') { if (m !== 'floors') play(); return; }
  const was = mode; if (m === 'rooms' && was === 'rooms') { $('rooms').hidden = !$('rooms').hidden; return; } stop(); mode = m; anim = anim.filter(a => a.o !== hop); $('rooms').hidden = m !== 'rooms';
  if (m !== 'floors') { names = false; if (floor) setFloor(0, m !== 'walk'); } if (m !== 'build' && st.built < 12) tween(st, { built: 12 }, 900, light);
  if (m === 'walk') { look.yaw = look.pitch = 0; if (was !== 'rooms' || !walking) t = 0; foot(true); } else if (m !== 'rooms') foot(false);
  if (m === 'floors') { if (!names && floor === 0 || floor === 0) setFloor(names ? 4 : 1); if (hour > 17.5 || hour < 7) { hour = 10; } } if ((m === 'day' || m === 'build') && was) go({ ...HOME, az: m === 'build' ? 36 : 30, el: m === 'build' ? 17 : 11 }, 1300);
  if (m === 'build') { st.built = 0; } bar(); light(); press(); label(); document.title = document.title; if (was || m === 'day') setTimeout(() => { if (mode === m && (m === 'walk' || m === 'build' || m === 'day' && was) && !playing && !calm) play(); }, m === 'walk' ? 1600 : 700);
}
const press = () => document.querySelectorAll('.toy').forEach(b => { const m = b.dataset.m; b.setAttribute('aria-pressed', m === 'names' ? names : m === mode); });
$('roomList').innerHTML = [['Outside', s => s.f === null], ['Ground floor', s => s.f === 0], ['First floor', s => s.f === 1], ['Second floor and up', s => s.f > 1]].map(([n, ok]) => `<div><h2>${n}</h2>` + STOPS.map((s, i) => ok(s) ? `<button type="button" data-i="${i}">${s.name}</button>` : '').join('') + '</div>').join('');
$('roomList').onclick = e => { const i = e.target.dataset?.i; if (i == null) return; $('rooms').hidden = true; $('roomList').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b === e.target)); veil(() => { look.yaw = look.pitch = 0; anim = anim.filter(a => !('b' in a.goal)); walking = true; blend = 1; mode = 'walk'; bar(); press(); seek(AT[+i] + .02); }); };

/* ---------- room names ---------- */
let tags = [];
function label() { const f = names && mode === 'floors' ? floor : 0, list = f === 1 ? [0, 1, 2].flatMap(i => ROOMS[i].slice(0, 5).map(r => [r, i])) : f > 1 && f < 5 ? ROOMS[f - 2].map(r => [r, f - 2]) : f === 5 ? ROOMS[3].map(r => [r, 3]) : []; $('names').innerHTML = list.map(([r]) => `<div>${r[0]}</div>`).join(''); tags = [...$('names').children].map((el, i) => ({ el, r: list[i][0], f: list[i][1], w: el.offsetWidth, h: 26 })); view?.touch(); }
const LV = [.457, 4.115, 7.772, 11.43], v3 = new THREE.Vector3();
function nameTags() { const put = []; for (const g of tags) { v3.set(g.r[1], LV[g.f] + 1.1 + st.lift[g.f], g.r[2]).project(view.cam); const x = (v3.x + 1) / 2 * innerWidth, y = (1 - v3.y) / 2 * innerHeight, clash = put.some(p => Math.abs(p[0] - x) < (p[2] + g.w) / 2 + 4 && Math.abs(p[1] - y) < 30), on = !clash && y > 70 && y < free[3] && x > g.w / 2 && x < innerWidth - g.w / 2; g.el.style.opacity = on ? 1 : 0; if (on) put.push([x, y, g.w]); g.el.style.transform = `translate(${(x - g.w / 2).toFixed(1)}px,${(y - 13).toFixed(1)}px)`; } }

/* ---------- hands on the model ---------- */
const C = $('gl'), pts = new Map(); let pinch = 0;
C.onpointerdown = e => { C.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); vel.az = vel.el = 0; anim = anim.filter(a => a.o !== orb && a.o !== look); $('rooms').hidden = true; if (mode === 'rooms') { } };
C.onpointermove = e => {
  const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY;
  if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoom(pinch / d); pinch = d; return; }
  if (walking) { const k = fov * Math.PI / 180 / innerHeight; look.yaw += dx * k * 1.15; look.pitch = clamp(look.pitch + dy * k * 1.15, -.9, .9); } else { vel.az = -dx * .28; vel.el = dy * .2; orb.az += vel.az; orb.el = clamp(orb.el + vel.el, 3, 86); }
  camera();
};
C.onpointerup = C.onpointercancel = e => { pts.delete(e.pointerId); pinch = 0; };
const zoom = k => { if (walking) { seek(t + (k - 1) * -8); return; } orb.d = clamp(orb.d * k, 18, 150); camera(); };
C.addEventListener('wheel', e => { e.preventDefault(); anim = anim.filter(a => a.o !== orb); if (walking) { stop(); seek(t - clamp(e.deltaY, -60, 60) * .012); } else zoom(Math.exp(clamp(e.deltaY, -60, 60) * .0022)); }, { passive: false });
addEventListener('keydown', e => { if (e.target.tagName === 'INPUT') return; const k = e.key; if (k === 'Escape') $('rooms').hidden = true; if (e.target !== C && e.target !== document.body) return; if (k === ' ' && slider) { e.preventDefault(); play(); } const a = { ArrowLeft: -1, ArrowRight: 1 }[k]; if (a) { if (mode === 'walk') hopTo(pose(t).stop + a); else { orb.az += a * 6; camera(); } } });

/* ---------- toys ---------- */
const boxes = [], T = $('toys'); let R = [];
TOYS.forEach(([m, name, label], i) => { const b = btn('toy', label, `<span>${name}</span>`, e => { setMode(m); if (e.detail === 0) { R[i]?.play(); } }); b.dataset.m = m; b.setAttribute('aria-pressed', false);
  b.onpointerenter = e => { if (R[i] && e.pointerType !== 'touch') R[i].hover = true; }; b.onpointermove = e => { const q = T.getBoundingClientRect(); S?.aim(i, e.clientX - q.left, e.clientY - q.top); }; const off = () => { const r = R[i]; if (r?.held) { r.release(); } };
  b.onpointerleave = () => { if (R[i]) R[i].hover = false; off(); }; b.onpointerdown = e => { if (e.button === 0) { R[i]?.press(); navigator.vibrate?.(8); } }; b.onpointerup = b.onpointercancel = off; T.append(b); });
const voice = b => VOICE[b.dataset.m] || (b.classList.contains('go') ? playing ? 'guitar-toggle-off' : 'guitar-toggle-on' : b.id === 'sound' ? sound.on ? 'tonal-off' : 'tonal-on' : b.closest('.tabs') ? b.textContent === 'Whole' ? 'lock-closed' : 'lock-open' : 'uhk-soft');
// the release is tied to its own press, wherever the finger lifts
addEventListener('pointerdown', e => { const b = e.target.closest?.('button'); if (!b || e.button) return; const v = voice(b); down(v); const off = () => { removeEventListener('pointerup', off, true); removeEventListener('pointercancel', off, true); up(v); }; addEventListener('pointerup', off, true); addEventListener('pointercancel', off, true); }, true);
addEventListener('click', e => { const b = e.target.closest?.('button'); if (b && e.detail === 0) tap(voice(b)); }, true);
$('sound').onclick = () => { sound.on = !sound.on; $('sound').setAttribute('aria-pressed', sound.on); if (sound.on) tap('tonal-on'); }; $('sound').setAttribute('aria-pressed', sound.on);

/* ---------- size and frames ---------- */
function size() { const d = $('dock').getBoundingClientRect(), narrow = innerWidth < 641; free = [0, narrow ? 120 : 40, innerWidth, d.top + 6]; view.size(innerWidth, innerHeight); const c = $('toyGl'); S?.resize(c.offsetWidth, c.offsetHeight); $('bar').querySelector('.tabs')?.set(); camera(); }
let last = 0; const ms = [];
function frame(now) {
  requestAnimationFrame(frame); const raw = now - last, dt = Math.min(.25, raw / 1000); last = now; let moved = false;
  for (const a of [...anim]) { a.t += dt * 1000; const k = clamp(a.t / a.ms), e = ease(k); for (const q in a.goal) a.o[q] = lerp(a.from[q], a.goal[q], e); a.fn?.(); moved = true; if (k >= 1) { anim = anim.filter(x => x !== a); a.done?.(); } }
  if (playing) { if (mode === 'walk') { t += dt; if (t >= LENGTH) { t = LENGTH; stop(); } } else if (mode === 'day') { hour += dt * .95; if (hour >= 21) { hour = 21; stop(); } } else if (mode === 'build') { st.built = Math.min(12, st.built + dt * .62); orb.az += dt * 2.2; if (st.built >= 12) stop(); } light(); sync(); moved = true; }
  if (!pts.size && !walking && (Math.abs(vel.az) > .01 || Math.abs(vel.el) > .01)) { const k = Math.exp(-dt * 4.2); orb.az += vel.az; orb.el = clamp(orb.el + vel.el, 3, 86); vel.az *= k; vel.el *= k; moved = true; }
  if ((moved || pts.size) && S && !R.some(r => r.held || r.hover)) S.hold = .12; if (moved) camera(); if (view.render() && tags.length) nameTags(); else if (tags.length && moved) nameTags(); if (moved) { ms.push(raw); if (ms.length > 120) ms.shift(); }
}
(async () => {
  try { view = await createView(C, p => { $('prog').firstElementChild.style.transform = `scaleX(${p})`; }); } catch (e) { console.error(e); window.__fail = e; $('load').remove(); $('fail').hidden = false; $('dock').hidden = true; return; }
  st = view.st; mode = 'day'; bar(); press(); size(); light(); addEventListener('resize', size); document.fonts?.ready.then(size); view.render(); requestAnimationFrame(n => { last = n; frame(n); }); $('load').classList.add('off'); setTimeout(() => $('load').remove(), 700);
  if (!calm) { orb.az = 52; orb.d = 92; go({ ...HOME }, 2400); }
  Stage.create($('toyGl'), new AbortController().signal, calm).then(s => { S = s; s.calm = calm; R = s.rigs; size(); s.start(); T.classList.add('live'); }).catch(e => { console.error(e); T.classList.add('flat'); });
  load();
  window.__home = { sound, sync, view, orb, st, ms, setMode, setFloor, seek, hopTo, play, light, camera, get t() { return t; }, get mode() { return mode; }, set hour(h) { hour = h; light(); sync(); } };
})();
