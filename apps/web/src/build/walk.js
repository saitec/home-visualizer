// The tour as one long timeline: stand at a stop, walk to the next. Every moment is worked out once, so it can be played, scrubbed or scrolled either way.
import { STOPS, PATHS } from './tour.js';
const HZ = 20, STAND = 5, ease = u => u * u * (3 - 2 * u), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), mix = (a, b, k) => a + (b - a) * k, step = (a, b, x) => ease(Math.min(1, Math.max(0, (x - a) / (b - a))));
const LEG = PATHS.map(f => { const p = []; for (let i = 0; i < f.length; i += 3) p.push(f.slice(i, i + 3)); const d = [0]; for (let i = 1; i < p.length; i++) d.push(d[i - 1] + Math.hypot(...p[i].map((v, k) => v - p[i - 1][k]))); return { p, d, len: d.at(-1) }; });
const along = (L, s) => { s = Math.max(0, Math.min(L.len, s)); let i = 1; while (i < L.d.length - 1 && L.d[i] < s) i++; const k = (s - L.d[i - 1]) / (L.d[i] - L.d[i - 1] || 1); return L.p[i].map((v, n) => mix(L.p[i - 1][n], v, k)); };
const aim = (a, b) => [Math.atan2(b[0] - a[0], b[2] - a[2]), Math.atan2(b[1] - a[1], Math.hypot(b[0] - a[0], b[2] - a[2]))];
export const AT = []; const raw = []; let t = 0;
STOPS.forEach((s, i) => {
  AT.push(t); const look = aim(s.at, s.look); for (let n = 0; n < STAND * HZ; n++) raw.push([...s.at, ...look, i, 0]); t += STAND; const L = LEG[i]; if (!L) return;
  const N = Math.round(Math.min(11, Math.max(3.6, L.len / 1.9)) * HZ), next = STOPS[i + 1], to = aim(next.at, next.look); let yaw = look[0];
  for (let n = 0; n < N; n++) { const u = (n + 1) / N, s = ease(u) * L.len, p = along(L, s), q = along(L, s + 1.7), flat = Math.hypot(q[0] - p[0], q[2] - p[2]); if (flat > .5) yaw = Math.atan2(q[0] - p[0], q[2] - p[2]);
    const outside = STOPS[i].f === null && next.f === null || next.f === null, a = outside ? aim(p, STOPS[i].look.map((v, k) => mix(v, next.look[k], ease(u)))) : null, out = 1 - step(0, .22, u), into = step(.74, 1, u); let y = outside ? a[0] : yaw + wrap(look[0] - yaw) * out; if (!outside) y += wrap(to[0] - y) * into; const e = outside ? a[1] : mix(mix(-.05, look[1], out), to[1], into);
    raw.push([...p, y, e, i, u]); }
  t += N / HZ; });
for (let i = 1; i < raw.length; i++) raw[i][3] = raw[i - 1][3] + wrap(raw[i][3] - raw[i - 1][3]);   // no jumps through a full turn
for (const [k, w] of [[3, 11], [4, 9]]) for (let pass = 0; pass < 2; pass++) { const v = raw.map(r => r[k]); let sum = 0; const pre = [0]; for (const x of v) pre.push(sum += x); raw.forEach((r, i) => { const a = Math.max(0, i - w), b = Math.min(v.length, i + w + 1), m = Math.min(i - a, b - i - 1); r[k] = (pre[i + m + 1] - pre[i - m]) / (2 * m + 1); }); }
export const LENGTH = raw.length / HZ - .1; export { STOPS };
export function pose(t) {
  const x = Math.max(0, Math.min(raw.length - 1.001, t * HZ)), i = x | 0, k = x - i, a = raw[i], b = raw[Math.min(raw.length - 1, i + 1)], v = a.slice(0, 5).map((q, n) => mix(q, b[n], k)), at = a[5], u = a[6], A = STOPS[at], B = STOPS[at + 1] || A, near = (x, y, z) => step(3.5, 2.3, Math.hypot(v[0] - x, v[1] - y, v[2] - z)), room = s => s.f === null || s.f === 3 ? 0 : s.name === 'Balcony' ? .25 : 1;
  const front = near(-.72, 1.9, .16);
  return { x: v[0], y: v[1], z: v[2], yaw: v[3], pitch: v[4], stop: u > .62 ? at + 1 : at, still: u === 0, hour: mix(A.h, B.h, step(.05, .95, u)), inside: at === 2 ? step(1.2, -1.2, v[2]) : mix(room(A), room(B), step(.35, .75, u)), wall: at === 0 ? 1 - step(.1, .7, u) : at === 1 ? 0 : at === 2 ? step(.72, 1, u) : 1, doors: [front, front, near(-.72, 9.35, -1.46)] };
}
