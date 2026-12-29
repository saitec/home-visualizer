// Draws the house. The soft light was worked out once, slowly, and saved. Only the sun, the shine and the glass are worked out live.
import * as THREE from 'three';
import { KTX2Loader } from './lib/KTX2Loader.js';

const V3 = THREE.Vector3, vec = (a, b, c) => new V3(a, b, c), rad = Math.PI / 180;
const SUN = vec(-Math.cos(43 * rad) * Math.cos(28 * rad), Math.sin(43 * rad), Math.cos(43 * rad) * Math.sin(28 * rad));
const SUNCOL = new THREE.Color(1, .91, .78).multiplyScalar(6.2 / Math.PI);

// ---------- one small shader for everything solid ----------
const COMMON = /* glsl */`
uniform float uMix, uExp, uRaw, uNight; uniform vec2 uLg;
vec3 dec(vec3 v){ return exp2(uLg.x + v * (uLg.y - uLg.x)); }
// AgX, the same film look the still pictures use
vec3 agx(vec3 c){
  c *= uExp * mix(1.3, 1.08, uNight); c *= mix(vec3(.92, 1., 1.19), vec3(.93, 1., 1.13), uNight);   // white walls should look white in the morning
  const mat3 a = mat3(.6274, .0691, .0164, .3293, .9195, .0880, .0433, .0113, .8956);
  const mat3 b = mat3(1.6605, -.1246, -.0182, -.5876, 1.1329, -.1006, -.0728, -.0083, 1.1187);
  const mat3 i = mat3(.856627153315983, .137318972929847, .11189821299995, .0951212405381588, .761241990602591, .0767994186031903, .0482516061458583, .101439036467562, .811302368396859);
  const mat3 o = mat3(1.1271005818144368, -.1413297634984383, -.14132976349843826, -.11060664309660323, 1.157823702216272, -.11060664309660294, -.016493938717834573, -.016493938717834257, 1.2519364065950405);
  c = i * (a * c); c = clamp((log2(max(c, 1e-10)) + 12.47393) / (4.026069 + 12.47393), 0., 1.);
  vec3 x2 = c * c, x4 = x2 * x2; c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + .4298 * x2 + .1191 * c - .00232;
  c = b * pow(max(o * c, 0.), vec3(2.2)); return clamp(c, 0., 1.);
}
vec4 show(vec3 c, float a){ if(uRaw > .5) return vec4(min(c, 40.), a); c = agx(c); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); c = clamp(.46 + (c - .46) * 1.1, 0., 1.);
  return vec4(c + (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255., a); }
`;
const ENV = /* glsl */`
uniform samplerCube uEnvA, uEnvB; uniform vec3 uLoA, uHiA, uAtA, uLoB, uHiB, uAtB; uniform float uEnvT, uEnvLum, uShine;
vec3 box(vec3 p, vec3 r, vec3 lo, vec3 hi, vec3 at){ if(any(lessThan(p, lo - .3)) || any(greaterThan(p, hi + .3))) return r; vec3 a = (hi - p) / r, b = (lo - p) / r, m = max(a, b); return p + r * max(min(m.x, min(m.y, m.z)), .05) - at; }
vec3 env(vec3 p, vec3 r, float rough){ float l = pow(rough, .7) * 6.5; vec3 c = textureLod(uEnvA, box(p, r, uLoA, uHiA, uAtA), l).rgb; if(uEnvT > 0.) c = mix(c, textureLod(uEnvB, box(p, r, uLoB, uHiB, uAtB), l).rgb, uEnvT); return c; }
`;
const VERT = /* glsl */`
in vec3 position; in vec4 normal; in vec2 uv;
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform mat4 uSunMat;
out vec3 vP, vN; out vec2 vUv; out vec4 vS;
#ifdef LMAP
in vec2 lm; out vec2 vL;
#else
in vec3 ld, le; out vec3 vD, vE;
#endif
#ifdef COL
in vec3 col; out vec3 vC;
#endif
void main(){ vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; mat3 m = mat3(modelMatrix); vN = m * (normal.xyz / vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2]))); vUv = uv;
#ifdef LMAP
 vL = lm;
#else
 vD = ld; vE = le;
#endif
#ifdef COL
 vC = col * col;
#endif
 vS = uSunMat * vec4(w.xyz + normalize(vN) * .025, 1.); gl_Position = projectionMatrix * viewMatrix * w; }`;
