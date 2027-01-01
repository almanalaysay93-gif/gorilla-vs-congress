// THE RULES of 1 against 50. Numbers only, no picture: main.js draws it, tests/fight.mjs plays it in node.
// Everything that the player should see or hear leaves through on(name, data).
import { APE, MAN, Body, P, PELVIS, CHEST, HEAD, HL, HR, N, clamp, lerp, mix, play, smooth, walkApe, walkMan, wrap } from './body.js'
import { ACT, BLOCK, FALL, HEAVY, HOLD, MEN, UP } from './acts.js'
import { BENCH, HALL, KIND, Prop, floor } from './props.js'

export const ROLE = {
  'Congressman': { name: 'Congressman', hp: 60, brave: .42, melee: .6, toss: .5, item: 'folder', harm: 24 }, 'Senator': { name: 'Senator', hp: 88, brave: .6, melee: .5, toss: .25, item: 'folder', harm: 30, speech: true },
  'Corrupt-official': { name: 'Corrupt official', hp: 60, brave: .38, melee: .35, toss: .8, item: 'cash', harm: 22, thief: true, fake: .8 }, 'Influencer': { name: 'Political influencer', hp: 46, brave: .2, melee: .1, toss: .25, item: 'phone', harm: 16, film: true },
  'Retired-general': { name: 'Retired general', hp: 120, brave: .85, melee: .9, toss: .2, item: 'case', harm: 40, guard: true }, 'Billionaire': { name: 'Billionaire', hp: 64, brave: .15, melee: .1, toss: .9, item: 'gold', harm: 34, shield: 60, fake: .4 },
  'Deputy-Speaker': { name: 'Deputy Speaker', hp: 140, brave: .9, melee: .6, toss: .4, item: 'mic', harm: 36, speech: true }, 'Supreme-Speaker': { name: 'Supreme Speaker', hp: 9999, brave: 1, melee: 0, toss: 0, item: 'mic', harm: 0 },
}
export const MODEL = ['Patron', 'Veteran', 'Heir', 'Fixer', 'Enforcer']
const NAMES = 'Bong Kupitero,Lolo Tanggero,Jun-Jun Mana,Atty. Palusot,Hepe Bantayog,Don Lagay,Manong Komite,Junior Dinastia,Kuya Kickback,Gov. Bakal,Tito Boy Pondo,Ka Ernesto Sesyon,Baby Apelyido,Engr. Tubo,Sen. Kamao,Mang Pork Barrel,Dr. Filibuster,Migs Selfie,Totoy Lusot,Dep. Spkr. Martilyo,Boss Overprice,Apo Ghost,Chito Resibo,Ninong Bidding,Col. Komisyon,Datu Suhol,Lakay Patong,Jet Junket,Rep. Absent,Cong. Tulog,Bogart Vlog,Lolo Reels,Chad Campaign,Nonoy Trending,Max Photobomb,Papa Viral,Don Offshore,Third Yate,Mr. Shell Company,Tycoon Tapalan,Hen. Kalasag,Hen. Gunita,Hen. Taktika,Hen. Pensyon,Hen. Atras,Cong. Insertion,Lolo Quorum,JR Epal,Sen. Recess,Supreme Speaker'.split(',')
export const MOTIONS = [
  { id: 'tax', name: 'BANANA TAX', text: 'Bananas heal half for 25 s' }, { id: 'anti', name: 'ANTI-GORILLA ACT', text: 'Greg takes 40% more damage for 20 s' }, { id: 'budget', name: 'EMERGENCY BUDGET', text: 'New equipment for everybody' },
  { id: 'recess', name: 'MANDATORY RECESS', text: 'They run for merienda' }, { id: 'immune', name: 'PARLIAMENTARY IMMUNITY', text: 'Five members cannot be hurt for 12 s' }, { id: 'probe', name: 'INVESTIGATION COMMITTEE', text: 'Attackers stop to ask why they are losing' } ]
export const REWARD = {
  5: { id: 'double', time: 10, name: 'DOUBLE DAMAGE', head: 'PARA SA FLOOD CONTROL PROJECT!' }, 10: { id: 'stamina', time: 10, name: 'UNLIMITED STAMINA', head: 'PARA SA MGA SUHOL!' }, 15: { id: 'fill', name: 'RAGE FULL', head: 'PARA SA CONFIDENTIAL FUNDS!' }, 20: { id: 'strong', time: 10, name: 'SUPER STRENGTH', head: 'PARA SA MGA GHOST PROJECT!' }, 25: { id: 'heal', name: 'FULL HEALTH', head: 'PARA SA MAHAL NA BIGAS!' },
  30: { id: 'speed', time: 10, name: 'SUPER SPEED', head: 'PARA SA TRAFFIC SA EDSA!' }, 35: { id: 'wave', time: 10, name: 'SHOCKWAVE PUNCHES', head: 'PARA SA MGA POLITICAL DYNASTY!' }, 40: { id: 'iron', time: 10, name: 'DAMAGE IMMUNITY', head: 'PARA SA BUWIS NG MANGGAGAWA!' }, 45: { id: 'burst', time: 15, name: 'UNLIMITED RAGE', head: 'PARA SA MGA PANGAKONG NAPAKO!' }, 50: { id: 'win', name: 'SESSION ADJOURNED', head: 'PARA SA LAHAT NG PILIPINONG NAGTATRABAHO NANG MARANGAL!' },
}
const G = 9.81, far = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), CX = 46, CZ = 37, cell = (x, z) => clamp(Math.floor((x + 11.5) * 2), 0, CX - 1) + CX * clamp(Math.floor((z + 10.5) * 2), 0, CZ - 1)
const LECTERN = { x: 0, z: 3.77 }, BUNCH = { banana: 150, golden: 500, bunch: 800 }

export class Game {
  constructor(seats, on = () => {}, seed = 7) { this.on = on; this.seats = seats; this.seed = seed; this.reset() }
  rnd() { let t = this.seed += 0x6D2B79F5; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296 }
  pick(a) { return a[Math.floor(this.rnd() * a.length)] }
  reset() {
    const g = this.g = { body: new Body(APE), x: 0, y: 0, z: -6.3, h: 0, vx: 0, vy: 0, vz: 0, hp: 2500, max: 2500, st: 100, rage: 0, raging: 0, rages: 0, act: null, name: '', t: 0, done: new Set(), held: null, air: false, ph: 0, combo: 0, queue: null, block: 0, safe: 0, rest: 0, bananas: 1, golden: 0, buff: {}, dead: false, spin: 0, lock: null, slaps: 0 }
    this.time = 0; this.score = 0; this.chain = 0; this.chainT = 0; this.best = 0; this.recent = []; this.stats = { thrown: 0, desks: 0, damage: 0, bananas: 0, laws: 0, quorum: 0, multi: 0, hits: 0, counters: 0 }
    this.props = []; this.food = []; this.out = new Set(); this.pending = []; this.vote = null; this.voteIn = 42; this.lastMotion = -1; this.law = {}; this.boss = null; this.bossIn = 0; this.won = false; this.hitstop = 0; this.field = new Int16Array(CX * CZ); this.fieldT = 0; this.stunt = null; this.rings = []; this.think = 0; this.tokens = 0
    this.lectern = new Prop('lectern', 0, .88 + .67, LECTERN.z); this.props.push(this.lectern)
    this.men = this.seats.map((s, i) => {
      const c = Math.cos(s.a), n = Math.sin(s.a), at = (x, z) => [s.x + x * c + z * n, s.z - x * n + z * c], boss = s.id === 50; const [cx, cz] = at(0, -1.19), [mx, mz] = at(0, -1.13)
      const desk = new Prop('desk', s.x, .43, s.z, s.a), chair = new Prop('chair', cx, .55, cz, s.a); desk.seat = s.id; this.props.push(desk, chair)
      const R = ROLE[s.role], size = [1, 1.0, 1.01, .97, 1.05][i % 5] * (.97 + this.rnd() * .06), m = { id: s.id, name: NAMES[s.id - 1], role: s.role, R, model: MODEL[i % 5], body: new Body(MAN, size), size, x: mx, y: 0, z: mz, h: s.a, vx: 0, vz: 0, hp: R.hp * 1.9, max: R.hp * 1.9, shield: R.shield || 0, state: 'sit', t: this.rnd() * 9, ph: this.rnd(), chair, desk, brave: clamp(R.brave + (this.rnd() - .5) * .25), moral: 1, cool: 2 + this.rnd() * 5, item: this.rnd() < .4 ? 'case' : R.item, seed: this.rnd(), jaw: 0, fear: 0, goal: null, stuck: 0, face: 0, held: false, out: false, pair: new Map(), same: 0, lastHit: '', immune: 0, hand: null }
      if (boss) { m.x = 0; m.z = 4.28; m.y = .88; m.h = Math.PI; m.state = 'preside'; m.protected = true }
      m.body.now.set(boss ? MEN.speech : MEN.sit); this.place(m); m.body.snap(); return m
    })
    for (const [k, x, z] of [['banana', -9.8, -7.5], ['banana', 9.8, -7.6], ['banana', 0, -3.2], ['golden', 0, 6.6], ['banana', -7.6, 5], ['banana', 7.6, 5], ['banana', -3.9, -3.3], ['banana', 3.9, -3.3]]) this.drop(k, x, z)
    Object.assign(g.body, { x: g.x, y: 0, z: g.z, h: 0 }); g.body.snap()
  }
  get left() { return 50 - this.out.size }
  get alive() { return this.men.filter((m) => !m.out) }
  drop(kind, x, z, pop = false) { const f = { kind, x: clamp(x, -HALL.x + .5, HALL.x - .5), z: clamp(z, HALL.z0 + .6, HALL.z1 - .6), y: 0, t: 0, pop, gone: false }; f.y = floor(f.x, f.z, 1); this.food.push(f); return f }
  place(m) { const b = m.body; b.x = m.x; b.y = m.y; b.z = m.z; b.h = m.h }
  has(b) { return (this.g.buff[b] || 0) > 0 || this.g.buff[b] === true }
  get power() { return (this.has('double') ? 2 : 1) * (this.g.raging > 0 ? 1.6 : 1) }
  get strong() { return (this.has('strong') ? 1.6 : 1) * (this.g.raging > 0 ? 1.3 : 1) }

