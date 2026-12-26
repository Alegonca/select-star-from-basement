// The sounds of the building, all made on the spot: no recordings and no real tunes. The small electronic ones are here;
// the machines, most of the regulars and the ending are in foley.js.
import { FOLEY, FRESH, RATE, draw } from "./foley.js";

const STEP = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const hz = (n) => { const [, l, s, o] = /^([A-G])([#b]?)(\d)$/.exec(n); return 440 * 2 ** ((STEP[l] + (s === "#") - (s === "b") + 12 * o - 57) / 12); };

function bench(ctx, out, t0) {
  let end = t0;
  const until = (t) => { end = Math.max(end, t); };
  const chance = (a, b) => a + Math.random() * (b - a);
  // one note: at (seconds), for (seconds), pitch, and how it is played
  function tone(at, dur, pitch, { type = "square", g = .1, to, attack = .004, release = .03, vib = 0, rate = 6, fade = true, low, wah } = {}) {
    const t = t0 + at, f = typeof pitch === "string" ? hz(pitch) : pitch;
    const o = ctx.createOscillator(), v = ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t);
    if (to) o.frequency.exponentialRampToValueAtTime(typeof to === "string" ? hz(to) : to, t + dur);
    if (vib) { const l = ctx.createOscillator(), a = ctx.createGain(); l.frequency.value = rate; a.gain.value = f * vib; l.connect(a).connect(o.frequency); l.start(t); l.stop(t + dur + release); }
    v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + Math.min(attack, dur));
    if (fade) v.gain.linearRampToValueAtTime(g * .55, t + dur); else v.gain.setValueAtTime(g, t + dur);
    v.gain.linearRampToValueAtTime(0, t + dur + release);
    let last = o;
    if (low || wah) { const q = ctx.createBiquadFilter(); q.type = "lowpass"; q.frequency.setValueAtTime(low || wah[0], t); if (wah) { q.Q.value = 7; q.frequency.exponentialRampToValueAtTime(wah[1], t + dur * .4); q.frequency.exponentialRampToValueAtTime(wah[0], t + dur); } last = o.connect(q); }
    last.connect(v).connect(out); o.start(t); o.stop(t + dur + release + .01); until(t + dur + release);
  }
  let hiss = null;
  function noise(at, dur, { g = .1, type = "bandpass", f = 1500, to, q = 1, attack = .002, release = .02, fade = true } = {}) {
    if (!hiss) { hiss = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate); const d = hiss.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    const t = t0 + at, s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), v = ctx.createGain();
    s.buffer = hiss; s.loop = true; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); if (to) b.frequency.exponentialRampToValueAtTime(to, t + dur);
    v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + Math.min(attack, dur)); if (fade) v.gain.linearRampToValueAtTime(g * .3, t + dur); else v.gain.setValueAtTime(g, t + dur);
    v.gain.linearRampToValueAtTime(0, t + dur + release);
    s.connect(b).connect(v).connect(out); s.start(t, Math.random()); s.stop(t + dur + release + .01); until(t + dur + release);
  }
  // a line of music: "G4 1, - .5, B4+D5 2" is a note and its length in beats, a rest, a chord
  function line(at, bpm, score, how = {}) {
    let t = at;
    for (const bit of score.split(",")) {
      const [names, beats] = bit.trim().split(/\s+/), d = beats * 60 / bpm;
      if (names !== "-") for (const n of names.split("+")) tone(t, d * (how.hold ?? .82), n, how);
      t += d;
    }
    return t;
  }
  const tick = (at, g = .12, f = 2600) => noise(at, .006, { g, f, q: 1.5, release: .012 });
  const thud = (at, g = .3, f = 130) => { tone(at, .09, f, { type: "sine", g, to: f * .45, release: .06 }); noise(at, .02, { g: g * .5, f: 500, release: .03 }); };
  const ding = (at, f = 1760, g = .12, long = .9) => { tone(at, .02, f, { type: "sine", g, release: long }); tone(at, .02, f * 2.76, { type: "sine", g: g * .35, release: long * .45 }); };
  return { tone, noise, line, tick, thud, ding, chance, length: () => end - t0 };
}

