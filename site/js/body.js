// BODIES: every person, and Greg, is fifteen points. An action gives the points a place (the pose), physics gives them weight.
// 'grip' says who wins: 1 = the pose, 0 = a rag doll. 'soft' does the same for one point, so a blow on the arm throws only the arm while the legs walk on.
// No three.js in here: the same file runs in the page and in the tests.
export const PELVIS = 0, CHEST = 1, HEAD = 2, SL = 3, EL = 4, HL = 5, SR = 6, ER = 7, HR = 8, TL = 9, KL = 10, FL = 11, TR = 12, KR = 13, FR = 14, N = 15
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t) }
export const wrap = (a) => { a = (a + Math.PI) % (2 * Math.PI); return a < 0 ? a + Math.PI : a - Math.PI }
// measures in metres, side +x = left, +z = ahead, y up. pel = pelvis seen from the chest
export const MAN = { chest: [0, 1.36, 0], pel: [0, -.5, 0], sh: [.22, .02, 0], hip: [.1, .03, 0], head: [0, .26, .02], ua: .3, fa: .25, th: .42, sh2: .37, foot: .09, hand: 0, mass: 1, r: .1 }
export const APE = { chest: [0, 1.246, 0], pel: [0, -.446, -.427], sh: [.523, .028, .02], hip: [.273, 0, 0], head: [0, .33, .431], ua: .624, fa: .619, th: .437, sh2: .4, foot: .1, hand: .179, mass: 4, r: .2 }
// a pose: 0-2 chest x y z, 3 pitch (+ = forward), 4 roll, 5 twist, 6 head down, 7 head side, 8 hand L, 11 hand R, 14 foot L, 17 foot R, 20 elbows out
export const P = 21
export function pose(k, o = {}) {
  const a = new Float32Array(P); a[0] = o.x ?? 0; a[1] = o.y ?? k.chest[1]; a[2] = o.z ?? 0; a[3] = o.pitch ?? 0; a[4] = o.roll ?? 0; a[5] = o.twist ?? 0; a[6] = o.nod ?? 0; a[7] = o.look ?? 0; a[20] = o.out ?? .3
  const ape = k === APE, hl = o.hl ?? o.hands ?? (ape ? [.676, .179, .34] : [.27, .82, .06]), hr = o.hr ?? (o.hands ? [-o.hands[0], o.hands[1], o.hands[2]] : ape ? [-.676, .179, .2] : [-.27, .82, .06]), fl = o.fl ?? o.feet ?? (ape ? [.3, .1, -.45] : [.12, .09, 0]), fr = o.fr ?? (o.feet ? [-o.feet[0], o.feet[1], o.feet[2]] : ape ? [-.3, .1, -.45] : [-.12, .09, 0])
  a.set(hl, 8); a.set(hr, 11); a.set(fl, 14); a.set(fr, 17); return a
}
export const mix = (a, b, t, out = new Float32Array(P)) => { for (let i = 0; i < P; i++) out[i] = a[i] + (b[i] - a[i]) * t; return out }

