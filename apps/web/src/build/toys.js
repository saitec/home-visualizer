// gl.ts
var Program = class {
  constructor(gl, vs, fs, units) {
    this.gl = gl;
    const p = this.prog = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost())
        throw new Error(gl.getShaderInfoLog(s) ?? "shader");
      gl.attachShader(p, s);
    }
    gl.bindAttribLocation(p, 0, "aPos");
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost())
      throw new Error(gl.getProgramInfoLog(p) ?? "link");
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) {
      const u = gl.getActiveUniform(p, i);
      this.info.set(u.name, { loc: gl.getUniformLocation(p, u.name), type: u.type });
    }
    gl.useProgram(p);
    for (const k in units) this.set({ [k]: units[k] });
  }
  gl;
  prog;
  info = /* @__PURE__ */ new Map();
  set(u) {
    const { gl } = this;
    for (const k in u) {
      const e = this.info.get(k);
      if (!e) continue;
      const v = u[k];
      if (e.type === gl.FLOAT) gl.uniform1f(e.loc, v);
      else if (e.type === gl.SAMPLER_2D) gl.uniform1i(e.loc, v);
      else if (e.type === gl.FLOAT_VEC2) gl.uniform2fv(e.loc, v);
      else if (e.type === gl.FLOAT_VEC3) gl.uniform3fv(e.loc, v);
      else if (e.type === gl.FLOAT_VEC4) gl.uniform4fv(e.loc, v);
      else if (e.type === gl.FLOAT_MAT3) gl.uniformMatrix3fv(e.loc, false, v);
    }
  }
  draw(u) {
    this.gl.useProgram(this.prog);
    this.set(u);
    this.gl.drawArrays(this.gl.TRIANGLE_STRIP, 0, 4);
  }
};
var loadTexture = async (gl, url) => {
  const img = new Image();
  img.src = url;
  await img.decode();
  const bmp = await createImageBitmap(img, {
    premultiplyAlpha: "none",
    colorSpaceConversion: "none"
  });
  return () => {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(Math.max(bmp.width, bmp.height))) + 1, gl.RGBA8, bmp.width, bmp.height);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, bmp);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    bmp.close();
    return t;
  };
};

// math.ts
var ID = [1, 0, 0, 1, 0, 0];
var move = (x, y) => [1, 0, 0, 1, x, y];
var mul = (m, n) => [
  m[0] * n[0] + m[2] * n[1],
  m[1] * n[0] + m[3] * n[1],
  m[0] * n[2] + m[2] * n[3],
  m[1] * n[2] + m[3] * n[3],
  m[0] * n[4] + m[2] * n[5] + m[4],
  m[1] * n[4] + m[3] * n[5] + m[5]
];
var invert = (m) => {
  const k = 1 / (m[0] * m[3] - m[1] * m[2]);
  return [
    m[3] * k,
    -m[1] * k,
    -m[2] * k,
    m[0] * k,
    (m[2] * m[5] - m[3] * m[4]) * k,
    (m[1] * m[4] - m[0] * m[5]) * k
  ];
};
var apply = (m, [x, y]) => [
  m[0] * x + m[2] * y + m[4],
  m[1] * x + m[3] * y + m[5]
];
var about = ([x, y], m) => mul(move(x, y), mul(m, move(-x, -y)));
var rotate = (c, a, s = 1) => about(c, [Math.cos(a) * s, Math.sin(a) * s, -Math.sin(a) * s, Math.cos(a) * s, 0, 0]);
var scale = (c, x, y) => about(c, [x, 0, 0, y, 0, 0]);
var stretch = (from, to, pin) => {
  const v0 = [from[0] - pin[0], from[1] - pin[1]];
  const v1 = [to[0] - pin[0], to[1] - pin[1]];
  const l0 = Math.hypot(...v0);
  const l1 = Math.hypot(...v1);
  const c0 = v0[0] / l0, s0 = v0[1] / l0, c1 = v1[0] / l1, s1 = v1[1] / l1;
  const k = l1 / l0;
  return about(pin, mul([c1, s1, -s1, c1, 0, 0], mul([k, 0, 0, 1, 0, 0], [c0, -s0, s0, c0, 0, 0])));
};
var bounds = (r, m) => {
  const p = [
    apply(m, [r[0], r[1]]),
    apply(m, [r[2], r[1]]),
    apply(m, [r[0], r[3]]),
    apply(m, [r[2], r[3]])
  ];
  const x = p.map((q) => q[0]);
  const y = p.map((q) => q[1]);
  return [Math.min(...x) - 1, Math.min(...y) - 1, Math.max(...x) + 1, Math.max(...y) + 1];
};
var clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
var smooth = (a, b, x) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
var Spring = class {
  constructor(x, k, c) {
    this.x = x;
    this.k = k;
    this.c = c;
    this.target = x;
  }
  x;
  k;
  c;
  v = 0;
  target;
  step(h) {
    this.v += ((this.target - this.x) * this.k - this.v * this.c) * h;
    this.x += this.v * h;
  }
};

