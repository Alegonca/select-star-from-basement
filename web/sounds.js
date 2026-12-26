// Every sound in the building, made on the spot: no recordings, no real tunes, only oscillators and noise.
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
const LEVEL = { "power": 1.20, "floppy": 0.51, "boot": 1.09, "dream": 1.69, "disk": 1.17, "modem": 1.35, "key": 1.72, "enter": 0.91, "result": 1.36, "error": 1.10, "off": 1.69, "tube": 0.77, "wrong": 0.51, "right": 0.77, "printer": 1.21, "phone": 2.01, "tray": 0.35, "badge": 1.25, "promote": 1.39, "drill": 1.64, "combo": 1.19, "lock": 0.55, "Dazzle Pemberton": 1.81, "Walter Rewind": 0.71, "Kevin Fourthnote": 1.09, "Dolores Fax": 1.18, "Chip Cufflink": 1.58, "The Masked Accountant": 0.79, "Madame Synthia": 0.87, "Gloria Cliffhanger": 1.37, "Lance Moustache": 0.81, "Trixie Highscore": 1.77, "Professor Perm": 0.56, "T.R.A.Y.": 1.99, "ending": 0.92 };
const wood = { type: "triangle", g: .2 }, buzz = { type: "square", g: .06 }, brass = { type: "sawtooth", g: .07, low: 1800, attack: .015 };