  // ---- one step of 1/120 s. i = what the player wants: mx mz (direction in the world), sprint, block, aim [x, z], and pressed once: light heavy grab throw jump dodge roar rage eat taunt drop
  step(dt, i) {
    if (this.hitstop > 0) { this.hitstop -= dt; dt *= .06 }
    this.time += dt; this.chainT -= dt; if (this.chainT <= 0 && this.chain) { this.chain = 0; this.recent.length = 0 }
    if (--this.think <= 0) { this.think = 12; this.plan() }
    this.greg(dt, i); for (const m of this.men) this.man(m, dt); this.things(dt); this.voting(dt); if (this.boss) this.mech(dt)
    for (const r of this.rings) { r.t += dt } this.rings = this.rings.filter((r) => r.t < r.life)
    if (!this.boss && !this.bossIn && this.out.size >= 45 && !this.g.dead) { this.bossIn = 1 }
  }

  // ---- GREG
  greg(dt, i) {
    const g = this.g, b = g.body
    for (const k in g.buff) if (g.buff[k] !== true) { g.buff[k] -= dt; if (g.buff[k] <= 0) delete g.buff[k] }
    for (const k in this.law) { this.law[k] -= dt; if (this.law[k] <= 0) { delete this.law[k]; this.on('lawEnd', k) } }
    g.safe -= dt; g.rest += dt; if (g.raging > 0) { g.raging -= dt; g.rage = 100 * clamp(g.raging / g.rageFull); if (g.raging <= 0) { g.rage = 0; this.on('rageEnd') } }
    if (g.dead) { b.grip = 0; b.step(dt, floor, this.block); return }
    if (g.rest > .7) g.st = Math.min(100, g.st + 26 * dt)
    const A = g.act && ACT[g.act]
    if (i.light || i.heavy || i.grab || i.throw || i.jump || i.dodge || i.roar || i.rage || i.eat || i.taunt) { g.queue = ['rage', 'dodge', 'eat', 'throw', 'grab', 'roar', 'jump', 'heavy', 'light', 'taunt'].find((k) => i[k]); g.queueT = .32 }
    g.block = i.block && !g.held && !A && !g.air ? g.block + dt : 0
    if (g.queue) { g.queueT -= dt; if (!A || g.t >= (A.next ?? 9) || (g.act === 'hurt' && g.t > .1) || (g.queue === 'dodge' && g.t > (A.hit ?? 0) + .04 && !g.air)) { const q = g.queue; g.queue = null; this.start(q, i) } else if (g.queueT < 0) g.queue = null }
    // feet
    const fast = (this.has('speed') ? 1.45 : 1) * (g.raging > 0 ? 1.2 : 1), want = Math.hypot(i.mx, i.mz), a = g.act && ACT[g.act], can = !a || g.t > (a.next ?? 9), run = i.sprint && g.st > 1 && !g.held && want > .1
    let top = (run ? 7.6 : g.held ? 3.1 : g.block ? 1.6 : 3.7) * fast * Math.min(1, want)
    if (run && can && !this.free) this.tire(11 * dt)
    let wx = want > .05 ? i.mx / want * top : 0, wz = want > .05 ? i.mz / want * top : 0, grip = g.air ? 2.2 : 13
    if (!can) { const s = Math.sin(g.h), c = Math.cos(g.h), go = a.dash && g.t < a.to ? a.dash * fast : a.roll ? lerp(10, 3, g.t / a.dur) : a.go && g.t < (a.hit ?? a.grab ?? .2) ? a.go : 0; wx = (a.roll ? g.rx : s) * go; wz = (a.roll ? g.rz : c) * go; grip = a.air ? .6 : a.dash || a.roll ? 20 : 15 }
    const dv = Math.hypot(wx - g.vx, wz - g.vz), mv = Math.min(dv, grip * (dv > 4 ? 1.5 : 1) * dt * (grip > 14 ? 3 : 1.5)); if (dv > 1e-4) { g.vx += (wx - g.vx) / dv * mv; g.vz += (wz - g.vz) / dv * mv }
    g.x += g.vx * dt; g.z += g.vz * dt
    const sp = Math.hypot(g.vx, g.vz); let turn = 0
    if (can && sp > .25) { turn = wrap(Math.atan2(g.vx, g.vz) - g.h); g.h += clamp(turn, -1, 1) * Math.min(1, (run ? 7 : 9) * dt) * (Math.abs(turn) > 1 ? Math.abs(turn) : 1) } else if (a && g.target && g.t < (a.hit ?? .2)) { turn = wrap(Math.atan2(g.target.x - g.x, g.target.z - g.z) - g.h); g.h += turn * Math.min(1, 16 * dt) }
    g.lean = lerp(g.lean || 0, clamp(turn * sp * .05, -.22, .22), Math.min(1, 6 * dt))
    this.walls(g, .62, sp, !!(a && a.dash) || (run && sp > 5.5) || g.raging > 0)
    const f = floor(g.x, g.z, g.y)
    if (g.air) { g.vy -= G * 1.55 * dt; g.y += g.vy * dt; if (g.y <= f) { g.y = f; g.air = false; if (g.act === 'slam') this.start('land'); else { this.on('land', { x: g.x, z: g.z, v: g.vy }); g.act = null } } } else if (f < g.y - .5) { g.air = true; g.vy = 0 } else g.y += (f - g.y) * Math.min(1, 14 * dt)
    // the pose
    const T = walkApe(g.ph, sp, this.time, this.walk ||= new Float32Array(P)); if (!g.air) g.ph += dt / T * clamp(sp * 1.2); let goal = this.walk, w = sp > .4 ? 38 : 16
    if (this.stepMark !== Math.floor(g.ph * 4) && sp > .6 && !g.air) { this.stepMark = Math.floor(g.ph * 4); this.on('foot', { v: sp, x: g.x, z: g.z }) }
    if (a) { g.t += dt; play(a.keys, g.t, goal = this.pose ||= new Float32Array(P)); w = a.dash || a.roll ? 24 : 42; this.strike(a); if (g.t >= a.dur) { g.act = null; if (a.grab && !g.held) g.combo = 0 } }
    else if (g.air) goal = FALL
    else if (g.block) { goal = BLOCK; w = 30 }
    else if (g.held) { mix(this.walk, g.held.half ? HEAVY : HOLD, 1, goal = this.pose ||= new Float32Array(P)); for (let k = 14; k < 20; k++) goal[k] = this.walk[k]; goal[15] += 0; goal[16] += .5; goal[19] += .5; w = 18 }
    else if (sp < .5 && (this.near < 4 || this.chain)) { goal = UP; w = 9 }
    b.aim(goal, dt, w, a ? .78 : .85); b.now[4] += (g.lean || 0) * dt * 12; Object.assign(b, { x: g.x, y: g.y, z: g.z, h: g.h }); b.step(dt, floor)
    if (g.held) this.carry(dt)
    for (const f of this.food) if (!f.gone && !f.by && Math.hypot(f.x - g.x, f.z - g.z) < 1.1 && g.y - f.y < 1) { f.gone = true; if (f.kind === 'banana' && g.bananas < 9) g.bananas++; else if (f.kind === 'golden') g.golden++; else this.heal(BUNCH[f.kind]); this.on('pick', f) }
  }
  get free() { return this.has('stamina') || this.g.raging > 0 }
  tire(n) { const g = this.g; if (this.free) return; g.st = Math.max(0, g.st - n); g.rest = 0 }
  heal(n) { const g = this.g; g.hp = Math.min(g.max, g.hp + n * (this.law.tax ? .5 : 1)) }
  start(q, i = {}) {
    const g = this.g; let n = q; g.target = null
    if (q === 'rage') { if (g.rage < 100 || g.raging > 0) return; g.rages++; g.rageFull = g.raging = g.rages === 1 ? 15 : 12; this.on('rage', { first: g.rages === 1 }) }
    if (q === 'jump') { if (g.air || g.held) return; g.vy = 7.4; g.air = true; g.act = null; this.on('jump'); return }
    if (q === 'eat') { if (!g.bananas && !g.golden) { this.on('noBanana'); return } if (g.held) return }
    if (q === 'light') n = g.held ? (g.held.half ? 'throw' : 'slap') : g.air ? 'slam' : ['hookL', 'hookR', 'backL', 'upR'][g.combo % 4]
    if (q === 'heavy') n = g.held ? (g.held.half ? 'throw' : 'whip') : g.air ? 'slam' : Math.hypot(g.vx, g.vz) > 5.2 ? 'tackle' : g.combo >= 2 ? 'smash' : 'hammer'
    if (q === 'grab' && g.held) n = 'throw'; if (q === 'throw' && !g.held) return
    if (q === 'dodge' && g.held) return
    const a = ACT[n]; if (!a) return
    if (a.stam && !this.free) { if (g.st < Math.min(a.stam, 10)) { this.on('tired'); if (q === 'heavy') { n = 'hookR' } else return } else this.tire(a.stam) }
    if (n === 'slam' && g.vy > 2) g.vy += 1.4; else if (n === 'slam') g.vy = Math.min(g.vy, -4)
    g.act = n; g.t = 0; g.done = new Set(); g.fired = false; g.combo = q === 'light' ? g.combo + 1 : 0; if (n === 'hookL' || n === 'hookR' || n === 'backL') g.comboT = this.time
    if (a.roll) { const l = Math.hypot(i.mx || 0, i.mz || 0); g.rx = l > .1 ? i.mx / l : Math.sin(g.h); g.rz = l > .1 ? i.mz / l : Math.cos(g.h); g.h = Math.atan2(g.rx, g.rz); g.safe = Math.max(g.safe, .3) }
    if (a.safe) g.safe = Math.max(g.safe, a.dur)
    if (!a.roll && n !== 'land' && n !== 'eat') g.target = i.target || this.nearest(a.grab ? 2.9 : 3.2, i.aim)
    if (n === 'throw' && i.aim) { const t = this.thrown(i.aim); g.target = t || { x: g.x + i.aim[0] * 9, z: g.z + i.aim[1] * 9, y: 1, spot: true } }
    this.on('act', n)
  }
  nearest(r, aim) { const g = this.g; let best = null, s = 1e9; const all = this.boss && !this.boss.gone ? [...this.men, this.boss] : this.men; for (const m of all) { if (m.out || m.held || (m.state === 'preside') || m.state === 'mech') continue; const d = far(m, g), dx = (m.x - g.x) / (d || 1), dz = (m.z - g.z) / (d || 1), f = aim ? aim[0] * dx + aim[1] * dz : Math.sin(g.h) * dx + Math.cos(g.h) * dz, low = m.state === 'down' ? 1.3 : 0, v = d - f * 1.5 + low; if (d < r + (m.boss ? 1.4 : 0) && v < s) { s = v; best = m } } return best }
  thrown(aim) { const g = this.g; let best = null, s = -1; const all = this.boss && !this.boss.gone ? [...this.men, this.boss] : this.men; for (const m of all) { if (m.out || m === g.held || m.state === 'down' || m.state === 'preside' || m.state === 'mech') continue; const d = far(m, g); if (d < 1.5 || d > 15) continue; const f = (aim[0] * (m.x - g.x) + aim[1] * (m.z - g.z)) / d; let crowd = 0; if (f > .9) for (const o of this.men) if (!o.out && far(o, m) < 1.8) crowd++; const v = f * 3 + crowd * .05 - d * .02; if (f > .9 && v > s) { s = v; best = m } } return best }
  strike(a) {
    const g = this.g, hitNow = a.hit !== undefined && g.t >= a.hit && !g.fired, slide = a.from !== undefined && g.t > a.from && g.t < a.to
    if (a.eat && g.t > a.eat && !g.fired) { g.fired = true; const gold = g.hp < g.max - 700 && g.golden > 0 || !g.bananas; if (gold) g.golden--; else g.bananas--; this.stats.bananas++; this.heal(gold ? 500 : 150); this.on('eat', { gold }) }
    if (a.grab && g.t > a.grab && !g.fired) { g.fired = true; this.take() }
    if (a.let && g.t > a.let && !g.fired) { g.fired = true; this.hurl() }
    if (a.slap && hitNow) { g.fired = true; const m = g.held; if (m && !m.half) { g.slaps++; m.body.hit(HEAD, Math.cos(g.h) * 9, 1, -Math.sin(g.h) * 9, .9, .2); this.hurtMan(m, 9 * this.power, 'slap', true); this.on('slap', { x: m.x, y: m.body.p[7], z: m.z, n: g.slaps }); if (m.hp <= 0) { g.held = null; m.held = false; m.body.pin = null; this.down(m, Math.sin(g.h) * 3, 2, Math.cos(g.h) * 3); this.defeat(m, 'slap') } } return }
    if (a.whip && hitNow && g.held) { const m = g.held; g.held = null; m.held = false; m.body.pin = null; g.done.add(m.id); this.down(m, Math.sin(g.h) * 2, 5, Math.cos(g.h) * 2); this.hurtMan(m, 70 * this.power, 'whip') }
    if (!hitNow && !slide) return
    if (hitNow) { g.fired = true; if (a.quake) { this.on('quake', { x: g.x + Math.sin(g.h) * (a.arc > 5 ? 0 : 1.3), z: g.z + Math.cos(g.h) * (a.arc > 5 ? 0 : 1.3), y: g.y, n: a.quake, r: a.reach }) } }
    const reach = a.reach * (this.has('wave') && !a.dash ? 1.7 : 1); let n = 0, s = Math.sin(g.h), c = Math.cos(g.h); if (this.has('wave') && hitNow) this.on('wave', { x: g.x + s, z: g.z + c })
    for (const m of this.men) {
      if (m.out || m.held || g.done.has(m.id) || m.state === 'mech') continue; if (m.state === 'down' && !a.floor) continue
      const dx = m.x - g.x, dz = m.z - g.z, d = Math.hypot(dx, dz); if (d > reach + .25 || Math.abs(m.y - g.y) > 1.6) continue; if (d > .5 && a.arc < 5 && Math.abs(wrap(Math.atan2(dx, dz) - g.h)) > a.arc) continue
      g.done.add(m.id); if (!a.wide && n) continue; n++
      const e = a.arc > 5 ? [dx / (d || 1), dz / (d || 1)] : [s * .8 + dx / (d || 1) * .4, c * .8 + dz / (d || 1) * .4], fall = a.arc > 5 ? 1 - .45 * d / reach : 1
      this.blow(m, a.dmg * fall * this.power, e[0], e[1], a.push * this.strong * fall, a.lift * fall, g.act)
      if (a.fear) m.moral -= a.fear
    }
    if (this.boss && !g.done.has('boss') && !this.boss.gone) { const o = this.boss, d = far(o, g); if (d < reach + 1.25 && (a.arc > 5 || Math.abs(wrap(Math.atan2(o.x - g.x, o.z - g.z) - g.h)) < a.arc + .2)) { g.done.add('boss'); n++; this.hitBoss(a.dmg * this.power, a.quake || a.wide ? 1 : 0, g.act) } }
    for (const p of this.props) { if (p.gone || p.held || g.done.has(p) || p.mass < 10) continue; const dx = p.x - g.x, dz = p.z - g.z, d = Math.hypot(dx, dz); if (d > reach + .2 || (a.arc < 5 && Math.abs(wrap(Math.atan2(dx, dz) - g.h)) > a.arc)) continue; if (!a.wide && (n || g.target)) continue; g.done.add(p); this.smash(p, a.dmg * (this.has('strong') ? 1.5 : 1), dx / (d || 1), dz / (d || 1), a.push * this.strong, 'greg') }
    if (n) { this.stats.hits++; this.hitstop = Math.max(this.hitstop, a.dmg > 45 ? .085 : .045); if (n > 2) this.points(n * 40, n + ' SA ISANG HAMPAS'); this.on('hit', { n, heavy: a.dmg > 40, name: g.act, x: g.x + s * 1.3, y: g.y + 1.2, z: g.z + c * 1.3 }) } else if (hitNow && a.reach) this.on('whiff', g.act)
  }
  take() {
    const g = this.g, m = this.nearest(2.35)
    if (m && !m.boss) {
      if (m.shield > 0) { this.pop(m); return }
      if (m.immune > 0) { this.on('immune', m); return }
      g.held = m; m.held = true; m.state = 'held'; m.t = 0; g.slaps = 0; if (m.hand) this.letGo(m); m.body.grip = 0; this.on('grab', m); this.say(m, 'grab'); return
    }
    let best = null, s = 2.3; for (const p of this.props) { if (p.gone || p.held || p.kind === 'lectern' || p.mass < 10) continue; const d = Math.hypot(p.x - g.x, p.z - g.z) - .3, f = Math.cos(wrap(Math.atan2(p.x - g.x, p.z - g.z) - g.h)); if (f > .2 && d - f * .5 < s) { s = d - f * .5; best = p } }
    if (best) { best.held = true; best.fixed = false; g.held = best; this.on('lift', best) }
  }
  carry(dt) {
    const g = this.g, h = g.held, p = g.body.p, x = p[HR * 3], y = p[HR * 3 + 1], z = p[HR * 3 + 2]
    if (h.half) { const k = Math.min(1, 14 * dt); h.x += ((p[HL * 3] + x) / 2 - h.x) * k; h.y += ((p[HL * 3 + 1] + y) / 2 + .15 - h.y) * k; h.z += ((p[HL * 3 + 2] + z) / 2 - h.z) * k; const q = [0, Math.sin(g.h / 2), 0, Math.cos(g.h / 2)]; for (let i = 0; i < 4; i++) h.q[i] += (q[i] - h.q[i]) * k; const n = Math.hypot(...h.q) || 1; for (let i = 0; i < 4; i++) h.q[i] /= n; h.v.fill(0); h.w.fill(0); return }
    h.body.pin = [[CHEST, x, y - .06, z]]; h.x = x; h.z = z; h.y = Math.max(0, y - 1.3); h.h = g.h + Math.PI; h.body.grip = .06; h.body.now.set(Math.sin(this.time * 9) > 0 ? MEN.cower : MEN.vote)
  }
  hurl() {
    const g = this.g, h = g.held; if (!h) return; g.held = null; const t = g.target, far_ = t ? clamp(Math.hypot(t.x - g.x, t.z - g.z), 2, 15) : 8, dx = t ? (t.x - g.x) / (Math.hypot(t.x - g.x, t.z - g.z) || 1) : Math.sin(g.h), dz = t ? (t.z - g.z) / (Math.hypot(t.x - g.x, t.z - g.z) || 1) : Math.cos(g.h)
    const v = (h.half ? 15 : 14) * Math.sqrt(this.strong), up = clamp(far_ / v * 4.2 - .8, .2, 4.6); this.stats.thrown++
    if (h.half) { h.held = false; h.wake(dx * v, up, dz * v, 5); h.by = 'greg'; h.hits.clear() } else { h.held = false; h.body.pin = null; this.down(h, 0, 0, 0); h.body.fling(dx * v, up, dz * v, .12); h.missile = 1.6; h.thrown = true; h.pair.clear(); this.hurtMan(h, 34 * this.power, 'throw') }
    this.on('throw', { man: h.half ? null : h, x: g.x, z: g.z })
  }
  // ---- blows on the members
  blow(m, dmg, dx, dz, push, lift, kind) {
    if (m.protected) { this.on('protected', m); return } if (m.shield > 0) { m.shield -= dmg; if (m.shield <= 0) this.pop(m); else this.on('shield', m); m.cool = 2; return }
    if (m.immune > 0) { this.on('immune', m); m.body.hit(CHEST, dx * 3, 0, dz * 3, .4); return }
    if (m.state === 'shield' && this.rnd() < .7 && dmg < 50 * this.power) { dmg *= .25; push *= .4; lift = 0; this.on('clang', m) }
    m.same = m.lastHit === kind ? m.same + 1 : 0; m.lastHit = kind; const tired = 1 / (1 + Math.max(0, m.same - 2) * .5); push *= tired; lift *= tired      // the same blow again and again pushes less
    if (m.state === 'sit') m.chair.fixed && m.chair.wake(dx * 2, .5, dz * 2, 1)
    const part = kind === 'upR' ? HEAD : this.rnd() < .5 ? HEAD : CHEST; this.hurtMan(m, dmg, kind, true)
    if (m.hp <= 0 || lift > 2.5 || push > 6.5 || m.state === 'down') { this.down(m, dx * push * .75, lift * (m.state === 'down' ? .5 : 1), dz * push * .75); m.body.hit(part, dx * push * .7, lift * .4, dz * push * .7, 1, .25); if (kind !== 'bowling' && kind !== 'thing') { m.missile = push > 6 ? .7 : 0; m.thrown = false; m.pair.clear() } } else { m.body.hit(part, dx * push * 1.5, lift * .5, dz * push * 1.5, .95, .4); m.vx += dx * push * .8; m.vz += dz * push * .8; m.state = 'stagger'; m.t = 0; m.cool = Math.max(m.cool, 1.2); if (m.hand) this.letGo(m) }
    if (m.hp <= 0) this.defeat(m, kind)
  }
  hurtMan(m, dmg, kind, quiet) {
    const side = kind === 'thing' || kind === 'bowling' || kind === 'boom' || kind === 'boss'; if (side) { if (this.time - (m.sideT || -9) > 1) { m.sideT = this.time; m.sideN = 0 } dmg = Math.min(dmg, Math.max(0, 42 - m.sideN)); m.sideN += dmg } if (m.state === 'down') dmg *= .55      // what flies around can stun a crowd, not wipe it out
    m.hp -= dmg; m.moral -= dmg / m.max * .5; m.face = 1; this.stats.damage += dmg; this.fury(side ? .12 : .75); if (!side) this.link(kind); if (!quiet && m.hp <= 0) this.defeat(m, kind) }
  pop(m) { m.shield = 0; m.moral -= .4; this.on('pop', m) }
  link(kind) { if (this.chainT <= 0) this.recent.length = 0; this.chain++; this.chainT = 2.6; this.best = Math.max(this.best, this.chain); const fresh = !this.recent.slice(-3).includes(kind); this.recent.push(kind); this.score += fresh ? 25 : 8 }
  points(n, why) { this.score += Math.round(n); this.on('points', { n: Math.round(n), why }) }
  fury(n) { const g = this.g; if (g.raging > 0) return; const was = g.rage; g.rage = Math.min(100, g.rage + n); if (was < 100 && g.rage >= 100) this.on('rageReady') }
  letGo(m) { const p = m.hand; m.hand = null; if (p) { p.held = false; p.wake(0, 1, 0, 3) } }
  down(m, vx, vy, vz) { if (m.hand) this.letGo(m); if (m.state !== 'down') { m.body.fling(vx + m.vx * .5, vy, vz + m.vz * .5, .25) } else m.body.hit(CHEST, vx, vy, vz, 1, .8); m.state = 'down'; m.body.grip = 0; m.body.pin = null; m.t = 0; m.lie = 1.5 + this.rnd() * 1.6; m.vx = m.vz = 0 }
  // the only place where somebody is counted. Each name once, whatever hits him afterwards
  defeat(m, how) {
    if (this.out.has(m.id)) return false; this.out.add(m.id); m.out = true; m.hp = 0; if (m.state !== 'mech') { m.state = 'down'; m.body.grip = 0 }
    const now = this.time; this.kos = (this.kos || []).filter((t) => now - t < 1.3); this.kos.push(now); if (this.kos.length > 1) { this.stats.multi = Math.max(this.stats.multi, this.kos.length); this.points(this.kos.length * 150, ['', '', 'DALAWA SA ISA!', 'TATLONG KUMITE!', 'APAT NA BUWAYA!'][this.kos.length] || this.kos.length + ' ANG TUMBA!') }
    this.score += 200; for (const o of this.men) if (!o.out && far(o, m) < 5) o.moral -= .16; this.on('out', { m, how, left: this.left })
    if (this.out.size % 5 === 0) this.pending.push(this.out.size)
    if (this.rnd() < .22) this.drop('banana', m.x, m.z, true); if (!this.food.some((f) => !f.gone) && !this.g.bananas) this.drop('banana', this.rnd() * 16 - 8, this.rnd() * 10 - 8, true)
    if (m.by) { m.by.by = null; m.by.gone = false } return true
  }
  reward(n) {
    const r = REWARD[n], g = this.g; if (!r) return; if (r.id === 'fill') { if (g.raging <= 0) g.rage = 100; this.on('rageReady') } else if (r.id === 'heal') g.hp = g.max; else if (r.id === 'burst') { g.rageFull = g.raging = 15; g.rage = 100 } else if (r.time) g.buff[r.id] = r.time
    if (r.id === 'iron') g.buff.iron = r.time; this.points(500, r.name); g.safe = Math.max(g.safe, 1.2)
  }
  // ---- things
  smash(p, dmg, dx, dz, push, by) {
    if (p.gone) return; p.hp -= dmg; this.stats.desks += p.hp <= 0 ? 1 : 0; const f = Math.min(9, push * 18 / Math.sqrt(p.mass * 6)); if (p.seat && !p.free) { p.free = true; this.fieldT = 0 }
    if (p.hp <= 0 && p.mass > 10) { p.gone = true; if (p === this.lectern) { this.breakVote('podium'); this.points(400, 'PODIUM: SIRA') } for (let i = 0; i < (p.kind === 'chair' ? 3 : 6); i++) { const q = new Prop('plank', p.x + (this.rnd() - .5) * .9, p.y + this.rnd() * .6, p.z + (this.rnd() - .5) * .7, this.rnd() * 6); q.wake(dx * f * (.5 + this.rnd()), 2 + this.rnd() * 4, dz * f * (.5 + this.rnd()), 9); q.by = by; this.props.push(q) } this.points(60, null); this.on('break', p) } else { if (p !== this.lectern) { p.wake(dx * f, 1.2 + f * .25, dz * f, 2.5); p.by = by; p.hits.clear() } else this.breakVote('podium'); this.on('knock', p) }
  }
  walls(o, r, sp = 0, breaks = false) {
    const H = HALL; o.x = clamp(o.x, -H.x + r, H.x - r); o.z = clamp(o.z, H.z0 + r, H.z1 - r)
    if (o.y < BENCH.top - .3 && Math.abs(o.x) < BENCH.x + r && o.z > BENCH.z0 - r && o.z < BENCH.z1 + r) { const a = BENCH.x + r - Math.abs(o.x), b = o.z - (BENCH.z0 - r), c = BENCH.z1 + r - o.z; if (a < b && a < c) o.x = Math.sign(o.x) * (BENCH.x + r); else o.z = b < c ? BENCH.z0 - r : BENCH.z1 + r }
    for (const s of [-3.2, 3.2]) { const dx = o.x - s, dz = o.z - 6.35, d = Math.hypot(dx, dz); if (d < r + .2 && d > .01) { o.x = s + dx / d * (r + .2); o.z = 6.35 + dz / d * (r + .2) } }
    for (const p of this.props) { if (p.gone || p.held || p.mass < 10 || (!p.fixed && p.speed > 1.5)) continue; const dx = p.x - o.x, dz = p.z - o.z; if (dx * dx + dz * dz > 2.2 || p.top < o.y + .25 || p.y > o.y + 1.9) continue; const w = p.wall(o.x, o.z, r); if (!w) continue
      if (breaks && p !== this.lectern) { const d = Math.hypot(dx, dz) || 1; this.smash(p, 40, dx / d, dz / d, 7, 'greg'); o.vx *= .86; o.vz *= .86; continue } o.x += w[0]; o.z += w[1]; if (o === this.g && p !== this.lectern && sp > 2 && p.fixed && p.kind === 'chair') p.wake(dx * 2, .4, dz * 2, 1) }
  }
  block = (p, j, q) => {                                                                       // loose bodies against walls and desks
    const H = HALL; if (p[j + 1] > 8.6) { p[j + 1] = 8.6; q[j + 1] = 8.6 } if (p[j] > H.x) p[j] = H.x; if (p[j] < -H.x) p[j] = -H.x; if (p[j + 2] > H.z1) p[j + 2] = H.z1; if (p[j + 2] < H.z0) p[j + 2] = H.z0
    if (p[j + 1] < BENCH.top && p[j + 1] > .88 && Math.abs(p[j]) < BENCH.x && p[j + 2] > BENCH.z0 && p[j + 2] < BENCH.z1) { if (p[j + 1] > BENCH.top - .35) p[j + 1] = BENCH.top; else p[j + 2] = p[j + 2] < 5 ? BENCH.z0 : BENCH.z1 }
    if (j !== 0 && j !== 3 && j !== 6) return; const sp = Math.hypot(p[j] - q[j], p[j + 2] - q[j + 2]) * 120
    for (const d of this.props) { if (d.gone || d.held || d.mass < 10) continue; const dx = d.x - p[j], dz = d.z - p[j + 2]; if (dx * dx + dz * dz > .8 || p[j + 1] > d.top + .08 || p[j + 1] < d.y - .7) continue; const w = d.wall(p[j], p[j + 2], .1); if (!w) continue; if (sp > 4.5 && d.kind !== 'lectern' && this.smashIn < this.time) { this.smashIn = this.time + .02; const l = Math.hypot(dx, dz) || 1; this.smash(d, 30, dx / l, dz / l, sp * .8, 'body') } else if (d.top - p[j + 1] < .25) { p[j + 1] = d.top + .08; q[j + 1] = Math.max(q[j + 1], p[j + 1]) } else { p[j] += w[0]; p[j + 2] += w[1] } }
  }
  smashIn = 0
  things(dt) {
    const g = this.g
    for (const p of this.props) {
      if (p.fixed || p.held || p.gone) continue; p.step(dt); const s = p.speed
      if (s > 4 && p.age < 30) {
        if (p.by === 'foe') { const d = Math.hypot(p.x - g.x, p.z - g.z); if (d < .8 && p.y > g.y && p.y < g.y + 2 && !p.hits.has('g')) { p.hits.add('g'); if (g.act === 'grab' && g.t < .25 && !g.held) { p.held = true; g.held = p; p.by = 'greg'; this.on('catch', p); this.points(150, 'SALO!') } else { this.hurt(p.harm || 24, p.owner || p, 'toss'); p.v[0] *= -.3; p.v[2] *= -.3 } } }
        if (p.by !== 'foe' || p.mass > 2) for (const m of this.men) { if (m.out && m.state !== 'down' || m.held || p.hits.has(m.id) || p.owner === m || m.state === 'mech') continue; const d = Math.hypot(p.x - m.x, p.z - m.z); if (d < Math.max(p.half[0], .3) + .35 && p.y < m.y + 1.9) { p.hits.add(m.id); if (m.out) { m.body.hit(CHEST, p.v[0] * .5, 2, p.v[2] * .5); continue } const k = p.mass > 10 ? 1 : .25, own = p.by === 'greg' && p.age < 2.5; this.blow(m, own ? clamp(s * 2, 8, 32) * k * this.power : 3, p.v[0] / s, p.v[2] / s, own ? s * .8 * k : 2.5, own ? 3 * k : 0, 'thing'); if (p.by === 'greg') this.points(70, null); p.v[0] *= .72; p.v[2] *= .72; this.on('thud', { x: p.x, y: p.y, z: p.z, v: s }) } }
        if (this.boss && p.by === 'greg' && !p.hits.has('boss') && Math.hypot(p.x - this.boss.x, p.z - this.boss.z) < 1.4) { p.hits.add('boss'); this.hitBoss(p.mass > 10 ? 70 * this.power : 12, 1, 'thing'); this.smash(p, 99, p.v[0] / s, p.v[2] / s, 4, 'x') }
      }
    }
    if (this.props.length > 420) { const i = this.props.findIndex((p) => p.mass < 10 && p.fixed && !p.held); if (i >= 0) this.props.splice(i, 1) }
    for (const r of this.rockets || []) { r.t += dt; if (r.t < 0 || r.gone) continue; const dx = g.x - r.x, dz = g.z - r.z, dy = g.y + 1 - r.y, d = Math.hypot(dx, dy, dz), turn = Math.min(1, 1.7 * dt); r.v[0] += (dx / d * 8.5 - r.v[0]) * turn; r.v[1] += (dy / d * 8.5 - r.v[1]) * turn; r.v[2] += (dz / d * 8.5 - r.v[2]) * turn; r.x += r.v[0] * dt; r.y += r.v[1] * dt; r.z += r.v[2] * dt; if (d < .9 || r.t > 4 || r.y < .1) { r.gone = true; this.on('boom', r); if (d < 1.5) this.hurt(70, r, 'mic'); for (const m of this.men) if (!m.out && far(m, r) < 1.6 && m.state !== 'mech' && !m.held) this.blow(m, 20, (m.x - r.x), (m.z - r.z), 6, 3, 'boom') } }
    if (this.rockets) this.rockets = this.rockets.filter((r) => !r.gone)
  }
  // ---- Greg gets hurt
  hurt(n, from, kind) {
    const g = this.g; if (g.dead || this.won) return false; const a = Math.atan2(from.x - g.x, from.z - g.z), front = Math.abs(wrap(a - g.h)) < 1.5
    if (g.safe > 0) return false
    if (g.block > 0 && front) { if (g.block < .24) { this.stats.counters++; this.fury(9); this.points(120, 'KONTRA!'); g.safe = .5; this.hitstop = .1; if (from.body && !from.out) this.blow(from, 46 * this.power, Math.sin(a), Math.cos(a), 10, 5, 'counter'); g.h = a; g.act = this.rnd() < .5 ? 'backL' : 'upR'; g.t = .18; g.fired = true; g.done = new Set(); this.on('counter', from); return false } n *= .2; this.tire(7); this.on('blocked', { x: g.x, z: g.z }) }
    if (this.has('iron')) { this.on('iron'); return false }
    n *= (this.law.anti ? 1.4 : 1) * (g.raging > 0 ? .4 : 1); g.hp -= n; this.fury(n * .16); g.body.hit(CHEST, -Math.sin(a) * 2, 0, -Math.cos(a) * 2, .45, .4)
    if (n > 38 && !g.air && (!g.act || ACT[g.act].hit === undefined || g.t > ACT[g.act].hit) && !g.held) { g.act = 'hurt'; g.t = 0 } g.vx -= Math.sin(a) * n * .03; g.vz -= Math.cos(a) * n * .03; this.on('hurt', { n, a, kind }); g.safe = Math.max(g.safe, .12)
    if (g.hp <= 0) { g.hp = 0; g.dead = true; if (g.held) { if (!g.held.half) { g.held.body.pin = null; g.held.held = false; this.down(g.held, 0, 0, 0) } else g.held.held = false; g.held = null } g.body.grip = 0; g.body.fling(-Math.sin(a) * 3, 2.5, -Math.cos(a) * 3, .3); this.on('dead') }
    return true
  }

