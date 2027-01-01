"""python tools/check.py full|speed|phone|safari   full: whole session with every scene, by the bot, to the report. speed: real frame times. phone: overlap of the HUD parts at several sizes."""
import io, os, sys, time; sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-game-factory/scripts')); from game import opened; from PIL import Image
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'); what = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else None
def pic(g): return Image.open(io.BytesIO(g.screenshot())).convert('RGB')
def sheet(P, c, w, f): h = max(round(w * p.height / p.width) for p in P); s = Image.new('RGB', (c * w, -(-len(P) // c) * h)); [s.paste(p.resize((w, round(w * p.height / p.width)), Image.LANCZOS), (k % c * w, k // c * h)) for k, p in enumerate(P)]; s.save(f, quality=88)
if what == 'full':
    with opened(S, None, False, 'man=1&bot=1&scenes=1') as (g, n):
        g.evaluate("()=>{window.log=[];G.play()}"); t = time.time(); P = []
        for k in range(60):
            m = g.evaluate("""()=>{let last=window.last||'';for(let i=0;i<900&&G.mode!='end';i++){if(G.game.g.hp<700)G.game.g.hp=1500;G.step(G.mode=='cut'?1/20:1/60,false);const s=G.mode+(G.mode=='cut'?':'+G.cut.S.id:'');if(s!=last){log.push(s+'@'+G.game.time.toFixed(0)+'/'+G.game.left);last=s}}window.last=last;G.step(1/60);return G.mode}""")
            if k % 5 == 4: P.append(pic(g))
            if m == 'end' or time.time() - t > 75: break
        P.append(pic(g)); print(' '.join(g.evaluate('()=>log'))); print('end:', g.evaluate("()=>document.querySelector('#report').innerText.replace(/\\n+/g,' | ')")); print('errors', n['errors'] or 0, 'missing', n['missing'] or 0); sheet(P, 4, 480, out)
if what == 'speed':
    for name, slow, phone in (('desktop', 1, None), ('processor 4x slower', 4, None), ('phone page, 4x slower', 4, '844x390')):
        with opened(S, phone, False, 'bot=1') as (g, n):
            c = g.context.new_cdp_session(g); c.send('Emulation.setCPUThrottlingRate', {'rate': slow}); g.wait_for_timeout(3000)
            r = g.evaluate("""()=>new Promise(ok=>{const a=[];let l=performance.now(),e=l+8000;const f=()=>{const t=performance.now();a.push(t-l);l=t;t<e?requestAnimationFrame(f):ok((a.sort((x,y)=>x-y),{median:a[a.length>>1].toFixed(1),p95:a[a.length*.95|0].toFixed(1),worst:a[a.length-1].toFixed(1),n:a.length,calls:G.renderer.info.render.calls,tris:G.renderer.info.render.triangles,left:G.game.left}))};f()})""")
            w = g.evaluate("""()=>{const t=performance.now();let k=0;G.renderer.info.autoReset=false;G.renderer.info.reset();G.step(1/60);const i={calls:G.renderer.info.render.calls,tris:G.renderer.info.render.triangles};G.renderer.info.autoReset=true;const gl=G.renderer.getContext();const a=performance.now();for(;k<40;k++)G.step(1/60);gl.finish();return {...i,stepMs:((performance.now()-a)/40).toFixed(1)}}"""); print(name, r, w, 'errors', n['errors'] or 0, flush=True)
if what in ('phone', 'safari'):
    P = []
    for size in (['844x390', '836x298', '390x844'] if what == 'phone' else ['844x390']):
        with opened(S, size, what == 'safari', 'man=1&touch=1') as (g, n):
            g.evaluate("()=>{G.opt.scenes='short'}"); g.evaluate('()=>w(1)'); P.append(pic(g)); g.evaluate("()=>{G.play();w(60);const q=G.game;q.voteIn=0;q.g.rage=100;q.g.buff.double=9;q.g.buff.speed=7;q.law.tax=9;q.chain=12;q.chainT=9;q.score=12400;w(20)}"); g.wait_for_timeout(700); P.append(pic(g))
            bad = g.evaluate("""()=>{const ids=['tl','tc','tr','bl','bc','vote','stickx','pauseB'],R=ids.map(i=>[i,document.getElementById(i)]).filter(([,e])=>e&&!e.hidden&&getComputedStyle(e).display!='none').map(([i,e])=>[i,e.getBoundingClientRect()]);for(const b of document.querySelectorAll('#pad button'))R.push([b.dataset.key,b.getBoundingClientRect()]);const o=[];for(let i=0;i<R.length;i++){const a=R[i][1];if(a.left<0||a.top<0||a.right>innerWidth+1||a.bottom>innerHeight+1)o.push(R[i][0]+' outside');for(let j=i+1;j<R.length;j++){const b=R[j][1],x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(x>3&&y>3&&!(R[i][0]=='tc'&&R[j][0]=='vote'))o.push(R[i][0]+' x '+R[j][0])}}return o}""")
            print(size, 'ready', round(n['ready'], 1), 'overlap', bad or 0, 'errors', n['errors'] or 0, flush=True)
    sheet(P, 2, 800 if what == 'safari' else 620, out)