// sand.ts
var GLASS = [
  [1161, 607],
  [1357, 607],
  [1357.5, 628],
  [1350, 645],
  [1340, 658],
  [1326, 669],
  [1312, 680],
  [1297, 692],
  [1282, 705],
  [1270.5, 717],
  [1265.5, 727],
  [1263.5, 740],
  [1266, 752],
  [1280, 763],
  [1300, 776],
  [1325, 795],
  [1344, 815],
  [1354, 835],
  [1357, 858],
  [1356, 880.5],
  [1161, 880.5],
  [1160, 858],
  [1163, 835],
  [1172, 815],
  [1192, 794],
  [1217, 776],
  [1237, 763],
  [1250, 752],
  [1252.5, 740],
  [1249.5, 727],
  [1244, 717],
  [1229, 705],
  [1212.5, 692],
  [1198, 680],
  [1186.5, 669],
  [1173, 658],
  [1166, 645],
  [1160.5, 628]
];
var NECK = [1259.5, 743];
var CELL = 2;
var CONE = 0.62;
var hit = (x, y) => {
  let r = false;
  for (let i = 0, j = GLASS.length - 1; i < GLASS.length; j = i++) {
    const [xi, yi] = GLASS[i], [xj, yj] = GLASS[j];
    if (yi > y !== yj > y && x < (xj - xi) * (y - yi) / (yj - yi) + xi) r = !r;
  }
  return r;
};
var Bulb = class {
  pts;
  hist = new Float32Array(400);
  constructor(upper) {
    const p = [];
    for (let y = 606; y < 882; y += CELL)
      for (let x = 1158; x < 1360; x += CELL)
        if (y < NECK[1] === upper && hit(x + 1, y + 1)) p.push(x + 1 - NECK[0], y + 1 - NECK[1]);
    this.pts = new Float32Array(p);
  }
  key(i, gx, gy, slope) {
    const x = this.pts[i], y = this.pts[i + 1];
    const t = x * gy - y * gx;
    return x * gx + y * gy - slope * (Math.sqrt(t * t + 16) - 4);
  }
  area(level, slope) {
    let n = 0;
    for (let i = 0; i < this.pts.length; i += 2) if (this.key(i, 0, 1, slope) > level) n++;
    return n * CELL * CELL;
  }
  level(area, gx, gy, slope) {
    const h = this.hist.fill(0);
    for (let i = 0; i < this.pts.length; i += 2) {
      const k = this.key(i, gx, gy, slope) + 200;
      const b = Math.min(398, Math.max(0, Math.floor(k)));
      const f = k - b;
      h[b] += (1 - f) * CELL * CELL;
      h[b + 1] += f * CELL * CELL;
    }
    let acc = 0;
    for (let b = 399; b >= 0; b--) {
      if (acc + h[b] >= area && h[b] > 0) return b + 0.5 - (area - acc) / h[b] + 0.5 - 200;
      acc += h[b];
    }
    return -200;
  }
};
var halfWidth = (y) => {
  let w = 0;
  while (w < 110 && hit(NECK[0] + w, y)) w += 1;
  return Math.max(3, w);
};

