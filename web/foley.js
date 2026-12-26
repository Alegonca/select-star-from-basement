// The noises of the building, worked out sample by sample: struck metal, motors, paper, strings and a voice or two.
// Nothing is recorded and no tune is borrowed. Each sound is drawn once into a buffer and then played like a tape.
export const RATE = 44100;
const TAU = Math.PI * 2;
const STEP = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
export const note = (n) => { const [, l, s, o] = /^([A-G])([#b]?)(\d)$/.exec(n); return 440 * 2 ** ((STEP[l] + (s === "#") - (s === "b") + 12 * o - 57) / 12); };
const at = (v, t) => (typeof v === "function" ? v(t) : v);
const between = (points) => (t) => { let i = 0; while (i < points.length - 1 && points[i + 1][0] <= t) i++; const [a, x] = points[i], [b, y] = points[Math.min(i + 1, points.length - 1)]; return b > a ? x + (y - x) * Math.min(1, Math.max(0, (t - a) / (b - a))) : y; };

// what things are made of: [pitch, seconds to die away, share]
const STUFF = {
  plastic: [[310, .05, 1], [720, .04, .7], [1480, .028, .5], [2900, .016, .35]],
  bakelite: [[430, .06, 1], [980, .05, .7], [1710, .04, .55], [3100, .02, .3]],
  steel: [[118, .4, .9], [203, .34, .8], [341, .3, .6], [557, .26, .5], [893, .22, .4], [1430, .16, .3], [2310, .1, .2]],
  latch: [[1250, .06, .6], [2480, .07, .7], [3910, .055, .5], [5600, .03, .3]],
  wood: [[140, .1, 1], [290, .08, .6], [610, .05, .4], [1150, .03, .2]],
  canvas: [[58, .28, 1], [93, .2, .7], [151, .14, .4], [260, .08, .3]],
  brass: [[640, .13, .8], [1370, .12, .7], [2210, .09, .5], [3480, .06, .3]],
  gong: [[1, 1.3, 1], [2.02, .9, .55], [2.74, .8, .7], [4.1, .45, .4], [5.43, .3, .3], [6.9, .18, .2]],
  cup: [[2140, .5, 1], [3890, .35, .6], [5730, .2, .5], [7400, .12, .3]],
};

class Reel {
  constructor(seconds, seed = 1) { this.x = new Float32Array(Math.ceil(seconds * RATE)); this.s = seed * 7919 + 13; }
  rnd(a = 0, b = 1) { this.s = (this.s * 1103515245 + 12345) & 0x7fffffff; return a + (b - a) * ((this.s >> 8) & 0xffff) / 0xffff; }
  mix(other, t = 0, g = 1) { const o = Math.round(t * RATE), n = Math.min(other.x.length, this.x.length - o); for (let i = 0; i < n; i++) this.x[o + i] += other.x[i] * g; return this; }
  ring(t, f, fall, g) {           // one mode of a struck thing
    const w = TAU * f / RATE, r = Math.exp(-6.9 / (fall * RATE)), c = 2 * r * Math.cos(w), q = r * r, o = Math.round(t * RATE), n = Math.min(Math.ceil(fall * RATE * 1.1), this.x.length - o);
    if (f > RATE * .45) return; let a = 0, b = -g * Math.sin(w);
    for (let i = 0; i < n; i++) { const y = c * a - q * b; if (o + i >= 0) this.x[o + i] += y; b = a; a = y; }
  }
  hit(t, stuff, g = .3, pitch = 1, rough = .4) {
    for (const [f, fall, share] of STUFF[stuff]) this.ring(t + this.rnd(0, .0012), f * pitch * this.rnd(.985, 1.015), fall * this.rnd(.85, 1.15), g * share * this.rnd(.7, 1.1) * .5);
    if (rough) this.air(t, .012, { g: (u) => g * rough * Math.exp(-u * 420), f: 2600 * pitch, q: .6 });
  }
  air(t, dur, { g = .1, f = 1500, q = 1, kind = "band" } = {}) {      // noise through a moving filter
    const o = Math.round(t * RATE), n = Math.min(Math.round(dur * RATE), this.x.length - o); let lo = 0, ba = 0, k = 0, amp = 0, d = 1 / q;
    for (let i = 0; i < n; i++) {
      if (!(i & 15)) { const u = i / RATE; k = 2 * Math.sin(Math.PI * Math.min(at(f, u), 7000) / RATE); amp = at(g, u); d = Math.min(1 / q, 1.9 / Math.max(k, .01) - k / 2); }
      const v = this.rnd(-1, 1), hi = v - lo - d * ba; ba += k * hi; lo += k * ba; if (o + i >= 0) this.x[o + i] += amp * (kind === "band" ? ba * d : kind === "low" ? lo : hi);
    }
  }
  wave(t, dur, { f = 220, g = .1, shape = Math.sin } = {}) { const o = Math.round(t * RATE), n = Math.min(Math.round(dur * RATE), this.x.length - o); let p = 0; for (let i = 0; i < n; i++) { const u = i / RATE; p += TAU * at(f, u) / RATE; if (o + i >= 0) this.x[o + i] += at(g, u) * shape(p) * Math.min(1, i / 90, (n - i) / 90); } }
  pluck(t, f, dur, { g = .3, bright = .5, damp = .996, pick = .13 } = {}) {      // a string: noise going round a loop
    const N = Math.max(2, Math.floor(RATE / f - .5)), frac = RATE / f - .5 - N, l = new Float32Array(N), o = Math.round(t * RATE), n = Math.min(Math.round(dur * RATE), this.x.length - o); let last = 0;
    for (let i = 0; i < N; i++) { last += (this.rnd(-1, 1) - last) * bright; l[i] = last; }
    const c = Float32Array.from(l), k = Math.max(1, Math.floor(N * pick)); for (let i = 0; i < N; i++) l[i] = c[i] - c[(i + k) % N];
    let j = 0, ap = 0, before = 0; const e = (1 - frac) / (1 + frac);
    for (let i = 0; i < n; i++) { const y = l[j], z = l[(j + 1) % N], m = damp * (y * .5 + z * .5), v = e * (m - ap) + before; before = m; ap = v; l[j] = v; j = (j + 1) % N; this.x[o + i] += y * g * Math.min(1, (n - i) / 400); }
  }
  bow(t, dur, f, { g = .05, voices = 3, swell = .3, fall = .3, bright = 5, vib = .004 } = {}) {      // strings, or a horn when bright and single
    for (let v = 0; v < voices; v++) { const de = 1 + this.rnd(-.004, .004) * (voices > 1), ph = this.rnd(0, 6), rate = this.rnd(4.8, 5.8);
      this.wave(t, dur, { f: (u) => at(f, u) * de * (1 + vib * Math.min(1, u * 2) * Math.sin(u * TAU * rate + ph)), g: (u) => g / voices * Math.min(1, u / swell) * Math.min(1, (dur - u) / fall), shape: (p) => { let s = 0; for (let h = 1; h <= bright; h++) s += Math.sin(p * h) / h; return s; } }); }
  }
  horn(t, dur, f, { g = .1, blare = 1, swell = .05 } = {}) {      // brass brightens as it gets louder
    let e = 0; this.wave(t, dur, { f: (u) => at(f, u) * (1 - .03 * Math.exp(-u * 45)) * (1 + .004 * Math.sin(u * 34) * Math.min(1, u * 3)), g: (u) => { e = Math.min(1, u / swell) * (.75 + .25 * Math.exp(-u * 5)) * Math.min(1, (dur - u) / .06); return g * e; }, shape: (p) => { let s = 0; for (let h = 1; h <= 9; h++) s += Math.sin(p * h) * Math.exp(-(h - 1) * (.75 - .5 * e * blare)); return s * .5; } });
  }
  // a throat: a buzz and a hiss through three moving resonances. frames: [t, pitch, F1, F2, F3, voice, hiss, hiss pitch]
  say(t, frames, { g = .3, robot = false, breath = .02, hiss = .22 } = {}) {
    const col = (i) => between(frames.map((k) => [k[0], k[i]])), [p, f1, f2, f3, vo, hs, hp] = [1, 2, 3, 4, 5, 6, 7].map(col), end = frames.at(-1)[0], n = Math.round(end * RATE), o = Math.round(t * RATE), st = [[0, 0], [0, 0], [0, 0], [0, 0]]; let ph = 0, k = [], a = 0, h = 0, F = 100, held = null;
    for (let i = 0; i < n && o + i < this.x.length; i++) {
      if (!(i % 32)) { const u = robot ? Math.floor(i / RATE / .02) * .02 : i / RATE; F = p(u); k = [f1(u), f2(u), f3(u), hp(u)].map((f) => 2 * Math.sin(Math.PI * Math.min(f, 7000) / RATE)); a = vo(u); h = hs(u); }
      ph += F / RATE; if (ph >= 1) ph -= 1; const v = this.rnd(-1, 1), src = a * (Math.exp(-ph * 1400 / F) - F / 1400) * 1.5 + v * breath * a; let y = 0;
      for (let m = 0; m < 4; m++) { const s = st[m], q = m === 3 ? 1.1 : [.11, .08, .07][m], hi = (m === 3 ? v * h : src) - s[0] - q * s[1]; s[1] += k[m] * hi; s[0] += k[m] * s[1]; y += s[1] * [.5, .34, .2, .5][m] * (m === 3 ? hiss : 1); }
      this.x[o + i] += y * g;
    }
  }
  // ---- what is done to the whole tape ----
  through(low, high, drive = 0) { let a = 0, b = 0, c = 0, d = 0; const h = 1 - Math.exp(-TAU * low / RATE), l = 1 - Math.exp(-TAU * high / RATE), x = this.x; for (let i = 0; i < x.length; i++) { a += h * (x[i] - a); let y = x[i] - a; d += h * (y - d); y -= d; if (drive) y = Math.tanh(y * drive) / drive ** .6; b += l * (y - b); c += l * (b - c); x[i] = c; } return this; }
  drive(k) { for (let i = 0; i < this.x.length; i++) this.x[i] = Math.tanh(this.x[i] * k) / Math.sqrt(k); return this; }
  echo(time, back, wet) { const d = Math.round(time * RATE), l = new Float32Array(this.x.length); let m = 0; for (let i = 0; i < l.length; i++) { const e = i >= d ? l[i - d] : 0; m += .35 * (e - m); l[i] = this.x[i] + m * back; } for (let i = d; i < l.length; i++) this.x[i] += l[i - d] * wet; return this; }
  room(size = .5, wet = .2) {
    const x = this.x, out = new Float32Array(x.length);
    for (const ms of [29.7, 37.1, 41.1, 43.7, 31.3]) { const d = Math.round(ms * (.35 + size) * 44.1), l = new Float32Array(d), k = 10 ** (-3 * d / RATE / (.25 + size * 1.7)); let j = 0, m = 0; for (let i = 0; i < x.length; i++) { const y = l[j]; m += .55 * (y - m); l[j] = x[i] + m * k; j = (j + 1) % d; out[i] += y * .25; } }
    for (const d of [221, 556]) { const l = new Float32Array(d); let j = 0; for (let i = 0; i < x.length; i++) { const y = l[j], v = out[i] + y * .6; l[j] = v; out[i] = y - v * .6; j = (j + 1) % d; } }
    for (let i = 0; i < x.length; i++) x[i] += out[i] * wet; return this;
  }
  warp(speed) { const x = this.x, y = new Float32Array(x.length); let p = 0; for (let i = 0; i < y.length; i++) { const j = p | 0; if (j + 1 < x.length) y[i] = x[j] + (x[j + 1] - x[j]) * (p - j); p += Math.max(0, speed(i / RATE)); } this.x = y; return this; }
}

// ---- parts of machines ----
const steps = (r, t, n, gap, g, pitch = 1) => { for (let i = 0; i < n; i++) { r.hit(t, "plastic", g * r.rnd(.7, 1.15), pitch * .62, .5); r.ring(t, 172 * pitch, .03, g * .6); r.ring(t, 1130 * pitch, .012, g * .3); t += gap * r.rnd(.94, 1.06); } return t; };      // the arm of a disk drive
const hum = (r, t, dur, g, f = 50) => { for (const [h, a] of [[1, .5], [2, 1], [3, .3], [4, .45], [6, .2]]) r.wave(t, dur, { f: f * h, g: (u) => g * a * Math.min(1, u * 4, (dur - u) * 6) }); };
const motor = (r, t, dur, f, g, grit = .5) => { let p = 0; r.wave(t, dur, { f: (u) => at(f, u) * (1 + .012 * Math.sin(u * 61) + .008 * Math.sin(u * 23)), g: (u) => at(g, u), shape: (q) => .5 * Math.sin(q) + .32 * Math.sin(2 * q + 1) + .3 * Math.sin(5 * q) + .16 * Math.sin(11 * q) }); r.air(t, dur, { g: (u) => { p = .6 + .4 * Math.sin(u * TAU * at(f, u) / 9); return at(g, u) * grit * p; }, f: (u) => 6 * at(f, u) + 300, q: 1.4 }); };
const crowd = (r, t, dur, g, rise = 1) => { for (const [f, a] of [[420, 1], [760, .9], [1180, .55], [2500, .2]]) r.air(t, dur, { g: (u) => g * a * Math.min(1, u / .35) * Math.min(1, (dur - u) / .5) * (.8 + .2 * Math.sin(u * 17 + f)), f: (u) => f * (1 + .22 * rise * Math.sin(Math.PI * Math.min(1, u / dur))), q: 3.2 }); };
// metal dragged over metal: it sticks, lets go, sticks again, and every slip rings what it is made of
const scrape = (r, t, dur, rate, g, tones, { rough = .5, dry = .012 } = {}) => {
  let u = 0; while (u < dur) { const k = at(g, u) * r.rnd(.45, 1); for (const [f, share] of tones) r.ring(t + u, at(f, u) * r.rnd(.985, 1.015), dry * r.rnd(.7, 1.6), k * share); r.air(t + u, .004, { g: k * rough, f: r.rnd(2200, 5200), q: .8 }); u += 1 / (at(rate, u) * r.rnd(1 - rough * .5, 1 + rough * .5)); }
};
const gong = (r, t, f, g, long = 1) => { for (const [m, fall, share] of STUFF.gong) r.ring(t, f * m * r.rnd(.997, 1.003), fall * long, g * share * .5); r.air(t, .008, { g: g * .5, f: 4200, q: .8 }); };
const snare = (r, t, g) => { r.air(t, .13, { g: (u) => g * Math.exp(-u * 30), f: 2500, q: .5 }); r.ring(t, 186, .09, g * .6); };
const kick = (r, t, g) => r.wave(t, .16, { f: (u) => 48 + 95 * Math.exp(-u * 45), g: (u) => g * Math.exp(-u * 17) });
const hat = (r, t, g, open = 0) => r.air(t, open ? .16 : .04, { g: (u) => g * Math.exp(-u * (open ? 22 : 95)), f: 6900, q: .7, kind: "high" });

export const FOLEY = {
  power: (r = new Reel(2.3, 3)) => {
    r.hit(.01, "bakelite", .75, .7); r.hit(.055, "plastic", .55, .6); r.hit(.075, "steel", .16, 1.1, .1);      // a switch you need a whole finger for
    r.hit(.3, "latch", .16, .7);                                                                              // a relay thinks about it
    r.wave(.32, .6, { f: 100, g: (u) => .2 * Math.exp(-u * 6) * (.6 + .4 * Math.cos(u * 52)), shape: (p) => Math.sin(p) + .5 * Math.sin(2 * p) + .25 * Math.sin(3 * p) });      // the tube shivers
    for (let i = 0; i < 46; i++) r.air(.34 + r.rnd(0, 1) ** 2 * .75, .003, { g: r.rnd(.04, .24), f: r.rnd(2500, 6500), q: 1 });      // static on the glass
    hum(r, .35, 1.9, .012); r.air(.4, 1.85, { g: (u) => .035 * Math.min(1, u / .9) * Math.min(1, (1.85 - u) * 3), f: 420, q: .5 }); r.hit(1.25, "steel", .05, 1.7, .1);
    return r.room(.2, .16);
  },
  floppy: (r = new Reel(4.6, 5)) => {
    r.air(0, .15, { g: .12, f: (u) => 1800 + 5000 * u, q: 1.2 }); scrape(r, .02, .16, 160, .05, [[2300, .6], [3700, .4]]); r.hit(.2, "latch", .4, .8);      // in it goes, not willingly
    // the motor pulls, the disk does not turn, the motor thinks again
    for (const [t, d, top] of [[.32, .75, 74], [1.24, .6, 66], [2.0, 1.15, 82]]) {
      motor(r, t, d, (u) => top * (.35 + .65 * Math.min(1, u * 9)) * (1 - .55 * u / d), (u) => .085 * Math.min(1, u * 30, (d - u) * 25) * (.7 + .3 * Math.sin(u * 95)), .9);
      scrape(r, t + .06, d - .1, (u) => 95 - 62 * u / d, (u) => .1 * (.35 + .65 * u / d), [[(u) => 1450 - 260 * u, .5], [2620, .5], [4150, .35]], { rough: .8, dry: .02 });
      r.hit(t + d, "latch", .5, .62); r.air(t + d, .03, { g: .16, f: 3200, q: 1 });
    }
    r.wave(2.45, .6, { f: (u) => 1240 + 420 * u + 45 * Math.sin(u * 210), g: (u) => .035 * Math.sin(Math.PI * u / .6) * (.6 + .4 * Math.sin(u * 133)), shape: (p) => Math.sin(p) + .5 * Math.sin(2 * p) + .35 * Math.sin(3 * p) });      // plastic, complaining
    for (const t of [3.3, 3.39, 3.48, 3.62]) { r.hit(t, "latch", .34, r.rnd(.75, .95)); scrape(r, t + .01, .045, 240, .07, [[1900, .6], [3300, .4]]); }      // the arm, against something
    r.hit(3.8, "latch", .75, .55); r.air(3.82, .5, { g: (u) => .15 * Math.min(1, u * 20) * Math.exp(-u * 4) * (.55 + .45 * Math.sin(u * TAU * (7 + 9 * u))), f: (u) => 900 + 1500 * u, q: 1 }); motor(r, 3.82, .6, (u) => 60 + 70 * Math.min(1, u * 3), (u) => .05 * Math.min(1, u * 20, (.6 - u) * 5), .5);      // and suddenly it is fine
    return r.through(170, 6500, 1.5).room(.08, .1);
  },
  disk: (r = new Reel(2.1, 8)) => {
    motor(r, 0, 2, 58, (u) => .042 * Math.min(1, u * 9, (2 - u) * 5), .6); r.air(0, 2, { g: (u) => .07 * Math.min(1, u * 6, (2 - u) * 5) * Math.max(0, Math.sin(u * TAU * 5)) ** 4, f: 1500, q: 1.3 });
    let t = steps(r, .04, 6, .019, .42); t = steps(r, t + .09, 2, .08, .5, .85); t = steps(r, t + .03, 13, .014, .4, .8); r.hit(t, "steel", .22, 1.6); t = steps(r, t + .16, 13, .014, .42, .8); r.hit(t, "steel", .26, 1.6);
    r.air(t + .03, .2, { g: .1, f: (u) => 520 + 500 * u, q: 8 }); t = steps(r, t + .27, 5, .021, .45, .95); steps(r, t + .1, 1, .1, .65, .7);
    return r.drive(1.6).room(.1, .12);
  },
  modem: (r = new Reel(3.8, 9)) => {
    r.hit(0, "latch", .25, .6); const two = (t, d, a, b, g = .13) => { r.wave(t, d, { f: a, g }); r.wave(t, d, { f: b, g }); }; two(.08, .28, 350, 440, .1);
    [[697, 1336], [852, 1209], [770, 1477], [941, 1336], [697, 1209], [852, 1477]].forEach(([a, b], i) => two(.42 + i * .1, .062, a, b)); r.hit(1.12, "latch", .16, .8); r.air(1.1, 2.4, { g: .02, f: 1500, q: .4 });
    r.wave(1.2, .34, { f: 2140, g: .13 }); two(1.6, .3, 1230, 2310); for (let i = 0; i < 15; i++) r.wave(1.95 + i * .024, .024, { f: i % 2 ? 1650 : 980, g: .15 });
    r.wave(2.36, .7, { f: (u) => 1700 + 260 * Math.sin(u * 190), g: .12 }); r.air(2.36, .75, { g: (u) => .3 * (.7 + .3 * Math.sign(Math.sin(u * 47))), f: 1800, q: .8 }); r.air(2.62, .1, { g: .4, f: 2700, q: 6 }); r.hit(3.14, "latch", .3, .6);
    r.through(520, 1900, 5);
    // the speaker: a torn cone that rattles when pushed, a loose wire, and very little else
    let env = 0, held = 0, cut = 1, next = 0; const x = r.x; for (let i = 0; i < x.length; i++) {
      env += .002 * (Math.abs(x[i]) - env); if (i >= next) { cut = r.rnd() < .16 ? r.rnd(.05, .35) : 1; next = i + r.rnd(.02, cut < 1 ? .05 : .22) * RATE; }
      if (!(i % 7)) held = Math.round(x[i] * 11) / 11; const buzz = Math.sin(i / RATE * TAU * 187) > .72 ? r.rnd(-1, 1) * env * 1.6 : 0; x[i] = (Math.max(held, -.13) * 1.1 + buzz) * cut;
    }
    for (let i = 0; i < 40; i++) r.air(r.rnd(.05, 3.2), .003, { g: r.rnd(.1, .5), f: r.rnd(900, 2600), q: 1 });
    r.through(480, 2300, 1.6); r.wave(0, 3.4, { f: 100, g: .012, shape: (p) => Math.sin(p) + .6 * Math.sin(3 * p) + .5 * Math.sin(5 * p) }); return r.room(.04, .12);
  },
  off: (r = new Reel(2.9, 12)) => {
    r.hit(.01, "bakelite", .85, .62); r.hit(.05, "steel", .4, .8); r.hit(.09, "plastic", .5, .5);
    motor(r, .05, 1.9, (u) => 92 * Math.exp(-u * 1.5) + 6, (u) => .075 * Math.max(0, 1 - u / 1.9), .7);
    r.air(.05, 1.8, { g: (u) => .07 * (1 - u / 1.8) * (.35 + .65 * Math.max(0, Math.sin(TAU * (9 * u - 2.1 * u * u)))), f: (u) => 900 * Math.exp(-u) + 180, q: .8 });      // the fan runs down
    for (let i = 0; i < 30; i++) r.air(.1 + r.rnd(0, 1) ** 2 * .6, .003, { g: r.rnd(.04, .2), f: r.rnd(2500, 6000), q: 1 });
    r.hit(1.66, "plastic", .2, .7); r.hit(1.9, "steel", .09, 1.9, .1); r.hit(2.12, "steel", .06, 2.3, .1); r.hit(2.5, "steel", .045, 2.1, .1);      // and it cools
    return r.room(.25, .2);
  },
  tube: (r = new Reel(3, 14)) => {
    r.hit(.01, "plastic", .4, .55); r.air(.02, .1, { g: .1, f: 900, q: 1 }); r.hit(.17, "brass", .6, .8); r.hit(.205, "latch", .35, .7);      // the capsule goes in, the flap shuts
    const w = new Reel(3, 15); w.air(.26, 1.7, { g: (u) => .85 * Math.min(1, u / .05) * Math.exp(-u * 1.9), f: (u) => 330 + 600 * Math.exp(-u * 3), q: .9 }); w.air(.26, .1, { g: .9, f: 160, q: 1.2, kind: "low" });
    for (const [ms, k] of [[4.6, .72], [3.05, .5]]) { const d = Math.round(ms * 44.1), x = w.x; for (let i = d; i < x.length; i++) x[i] += x[i - d] * k * .8; }      // a pipe has a note of its own
    for (let i = 0; i < x_(w); i++) w.x[i] *= .32;
    let t = .36, g = .5; while (t < 1.95) { w.hit(t, r.rnd() < .5 ? "brass" : "plastic", g * r.rnd(.4, 1), r.rnd(.55, .95)); t += r.rnd(.03, .17); g *= .87; }      // round the bends, further and further off
    w.room(.55, .5); r.mix(w); const far = new Reel(3, 16); far.hit(2.12, "steel", .5, .7); far.hit(2.2, "wood", .5, .8); far.hit(2.36, "plastic", .3, .7); r.mix(far.through(60, 1100).room(.7, .7), 0, .8);
    return r;
  },
  printer: (r = new Reel(3.7, 17)) => {
    const p = new Reel(3.7, 18); let t = .05; r.hit(.01, "plastic", .4, .7);
    for (const [len, dir] of [[.62, 1], [.4, -1], [.66, 1], [.24, -1]]) {
      motor(r, t, len, 210 + dir * 14, .035, .35); let on = 0;
      for (let u = 0; u < len; u += 1 / 940) { if (!(Math.floor(u * 940) % 11)) on = r.rnd() < .2 ? 0 : r.rnd(.45, 1); if (on) { const o = Math.round((t + u) * RATE); for (let k = 0; k < 26; k++) p.x[o + k] += on * r.rnd(-.5, .5) * Math.exp(-k / 7); if (Math.floor(u * 940) % 2) p.ring(t + u, 1270, .007, on * .1); } }      // nine pins against the ribbon
      t += len; r.hit(t + .015, "plastic", .55, .62); r.hit(t + .02, "latch", .16, .7); for (let k = 0; k < 5; k++) r.hit(t + .055 + k * .014, "latch", .15, .9); t += .17;      // the end of the line, and the paper moves up
    }
    r.mix(p.through(500, 5200), 0, 2.6); for (let k = 0; k < 34; k++) r.air(t + .06 + k * .0105, .006, { g: r.rnd(.08, .2), f: 2300 + k * 90, q: .8 }); r.air(t + .05, .42, { g: (u) => .05 * Math.min(1, u * 9) * Math.min(1, (.42 - u) * 20), f: (u) => 1800 + 7000 * u, q: .8 });      // torn off along the holes
    return r.room(.18, .16);
  },
  phone: (r = new Reel(3.3, 19)) => {
    const ring = (t, dur) => { let k = 0; for (let u = 0; u < dur; u += .041) { gong(r, t + u, k++ % 2 ? 1245 : 1010, .2 * r.rnd(.8, 1.1), .75); r.hit(t + u, "bakelite", .1, .8, .7); } };
    ring(0, .95); ring(1.45, .32);
    for (let i = Math.round(1.8 * RATE); i < x_(r); i++) r.x[i] *= Math.exp(-(i / RATE - 1.8) * 40);      // a hand on the bells
    r.hit(1.8, "bakelite", .75, .75); r.hit(1.87, "plastic", .4, .7); r.hit(1.93, "latch", .22, .6);
    const v = new Reel(3.3, 20); v.air(1.98, 1.2, { g: .02, f: 1500, q: .5 }); v.say(2.12, [[0, 128, 400, 900, 2300, 0, 0, 900], [.05, 135, 330, 800, 2300, 1, 0, 900], [.16, 150, 640, 1100, 2400, 1, 0, 900], [.24, 132, 350, 820, 2300, .5, 0, 900], [.36, 142, 560, 1500, 2500, 1, 0, 900], [.46, 120, 340, 900, 2300, .45, 0, 900], [.6, 168, 620, 1250, 2400, 1, 0, 900], [.78, 205, 420, 1000, 2300, .8, 0, 900], [.9, 215, 400, 900, 2300, 0, 0, 900]], { g: .9 });      // the next desk, speaking
    r.mix(v.through(500, 2300, 3), 0, .55); return r.room(.22, .16);
  },
  tray: (r = new Reel(2.6, 21)) => {
    r.hit(.01, "steel", .4, .8); r.hit(.03, "latch", .3, .5); r.hit(.2, "steel", .5, .74); r.hit(.215, "latch", .25, .47);      // it is stuck; it is pulled again
    // three heaves. Nothing here has a note: rust is many small breaks, over a grinding, over an empty steel box
    for (const [t, d, k] of [[.36, .3, .7], [.74, .42, 1], [1.24, .34, .85]]) {
      const edge = (u) => Math.min(1, u * 30, (d - u) * 22); let grip = 1, until = 0;
      const catches = (u) => { if (u >= until || u < .001) { grip = r.rnd() < .3 ? r.rnd(.05, .3) : r.rnd(.5, 1); until = u + r.rnd(.008, .045); } return grip; };
      r.air(t, d, { g: (u) => .3 * k * edge(u) * catches(u), f: () => r.rnd(1500, 2300), q: 1.6 }); until = 0;
      r.air(t, d, { g: (u) => .16 * k * edge(u) * catches(u), f: () => r.rnd(3300, 5400), q: 1.8 }); until = 0;
      r.air(t, d, { g: (u) => .34 * k * edge(u) * catches(u), f: () => r.rnd(260, 520), q: 1.5 });
      for (let i = 0; i < d * 150; i++) { const u = r.rnd(0, d), g = r.rnd(0, 1) ** 3 * .5 * k; for (let m = 0; m < 3; m++) r.ring(t + u, r.rnd(700, 5200), r.rnd(.006, .022), g * .4); r.air(t + u, .004, { g, f: r.rnd(1800, 6000), q: .7 }); }
      r.hit(t + d * .5, "steel", .16 * k, r.rnd(.78, .84), .2); r.hit(t + d, "steel", .3 * k, .76, .5);
    }
    r.hit(1.66, "steel", 1.2, .6); r.hit(1.668, "steel", .8, .83); r.hit(1.69, "latch", .35, .42); r.hit(1.79, "steel", .35, .63); r.hit(1.87, "steel", .16, .6);      // the end of the rail
    for (let i = 0; i < 26; i++) r.air(1.72 + r.rnd(0, 1) ** 1.6 * .6, .003, { g: r.rnd(.02, .1), f: r.rnd(2500, 6500), q: 1 });      // flakes
    return r.through(110, 6200, 1.6).room(.22, .16);
  },
  stamp: (r = new Reel(4, 22)) => {
    for (let i = 0; i < 7; i++) { r.hit(.02 + i * .058, "latch", .3 + i * .03, .62 + i * .035); r.ring(.02 + i * .058, 2100 + i * 90, .02, .05); }      // the lever is wound back
    scrape(r, .43, .16, 120, .09, [[1500, .5], [2750, .5]], { rough: .7 });
    r.hit(.64, "steel", 1.1, .6); r.hit(.645, "wood", 1.1, .6); r.hit(.66, "steel", .7, .637); r.hit(.69, "latch", .5, .45);      // down
    for (let i = 0; i < 9; i++) r.wave(.72 + i * .045, .06, { f: 196 - i * 3, g: .1 * .8 ** i, shape: (p) => Math.sin(p) + .6 * Math.sin(2.76 * p) + .5 * Math.sin(5.4 * p) });      // a spring, wobbling
    motor(r, 1.12, .3, (u) => 88 - 110 * u, (u) => .1 * Math.min(1, u * 30, (.3 - u) * 20), .9); r.hit(1.44, "latch", .55, .55);      // it jams on the way up
    r.hit(1.62, "steel", .75, .53); r.hit(1.625, "wood", .8, .52); r.hit(1.68, "plastic", .35, .6); r.hit(1.74, "plastic", .2, .66);      // and stamps it again, to be sure
    // then the clerk: a short breath in, a long one out
    r.say(2.02, [[0, 110, 500, 1500, 2500, 0, 0, 1500], [.16, 110, 560, 1600, 2600, 0, .5, 1900], [.34, 110, 560, 1600, 2600, 0, .32, 2100], [.42, 150, 600, 1250, 2500, 0, .02, 1500], [.5, 148, 680, 1200, 2450, .3, .9, 1500], [.72, 128, 640, 1120, 2400, .24, 1, 1250], [1.05, 104, 520, 980, 2350, .1, .7, 950], [1.4, 90, 430, 880, 2300, .02, .35, 720], [1.75, 84, 400, 850, 2300, 0, 0, 600]], { g: 1.15, breath: .5, hiss: .8 });
    return r.room(.25, .18);
  },
  capsule: (r = new Reel(1.7, 23)) => { const w = new Reel(1.7, 24); let g = .1; for (let t = .02; t < .55; t += r.rnd(.03, .09)) { w.hit(t, "brass", g, r.rnd(.6, .9)); g *= 1.3; } w.air(0, .66, { g: (u) => .2 * (u / .66) ** 2, f: (u) => 380 + 700 * u, q: 1.5 }); r.mix(w.room(.5, .5)); r.hit(.66, "brass", .8, .7); r.hit(.69, "wood", .7, .9); r.hit(.9, "plastic", .4, .6); r.hit(1.01, "plastic", .25, .66); r.hit(1.09, "plastic", .15, .7); return r.room(.25, .2); },

  // ---------- the regulars ----------
  "Walter Rewind": (r = new Reel(5, 31)) => {      // the film was nearly over when the machine began to eat it
    const f = new Reel(5, 32), beat = .3; [["C3", "E4+G4", "E5"], ["G2", "F4+B4", "D5"], ["A2", "E4+A4", "C5"], ["F2", "F4+A4", "A5"]].forEach(([b, c, m], i) => { const t = i * beat * 3; f.pluck(t, note(b), .8, { g: .5, bright: .25 }); for (const k of [1, 2]) for (const n of c.split("+")) f.bow(t + k * beat, .2, note(n), { g: .07, swell: .03, fall: .05 }); f.bow(t, .88, note(m), { g: .2, swell: .08, fall: .1, vib: .009, bright: 7 }); });
    f.through(260, 2500, 2); f.warp((t) => t < .9 ? 1 + .012 * Math.sin(t * 9) : Math.max(0, 1 - (t - .9) * .33 + (.14 + t * .06) * Math.sin(t * 21) * Math.min(1, t - .9)));
    for (let i = Math.round(2.75 * RATE); i < x_(f); i++) f.x[i] *= Math.exp(-(i / RATE - 2.75) * 9);
    r.mix(f, .12, 1.5); r.air(0, 2.8, { g: .012, f: 3500, q: .4 }); r.hit(.02, "plastic", .4, .6);
    for (let i = 0; i < 60; i++) r.air(1.1 + r.rnd(0, 1.75), r.rnd(.004, .02), { g: r.rnd(.05, .2), f: r.rnd(1800, 5200), q: 2 });      // tape, folding
    for (const [t, d, a] of [[1.5, .4, 95], [2.1, .45, 120], [2.72, .5, 82]]) { motor(r, t, d, (u) => a * (1 + .9 * Math.min(1, u * 5) - .6 * u), (u) => .1 * Math.min(1, u * 20, (d - u) * 20), .7); r.hit(t + d, "plastic", .7, .55); }
    r.wave(2.75, .42, { f: (u) => 880 - 500 * u + 60 * Math.sin(u * 160), g: .035, shape: (p) => Math.sin(p) + .6 * Math.sin(3 * p) }); r.hit(3.55, "steel", .4, 1); r.hit(3.62, "plastic", .5, .6); r.hit(3.95, "plastic", .25, .8);
    motor(r, 3.98, .5, (u) => 70 * Math.exp(-u * 3), (u) => .05 * (1 - u * 2), .7); return r.room(.2, .16);
  },
  "Dolores Fax": (r = new Reel(4.4, 33)) => {
    const s = new Reel(4.4, 34); s.wave(.12, .34, { f: 1180, g: .2 }); s.wave(.6, .3, { f: 1960, g: .13 }); s.air(.1, .9, { g: .02, f: 1500, q: .5 }); r.mix(s.through(500, 2200, 2.5), 0, .3); r.hit(.01, "plastic", .5, .7);
    let t = 1; for (const n of [9, 5, 14, 5, 9]) {      // it takes the sandwich a line at a time
      for (let i = 0; i < n; i++) { r.hit(t, "plastic", .3, .8); r.ring(t, 236, .02, .16); r.ring(t, 471, .014, .1); t += .0135; } r.air(t - .02, .07, { g: .22, f: (u) => 1500 + 14000 * u, q: 1.6 }); t += .085;
      if (n === 14) { r.air(t, .3, { g: (u) => .3 * Math.sin(Math.PI * u / .3) * (.6 + .4 * Math.sin(u * 140)), f: (u) => 650 - 900 * u, q: 3 }); motor(r, t, .32, (u) => 130 - 190 * u, .11, .6); t += .34; }      // the cheese
    }
    motor(r, 1, t - 1, 118, .03, .5); r.air(t, .16, { g: .16, f: (u) => 2500 + 14000 * u, q: .8 }); r.hit(t + .17, "steel", .75, 1.3); r.hit(t + .2, "latch", .5, .7); r.air(t + .42, .22, { g: (u) => .13 * Math.sin(Math.PI * u / .22), f: 2900, q: .7 }); r.hit(t + .66, "wood", .22, 1.3);
    return r.room(.2, .17);
  },
  "Chip Cufflink": (r = new Reel(5, 35)) => {
    r.hit(.01, "plastic", .8, .5); r.hit(.06, "latch", .3, .6); const q = new Reel(5, 36);      // the telephone is put on the table; the table notices
    const b = 60 / 96; let t0 = .35; const bass = (t, n, d, g = .55) => q.pluck(t, note(n), d, { g, bright: .32, damp: .994, pick: .2 });
    [["E2", 0, .7], ["E2", .75, .2], ["G2", 1, .4], ["A2", 1.5, .4], ["B2", 2, .3], ["D3", 2.5, .2], ["E3", 2.75, .5], ["C3", 3.5, .4], ["B2", 4, 1]].forEach(([n, k, d]) => bass(t0 + k * b, n, d));
    for (const k of [1, 3]) { q.air(t0 + k * b, .05, { g: (u) => .5 * Math.exp(-u * 110), f: 2000, q: 2.5 }); q.ring(t0 + k * b, 1750, .02, .2); }      // snapped fingers
    for (let k = 0; k < 4.5; k += .5) hat(q, t0 + (k + (k % 1 ? .08 : 0)) * b, .045);
    q.horn(t0 + 1.5 * b, .28, note("G4"), { g: .15, blare: .2 }); q.horn(t0 + 2 * b, .5, (u) => note("B4") * (1 - .05 * Math.max(0, 1 - u * 7)), { g: .17, blare: .2 }); q.horn(t0 + 3 * b, 1, (u) => note("A4") * (1 + .02 * Math.sin(u * 30) * u), { g: .15, blare: .15 }); 
    q.room(.3, .2).warp((t) => t < 2.45 ? 1 : Math.max(0, 1 - (t - 2.45) * .85)); for (let i = 0; i < x_(q); i++) q.x[i] *= Math.min(1, Math.max(0, (3.4 - i / RATE) * 4)); r.mix(q);      // and there goes the battery
    const c = 3.35; r.hit(c, "latch", .7, .6); r.hit(c + .05, "steel", .5, 1.1); gong(r, c + .1, 2350, .3, .8); r.hit(c + .16, "wood", .6, .9); for (let i = 0; i < 7; i++) r.hit(c + .2 + i * r.rnd(.03, .045), "cup", .05, r.rnd(1, 1.6), .1);
    return r.room(.15, .1);
  },
  "The Masked Accountant": (r = new Reel(6.2, 37)) => {
    crowd(r, 0, 1.6, .07, .3); for (const t of [.05, .3, .55]) gong(r, t, 905, .42, .9);      // three bells
    const g = new Reel(6.2, 38), lick = [["E3", 0], ["F3", .25], ["G#3", .5], ["B3", .75], ["A3", 1.25], ["G#3", 1.5], ["F3", 1.75], ["E3", 2.25]], b = .5; for (const [n, k] of lick) { g.pluck(1 + k * b, note(n), 1, { g: .5, bright: .75, damp: .9975 }); g.pluck(1 + k * b, note(n) / 2, .9, { g: .25, bright: .4 }); }
    for (let i = 0; i < x_(g); i++) g.x[i] *= .72 + .28 * Math.sin(i / RATE * TAU * 7.4); r.mix(g.room(.8, .5).echo(.13, .3, .25));      // a guitar in a very large sombrero
    for (const k of [0, 1, 2, 2.5, 3]) r.hit(1 + k * b, "canvas", .28, 1.2); for (let k = 0; k < 3; k += .5) r.air(1 + k * b, .05, { g: (u) => .09 * Math.exp(-u * 60), f: 5200, q: .7 });
    for (const [n, m, t, d] of [["G#4", "B4", 2.35, .13], ["A4", "C5", 2.52, .13], ["B4", "D5", 2.69, .55], ["A4", "C5", 3.26, .14], ["G#4", "B4", 3.42, .75]]) { r.horn(t, d, (u) => note(m) * (1 + .013 * Math.sin(u * 38) * Math.min(1, u * 4)), { g: .2 }); r.horn(t + .008, d, (u) => note(n) * (1 + .013 * Math.sin(u * 36) * Math.min(1, u * 4)), { g: .16 }); }
    crowd(r, 3.3, 2.3, .22); r.air(3.95, .26, { g: (u) => .1 * u * 4, f: (u) => 500 + 1500 * u, q: 1.5 }); r.hit(4.22, "canvas", 1.5, 1); r.hit(4.235, "wood", .6, .6); r.hit(4.3, "steel", .18, .7);
    r.hit(4.78, "canvas", .55, 1.5); r.hit(5.06, "canvas", .55, 1.5); r.hit(5.34, "latch", .55, .6); for (let i = 0; i < 6; i++) r.hit(5.37 + i * .02, "latch", .16, .8); gong(r, 5.52, 2700, .22, .6);      // one, two, and the total
    return r.room(.6, .22).drive(1.2);
  },
  "Lance Moustache": (r = new Reel(3.9, 1 + Math.floor(Math.random() * 9999))) => {      // never the same twice, and he will say he knew it
    const b = 60 / r.rnd(98, 112), root = ["E", "D", "F", "G"][Math.floor(r.rnd(0, 3.99))], f0 = note(root + 2), scale = [0, 3, 5, 6, 7, 10, 12], up = (s) => f0 * 2 ** (s / 12), S = b / 4, t0 = .06; let last = 0;
    for (let i = 0; i < 20; i++) { const t = t0 + (i + (i % 2 ? .16 : 0)) * S; if (t > 2.9) break; hat(r, t, i % 4 === 2 ? .1 : .055, r.rnd() < .12); if (i % 8 === 4) snare(r, t, .42); else if (i % 8 !== 0 && r.rnd() < .13) snare(r, t, .1); if (i % 8 === 0 || i % 16 === 10 || r.rnd() < .1) kick(r, t, .6);
      if (i % 8 === 0 || r.rnd() < .52) { last = i % 8 ? scale[Math.floor(r.rnd(0, 6.99))] : 0; const slap = r.rnd() < .25; r.pluck(t, up(last) * (slap ? 2 : 1), S * r.rnd(.7, 1.7), { g: .55, bright: slap ? .85 : .4, damp: .992, pick: slap ? .06 : .2 }); } }
    const w = new Reel(3.9, r.rnd(1, 999) | 0); for (let i = 1; i < 19; i++) if (r.rnd() < .55) for (const s of [15, 19, 22]) w.pluck(t0 + (i + (i % 2 ? .16 : 0)) * S, up(s), S * .7, { g: .22, bright: .95, damp: .985 });
    { let lo = 0, ba = 0; const speed = r.rnd(9, 15); for (let i = 0; i < x_(w); i++) { const k = 2 * Math.sin(Math.PI * (750 + 620 * Math.sin(i / RATE * speed)) / RATE), hi = w.x[i] - lo - .22 * ba; ba += k * hi; lo += k * ba; w.x[i] = ba * .9; } } r.mix(w);      // the shirt
    const end = t0 + 20 * S + .02; if (r.rnd() < .5) r.horn(end - .02, .5, (u) => up(24) * (1 - .35 * u), { g: .2 }); else for (const s of [12, 15, 18]) r.horn(end - .02, .16, up(s + 12), { g: .1 });
    kick(r, end, .6); r.air(end + .2, .3, { g: .05, f: (u) => 2500 - 4000 * u, q: 2 }); return r.room(.18, .14).drive(1.3);
  },
  "Trixie Highscore": (r = new Reel(4.9, 41)) => {
    const b = .46; [0, 1, 2, 3].forEach((k) => { r.hit(.05 + k * b, "wood", 1, .55); r.hit(.06 + k * b, "canvas", .6, 1); });      // here come the boots
    [["Bb1", 0, .34], ["Bb1", .75, .1], ["Db2", 1, .32], ["Eb2", 2, .3], ["E2", 2.5, .18], ["Bb1", 3, .6]].forEach(([n, k, d]) => { r.horn(.05 + k * b, d, note(n) * 2, { g: .2, blare: .9, swell: .02 }); r.horn(.05 + k * b, d, note(n) * 4.02, { g: .05, blare: 1.2 }); });
    for (let i = 0; i < 5; i++) r.hit(2.05 + i * r.rnd(.05, .075), "bakelite", .3, r.rnd(1.2, 1.9), .8);      // knuckles
    const ha = (t, p, d, g) => r.say(t, [[0, p, 600, 1500, 2700, 0, .5, 1600], [.03, p * 1.08, 760, 1750, 2800, .5, .35, 1700], [.06, p * 1.1, 820, 1800, 2850, 1, .05, 1700], [d, p * .85, 640, 1600, 2700, 0, .1, 1500]], { g, breath: .06 });
    ha(2.55, 235, .17, .7); ha(2.76, 215, .17, .75); ha(2.98, 188, .34, .85);
    r.hit(3.5, "steel", 1.2, .62); r.hit(3.53, "steel", .5, .95); r.hit(3.62, "latch", .3, .5);      // a locker, shut, near your ear
    for (const [t, p] of [[4, 1.1], [4.12, 1.25], [4.2, 1.18], [4.26, 1.3]]) { r.hit(t, "cup", .2, p, .1); } r.hit(4.42, "latch", .3, .9);      // your change, in the purse
    return r.room(.35, .22);
  },
  "Professor Perm": (r = new Reel(6.2, 43)) => {
    for (const [n, d] of [["D4", 0], ["A4", .1], ["E5", .25], ["F#5", .4]]) r.bow(d, 4.4 - d, note(n), { g: .055, swell: 1.3, fall: 1.4, bright: 2, vib: .003 });
    const way = between([[0, note("A4")], [.55, note("A4")], [.8, note("F#5")], [1.4, note("F#5")], [1.75, note("E5")], [2.05, note("G#5")], [2.6, note("G#5")], [3.6, note("D6")], [4, note("D6")]]); r.wave(.5, 4, { f: (u) => way(u) * (1 + .013 * Math.sin(u * 36)), g: (u) => .12 * Math.min(1, u * 3) * Math.min(1, (4 - u) * 1.2), shape: (p) => Math.sin(p) + .12 * Math.sin(2 * p) });      // played by waving at it
    for (let i = 0; i < 34; i++) { const t = r.rnd(.3, 4.3), f = r.rnd(380, 1100), d = r.rnd(.03, .08); r.wave(t, d, { f: (u) => f * (1 + 9 * u), g: (u) => .075 * Math.sin(Math.PI * u / d) }); }      // something is simmering
    for (let t = .2; t < 4.2; t += .5) r.hit(t, "latch", .06, t % 1 < .5 ? .8 : .95, .3); for (const t of [1.9, 3.3]) for (let i = 0; i < 22; i++) r.air(t + i * .011, .004, { g: r.rnd(.03, .13), f: r.rnd(3000, 6500), q: 1 });
    [["D6", 1.1], ["A5", 1.6], ["E6", 2.4], ["C#6", 3.1]].forEach(([n, t]) => gong(r, t, note(n), .06, 1.4)); r.echo(.31, .45, .4).room(.8, .35);
    r.hit(4.72, "wood", .5, 1); r.hit(4.8, "wood", .28, 1.1); for (let i = Math.round(4.9 * RATE); i < x_(r); i++) r.x[i] *= Math.max(0, 1 - (i / RATE - 4.9) / 1.2); return r;      // the doorframe
  },
  "T.R.A.Y.": (r = new Reel(6, 45)) => {
    for (const [t, d, a] of [[0, .5, 105], [.56, .22, 150], [4.55, .3, 120]]) { motor(r, t, d, (u) => a * (.7 + .5 * Math.min(1, u * 6)), (u) => .1 * Math.min(1, u * 25, (d - u) * 25), .4); r.hit(t + d, "steel", .22, 1.5); }
    const P = 104, v = new Reel(6, 46), tea = [[0, P, 300, 2200, 3000, 0, 0, 5000], [.02, P, 300, 2200, 3000, 0, 1, 5200], [.06, P, 300, 2200, 3000, 0, .2, 5000], [.08, P, 290, 2280, 3000, 1, 0, 5000], [.3, P, 280, 2320, 3050, 1, 0, 5000], [.33, P, 280, 2300, 3000, 0, 0, 5000]],
      is = [[0, P, 400, 1950, 2550, 0, 0, 5600], [.02, P, 400, 1950, 2550, 1, 0, 5600], [.13, P, 390, 1900, 2550, 1, .1, 5600], [.16, P, 300, 1700, 2500, .4, .5, 5800], [.25, P, 300, 1700, 2500, .3, .4, 5800], [.28, P, 300, 1700, 2500, 0, 0, 5800]],
      served = [[0, P, 400, 1300, 1700, 0, 0, 6200], [.02, P, 400, 1300, 1700, 0, .8, 6200], [.14, P, 400, 1300, 1700, 0, .8, 6200], [.17, P, 480, 1300, 1690, 1, 0, 6000], [.38, P, 470, 1280, 1690, 1, 0, 4000], [.42, P, 300, 1100, 2100, .4, .2, 4000], [.48, P, 250, 1500, 2500, .3, 0, 4000], [.5, P, 250, 1700, 2600, .08, 0, 3500], [.53, P, 300, 1700, 2600, .4, .3, 3500], [.56, P, 300, 1700, 2600, 0, 0, 3500]],
      nul = [[0, 106, 250, 1100, 2300, 0, 0, 900], [.02, 106, 250, 1100, 2300, .5, 0, 900], [.1, 106, 260, 1200, 2300, .5, 0, 900], [.13, 104, 640, 1190, 2390, 1, 0, 900], [.27, 100, 600, 1050, 2400, 1, 0, 900], [.33, 98, 360, 850, 2600, .7, 0, 900], [.5, 94, 350, 830, 2600, .5, 0, 900], [.55, 92, 350, 830, 2600, 0, 0, 900]];
    v.say(.86, tea, { g: .8, robot: true }); v.say(1.3, is, { g: .8, robot: true }); v.say(1.7, served, { g: .8, robot: true }); v.say(5, nul, { g: .85, robot: true });
    { let held = 0; for (let i = 0; i < x_(v); i++) { if (!(i % 5)) held = Math.round(v.x[i] * 24) / 24; v.x[i] = held; } } r.mix(v.through(220, 3600, 1.5), 0, 1.1);      // eight thousand samples a second, not many bits
    r.air(2.55, 1.5, { g: (u) => .14 * Math.min(1, u * 8, (1.5 - u) * 9) * (.8 + .2 * Math.sin(u * 57)), f: (u) => 900 + 160 * u, q: 1.6 }); for (let i = 0; i < 46; i++) { const f = r.rnd(500, 1500), t = r.rnd(2.6, 4.05); r.wave(t, .03, { f: (u) => f * (1 + 14 * u), g: .05 }); }      // very accurately, onto the floor
    for (const t of [4.15, 4.32, 4.6]) { r.wave(t, .04, { f: (u) => 900 + 9000 * u, g: (u) => .13 * Math.exp(-u * 60) }); r.air(t, .02, { g: .09, f: 2500, q: 1 }); }
    return r.room(.35, .2);
  },

  // ---------- the end: the universe is large, and somebody has brought a banjo ----------
  ending: (r = new Reel(12.2, 50)) => {
    const b = 60 / 126, E = b / 2, chords = [["G2", ["G3", "D4", "A4", "D5"]], ["Eb2", ["G3", "Eb4", "Bb4", "D5"]], ["F2", ["A3", "C4", "G4", "C5"]], ["D2", ["A3", "D4", "F#4", "E5"]]], roll = [0, 2, 3, 1, 2, 3, 1, 3]; let t = .15;
    r.air(0, 9, { g: (u) => .03 * Math.sin(Math.PI * u / 9), f: (u) => 500 + 900 * Math.sin(u * .7) ** 2, q: .7 });      // space, mostly
    chords.forEach(([low, c], k) => { for (let i = 0; i < 8; i++) r.pluck(t + i * E + r.rnd(0, .008), note(c[roll[i]]), .55, { g: .34 * (i % 3 ? .8 : 1), bright: .95, damp: .9915, pick: .07 });
      if (k) { r.bow(t, 8 * E + .15, note(low) * 2, { g: .15, swell: .5, fall: .3, bright: 7 }); for (const n of c) r.bow(t, 8 * E + .15, note(n), { g: .04 + .022 * k, swell: .7, fall: .3, bright: 6 }); } if (k > 1) for (const q of [0, 6]) { r.wave(t + q * E, .9, { f: (u) => note("D2") * (1 + .1 * Math.exp(-u * 30)), g: (u) => .3 * Math.exp(-u * 5) }); r.hit(t + q * E, "canvas", .25, 1.3); } t += 8 * E; });
    for (let i = 0; i < 20; i++) r.wave(t - 1 + i * .05, .3, { f: 73, g: (u) => (.02 + i * .012) * Math.exp(-u * 12) });
    for (const [n, k, d] of [["D4", 0, .45], ["G4", .5, .45], ["A4", 1, .9], ["C5", 2, .45], ["B4", 2.5, .45]]) { r.horn(t - 5 * b + k * b * 1.2, d * b * 1.2, note(n), { g: .17, blare: .7 }); }      // the horn has its moment
    r.hit(t, "canvas", .9, 1.1); r.air(t, 2.4, { g: (u) => .15 * Math.exp(-u * 2), f: 6500, q: .5, kind: "high" }); for (const n of ["G2", "G3", "D4", "G4", "B4"]) { r.bow(t, 2.1, note(n), { g: .075, swell: .02, fall: .9, bright: 7 }); r.horn(t, 1.7, note(n), { g: .06, blare: .6 }); }
    r.horn(t + .04, 1.9, (u) => note("D5") * (u < 1.1 ? .985 : .985 - (u - 1.1) * .22), { g: .17, blare: .7 });      // and does not quite reach the end of it
    r.room(.75, .3); r.pluck(t + 2.75, note("G3"), 1, { g: .3, bright: .95, damp: .992, pick: .07 }); r.pluck(t + 3.05, note("D4"), 1, { g: .2, bright: .95, damp: .992, pick: .07 }); r.hit(t + 3.75, "cup", .16, .9, .1); r.hit(t + 3.95, "cup", .12, .93, .1); return r;      // tea
  },
};
function x_(reel) { return reel.x.length; }
export const FRESH = new Set(["Lance Moustache"]);      // drawn again every time

/** One sound as samples, without the silence at its end. */
export function draw(name) { const x = FOLEY[name]().x; let end = x.length; while (end > 1 && Math.abs(x[end - 1]) < .003) end--; const y = x.slice(0, end), n = Math.min(900, end); for (let i = 0; i < n; i++) y[end - 1 - i] *= i / n; return y; }

// started as a worker, it draws everything in the background so that nothing has to wait for it later
if (typeof document === "undefined" && typeof postMessage === "function") for (const name of Object.keys(FOLEY)) if (!FRESH.has(name)) { const x = draw(name); postMessage([name, x], [x.buffer]); }
