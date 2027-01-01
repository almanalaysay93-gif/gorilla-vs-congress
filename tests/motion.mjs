// node tests/motion.mjs   contact check of the walks: a foot or knuckle on the floor must not slide, sink or hover; joints must not jump.
import { APE, MAN, Body, FL, FR, HL, HR, KL, KR, EL, ER, P, walkApe, walkMan } from '../site/js/body.js'
const run = (name, kind, walk, v, pts, rest, w) => {
  const b = new Body(kind), g = new Float32Array(P), dt = 1 / 120; let ph = 0, z = 0, n = 0, slide = 0, worst = 0, sink = 0, hover = 9, jerk = 0, over = 0; const last = {}, pv = {}
  for (let i = 0; i < 1400; i++) { const T = walk(ph, v, kind === APE ? i * dt : 0, g); ph += dt / T; z += v * dt; b.aim(g, dt, w); Object.assign(b, { x: 0, y: 0, z }); b.step(dt, () => 0); if (i < 400) continue
    for (const q of pts) { const h = b.p[q * 3 + 1] - rest[q], zz = b.p[q * 3 + 2]; sink = Math.min(sink, h); if (h < .02 && last[q]?.h < .02) { const s = Math.abs(zz - last[q].z) / dt; slide += s; worst = Math.max(worst, s); n++ } hover = Math.min(hover, h); last[q] = { z: zz, h } }
    for (const q of [KL, KR, EL, ER]) { const c = [0, 1, 2].map((k) => b.p[q * 3 + k] - (k === 2 ? z : 0)), o = pv[q]; if (o) { const a = c.map((x, k) => (x - o.c[k]) / dt); if (o.a) jerk = Math.max(jerk, Math.hypot(...a.map((x, k) => x - o.a[k])) / dt); pv[q] = { c, a } } else pv[q] = { c } } }
  console.log(`${name.padEnd(16)} v ${v.toFixed(1)}  contact ${(100 * n / 1000 / pts.length).toFixed(0)}%  slide mean ${(slide / Math.max(1, n)).toFixed(2)} m/s worst ${worst.toFixed(2)}  sink ${(sink * 100).toFixed(1)} cm  lowest ${(hover * 100).toFixed(1)} cm  joint accel ${jerk.toFixed(0)} m/s2`); return slide / Math.max(1, n)
}
const a = { [FL]: .1, [FR]: .1, [HL]: .179, [HR]: .179 }, m = { [FL]: .09, [FR]: .09 }; let bad = 0
for (const v of [1.5, 3.7, 7.6]) bad = Math.max(bad, run('Greg feet', APE, walkApe, v, [FL, FR], a, 38) / v, run('Greg knuckles', APE, walkApe, v, [HL, HR], a, 38) / v)
for (const v of [.9, 2.6, 4.2]) bad = Math.max(bad, run('member feet', MAN, walkMan, v, [FL, FR], m, 24) / v)
console.log('worst mean slide, share of the speed:', bad.toFixed(2)); if (bad > .3 && !process.argv.includes('--show')) process.exit(1)
