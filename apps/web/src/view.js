// The model. All of its light was worked out beforehand and saved as pictures, so a frame here is one lookup per pixel:
// three suns, the sky, the evening lamps, the room light and the opened-up floors are kept apart and mixed by the hour.
import * as THREE from 'three';
import { PARTS, DOORS, DATA } from './house-data.js';

const HOMES = ['site', 'front', 'f0', 'f1', 'f2', 'f3'], CH = ['sky', 'sunA', 'sunB', 'sunC', 'lamp', 'fill', 'open'];
const col = h => new THREE.Color(h), lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };

const COMMON = /* glsl */`
uniform vec3 uL[7]; uniform sampler2D uA, uB; uniform float uEx;
float un(float v, float s) { return pow(v, 2.2) * s; }
vec3 light(vec4 a, vec3 b) { return uL[0] * un(a.x, 1.3) + uL[1] * un(a.y, 1.4) + uL[2] * un(a.z, 1.4) + uL[3] * un(a.w, 1.4) + uL[4] * un(b.x, 5.) + uL[5] * un(b.y, 2.5) + uL[6] * un(b.z, 1.7); }
// keeps colours true and rolls off only the very brightest part
vec3 tone(vec3 c) { float x = min(c.r, min(c.g, c.b)), o = .3 * (x < .08 ? x - 6.25 * x * x : .04); c -= o; float p = max(c.r, max(c.g, c.b)); if (p < .74) return c; float d = .26, n = 1. - d * d / (p + d - .74); c *= n / p; float g = 1. - 1. / (.15 * (p - n) + 1.); return mix(c, vec3(n), g); }
vec3 srgb(vec3 c) { return mix(c * 12.92, 1.055 * pow(max(c, 0.), vec3(1. / 2.4)) - .055, step(.0031308, c)); }
float noise(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))) - .5; }`;

const VS = /* glsl */`
in vec4 aP, aN, aC, aA, aB, aT; in vec2 aU;
uniform float uLift, uBuilt; uniform vec3 uHinge; // x, z, angle
out vec3 vP, vC; out vec4 vN, vA, vB; centroid out vec2 vU; flat out ivec2 vK;
void main() {
  vec3 p = aP.xyz * 32.767, n = aN.xyz; // stored in millimetres
  float t0 = aT.x * 12.75, t1 = aT.y * 12.75, k = clamp((uBuilt - t0) / .55, 0., 1.), gone = t1 > 12.6 ? 0. : clamp((uBuilt - t1 + .3) / .3, 0., 1.);
  float e = 1. - pow(1. - k, 3.); if (t0 <= 0.) k = e = 1.;
  if (uHinge.z != 0.) { float c = cos(uHinge.z), s = sin(uHinge.z); vec2 d = p.xz - uHinge.xy; p.xz = uHinge.xy + vec2(c * d.x + s * d.y, c * d.y - s * d.x); n.xz = vec2(c * n.x + s * n.z, c * n.z - s * n.x); }
  vP = p; vN = vec4(n, aN.w); vC = aC.rgb; vA = aA; vB = aB; vU = vec2(aU.x, 1. - aU.y); vK = ivec2(int(aC.a * 255. + .5), int(aT.w * 255. + .5));
  p.y += uLift + (1. - e) * (.6 + aT.z * 2.55) * 1.6 + gone * 1.2;
  gl_Position = k <= 0. || gone >= 1. ? vec4(0., 0., -9., 1.) : projectionMatrix * viewMatrix * vec4(p, 1.);
  vP.y += uLift;
}`;

const ENV = /* glsl */`
uniform vec3 uSkyHi, uSkyLo;
// a photo studio to reflect: a pale room with two long soft lights
vec3 studio(vec3 r) { vec3 c = mix(uSkyLo, uSkyHi, smoothstep(-.1, .7, r.y)); float a = atan(r.x, r.z); c += uSkyHi * 1.6 * smoothstep(.62, .7, r.y) * smoothstep(.96, .9, r.y); c += uSkyHi * .9 * smoothstep(.10, .16, r.y) * smoothstep(.42, .36, r.y) * smoothstep(.55, .45, abs(abs(a) - 1.0)); return c * (r.y < -.1 ? .55 : 1.); }`;