  // ---- THE MEMBERS. plan() runs ten times a second and decides, man() moves
  plan() {
    const g = this.g; if (this.time > this.fieldT) { this.fieldT = this.time + .35; this.flow() }
    const on = this.alive.filter((m) => !['sit', 'preside', 'down', 'held', 'mech', 'rise'].includes(m.state)); this.near = 99; for (const m of this.men) if (!m.out) this.near = Math.min(this.near, far(m, g))
    const lead = this.men.find((m) => m.role === 'Deputy-Speaker' && !m.out), share = this.left / 50, max = Math.round(clamp(4 + this.out.size / 14, 4, 7)); let busy = on.filter((m) => ['rush', 'punch', 'bash'].includes(m.state)).length, air = on.filter((m) => m.state === 'toss').length
    for (const m of on.sort((a, b) => far(a, g) - far(b, g))) {
      const d = far(m, g); m.cool -= .1; m.moral = clamp(m.moral + .006 + (lead && far(lead, m) < 4 ? .02 : 0), 0, 1); if (m.hand && m.state !== 'toss' && m.state !== 'bash' && m.state !== 'rush' && m.state !== 'shield') this.letGo(m)
      if (['stagger', 'punch', 'bash', 'toss', 'fake', 'getup', 'probe', 'recess'].includes(m.state)) continue
      if (this.vote && m.votes) { if (d > 3.2) { m.state = 'vote'; continue } m.votes = false; m.state = 'panic'; m.t = 0; continue }
      const scared = m.moral < .55 - m.brave * .45 + (g.raging > 0 ? .25 : 0)
      if (scared && !(this.left <= 6)) { if (m.hp < m.max * .4 && m.R.fake && this.rnd() < m.R.fake * .05 && d > 2) { m.state = 'fake'; m.t = 0; this.down(m, 0, 0, 0); m.state = 'fake'; this.on('fake', m); continue } if (d < 5.5) { if (m.state !== 'flee') this.say(m, 'panic'); m.state = 'flee' } else if (m.state === 'flee' && d > 7) m.state = this.rnd() < .5 ? 'cower' : this.rnd() < .5 ? 'beg' : 'guard'; if (d < 1.9 && m.state !== 'flee') m.state = this.rnd() < .5 ? 'beg' : 'flee'; continue }
      if (m.R.thief && this.rnd() < .03 && !m.by) { const f = this.food.find((f) => !f.gone && !f.by && Math.hypot(f.x - m.x, f.z - m.z) < 5 && Math.hypot(f.x - g.x, f.z - g.z) > 2.5); if (f) { m.goal = f; m.state = 'steal'; m.t = 0; continue } } if (m.state === 'steal') continue
      if (m.state === 'rush') { if (m.cool < -6) { m.state = 'ring'; m.cool = 2 } continue }
      if (m.cool <= 0 && g.safe < .5 && !g.dead) {
        if (busy < max && this.rnd() < m.R.melee * .35 && d < 9) { m.state = 'rush'; m.cool = 0; busy++; if (this.rnd() < .35 && !m.hand) this.arm(m, this.rnd() < .5 ? 'case' : 'folder'); continue }
        if (air < 4 && this.rnd() < m.R.toss * .28 && d > 3 && d < 11) { m.state = 'toss'; m.t = 0; m.shot = false; air++; this.arm(m, this.armed ? 'case' : m.item); continue }
        if (m.R.speech && this.rnd() < .05) { m.state = 'speech'; m.t = 0; this.say(m, 'speech'); continue } if (m.R.film && this.rnd() < .25) { m.state = 'film'; m.t = 0; continue } m.cool = .5 + this.rnd() * 1.4
      }
      if (m.R.guard && d < 3.4 && this.rnd() < .12) { m.state = 'shield'; if (!m.hand) this.arm(m, 'case'); m.t = 0; continue }
      if (['speech', 'film', 'shield', 'cower', 'beg', 'panic', 'guard'].includes(m.state) && (m.t < 2.6 && !(m.state === 'film' && d < 4))) { if (m.state === 'speech') for (const o of on) if (far(o, m) < 5) o.moral = Math.min(1, o.moral + .01); continue }
      m.state = 'ring'
    }
  }
  arm(m, kind) { if (m.hand) return; const p = new Prop(kind, m.x, 1, m.z); p.held = true; p.fixed = false; p.owner = m; m.hand = p; this.props.push(p) }
  say(m, why) { this.on('say', { m, why }) }
  flow() {                                                                                     // steps to Greg for every half metre of the floor, around what still stands
    const F = this.field, g = this.g; F.fill(0); for (let z = 0; z < CZ; z++) for (let x = 0; x < CX; x++) { const wx = x / 2 - 11.25, wz = z / 2 - 10.25; if (Math.abs(wx) < BENCH.x + .3 && wz > BENCH.z0 - .3 && wz < BENCH.z1 + .3 || Math.abs(wx) > HALL.x || wz > HALL.z1 || wz < HALL.z0) F[z * CX + x] = -1 }
    for (const p of this.props) if (!p.gone && !p.held && p.mass > 10 && p.kind !== 'chair') { const f = p.rot([1, 0, 0]); for (let k = -1; k <= 1; k++) F[cell(p.x + f[0] * .5 * k, p.z + f[2] * .5 * k)] = -1 }
    let list = [cell(g.x, g.z)]; F[list[0]] = 1; for (let n = 2; list.length; n++) { const next = []; for (const c of list) { const x = c % CX; if (x > 0 && !F[c - 1]) { F[c - 1] = n; next.push(c - 1) } if (x < CX - 1 && !F[c + 1]) { F[c + 1] = n; next.push(c + 1) } if (c >= CX && !F[c - CX]) { F[c - CX] = n; next.push(c - CX) } if (c < CX * (CZ - 1) && !F[c + CX]) { F[c + CX] = n; next.push(c + CX) } } list = next }
  }
  way(m, sign) {                                                                               // direction that leads to Greg (1) or away from him (-1)
    const F = this.field, c = cell(m.x, m.z), x = c % CX, here = F[c] > 0 ? F[c] : 99; let best = null, s = -1e9
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { if (!i && !j) continue; const k = c + j * CX + i, kx = x + i; if (kx < 0 || kx >= CX || k < 0 || k >= F.length || F[k] <= 0) continue; if (i && j && (F[c + i] <= 0 || F[c + j * CX] <= 0)) continue; const v = (here - F[k]) * sign - (i && j ? .2 : 0) + ((m.seed * 7 + i * 3 + j * 5) % 1) * .2; if (v > s) { s = v; best = [i, j] } }
    return best ? [best[0], best[1]] : [(this.g.x - m.x) * sign, (this.g.z - m.z) * sign]
  }
  man(m, dt) {
    const g = this.g, b = m.body; m.t += dt; m.immune -= dt; m.missile = (m.missile || 0) - dt; m.face *= Math.exp(-dt); let goal = MEN.idle, w = 14, wx = 0, wz = 0, top = 0, look = true; const d = far(m, g)
    if (m.state === 'mech') return
    if (m.state === 'held') { b.step(dt, floor, this.block); m.jaw = .8; m.fear = 1; return }
    if (m.state === 'down' || m.state === 'fake') {
      if (m.out && m.sleep) return; b.now.set(MEN.cower); b.grip = 0; b.step(dt, floor, this.block); const p = b.p; m.x = p[0]; m.z = p[2]; m.y = floor(m.x, m.z, p[1]); const s = b.speed(CHEST); m.jaw = s > 3 ? 1 : .25; m.fear = s > 3 ? 1 : .2
      if (s > 4.2 && m.missile > 0) for (const o of this.men) { if (o === m || o.out || o.held || o.state === 'mech' || m.pair.get(o.id) > this.time) continue; if (far(o, m) < .75 && Math.abs(p[1] - o.y - .8) < 1.1) { m.pair.set(o.id, this.time + 1); const v = b.v(CHEST), l = Math.hypot(v[0], v[2]) || 1, mine = m.missile > 0; this.blow(o, (m.thrown ? 36 : 7) * this.power, v[0] / l, v[2] / l, Math.min(9, s * .7), m.thrown ? 3.4 : 2, 'bowling'); if (mine && m.thrown) this.points(90, null); this.on('thud', { x: o.x, y: 1, z: o.z, v: s }); for (let i = 0; i < N * 3; i++) b.q[i] += (b.p[i] - b.q[i]) * .22 } }
      if (this.boss && !this.boss.gone && m.missile > 0 && far(this.boss, m) < 1.5 && !m.pair.has('boss')) { m.pair.set('boss', 1e9); this.hitBoss(80 * this.power, 1, 'bowling') }
      if (m.out) { if (s < .12 && m.t > 2.5) { m.sleep = true } return }
      if (m.state === 'fake') { if (d < 1.9 || m.t > 9) { m.state = 'down'; m.lie = 0; m.t = 1; m.moral = .1; this.on('caught', m); this.say(m, 'fake') } return }
      if (m.t > m.lie && s < 1.2) { m.state = 'getup'; m.t = 0; const a = Math.atan2(p[3] - p[0], p[5] - p[2]); m.h = a; m.x = p[0]; m.z = p[2]; this.place(m); b.now.set(MEN.rise[0][1]); b.vel.fill(0) } return
    }
    b.grip = m.state === 'getup' ? smooth(m.t / .7) * .96 + .04 : 1
    let sc = 0
    switch (m.state) {
      case 'sit': goal = MEN.sit; w = 8; look = this.time > 1 && d < 14; break
      case 'rise': if (m.t > m.wait) { m.state = m.brave > .45 ? 'ring' : 'flee'; if (m.chair.fixed) m.chair.wake(-Math.sin(m.h) * 2.2, .6, -Math.cos(m.h) * 2.2, 1.5); m.cool = 1 + this.rnd() * 4 } else goal = MEN.sit; break
      case 'preside': goal = Math.floor(this.time * 1.3) % 2 ? MEN.speech : MEN.speech2; w = 7; m.jaw = .3 + .3 * Math.sin(this.time * 11); m.h = Math.atan2(g.x - m.x, g.z - m.z); break
      case 'getup': goal = play(MEN.rise, m.t, this.rise ||= new Float32Array(P)); w = 11; look = false; if (m.t > .95) { m.state = m.moral < .4 ? 'flee' : 'ring'; m.cool = 1; m.same = 0 } break
      case 'stagger': goal = MEN.guard; sc = .6; if (m.t > .55) m.state = 'ring'; { const s = Math.hypot(m.vx, m.vz); if (s > .5) { m.ph += dt * 1.9; walkMan(m.ph, Math.min(s, 2.2), 0, goal = this.wk ||= new Float32Array(P)); goal[3] = -.15 } m.vx *= Math.exp(-3.4 * dt); m.vz *= Math.exp(-3.4 * dt) } break
      case 'ring': { const r = 3.4 + m.seed * 3.4; [wx, wz] = d > r + .5 ? this.way(m, 1) : d < r - .7 ? this.way(m, -1) : [Math.cos(m.seed * 9) * (g.z - m.z), -Math.cos(m.seed * 9) * (g.x - m.x)]; top = d > r + .5 ? 2.6 : d < r - .7 ? 2.7 : .9; goal = MEN.guard; sc = .15; break }
      case 'rush': top = m.R.guard ? 4.1 : 3.7; if (d > 2.2) [wx, wz] = this.way(m, 1); else { wx = g.x - m.x; wz = g.z - m.z } if (d < 1.45 + (m.hand ? .15 : 0) && Math.abs(g.y - m.y) < .9) { m.state = m.hand ? 'bash' : 'punch'; m.t = 0; m.shot = false; this.on('tell', m) } sc = .1; m.jaw = .7; break
      case 'punch': case 'bash': { const k = m.state === 'punch' ? MEN.punch : MEN.bash, hit = m.state === 'punch' ? .53 : .61; goal = play(k, m.t, this.pk ||= new Float32Array(P)); w = 26; if (m.t > hit && !m.shot) { m.shot = true; if (d < 1.85 && Math.abs(wrap(Math.atan2(g.x - m.x, g.z - m.z) - m.h)) < .8) { if (this.hurt(m.R.harm * (m.state === 'bash' ? 2.3 : 1.8), m, 'melee')) this.on('smack', m) } } if (m.state !== 'down' && m.t > k[k.length - 1][0]) { m.state = 'ring'; m.cool = 1.5 + this.rnd() * 3.5 } break }
      case 'toss': goal = play(MEN.toss, m.t, this.pk2 ||= new Float32Array(P)); w = 24; if (m.t > .6 && !m.shot) { m.shot = true; const p = m.hand; m.hand = null; if (p) { p.held = false; const t = d / 11.5; p.x = b.p[HR * 3]; p.y = b.p[HR * 3 + 1]; p.z = b.p[HR * 3 + 2]; p.wake((g.x + g.vx * t * .5 - p.x) / t, (g.y + 1 - p.y) / t + 4.9 * t, (g.z + g.vz * t * .5 - p.z) / t, 7); p.by = 'foe'; p.harm = 1.6 * m.R.harm * (this.armed ? 1.25 : 1); p.owner = m; this.on('toss', m) } } if (m.t > .95) { m.state = 'ring'; m.cool = 2.5 + this.rnd() * 4 } break
      case 'flee': case 'recess': case 'panic': [wx, wz] = m.state === 'recess' ? [Math.sign(m.x || 1) * 10.4 - m.x, -9 - m.z] : this.way(m, -1); top = 4.2 + m.seed * .7; sc = 1; look = false; m.jaw = .6 + .4 * Math.sin(this.time * 9 + m.seed * 20); if (m.state === 'recess' && (m.t > 7 || d < 2)) m.state = 'flee'; if (m.state === 'panic' && m.t > 2.5) m.state = 'ring'; break
      case 'steal': { const f = m.goal; if (!f || f.gone || m.t > 5 || (f.by && f.by !== m)) { m.state = 'ring'; break } wx = f.x - m.x; wz = f.z - m.z; top = 4; if (Math.hypot(wx, wz) < .6) { f.by = m; m.by = f; m.state = 'flee'; m.moral = .2; this.fury(8); this.on('steal', m) } break }
      case 'cower': goal = MEN.cower; sc = 1; w = 9; break
      case 'beg': goal = MEN.beg; sc = .7; m.jaw = .4 + .4 * Math.sin(this.time * 8); break
      case 'vote': goal = MEN.vote; m.jaw = .2; break
      case 'speech': goal = Math.floor(this.time * 1.7 + m.seed * 3) % 2 ? MEN.speech : MEN.speech2; w = 8; m.jaw = .35 + .35 * Math.sin(this.time * 12); break
      case 'probe': goal = Math.floor(this.time + m.seed * 5) % 2 ? MEN.speech2 : MEN.idle; w = 7; look = false; m.jaw = .3 + .3 * Math.sin(this.time * 10 + m.seed * 9); if (m.t > 8) m.state = 'ring'; break
      case 'film': goal = MEN.film; sc = -.3; break
      case 'shield': goal = MEN.shield; if (m.t > 2.5) { m.state = 'ring'; this.letGo(m) } break
      case 'guard': goal = MEN.guard; break
    }
    if (m.by && m.by.by === m) { m.by.x = m.x; m.by.z = m.z; m.by.y = m.y + 1.2 }
    const l = Math.hypot(wx, wz); if (top && l > .01) { wx *= top / l; wz *= top / l } else wx = wz = 0
    if (top) for (const o of this.men) { if (o === m || o.out || o.state === 'down' || o.state === 'mech') continue; const dx = m.x - o.x, dz = m.z - o.z, q = dx * dx + dz * dz; if (q < .8 && q > 1e-5) { const s = Math.sqrt(q), f = (.9 - s) * 3.2 / s; wx += dx * f; wz += dz * f } }
    if (m.state !== 'stagger') { const k = Math.min(1, 7 * dt); m.vx += (wx - m.vx) * k; m.vz += (wz - m.vz) * k }
    const sp = Math.hypot(m.vx, m.vz)
    if (sp > .02 && m.state !== 'sit' && m.state !== 'rise') { m.x += m.vx * dt; m.z += m.vz * dt; this.walls(m, .24); const f = floor(m.x, m.z, m.y); m.y += (f - m.y) * Math.min(1, 12 * dt) }
    if (d < .8 && m.state !== 'sit') { m.x += (m.x - g.x) / (d || 1) * (.8 - d) * .5; m.z += (m.z - g.z) / (d || 1) * (.8 - d) * .5; if (Math.hypot(g.vx, g.vz) > 6.3 && m.state !== 'down') this.blow(m, 12 * this.power, g.vx / 7, g.vz / 7, 7, 2.8, 'run') ; if (m.state === 'down') return }
    const face = look || sp < .5 ? Math.atan2(g.x - m.x, g.z - m.z) : Math.atan2(m.vx, m.vz), sit = m.state === 'sit' || m.state === 'rise', run = sp > 2.2 && !['punch', 'bash', 'toss'].includes(m.state)
    if (!sit && m.state !== 'getup' && m.state !== 'preside') m.h += clamp(wrap((run ? Math.atan2(m.vx, m.vz) : face) - m.h), -2, 2) * Math.min(1, 9 * dt)
    if (sp > .35 && top) { const back = Math.cos(wrap(Math.atan2(m.vx, m.vz) - m.h)) < -.3, W = this.wk ||= new Float32Array(P), T = walkMan(m.ph, sp, sc > .9 ? 1 : 0, W); m.ph += dt / T * (back ? -1 : 1); if (goal === MEN.guard && !run) for (let i = 8; i < 14; i++) W[i] = goal[i]; if (m.hand) { W[11] = -.2; W[12] = 1.45; W[13] = .1 } goal = W; w = 24 }
    b.aim(goal, dt, w, .8); if (goal === MEN.idle || goal === MEN.sit || goal === MEN.guard || goal === MEN.cower) { b.now[7] += (clamp(wrap(face - m.h), -1, 1) * (sit ? 1 : .2) - b.now[7]) * Math.min(1, 5 * dt); b.now[1] += Math.sin(this.time * (sc > .5 ? 22 : 2) + m.seed * 20) * dt * (sc > .5 ? .12 : .02) }
    m.fear = lerp(m.fear, clamp(sc + (m.moral < .4 ? .5 : 0) + m.face), Math.min(1, 6 * dt)); if (!['preside', 'flee', 'recess', 'panic', 'rush', 'beg', 'speech', 'probe', 'vote'].includes(m.state)) m.jaw = lerp(m.jaw, sc > .5 ? .5 : m.face * .6, Math.min(1, 8 * dt))
    this.place(m); b.step(dt, floor, this.block)
    if (m.hand) { const p = m.hand, i = m.state === 'shield' ? CHEST : HR; p.x = b.p[i * 3] + (i === CHEST ? Math.sin(m.h) * .45 : 0); p.y = b.p[i * 3 + 1] - (i === CHEST ? .1 : .05); p.z = b.p[i * 3 + 2] + (i === CHEST ? Math.cos(m.h) * .45 : 0); p.q = [0, Math.sin(m.h / 2), 0, Math.cos(m.h / 2)] }
  }
  wakeAll() { for (const m of this.men) if (m.state === 'sit') { m.state = 'rise'; m.t = 0; m.wait = .1 + Math.min(far(m, this.g) * .09, 1.4) + this.rnd() * .5 } }