// rigs.ts
var Cue = class {
  list = [];
  after(delay, f) {
    this.list.push([delay, f]);
  }
  step(h) {
    if (!this.list.length) return;
    for (const e of this.list) e[0] -= h;
    const due = this.list.filter((e) => e[0] <= 0);
    this.list = this.list.filter((e) => e[0] > 0);
    for (const e of due) e[1]();
  }
};
var LOOP = 8;
var TURN = { arrow: 0.2, hand: 1.1, caret: 2.3, lens: 3.3, move: 4.3, hourglass: 6.3 };
var Rig = class {
  /** rotation of the whole toy, used for its live shadow */
  spin = 0;
  hover = false;
  held = false;
  pointer = [0, 0];
  lift = new Spring(0, 220, 22);
  tiltX = new Spring(0, 160, 18);
  tiltY = new Spring(0, 160, 18);
  /** The body itself: it winds up, lunges and recoils with its mechanism. */
  x = new Spring(0, 260, 22);
  y = new Spring(0, 260, 22);
  turnBy = new Spring(0, 220, 20);
  zoom = new Spring(1, 280, 24);
  stretch = new Spring(0, 320, 22);
  next = -1;
  cue = new Cue();
  springs = [];
  add(x, k, c) {
    const s = new Spring(x, k, c);
    this.springs.push(s);
    return s;
  }
  /** true at the one moment per loop when nothing on this toy is moving */
  get resting() {
    return true;
  }
  play() {
  }
  press() {
    this.held = true;
  }
  release() {
    this.held = false;
  }
  idle(t) {
    if (this.next < 0) this.next = this.beat[1];
    if (t < this.next - 1e-4) return;
    this.next += this.beat[0];
    if (!this.held) this.play();
  }
  step(h, t, calm) {
    const on = this.hover ? 1 : 0;
    this.lift.target = on * (this.held ? 0.35 : 1);
    this.tiltY.target = calm ? 0 : on * clamp((this.pointer[0] - this.centre[0]) / 200, -1, 1) * -0.17;
    this.tiltX.target = calm ? 0 : on * clamp((this.pointer[1] - this.centre[1]) / 200, -1, 1) * -0.17;
    this.cue.step(h);
    for (const b of [this.x, this.y, this.turnBy, this.zoom, this.stretch]) b.step(h);
    this.lift.step(h);
    this.tiltX.step(h);
    this.tiltY.step(h);
    this.update?.(h);
    for (const s of this.springs) s.step(h);
  }
};
var Arrow = class extends Rig {
  cell = [0, 0, 512, 512];
  centre = [280, 250];
  beat = [LOOP, TURN.arrow];
  lever = this.add(0, 260, 8.5);
  /** Winds up away from the tip, then jabs at it. */
  play() {
    this.lever.target = -0.56;
    this.x.target = 8;
    this.y.target = 11;
    this.cue.after(0.32, () => this.release());
  }
  press() {
    super.press();
    this.lever.target = -0.56;
    this.x.target = 8;
    this.y.target = 11;
  }
  release() {
    super.release();
    this.lever.target = this.x.target = this.y.target = 0;
    this.lever.v = 10;
    this.x.v = -240;
    this.y.v = -350;
    this.zoom.v = 0.5;
  }
  update() {
    const l = this.lever;
    if (l.x > 0.3) {
      l.x = 0.3;
      l.v *= -0.6;
    }
    if (l.x < -0.64) {
      l.x = -0.64;
      l.v *= -0.4;
    }
  }
  paint(p) {
    const pivot = [244.5, 245];
    const turn = rotate(pivot, this.lever.x);
    const tip = [271.5, 290];
    p.body();
    p.part({ src: [245, 285, 345, 408], mask: "b", at: stretch(tip, apply(turn, tip), [324.2, 399.5]) });
    p.part({ src: [215, 218, 296, 308], mask: "g", at: turn, shadow: { x: 3, y: 4, a: 0.3 } });
    p.part({ src: [220, 220, 270, 270], mask: "c" });
    p.part({ src: [305, 380, 344, 420], mask: "c" });
  }
};
var Hand = class extends Rig {
  cell = [512, 0, 1024, 512];
  centre = [746, 245];
  beat = [LOOP, TURN.hand];
  button = this.add(0, 1100, 38);
  cam = this.add(0, 380, 17);
  /** Rears up, then double-taps. */
  play() {
    this.zoom.target = 1.03;
    this.y.target = -5;
    this.cue.after(0.22, () => this.press());
    this.cue.after(0.42, () => this.release());
    this.cue.after(0.7, () => this.press());
    this.cue.after(0.94, () => this.release());
  }
  press() {
    super.press();
    this.button.target = 1;
    this.zoom.target = 0.97;
    this.y.target = 5;
    this.turnBy.target = -0.02;
  }
  release() {
    super.release();
    this.button.target = this.y.target = this.turnBy.target = 0;
    this.zoom.target = 1;
  }
  update() {
    this.cam.target = this.button.x;
  }
  paint(p) {
    const axle = [782.3, 321.7];
    const turn = rotate(axle, -0.25 * this.cam.x);
    const drop = 13.5 * this.cam.x;
    p.body();
    p.part({ src: [698, 56, 741, 97], mask: "g", at: move(0, 15 * this.button.x), clip: [690, 40, 750, 92.8] });
    p.part({ src: [698, 117, 740, 203], mask: "b", at: stretch([719, 199], [719, 199 + drop], [719, 117]) });
    p.part({ src: [705, 206, 785, 292], mask: "b", at: move(0, drop), to: { at: turn, y: [222, 268] } });
    p.part({ src: [699, 192, 738, 222], mask: "g", at: move(0, drop) });
    p.part({ src: [690, 246, 840, 378], mask: "g", at: turn });
    p.part({ src: [762, 301, 803, 342], mask: "c" });
  }
};
var Caret = class extends Rig {
  cell = [1024, 0, 1536, 512];
  centre = [1256.5, 248];
  beat = [LOOP, TURN.caret];
  slide = this.add(0, 260, 9.5);
  /** Coils up, squashes flat, then springs off the wall. */
  play() {
    this.slide.target = -24;
    this.stretch.target = 0.02;
    this.cue.after(0.26, () => this.press());
    this.cue.after(0.66, () => this.release());
  }
  press() {
    super.press();
    this.slide.target = 40;
    this.stretch.target = -0.04;
    this.y.target = 6;
  }
  release() {
    super.release();
    this.slide.target = this.stretch.target = this.y.target = 0;
    this.slide.v = -620;
    this.stretch.v = 0.9;
    this.y.v = -300;
  }
  paint(p) {
    const y = clamp(this.slide.x, -58, 45);
    p.body();
    p.part({ src: [1244, 120, 1270, 270], mask: "b", at: stretch([1257, 266], [1257, 266 + y], [1257, 124]) });
    p.part({ src: [1232, 286, 1282, 378], mask: "b", at: stretch([1257, 289], [1257, 289 + y], [1257, 373]) });
    p.part({ src: [1230, 258, 1284, 296], mask: "g", at: move(0, y), shadow: { x: 2, y: 5, a: 0.24 } });
    p.part({ src: [1230, 92, 1284, 132], mask: "c" });
    p.part({ src: [1230, 366, 1284, 403], mask: "c" });
  }
};
var QUARTER = Math.PI / 2;
var relight = (angle) => {
  const turns = Math.round(angle / QUARTER - 0.5);
  const a = angle - turns * QUARTER;
  return { a, w: smooth(0.12, 0.88, a / QUARTER) };
};
var Lens = class extends Rig {
  cell = [0, 512, 512, 1024];
  centre = [264, 746];
  beat = [LOOP, TURN.lens];
  turn = this.add(0, 110, 14.5);
  size = this.add(1, 260, 17);
  slug = this.add(0, 340, 13);
  /** Pulls the plus in, then whips it half a turn while the handle swings. */
  play() {
    this.press();
    this.cue.after(0.34, () => this.release());
  }
  press() {
    super.press();
    this.size.target = 0.76;
    this.slug.target = -7;
    this.turnBy.target = 0.05;
    this.zoom.target = 0.98;
  }
  release() {
    super.release();
    this.size.target = this.zoom.target = 1;
    this.slug.target = this.turnBy.target = 0;
    this.slug.v = 190;
    this.turnBy.v = -1.1;
    this.zoom.v = 0.8;
    this.turn.target += 2 * QUARTER;
  }
  paint(p) {
    p.body();
    const c = [227.3, 694.95];
    const src = [140, 603, 315, 787];
    const { a, w } = relight(this.turn.x);
    const s = Math.min(1.11, this.size.x);
    const across = 82.1 + 4.25 * w, down = 86.35 - 4.25 * w;
    p.part({
      src,
      mask: "g",
      shadow: { x: 5, y: 7, a: 0.27 },
      at: mul(rotate(c, a, s), scale(c, across / 82.1, down / 86.35)),
      fade: { at: mul(rotate(c, a - QUARTER, s), scale(c, down / 82.1, across / 86.35)), w }
    });
    const d = clamp(this.slug.x, -9, 7);
    p.part({ src: [325, 808, 420, 912], mask: "b", at: move(d * 0.68, d * 0.73), shadow: { x: -2, y: 3, a: 0.3 } });
    p.part({ src: [396, 890, 430, 926], mask: "c" });
  }
};
var Move = class _Move extends Rig {
  cell = [512, 512, 1024, 1024];
  centre = [758, 735];
  beat = [LOOP, TURN.move];
  hub = this.add(0, 100, 15);
  arms = [0, 1, 2, 3].map(() => this.add(0, 340, 21));
  reach = [0, 0, 0, 0];
  static DIR = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  lunge(i) {
    this.reach = [0, 0, 0, 0].map((_, j) => j === i ? 22 : -5);
    this.x.target = _Move.DIR[i][0] * 10;
    this.y.target = _Move.DIR[i][1] * 10;
    this.hub.target += QUARTER;
  }
  /** Points up, right, down, left, then pulls everything in and bursts once. */
  play() {
    for (let i = 0; i < 4; i++) this.cue.after(i * 0.32, () => this.lunge(i));
    this.cue.after(1.3, () => this.gather());
    this.cue.after(1.62, () => this.burst());
  }
  gather() {
    this.reach = [-28, -28, -28, -28];
    this.x.target = this.y.target = 0;
    this.zoom.target = 0.96;
    this.turnBy.target = -0.05;
  }
  burst() {
    this.reach = [23, 23, 23, 23];
    this.zoom.target = 1;
    this.zoom.v = 1.1;
    this.turnBy.target = 0;
    this.turnBy.v = 0.8;
    this.hub.target += 2 * QUARTER;
    this.cue.after(0.42, () => {
      if (!this.held) this.reach = [0, 0, 0, 0];
    });
  }
  press() {
    super.press();
    this.gather();
  }
  release() {
    super.release();
    this.burst();
  }
  update() {
    const dx = this.pointer[0] - 758, dy = this.pointer[1] - 729;
    const l = Math.max(60, Math.hypot(dx, dy));
    this.arms.forEach((s, i) => {
      const [x, y] = _Move.DIR[i];
      const aim = this.hover ? Math.max(0, (x * dx + y * dy) / l) * 18 : 0;
      s.target = this.reach[i] || aim;
    });
  }
  paint(p) {
    p.body();
    const [n, e, s, w] = this.arms.map((a2) => clamp(a2.x, -40, 27));
    const X = 758, Y = 729;
    p.part({ src: [744, 638, 772, 702], mask: "b", at: stretch([X, 645], [X, 645 - n], [X, 700]) });
    p.part({ src: [744, 758, 772, 825], mask: "b", at: stretch([X, 818], [X, 818 + s], [X, 760]) });
    p.part({ src: [662, 718, 730, 746], mask: "b", at: stretch([670, Y], [670 - w, Y], [728, Y]) });
    p.part({ src: [786, 718, 851, 746], mask: "b", at: stretch([844, Y], [844 + e, Y], [788, Y]) });
    const shadow = { x: 3, y: 4, a: 0.2 };
    p.part({ src: [733, 610, 783, 651], mask: "g", at: move(0, -n), shadow });
    p.part({ src: [733, 812, 783, 852], mask: "g", at: move(0, s), shadow });
    p.part({ src: [636, 704, 676, 758], mask: "g", at: move(-w, 0), shadow });
    p.part({ src: [838, 704, 878, 758], mask: "g", at: move(e, 0), shadow });
    const { a, w: k } = relight(this.hub.x);
    const src = [718, 688, 799, 769];
    const c = [758.2, 728.7];
    p.part({ src, mask: "c", at: rotate(c, a), fade: { at: rotate(c, a - QUARTER), w: k }, shadow: { x: 3, y: 4, a: 0.35 } });
  }
};
var DRAIN = 6;
var FALL = (t) => 42 * t + 260 * t * t;
var Hourglass = class extends Rig {
  cell = [1024, 512, 1536, 1024];
  centre = NECK;
  bulbs = [new Bulb(true), new Bulb(false)];
  /** sand in the bulb currently above / below */
  vol = [this.bulbs[0].area(-77, 0), this.bulbs[1].area(69, CONE)];
  flow = (this.vol[0] + this.vol[1]) / DRAIN;
  /** flips on its turn, just after the last grain lands */
  beat = [LOOP, TURN.hourglass];
  slope = [0, CONE];
  angle = this.add(0, 80, 14.5);
  /** sand lags behind the glass */
  slosh = this.add(0, 62, 11.5);
  scroll = [0, 0];
  stream = [9, -1];
  // age of its head, age of its tail
  clock = 0;
  play() {
    if (this.angle.target || this.winding) return;
    this.winding = true;
    this.turnBy.target = -0.1;
    this.zoom.target = 0.97;
    this.cue.after(0.28, () => this.tumble());
  }
  winding = false;
  /** just landed, sand not yet falling */
  get resting() {
    return !this.angle.target && this.stream[0] === 0;
  }
  tumble() {
    this.winding = false;
    this.turnBy.target = 0;
    this.zoom.target = 1;
    this.zoom.v = 1;
    this.angle.target = Math.PI;
    this.slosh.target = Math.PI;
    if (this.stream[0] >= 0 && this.stream[1] < 0) this.stream[1] = 0;
  }
  press() {
    super.press();
    this.play();
  }
  step(h, t, calm) {
    super.step(h, t, calm);
    this.spin = this.angle.x;
    this.clock += h;
    const turning = this.angle.target !== 0;
    if (turning && Math.PI - this.angle.x < 2e-3 && Math.abs(this.angle.v) < 0.02 && Math.abs(this.slosh.x - Math.PI) < 0.01) {
      this.angle.x = this.angle.target = this.angle.v = 0;
      this.slosh.x = this.slosh.target = this.slosh.v = 0;
      this.vol.reverse();
      this.slope.reverse();
      this.spin = 0;
      this.stream = [0, -1];
      this.clock = 0;
      this.scroll = [0, 0];
    }
    const goal = turning ? [0, 0] : [0, CONE];
    const rate = turning ? 5 : 1.6;
    if (turning || this.stream[0] > 0.4) this.slope = this.slope.map((s, i) => s + (goal[i] - s) * Math.min(1, h * rate));
    if (calm && !turning) return;
    if (!turning && this.vol[0] > 0) {
      this.stream[0] += h;
      const d = Math.min(this.vol[0], this.flow * h);
      this.vol[0] -= d;
      if (this.stream[0] > 0.3) this.vol[1] += d;
      else this.late += d;
      this.scroll[0] += h * 22;
      this.scroll[1] += h * 30;
      if (this.late > 0 && this.stream[0] > 0.3) {
        const k = Math.min(this.late, d);
        this.late -= k;
        this.vol[1] += k;
      }
      if (this.vol[0] <= 0) this.stream[1] = 0;
    } else if (this.stream[1] >= 0) {
      this.stream[1] += h;
      this.vol[1] += this.late;
      this.late = 0;
    }
  }
  late = 0;
  /** The toy looks the same upside down, so near the end the upright photo fades in. */
  paint(p) {
    const a = this.angle.x;
    const w = smooth(0.4, 0.62, a / Math.PI);
    const old = 1 - smooth(0.6, 0.78, a / Math.PI);
    if (old > 0) this.glass(p, a, false, old);
    if (w > 0) this.glass(p, a - Math.PI, true, w);
  }
  glass(p, spin, swapped, alpha) {
    p.body(spin, alpha);
    const lean = swapped ? this.slosh.x - Math.PI : this.slosh.x;
    const g = [Math.sin(lean), Math.cos(lean)];
    const i = swapped ? 1 : 0;
    const still = 1 - smooth(0, 0.5, Math.min(Math.abs(lean), Math.PI - Math.abs(lean)));
    const vh = this.vol[i], vl = this.vol[1 - i], sh = this.slope[i], sl = this.slope[1 - i];
    const H = vh > 1 ? this.bulbs[0].level(vh, g[0], g[1], sh) : 1e4;
    const L = vl > 1 ? this.bulbs[1].level(vl, g[0], g[1], sl) : 1e4;
    const hw = vh > 1 ? halfWidth(NECK[1] + clamp(H, -134, 0)) : 1;
    const flat = 1 - clamp(sh / CONE);
    const rim = Math.min(8, hw * 0.12) * still * flat;
    const [head, tail] = this.stream;
    p.sand({
      gravity: g,
      hi: [H, sh, rim, hw],
      lo: [L, sl, 0, 100],
      scroll: swapped ? [0, 0] : this.scroll,
      stream: swapped ? [0, -1, 0] : [tail < 0 ? -14 : FALL(tail), head < 0 ? -1 : Math.min(FALL(head), L < 1e3 ? L + 4 : 137), this.clock],
      alpha
    }, spin);
  }
};
var createRigs = () => [new Arrow(), new Hand(), new Caret(), new Lens(), new Move(), new Hourglass()];

