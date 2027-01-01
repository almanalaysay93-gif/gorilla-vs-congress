// node tests/fight.mjs [seeds]   the bot fights whole sessions without a picture: 50 counted once each, milestones in order, boss last, nobody under the floor.
import fs from 'node:fs'; import assert from 'node:assert'
import { Game, bot } from '../site/js/game.js'
import { floor } from '../site/js/props.js'
const seats = JSON.parse(fs.readFileSync(new URL('../site/assets/seats.json', import.meta.url))), seeds = (process.argv[2] || '1,2,3').split(',').map(Number)
for (const seed of seeds) {
  const ev = {}, got = []; let bad = 0, steps = 0, tm = process.hrtime.bigint(), slow = 0, atBoss = 0
  const G = new Game(seats, (n, d) => { ev[n] = (ev[n] || 0) + 1; if (n === 'boss') atBoss = G.left }, seed); const mem = {}; for (let i = 0; i < 120; i++) G.step(1 / 120, { mx: 0, mz: 0 }); G.wakeAll()
  const immortal = process.argv.includes('--immortal')
  while (!G.won && !G.g.dead && G.time < 1500) { const a = performance.now(); G.step(1 / 120, steps % 2 ? { mx: mem.i?.mx || 0, mz: mem.i?.mz || 0, sprint: mem.i?.sprint } : (mem.i = bot(G, mem))); slow = Math.max(slow, performance.now() - a); steps++; while (G.pending.length) { const n = G.pending.shift(); got.push(n); G.reward(n) } if (G.bossIn === 1) G.startBoss(); if (immortal) G.g.hp = Math.max(G.g.hp, 800)
    if (steps % 60 === 0) for (const m of G.men) { if (m.state === 'mech') continue; const p = m.body.p; for (let k = 0; k < 45; k++) if (!Number.isFinite(p[k])) throw new Error(`NaN ${m.id} ${m.state}`); if (p[1] < floor(p[0], p[2], p[1]) - .3 || p[1] > 9) bad++ } }
  const ms = Number(process.hrtime.bigint() - tm) / 1e6 / steps
  console.log(`seed ${seed}: ${G.won ? 'WON' : G.g.dead ? 'dead' : 'TIME'} ${(G.time / 60).toFixed(1)} min, out ${G.out.size}, hp ${G.g.hp | 0}, bananas ${G.stats.bananas}, laws ${G.stats.laws}, quorum lost ${G.stats.quorum}, best chain ${G.best}, multi ${G.stats.multi}, rage ${G.g.rages}, broken ${G.stats.desks}, step ${ms.toFixed(3)} ms (worst ${slow.toFixed(1)}), under floor ${bad}, left at boss ${atBoss}, milestones ${got.join(' ')}`)
  if (seed === seeds[0]) console.log(JSON.stringify(ev)); if (!G.won) console.log('  stuck on', G.alive.map((m) => m.id + m.state + ' ' + m.x.toFixed(1) + ',' + m.z.toFixed(1)).slice(0, 8).join(' | '), 'greg', G.g.x.toFixed(1), G.g.z.toFixed(1), G.g.act, G.g.held?.kind || G.g.held?.id)
  if (G.won) { assert.equal(G.out.size, 50); assert.deepEqual(got.length ? got : [], [5, 10, 15, 20, 25, 30, 35, 40, 45, 50].slice(0, got.length)); assert.equal(atBoss, 5 - Math.max(0, 0) , 'four and the Speaker at the boss'); } assert.equal(bad, 0)
}