  // ---- VOTES
  voting(dt) {
    if (this.boss || this.bossIn || this.g.dead || this.won) { if (this.vote) { this.vote = null; this.on('voteEnd', {}) } return }
    if (!this.vote) { this.voteIn -= dt; if (this.voteIn <= 0) { const on = this.alive.filter((m) => !['held', 'down', 'fake', 'preside'].includes(m.state) && far(m, this.g) > 3.5); if (on.length < 5) { this.voteIn = 8; return } let k; do k = Math.floor(this.rnd() * 6); while (k === this.lastMotion); this.lastMotion = k; const act = this.left - 1, need = Math.max(5, Math.floor(Math.min(act, on.length) * .6)); on.slice(0, Math.max(need + 2, Math.ceil(on.length * .8))).forEach((m) => { m.votes = true }); this.vote = { ...MOTIONS[k], t: 0, dur: 13, need, have: on.length }; this.on('vote', this.vote) } return }
    const v = this.vote; v.t += dt; v.have = this.men.filter((m) => m.votes && !m.out && !['down', 'held', 'fake', 'stagger'].includes(m.state)).length
    if (v.t > 1 && v.have < v.need) { this.breakVote('quorum'); return }
    if (v.t >= v.dur) { this.stats.laws++; this.fury(v.id === 'anti' ? 25 : 8); this.endVote(); this.pass(v.id); this.on('passed', v) }
  }
  breakVote(why) { if (!this.vote) return; this.stats.quorum++; this.points(300, null); const v = this.vote; this.endVote(); this.on('quorum', { why, v }) }
  endVote() { this.vote = null; this.voteIn = 50 + this.rnd() * 22; for (const m of this.men) { if (m.votes && m.state === 'vote') m.state = 'ring'; m.votes = false } }
  pass(id) {
    const on = this.alive.filter((m) => !['down', 'held', 'preside', 'fake'].includes(m.state))
    if (id === 'tax') this.law.tax = 25; if (id === 'anti') this.law.anti = 20; if (id === 'budget') { this.armed = true; this.law.budget = 25; for (const m of on) { m.hp = Math.min(m.max, m.hp + 20); m.cool = Math.min(m.cool, 1) } }
    if (id === 'recess') for (const m of on) { m.state = 'recess'; m.t = 0 } if (id === 'immune') on.slice(0, 5).forEach((m) => { m.immune = 12 }); if (id === 'probe') on.filter((m) => far(m, this.g) < 7).slice(0, 8).forEach((m) => { m.state = 'probe'; m.t = 0 })
  }

