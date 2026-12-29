// Plays the recorded button presses in button-sounds.js. Each file holds several takes: a press at 1.0 s, 2.0 s ... and its release 0.2 s later.
let ctx, takes = {}, last = {}, on = true; try { on = localStorage.getItem('home-clicks') !== 'off'; } catch { }
export const sound = { get on() { return on; }, set on(v) { on = v; try { localStorage.setItem('home-clicks', v ? 'on' : 'off'); } catch { } }, played: [], get ready() { return Object.entries(takes).map(([n, s]) => n + ' ' + Math.round(s.lag * 1000)); } };
// MP3 adds a little silence at the front; find where the presses really begin so they land on the finger
function lag(b, n) { const d = b.getChannelData(0), r = b.sampleRate, at = []; for (let k = 1; k <= n; k++) { const s = d.subarray(k * r | 0, (k + .08) * r | 0); let m = 0, i = 0; for (const v of s) m = Math.max(m, Math.abs(v)); while (i < s.length && Math.abs(s[i]) < m * .1) i++; at.push(i / r); } return Math.max(0, Math.min(...at) - .001); }
export async function load() {
  try {
    const { default: files } = await import('./button-sounds.js'); ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' });
    await Promise.all(Object.entries(files).map(async ([name, [n, gain, data]]) => { const buffer = await ctx.decodeAudioData(Uint8Array.from(atob(data), c => c.charCodeAt(0)).buffer); takes[name] = { n, gain, buffer, lag: lag(buffer, n) }; }));
  } catch (e) { console.warn('No button sounds', e); }
}
function play(name, up, loud) {
  const s = takes[name]; if (!on || !s) return; if (ctx.state !== 'running') ctx.resume();
  let k = Math.floor(Math.random() * s.n); if (k === last[name + up]) k = (k + 1) % s.n; last[name + up] = k; // never the same take twice running
  const n = ctx.createBufferSource(), g = ctx.createGain(), len = up ? .79 : .19, t = ctx.currentTime; n.buffer = s.buffer; g.gain.setValueAtTime(s.gain * loud, t); g.gain.setValueAtTime(s.gain * loud, t + len - .02); g.gain.linearRampToValueAtTime(0, t + len); n.connect(g).connect(ctx.destination); n.start(t, 1 + k + (up ? .2 : 0) + s.lag, len);
  sound.played.push(name + (up ? ' up' : ' down')); if (sound.played.length > 40) sound.played.shift();
}
export const press = (name, loud = .4) => play(name, false, loud), release = (name, loud = .4) => play(name, true, loud);
export const tap = (name, loud) => { press(name, loud); setTimeout(release, 90, name, loud); };
// a knob: one notch each time a dragged slider passes a tooth
export const ratchet = (input, teeth) => { let was = -1, at = 0; input.addEventListener('input', () => { const k = Math.floor((input.value - input.min) / (input.max - input.min) * teeth), now = performance.now(); if (k !== was) { if (was >= 0 && now - at > 45) { press('hi75-knob', .16); at = now; } was = k; } }); };