const FS = /* glsl */`
in vec3 vP, vC; in vec4 vN, vA, vB; centroid in vec2 vU; flat in ivec2 vK; out vec4 o;
uniform float uBuilt, uOn, uRaw; uniform vec3 uEye, uWarm; uniform sampler2D uCut;
${COMMON}${ENV}
void main() {
  vec3 n = normalize(vN.xyz), v = normalize(uEye - vP), alb = pow(vC, vec3(2.2)); if (dot(n, v) < 0.) n = -n; float cover = 1.;
  #ifdef CUT
    float m = texture(uCut, vec2(vU.x, 1. - vU.y)).r; cover = clamp((m - .45) / max(fwidth(m), .001) + .5, 0., 1.); if (cover < .02) discard;
  #endif
  // while it is being built: brick, then plaster, then paint coming down the wall
  if (vK.y == 1 && uBuilt < 9.2) { float lay = 6. + (14. - vP.y) / 15. * .95, pnt = 8. + (14. - vP.y) / 15. * .95; vec3 brick = vec3(.62, .27, .16) * (.94 + .12 * step(.12, fract(vP.y * 9.))), grey = vec3(.56, .555, .54); alb = mix(alb, mix(brick, grey, smoothstep(lay - .02, lay + .02, uBuilt)), 1. - smoothstep(pnt - .02, pnt + .02, uBuilt)); }
  if (vK.y == 2) alb = mix(vec3(.56, .555, .54), alb, smoothstep(6.6, 7.6, uBuilt));
  vec4 a = vB.w > .5 ? vA : texture(uA, vU); vec3 b = vB.w > .5 ? vB.xyz : texture(uB, vU).xyz;
  float glow = un(b.y, 2.5); b.y = pow(clamp(glow * (.86 + .15 * n.y + .07 * n.x - .05 * n.z) / 2.5, 0., 1.), 1. / 2.2);
  vec3 L = light(a, b);
  if (uRaw > 0.) { vec3 s = normalize(vec3(.3, 1., .75)); L = max(L, uRaw * ((uL[0] + uL[6]) * (.62 + .3 * n.y) + (uL[1] + uL[2] + uL[3]) * max(dot(n, s), 0.) * .75) * (.55 + .45 * smoothstep(0., .7, glow))); }
  vec3 c = alb * L; float f = pow(1. - clamp(dot(n, v), 0., 1.), 5.), open = clamp(dot(L, vec3(.33)) * 1.3, .05, 1.);
  c += studio(reflect(-v, n)) * (vN.w * (.05 + .75 * f) + .03 * f) * open;
  if (vK.x == 1) c += uWarm * uOn * 2.2; else if (vK.x == 2) c += alb * uWarm * uOn * .5; else if (vK.x == 3) c += vec3(.25) + uWarm * uOn * .6; else if (vK.x == 4) c += vec3(.35, .0, .0) * (.3 + uOn);
  o = vec4(srgb(tone(c * uEx)) + noise(gl_FragCoord.xy) / 255., cover);
}`;

const GLASS = /* glsl */`
in vec3 vP, vC; in vec4 vN, vA, vB; centroid in vec2 vU; flat in ivec2 vK; out vec4 o; uniform vec3 uEye; uniform float uGlass;
${COMMON}${ENV}
void main() { vec3 n = normalize(vN.xyz), v = normalize(uEye - vP); if (dot(n, v) < 0.) n = -n; float f = pow(1. - clamp(dot(n, v), 0., 1.), 5.); vec3 c = srgb(tone(studio(reflect(-v, n)) * uEx)); o = vec4(c, mix(.05, uGlass, .6) * .6 + .6 * f); }`;

const FLOOR = /* glsl */`
in vec3 vP; centroid in vec2 vU; out vec4 o; uniform vec3 uBg, uWarm; uniform float uOpen, uShade;
${COMMON}
// the page itself: only shadows and lamplight show on it, and both fade out to nothing
void main() { vec4 a = texture(uA, vU); vec3 b = texture(uB, vU).xyz, one = uL[0] + uL[1] * uOpen + uL[2] * .809 + uL[3] * .342 + uL[6] * 1.316; vec3 s = uL[0] * un(a.x, 1.3) + uL[1] * un(a.y, 1.4) + uL[2] * un(a.z, 1.4) + uL[3] * un(a.w, 1.4) + uL[6] * un(b.z, 1.7);
  float far = smoothstep(56., 24., length(vP.xz - vec2(-1.25, -7.6))), k = clamp(dot(s, vec3(.333)) / max(dot(one, vec3(.333)), .001), 0., 1.03); k = mix(1., k, far * uShade);
  o = vec4(srgb(uBg * k) + srgb(uL[4] * un(b.x, 5.) * .16 * far) * .5 + noise(gl_FragCoord.xy) / 255., 1.); }`;