  // ---- THE HONORABLE FINAL BOSS: a podium with legs
  startBoss() {
    const m = this.men[49]; m.state = 'mech'; this.bossIn = 2; if (!this.lectern.gone) this.lectern.gone = true
    this.boss = { boss: true, x: 0, y: .88, z: 3.7, h: Math.PI, hp: 1700, max: 1700, phase: 1, state: 'idle', t: 0, cool: 1.5, ph: 0, v: 0, term: [1, 1, 1], stag: 0, shield: 0, next: 0, last: '', gone: false }
    this.rockets = []; if (!this.food.some((f) => !f.gone)) this.drop('bunch', 0, -7, true); this.drop('golden', 8, -8, true); this.on('boss')
  }
  mech(dt) {
    const o = this.boss, g = this.g; if (o.gone) { o.t += dt; return } o.t += dt; o.cool -= dt; o.stag = Math.max(0, o.stag - 6 * dt); const d = far(o, g), a = Math.atan2(g.x - o.x, g.z - o.z), four = this.left > 1, hot = 1 + (o.phase - 1) * .22
    const turn = (k) => { o.h += clamp(wrap(a - o.h), -1, 1) * Math.min(1, k * dt) }; let v = 0
    if (g.dead) { o.state = 'idle'; return }
    if (o.state === 'idle') {
      turn(2.6); if (d > 2.6) v = 1.9 * hot
      if (o.cool <= 0) { const can = ['mics']; if (d < 4.2) can.push('gavel', 'gavel', 'sweep'); else can.push('leap'); if (o.phase > 1 && o.hp < o.max * .8) can.push('speech'); let n; do n = this.pick(can); while (n === o.last && can.length > 1); if (o.phase === 3 && !o.termDone && !four) { n = 'term' } o.last = n; o.state = n; o.t = 0; o.fired = 0; o.ax = g.x; o.az = g.z; this.on('bossAct', n); if (n === 'gavel' || n === 'leap') this.rings.push({ x: n === 'leap' ? g.x : o.x + Math.sin(a) * 2.3, z: n === 'leap' ? g.z : o.z + Math.cos(a) * 2.3, r: n === 'leap' ? 3 : 2.3, t: 0, life: (n === 'leap' ? 1.15 : .95) / hot }); if (n === 'sweep') this.rings.push({ x: o.x, z: o.z, r: 3.5, t: 0, life: .9 / hot }) }
    } else if (o.state === 'gavel' || o.state === 'sweep') {
      const at = (o.state === 'gavel' ? .95 : .9) / hot; if (o.t < at * .4) turn(3); if (o.t > at && !o.fired) { o.fired = 1; const s = o.state === 'gavel', x = s ? o.x + Math.sin(o.h) * 2.3 : o.x, z = s ? o.z + Math.cos(o.h) * 2.3 : o.z, r = s ? 2.3 : 3.5; this.on('quake', { x, z, y: 0, n: 2, r }); this.area(x, z, r, s ? 190 : 140) } if (o.t > at + .95) { o.state = 'idle'; o.cool = 1.2 / hot }
    } else if (o.state === 'leap') {
      const at = 1.15 / hot; if (o.t < at) { const k = Math.min(1, dt / Math.max(.02, at - o.t)); o.x += (o.ax - o.x) * k; o.z += (o.az - o.z) * k; o.up = Math.sin(o.t / at * Math.PI) * 2.6 } else if (!o.fired) { o.fired = 1; o.up = 0; this.on('quake', { x: o.x, z: o.z, y: 0, n: 2.4, r: 3 }); this.area(o.x, o.z, 3, 170) } if (o.t > at + 1.1) { o.state = 'idle'; o.cool = 1 / hot }
    } else if (o.state === 'mics') {
      turn(2); const n = 2 + o.phase * 2; if (o.t > .5 + o.fired * .16 && o.fired < n) { const s = o.fired % 2 ? 1 : -1; this.rockets.push({ x: o.x + Math.cos(o.h) * s * .9, y: 3, z: o.z - Math.sin(o.h) * s * .9, v: [Math.cos(o.h) * s * 5, 5, -Math.sin(o.h) * s * 5], t: 0 }); o.fired++; this.on('mic') } if (o.t > 1 + n * .16) { o.state = 'idle'; o.cool = 1.7 / hot }
    } else if (o.state === 'speech') { o.shield = 1; if (!o.fired) { o.fired = 1; o.crates = 3 } o.hp = Math.min(o.max * (o.phase === 2 ? .7 : .35), Math.max(o.hp, o.hp + 16 * dt)); if (o.t > 5.5) { o.shield = 0; o.state = 'idle'; o.cool = .6 } } else if (o.state === 'term') {
      turn(1); if (!o.fired) { o.fired = 1; o.term = [1, 1, 1] } if (!o.term.some(Boolean)) { o.termDone = true; o.state = 'stun'; o.t = 0; this.points(800, 'TERM LIMIT!'); this.on('termEnd') } else if (o.t > 11) { o.hp = Math.min(o.max * .6, o.hp + o.max * .25); o.t = 0; o.fired = 0; o.state = 'idle'; o.cool = 2; this.on('extended') }
    } else if (o.state === 'stun') { if (o.t > 3.6) { o.state = 'idle'; o.cool = .5; o.stag = 0 } }
    o.v = lerp(o.v, v, Math.min(1, 5 * dt)); o.x += Math.sin(o.h) * o.v * dt; o.z += Math.cos(o.h) * o.v * dt; o.ph += o.v * dt * .42; if (Math.floor(o.ph * 2) !== o.foot) { o.foot = Math.floor(o.ph * 2); if (o.v > .4) this.on('stomp', o) }
    const r = 1.15, H = HALL; o.x = clamp(o.x, -H.x + r, H.x - r); o.z = clamp(o.z, H.z0 + r, H.z1 - r); if (Math.abs(o.x) < BENCH.x + r && o.z > BENCH.z0 - r) o.z = Math.min(o.z, BENCH.z0 - r); o.y += (floor(o.x, o.z, 1) - o.y) * Math.min(1, 8 * dt)
    for (const p of this.props) if (!p.gone && !p.held && p.mass > 10 && p.fixed && Math.hypot(p.x - o.x, p.z - o.z) < 1.5) this.smash(p, 50, (p.x - o.x) / 1.5, (p.z - o.z) / 1.5, 7, 'x')
    if (d < 1.5 && !(o.up > .5)) { const k = (1.5 - d) / (d || 1); g.x += (g.x - o.x) * k * .5; g.z += (g.z - o.z) * k * .5 }
    for (const m of this.men) if (!m.out && m.state !== 'mech' && !m.held) { const q = far(m, o); if (q < 1.2) { m.x += (m.x - o.x) / (q || 1) * (1.2 - q); m.z += (m.z - o.z) / (q || 1) * (1.2 - q) } }
  }
  area(x, z, r, dmg) { const g = this.g, d = Math.hypot(g.x - x, g.z - z); if (d < r + .2 && g.y < 1.4 + floor(g.x, g.z)) { if (this.hurt(dmg * (1 - .35 * d / r), { x, z }, 'quake') && !g.dead) { g.vx += (g.x - x) / (d || 1) * 5; g.vz += (g.z - z) / (d || 1) * 5 } } for (const m of this.men) { const q = Math.hypot(m.x - x, m.z - z); if (!m.out && m.state !== 'mech' && !m.held && q < r) this.blow(m, 30, (m.x - x) / (q || 1), (m.z - z) / (q || 1), 8, 5, 'boss') } for (const p of this.props) if (!p.gone && !p.held && p.mass > 10 && Math.hypot(p.x - x, p.z - z) < r) this.smash(p, 60, (p.x - x) / r, (p.z - z) / r, 8, 'x') }
  hitBoss(dmg, heavy, kind) {
    const o = this.boss, four = this.left > 1; if (o.gone) return; this.link(kind); this.fury(2)
    if (o.state === 'term') { if (heavy || this.chain % 3 === 0) { const i = o.term.indexOf(1); if (i >= 0) { o.term[i] = 0; this.on('terminal', { i, left: o.term.filter(Boolean).length }) } } return }
    if (o.shield > 0) { if (heavy) { o.shield -= .34; if (o.shield <= 0) { o.shield = 0; o.state = 'stun'; o.t = 0; this.on('shieldBreak') } else this.on('clangBoss') } else this.on('clangBoss'); return }
    o.hp -= dmg * (o.state === 'stun' ? 1.5 : 1); o.stag += dmg; this.stats.damage += dmg; const low = o.max * (o.phase === 1 ? .7 : .35)
    if (o.phase < 3 && o.hp < low) { if (o.phase === 2 && four) { o.hp = low; if (this.time > (o.told || 0)) { o.told = this.time + 6; this.on('lastFour', this.left - 1) } return } o.phase++; o.state = 'stun'; o.t = 1.6; o.stag = 0; this.on('phase', o.phase) }
    if (o.phase === 3 && !o.termDone && o.hp < o.max * .12) o.hp = o.max * .12
    if (o.stag > 260 && o.state !== 'stun') { o.stag = 0; o.state = 'stun'; o.t = .8; this.on('bossStun') }
    this.on('bossHit', { dmg }); if (o.hp <= 0 && this.left === 1) { o.hp = 0; o.gone = true; o.t = 0; this.won = true; this.g.raging = 0; this.defeat(this.men[49], 'boss'); this.on('won') } else if (o.hp <= 0) o.hp = 1
  }
}