const FRAG = /* glsl */`
precision highp float; precision highp sampler2DShadow;
in vec3 vP, vN; in vec2 vUv; in vec4 vS; out vec4 outC;
#ifdef LMAP
in vec2 vL; uniform sampler2D uDay, uEve;
#else
in vec3 vD, vE;
#endif
#ifdef COL
in vec3 vC;
#endif
uniform vec3 cameraPosition, uCol, uSunDir, uSunCol; uniform float uRough, uMetal, uCloth, uCoat, uSunOn, uShTex; uniform sampler2D uMap, uNor, uAlpha; uniform sampler2DShadow uShadow;
${COMMON}${ENV}
float sunlit(){ vec3 s = vS.xyz * .5 + .5; if(any(lessThan(s.xy, vec2(0.))) || any(greaterThan(s.xy, vec2(1.)))) return 1.; float v = 0.; for(int y = -1; y <= 1; y++) for(int x = -1; x <= 1; x++) v += texture(uShadow, vec3(s.xy + vec2(x, y) * uShTex, s.z)); return v / 9.; }
void main(){
#ifdef CUT
  if(texture(uAlpha, vUv).r < .45) discard;
#endif
  vec3 V = normalize(cameraPosition - vP), Ng = normalize(vN); if(!gl_FrontFacing && dot(Ng, V) < 0.) Ng = -Ng; vec3 N = Ng; vec2 uv = vec2(vUv.x, 1. - vUv.y);
  vec3 base = uCol; float rough = uRough;
#ifdef MAP
  vec4 t = texture(uMap, uv); base = t.rgb; rough = t.a;
#endif
#ifdef COL
  base = vC;
#endif
#ifdef NMAP
  vec4 q = texture(uNor, uv); vec2 n2 = vec2(q.r, q.a) * 2. - 1.;
  vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 ux = dFdx(vUv), uy = dFdy(vUv); vec3 a = cross(dy, Ng), b = cross(Ng, dx), T = a * ux.x + b * uy.x, B = a * ux.y + b * uy.y; float im = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20));
  N = normalize(T * im * n2.x + B * im * n2.y + Ng * sqrt(max(1. - dot(n2, n2), .05)));
#endif
#ifdef LMAP
  vec3 L = mix(dec(texture(uDay, vL).rgb), dec(texture(uEve, vL).rgb), uMix);
#else
  vec3 L = mix(dec(vD), dec(vE), uMix);
#endif
  float lum = dot(L, vec3(.3, .55, .15));
  vec3 lean = normalize(vec3(-.45, .8, .35)); L *= clamp(1. + .55 * (dot(N, lean) - dot(Ng, lean)), .5, 1.6);   // bumps catch a little more or less of the soft light
  vec3 F0 = mix(vec3(.04), base, uMetal), diff = base * (1. - uMetal), H = normalize(V + uSunDir), R = reflect(-V, N); float nv = max(dot(N, V), .02), nl = dot(N, uSunDir), sh = 0.;
  if(uSunOn > .003 && dot(Ng, uSunDir) > 0.) sh = sunlit() * uSunOn;
  vec3 c = diff * (L + uSunCol * max(nl, 0.) * sh);
  if(uCloth > 0.) c += diff * vec3(.8, .68, .5) * uSunCol * uCloth * max(-nl, 0.) * uSunOn * .9;
  vec4 k = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a4 = min(k.x * k.x, exp2(-9.28 * nv)) * k.x + k.y; vec2 ab = vec2(-1.04, 1.04) * a4 + k.zw;
  float occ = mix(clamp(lum / uEnvLum * 1.6, .12, 1.15), 1., .0), keep = mix(1., occ, clamp(rough * 1.6, .25, 1.)) * uShine;
  c += (F0 * ab.x + ab.y) * env(vP, R, rough) * keep;
  if(sh > 0.){ float al = max(rough * rough, .03), nh = max(dot(N, H), 0.), d = nh * nh * (al * al - 1.) + 1.; c += min(F0 * al * al / (4. * d * d * max(.1, dot(H, V) * dot(H, V) * (rough + .5))), vec3(3.)) * uSunCol * max(nl, 0.) * sh; }
  if(uCoat > 0.){ float f = .04 + .96 * pow(1. - nv, 5.); c = mix(c, env(vP, reflect(-V, Ng), .06), f); }
  outC = show(c, 1.);
}`;
const THIN = /* glsl */`
precision highp float; in vec3 vP, vN; in vec2 vUv; in vec4 vS; in vec3 vD, vE; out vec4 outC; uniform vec3 cameraPosition, uCol; uniform float uKind;
${COMMON}${ENV}
void main(){ vec3 V = normalize(cameraPosition - vP), N = normalize(vN); if(dot(N, V) < 0.) N = -N;
  if(uKind > .5){ outC = show(mix(vec3(1., .96, .9) * .75, vec3(1., .74, .46) * 14., uMix), 1.); return; }
  float f = .04 + .96 * pow(1. - max(dot(N, V), 0.), 5.); f = min(f * 1.6, .85); vec3 c = env(vP, reflect(-V, N), .02); float a = clamp(f + .02, 0., 1.); outC = uRaw > .5 ? vec4(0.) : show(c, a); }`;