const STICKS = [[0, 1], [1, 2], [1, 3], [1, 6], [3, 6], [0, 9], [0, 12], [9, 12], [3, 9], [6, 12], [3, 12], [6, 9], [3, 4], [4, 5], [6, 7], [7, 8], [9, 10], [10, 11], [12, 13], [13, 14], [2, 3], [2, 6]]
const W = [.35, .35, .8, .7, 1, 1.2, .7, 1, 1.2, .6, 1, 1.2, .6, 1, 1.2]                     // light points give way more
function joint(a, ai, t, l1, l2, px, py, pz, o, mi, ei) {                                    // two bones from a towards t, the joint in the middle points to p
  let dx = t[0] - a[ai], dy = t[1] - a[ai + 1], dz = t[2] - a[ai + 2], d = Math.hypot(dx, dy, dz) || 1e-4; const m = clamp(d, Math.abs(l1 - l2) + .03, (l1 + l2) * .998); dx /= d; dy /= d; dz /= d
  const c = (l1 * l1 + m * m - l2 * l2) / (2 * m), h = Math.sqrt(Math.max(0, l1 * l1 - c * c)), k = px * dx + py * dy + pz * dz; px -= dx * k; py -= dy * k; pz -= dz * k; const q = Math.hypot(px, py, pz) || 1
  o[mi] = a[ai] + dx * c + px / q * h; o[mi + 1] = a[ai + 1] + dy * c + py / q * h; o[mi + 2] = a[ai + 2] + dz * c + pz / q * h
  o[ei] = a[ai] + dx * m; o[ei + 1] = a[ai + 1] + dy * m; o[ei + 2] = a[ai + 2] + dz * m
}
const t3 = [0, 0, 0]
export class Body {
  constructor(kind, size = 1) {
    this.k = kind; this.size = size; this.x = this.y = this.z = this.h = 0; this.p = new Float32Array(N * 3); this.q = new Float32Array(N * 3); this.t = new Float32Array(N * 3); this.now = pose(kind); this.vel = new Float32Array(P)
    this.soft = new Float32Array(N); this.grip = 1; this.pin = null; this.solve(); this.p.set(this.t); this.q.set(this.t)
    this.len = STICKS.map(([a, b]) => { const p = this.p; return Math.hypot(p[a * 3] - p[b * 3], p[a * 3 + 1] - p[b * 3 + 1], p[a * 3 + 2] - p[b * 3 + 2]) })
  }
  // the pose follows its aim like a damped spring: every change of action has weight and a little overshoot
  aim(goal, dt, w = 16, z = .82) { const a = this.now, v = this.vel, n = Math.max(1, Math.ceil(dt * w / .35)); dt /= n; for (let s = 0; s < n; s++) for (let i = 0; i < P; i++) { v[i] += ((goal[i] - a[i]) * w * w - 2 * z * w * v[i]) * dt; a[i] += v[i] * dt } }
  solve() {
    const k = this.k, a = this.now, o = this.t, s = this.size, cp = Math.cos(a[3]), sp = Math.sin(a[3]), cr = Math.cos(a[4]), sr = Math.sin(a[4]), cy = Math.cos(a[5]), sy = Math.sin(a[5])
    const put = (i, v, side = 1) => { let x = v[0] * side, y = v[1], z = v[2], t = y * cp - z * sp; z = y * sp + z * cp; y = t; t = x * cr - y * sr; y = x * sr + y * cr; x = t; t = x * cy + z * sy; z = -x * sy + z * cy; o[i * 3] = a[0] + t; o[i * 3 + 1] = a[1] + y; o[i * 3 + 2] = a[2] + z }
    put(CHEST, [0, 0, 0]); put(PELVIS, k.pel); put(SL, k.sh); put(SR, k.sh, -1); put(TL, [k.hip[0], k.pel[1] + k.hip[1], k.pel[2]]); put(TR, [k.hip[0], k.pel[1] + k.hip[1], k.pel[2]], -1)
    const n = a[6], l = a[7], h = k.head; put(HEAD, [Math.sin(l) * h[2] * .6, h[1] - Math.sin(n) * (h[2] + .1) * .6, h[2] + Math.sin(n) * h[1] * .5])
    const e = a[20], ape = k === APE
    t3[0] = a[8]; t3[1] = a[9]; t3[2] = a[10]; joint(o, SL * 3, t3, k.ua, k.fa, e, -.35, ape ? -.75 : -.8, o, EL * 3, HL * 3); t3[0] = a[11]; t3[1] = a[12]; t3[2] = a[13]; joint(o, SR * 3, t3, k.ua, k.fa, -e, -.35, ape ? -.75 : -.8, o, ER * 3, HR * 3)
    t3[0] = a[14]; t3[1] = a[15]; t3[2] = a[16]; joint(o, TL * 3, t3, k.th, k.sh2, .25, .1, 1, o, KL * 3, FL * 3); t3[0] = a[17]; t3[1] = a[18]; t3[2] = a[19]; joint(o, TR * 3, t3, k.th, k.sh2, -.25, .1, 1, o, KR * 3, FR * 3)
    const c = Math.cos(this.h), q = Math.sin(this.h)
    for (let i = 0; i < N * 3; i += 3) { const x = o[i] * s, z = o[i + 2] * s; o[i] = this.x + x * c + z * q; o[i + 1] = this.y + o[i + 1] * s; o[i + 2] = this.z - x * q + z * c }
  }
  // one step. ground(x, z) = height of the floor there, block(p, i) pushes a point out of things
  step(dt, ground, block) {
    const { p, q, t, soft } = this; this.solve(); let loose = this.grip < .999 || !!this.pin
    for (let i = 0; i < N; i++) if (soft[i] > .004) { loose = true; soft[i] *= Math.exp(-3.2 * dt) } else soft[i] = 0
    if (!loose) { q.set(p); p.set(t); this.dt = dt; return }
    const drag = Math.exp(-.35 * dt), g = -9.81 * dt * dt, r = dt / (this.dt || dt); this.dt = dt
    for (let i = 0; i < N; i++) {
      const j = i * 3, k = clamp(this.grip * (1 - soft[i])), pull = k > .995 ? 1 : 1 - Math.pow(1 - k, dt * 30)
      for (let c = 0; c < 3; c++) { const v = (p[j + c] - q[j + c]) * r * drag; q[j + c] = p[j + c]; p[j + c] += clamp(v, -.3, .3) * (1 - pull) + (c === 1 ? g * (1 - pull) : 0) }
      p[j] += (t[j] - p[j]) * pull; p[j + 1] += (t[j + 1] - p[j + 1]) * pull; p[j + 2] += (t[j + 2] - p[j + 2]) * pull
    }
    for (let n = 0; n < 4; n++) {
      for (let s = 0; s < STICKS.length; s++) this.rod(STICKS[s][0], STICKS[s][1], this.len[s], true, n)
      const z = this.size, k = this.k; this.rod(HEAD, PELVIS, this.len[0] * (k === APE ? 1.1 : 1.12), false); this.rod(SL, HL, k.ua * z * .7, false); this.rod(SR, HR, k.ua * z * .7, false); this.rod(TL, FL, k.th * z * .8, false); this.rod(TR, FR, k.th * z * .8, false); this.rod(KL, KR, .14 * z, false); this.rod(HL, CHEST, .22 * z, false); this.rod(HR, CHEST, .22 * z, false)
      if (this.pin) for (const [i, x, y, zz] of this.pin) { p[i * 3] = x; p[i * 3 + 1] = y; p[i * 3 + 2] = zz }
      for (let i = 0; i < N; i++) {
        const j = i * 3, f = ground(p[j], p[j + 2], p[j + 1]) + this.k.r * z * (i === HEAD ? 1.15 : i === CHEST || i === PELVIS ? 1.2 : .8)
        if (p[j + 1] < f && !(this.grip > .9 && i > 8)) { const in_ = f - p[j + 1]; p[j + 1] = f; const fr = Math.min(1, .1 + in_ * 2); q[j] += (p[j] - q[j]) * fr; q[j + 2] += (p[j + 2] - q[j + 2]) * fr; if (q[j + 1] > p[j + 1]) q[j + 1] = p[j + 1]; else q[j + 1] = p[j + 1] - (p[j + 1] - q[j + 1]) * .2 }
        if (block && n === 3) block(p, j, q)
      }
    }
  }
  rod(a, b, l, fixed) { const p = this.p, i = a * 3, j = b * 3; let x = p[j] - p[i], y = p[j + 1] - p[i + 1], z = p[j + 2] - p[i + 2]; const d = Math.hypot(x, y, z) || 1e-5; if (!fixed && d >= l) return; const e = (d - l) / d / (W[a] + W[b]), u = e * W[a], v = e * W[b]; p[i] += x * u; p[i + 1] += y * u; p[i + 2] += z * u; p[j] -= x * v; p[j + 1] -= y * v; p[j + 2] -= z * v }
  // a push in m/s on one point, the others get a share by distance
  hit(i, vx, vy, vz, soft = 1, spread = .35) {
    const p = this.p, dt = this.dt || 1 / 120
    for (let n = 0; n < N; n++) { const d = n === i ? 1 : spread * Math.exp(-1.2 * Math.hypot(p[n * 3] - p[i * 3], p[n * 3 + 1] - p[i * 3 + 1], p[n * 3 + 2] - p[i * 3 + 2])) ; this.q[n * 3] -= vx * d * dt; this.q[n * 3 + 1] -= vy * d * dt; this.q[n * 3 + 2] -= vz * d * dt; this.soft[n] = Math.max(this.soft[n], soft * d) }
  }
  fling(vx, vy, vz, spin = 0) { const p = this.p, q = this.q, dt = this.dt || 1 / 120; for (let n = 0; n < N; n++) { const up = p[n * 3 + 1] - p[1], j = n * 3, s = 1 + up * spin; q[j] = p[j] - vx * s * dt; q[j + 1] = p[j + 1] - vy * dt; q[j + 2] = p[j + 2] - vz * s * dt } }
  speed(i = 0) { const j = i * 3, p = this.p, q = this.q; return Math.hypot(p[j] - q[j], p[j + 1] - q[j + 1], p[j + 2] - q[j + 2]) / (this.dt || 1 / 120) }
  v(i = 0) { const j = i * 3, d = this.dt || 1 / 120; return [(this.p[j] - this.q[j]) / d, (this.p[j + 1] - this.q[j + 1]) / d, (this.p[j + 2] - this.q[j + 2]) / d] }
  snap() { this.solve(); this.p.set(this.t); this.q.set(this.t); this.vel.fill(0); this.soft.fill(0) }
}

