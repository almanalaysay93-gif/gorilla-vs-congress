"""python tools/real.py OUT.jpg   real time, real keys and mouse buttons as a person: start, skip the scenes, walk, punch, grab, throw, pause, a headline at rest."""
import io, os, sys; sys.path.insert(0, os.path.expanduser('~/.claude/skills/pinoy-game-factory/scripts')); from game import opened; from PIL import Image
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'); P = []; say = lambda *a: print(*a, flush=True)
with opened(S, None, False, 'x=1') as (g, n):
    snap = lambda: P.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB')); st = lambda: g.evaluate("()=>({mode:G.mode,left:G.game.left,x:+G.game.g.x.toFixed(1),z:+G.game.g.z.toFixed(1),act:G.game.g.act,held:!!G.game.g.held,thrown:G.game.stats.thrown,hits:G.game.stats.hits,hp:G.game.g.hp|0})")
    g.click('#go'); g.wait_for_timeout(1200); say('start', st(), g.evaluate('()=>G.cut.S.id')); g.keyboard.down('Space'); g.wait_for_timeout(900); g.keyboard.up('Space'); g.wait_for_timeout(400); say('skip 1', st(), g.evaluate('()=>G.cut.S.id')); g.wait_for_timeout(700); g.keyboard.down('Space'); g.wait_for_timeout(900); g.keyboard.up('Space'); g.wait_for_timeout(500); say('skip 2', st())
    g.keyboard.down('KeyW'); g.keyboard.down('ShiftLeft'); g.wait_for_timeout(900); snap(); g.keyboard.up('ShiftLeft'); g.keyboard.up('KeyW'); say('walked', st()); g.mouse.move(640, 360)
    for k in range(10): g.mouse.down(); g.wait_for_timeout(60); g.mouse.up(); g.wait_for_timeout(240); k == 5 and snap()
    say('punched', st())
    for k in range(6):
        g.keyboard.press('KeyE'); g.wait_for_timeout(450)
        if st()['held']: break
        g.keyboard.down('KeyW'); g.wait_for_timeout(350); g.keyboard.up('KeyW')
    say('grab', st()); snap(); g.keyboard.press('KeyE'); g.wait_for_timeout(420); snap(); g.wait_for_timeout(500); say('throw', st())
    g.keyboard.press('Escape'); g.wait_for_timeout(300); say('pause', st()); g.click('#go'); g.wait_for_timeout(300); say('back', st()); g.evaluate("()=>{const q=G.game;q.g.safe=99;G.playCut('5')}"); g.wait_for_timeout(1300); snap(); g.wait_for_timeout(5600); say('after scene', st())
    g.click('body'); g.evaluate("()=>{G.game.g.hp=1;G.game.g.safe=0;G.game.hurt(50,{x:0,z:0},'x')}"); g.wait_for_timeout(2600); snap(); g.wait_for_timeout(2500); say('dead', st()); say('errors', n['errors'] or 0, 'missing', n['missing'] or 0, 'sound', g.evaluate("()=>[G.sound.ctx?.state,Object.keys(G.sound.buf).length]"))
w = 640; s = Image.new('RGB', (2 * w, 360 * -(-len(P) // 2))); [s.paste(p.resize((w, 360)), (k % 2 * w, k // 2 * 360)) for k, p in enumerate(P)]; s.save(sys.argv[1], quality=90)
