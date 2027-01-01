// LIPS: mouth shapes read from the real voices by Rhubarb Lip Sync (tools/lips.py), blended into jaw, wide and round
const LIPS = await fetch('assets/lips.json').then((r) => r.json()).catch(() => ({}))
const SHAPE = { A: [0, 0, .1], B: [.14, .55, 0], C: [.5, .25, 0], D: [.92, .15, 0], E: [.5, 0, .45], F: [.2, 0, .95], G: [.1, .3, 0], H: [.45, .1, 0], X: [0, 0, 0] }
export const speaks = (clip) => !!LIPS[clip]
export function lips(clip, t) {                                                                 // null when the line is over
  const L = LIPS[clip]; if (!L || t < 0 || t > L[L.length - 1][0] + .25) return null; let i = 0; while (i < L.length - 1 && L[i + 1][0] <= t) i++
  const a = SHAPE[L[i][1]], n = L[i + 1], b = n ? SHAPE[n[1]] : SHAPE.X, k = n ? Math.max(0, 1 - (n[0] - t) / .07) : 0, m = (j) => a[j] + (b[j] - a[j]) * k; return { jaw: m(0), wide: m(1), round: m(2) }
}
