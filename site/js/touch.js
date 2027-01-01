// PHONE: left thumb walks (push to the edge = run), right thumb on free ground turns the camera, buttons press the same keys as a keyboard.
export const PHONE = new URLSearchParams(location.search).has('touch') || matchMedia('(hover: none) and (pointer: coarse)').matches
export const stick = { x: 0, y: 0, run: false }
export function touchControls(down, up, look) {
  if (!PHONE) return; document.body.classList.add('touch'); const zone = document.querySelector('#walk'), base = document.querySelector('#stick'), knob = document.querySelector('#knob'); let id = null, x0 = 0, y0 = 0
  const end = (e) => { if (e.pointerId !== id) return; id = null; stick.x = stick.y = 0; stick.run = false; knob.style.transform = ''; base.classList.remove('on') }
  zone.addEventListener('pointerdown', (e) => { if (id !== null) return; id = e.pointerId; zone.setPointerCapture?.(id); x0 = e.clientX; y0 = e.clientY; base.style.left = x0 - 55 + 'px'; base.style.top = y0 - 55 + 'px'; base.classList.add('on') })
  zone.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; let x = (e.clientX - x0) / 52, y = (e.clientY - y0) / 52; const l = Math.hypot(x, y); stick.run = l > 1.15; if (l > 1) { x /= l; y /= l } stick.x = x; stick.y = y; knob.style.transform = `translate(${x * 40}px,${y * 40}px)` }); zone.addEventListener('pointerup', end); zone.addEventListener('pointercancel', end)
  const eye = document.querySelector('#eye'); let e2 = null, px = 0, py = 0; eye.addEventListener('pointerdown', (e) => { if (e2 !== null) return; e2 = e.pointerId; px = e.clientX; py = e.clientY; eye.setPointerCapture?.(e2) }); eye.addEventListener('pointermove', (e) => { if (e.pointerId !== e2) return; look((e.clientX - px) * 2.1, (e.clientY - py) * 1.7); px = e.clientX; py = e.clientY }); const off = (e) => { if (e.pointerId === e2) e2 = null }; eye.addEventListener('pointerup', off); eye.addEventListener('pointercancel', off)
  for (const b of document.querySelectorAll('#pad button')) { const c = b.dataset.key; b.addEventListener('pointerdown', (e) => { e.preventDefault(); b.classList.add('in'); down(c) }); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(n, () => { b.classList.remove('in'); up(c) }) }
  document.addEventListener('contextmenu', (e) => e.preventDefault())
}