// WALKING. ph = 0..1 of the cycle, v = speed. A foot on the ground moves back exactly as fast as the body moves ahead, so nothing slides.
const step1 = (ph, S, lift, duty) => { ph -= Math.floor(ph); if (ph < duty) return [S * (.5 - ph / duty), 0]; const u = (ph - duty) / (1 - duty); return [S * (-.5 + smooth(u)), Math.sin(u * Math.PI) * lift] }
export function walkMan(ph, v, wild = 0, out = new Float32Array(P)) {
  const run = smooth((v - 1.6) / 2), duty = lerp(.62, .4, run), T = lerp(.95, .56, run), S = v * T * duty, L = step1(ph, S, lerp(.1, .3, run), duty), R = step1(ph + .5, S, lerp(.1, .3, run), duty), sw = Math.cos(ph * 2 * Math.PI), am = clamp(v / 3) * .33
  const o = pose(MAN, { y: 1.35 - run * .05 + Math.cos(ph * 4 * Math.PI) * .022 * clamp(v), pitch: lerp(.03, .24, run), twist: -sw * .12 * clamp(v), roll: Math.sin(ph * 2 * Math.PI) * .035, fl: [.1, .09 + L[1], L[0]], fr: [-.1, .09 + R[1], R[0]], hl: [.27, .86 + run * .2 + Math.abs(sw) * .06, -sw * am + .1 + run * .1], hr: [-.27, .86 + run * .2 + Math.abs(sw) * .06, sw * am + .1 + run * .1], nod: run * -.1 })
  if (wild) { const w = ph * 12.6; o[8] = lerp(o[8], .34 + Math.sin(w) * .12, wild); o[9] = lerp(o[9], 1.82 + Math.sin(w * 1.5) * .1, wild); o[10] = lerp(o[10], .1, wild); o[11] = lerp(o[11], -.34 + Math.cos(w) * .12, wild); o[12] = lerp(o[12], 1.82 + Math.cos(w * 1.5) * .1, wild); o[13] = lerp(o[13], .1, wild) }
  out.set(o); return T
}
export function walkApe(ph, v, t = 0, out = new Float32Array(P)) {
  // the stride is what hip and shoulder can reach, a faster walk takes quicker steps: so a planted foot never has to slide
  const run = smooth((v - 2.4) / 3.2), duty = lerp(.62, .27, run), T = Math.min(lerp(1.1, .56, run), lerp(.95, 1.1, run) / Math.max(.1, v * duty)), S = v * T * duty, b = lerp(.5, .12, run), f = (x, l) => step1(ph + x, S, l, duty), L = f(0, .14 + run * .1), R = f(b, .14 + run * .1), l = f(lerp(.22, .5, run), .16 + run * .2), r = f(lerp(.72, .62, run), .16 + run * .2), a = clamp(v / 1.5)
  out.set(pose(APE, { y: 1.235 - run * .085 + Math.cos(ph * (run > .5 ? 2 : 4) * Math.PI + .6) * lerp(.018, .09, run) * a + Math.sin(t * 1.7) * .008 * (1 - a), pitch: Math.sin(ph * 2 * Math.PI + 1) * lerp(.025, .2, run) * a, roll: Math.sin(ph * 2 * Math.PI) * .05 * a * (1 - run), twist: Math.cos(ph * 2 * Math.PI) * .07 * a * (1 - run), nod: -.05 + Math.sin(ph * 2 * Math.PI) * .05 * a,
    fl: [.3, .1 + L[1], -.45 + L[0]], fr: [-.3, .1 + R[1], -.45 + R[0]], hl: [.62, .179 + l[1], .3 + l[0]], hr: [-.62, .179 + r[1], .3 + r[0]], out: .55 })); return T
}
// ACTIONS: moments on a time line, [time, pose]. Between them the pose eases; the spring in aim() adds the weight.
export function play(keys, t, out) { let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++; const a = keys[i], b = keys[i + 1] ?? a; return mix(a[1], b[1], b === a ? 0 : smooth((t - a[0]) / (b[0] - a[0])), out) }