export const SOUNDS = {
  // ---------- the machine ----------
  power: (b) => { b.tick(0, .5, 900); b.thud(.01, .35, 90); b.tone(.05, .9, 46, { type: "sawtooth", g: .07, to: 60, low: 300, attack: .2, release: .5 }); b.tone(.06, .7, 700, { type: "sine", g: .012, to: 7800, attack: .3, release: .4 }); b.noise(.08, 1.1, { g: .035, f: 500, q: .5, attack: .5, release: .5 }); b.noise(.35, .12, { g: .06, f: 3800, to: 1200 }); b.tone(1.25, .11, 988, { g: .06, fade: false }); },
  floppy: (b) => {
    b.noise(0, 2.1, { g: .03, f: 240, q: .8, attack: .25, release: .25, fade: false }); b.tone(0, 2.1, 100, { type: "triangle", g: .03, attack: .25, release: .2, fade: false });
    b.thud(.02, .22, 200); b.tick(.05, .25, 1500);
    let t = .32; for (const [n, gap] of [[7, .021], [1, .16], [1, .16], [3, .021], [1, .2], [9, .018], [1, .12], [2, .05]]) for (let i = 0; i < n; i++) { b.tone(t, .009, n > 2 ? 190 : 118, { g: .075, release: .006 }); b.tick(t, .16, n > 2 ? 1400 : 900); t += gap; if (i === n - 1) t += .07; }
  },
  boot: (b) => { b.line(0, 200, "D5 .5, A5 .5, F#5 .5, B5 1.4", { ...buzz, g: .055 }); b.line(0, 200, "D4 1.5, G4 1.4", { ...wood, g: .13 }); },
  dream: (b) => {     // the other start: warm, slow, and a little homesick
    const pad = { type: "sawtooth", g: .022, low: 900, attack: 1.1, release: 1.7, fade: false, vib: .003, rate: 4.2, hold: 1 };
    for (const [n, off] of [["F3", 1], ["F3", 1.004], ["C4", 1], ["E4", .997], ["G4", 1.003], ["B4", 1]]) b.tone(0, 2.3, hz(n) * off, pad);
    b.tone(0, 2.2, "F2", { type: "sine", g: .1, attack: .7, release: 1.6 });
    for (const [at, n, g] of [[.35, "B5", .07], [.8, "G5", .08], [1.1, "E6", .06], [1.75, "A5", .08], [2.3, "C6", .055]]) { b.ding(at, hz(n), g, 1.5); b.ding(at + .27, hz(n), g * .35, 1.2); b.ding(at + .54, hz(n), g * .14, 1); }
    b.noise(.2, 2.2, { g: .012, f: 3000, to: 7000, q: .6, attack: 1.2, release: 1.2 });
  },
  disk: (b) => { b.tone(0, .85, 178, { type: "triangle", g: .02, attack: .1, release: .15, fade: false }); let t = .03; for (let i = 0; i < 17; i++) { b.noise(t, .007, { g: b.chance(.1, .24), f: b.chance(500, 1300), q: 2.2, release: .014 }); b.tone(t, .008, b.chance(90, 150), { type: "sine", g: .1, release: .012 }); t += Math.random() < .3 ? b.chance(.07, .14) : b.chance(.017, .034); } },
  modem: (b) => {
    b.tone(0, .22, 350, { type: "sine", g: .06, fade: false }); b.tone(0, .22, 440, { type: "sine", g: .06, fade: false });
    [[697, 1336], [852, 1209], [770, 1477], [941, 1336], [697, 1209]].forEach((d, i) => d.forEach((f) => b.tone(.3 + i * .095, .055, f, { type: "sine", g: .06, fade: false })));
    b.tone(.95, .32, 2140, { type: "sine", g: .055, fade: false }); b.tone(1.3, .26, 1230, { type: "sine", g: .07, fade: false }); b.tone(1.34, .22, 2310, { type: "sine", g: .04, fade: false });
    for (let i = 0; i < 16; i++) b.tone(1.62 + i * .022, .02, i % 2 ? 1650 : 980, { type: "triangle", g: .07, release: .003 });
    b.noise(2, .55, { g: .1, f: 1700, q: .6, fade: false }); b.tone(2, .55, 1800, { g: .02, fade: false, vib: .12, rate: 31 }); b.noise(2.3, .12, { g: .1, f: 2900, q: 3 }); b.ding(2.72, 1318, .1, .5);
  },
  key: (b) => { const p = b.chance(.92, 1.1); b.noise(0, .005, { g: .13, f: 2300 * p, q: 1.2, release: .012 }); b.tone(.002, .012, 210 * p, { type: "sine", g: .07, release: .02 }); },
  enter: (b) => { b.noise(0, .008, { g: .17, f: 1500, q: 1, release: .02 }); b.tone(.002, .02, 135, { type: "sine", g: .14, release: .04 }); b.noise(.055, .004, { g: .06, f: 2700, release: .012 }); },
  result: (b) => { for (let i = 0; i < 4; i++) b.noise(i * .034, .014, { g: .05 + i * .008, f: 1700 + i * 260, q: 2, release: .012 }); b.tone(.16, .03, 1320, { type: "sine", g: .05, release: .06 }); },
  error: (b) => { b.tone(0, .1, 196, { g: .055, fade: false, low: 1400 }); b.tone(.13, .24, 185, { g: .055, fade: false, low: 1400 }); b.tone(.13, .24, 196, { g: .04, fade: false, low: 1400 }); },
  off: (b) => { b.line(0, 210, "B4 .5, G4 .5, D4 1", { ...buzz, g: .045 }); b.tick(.68, .5, 800); b.thud(.68, .25, 100); b.tone(.7, .45, 5200, { type: "sine", g: .02, to: 60, release: .1 }); b.noise(.7, .28, { g: .035, f: 5000, to: 200 }); },

  // ---------- the desk ----------
  tube: (b) => { b.tick(0, .3, 1100); b.noise(.05, .42, { g: .3, f: 260, to: 2100, q: 1.1, attack: .05, release: .16 }); b.tone(.05, .16, 150, { type: "sine", g: .28, to: 70 }); let t = .5; for (let i = 0; i < 9; i++) { b.noise(t, .01, { g: .11 * (1 - i / 11), f: b.chance(700, 1500), q: 3, release: .025 }); t += b.chance(.06, .16); } },
  wrong: (b) => { b.noise(0, .1, { g: .1, f: 1500, to: 400, q: 1 }); b.thud(.1, .5, 105); b.thud(.42, .4, 170); b.tick(.42, .3, 700); b.tone(.56, .13, "E3", { ...buzz, g: .06, low: 1500 }); b.tone(.72, .3, "Bb2", { ...buzz, g: .07, low: 1300, to: 108 }); },
  right: (b) => { b.noise(0, .1, { g: .08, f: 500, to: 1700, q: 1 }); b.ding(.1, 1568, .2, 1.2); b.line(.28, 260, "G4 .5, B4 .5, E5 .5, D5 .5, G5 1.6", { ...buzz, g: .06 }); b.line(.28, 260, "G3 1, C4 1, G3+B3 1.6", { ...wood, g: .12 }); },
  printer: (b) => {
    let t = 0; for (const width of [.52, .3, .58, .2]) {
      for (let x = 0; x < width; x += .0165) if (Math.random() > .16) { b.noise(t + x, .005, { g: .11, f: b.chance(2500, 3300), q: 1.6, release: .006 }); b.tone(t + x, .005, 410, { g: .02, release: .005 }); }
      t += width; b.noise(t + .02, .085, { g: .06, f: 900, to: 1900, q: 2 }); b.tick(t + .12, .22, 1000); t += .16;
    }
    b.noise(t, .24, { g: .16, f: 1200, to: 5200, q: .7, attack: .06, release: .03 });
  },
  phone: (b) => { for (const at of [0, .42]) for (let i = 0; i < 12; i++) b.tone(at + i * .025, .02, i % 2 ? 870 : 690, { type: "triangle", g: .11, release: .012 }); b.tick(.98, .3, 1200); b.tone(1.02, .05, 300, { type: "sine", g: .05 }); },
  tray: (b) => { b.noise(0, .2, { g: .1, f: 700, to: 1500, q: 1.5, attack: .04 }); b.thud(.2, .3, 180); b.noise(.32, .09, { g: .07, f: 4200, q: .7, attack: .02 }); },
  badge: (b) => { b.tick(0, .3, 3200); b.ding(.03, 2093, .1, .6); b.line(.08, 240, "E5 .5, A5 .5, C#6 .5, B5 1.2", { ...buzz, g: .045 }); },
  promote: (b) => { b.ding(0, 1175, .16, .8); b.tone(.18, 1.35, 62, { type: "sawtooth", g: .09, to: 124, low: 420, attack: .15, release: .2 }); for (let i = 0; i < 4; i++) b.tick(.45 + i * .28, .12, 800); b.ding(1.62, 1568, .16, .9); b.noise(1.72, .3, { g: .09, f: 400, to: 1100, q: .8, attack: .1, release: .1 }); b.line(1.95, 190, "C5 .5, C5 .25, E5 .75, D5 .5, A5 .5, G5 1.5", { ...buzz, g: .055 }); b.line(1.95, 190, "C4 .75, F4 .75, D4 .5, F4 .5, G3+E4 1.5", { ...brass, g: .06 }); },

  // ---------- the Training Room ----------
  drill: (b) => { b.noise(0, .035, { g: .1, f: 3000, to: 1800, q: 1.5 }); b.line(.05, 300, "A5 .5, E6 .7", { ...buzz, g: .05 }); },
  combo: (b) => { b.line(0, 340, "D5 .5, F#5 .5, A5 .5, E6 .5, D6 1.3", { ...buzz, g: .05 }); b.line(0, 340, "D4 1, A3 1, D4 1.3", { ...wood, g: .12 }); },
  lock: (b) => { for (let i = 0; i < 4; i++) b.tick(i * .085, .22 + i * .05, 1900 + i * 180); b.thud(.4, .42, 150); b.tick(.41, .45, 1100); b.tone(.55, .5, 230, { type: "sawtooth", g: .018, to: 310, vib: .03, rate: 13, low: 1500, release: .1 }); b.line(1.02, 220, "B4 .5, E5 .5, G#5 1.4", { ...buzz, g: .05 }); },

  // ---------- the regulars ----------
  "Dazzle Pemberton": (b) => { b.line(0, 146, "C3 .5, C4 .5, C3 .5, C4 .5, F3 .5, F4 .5, G3 .5, G4 .5, C4 .6", { type: "sawtooth", g: .07, low: 900, hold: .6 }); b.line(0, 146, "G5 .5, - .25, G5 .25, E5 .5, A5 .5, - .25, A5 .25, C6 .5, B5 .5, D6 .5, C6 .7", { ...buzz, g: .05, hold: .6 }); for (let i = 0; i < 9; i++) { b.noise((i + .5) * 30 / 146 * 1, .012, { g: .05, f: 8000, type: "highpass", release: .02 }); if (i % 2 && i < 5) b.noise(i * 60 / 146, .05, { g: .12, f: 1800, release: .05 }); } },
  "Walter Rewind": (b) => { let t = 0; for (const [n, d] of [["C4", .42], ["E4", .2], ["D4", .2], ["G4", .34], ["A4", .2], ["F4", .38]]) { b.tone(t, d, n, { type: "triangle", g: .24, attack: d * .95, release: .008, fade: false, vib: .008 }); b.tone(t, d, hz(n) * 2, { g: .025, attack: d * .95, release: .008, fade: false }); t += d + .015; } b.tick(t + .04, .4, 900); for (let i = 0; i < 26; i++) b.tone(t + .1 + i * .026, .018, 500 + i * 62 + (i % 3) * 210, { type: "triangle", g: .07, release: .008 }); b.thud(t + .82, .3, 160); },
  "Kevin Fourthnote": (b) => { for (const [at, n, c] of [[0, "D5", "D3+A3"], [.42, "F5", "Bb2+F3"], [.84, "C5", "C3+G3"]]) { b.tone(at, .34, n, { type: "sawtooth", g: .085, low: 3200, vib: .008, attack: .012, release: .1 }); b.tone(at, .34, hz(n) * 1.007, { type: "sawtooth", g: .06, low: 3200, release: .1 }); b.line(at, 60, c + " .34", { type: "square", g: .035, low: 900 }); b.thud(at, .25, 110); } b.tick(1.26, .2, 2200); b.tone(1.27, .004, 90, { type: "sine", g: .05 }); },
  "Dolores Fax": (b) => { b.tone(0, .34, 1180, { type: "sine", g: .1, fade: false }); b.tone(.42, .3, 1960, { type: "sine", g: .07, fade: false }); for (let i = 0; i < 22; i++) b.tone(.78 + i * .024, .02, [1320, 1760, 1480, 2090, 1180][(i * 3) % 5], { type: "triangle", g: .08, release: .004 }); b.line(1.36, 230, "E5 .5, B4 .5, C5 .5, F#4 1", { type: "triangle", g: .14 }); b.noise(1.62, .7, { g: .05, f: 1000, q: 4, attack: .1 }); b.noise(2.36, .09, { g: .22, f: 900, to: 260, q: 2.5 }); },
  "Chip Cufflink": (b) => { for (const at of [0, .22]) for (let i = 0; i < 7; i++) b.tone(at + i * .022, .018, i % 2 ? 1240 : 980, { g: .04, release: .006 }); b.line(.52, 168, "A3 .5, C4 .25, D4 .5, F4 .25, E4 .5, A4 1", { ...brass, g: .11, hold: .7 }); b.line(.52, 168, "- .5, E5 .25, - .5, A5 .25, G5 .5, C#6 1", { ...buzz, g: .04, hold: .6 }); b.ding(1.66, 2350, .09, .4); for (const at of [2.05, 2.25]) b.tone(at, .05, 660, { type: "sine", g: .07, to: 520 }); },
  "The Masked Accountant": (b) => { b.ding(0, 830, .24, .5); b.ding(.24, 830, .24, .9); b.line(.6, 112, "E2 .5, E2 .5, G2 .5, F2 .5, Bb2 1, E2 1", { type: "sawtooth", g: .17, low: 700, hold: .75, attack: .01 }); for (const at of [.6, 1.136, 1.67, 2.2]) b.thud(at, .42, 95); b.noise(2.76, .06, { g: .12, f: 2600 }); b.thud(2.8, .5, 80); b.ding(2.98, 2637, .13, .6); },
  "Madame Synthia": (b) => { const how = { type: "sine", g: .12, vib: .014, rate: 5, release: .25, hold: .95 }; b.line(0, 150, "C5 .5, D5 .5, F#5 .5, G#5 .5, Bb5 .5, E6 1.5", how); b.line(.05, 150, "C4 1.5, D4 1.5, G#3+C4 1.6", { ...how, g: .07 }); let t = 1.75; for (const f of [1050, 1180, 940, 1320, 1050, 1410, 880, 1580]) { b.tone(t, .035, f, { g: .035, fade: false }); t += .075; } b.tone(t + .06, .22, 1050, { g: .035, fade: false }); },
  "Gloria Cliffhanger": (b) => { const organ = { type: "square", g: .032, low: 1700, vib: .009, rate: 6.5, attack: .02, release: .12, fade: false, hold: .9 }; b.line(0, 84, "D4+F4+A4 .5, D4+F4+Bb4 .5, E4+G4+C#5 .5, F4+Ab4+B4+D5 1.9", organ); b.line(0, 84, "D3 .5, G2 .5, A2 .5, G#2 1.9", { type: "sawtooth", g: .09, low: 500, attack: .02, fade: false, hold: .9 }); for (let i = 0; i < 16; i++) b.noise(1.12 + i * .045, .015, { g: .02 + i * .004, f: 260, q: 1, release: .03 }); },
  "Lance Moustache": (b) => { b.line(0, 104, "E2 .75, G2 .25, A2 .5, Bb2 .25, A2 .25, D2 .5, E2 1", { type: "triangle", g: .3, hold: .7 }); const w = { type: "sawtooth", g: .06, hold: .45 }; b.line(0, 104, "- .5, B3+D4+G4 .25, B3+D4+G4 .25, - .5, B3+D4+G4 .25, - .25, C4+E4+A4 .5, B3+D4+F#4 1", { ...w, wah: [500, 3000] }); for (let i = 0; i < 7; i++) b.noise(i * .2885, .012, { g: i % 2 ? .07 : .04, type: "highpass", f: 7000, release: .03 }); b.tone(2.05, .3, 640, { type: "sine", g: .06, to: 380, vib: .02, release: .08 }); },
  "Trixie Highscore": (b) => { b.line(0, 480, "A5 .5, E5 .5, B5 .5, F#5 .5, C#6 .5, G#5 .5, E6 .5, B5 .5, F#6 1", { ...buzz, g: .05 }); for (let i = 0; i < 14; i++) b.tone(.72 + i * .045, .022, 620 + i * 44, { g: .04, release: .008 }); for (const at of [1.42, 1.57, 1.72]) { b.tone(at, .09, 1109, { g: .045, fade: false }); b.tone(at, .09, 1661, { g: .03, fade: false }); } b.tone(1.92, .35, 1480, { g: .045, vib: .03, rate: 14, release: .1 }); },
  "Professor Perm": (b) => { for (const at of [0, .16, .27]) { b.noise(at, .07, { g: .16, type: "highpass", f: 3200, release: .03 }); b.tone(at, .07, 120, { type: "sawtooth", g: .07, to: 900 }); } let t = .45; for (let i = 0; i < 10; i++) { b.tone(t, .06, i % 2 ? 233 : 311, { type: "triangle", g: .17, to: i % 2 ? 311 : 233 }); b.tick(t, .16, 900 + i * 130); t += .15 - i * .009; } b.line(t + .02, 260, "C5 .5, G#5 .5, E5 .5", { ...buzz, g: .05 }); b.tone(t + .42, .55, 170, { type: "triangle", g: .26, to: 260, vib: .28, rate: 15, release: .2 }); },
  "T.R.A.Y.": (b) => { b.tone(0, .55, 84, { type: "sawtooth", g: .06, low: 420, vib: .03, rate: 11, attack: .08, release: .08 }); b.tone(.62, .12, 440, { g: .05, fade: false }); b.tone(.8, .12, 440, { g: .05, fade: false }); b.tone(.98, .12, 440, { g: .05, fade: false }); b.tone(1.16, .24, 349, { g: .05, fade: false }); b.noise(1.55, .75, { g: .11, f: 850, to: 1350, q: 2.2, attack: .08, release: .06, fade: false }); for (const at of [2.45, 2.72, 3.08]) b.tone(at, .03, 1050, { type: "sine", g: .14, to: 520, release: .03 }); b.tone(3.3, .1, 440, { g: .045, fade: false }); b.tone(3.44, .22, 415, { g: .045, fade: false }); },

  // ---------- the end ----------
  ending: (b) => {
    for (let i = 0; i < 18; i++) b.noise(i * .036, .012, { g: .03 + i * .006, f: 1900, q: .7, release: .02 });
    const top = "G4 .75, B4 .25, D5 1, C5 .5, E5 .5, A5 1, F#5 .75, G5 .25, B5 1, A5 .5, D5 .5, G5 2.6", mid = "D4 1, G4 1, E4 1, C5 1, A4 1, D5 1, C5 .5, F#4 .5, B4 2.6", low = "G2 1, G3 1, C3 1, A2 1, D3 1, B2 1, C3 .5, D3 .5, G2+G3 2.6";
    b.line(.68, 138, top, { ...buzz, g: .055, vib: .004 }); b.line(.68, 138, mid, { ...brass, g: .06 }); b.line(.68, 138, low, { ...wood, g: .2 });
    for (const beat of [0, 2, 4, 6, 7]) b.thud(.68 + beat * 60 / 138, .4, 100);
    b.noise(.68 + 7 * 60 / 138, .05, { g: .13, type: "highpass", f: 5000, release: 1.1 }); b.ding(5.1, 1568, .15, 1.2); b.tick(5.1, .3, 1300);
  },
};