// shaders.ts
var PHOTO = "vec2(1536.0, 1024.0)";
var POSE = (
  /* glsl */
  `
uniform vec4 uPose;  // centre.xy, scale, rotation
uniform vec4 uTilt;  // rotX, rotY, offset.xy
uniform vec2 uStretch;
uniform vec4 uView;  // photo px -> clip: scale.xy, translate.xy
vec4 place(vec2 p) {
  vec2 d = (p - uPose.xy) * uStretch;
  float c = cos(uPose.w), s = sin(uPose.w);
  d = vec2(c * d.x - s * d.y, s * d.x + c * d.y) * uPose.z;
  float w = 1.0 - (d.x * sin(uTilt.y) + d.y * sin(uTilt.x)) / 1100.0;
  d *= vec2(cos(uTilt.y), cos(uTilt.x));
  vec2 q = uPose.xy + uTilt.zw + d / w;
  return vec4((q * uView.xy + uView.zw) * w, 0.0, w);
}`
);
var QUAD_VS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 aPos;
uniform vec4 uRect;
out vec2 vP;
${POSE}
void main() {
  vP = mix(uRect.xy, uRect.zw, aPos);
  gl_Position = place(vP);
}`
);
var PAPER = "(vec3(250.0, 249.0, 251.0) / 255.0)";
var SHADOW_FS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 vP;
uniform sampler2D uShadow, uMask;
uniform vec4 uCell;      // cell rect in photo px
uniform vec4 uCast;      // offset.xy, scale, strength
uniform float uCastTurn;
uniform vec2 uCastStretch;
uniform vec4 uLive;      // tint.rgb, strength
uniform vec2 uLiveSpin;  // rotation, scale of the silhouette
uniform vec4 uPose;
out vec4 o;
const vec2 S = ${PHOTO};
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  vec2 q0 = (vP - uPose.xy - uCast.xy) / uCast.z;
  float ct = cos(uCastTurn), st = sin(uCastTurn);
  vec2 p = vec2(ct * q0.x + st * q0.y, ct * q0.y - st * q0.x) / uCastStretch + uPose.xy;
  vec4 f = smoothstep(0.0, 54.0, vec4(p - uCell.xy, uCell.zw - p));
  vec3 r = pow(texture(uShadow, p / S).rgb * 1.06, vec3(f.x * f.y * f.z * f.w * uCast.w));
  if (uLive.a > 0.001) {
    vec2 d = vP - uPose.xy - vec2(16.0, 20.0);
    float c = cos(-uLiveSpin.x), s = sin(-uLiveSpin.x);
    d = vec2(c * d.x - s * d.y, s * d.x + c * d.y) / uLiveSpin.y;
    float a = 0.0;
    for (int i = 0; i < 24; i++) {
      float k = (float(i) + 0.5) / 24.0, t = float(i) * 2.39996;
      vec2 q = d + uPose.xy + vec2(cos(t), sin(t)) * sqrt(k) * 34.0;
      vec2 b = step(uCell.xy, q) * step(q, uCell.zw);
      a += textureLod(uMask, q / S, 4.0).r * b.x * b.y;
    }
    r *= mix(vec3(1.0), uLive.rgb, a / 24.0 * uLive.a);
  }
  float m = min(1.0, min(r.r, min(r.g, r.b)));
  float a = clamp(1.0 - m + (hash(gl_FragCoord.xy + 7.0) - 0.5) / 255.0, 0.0, 1.0);
  o = vec4(clamp(${PAPER} * (r - m), 0.0, a), a);
}`
);
var SPRITE_FS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 vP;
uniform sampler2D uTex, uMask;
uniform mat3 uInv, uInvB;  // destination -> source
uniform vec2 uBlend;       // y range over which uInv becomes uInvB
uniform float uMix;        // > 0: cross-fade to a second copy placed by uInvB
uniform vec4 uChannel;
uniform vec4 uSrc, uClip;
uniform float uAlpha;
uniform vec4 uSoft;        // soft shadow: rgb, strength (0 = draw the part itself)
uniform vec4 uSheen;       // position, strength, centre.xy
out vec4 o;
const vec2 S = ${PHOTO};
float inside(vec2 p, vec4 r) {
  vec2 e = min(p - r.xy, r.zw - p);
  return clamp(min(e.x, e.y) * 2.0 + 0.5, 0.0, 1.0);
}
void main() {
  vec2 p = (uInv * vec3(vP, 1.0)).xy;
  if (uBlend.y > uBlend.x)
    p = mix(p, (uInvB * vec3(vP, 1.0)).xy, smoothstep(uBlend.x, uBlend.y, vP.y));
  vec2 uv = p / S;
  if (uSoft.a > 0.0) {
    float a = 0.0;
    for (int i = 0; i < 12; i++) {
      float k = (float(i) + 0.5) / 12.0, t = float(i) * 2.39996;
      vec2 q = p + vec2(cos(t), sin(t)) * sqrt(k) * 7.0;
      a += dot(textureLod(uMask, q / S, 2.0), uChannel) * inside(q, uSrc);
    }
    a *= uSoft.a * uAlpha / 12.0;
    o = vec4(uSoft.rgb * a, a);
    return;
  }
  vec3 c = texture(uTex, uv).rgb;
  float a = dot(texture(uMask, uv), uChannel) * inside(p, uSrc) * inside(vP, uClip) * uAlpha;
  if (uMix > 0.0) {
    // one shape, two lightings: mixing (not stacking) leaves no edge behind
    vec2 q = (uInvB * vec3(vP, 1.0)).xy;
    float b = dot(texture(uMask, q / S), uChannel) * inside(q, uSrc) * uAlpha;
    float m = mix(a, b, uMix);
    c = mix(c * a, texture(uTex, q / S).rgb * b, uMix) / max(m, 1e-4);
    a = m;
  }
  if (uSheen.y > 0.0) {
    float d = dot(vP - uSheen.zw, vec2(0.86, 0.5)) - uSheen.x;
    float l = dot(c, vec3(0.3, 0.6, 0.1));
    c += exp(-d * d / 1400.0) * uSheen.y * (0.10 + 0.35 * l * l);
  }
  o = vec4(min(c, 1.0) * a, a);
}`
);
var SAND_FS = (
  /* glsl */
  `#version 300 es