// plays by itself, for tests and for the menu picture
export function bot(G, mem) {
  const g = G.g, i = { mx: 0, mz: 0, aim: [Math.sin(g.h), Math.cos(g.h)] }; mem.t = (mem.t || 0) + 1; const o = G.boss && !G.boss.gone ? G.boss : null; let m = null, s = 1e9
  for (const q of G.men) { if (q.out || ['preside', 'mech', 'held'].includes(q.state)) continue; const d = far(q, g) + (q.state === 'down' ? 3 : 0); if (d < s) { s = d; m = q } } if (o && (!m || far(o, g) < s)) { m = o; s = far(o, g) - 1.2 } if (!m) return i
  if (g.hp < 1100 && (g.bananas || g.golden) && s > 1.5) i.eat = true; if (g.rage >= 100 && g.raging <= 0) i.rage = true
  const low = g.hp < 900 && !g.bananas && !g.golden && G.food.find((f) => !f.gone && !f.by), t = low || m, dx = t.x - g.x, dz = t.z - g.z, d = Math.hypot(dx, dz) || 1
  const r = G.rings.find((r) => Math.hypot(r.x - g.x, r.z - g.z) < r.r + .4); if (r && r.life - r.t < .28) { i.dodge = mem.t % 6 === 0; i.mx = (g.x - r.x) || 1; i.mz = (g.z - r.z); return i }
  if (g.held) { i.aim = [0, 0]; const c = G.men.filter((q) => !q.out && !q.held && q.state !== 'down' && q.state !== 'preside' && q.state !== 'mech' && far(q, g) > 2); const q = c[0] || o || { x: 0, z: 0 }, e = far(q, g) || 1; i.aim = [(q.x - g.x) / e, (q.z - g.z) / e]; if (mem.t % 20 === 0) i.throw = true; return i }
  if (s > 1.7 || low) { const w = d > 2.5 ? (() => { mem.jam = Math.hypot(g.vx, g.vz) < .8 ? (mem.jam || 0) + 1 : 0; return [dx / d, dz / d] })() : [dx / d, dz / d]; i.mx = w[0]; i.mz = w[1]; i.sprint = s > 4 && g.st > 30; if (mem.jam > 30) { i.heavy = mem.t % 8 === 0; if (mem.jam > 90) { const a = mem.t / 60; i.mx = Math.sin(a); i.mz = Math.cos(a); i.jump = mem.t % 50 === 0; if (mem.jam > 200) mem.jam = 0 } } if (i.sprint && s < 3.4) i.heavy = true } else if (mem.t % 7 === 0) { const k = (mem.k = (mem.k || 0) + 1) % 11; if (k === 4) i.grab = true; else if (k === 7 || k === 8) i.heavy = true; else if (k === 10 && g.st > 60) i.roar = true; else i.light = true }
  return i
}