// how loud each one is, set from measurements so that none jumps out
const LEVEL = { "key": 1.71, "enter": 0.90, "result": 1.36, "error": 1.10, "Dazzle Pemberton": 1.81, "Kevin Fourthnote": 1.09, "Madame Synthia": 0.87, "Gloria Cliffhanger": 1.37, "power": 0.87, "floppy": 0.95, "disk": 0.22, "modem": 0.43, "off": 0.75, "tube": 1.04, "printer": 0.54, "phone": 0.41, "drawer": 0.97, "cabinet": 0.75, "stamp": 0.33, "capsule": 0.33, "Walter Rewind": 0.34, "Dolores Fax": 0.40, "Chip Cufflink": 0.40, "The Masked Accountant": 0.30, "Lance Moustache": 0.32, "Trixie Highscore": 0.32, "Professor Perm": 0.60, "T.R.A.Y.": 0.38, "ending": 0.44 };
const wood = { type: "triangle", g: .2 }, buzz = { type: "square", g: .06 }, brass = { type: "sawtooth", g: .07, low: 1800, attack: .015 };

const TURNS = { tray: ["drawer", "cabinet"] };      // two sounds for one thing, taking turns

export const SOUNDS = {
  key: (b) => { const p = b.chance(.92, 1.1); b.noise(0, .005, { g: .13, f: 2300 * p, q: 1.2, release: .012 }); b.tone(.002, .012, 210 * p, { type: "sine", g: .07, release: .02 }); },
  enter: (b) => { b.noise(0, .008, { g: .17, f: 1500, q: 1, release: .02 }); b.tone(.002, .02, 135, { type: "sine", g: .14, release: .04 }); b.noise(.055, .004, { g: .06, f: 2700, release: .012 }); },
  result: (b) => { for (let i = 0; i < 4; i++) b.noise(i * .034, .014, { g: .05 + i * .008, f: 1700 + i * 260, q: 2, release: .012 }); b.tone(.16, .03, 1320, { type: "sine", g: .05, release: .06 }); },
  error: (b) => { b.tone(0, .1, 196, { g: .055, fade: false, low: 1400 }); b.tone(.13, .24, 185, { g: .055, fade: false, low: 1400 }); b.tone(.13, .24, 196, { g: .04, fade: false, low: 1400 }); },
  "Dazzle Pemberton": (b) => { b.line(0, 146, "C3 .5, C4 .5, C3 .5, C4 .5, F3 .5, F4 .5, G3 .5, G4 .5, C4 .6", { type: "sawtooth", g: .07, low: 900, hold: .6 }); b.line(0, 146, "G5 .5, - .25, G5 .25, E5 .5, A5 .5, - .25, A5 .25, C6 .5, B5 .5, D6 .5, C6 .7", { ...buzz, g: .05, hold: .6 }); for (let i = 0; i < 9; i++) { b.noise((i + .5) * 30 / 146 * 1, .012, { g: .05, f: 8000, type: "highpass", release: .02 }); if (i % 2 && i < 5) b.noise(i * 60 / 146, .05, { g: .12, f: 1800, release: .05 }); } },
  "Kevin Fourthnote": (b) => { for (const [at, n, c] of [[0, "D5", "D3+A3"], [.42, "F5", "Bb2+F3"], [.84, "C5", "C3+G3"]]) { b.tone(at, .34, n, { type: "sawtooth", g: .085, low: 3200, vib: .008, attack: .012, release: .1 }); b.tone(at, .34, hz(n) * 1.007, { type: "sawtooth", g: .06, low: 3200, release: .1 }); b.line(at, 60, c + " .34", { type: "square", g: .035, low: 900 }); b.thud(at, .25, 110); } b.tick(1.26, .2, 2200); b.tone(1.27, .004, 90, { type: "sine", g: .05 }); },
  "Madame Synthia": (b) => { const how = { type: "sine", g: .12, vib: .014, rate: 5, release: .25, hold: .95 }; b.line(0, 150, "C5 .5, D5 .5, F#5 .5, G#5 .5, Bb5 .5, E6 1.5", how); b.line(.05, 150, "C4 1.5, D4 1.5, G#3+C4 1.6", { ...how, g: .07 }); let t = 1.75; for (const f of [1050, 1180, 940, 1320, 1050, 1410, 880, 1580]) { b.tone(t, .035, f, { g: .035, fade: false }); t += .075; } b.tone(t + .06, .22, 1050, { g: .035, fade: false }); },
  "Gloria Cliffhanger": (b) => { const organ = { type: "square", g: .032, low: 1700, vib: .009, rate: 6.5, attack: .02, release: .12, fade: false, hold: .9 }; b.line(0, 84, "D4+F4+A4 .5, D4+F4+Bb4 .5, E4+G4+C#5 .5, F4+Ab4+B4+D5 1.9", organ); b.line(0, 84, "D3 .5, G2 .5, A2 .5, G#2 1.9", { type: "sawtooth", g: .09, low: 500, attack: .02, fade: false, hold: .9 }); for (let i = 0; i < 16; i++) b.noise(1.12 + i * .045, .015, { g: .02 + i * .004, f: 260, q: 1, release: .03 }); },
};