/* ---------- the light for every hour ---------- */
//        hour  exposure  sky colour  weight  suns A B C  sun colour  lamps  rooms  page colour
const KEYS = [
  [5.2, 1.2, '#c3c6da', .2, 0, 0, 0, '#ffc9a6', .9, .3, '#2b2b36'],
  [6.3, 1.1, '#e6e3f0', .42, .42, 0, 0, '#ffc7a0', .3, .3, '#d6cfd8'],
  [7.4, 1.04, '#f1f3fb', .56, .62, 0, 0, '#ffe2c4', 0, .36, '#efecec'],
  [10, 1, '#f4f6fd', .56, .4, .27, 0, '#fff5e8', 0, .4, '#f5f5f7'],
  [12.5, 1, '#f5f7fd', .56, 0, .56, 0, '#fffaf2', 0, .4, '#f5f5f7'],
  [15.4, 1, '#f4f5fc', .58, 0, .34, .4, '#fff3e2', 0, .4, '#f5f5f6'],
  [17.4, 1.04, '#eceaf4', .46, 0, 0, .74, '#ffd3ab', .15, .38, '#f4ebe4'],
  [18.4, 1.1, '#d5d1e6', .34, 0, 0, .3, '#ffbf95', .65, .34, '#b3a6b4'],
  [19.2, 1.15, '#bfc2da', .24, 0, 0, 0, '#ffbf95', .95, .32, '#45434f'],
  [20.5, 1.2, '#b9bdd8', .17, 0, 0, 0, '#ffbf95', 1, .32, '#1f1f26'],
];
const WARM = col('#ffc489');
export function lightAt(h) {
  h = clamp(h, KEYS[0][0], KEYS.at(-1)[0]); let i = 0; while (i < KEYS.length - 2 && h > KEYS[i + 1][0]) i++; const a = KEYS[i], b = KEYS[i + 1], t = clamp((h - a[0]) / (b[0] - a[0])), n = j => lerp(a[j], b[j], t), c = j => col(a[j]).lerp(col(b[j]), t);
  return { ex: n(1), sky: c(2), skyW: n(3), sun: [n(4), n(5), n(6)], sunC: c(7), lamp: n(8), fill: n(9), bg: c(10) };
}

