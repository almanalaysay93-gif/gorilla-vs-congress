"""python tools/cost.py   what each part costs on this graphics card: milliseconds a picture with the part off."""
import os, sys, json; sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-game-factory/scripts')); from game import opened
W, H = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '1920x1080').split('x')); S = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
with opened(S, None, False, 'man=1', (W, H)) as (g, n):
    g.evaluate("""()=>{G.opt.scenes='short';G.play();w(60);window.ms=(k=40)=>{const gl=G.renderer.getContext(),b=new Uint8Array(4);const go=()=>{G.picture.draw();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,b)};go();go();const a=[];for(let i=0;i<k;i++){const t=performance.now();go();a.push(performance.now()-t)}a.sort((x,y)=>x-y);return +a[k>>2].toFixed(2)}}""")
    print('all', g.evaluate('()=>ms()')); off = lambda name, a, b: print(name, 'off', g.evaluate('()=>{' + a + ';const r=ms();' + b + ';return r}'), flush=True)
    off('mirror', 'const o=G.view.reflect;G.view.reflect=()=>{}', 'G.view.reflect=o'); off('contact shade and glow', 'G.picture.rich=false', 'G.picture.rich=true'); off('fur', 'G.view.greg.furs.forEach(f=>f.visible=false)', 'G.view.greg.furs.forEach(f=>f.visible=true)')
    if g.evaluate('()=>!!G.view.crowd'): off('gallery', 'G.view.crowd.group.visible=false', 'G.view.crowd.group.visible=true')
    off('members', 'G.view.men.forEach(m=>m.root.visible=false)', 'G.view.men.forEach(m=>m.root.visible=true)'); off('shadows', 'G.renderer.shadowMap.autoUpdate=false', 'G.renderer.shadowMap.autoUpdate=true'); print('all again', g.evaluate('()=>ms()'))
