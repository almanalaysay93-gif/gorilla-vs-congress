"""python tools/live.py URL OUT.jpg   opens the published game on desktop, phone and in Safari's engine, starts it and plays a little."""
import io, os, sys; sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-game-factory/scripts')); from game import opened; from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def one(a):
    name, phone, saf = a
    with opened(sys.argv[1], phone, saf, 'man=1&bot=1') as (g, n):
        g.evaluate("()=>{G.play();w(200)}"); g.wait_for_timeout(1500); return name, f"menu {n['ready']:.1f} s, {n['menu']/1e6:.1f} MB, errors {n['errors'] or 0}, missing {n['missing'] or 0}, left {g.evaluate('()=>G.game.left')}", Image.open(io.BytesIO(g.screenshot())).convert('RGB')
with ThreadPoolExecutor(3) as x: R = list(x.map(one, (('desktop', None, False), ('phone', '844x390', False), ('safari', '844x390', True))))
s = Image.new('RGB', (1500, 300)); [(print(a, b), s.paste(p.resize((500, round(500 * p.height / p.width))), (i * 500, 0))) for i, (a, b, p) in enumerate(R)]; s.save(sys.argv[2])
