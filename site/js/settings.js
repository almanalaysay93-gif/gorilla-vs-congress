// SETTINGS: what the player chose, kept for the next visit. The rows are in index.html: data-set = name, value of a button = choice.
export const opt = { music: 'on', voice: 'on', scenes: 'full', graphics: 'auto', sens: '1', shake: 'on', slow: 'on', subs: 'big', buzz: 'on' }
const box = document.querySelector('#set'), rows = [...box.querySelectorAll('[data-set]')], choices = (r) => [...r.querySelectorAll('button')]
for (const r of rows) try { const v = localStorage.getItem('gvc.' + r.dataset.set); if (choices(r).some((b) => b.value === v)) opt[r.dataset.set] = v } catch { /* private window */ }
export const show = () => { for (const r of rows) for (const b of choices(r)) b.setAttribute('aria-pressed', String(opt[r.dataset.set] === b.value)); document.body.classList.toggle('small', opt.subs === 'small') }
export function settings(changed) {
  const set = (n, v) => { opt[n] = v; try { localStorage.setItem('gvc.' + n, v) } catch { /* not kept */ } show(); changed(n) }
  for (const r of rows) r.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b && opt[r.dataset.set] !== b.value) set(r.dataset.set, b.value) })
  document.querySelectorAll('.openSet').forEach((b) => b.addEventListener('click', () => box.showModal())); box.querySelector('#setDone').addEventListener('click', () => box.close()); show(); return set
}
export const save = { get(k, d) { try { return JSON.parse(localStorage.getItem('gvc.' + k)) ?? d } catch { return d } }, put(k, v) { try { localStorage.setItem('gvc.' + k, JSON.stringify(v)) } catch { /* not kept */ } } }
let pad = null; export const padIs = (p) => { pad = p }
export const buzz = (ms, hard = .5) => { if (opt.buzz !== 'on') return; navigator.vibrate?.(ms); pad?.vibrationActuator?.playEffect?.('dual-rumble', { duration: ms * 2, strongMagnitude: hard, weakMagnitude: hard * .6 }).catch(() => {}) }