const FLATVERT = `in vec3 position; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; in vec2 uv; out vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.); }`;

const gunzip = async r => { if (!r.ok) throw new Error('missing file ' + r.url); return new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); };

export async function View(canvas, { phone = false, tell = () => { } } = {}) {
  const gl = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); gl.toneMapping = THREE.NoToneMapping; gl.outputColorSpace = THREE.LinearSRGBColorSpace; gl.info.autoReset = false; gl.shadowMap.enabled = false;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(55, 1, .05, 600); cam.rotation.order = 'YXZ';
  const J = await (await fetch('home/g/house.json')).json(), aniso = Math.min(8, gl.capabilities.getMaxAnisotropy());
  const ktx = new KTX2Loader().setTranscoderPath('./lib/basis/').detectSupport(gl); if (phone) ktx.setWorkerLimit(2);

  const px = (r, g, b, a = 255) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, a]), 1, 1); t.needsUpdate = true; return t; }, white = px(190, 185, 178, 150), flat = px(128, 128, 128, 128), dim = px(140, 138, 134);
  const cube = () => new THREE.WebGLCubeRenderTarget(phone ? 128 : 256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const envs = [cube(), cube()], S = phone ? 2048 : 4096;
  const shRT = new THREE.WebGLRenderTarget(S, S, { depthTexture: new THREE.DepthTexture(S, S, THREE.UnsignedIntType) }); shRT.depthTexture.compareFunction = THREE.LessEqualCompare; shRT.depthTexture.minFilter = shRT.depthTexture.magFilter = THREE.LinearFilter;
  // everything that is the same for every surface lives here once
  const U = { uMix: { value: 0 }, uExp: { value: 2 ** 3.6 }, uRaw: { value: 0 }, uNight: { value: 0 }, uLg: { value: new THREE.Vector2(...J.lg) }, uSunDir: { value: SUN }, uSunCol: { value: SUNCOL }, uSunOn: { value: 1 }, uSunMat: { value: new THREE.Matrix4() }, uShadow: { value: shRT.depthTexture }, uShTex: { value: 1 / S },
    uEnvA: { value: envs[0].texture }, uEnvB: { value: envs[1].texture }, uEnvT: { value: 0 }, uEnvLum: { value: .1 }, uShine: { value: 1 }, uLoA: { value: vec(-90, -9, -90) }, uHiA: { value: vec(90, 90, 90) }, uAtA: { value: vec(0, 2, 0) }, uLoB: { value: vec(-90, -9, -90) }, uHiB: { value: vec(90, 90, 90) }, uAtB: { value: vec(0, 2, 0) } };
  let dirty = true, frames = 0; const touch = () => { dirty = true; };

  // ---------- surfaces ----------
  const tex = {}, pend = [];
  const load = (name, uniform, first) => { const go = () => (tex[name] ||= ktx.loadAsync(`home/t/${name}.ktx2`).then(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (phone && t.mipmaps.length > 2 && t.image.width > 512) { t.mipmaps.shift(); t.image.width = t.mipmaps[0].width; t.image.height = t.mipmaps[0].height; } t.needsUpdate = true; return t; }).catch(() => null)).then(t => { if (t) { uniform.value = t; touch(); } }); return go; };
  const lights = {}, matCache = {}; let jaali;
  const alphaTex = new THREE.TextureLoader().load('home/jaali.webp', touch); alphaTex.wrapS = alphaTex.wrapT = THREE.RepeatWrapping;
  const raw = (vs, fs, uniforms, defines, o = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'precision highp float;\n' + vs, fragmentShader: fs, uniforms, defines, ...o });
  function material(i, zone, kind, waits) {   // kind: L light from a picture, V light from the points
    const key = i + kind + (kind === 'L' ? zone : ''); if (matCache[key]) return matCache[key];
    const m = J.mats[i]; if (m.glass || m.k.endsWith('-glass')) return matCache[key] = thin(0);
    const c0 = m.col || [.5, .5, .5], hold = m.t ? px(...c0.map(v => 255 * v ** .4545), 150) : white; if (m.t) hold.colorSpace = THREE.SRGBColorSpace; const u = { ...U, uCol: { value: vec(...c0) }, uRough: { value: m.rough ?? .6 }, uMetal: { value: m.metal || 0 }, uCloth: { value: m.leaf ? .35 : m.cloth || 0 }, uCoat: { value: m.coat || 0 }, uMap: { value: hold }, uNor: { value: flat }, uAlpha: { value: alphaTex } }, d = {};
    if (kind === 'L') { d.LMAP = 1; u.uDay = lights[zone].day; u.uEve = lights[zone].eve; }
    if (m.t) { d.MAP = 1; waits.push(load(m.t, u.uMap)); if (m.n) { d.NMAP = 1; waits.push(load(m.t + '_n', u.uNor)); } }
    if (m.k === 'vstone' && kind === 'V') d.COL = 1; if (m.k === 'jaali') d.CUT = 1;
    const M = raw(VERT, FRAG, u, d, { side: m.leaf || m.k === 'jaali' || m.cloth || m.k === 'jasmine' ? THREE.DoubleSide : THREE.FrontSide }); M.name = m.k; return matCache[key] = M;
  }
  const thins = {}; const thin = k => thins[k] ||= raw(VERT, THIN, { ...U, uCol: { value: vec(1, 1, 1) }, uKind: { value: k } }, {}, k ? {} : { transparent: true, depthWrite: false, side: THREE.DoubleSide });

  // ---------- unpacking ----------
  const col16 = (b, o, n, out, st, k) => { let v = 0; for (let i = 0, p = k; i < n; i++, p += st) { v = v + (b[o + i] | b[o + n + i] << 8) & 65535; out[p] = v; } return o + 2 * n; };
  const col8 = (b, o, n, out, st, k) => { let v = 0; for (let i = 0, p = k; i < n; i++, p += st) { v = v + b[o + i] & 255; out[p] = v; } return o + n; };
  function shape(b, d, lm) {
    const n = d.n, P = new Uint16Array(n * 4), N = new Int8Array(n * 4), Q = new Uint16Array(n * 2), UV = new Float32Array(n * 2), g = new THREE.BufferGeometry(), nb = new Uint8Array(N.buffer); let o = d.o;
    for (let k = 0; k < 3; k++) o = col16(b, o, n, P, 4, k); for (let k = 0; k < 3; k++) o = col8(b, o, n, nb, 4, k); for (let k = 0; k < 2; k++) o = col16(b, o, n, Q, 2, k); for (let i = 0; i < n * 2; i++) UV[i] = Q[i] * d.us + d.ulo[i & 1];
    g.setAttribute('position', new THREE.BufferAttribute(P, 4)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(UV, 2));
    if (lm) { const L = new Uint16Array(n * 2); for (let k = 0; k < 2; k++) o = col16(b, o, n, L, 2, k); g.setAttribute('lm', new THREE.BufferAttribute(L, 2, true)); }
    if (d.col) { const C = new Uint8Array(n * 4); for (let k = 0; k < 3; k++) o = col8(b, o, n, C, 4, k); g.setAttribute('col', new THREE.BufferAttribute(C, 4, true)); }
    const c = d.c, I = n > 65535 ? new Uint32Array(c) : new Uint16Array(c); let v = 0; for (let i = 0; i < c; i++) { const z = b[d.i + i] | b[d.i + c + i] << 8 | b[d.i + 2 * c + i] << 16; v += (z >>> 1) ^ -(z & 1); I[i] = v; } g.setIndex(new THREE.BufferAttribute(I, 1));
    let hi = [0, 0, 0]; for (let i = 0; i < n * 4; i++) if ((i & 3) < 3 && P[i] > hi[i & 3]) hi[i & 3] = P[i]; g.boundingSphere = new THREE.Sphere(vec(hi[0] / 2, hi[1] / 2, hi[2] / 2), d.r / d.s); return g;
  }
  const lib = {}, zones = {}, all = [], sunCast = new THREE.Scene();
  const place = (d, M) => { const m = new THREE.Matrix4().makeScale(d.s, d.s, d.s).setPosition(...d.lo); return M ? m.premultiply(M) : m; };
  function put(g, mat, m4, zone, id) { const o = new THREE.Mesh(g, mat); o.matrixAutoUpdate = false; o.matrix.copy(m4); o.matrixWorld.copy(m4); o.matrixWorldAutoUpdate = false; o.userData = { zone, id }; zones[zone].add(o); all.push(o); return o; }
  async function lightPic(z, k, u) { const t = await new THREE.TextureLoader().loadAsync(`home/g/${z}_${k}.webp`); t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; u.value = t; touch(); }
  // Shapes, light and the main surfaces come first, so you can walk in. Photographs on furniture and the evening light follow.
  const eves = [], later = [], MAIN = new Set(['floor', 'wall', 'ceil', 'trim', 'door', 'curtain', 'linen']), main = d => MAIN.has(J.mats[d.m].k);
  const step = (p, on) => p.then(v => (on(), v)), go = w => Promise.all(w.map(f => typeof f === 'function' ? f() : f));
  // The bare walls and slabs of a floor. All floors are needed at once, or the sun falls in where the next floor should be.
  async function shell(z, on = () => { }) {
    const t = J.zones[z], waits = [], slow = []; lights[z] = { day: { value: dim }, eve: { value: dim } }; const pic = step(lightPic(z, 'day', lights[z].day), on), b = await step(fetch(`home/g/${z}_shell.bin`).then(gunzip), on);
    const G = zones[z] = new THREE.Group(); G.matrixWorldAutoUpdate = false; scene.add(G); t.L.forEach((d, i) => put(shape(b, d, true), material(d.m, z, 'L', main(d) ? waits : slow), place(d), z, i));
    eves.push(() => lightPic(z, 'eve', lights[z].eve)); later.push(() => go(slow)); shadowOld = true; await Promise.all([pic, go(waits)]);
  }
  // Everything that stands on that floor
  const libs = {}; async function zone(z, on = () => { }) {   // a chair on one floor can be the same chair as on another, so wait for the floor that brings it
    let known; libs[z] ||= new Promise(r => { known = r; });
    const t = J.zones[z], waits = [], slow = [], [b, ld] = await Promise.all([step(fetch(`home/g/${z}.bin`).then(gunzip), on), step(fetch(`home/g/${z}_day.bin`).then(gunzip), on)]);
    let id = t.L.length, at = 0; const N = ld.length / 3, eve = [], run = [[0, 0, 0], [0, 0, 0]];
    for (const n in J.lib) if (J.lib[n].z === z) { const d = J.lib[n]; lib[n] = { d, g: shape(b, d) }; } known?.(); await Promise.all([...new Set(t.S.map(([n]) => J.lib[n].z))].map(q => libs[q] ||= Promise.resolve()));
    const fill = (src, r, a, n, from) => { for (let k = 0; k < 3; k++) { let v = run[r][k]; for (let i = 0, p = k; i < n; i++, p += 4) { v = v + src[k * N + from + i] & 255; a[p] = v; } run[r][k] = v; } };
    const lit = (g, n) => { const a = new Uint8Array(n * 4), e = new THREE.BufferAttribute(new Uint8Array(n * 4), 4, true); fill(ld, 0, a, n, at); g.setAttribute('ld', new THREE.BufferAttribute(a, 4, true)); g.setAttribute('le', e); eve.push([e, n, at]); at += n; return g; };
    for (const d of t.V) {
      const g = lit(shape(b, d), d.n), m = material(d.m, z, 'V', main(d) ? waits : slow); if (!d.g) { put(g, m, place(d), z, id++); continue; }
      for (const [from, n, x, y, w, r] of d.g) { const h = new THREE.BufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(g.index); h.setDrawRange(from * 3, n * 3); h.boundingSphere = new THREE.Sphere(vec((x - d.lo[0]) / d.s, (y - d.lo[1]) / d.s, (w - d.lo[2]) / d.s), r / d.s); put(h, m, place(d), z, id++); }   // one piece per room
    }
    for (const [n, Ms] of t.S) { const { d, g } = lib[n]; for (const a of Ms) { const h = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'uv']) h.setAttribute(k, g.attributes[k]); h.setIndex(g.index); h.boundingSphere = g.boundingSphere; const M = new THREE.Matrix4().set(a[0], a[3], a[6], a[9], a[1], a[4], a[7], a[10], a[2], a[5], a[8], a[11], 0, 0, 0, 1); put(lit(h, d.n), material(d.m, z, 'V', slow), place(d, M), z, id++).userData.scan = 1; } }
    for (const d of t.N) { const o = put(shape(b, d), thin(d.k === 'bulb' ? 1 : 0), place(d), z, id++); o.renderOrder = d.k === 'glass' ? 5 : 0; }
    eves.push(() => fetch(`home/g/${z}_eve.bin`).then(gunzip).then(le => { for (const [e, n, from] of eve) { fill(le, 1, e.array, n, from); e.needsUpdate = true; } }));
    shadowOld = true; if (seen) keyAll(); nowCell = null; touch(); await go(waits); touch(); later.push(() => go(slow)); if (open) await rest();
  }
  let open = false, busy = Promise.resolve(); const rest = () => { open = true; return busy = busy.then(async () => { while (eves.length) await eves.shift()(); while (later.length) await later.shift()(); envOld = true; touch(); }); };

  // ---------- sky ----------
  const skyU = { ...U, uSkyD: { value: dim }, uSkyE: { value: dim } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), raw(`in vec3 position; uniform mat4 viewMatrix, projectionMatrix; out vec3 d; void main(){ d = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }`,
    `precision highp float; in vec3 d; out vec4 outC; uniform sampler2D uSkyD, uSkyE; ${COMMON} void main(){ vec3 r = normalize(d); vec2 uv = vec2(atan(r.z, r.x) / 6.2831853 + .5, .5 - asin(r.y) / 3.14159265); vec3 a = dec(textureLod(uSkyD, uv, 0.).rgb), b = dec(textureLod(uSkyE, uv, 0.).rgb); outC = show(mix(a, b, uMix), 1.); }`, skyU, {}, { side: THREE.BackSide, depthWrite: false })); sky.frustumCulled = false; sky.renderOrder = 4; scene.add(sky);
  const skyPic = async (k, u) => { const t = await new THREE.TextureLoader().loadAsync(`home/sky_${k}.webp`); t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; u.value = t; touch(); };

  // ---------- trees: photographs of the real 3D trees, always turned to you, and to the sun when they cast shade ----------
  const trees = new THREE.Group(), treeShade = new THREE.Group(); scene.add(trees);
  async function plantTrees() {
    const T = await (await fetch('home/trees.json')).json();
    for (const s of T.pictures) { const get = k => new THREE.TextureLoader().loadAsync(`home/${s.name}_${k}.webp`).then(t => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return t; }), [d, e] = await Promise.all([get('day'), get('eve')]);
      s.mat = raw(FLATVERT, `precision highp float; in vec2 vUv; out vec4 outC; uniform sampler2D uD, uE; ${COMMON} void main(){ vec4 a = texture(uD, vUv), b = texture(uE, vUv); if(a.a < .4) discard; vec4 c = show(mix(dec(a.rgb), dec(b.rgb), uMix), 1.); outC = vec4(c.rgb, 1.); }`, { ...U, uD: { value: d }, uE: { value: e } }, {}, { side: THREE.DoubleSide });
      s.shade = raw(FLATVERT, `precision highp float; in vec2 vUv; out vec4 outC; uniform sampler2D uD; void main(){ if(texture(uD, vUv).a < .5) discard; outC = vec4(1.); }`, { uD: { value: d } }, {}, { side: THREE.DoubleSide }); }
    const sun = Math.atan2(SUN.x, SUN.z);
    for (const [k, x, y, z, w, h, flip] of T.at) { const s = T.pictures[k], g = new THREE.PlaneGeometry(w, h).translate(0, h / 2, 0), a = new THREE.Mesh(g, s.mat); a.position.set(x, y, z); a.scale.x = flip ? -1 : 1; trees.add(a); const b = new THREE.Mesh(g, s.shade); b.position.copy(a.position); b.rotation.y = sun; treeShade.add(b); }
    shadowOld = true; touch();
  }
  const faceTrees = p => { for (const t of trees.children) t.rotation.y = Math.atan2(p.x - t.position.x, p.z - t.position.z); };

  // ---------- the sun's shadows: the house never moves, so they are drawn once ----------
  let shadowOld = true; const sc = new THREE.OrthographicCamera(-22, 22, 20, -20, 1, 120); sc.position.copy(SUN).multiplyScalar(60).add(vec(0, 4, -9)); sc.lookAt(0, 4, -9); sc.updateMatrixWorld();
  const shMat = raw(`in vec3 position; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; void main(){ gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.); }`, `precision mediump float; out vec4 c; void main(){ c = vec4(1.); }`, {}, {}, { side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 4 });
  const shCut = raw(FLATVERT, `precision mediump float; in vec2 vUv; uniform sampler2D uAlpha; out vec4 c; void main(){ if(texture(uAlpha, vUv).r < .45) discard; c = vec4(1.); }`, { uAlpha: { value: alphaTex } }, {}, { side: THREE.DoubleSide });
  function shadows() {
    shadowOld = false; const was = all.map(o => [o.material, o.visible, o.frustumCulled]); for (const o of all) { const n = o.material.name; o.visible = !o.material.transparent && n !== 'curtain'; o.material = n === 'jaali' ? shCut : shMat; }
    const S2 = new THREE.Scene(), vis = Object.values(zones).map(z => [z, z.visible]); for (const [z] of vis) { z.visible = true; S2.add(z); } S2.add(treeShade); gl.setRenderTarget(shRT); gl.setClearColor(0xffffff, 1); gl.clear(); gl.render(S2, sc); gl.setRenderTarget(null); for (const [z, v] of vis) { scene.add(z); z.visible = v; } all.forEach((o, i) => { [o.material, o.visible] = was[i]; });
    U.uSunMat.value.multiplyMatrices(sc.projectionMatrix, sc.matrixWorldInverse); envOld = true;
  }

  // ---------- shine: a round picture of the room you are in ----------
  let envOld = true, room = null, ei = 0, fadeT = 0, lastFade = 0; const cc = new THREE.CubeCamera(.1, 500, envs[0]); cc.matrixAutoUpdate = true;
  function shine(r, instant) {
    if (shadowOld) shadows();
    const i = instant ? ei : 1 - ei, K = i ? 'B' : 'A'; const keep = [U.uEnvA.value, U.uEnvB.value]; cc.renderTarget = envs[i]; cc.position.copy(r.at); U.uRaw.value = 1; U.uEnvA.value = U.uEnvB.value = blank; const vis = showFor(null, r.at); faceTrees(r.at); cc.update(gl, scene); vis(); U.uRaw.value = 0; [U.uEnvA.value, U.uEnvB.value] = keep;
    U['uLo' + K].value.copy(r.lo); U['uHi' + K].value.copy(r.hi); U['uAt' + K].value.copy(r.at); ei = i; if (instant) U.uEnvT.value = i; envOld = false; room = r; U.uEnvLum.value = r.lum ?? .12;
  }
  const blank = new THREE.WebGLCubeRenderTarget(1).texture;
  // which things can be seen from where, worked out before (seen.json); without it, everything is drawn
  let seen = null, cellOf = null; const keyAll = () => { }, useSeen = (s, f) => { seen = s; cellOf = f; nowCell = null; };
  let nowCell = null; function showFor(cell, p) { const was = nowCell; setCell(cell ?? (cellOf ? cellOf(p) : null)); return () => setCell(was); }
  function setCell(c) { if (c === nowCell) return; nowCell = c; const s = seen && c != null ? seen[c] : null; for (const z in zones) { const have = s && s[z]; if (!s) { for (const o of zones[z].children) o.visible = true; continue; } const set = new Set(have || []); for (const o of zones[z].children) o.visible = set.has(o.userData.id); } }

  // ---------- drawing ----------
  let W = 0, H = 0; const size = () => { const r = canvas.getBoundingClientRect(), w = Math.max(1, r.width), h = Math.max(1, r.height); if (w === W && h === H) return; W = w; H = h; const most = phone ? 1.9e6 : 5.2e6, d = Math.min(devicePixelRatio || 1, 2, Math.sqrt(most / (w * h))); gl.setPixelRatio(d); gl.setSize(w, h, false); cam.aspect = w / h; touch(); }; new ResizeObserver(size).observe(canvas); size();
  function lens(mm = 22) { const wide = 2 * Math.atan(18 / mm), a = cam.aspect; let v = 2 * Math.atan(Math.tan(wide / 2) / Math.max(a, 1.15)); if (a < 1.15) v = Math.min(74 * rad, 2 * Math.atan(Math.tan(wide / 2) / 1.15 * (a < .8 ? 1.12 : 1))); cam.fov = v / rad; cam.updateProjectionMatrix(); }
  lens();
  function draw(now = performance.now()) {
    if (U.uEnvT.value !== ei) { const d = Math.min(.15, (now - lastFade) / 1000 || .016) * 2.2; U.uEnvT.value = ei ? Math.min(1, U.uEnvT.value + d) : Math.max(0, U.uEnvT.value - d); dirty = true; } lastFade = now;
    if (!dirty) return false; dirty = false; if (shadowOld) shadows(); if (envOld && room) shine(room, true); if (cellOf) setCell(cellOf(cam.position)); faceTrees(cam.position); gl.info.reset(); gl.render(scene, cam); frames++; return true;
  }
  // what is under the finger: draws one pixel that holds the place instead of the colour
  const pickRT = new THREE.WebGLRenderTarget(1, 1, { type: THREE.FloatType }), pickMat = raw(`in vec3 position; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; out vec3 p; void main(){ vec4 w = modelMatrix * vec4(position, 1.); p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, `precision highp float; in vec3 p; out vec4 c; void main(){ c = vec4(p, 1.); }`, {}, {}, { side: THREE.DoubleSide }), four = new Float32Array(4);
  function pick(x, y) { const hid = []; for (const o of all) if (o.visible && o.material.transparent) { o.visible = false; hid.push(o); } sky.visible = trees.visible = false; cam.setViewOffset(W, H, x, y, 1, 1); scene.overrideMaterial = pickMat; gl.setRenderTarget(pickRT); gl.setClearColor(0, 0); gl.clear(); gl.render(scene, cam); gl.readRenderTargetPixels(pickRT, 0, 0, 1, 1, four); gl.setRenderTarget(null); scene.overrideMaterial = null; cam.clearViewOffset(); sky.visible = trees.visible = true; hid.forEach(o => o.visible = true); return four[3] ? vec(four[0], four[1], four[2]) : null; }

  return { shell, gl, scene, cam, J, U, all, zones, zone, rest, skyPic: () => skyPic('day', skyU.uSkyD), skyEve: () => skyPic('eve', skyU.uSkyE), plantTrees, touch, draw, pick, lens, shine: (r, now) => { if (r !== room) { shine(r, now || !room); touch(); } }, relight: () => { envOld = true; touch(); }, useSeen, get frames() { return frames; }, get size() { return [W, H]; }, setCell,
    time(t) { U.uMix.value = t; U.uNight.value = t; U.uSunOn.value = Math.max(0, 1 - t * 2.5); touch(); }, expose(ev) { U.uExp.value = 2 ** ev; touch(); } };
}