precision highp float;
in vec2 vP;
uniform sampler2D uGlass, uBody;
uniform vec2 uGravity;     // unit vector, glass space
uniform vec4 uHi, uLo;     // level, slope, rim height, half width
uniform vec2 uScroll;      // grain travel: funnel, avalanche
uniform vec3 uStream;      // from, to, time
uniform float uAlpha;
out vec4 o;
const vec2 S = ${PHOTO};
const vec2 C = vec2(1259.5, 743.0);

vec3 hash3(vec2 p) {
  uvec3 v = uvec3(uint(int(p.x)), uint(int(p.y)), 7u) * 1664525u + 1013904223u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  v ^= v >> 16u;
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return vec3(v >> 8u) / 16777216.0;
}
// x: lit bead shading, y: per-grain brightness
vec2 grains(vec2 p) {
  p = mat2(0.819, 0.574, -0.574, 0.819) * p / 2.05;
  vec2 i = floor(p), f = p - i, best = vec2(0.0), at = vec2(9.0);
  float md = 9.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 g = vec2(x, y);
    vec3 h = hash3(i + g);
    vec2 r = g + h.xy - f;
    float d = dot(r, r);
    if (d < md) { md = d; at = r; best.y = h.z; }
  }
  at = mat2(0.819, -0.574, 0.574, 0.819) * at;
  best.x = clamp(1.0 - md * 1.7, 0.0, 1.0) * 0.8 + dot(at, vec2(0.34, 0.5));
  return best;
}
vec3 bead(vec3 base, vec2 g, float contrast) {
  // calm the grain down when it gets close to a screen pixel
  contrast *= clamp(1.2 - 0.45 * fwidth(vP.x), 0.35, 1.0);
  float k = (g.x - 0.50) * 0.50 + (g.y - 0.5) * 0.34;
  return base * (1.0 + k * contrast) + smoothstep(0.62, 1.05, g.x) * step(0.45, g.y) * 0.22 * contrast;
}
void main() {
  vec2 d = vP - C, t = vec2(uGravity.y, -uGravity.x);
  float x = dot(d, t), y = dot(d, uGravity);
  bool hi = vP.y < C.y;
  vec4 b = hi ? uHi : uLo;
  float pile = hi ? 0.0 : 1.0;
  float root = sqrt(max(0.0, 1.0 - (x * x) / (b.w * b.w)));
  float ragged = (hash3(floor(vec2(x, y) / 1.7)).x - 0.5) * 1.8;
  float h = y - b.y * (sqrt(x * x + 16.0) - 4.0) - b.x;
  float depth = h + b.z * root + ragged;
  float a = smoothstep(-0.4, 0.4, depth);

  vec2 q = vec2(x, y - (1.0 - pile) * uScroll.x);
  float skin = pile * (1.0 - step(5.0, depth));
  q -= skin * sign(x) * vec2(1.0, b.y) * uScroll.y;
  vec2 g = grains(q + (hi ? 0.0 : 400.0));

  float side = clamp(x / 90.0, -1.0, 1.0);
  vec3 funnel = mix(vec3(0.485, 0.42, 0.38), vec3(0.66, 0.575, 0.525), smoothstep(-0.25, -0.75, side) + 0.6 * smoothstep(0.35, 0.8, side));
  float rim = 1.0 - smoothstep(-1.0, 2.5, h - b.z * root + ragged);
  vec3 cone = mix(vec3(0.90, 0.865, 0.835), vec3(0.765, 0.70, 0.66), smoothstep(6.0, 66.0, y - b.x));
  cone *= 1.0 - 0.10 * side;
  vec3 col = mix(bead(funnel, g, 1.25), bead(vec3(0.89, 0.845, 0.82), g, 0.35), rim);
  col = mix(col, bead(cone, g, 0.85), pile);

  // falling stream
  float s = y - 2.0;
  if (s > uStream.x && s < uStream.y) {
    const float G = 520.0, V0 = 42.0, RATE = 300.0;
    float tau = (sqrt(V0 * V0 + 2.0 * G * max(s, 0.0)) - V0) / G;
    float row = floor((tau - uStream.z) * RATE);
    for (float k = -7.0; k <= 7.0; k++) {
      float id = row + k, tt = (id + 0.5) / RATE + uStream.z;
      if (tt < 0.0) continue;
      vec3 r = hash3(vec2(mod(id, 4096.0), 17.0));
      float gy = V0 * tt + 0.5 * G * tt * tt;
      vec2 e = vec2(x + 0.8 - (r.x - 0.5) * (8.6 - 1.6 * smoothstep(6.0, 40.0, gy) + gy * 0.02), s - gy);
      float rr = 1.2 + r.y * 0.6, m = smoothstep(rr + 0.25, rr - 0.25, length(e));
      vec3 c = vec3(0.90, 0.855, 0.82) * (0.74 + 0.4 * r.z) * mix(0.62, 1.0, smoothstep(6.0, 30.0, gy)) + dot(e, vec2(-0.09, -0.12));
      col = mix(col, c, m * (1.0 - a) + 0.0);
      a = max(a, m);
    }
  }
  float glass = texture(uGlass, vP / S).g;
  vec3 plate = texture(uBody, vP / S).rgb;
  // reflections live on the glass, in front of the sand
  float glint = smoothstep(0.90, 0.99, plate.g);
  col = mix(col, vec3(1.0), glint * 0.35);
  float collar = smoothstep(725.0, 727.0, vP.y) * (1.0 - smoothstep(741.0, 743.0, vP.y));
  a *= glass * uAlpha * mix(1.0, 0.42, collar);
  o = vec4(clamp(col, 0.0, 1.0) * a, a);
}`
);

// stage.ts
var FILES = ["body", "parts", "mask", "mask2", "shadow"];
var BODY = 0;
var PARTS = 1;
var MASK = 2;
var MASK2 = 3;
var SHADOW = 4;
var STEP = 1 / 240;
var HOLD = 1;
var mat = (m) => [m[0], m[1], 0, m[2], m[3], 0, m[4], m[5], 1];
var EVERYWHERE = [-1e5, -1e5, 1e5, 1e5];
var RED = [1, 0, 0, 0];
var GREEN = [0, 1, 0, 0];
var BLUE = [0, 0, 1, 0];
var TOY = [424, 436];
var layout = (w, h) => {
  const k = Math.min(w / 6 / (TOY[0] + 44), h / (TOY[1] + 64));
  return Array.from({ length: 6 }, (_, i) => ({ x: (i + 0.5) * w / 6, y: h / 2, w: w / 6, h, k }));
};
var Stage = class _Stage {
  constructor(canvas, gl) {
    this.canvas = canvas;
    this.gl = gl;
  }
  canvas;
  gl;
  rigs = createRigs();
  raf = 0;
  last = 0;
  time = 0;
  debt = 0;
  boxes = [];
  css = [1, 1];
  progs;
  dead = false;
  calm = false;
  hold = 0;
  static async create(canvas, signal, calm) {
    const gl = canvas.getContext("webgl2", {
      alpha: true,
      antialias: false,
      depth: false,
      stencil: false,
      powerPreference: "high-performance"
    });
    if (!gl) throw new Error("WebGL2 unavailable");
    const s = new _Stage(canvas, gl);
    const uploads = await Promise.all(FILES.map((f) => loadTexture(gl, `toys/${f}.webp`)));
    if (signal.aborted) return null;
    s.setup(uploads);
    if (!calm) s.cueUp();
    canvas.addEventListener("webglcontextlost", (e) => {
      e.preventDefault();
      s.stop();
    }, { signal });
    canvas.addEventListener("webglcontextrestored", async () => {
      const again = await Promise.all(FILES.map((f) => loadTexture(gl, `toys/${f}.webp`)));
      if (signal.aborted) return;
      s.setup(again);
      s.start();
    }, { signal });
    return s;
  }
  setup(uploads) {
    const { gl } = this;
    uploads.forEach((up, i) => {
      gl.activeTexture(gl.TEXTURE0 + i);
      up();
    });
    gl.bindVertexArray(gl.createVertexArray());
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.enable(gl.BLEND);
    this.progs = {
      shadow: new Program(gl, QUAD_VS, SHADOW_FS, { uShadow: SHADOW, uMask: MASK }),
      sprite: new Program(gl, QUAD_VS, SPRITE_FS, { uTex: BODY, uMask: MASK }),
      sand: new Program(gl, QUAD_VS, SAND_FS, { uGlass: MASK2, uBody: BODY })
    };
  }
  /** Skips ahead to the still moment of the loop, so the page opens at rest. */
  cueUp() {
    this.advance(LOOP);
    for (let i = 0; i < LOOP / STEP && !this.rigs.every((r) => r.resting); i++) this.advance(STEP);
    this.debt = 0;
    this.hold = HOLD;
  }
  resize(w, h) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.css = [w, h];
    this.boxes = layout(w, h);
    this.canvas.width = Math.round(w * dpr);
    this.canvas.height = Math.round(h * dpr);
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height);
    if (this.progs) this.paint();
  }
  /** css px inside cell i → photo px */
  aim(i, x, y) {
    const b = this.boxes[i], r = this.rigs[i];
    if (b) r.pointer = [r.centre[0] + (x - b.x) / b.k, r.centre[1] + (y - b.y) / b.k];
  }
  start() {
    if (this.raf || this.dead) return;
    this.last = 0;
    const tick = (now) => {
      this.raf = requestAnimationFrame(tick);
      const dt = this.last ? Math.min((now - this.last) / 1e3, 0.05) : 0;
      this.last = now;
      if (this.hold > 0) { this.hold -= dt; return; }
        this.advance(dt);
        const still = this.rigs.every((r) => r.resting);
        if (!still || !this.wasStill) this.paint();
        this.wasStill = still;
    };
    this.raf = requestAnimationFrame(tick);
  }
  stop() {
    cancelAnimationFrame(this.raf);
    this.raf = 0;
  }
  dispose() {
    this.dead = true;
    this.stop();
  }
  advance(dt) {
    this.debt += dt;
    while (this.debt >= STEP) {
      this.debt -= STEP;
      this.time += STEP;
      for (const r of this.rigs) {
        if (!this.calm) r.idle(this.time);
        r.step(STEP, this.time, this.calm);
      }
    }
  }
  paint() {
    const { gl } = this;
    if (gl.isContextLost()) return;
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    if (!this.boxes.length) return;
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    this.rigs.forEach((r, i) => this.paintShadow(r, this.view(r, this.boxes[i])));
    this.rigs.forEach((r, i) => this.paintRig(r, this.view(r, this.boxes[i])));
  }
  view(r, b) {
    const [w, h] = this.css;
    return [
      2 * b.k / w,
      -2 * b.k / h,
      2 * (b.x - r.centre[0] * b.k) / w - 1,
      1 - 2 * (b.y - r.centre[1] * b.k) / h
    ];
  }
  pose(r) {
    const l = r.lift.x;
    const arc = Math.sin(Math.min(Math.PI, Math.max(0, r.spin)));
    const z = r.zoom.x;
    return { l: l + (z - 1) * 9, arc, full: z * (1 + 0.035 * l) + 0.05 * arc };
  }
  squash(r) {
    return [1 - 0.6 * r.stretch.x, 1 + r.stretch.x];
  }
  paintShadow(r, uView) {
    const { shadow } = this.progs, c = r.centre, { l, arc, full } = this.pose(r);
    const live = Math.min(1, arc * 2.2);
    shadow.draw({
      uView,
      uTilt: [0, 0, 0, 0],
      uStretch: [1, 1],
      uPose: [c[0], c[1], 1, 0],
      uCell: r.cell,
      uRect: [r.cell[0] - 60, r.cell[1] - 60, r.cell[2] + 60, r.cell[3] + 60],
      uCast: [r.x.x + 7 * l, r.y.x + 9 * l, r.zoom.x * (1 + 0.03 * l), Math.min(1, 1 - 0.12 * l) * (1 - live)],
      uCastTurn: r.turnBy.x + (r.spin > Math.PI / 2 ? r.spin - Math.PI : r.spin),
      uCastStretch: this.squash(r),
      uLive: [0, 0, 0, 0]
    });
    if (live > 1e-3) {
      this.liveShadow(r, uView, live, full);
    }
  }
  paintRig(r, uView) {
    const { sprite, sand } = this.progs, c = r.centre, { l, full } = this.pose(r);
    const uTilt = [r.tiltX.x, r.tiltY.x, r.x.x - 2 * l, r.y.x - 5 * l];
    const uStretch = this.squash(r);
    const pose = (spin) => ({ uPose: [c[0], c[1], full, spin + r.turnBy.x], uTilt, uStretch, uView });
    const base = {
      uSoft: [0, 0, 0, 0],
      uSheen: [0, 0, 0, 0],
      uBlend: [0, 0],
      uMix: 0,
      uInvB: mat(ID),
      uClip: EVERYWHERE,
      uAlpha: 1
    };
    const painter = {
      body: (spin = 0, alpha = 1) => sprite.draw({
        ...pose(spin),
        ...base,
        uTex: BODY,
        uMask: MASK,
        uChannel: RED,
        uAlpha: alpha,
        uRect: r.cell,
        uSrc: r.cell,
        uInv: mat(ID),
        uSheen: [(r.pointer[0] - c[0]) * 0.9, Math.max(0, l) * 0.55, c[0], c[1]]
      }),
      part: (p, spin = 0, alpha = 1) => {
        const at = p.at ?? ID;
        let rect = bounds(p.src, at);
        if (p.to) {
          const q = bounds(p.src, p.to.at);
          rect = [Math.min(rect[0], q[0]), Math.min(rect[1], q[1]), Math.max(rect[2], q[2]), Math.max(rect[3], q[3])];
        }
        const u = {
          ...pose(spin),
          ...base,
          uTex: PARTS,
          uMask: p.mask === "c" ? MASK2 : MASK,
          uChannel: p.mask === "c" ? RED : p.mask === "g" ? GREEN : BLUE,
          uAlpha: alpha * (p.alpha ?? 1),
          uSrc: p.src,
          uClip: p.clip ?? EVERYWHERE
        };
        if (p.shadow) {
          const cast = mul(move(p.shadow.x, p.shadow.y), at);
          const s = bounds(p.src, cast);
          sprite.draw({
            ...u,
            uRect: [s[0] - 8, s[1] - 8, s[2] + 8, s[3] + 8],
            uInv: mat(invert(cast)),
            uSoft: [0.08, 0.05, 0.08, p.shadow.a]
          });
        }
        sprite.draw({
          ...u,
          uRect: rect,
          uInv: mat(invert(at)),
          ...p.fade ? { uInvB: mat(invert(p.fade.at)), uMix: p.fade.w } : null,
          ...p.to ? { uInvB: mat(invert(p.to.at)), uBlend: p.to.y } : null
        });
      },
      sand: (s, spin) => sand.draw({
        ...pose(spin),
        uRect: [1156, 602, 1362, 884],
        uGravity: s.gravity,
        uHi: s.hi,
        uLo: s.lo,
        uScroll: s.scroll,
        uStream: s.stream,
        uAlpha: s.alpha
      })
    };
    r.paint(painter);
  }
  liveShadow(r, uView, strength, scale2) {
    const c = r.centre;
    this.progs.shadow.draw({
      uView,
      uTilt: [0, 0, 0, 0],
      uStretch: [1, 1],
      uPose: [c[0], c[1], 1, 0],
      uRect: [c[0] - 300, c[1] - 300, c[0] + 300, c[1] + 300],
      uCell: r.cell,
      uCast: [0, 0, 1, 0],
      uCastStretch: [1, 1],
      uLive: [0.86, 0.56, 0.66, strength],
      uLiveSpin: [r.spin + r.turnBy.x, scale2]
    });
  }
};
export {
  Stage
};
