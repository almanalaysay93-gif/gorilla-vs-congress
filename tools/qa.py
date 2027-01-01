"""python tools/qa.py OUT.jpg   the same eight QA cameras every time, for before and after."""
import io, os, sys; sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-game-factory/scripts')); from game import opened; from PIL import Image
S = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'); P = []
C = [("hall", "cam(0,2.1,-9.4, 0,1.9,3, 56)"), ("delegates", "cam(-1.6,1.45,1.3, -2.6,1.15,-.6, 36)"), ("floor", "cam(.3,.6,-4.2, -.6,.35,1.4, 52)"), ("greg face", "cam(.55,1.5,-4.1, 0,1.35,-6, 34)"), ("greg side", "cam(3.0,1.3,-5.6, 0,.95,-6.2, 44)"), ("dais", "cam(2.6,1.9,.2, 0,2.0,4.2, 46)")]
with opened(S, None, False, 'man=1', (1280, 720)) as (g, n):
    g.evaluate("()=>{G.opt.scenes='short';G.play();w(24);document.querySelectorAll('.hud').forEach(e=>e.style.visibility='hidden');window.cam=(x,y,z,a,b,c,f)=>{const k=G.camera;G.view.greg.root.visible=true;k.position.set(x,y,z);k.fov=f;k.updateProjectionMatrix();k.lookAt(a,b,c);k.updateMatrixWorld();G.picture.draw()}}")
    for k, c in C: g.evaluate('()=>{' + c + '}'); P.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
    g.evaluate("()=>{G.game.men.forEach(m=>m.brave=1);w(200);dispatchEvent(new KeyboardEvent('keydown',{code:'KeyK'}));w(26);const q=G.game.g;cam(q.x+3,1.7,q.z+3.2,q.x,.9,q.z+.6,48)}"); P.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
    g.evaluate("()=>{G.playCut('10');while(G.cut.t<4.9)G.step(1/30,false);G.step(1/60)}"); g.wait_for_timeout(500); P.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB')); print('errors', n['errors'] or 0, f"{n['menu']/1e6:.1f} MB")
s = Image.new('RGB', (1920, 2160)); [s.paste(p.resize((960, 540), Image.LANCZOS), (k % 2 * 960, k // 2 * 540)) for k, p in enumerate(P)]; s.save(sys.argv[1], quality=90)
