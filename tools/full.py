"""python tools/full.py OUT.jpg   the full screen button and the key V, on, off, in the fight, and the hint on an iPhone."""
import io, os, sys; sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-game-factory/scripts')); from game import opened; from PIL import Image
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'); P = []; F = '()=>[!!document.fullscreenElement,document.querySelector("#full").textContent,G.mode,innerWidth+"x"+innerHeight]'
with opened(S, None, False, 'x=1') as (g, n):
    snap = lambda: P.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB')); print('start', g.evaluate(F)); snap(); g.click('#full'); g.wait_for_timeout(700); r = g.evaluate(F); print('button', r); assert r[0]
    g.evaluate("()=>{G.opt.scenes='short'}"); g.click('#go'); g.wait_for_timeout(900); r = g.evaluate(F); print('in the fight', r); assert r[0] and r[2] == 'play'; g.keyboard.press('KeyV'); g.wait_for_timeout(600); r = g.evaluate(F); print('key off', r); assert not r[0] and r[2] == 'play'; g.keyboard.press('KeyV'); g.wait_for_timeout(600); r = g.evaluate(F); print('key on', r); assert r[0]; print('errors', n['errors'] or 0)
for size in ('844x390', '390x844'):
    with opened(S, size, True, 'man=1&touch=1') as (g, n):
        g.evaluate("()=>{w(1);Element.prototype.requestFullscreen=undefined;Element.prototype.webkitRequestFullscreen=undefined;document.documentElement.requestFullscreen=document.documentElement.webkitRequestFullscreen=undefined}"); g.click('#full'); g.wait_for_timeout(200); print(size, 'hint:', g.inner_text('#fullNote'), '| errors', n['errors'] or 0); P.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
s = Image.new('RGB', (1500, 450)); x = 0
for p in P: w = round(p.width * 450 / p.height); w = min(w, 640); s.paste(p.resize((w, round(p.height * w / p.width))), (x, 0)); x += w + 6
s.save(sys.argv[1])