// Plays one thing at a time: a new sound hushes the last, waits for it, or goes on top. Key clicks always go on top.
export class Desk {
  constructor(ctx, out = ctx.destination) {
    this.ctx = ctx; this.out = ctx.createGain(); this.out.gain.value = .9; this.now = []; this.until = 0;
    const squeeze = ctx.createDynamicsCompressor(); squeeze.threshold.value = -9; squeeze.ratio.value = 6; squeeze.attack.value = .003; squeeze.release.value = .12;
    this.out.connect(squeeze).connect(out);
    this.drawn = {};
    try { const w = new Worker(new URL("./foley.js", import.meta.url), { type: "module" }); w.onmessage = (e) => this.film(...e.data); w.onerror = () => w.terminate(); } catch {}
  }
  film(name, x) { const b = this.ctx.createBuffer(1, x.length, RATE); b.copyToChannel(x, 0); return this.drawn[name] = b; }
  volume(v) { this.out.gain.value = v; }
  hush() {
    const t = this.ctx.currentTime;
    for (const bus of this.now) { const g = bus.gain; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0, t + .04); }
    this.now = []; this.until = t;
  }
  /** Plays a sound by name: at once, when the ones before it have ended (after = true), or over them (after = "over"). Returns the seconds until its end. */
  play(name, after = false) {
    if (TURNS[name]) name = TURNS[name].reverse()[1];
    if (!SOUNDS[name] && !FOLEY[name]) return 0;
    const click = name === "key" || name === "enter", t = this.ctx.currentTime;
    if (!click && !after) this.hush();
    const wait = after === true ? Math.max(0, this.until - t) : 0;
    const bus = this.ctx.createGain(); bus.gain.value = LEVEL[name] ?? 1; bus.connect(this.out);
    let end;
    if (FOLEY[name]) {
      const s = this.ctx.createBufferSource(); s.buffer = !FRESH.has(name) && this.drawn[name] || this.film(name, draw(name));
      s.connect(bus); s.start(this.ctx.currentTime + .015 + wait); end = wait + s.buffer.duration;
    } else { const b = bench(this.ctx, bus, t + .015 + wait); SOUNDS[name](b); end = wait + b.length(); }
    if (!click) { this.now.push(bus); this.until = Math.max(this.until, t + end); }
    setTimeout(() => { bus.disconnect(); this.now = this.now.filter((x) => x !== bus); }, (end + .5) * 1000);
    return end;
  }
}
