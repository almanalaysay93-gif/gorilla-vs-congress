"""python tools/scenes.py OUT.jpg [--phone WxH] [--cols N] [--w N] ID[:t,t,...] ...   pictures of the cut scenes; without times: one in every shot, late in the shot. Scenes run from their start, so cloth, water and bodies are as in the game."""
import io, os, sys, argparse; sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-game-factory/scripts')); from game import opened; from PIL import Image
a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('ids', nargs='+'); a.add_argument('--phone'); a.add_argument('--cols', type=int, default=3); a.add_argument('--w', type=int, default=640); o = a.parse_args(); P = []
with opened(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'), o.phone, False, 'man=1&scenes=1') as (g, n):
    g.on('console', lambda m: m.type == 'error' and n['errors'].append(m.text[:300])); g.evaluate("()=>{G.opt.scenes='short';G.play();w(3);G.opt.scenes='full'}")
    for k in o.ids:
        i, _, T = k.partition(':'); g.evaluate("(i)=>{G.playCut(isNaN(i)?i:+i);document.querySelector('#fade').style.transition='none'}", i); g.wait_for_timeout(700)
        g.wait_for_function("()=>G.mode==\"cut\"", timeout=30000); T = [float(x) for x in T.split(',')] if T else g.evaluate("()=>{const S=G.cut.S;return S.shots.map((s,i)=>{const e=(S.shots[i+1]||[S.len])[0];return s[0]+(e-s[0])*.7})}")
        for t in T: g.evaluate("(t)=>{while(G.cut.on&&G.cut.t<t)G.step(1/30,false);G.step(1/60)}", t); g.wait_for_timeout(120); P.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
        r = g.evaluate("()=>{const i=G.renderer.info;i.autoReset=false;i.reset();G.step(1/60);const c=i.render.calls,t=i.render.triangles;i.autoReset=true;const gl=G.renderer.getContext(),b=new Uint8Array(4),a=performance.now();for(let k=0;k<20;k++){G.step(1/600);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,b)}const m=(performance.now()-a)/20;G.cut.on&&G.cut.end();return `${c} calls, ${(t/1e3)|0}k triangles, ${m.toFixed(1)} ms`}"); print(i, r, flush=True)
    print('errors', n['errors'] or 0, 'missing', [m for m in n['missing'] if 'favicon' not in m] or 0)
c = min(o.cols, len(P)); h = round(o.w * P[0].height / P[0].width); s = Image.new('RGB', (c * o.w, -(-len(P) // c) * h)); [s.paste(p.resize((o.w, h), Image.LANCZOS), (k % c * o.w, k // c * h)) for k, p in enumerate(P)]; s.save(o.out, quality=88)