// Plays one thing at a time: a new sound hushes the last, or waits for it. Key clicks go on top of anything.
export class Desk {
  constructor(ctx, out = ctx.destination) {
    this.ctx = ctx; this.out = ctx.createGain(); this.out.gain.value = .9; this.now = []; this.until = 0;
    const squeeze = ctx.createDynamicsCompressor(); squeeze.threshold.value = -9; squeeze.ratio.value = 6; squeeze.attack.value = .003; squeeze.release.value = .12;
    this.out.connect(squeeze).connect(out);
  }
  volume(v) { this.out.gain.value = v; }
  hush() {
    const t = this.ctx.currentTime;
    for (const bus of this.now) { const g = bus.gain; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0, t + .04); }
    this.now = []; this.until = t;
  }
  /** Plays a sound by name, at once or (after = true) when the ones before it have ended. Returns the seconds until its end. */
  play(name, after = false) {
    if (!SOUNDS[name]) return 0;
    const click = name === "key" || name === "enter", t = this.ctx.currentTime;
    if (!click && !after) this.hush();
    const wait = after ? Math.max(0, this.until - t) : 0;
    const bus = this.ctx.createGain(); bus.gain.value = LEVEL[name] ?? 1; bus.connect(this.out);
    const b = bench(this.ctx, bus, t + .015 + wait);
    SOUNDS[name](b);
    const end = wait + b.length();
    if (!click) { this.now.push(bus); this.until = t + end; }
    setTimeout(() => { bus.disconnect(); this.now = this.now.filter((x) => x !== bus); }, (end + .5) * 1000);
    return end;
  }
}
