// THINGS: desks, chairs, cases, folders. A box with weight that stands still until somebody moves it. No three.js in here.
export const DAIS = [[7, 2.5, 7.5, .22], [6.7, 2.72, 7.28, .44], [6.4, 2.95, 7.05, .66], [6.1, 3.17, 6.82, .88]]
export const HALL = { x: 11.15, z0: -10.15, z1: 7.65 }
export const BENCH = { x: 4.25, z0: 4.45, z1: 5.55, top: 2.05 }
// the floor at a place. feet = how high the asker is now: nobody is lifted onto the bench from below
export function floor(x, z, feet = 9) {
  let h = 0; const a = Math.abs(x)
  for (const [w, z0, z1, y] of DAIS) if (a < w && z > z0 && z < z1) h = y
  if (feet > BENCH.top - .35 && a < BENCH.x && z > BENCH.z0 && z < BENCH.z1) h = BENCH.top
  return h
}
export const KIND = {
  desk: { half: [.69, .43, .34], mass: 60, hp: 70 }, chair: { half: [.33, .55, .32], mass: 16, hp: 60 }, lectern: { half: [.92, .67, .4], mass: 110, hp: 190 },
  case: { half: [.2, .14, .06], mass: 3, hp: 99 }, folder: { half: [.13, .015, .17], mass: .5, hp: 99 }, mic: { half: [.03, .03, .2], mass: .5, hp: 99 }, phone: { half: [.04, .08, .01], mass: .2, hp: 99 }, cash: { half: [.1, .06, .05], mass: .6, hp: 99 }, plank: { half: [.4, .02, .12], mass: 5, hp: 99 }, gold: { half: [.13, .05, .07], mass: 9, hp: 99 }, hunk: { half: [.25, .2, .2], mass: 30, hp: 99 }, rocket: { half: [.06, .06, .3], mass: 4, hp: 99 },
}
let ids = 0
export class Prop {
  constructor(kind, x, y, z, a = 0) { const k = KIND[kind]; this.id = ids++; this.kind = kind; this.half = k.half; this.mass = k.mass; this.hp = k.hp; this.x = x; this.y = y; this.z = z; this.q = [0, Math.sin(a / 2), 0, Math.cos(a / 2)]; this.v = [0, 0, 0]; this.w = [0, 0, 0]; this.a = a; this.fixed = true; this.held = false; this.gone = false; this.by = null; this.age = 0; this.still = 0; this.hits = new Set() }
  wake(vx = 0, vy = 0, vz = 0, spin = 2) { this.fixed = false; this.still = 0; this.v[0] += vx; this.v[1] += vy; this.v[2] += vz; const s = (k) => Math.sin(this.id * 12.9 + k * 78.2 + this.age * 31) * spin; this.w[0] += vz * .6 + s(1); this.w[1] += s(2); this.w[2] += -vx * .6 + s(3) }
  rot(v) { const [x, y, z, w] = this.q, a = y * v[2] - z * v[1] + w * v[0], b = z * v[0] - x * v[2] + w * v[1], c = x * v[1] - y * v[0] + w * v[2]; return [v[0] + 2 * (y * c - z * b), v[1] + 2 * (z * a - x * c), v[2] + 2 * (x * b - y * a)] }
  get speed() { return Math.hypot(...this.v) }
  step(dt) {
    if (this.fixed || this.held || this.gone) return; this.age += dt
    const { v, w, q, half } = this; v[1] -= 9.81 * dt; this.x += v[0] * dt; this.y += v[1] * dt; this.z += v[2] * dt
    const [x, y, z, k] = q, h = dt / 2; q[0] += h * (w[0] * k + w[1] * z - w[2] * y); q[1] += h * (w[1] * k + w[2] * x - w[0] * z); q[2] += h * (w[2] * k + w[0] * y - w[1] * x); q[3] += h * (-w[0] * x - w[1] * y - w[2] * z); const n = Math.hypot(...q); for (let i = 0; i < 4; i++) q[i] /= n
    const I = this.mass * (half[0] ** 2 + half[1] ** 2 + half[2] ** 2) / 3 * 1.1, H = HALL; let deep = 0, on = 0
    for (let c = 0; c < 8; c++) {                                                          // the corners against the floor
      const r = this.rot([c & 1 ? half[0] : -half[0], c & 2 ? half[1] : -half[1], c & 4 ? half[2] : -half[2]]), g = floor(this.x + r[0], this.z + r[2], this.y + r[1] + .3), d = g - this.y - r[1]; if (d < 0) continue
      on++; deep = Math.max(deep, d); const vx = v[0] + w[1] * r[2] - w[2] * r[1], vy = v[1] + w[2] * r[0] - w[0] * r[2], vz = v[2] + w[0] * r[1] - w[1] * r[0]
      if (vy < 0) this.push(r, 0, -vy * (vy < -1.2 ? 1.28 : 1) / (1 / this.mass + (r[0] * r[0] + r[2] * r[2]) / I), 0, I)
      const s = Math.hypot(vx, vz); if (s > .01) { const j = Math.min(.45 * this.mass * Math.max(9.81 * dt * 2, -vy), s / (1 / this.mass + r[1] * r[1] / I) * .5) / s; this.push(r, -vx * j, 0, -vz * j, I) }
    }
    this.y += deep * .6; const e = Math.max(half[0], half[2]) * .8
    if (this.x > H.x - e) { this.x = H.x - e; v[0] *= -.35 } if (this.x < -H.x + e) { this.x = -H.x + e; v[0] *= -.35 } if (this.z > H.z1 - e) { this.z = H.z1 - e; v[2] *= -.35 } if (this.z < H.z0 + e) { this.z = H.z0 + e; v[2] *= -.35 }
    const f = Math.exp(-(on ? 1.8 : .15) * dt); w[0] *= f; w[1] *= f; w[2] *= f; if (on) { const s = this.speed + Math.hypot(...w) * .3; this.still = s < .35 ? this.still + dt : 0; if (this.still > .4) { this.fixed = true; v.fill(0); w.fill(0); this.hits.clear(); this.by = null } }
  }
  push(r, x, y, z, I) { const m = this.mass, v = this.v, w = this.w; v[0] += x / m; v[1] += y / m; v[2] += z / m; w[0] += (r[1] * z - r[2] * y) / I; w[1] += (r[2] * x - r[0] * z) / I; w[2] += (r[0] * y - r[1] * x) / I }
  // standing things are walls for feet: moves the circle (x, z, r) out of the box. Gives back the push or null
  wall(x, z, r) {
    const f = this.rot([1, 0, 0]), n = Math.hypot(f[0], f[2]); let hx = this.half[0], hz = this.half[2], c = 1, s = 0
    if (n > .5) { c = f[0] / n; s = f[2] / n } const up = Math.abs(this.rot([0, 1, 0])[1]); if (up < .6) { hz = Math.max(this.half[1], this.half[2]) * .9 }
    const dx = x - this.x, dz = z - this.z, a = dx * c + dz * s, b = -dx * s + dz * c, px = Math.max(-hx, Math.min(hx, a)), pz = Math.max(-hz, Math.min(hz, b)); let ex = a - px, ez = b - pz, d = Math.hypot(ex, ez)
    if (d > r) return null
    if (d < 1e-4) { const ux = hx - Math.abs(a) + r, uz = hz - Math.abs(b) + r; if (ux < uz) { ex = Math.sign(a) || 1; ez = 0; d = r - ux } else { ex = 0; ez = Math.sign(b) || 1; d = r - uz } } else { ex /= d; ez /= d }
    const m = r - d; return [(ex * c - ez * s) * m, (ex * s + ez * c) * m]
  }
  get top() { return this.y + Math.abs(this.rot([this.half[0], 0, 0])[1]) + Math.abs(this.rot([0, this.half[1], 0])[1]) + Math.abs(this.rot([0, 0, this.half[2]])[1]) }
}