async function unpack() {
  const b = Uint8Array.from(atob(DATA), c => c.charCodeAt(0)); return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

export async function createView(canvas, step = () => { }) {
  const gl = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', stencil: false }); gl.outputColorSpace = THREE.LinearSRGBColorSpace; gl.autoClear = false;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 1, .1, 400); scene.matrixWorldAutoUpdate = true;
  const U = { uL: { value: CH.map(() => new THREE.Vector3()) }, uEx: { value: 1 }, uBuilt: { value: 12 }, uOn: { value: 0 }, uEye: { value: cam.position }, uWarm: { value: new THREE.Vector3(WARM.r, WARM.g, WARM.b) }, uSkyHi: { value: new THREE.Vector3() }, uSkyLo: { value: new THREE.Vector3() }, uBg: { value: new THREE.Vector3() }, uOpen: { value: .438 }, uShade: { value: 1 }, uGlass: { value: .3 }, uRaw: { value: 0 }, uCut: { value: null } };

  /* ---------- light pictures: seven greys per part, packed four to a texture on the graphics card ---------- */
  const loader = new THREE.TextureLoader(), grab = u => loader.loadAsync(u).then(t => { t.flipY = false; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; return t; });
  const flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(); quad.frustumCulled = false; qs.add(quad);
  const packer = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { t: { value: [] } }, depthTest: false, depthWrite: false, vertexShader: 'out vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'in vec2 v; out vec4 o; uniform sampler2D t[4]; void main(){ o = vec4(texture(t[0], v).r, texture(t[1], v).r, texture(t[2], v).r, texture(t[3], v).r); }' }); quad.material = packer;
  const aniso = Math.min(4, gl.capabilities.getMaxAnisotropy()); let n = 0; const total = 7 * CH.length + 3, tick = () => step(++n / total);
  const pack = list => { const s = list[0].image.width, rt = new THREE.WebGLRenderTarget(s, s, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: aniso, colorSpace: THREE.NoColorSpace }); packer.uniforms.t.value = [...list, ...Array(4 - list.length).fill(list[0])]; gl.setRenderTarget(rt); gl.render(qs, flat); gl.setRenderTarget(null); list.forEach(t => t.dispose()); return rt.texture; };
  const maps = {}, lit = async h => { const ts = await Promise.all(CH.map(c => grab(`light/${h}_${c}.webp`).then(t => (tick(), t)))); maps[h] = [pack(ts.slice(0, 4)), pack(ts.slice(4))]; };
  const [buf, cut] = await Promise.all([unpack().then(b => (tick(), b)), grab('jaali.webp').then(t => { t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.wrapS = t.wrapT = THREE.RepeatWrapping; tick(); return t; }), ...['ground', ...HOMES].map(lit)]); U.uCut.value = cut;

  /* ---------- meshes ---------- */
  const make = (h, kind, extra = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: kind === 'glass' ? GLASS : FS, side: THREE.DoubleSide, defines: kind === 'jaali' ? { CUT: 1 } : {}, alphaToCoverage: kind === 'jaali', transparent: kind === 'glass', depthWrite: kind !== 'glass', uniforms: { ...U, uA: { value: maps[h][0] }, uB: { value: maps[h][1] }, uLift: { value: 0 }, uHinge: { value: new THREE.Vector3() }, ...extra } });
  const meshes = [];
  for (const id in PARTS) {
    const [o, nv, ni] = PARTS[id], [h, g] = id.split('/'), G = new THREE.BufferGeometry(); let at = o; const take = (T, k, name, norm = true) => { G.setAttribute(name, new THREE.BufferAttribute(new T(buf, at, nv * k), k, norm)); at += nv * k * T.BYTES_PER_ELEMENT; };
    take(Int16Array, 4, 'aP'); take(Int8Array, 4, 'aN'); take(Uint8Array, 4, 'aC'); take(Uint16Array, 2, 'aU'); take(Uint8Array, 4, 'aA'); take(Uint8Array, 4, 'aB'); take(Uint8Array, 4, 'aT'); G.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, at, ni), 1)); G.setAttribute('position', G.attributes.aP);
    const m = new THREE.Mesh(G, make(h, g)); m.frustumCulled = false; m.userData = { h, g, door: DOORS.find(d => d.id === g) }; m.renderOrder = g === 'glass' ? 5 : 0; scene.add(m); meshes.push(m);
  }
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { ...U, uA: { value: maps.ground[0] }, uB: { value: maps.ground[1] } }, vertexShader: 'out vec3 vP; out vec2 vU; void main(){ vec2 q = position.xy * 120.; vP = vec3(q.x, -1.5, q.y - 7.); vU = vec2(position.x + .5, .5 - position.y); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }', fragmentShader: FLOOR })); ground.frustumCulled = false; ground.renderOrder = -1; scene.add(ground);

  const st = { hour: 9, built: 12, lift: [0, 0, 0, 0], inside: 0, wall: 1, doors: [0, 0, 0], apart: 0 }; let dirty = true;
  const api = {
    gl, cam, st, bg: col('#f5f5f7'), draws: 0, touch() { dirty = true; },
    apply() {
      const L = lightAt(st.hour), a = st.apart, night = L.lamp, raw = smooth(12, 10.6, st.built), set = (i, c, w) => U.uL.value[i].set(c.r * w, c.g * w, c.b * w), W = col('#ffffff');
      set(0, L.sky, L.skyW * 1.12 * (1 - a)); L.sun.forEach((w, i) => set(1 + i, L.sunC, w * 1.2 * (1 - a))); set(4, WARM, night * 1.7 * (1 - raw)); set(6, L.sky.clone().lerp(L.sunC, .35), a * lerp(1.12, L.skyW * 1.3, night));
      const room = W.clone().lerp(L.sunC, .18).lerp(WARM, night * .6); set(5, room, Math.max(lerp(.12, .035, night) * (1 - raw), st.inside * lerp(1.3, .8, night), a * lerp(.5, .55, night)));
      U.uEx.value = L.ex * lerp(1, 1.04, st.inside); U.uOn.value = Math.max(night * (1 - raw), st.inside * .35); U.uBuilt.value = st.built; U.uRaw.value = raw; api.bg.copy(L.bg); U.uBg.value.set(L.bg.r, L.bg.g, L.bg.b); U.uShade.value = lerp(.95, .65, a) * (1 - .4 * night) * smooth(1, 7, st.built);
      const hi = L.sky.clone().lerp(W, .5), s = lerp(.95, .16, night); U.uSkyHi.value.set(hi.r * s, hi.g * s, hi.b * s); U.uSkyLo.value.set(L.bg.r * s * .75, L.bg.g * s * .75, L.bg.b * s * .75); U.uGlass.value = lerp(.34, .1, Math.max(night, st.inside));
      for (const m of meshes) { const u = m.material.uniforms, { h, door } = m.userData, f = h[0] === 'f' && h !== 'front' ? +h[1] : -1; u.uLift.value = f >= 0 ? st.lift[f] : h === 'front' ? (st.wall - 1) * 3.4 : 0; m.visible = !(f >= 0 && st.lift[f] > 60) && !(h === 'front' && st.wall < .02); if (door) u.uHinge.value.set(door.x, door.z, st.doors[+door.id[2]] * 1.45 * door.dir || 0); }
      dirty = true;
    },
    size(w, h) { gl.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); gl.setSize(w, h, false); cam.aspect = w / h; dirty = true; },
    render() { if (!dirty) return false; dirty = false; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); const q = api.bg.getRGB({}, THREE.SRGBColorSpace); gl.setClearColor(new THREE.Color(q.r, q.g, q.b), 1); gl.clear(); gl.render(scene, cam); api.draws++; return true; },
  };
  api.apply(); return api;
}
