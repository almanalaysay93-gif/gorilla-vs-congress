"""python tools/shot.py OUT.jpg [--phone WxH] [--q a=1] "js" "js" ...   runs code in the real game, one picture after each (uses the game tools of pinoy-game-factory)"""
import io, os, sys, argparse; sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-game-factory/scripts')); from game import opened; from PIL import Image
a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('js', nargs='*'); a.add_argument('--phone'); a.add_argument('--q', default=''); a.add_argument('--cols', type=int, default=2); a.add_argument('--safari', action='store_true'); o = a.parse_args(); S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
with opened(S, o.phone, o.safari, 'man=1' + ('&' + o.q if o.q else '')) as (g, note):
    P = []; g.on('console', lambda m: m.type == 'error' and note['errors'].append(m.text[:300])); g.evaluate("()=>{for(const k of['scenes'])G.opt[k]='short'}")
    for j in o.js or ['']:
        r = g.evaluate('()=>{' + j + '}'); print(r) if r is not None else 0; P.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
    c = min(o.cols, len(P)); w = 1280 if c == 1 else 900 if c == 2 else 600; w = min(w, P[0].width); h = round(w * P[0].height / P[0].width); s = Image.new('RGB', (c * w, -(-len(P) // c) * h)); [s.paste(i.resize((w, h), Image.LANCZOS), (k % c * w, k // c * h)) for k, i in enumerate(P)]; s.save(o.out, quality=88)
    print(f"ready {note['ready']:.1f} s, {note['menu'] / 1e6:.1f} MB | errors {note['errors'] or 0} | missing {[m for m in note['missing'] if 'favicon' not in m] or 0}")
