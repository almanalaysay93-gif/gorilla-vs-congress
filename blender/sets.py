# The outdoor sets of the cut scenes: flooded barangay, zoo, dusk street, Congress plaza, MRT station. Built from code, lit by a real sky, everything baked into one picture per set.
# blender -b --factory-startup -P sets.py -- NAME [look]      look: only quick pictures from the film cameras, no bake. Run signs.py first. Places are in game axes (x right, y up, z to the camera).
import bpy, sys, os, math, random, json, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import numpy as np; from mathutils import Matrix, Vector, Euler
NAME = sys.argv[sys.argv.index('--') + 1]; LOOK = 'look' in sys.argv; PH = OUT + '/ph/'; K = 4.0; KAMOTE = 'D:/ai mem/AlAi PC/coastal-road-kamote/site/assets/models/'
bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data; sc = bpy.context.scene; bpy.ops.preferences.addon_enable(module='cycles'); gpu(64); sc.view_settings.view_transform = 'AgX'
AX = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                 # game axes -> Blender axes
R = random.Random(7); rnd = lambda a, b: R.uniform(a, b)
# ---- building blocks
class Bag:
    def __init__(s): s.v, s.f, s.m, s.uv, s.part = [], [], [], [], []; s.n = 0
    def add(s, V, F, m, uv=None):
        b = len(s.v); s.v += V; s.n += 1
        for i, f in enumerate(F): s.f.append([b + k for k in f]); s.m.append(m); s.uv.append(uv[i] if uv else None); s.part.append(s.n)
BAGS = {}; M = [Matrix()]; cur = ['main']; MATS = []
def bag(): return BAGS.setdefault(cur[0], Bag())
class at:
    def __init__(s, x=0, y=0, z=0, ry=0, rx=0, rz=0): s.m = Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz), 'XYZ').to_matrix().to_4x4()
    def __enter__(s): M.append(M[-1] @ s.m)
    def __exit__(s, *a): M.pop()
class into:
    def __init__(s, n): s.n = n
    def __enter__(s): s.o = cur[0]; cur[0] = s.n
    def __exit__(s, *a): cur[0] = s.o
def put_in(V, F, m, uv=None): T = M[-1]; bag().add([tuple(T @ Vector(v)) for v in V], F, m, uv)
CUBE = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
def box(w, h, d, m, x=0, y=0, z=0, ry=0, rx=0, rz=0):
    with at(x, y, z, ry, rx, rz): w, h, d = w / 2, h / 2, d / 2; put_in([(-w, -h, -d), (w, -h, -d), (w, h, -d), (-w, h, -d), (-w, -h, d), (w, -h, d), (w, h, d), (-w, h, d)], CUBE, m)
def quad(w, h, m, x=0, y=0, z=0, ry=0, rx=0, rz=0):
    with at(x, y, z, ry, rx, rz): w, h = w / 2, h / 2; put_in([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [(0, 1, 2, 3)], m, [((0, 0), (1, 0), (1, 1), (0, 1))])
def cyl(r, h, m, x=0, y=0, z=0, r2=None, n=14, rx=0, rz=0, cap=True, ry=0):
    r2 = r if r2 is None else r2
    with at(x, y, z, ry, rx, rz):
        V = [(math.sin(i / n * 2 * math.pi) * q, s * h / 2, math.cos(i / n * 2 * math.pi) * q) for s, q in ((-1, r), (1, r2)) for i in range(n)]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if cap: F += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        put_in(V, F, m)
def ball(r, m, x, y, z, sy=1, n=12, k=7, top=1.0, bottom=-1.0):
    V, F = [], []
    for j in range(k + 1):
        a = math.asin(bottom) + (math.asin(top) - math.asin(bottom)) * j / k
        for i in range(n): b = i / n * 2 * math.pi; V.append((x + math.sin(b) * math.cos(a) * r, y + math.sin(a) * r * sy, z + math.cos(b) * math.cos(a) * r))
    put_in(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], m)
def ring(r, t, m, x, y, z, rx=0, n=28, k=10, ry=0):
    with at(x, y, z, ry, rx): put_in([((r + math.cos(b) * t) * math.cos(a), math.sin(b) * t, (r + math.cos(b) * t) * math.sin(a)) for a in [i / n * 2 * math.pi for i in range(n)] for b in [j / k * 2 * math.pi for j in range(k)]], [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n) for j in range(k)], m)
def tube(P, r, m, n=4):
    """a wire or pipe through points"""
    V, F = [], []; P = [Vector(p) for p in P]
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); b = d.cross(a)
        V += [tuple(p + (a * math.cos(k / n * 2 * math.pi) + b * math.sin(k / n * 2 * math.pi)) * r) for k in range(n)]
    with into('thin'): put_in(V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(P) - 1) for k in range(n)], m)
def wire(a, b, sag=.5, r=.012, n=10): tube([tuple(Vector(a).lerp(Vector(b), i / n) - Vector((0, sag * (1 - (2 * i / n - 1) ** 2), 0))) for i in range(n + 1)], r, black, 3)
def thin(w, h, d, m, *a, **k):
    with into('thin'): box(w, h, d, m, *a, **k)
# ---- materials: photo surfaces or paint, with rain streaks, dirt in the corners and (flood) a waterline
def material(name, color=(.6, .6, .6), photo=None, size=2., streak=.35, dirt=.5, emit=0, sheet=None, bump=.3, stain=0, wave=0, bricks=None, spot=0):
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .1; new = N.new; i = MATS.append(m) or len(MATS) - 1
    def mix(mode, f, a, c):
        q = new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode
        for k, v in ((0, f), (6, a), (7, c)):
            if hasattr(v, 'links'): L.new(v, q.inputs[k])
            else: q.inputs[k].default_value = (*v, 1) if isinstance(v, tuple) else v
        return q.outputs[2]
    def mapr(v, a, c, d=0., e=1.): q = new('ShaderNodeMapRange'); L.new(v, q.inputs[0]); [setattr(q.inputs[k + 1], 'default_value', x) for k, x in enumerate((a, c, d, e))]; return q.outputs[0]
    G = new('ShaderNodeNewGeometry'); pos = G.outputs['Position']
    def scaled(s): q = new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY'; L.new(pos, q.inputs[0]); q.inputs[1].default_value = s; return q.outputs[0]
    def noise(s, det=5): q = new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 1; q.inputs['Detail'].default_value = det; L.new(scaled(s), q.inputs['Vector']); return q.outputs[0]
    h = None
    if sheet:
        u = new('ShaderNodeUVMap'); u.uv_map = 'src'; q = new('ShaderNodeTexImage'); q.image = D.images.load(f'{OUT}/signs/{sheet}.png', check_existing=True); q.extension = 'EXTEND'; L.new(u.outputs[0], q.inputs[0]); c = q.outputs[0]
    elif photo:
        q = new('ShaderNodeTexImage'); q.image = D.images.load(f'{PH}{photo}_diff.jpg', check_existing=True); q.projection = 'BOX'; q.projection_blend = .1; L.new(scaled((1 / size,) * 3), q.inputs[0]); h = q.outputs[0]; g = new('ShaderNodeRGBToBW'); L.new(h, g.inputs[0]); a = np.empty(len(q.image.pixels), np.float32); q.image.pixels.foreach_get(a); a = a.reshape(-1, 4)[::97, :3]; lin = np.where(a < .04, a / 12.9, ((a + .055) / 1.055) ** 2.4); mean = float((lin @ [.2126, .7152, .0722]).mean())
        c = h if color is None else mix('MULTIPLY', 1., mapr(g.outputs[0], 0, mean * 2, 0, 2), color)
    else: c = mix('MIX', mapr(noise((1.3,) * 3), .35, .65), color, tuple(x * .86 for x in color))
    if bricks:
        q = new('ShaderNodeTexBrick'); q.offset = bricks[3] if len(bricks) > 3 else .5; uv = new('ShaderNodeCombineXYZ'); sx = new('ShaderNodeSeparateXYZ'); L.new(pos, sx.inputs[0]); n2 = new('ShaderNodeSeparateXYZ'); L.new(G.outputs['Normal'], n2.inputs[0]); flat = bricks[2] == 'floor'
        add = new('ShaderNodeMath'); L.new(sx.outputs[0], add.inputs[0]); (None if flat else L.new(sx.outputs[1], add.inputs[1])); flat and setattr(add.inputs[1], 'default_value', 0); L.new(add.outputs[0], uv.inputs[0]); L.new(sx.outputs[1 if flat else 2], uv.inputs[1]); L.new(uv.outputs[0], q.inputs['Vector'])
        q.inputs['Scale'].default_value = 1; q.inputs['Brick Width'].default_value = bricks[0]; q.inputs['Row Height'].default_value = bricks[1]; q.inputs['Mortar Size'].default_value = .008; q.inputs['Color1'].default_value = (1, 1, 1, 1); q.inputs['Color2'].default_value = (.84, .84, .84, 1); q.inputs['Mortar'].default_value = (.45, .43, .4, 1); c = mix('MULTIPLY', 1., c, q.outputs[0])
    if streak: c = mix('MULTIPLY', mapr(noise((2.6, 2.6, .22)), .5, .72, 0, streak), c, (.33, .29, .24))
    if spot: c = mix('MULTIPLY', mapr(noise((.9, .9, .9), 8), .52, .62, 0, spot), c, (.3, .28, .26))
    if dirt: a = new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = .5; a.samples = 6; c = mix('MULTIPLY', mapr(a.outputs['AO'], .35, .95, dirt, 0), c, (.3, .25, .2))
    if stain: s = new('ShaderNodeSeparateXYZ'); L.new(pos, s.inputs[0]); q = new('ShaderNodeMath'); L.new(s.outputs[2], q.inputs[0]); w = new('ShaderNodeMath'); w.operation = 'MULTIPLY'; L.new(noise((1.5, 1.5, .4)), w.inputs[0]); w.inputs[1].default_value = -.9; L.new(w.outputs[0], q.inputs[1]); c = mix('MULTIPLY', mapr(q.outputs[0], stain - .62, stain - .3, .85, 0), c, (.3, .2, .11))
    L.new(c, b.inputs['Base Color'])
    if emit: L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    if h and bump: q = new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .02; L.new(h, q.inputs['Height']); L.new(q.outputs[0], b.inputs['Normal'])
    return i
FL = 1.62 if NAME == 'flood' else 0; lit = NAME in ('street',); plaster = lambda n, c, **k: material(n, c, 'painted_plaster_wall', 2.4, streak=.6, stain=FL, **k)
cream, mint, pink, blue, ochre, white = [plaster(n, c) for n, c in (('cream', (.62, .54, .38)), ('mint', (.3, .48, .38)), ('pink', (.62, .33, .28)), ('blue', (.2, .36, .5)), ('ochre', (.6, .36, .13)), ('white', (.68, .66, .6)))]
chb = material('chb', (.36, .35, .33), 'concrete_wall_008', 2, streak=.5, bricks=(.4, .2, 'wall'), stain=FL); concrete = material('concrete', (.42, .41, .38), 'concrete_wall_008', 2.5, streak=.5, stain=FL); slab = material('slab', (.4, .38, .35), 'concrete_floor_worn_001', 2.5, streak=0, spot=.4)
iron = material('iron', (.42, .44, .45), 'corrugated_iron', 2, streak=.3, dirt=.2, stain=FL); rust = material('rust', None, 'corrugated_iron', 2, streak=.2, dirt=.2, stain=FL); redroof = material('redroof', (.36, .08, .05), 'corrugated_iron', 2, dirt=.2); greenroof = material('greenroof', (.08, .22, .15), 'corrugated_iron', 2, dirt=.2)
wood = material('wood', None, 'weathered_planks', 1.6, streak=.4, stain=FL); paintwood = material('paintwood', (.16, .28, .3), 'weathered_planks', 1.6, stain=FL); metal = material('metal', (.3, .31, .32), 'rusty_metal_02', 2, streak=.2); black = material('black', (.02, .02, .022), streak=0, dirt=0); dark = material('dark', (.035, .03, .028), streak=0, dirt=0); steel = material('steel', (.5, .52, .54), streak=.15)
glass = material('glass', (.1, .14, .17), streak=.3, dirt=0, emit=.0); warm = material('warm', (1, .62, .27), streak=.25, dirt=.0, emit=2.4); cool = material('cool', (.75, .9, 1), streak=.2, dirt=.0, emit=1.6); leaf = material('leaf', (.07, .17, .035), streak=0, dirt=.3); leaf2 = material('leaf2', (.13, .24, .05), streak=0, dirt=.3); bark = material('bark', (.16, .115, .08), streak=.5); tank = material('tank', (.1, .22, .42)); red = material('red', (.5, .05, .03)); yellow = material('yellow', (.75, .48, .03)); ivory = material('ivory', (.72, .66, .5)); gold = material('gold', (.62, .4, .1), streak=.1)
cloths = [material('cl%d' % i, c, streak=0, dirt=.2) for i, c in enumerate(((.55, .1, .08), (.7, .68, .6), (.1, .2, .42), (.62, .42, .08), (.16, .36, .24), (.55, .3, .4)))]
def sign(n, w, h, x=0, y=0, z=0, ry=0, rx=0, rz=0, emit=0, back=True):
    m = next((i for i, q in enumerate(MATS) if q.name == f's_{n}_{emit}'), None); m = material(f's_{n}_{emit}', sheet=n, streak=.25, dirt=.2, emit=emit) if m is None else m; quad(w, h, m, x, y, z, ry, rx, rz)
    if back:
        with at(x, y, z, ry, rx, rz): box(w + .06, h + .06, .05, metal, 0, 0, -.03)
# ---- parts of a Philippine street
def window(w, h, x, y, z=0, kind=None, awn=None, bars=True):
    kind = glass if kind is None else kind; quad(w, h, kind, x, y, z - .1)
    for s in (-1, 1): box(.07, h + .12, .16, ivory, x + s * w / 2, y, z); box(w + .14, .07, .16, ivory, x, y + s * h / 2, z)
    box(w + .3, .06, .28, concrete, x, y - h / 2 - .07, z + .05); thin(.04, h, .05, ivory, x, y, z - .05)
    if bars: [thin(.018, h, .018, black, x - w / 2 + w * (i + .5) / 8, y, z + .07) for i in range(8)]; thin(w, .018, .018, black, x, y + h * .2, z + .07); thin(w, .018, .018, black, x, y - h * .2, z + .07)
    else: [thin(w - .06, .012, .1, steel, x, y - h / 2 + h * (i + .5) / 9, z - .03, rx=.6) for i in range(9)]
    if awn is not None: box(w + .5, .035, .75, awn, x, y + h / 2 + .28, z + .36, rx=.42)
def wall(w, h, m, holes, z=0, t=.18):
    """a front with real openings"""
    X = sorted({-w / 2, w / 2, *[a for q in holes for a in (q[0] - q[2] / 2, q[0] + q[2] / 2)]}); Y = sorted({0, h, *[a for q in holes for a in (q[1] - q[3] / 2, q[1] + q[3] / 2)]})
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]):
            if not any(abs((a + b) / 2 - q[0]) < q[2] / 2 and abs((c + d) / 2 - q[1]) < q[3] / 2 for q in holes): box(b - a, d - c, t, m, (a + b) / 2, (c + d) / 2, z - t / 2)
def laundry(x0, x1, y, z):
    wire((x0, y, z), (x1, y, z), .07, .008, 6); x = x0 + .2
    while x < x1 - .4: w = rnd(.3, .6); h = rnd(.4, .8); box(w, h, .025, R.choice(cloths), x + w / 2, y - h / 2 - .05, z, rz=rnd(-.04, .04), rx=rnd(-.08, .08)); x += w + rnd(.05, .2)
def house(w, d, floors, m, roof='shed', shop=None, seed=0, sheet=None, balcony=True, people=None):
    R.seed(seed * 13 + 5); H = 2.95; glow = lambda: (R.choice((warm, warm, cool, glass, glass)) if lit else glass); rm = sheet if sheet is not None else R.choice((iron, rust, redroof, rust))
    for s in (-1, 1): box(.18, H * floors, d, m, s * (w / 2 - .09), H * floors / 2, -d / 2)
    box(w, H * floors, .18, m, 0, H * floors / 2, -d + .09); box(w - .3, .1, d - .3, concrete, 0, H * floors - .1, -d / 2); [box(w - .36, .1, d - .4, concrete, 0, H * i, -d / 2) for i in range(floors)]
    for i in range(floors):
        y = H * i; holes, todo = [], []
        if i == 0 and shop == 'store': holes.append((-.35, 1.45, w * .62, 1.15)); todo.append(lambda: store(w * .62, y))
        elif i == 0 and shop == 'shutter': holes.append((0, 1.2, w - .7, 2.4)); todo.append(lambda: shutter(w - .7))
        else:
            n = 2 if w > 4.2 else 1
            for k in range(n): x = (k - (n - 1) / 2) * w * .5; ww = R.choice((1.1, 1.4, 1.5)); holes.append((x, 1.55, ww, 1.2)); g = glow(); b = R.random() < .6; a = R.choice((None, iron, greenroof, rust)); todo.append(lambda x=x, ww=ww, g=g, b=b, a=a, y=y: window(ww, 1.2, x, y + 1.55, -.06, g, a, b))
            if R.random() < .5: box(.75, .48, .5, steel, rnd(-w * .1, w * .1), y + 2.5, .2); [thin(.7, .012, .02, dark, 0, y + 2.32 + k * .05, .46) for k in range(7)]
        with at(0, y): wall(w, H, m, holes)
        for q in todo: q()
        if i: box(w + .16, .16, .24, concrete, 0, y, .04)
        if i and balcony and R.random() < .75:
            box(w * .92, .12, 1., concrete, 0, y + .02, .5); [thin(.03, .95, .03, black, -w * .45 + w * .9 * k / 22, y + .55, .97) for k in range(23)]; box(w * .92, .06, .07, ivory, 0, y + 1.04, .97); [thin(.03, .95, .03, black, s * w * .45, y + .55, .5) for s in (-1, 1)]; laundry(-w * .4, w * .4, y + 2.35, .8) if R.random() < .7 else 0
            if people is not None: people.append((M[-1] @ Vector((rnd(-w * .25, w * .25), y + .08, .62)), M[-1]))
    y = H * floors
    if roof == 'shed': box(w + .8, .05, d + 1.3, rm, 0, y + .55, -d / 2 + .1, rx=.12); box(w, .7, .12, m, 0, y + .25, -.06); [box(.12, .9 - .3 * k, d, m, s * (w / 2 - .06), y + .2, -d / 2) for s in (-1, 1) for k in (0,)]
    elif roof == 'gable':
        for s in (-1, 1): box(w / 2 / math.cos(.45) + .5, .05, d + 1, rm, s * (w / 4 + .1), y + w / 4 * math.tan(.45) + .05, -d / 2, rz=-s * .45)
        put_in([(-w / 2, y, 0), (w / 2, y, 0), (0, y + w / 2 * math.tan(.45), 0)], [(0, 1, 2)], m)
    else:
        for s in (-1, 1): box(.14, .8, d, m, s * (w / 2 - .07), y + .4, -d / 2)
        box(w, .8, .14, m, 0, y + .4, -.07); cyl(.55, 1.3, tank if R.random() < .5 else steel, w * .25, y + 1.5, -1.6); [thin(.06, .9, .06, metal, w * .25 + a * .4, y + .5, -1.6 + b * .4) for a in (-1, 1) for b in (-1, 1)]; [thin(.03, 1.1, .03, rust, -w / 2 + .3 + k * (w - .6) / 4, y + 1.1, -.2) for k in range(5)]
    tube([(w / 2 - .25, .2, .06), (w / 2 - .25, y, .06)], .045, ivory, 6); tube([(-w * .3, y + .4, -1), (-w * .3, y + 2.6, -1)], .02, steel); [tube([(-w * .3 - .5 + k * .08, y + 2.0 + k * .15, -1), (-w * .3 + .5 - k * .08, y + 2.0 + k * .15, -1)], .01, steel) for k in range(4)]
def store(w, y=0):
    sign('shelf', w, 1.15, -.35, y + 1.45, -.7, back=False, emit=1.1 if lit else .35); box(w + .2, .07, .5, wood, -.35, y + .88, .12); [thin(.014, 1.15, .014, black, -.35 - w / 2 + w * (k + .5) / 16, y + 1.45, .02) for k in range(16)]; box(w + .9, .035, 1.25, greenroof, -.35, y + 2.42, .55, rx=.3); sign('store', w + .5, .55, -.35, y + 2.75, .22); [box(rnd(.1, .2), rnd(.25, .4), .03, R.choice(cloths), -.35 - w / 2 + .2 + k * w / 7, y + 1.85, .1) for k in range(7)]
def shutter(w): box(w, 2.4, .06, steel, 0, 1.2, -.12); [box(w, .025, .05, metal, 0, .1 + k * .12, -.08) for k in range(20)]
def post(x, z, h=8.5, lamp=True, side=1):
    cyl(.15, h, concrete, x, h / 2, z, .1, 10); box(2., .1, .1, wood, x, h - .7, z); box(1.5, .1, .1, wood, x, h - 1.3, z); [cyl(.05, .14, ivory, x + a, h - .58, z, n=6) for a in (-.85, -.3, .3, .85)]; cyl(.27, .8, metal, x + .36 * side, h - 2.1, z, n=12); R.seed(int(x * 7 + z * 3)); [tube([(x + .12, h - 2.6 - k * .1, z), (x + .3 + k * .03, h - 2.9 - k * .15, z + .2), (x + .1, h - 3.3 - k * .05, z + .05)], .012, black, 3) for k in range(5)]
    for k in range(3): box(.28, .4, .14, steel, x, 2.2 + k * .5, z + .2)
    if lamp: tube([(x, h - 2.6, z), (x + side * .7, h - 2.2, z), (x + side * 1.5, h - 2.15, z)], .03, steel, 6); box(.5, .09, .2, steel, x + side * 1.6, h - 2.16, z); quad(.42, .16, warm if lit else ivory, x + side * 1.6, h - 2.21, z, rx=math.pi / 2)
def wires(P, h=8.5):
    for a, b in zip(P, P[1:]):
        for k, (dx, dy) in enumerate(((-.85, -.5), (-.3, -.5), (.3, -.5), (.85, -.5), (-.6, -1.2), (.1, -1.2), (.6, -1.25), (0, -2.9), (.05, -3.05), (.1, -3.2))): wire((a[0] + dx, h + dy, a[1]), (b[0] + dx, h + dy, b[1]), .35 + k % 4 * .14, .011 + (k > 6) * .012)
def palm(x, z, h=7, y=0, s=1):
    R.seed(int(x * 31 + z * 17)); lean = rnd(-.5, .5); P = [(x + lean * (i / 8) ** 2 * 1.6, y + h * i / 8, z) for i in range(9)]
    for a, b in zip(P, P[1:]):
        d = Vector(b) - Vector(a); cyl(.17, d.length, bark, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z, .14, 9, rz=-math.atan2(d.x, d.y), cap=False)
    T = Vector(P[-1])
    with into('thin'):
        for k in range(15):
            a = k * 2.4; up = rnd(.15, .95); L = rnd(2.2, 3.) * s; f = Vector((math.cos(a), 0, math.sin(a))); side = Vector((-f.z, 0, f.x)); pts = [T + f * L * q + Vector((0, up * L * q * 1.1 - q * q * L * (1.25 if up > .5 else .95), 0)) for q in (0, .15, .3, .45, .6, .75, .9, 1)]; lm = leaf if k % 3 else leaf2
            for i in range(1, 8):
                for j in range(3):
                    q = pts[i - 1].lerp(pts[i], j / 3); dr = (pts[i] - pts[i - 1]).normalized(); l = .62 * s * (1 - abs(i / 8 - .4) * 1.1)
                    for e in (-1, 1): tip = q + side * e * l + dr * l * .55 - Vector((0, l * .45, 0)); put_in([tuple(q - dr * .065), tuple(q + dr * .065), tuple(tip)], [(0, 1, 2) if e > 0 else (1, 0, 2)], lm)
def tree(x, z, h=6, r=2.3, y=0):
    R.seed(int(x * 11 + z * 5)); cyl(.22, h * .6, bark, x, y + h * .3, z, .13, 9, cap=False); C = [(x + rnd(-r, r) * .6, y + h * .75 + rnd(-.25, .5) * r, z + rnd(-r, r) * .6, rnd(.45, .7) * r) for _ in range(9)]
    for c in C[:5]: tube([(x, y + h * .5, z), (c[0], c[1], c[2])], .05, bark)
    with into('thin'):
        for c in C:
            for _ in range(150):
                d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); p = Vector(c[:3]) + d * c[3] * rnd(.75, 1.05); a = d.cross(Vector((R.random(), 1, R.random()))).normalized() * .17; b = (d.cross(a).normalized() * .9 + d * rnd(-.5, .5)) * .2; put_in([tuple(p - b), tuple(p + a * .6), tuple(p + b), tuple(p - a * .6)], [(0, 1, 2, 3)], leaf if R.random() < .6 else leaf2)
def hedge(w, h, d, x, y, z):
    box(w - .1, h - .08, d - .1, leaf, x, y + h / 2 - .04, z)
    with into('thin'):
        for _ in range(int((w * h + w * d) * 130)):
            top = R.random() < d / (h + d); p = Vector((x + rnd(-w, w) / 2, y + h if top else y + rnd(0, h), z + (rnd(-d, d) / 2 if top else d / 2))); a = Vector((rnd(-1, 1), rnd(-1, 1), rnd(-.4, .4))).normalized() * .05; b = a.cross(Vector((0, .6, 1))).normalized() * .08 + Vector((0, .02, .03)); put_in([tuple(p - b), tuple(p + a), tuple(p + b), tuple(p - a)], [(0, 1, 2, 3)], leaf if R.random() < .6 else leaf2)
def tower(x, z, w, h, m, y=0, d=6, seed=0):
    """far building with windows on its front"""
    R.seed(seed + int(x * 3)); box(w, h, d, m, x, y + h / 2, z - d / 2); n = max(2, int(w / 1.5)); q = int(h / 2.9)
    for j in range(q):
        for i in range(n): quad(w / n * .6, 1.3, R.choice((warm, glass, glass, cool)) if lit or NAME == 'mrt' else glass, x - w / 2 + w / n * (i + .5), y + 1.7 + j * 2.9, z + .03)
        box(w + .1, .14, .2, concrete, x, y + 2.9 * (j + 1) - .15, z)
    box(w * .3, 2, 2, m, x, y + h + 1, z - 2)
def ground(w, d, m, y=0, x=0, z=0, step=2.):
    """tiles of 2 m, so that near ones can get more picture than far ones"""
    nx, nz = max(1, round(w / step)), max(1, round(d / step))
    for i in range(nx):
        for j in range(nz): quad(w / nx, d / nz, m, x - w / 2 + w / nx * (i + .5), y, z - d / 2 + d / nz * (j + .5), rx=-math.pi / 2)
def car(f, x, y, z, ry, rz=0, rx=0):
    """the painted cars of Coastal Road Kamote"""
    old = set(D.objects); bpy.ops.import_scene.gltf(filepath=KAMOTE + f + '.glb'); new = [o for o in D.objects if o not in old]; bpy.context.view_layer.update(); obs = [o for o in new if o.type == 'MESH']; V = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]; lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]; c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])); turn = math.pi / 2 if hi[1] - lo[1] > hi[0] - lo[0] else 0
    T = AX @ M[-1] @ Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz), 'XYZ').to_matrix().to_4x4() @ AX.inverted() @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation(-c)
    for o in obs:
        W = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(T @ W); CARS.append(o)
        for s in o.material_slots:
            for n in s.material.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': n.inputs['Metallic'].default_value = 0; [s.material.node_tree.links.remove(l) for l in list(n.inputs['Metallic'].links)]
    for o in new:
        if o.type != 'MESH': D.objects.remove(o)
CARS = []; PEOPLE = []; WATER = None; SUN = None
def who(x, y, z, h): PEOPLE.append([round(x, 2), round(y, 2), round(z, 2), round(h, 2)])
# ---- the five sets: film cameras [from, look, lens] in the places of the set
if NAME == 'flood':
    SKY, SKYK, TURN = 'overcast_soil_puresky', .42, 2.2; WATER = 1.02; CAMS = [((0, 1.62, 1.9), (0, 1.5, 0), 32), ((0, 1.66, 2.5), (0, 1.48, 0), 32), ((.3, 1.9, 3), (0, 1.5, -2), 40), ((.9, 4.2, 11), (-.1, 1.7, -7), 46)]
    def row(side):
        z = 7.5; k = 0
        while z > -44:
            w = (5.2, 4.4, 6, 4.8, 5.6, 4.2)[(k + (side > 0) * 2) % 6]; z -= w / 2; out = []
            with at(side * (6.2 + (k % 3) * .25), 0, z, -side * math.pi / 2): house(w, 6, (2, 3, 1, 2, 2, 3)[(k + (side > 0)) % 6], (pink, chb, mint, cream, blue, ochre, white)[(k * 3 + (side > 0) * 2) % 7], ('shed', 'flat', 'gable')[(k + (side > 0)) % 3], ('store', None, 'shutter', None)[(k + (side > 0) * 3) % 4], k + 40 * (side > 0), people=out)
            for p, T in out: who(p.x, p.y, p.z, -side * math.pi / 2)
            z -= w / 2 + .15; k += 1
    row(-1); row(1); tower(-5, -50, 9, 17, concrete, seed=1); tower(5, -56, 11, 26, white, seed=2); tower(14, -60, 10, 20, concrete, seed=3); tower(-16, -58, 10, 24, cream, seed=4); house(6, 5, 2, mint, 'gable', seed=77) if 0 else None
    Pl = [(-4.5, 5), (-4.5, -6), (-4.5, -18), (-4.5, -31)]; Pr = [(4.6, 0), (4.6, -12), (4.6, -25)]; [post(x, z, side=1) for x, z in Pl]; [post(x, z, side=-1) for x, z in Pr]; wires([(-4.5, 14)] + Pl + [(-4.5, -46)]); wires([(4.6, 12)] + Pr + [(4.6, -42)]); [wire((-4.5, 7.2 - k * .2, a), (4.6, 7 - k * .1, b), .9, .012) for k, (a, b) in enumerate(((-6, 0), (-6, -12), (-18, -12), (-18, -25)))]
    [[(wire((-5.6, 5.3, z), (5.6, 5.5, z - .6), .6, .008, 16)), [quad(.3, .34, R.choice(cloths), -5.4 + i * .42, 5.16 - .6 * (1 - (2 * (i / 26) - 1) ** 2) + .0, z - i / 26 * .6 + .02) for i in range(27)]] for z in (-9, -21)]
    for s in (-1, 1): box(.08, 2.9, .08, wood, -1.95 + s * 1.05, 1.1, -2.12 - s * .23, rz=.05)
    sign('flood', 2.6, 1.57, -1.95, 2.2, -1.95, .22, 0, .05); sign('tarp1', 2.9, 1.9, 5.35, 3.9, -4.4, -math.pi / 2); sign('vulca', 1.8, .7, -5.3, 2.5, -8.6, math.pi / 2); sign('tubig', 1.5, .8, 5.3, 2.7, -14.5, -math.pi / 2); sign('bawal', 1.2, .45, -5.55, 1.7, 2.2, math.pi / 2, back=False)
    car('car_jeepney_a', 2.7, -.5, -7.5, math.pi / 2 - .18, .05); car('car_sedan', -2.3, .18, -12, math.pi / 2 + .5, -.09); car('car_van', 1.6, -.35, -19, math.pi / 2 + .1)
    palm(-4.9, -13, 8); palm(5.2, -33, 9); tree(-9, -46, 9, 4); tree(8, -47, 8, 4)
    # what floats, each piece apart: the game lets them bob
    def floats(n, x, z, f):
        with into('float_' + n), at(x, WATER, z): f()
    floats('drum', -1.5, -3.2, lambda: (cyl(.29, .85, tank, 0, .1, 0, rz=1.5, ry=.5, n=32), [cyl(.3, .035, tank, math.cos(.5) * e, .1 - e * .07, -math.sin(.5) * e, rz=1.5, ry=.5, n=32) for e in (-.4, -.14, .14, .4)])); floats('basin', 1.35, -1.6, lambda: (cyl(.3, .18, red, 0, .07, 0, .38, 32, cap=False), cyl(.3, .01, red, 0, 0, 0, n=20), cyl(.12, .2, ivory, .05, .12, .03), box(.25, .1, .18, cloths[3], -.1, .08, -.06, .4)))
    floats('crate', -2.6, 1.3, lambda: ([box(.5, .05, .02, wood, 0, .0 + k * .09, s * .17) for k in range(3) for s in (-1, 1)], [box(.02, .23, .34, wood, s * .25, .09, 0) for s in (-1, 1)], box(.5, .02, .34, wood, 0, -.02, 0))); floats('tire', 2.3, -3.4, lambda: ring(.3, .11, black, 0, .03, 0)); floats('slipper', .75, .55, lambda: (box(.1, .025, .26, cloths[2], 0, .02, 0, .7), box(.1, .012, .25, ivory, 0, .038, 0, .7))); floats('bottle', -.62, .75, lambda: (cyl(.035, .2, cool if 0 else steel, 0, .02, 0, rz=1.5, ry=.8, n=10), cyl(.014, .05, red, .1, .02, -.1, rz=1.5, ry=.8, n=8))); floats('board', 1.9, 2.2, lambda: (box(1.3, .05, .24, wood, 0, .01, 0, .5), box(.9, .05, .2, wood, .1, .05, .1, -.3))); floats('case', -3, -4.5, lambda: box(.7, .4, .5, cloths[3], 0, .12, 0, .3, .1)); floats('chair', 3.4, 1.0, lambda: (box(.45, .05, .45, ivory, 0, .1, 0, .2, .5), box(.45, .5, .04, ivory, 0, .25, -.3, .2, .9), [box(.04, .4, .04, ivory, a * .2, .3, b * .2 + .1, .2, .5) for a in (-1, 1) for b in (-1, 1)]))
    who(1.7, .0, -4.6, .3); who(-1.5, .0, -8.5, 2.6); who(.4, 0, -14, 0); who(2.4, 1.62, -7.5, -.5)
if NAME == 'zoo':
    SKY, SKYK, TURN = 'qwantani_moonrise_puresky', .1, 0; CAMS = [((1.9, 1.5, 2.5), (0, 1.05, .8), 42), ((1.5, 1.4, 2.3), (0, 1.1, .8), 42), ((.15, 1.32, 2.5), (0, 1.2, .9), 36), ((-1.3, 1.95, -1.7), (.1, 1, 3), 46), ((-1.1, 1.85, -1.3), (.05, 1, 3), 42)]; rock = material('rock', (.3, .28, .25), 'rock_wall_08', 2.2, streak=.5, bump=.9); straw = material('straw', (.5, .36, .13), streak=0); ground(11, 9, slab, 0, 0, .2, 1.5); R.seed(3)
    for X in (-5.2, 5.2): box(.5, 4.6, 9, rock, X, 2.3, 0)
    sign('mural', 10.4, 3.6, 0, 2.6, -3.3, back=False); box(10.4, .9, .5, rock, 0, .45, -3.15); [ball(rnd(.5, .95), rock, x, 0, -2.9 + rnd(0, .3), rnd(.6, .9), 9, 6) for x in (-4.3, -3.1, -1.6, 2.2, 3.4, 4.4)]; box(10.6, .5, .9, rock, 0, 4.5, -3.1)
    [cyl(.035, 4.2, metal, -5 + i * .42, 2.1, -2.35, n=8) for i in range(25)]; [box(10.4, .07, .07, metal, 0, y, -2.35) for y in (.3, 2.2, 3.9)]
    for i in range(25): x = -5 + i * .42; (cyl(.03, 4.2, metal, x, 2.1, 4.3, n=8))
    [box(10.4, .07, .07, metal, 0, y, 4.3) for y in (.25, 2.9)]; cyl(.25, 3.4, bark, -2.6, 2.9, -1.5, .2, 10, rz=1.35, ry=.3); cyl(.3, 3, bark, -3.6, 1.5, -1.6, .22, 10); tube([(-2.2, 2.9, -1.4), (-2.2, 1.15, -1.4)], .025, wood, 6); ring(.34, .12, black, -2.2, .8, -1.4, math.pi / 2, ry=.5); cyl(.34, 2.6, bark, 3.0, .32, -1.2, .3, 12, rz=1.55, ry=.4)
    with into('thin'):
        for _ in range(900): a, r = rnd(0, 6.3), abs(R.gauss(0, 1.2)); x, z = -2.9 + math.cos(a) * r * 1.2, .3 + math.sin(a) * r; box(.012, .01, rnd(.15, .4), straw, x, .012 + rnd(0, .1) * max(0, 1 - r), z, rnd(0, 3.1), rnd(-.3, .3))
    [ball(.1, yellow, x, .05, z, .35, 7, 4) for x, z in ((.9, 1.3), (1.25, .5), (-1.1, 1.5), (.5, 1.75))]; cyl(.42, .22, steel, 2.1, .11, .6, .48, 20); cyl(.4, .02, dark, 2.1, .19, .6, n=20); sign('zoo', 1.5, .93, -4.9, 1.9, .9, math.pi / 2)
    # the old television on its crate, facing him; the screen is a live picture in the game
    box(.95, .5, .6, wood, 0, .25, 3.25); [box(.97, .04, .62, paintwood, 0, y, 3.25) for y in (.06, .26, .46)]; box(1.2, .9, .6, dark, 0, .97, 3.3); box(1.26, .96, .05, wood, 0, .97, 3.0); box(.98, .74, .03, black, -.08, .99, 2.97); [cyl(.035, .03, steel, .5, 1.25 - k * .12, 2.96, rx=math.pi / 2, n=12) for k in range(3)]; [box(.1, .012, .02, black, .5, .85 - k * .03, 2.965) for k in range(5)]; tube([(0, 1.45, 3.3), (-.45, 2.15, 3.35)], .008, steel); tube([(0, 1.45, 3.3), (.4, 2.1, 3.35)], .008, steel); tv = material('tv', (.45, .62, 1), streak=0, dirt=0, emit=9); quad(.9, .66, tv, -.08, .99, 2.945, math.pi)
    # the path behind the bars
    ground(26, 14, slab, -.02, 0, 11.5); [tree(x, z, 6.5, 2.4) for x, z in ((-6, 12), (5.5, 13), (0, 17), (-10, 16), (10, 16))]; [(cyl(.05, 3.2, black, x, 1.6, 8.5, n=8), ball(.2, warm, x, 3.3, 8.5)) for x in (-3.5, 3.2)]; box(2, .08, .5, wood, 1.2, .5, 9.5); box(2, .5, .06, wood, 1.2, .85, 9.75); [box(.08, .5, .45, black, 1.2 + s * .8, .25, 9.5) for s in (-1, 1)]; box(3, .3, .3, steel, 2.6, 4.25, -.4); quad(2.6, .2, material('lamp', (1, .72, .42), streak=0, dirt=0, emit=26), 2.6, 4.09, -.4, rx=math.pi / 2)
if NAME == 'street':
    SKY, SKYK, TURN = 'belfast_sunset_puresky', .17, 2.45; SUN = (1.0, .46, .2), 1.5, (-5, 7, 6.5); CAMS = [((2.4, 1.9, 7), (.1, 1.2, 0), 46), ((1.6, 1.7, 6.2), (.1, 1.2, 0), 46), ((1.6, 1.6, 4.9), (.2, 1.3, 1.9), 40), ((5, 1.0, 7.6), (.4, 2.2, 0), 50), ((4.4, 1.1, 8.6), (.4, 2.6, 0), 50)]; WATER = 0
    road = material('road', (.13, .13, .135), 'asphalt_02', 2.5, streak=0, spot=.5); ground(56, 16, road, 0, 0, 2.6); ground(56, 4, slab, .16, 0, -7.2); box(56, .17, .2, concrete, 0, .085, -5.2); [box(1.3, .012, .13, ivory, -24 + i * 2.6, .004, 3.2) for i in range(20)]; [box(1.28, .172, .202, yellow if i % 2 else black, -24 + i * 1.3, .086, -5.19) for i in range(38)]
    x = -27; k = 0
    while x < 27:
        w = (5.4, 4.6, 6.2, 5, 5.8)[k % 5]; x += w / 2
        with at(x, .16, -8.7): house(w, 6, (2, 3, 2, 4, 3)[k % 5], (ochre, white, mint, chb, pink, cream, blue)[k % 7], ('flat', 'shed', 'flat', 'flat', 'gable')[k % 5], ('store', 'shutter', 'store', None, 'shutter')[(k + 1) % 5], k + 3, people=(out := []))
        for p, T in out: who(p.x, p.y, p.z, 0)
        with at(x, .16, -8.5): sign(('pawn', 'bakery', 'lugaw', 'pawn', 'bakery', 'vulca')[k % 6], min(w - .8, 3.6), .95, 0, 3.15, .25, rx=.06, emit=.9) if (k + 1) % 5 not in (0, 2) else 0
        x += w / 2 + .1; k += 1
    for i in range(14): tower(-44 + i * 7, -24 - (i * 5 % 3) * 5, 6 + i % 3, 14 + (i * 11 % 17), (concrete, white, cream)[i % 3], seed=i)
    P = [(-20, -5.6), (-9.5, -5.6), (4.6, -5.6), (16, -5.6)]; [post(x, z, side=1) for x, z in P]; [wires([(a[0], a[1]), (b[0], b[1])]) for a, b in zip(P, P[1:])]; car('car_jeepney_a', .2, 0, -.9, math.pi); car('car_taxi_white', -8.6, 0, -.6, math.pi); car('car_sedan', 8.6, 0, -1.1, math.pi); car('car_van', -15, 0, -.8, math.pi); car('car_taxi_yellow', 14.5, 0, -.7, math.pi)
    # cart of the fishball vendor, stools, crates, sacks, tarpaulins
    with at(-4.3, .16, -6.3): box(1.3, .8, .7, red, 0, .75, 0); box(1.4, .04, .8, steel, 0, 1.17, 0); [thin(.04, 1.1, .04, steel, a * .62, 1.7, b * .3) for a in (-1, 1) for b in (-1, 1)]; box(1.7, .04, 1.1, cloths[3], 0, 2.28, 0, rx=.1); [cyl(.26, .05, black, s * .45, .26, .36, rx=math.pi / 2) for s in (-1, 1)]; [cyl(.05, .22, c, -.4 + i * .2, 1.3, .1, n=10) for i, c in enumerate((red, yellow, ivory, warm))]
    [cyl(.17, .45, (red, tank)[i % 2], x, .38, -5.9, .13, 12) for i, x in enumerate((-2.9, -5.6, 2.6, 3.2))]; [box(.5, .32, .35, wood, 6.3 + (i % 2) * .55, .32 + (i // 2) * .33, -6.6, rnd(-.1, .1)) for i in range(5)]; [ball(.3, ivory, 8 + i * .5, .35, -6.5, .7, 10, 6) for i in range(3)]; sign('tarp2', 1.3, 1.85, -9.5, 4.1, -5.35); sign('tarp1', 2.9, 1.9, 10.4, 5.2, -5.5); [cyl(.16, .6, red, x, .3, 1.0, .03, 12) for x in (-11.6, 11.4)]
    for z in (-6, -6.4): wire((-9.5, 5.2, -5.6), (4.6, 5.3, -5.6), .9, .008, 24); [quad(.28, .32, R.choice(cloths), -9.3 + i * .44, 5.08 - .9 * (1 - (2 * i / 32 - 1) ** 2), -5.58) for i in range(33)]; break
if NAME == 'morning':
    SKY, SKYK, TURN = 'kloofendal_48d_partly_cloudy_puresky', .62, 3.6; SUN = (1, .74, .46), 4.2, (-5, 9, 7); CAMS = [((0, 3.4, 14), (0, 3.6, -6), 48), ((0, 2.0, 6.4), (0, 1.9, -2), 48), ((.9, 1.5, 2.6), (0, 1.5, -.2), 38), ((.6, 1.55, 2.1), (0, 1.55, -.2), 38)]
    stone = material('stone', (.6, .53, .41), 'concrete_wall_008', 3, streak=.4, bricks=(1.2, .6, 'wall')); smooth_ = material('smooth', (.66, .59, .46), 'painted_plaster_wall', 3, streak=.35); pave = material('pave', (.47, .42, .35), 'concrete_floor_worn_001', 2.5, streak=0, spot=.25, bricks=(.8, .8, 'floor', 0.)); pave2 = material('pave2', (.25, .2, .16), 'concrete_floor_worn_001', 2.5, streak=0, bricks=(.8, .4, 'floor')); win = material('win', (.06, .09, .11), streak=.1, emit=.5); grass = material('grass', (.1, .16, .04), streak=0, spot=.5)
    ground(44, 27, pave, 0, 0, 4.5); [ground(1.6, 27, pave2, .006, s * 5.2, 4.5, 1.6) for s in (-1, 1)]; ground(44, 1.2, pave2, .007, 0, -6.4, 1.2)
    N = 9
    for i in range(N): box(25 - i * .5, .17, 7 - i * .5, stone, 0, .085 + i * .17, -11.6 - i * .25)
    Y = N * .17; box(62, Y, 12, stone, 0, Y / 2, -21); H = 7.2; Z = -15.6
    for i in range(10):
        x = (i - 4.5) * 2.3; box(1.15, .22, 1.15, smooth_, x, Y + .11, Z); cyl(.5, .2, smooth_, x, Y + .32, Z, .46, 24); cyl(.43, H - .9, smooth_, x, Y + H / 2 - .02, Z, .36, 28); cyl(.38, .28, smooth_, x, Y + H - .34, Z, .56, 24); box(1.2, .2, 1.2, smooth_, x, Y + H - .1, Z)
        [thin(.03, H - 1.1, .03, stone, x + math.sin(a) * .4, Y + H / 2, Z + math.cos(a) * .4) for a in (-1.2, -.8, -.4, 0, .4, .8, 1.2)]
    T = Y + H; box(23.6, .7, 2.2, smooth_, 0, T + .35, Z); sign('kongreso', 13, 1.02, 0, T + 1.28, Z + 1.13, back=False, emit=.0); box(23.9, 1.15, 2.1, smooth_, 0, T + 1.27, Z); box(24.6, .28, 2.8, smooth_, 0, T + 1.98, Z); [box(.22, .2, .3, smooth_, -11.8 + i * .5, T + 1.75, Z + 1.2) for i in range(48)]; h = 3.1
    put_in([(-12, T + 2.1, Z + .9), (12, T + 2.1, Z + .9), (0, T + 2.1 + h, Z + .9)], [(0, 1, 2)], smooth_); [box(12.7, .35, 2.6, smooth_, s * 6.05, T + 2.2 + h / 2, Z, rz=-s * math.atan2(h, 12)) for s in (-1, 1)]; ring(.95, .1, gold, 0, T + 3.35, Z + 1, math.pi / 2); cyl(.9, .1, leaf, 0, T + 3.35, Z + .95, rx=math.pi / 2, n=32); cyl(.3, .14, gold, 0, T + 3.35, Z + .97, rx=math.pi / 2, n=20); [box(.07, .34, .1, gold, math.sin(a) * .58, T + 3.35 + math.cos(a) * .58, Z + 1.0, rz=-a) for a in [i * math.pi / 6 for i in range(12)]]
    wall(23, H, stone, [((i - 4) * 2.3, 2.1 if i == 4 or i in (3, 5) else 3.4, 1.35, 4.2 if i in (3, 4, 5) else 2.6) for i in range(9)], -18.2 + 0) if 0 else None
    with at(0, Y, -18.4):
        H9 = [((i - 4) * 2.3, 2.1 if i in (3, 4, 5) else 3.6, 1.35, 4.2 if i in (3, 4, 5) else 2.8) for i in range(9)]; wall(24, H, stone, H9)
        for i, (x, y, w, q) in enumerate(H9): door = i in (3, 4, 5); quad(w, q, win, x, y, -.16) if not door else box(w, q, .1, redwood := bark, x, y, -.14); [box(.1, q + .2, .16, smooth_, x + s * w / 2, y, .02) for s in (-1, 1)]; box(w + .4, .2, .3, smooth_, x, y + q / 2 + .1, .06); [box(.05, q, .05, gold if door else dark, x, y, -.08), *[box(w, .05, .05, dark, x, y - q / 2 + q * k / 4, -.08) for k in (1, 2, 3)]]
    for s in (-1, 1):                                                                         # wings with two rows of windows, cornice and hanging banners
        with at(s * 21.2, Y, -17.2):
            H9 = [((i - 3) * 2.5, y, 1.25, 2.1) for i in range(7) for y in (1.9, 5.3)]; wall(18.6, 7.6, stone, H9, t=.4)
            for x, y, w, q in H9: quad(w, q, win, x, y, -.34); box(w + .36, .16, .3, smooth_, x, y + q / 2 + .12, .06); box(w + .3, .12, .3, smooth_, x, y - q / 2 - .06, .06); box(.05, q, .05, dark, x, y, -.28); [box(w, .05, .05, dark, x, y + k * .55, -.28) for k in (-1, 0, 1)]
            box(19.2, .5, .9, smooth_, 0, 7.85, .1); [box(.3, .25, .3, smooth_, -9.2 + i * .62, 7.5, .3) for i in range(30)]; [box(.5, 7.6, .25, smooth_, -8.75 + i * 2.5, 3.8, .08) for i in range(8)]; box(18.6, 7.6, 7, stone, 0, 3.8, -4); box(18.8, .9, .3, smooth_, 0, 8.5, -.3)
    [sign('adjourned', 1.25, 3.4, s * 12.35, Y + 4.4, -15.9) for s in (-1, 1)]; cyl(4.6, 1.8, smooth_, 0, T + 4.1, -22.5, n=36); [box(.25, 1.5, .25, smooth_, math.sin(a) * 4.65, T + 4.2, -22.5 + math.cos(a) * 4.65, a) for a in [i * math.pi / 12 for i in range(-9, 10)]]; ball(4.5, greenroof, 0, T + 5, -22.5, 1, 40, 12, bottom=0.); cyl(.7, 1.3, smooth_, 0, T + 9.9, -22.5, n=16); ball(.72, gold, 0, T + 10.5, -22.5, 1, 16, 6, bottom=0.); cyl(.05, 1.4, gold, 0, T + 11.7, -22.5, n=6)
    for s in (-1, 1):
        box(7.6, .5, 3.4, stone, s * 11.4, .25, -5.2); hedge(7.2, .55, 3, s * 11.4, .5, -5.2); palm(s * 9.2, -5.4, 7.6, .5); palm(s * 13.4, -5.0, 8.8, .5); cyl(.07, 10, steel, s * 6.9, 5, -8.1, .045, 10); ball(.12, gold, s * 6.9, 10.1, -8.1); tree(s * 20, -8, 7, 3); tree(s * 24, -2, 7.5, 3.2); ground(10, 14, grass, .05, s * 20, 0)
        for z in (1, 7): cyl(.09, 3.6, black, s * 6.9, 1.8, z, .05, 10); ball(.24, ivory, s * 6.9, 3.8, z); cyl(.2, .3, black, s * 6.9, .15, z, .12, 12)
        box(2, .1, .55, stone, s * 7.9, .48, 3.9); [box(.2, .45, .5, stone, s * 7.9 + e * .7, .22, 3.9) for e in (-1, 1)]
    for i in range(12): tower(-66 + i * 12, -52 - i * 7 % 3 * 8, 8 + i % 3, 15 + (i * 13 % 19), (white, concrete, cream)[i % 3], seed=i)
    R.seed(9)
    with into('thin'):
        for _ in range(420): box(.05, .004, .09, R.choice(cloths + [yellow, ivory]), rnd(-7, 7), .012, rnd(-6, 9), rnd(0, 3))
if NAME == 'mrt':
    SKY, SKYK, TURN = 'qwantani_dusk_2_puresky', .16, 1.2; CAMS = [((-4, 2.3, 6.2), (.4, 1.2, 0), 46), ((-2.6, 2.1, 5.4), (.4, 1.3, 0), 46), ((1.6, 1.7, 2.3), (.3, 1.7, .4), 40), ((1.2, 1.7, 1.75), (.35, 1.75, .4), 38)]; WATER = 0
    tile = material('tile', (.5, .5, .48), 'concrete_floor_worn_001', 2.5, streak=0, spot=.3, bricks=(.6, .6, 'floor', 0.)); body = material('body', (.72, .74, .76), streak=.25, dirt=0); stripe = material('stripe', (.04, .14, .42), streak=.2); inside = material('inside', (.8, .95, 1), streak=0, dirt=0, emit=.62); gravel = material('gravel', (.2, .18, .16), 'asphalt_02', 2, streak=0, spot=.6); tube_ = material('tube', (.92, .97, 1), streak=0, dirt=0, emit=9)
    ground(64, 10, tile, 0, 8, 3.6, 1.6); [box(.58, .012, .42, yellow, -23.7 + i * .6, .006, -.95) for i in range(104)];
    with into('thin'): [cyl(.022, .012, yellow, -7.9 + i * .1, .016, -.95 + k * .1, n=6, cap=True) for i in range(200) for k in (-1, 0, 1)]
    sign('line', 2.6, .38, 2.4, .012, -.45, rx=-math.pi / 2, back=False); sign('line', 2.6, .38, -4.4, .012, -.45, rx=-math.pi / 2, back=False); box(64, 1.1, .3, concrete, 8, -.56, -1.45); ground(64, 14, gravel, -1.1, 8, -8.2, 2.); [box(64, .14, .08, steel, 8, -1.0, z) for z in (-2.6, -3.9, -7.1, -8.4)]; [box(.24, .1, 2.2, wood, -22 + i * .8, -1.08, z) for i in range(76) for z in (-3.25, -7.75)]
    for c in range(3):                                                                       # three cars of the train, full as always
        with at(-9 + c * 15.3, 0, -1.72):
            L = 15; D9 = [-5.2, 0, 5.2]; holes = [(x, 1.25, 1.35, 2.05) for x in D9] + [(x, 1.62, 1.5, .95) for x in (-3.35, -1.85 + .0, 1.85, 3.35)] + [(x, 1.62, .9, .95) for x in (-6.75, 6.75)]; holes = [(x, y, w if abs(x) not in (1.85, 3.35) else 1.3, h) for x, y, w, h in holes]
            with at(0, .05, 0): wall(L, 2.75, body, holes, t=.12)
            box(L + .01, .3, .02, stripe, 0, .75, .012) if 0 else [box(b - a, .3, .02, stripe, (a + b) / 2, .8, .012) for a, b in ((-7.5, -5.9), (-4.5, -.7), (.7, 4.5), (5.9, 7.5))]; [box(b - a, .1, .02, yellow, (a + b) / 2, .58, .012) for a, b in ((-7.5, -5.9), (-4.5, -.7), (.7, 4.5), (5.9, 7.5))]
            box(L, .5, 2.5, body, 0, 2.95, -1.25); box(L - .3, .3, 2.0, steel, 0, 3.3, -1.25); box(L, .06, 2.6, slab, 0, .08, -1.3); quad(L - .1, 2.6, inside, 0, 1.4, -2.3); quad(L, 2.4, inside, 0, 2.66, -1.2, rx=math.pi / 2); box(L, .5, 2.4, dark, 0, -.3, -1.3); [box(.1, 2.9, 2.4, body, s * (L / 2 - .05), 1.55, -1.25) for s in (-1, 1)]; box(.34, 2.3, 1.5, dark, L / 2 + .15, 1.3, -1.25); [box(1.5, .42, .5, stripe, x, .32, -2.05) for x in (-3.9, -1.9, 1.9, 3.9)]
            for x in D9:
                for s in (-1, 1): box(.07, 2.05, .07, steel, x + s * .68, 1.3, .0); box(.63, .8, .04, body, x + s * .33, .72, -.07); box(.63, .12, .04, body, x + s * .33, 2.2, -.07); box(.08, 2, .04, body, x + s * .6, 1.3, -.07); box(.05, 2, .05, black, x + s * .02, 1.25, -.06)
            [box(.06, 1, .06, dark, x + e * .65, 1.67, -.02) for x in (-3.35, -1.85, 1.85, 3.35) for e in (-1, 1)]; tube([(-L / 2, 2.25, -.8), (L / 2, 2.25, -.8)], .02, steel, 6); [tube([(x, 2.25, -.8), (x, .1, -.8)], .018, yellow, 6) for x in (-6, -2.6, 2.6, 6)]
            [who(-9 + c * 15.3 + x + rnd(-.1, .1), .1, -2.35 - (k % 2) * .5, rnd(-.6, .6)) for k, x in enumerate((-6.9, -6.3, -5.5, -4.9, -3.8, -3.2, -2.4, -1.6, -.4, .3, 1.3, 2, 2.9, 3.6, 4.8, 5.4, 6.4, 7))]
    # roof: trusses, sheets, lamps, signs, fans, clock
    for i in range(10):
        x = -19 + i * 5.2; [cyl(.14, 4.9, stripe if 0 else body, x, 2.45, z, n=14) for z in (7.6,)]; box(.3, .25, 12.5, steel, x, 4.95, 2.6); [thin(.06, .95, .06, steel, x, 4.5, -3 + k * 1.3, rx=(-1) ** k * .9) for k in range(9)]; box(.16, .1, 12.5, steel, x, 4.15, 2.6)
    box(64, .06, 13, greenroof, 8, 5.3, 2.4, rx=-.03); [box(64, .1, .1, steel, 8, 5.15, -3 + k * 2) for k in range(6)]; [(box(2.5, .1, .24, body, -17 + i * 3.6, 4.06, z), quad(2.4, .15, tube_, -17 + i * 3.6, 4.0, z, rx=math.pi / 2)) for i in range(14) for z in (.9, 4.6)]
    sign('mrt', 4.2, .68, .9, 3.35, -.75, emit=.9); [thin(.03, .75, .03, steel, .9 + s * 1.7, 3.9, -.78) for s in (-1, 1)]; sign('mrt', 4.2, .68, 13, 3.35, -.75, emit=.9); cyl(.36, .12, body, -3.3, 3.5, -.4, rx=math.pi / 2, n=28); cyl(.32, .01, ivory, -3.3, 3.5, -.33, rx=math.pi / 2, n=28); box(.03, .25, .01, black, -3.3, 3.42, -.32, rz=2.7); box(.04, .18, .01, black, -3.24, 3.45, -.32, rz=-2.0)
    for x in (9.5, 15, 22): box(2.2, .07, .5, steel, x, .48, 4.2); [box(.07, .45, .45, black, x + s * .9, .23, 4.2) for s in (-1, 1)]
    # other side: platform, posters, city before sunrise
    box(64, 1.1, 5, concrete, 8, -.55, -12); box(64, 3, .2, body, 8, 1.5, -13.6); [sign(('ad1', 'ad2', 'fare')[i % 3], (2.6, 2.6, 1.1)[i % 3], 1.5, -19 + i * 4.3, 1.7, -13.45, emit=.3) for i in range(13)]; box(64, .1, 5, greenroof, 8, 4.4, -12); [cyl(.12, 4.4, body, -20 + i * 6, 2.2, -10.6, n=12) for i in range(10)]; [quad(2.2, .14, tube_, -18 + i * 5, 4.3, -11.6, rx=math.pi / 2) for i in range(11)]
    for i in range(13): tower(-40 + i * 9, -30 - i * 5 % 4 * 5, 7 + i % 3, 12 + (i * 11 % 20), (concrete, white, cream)[i % 3], y=-6, seed=i)
# ---- to Blender meshes
def make(name, b):
    me = D.meshes.new(name); me.from_pydata([tuple(AX @ Vector(v)) for v in b.v], [], b.f); [me.materials.append(m) for m in MATS]; me.polygons.foreach_set('material_index', b.m); u = me.uv_layers.new(name='src'); uv = np.zeros((len(me.loops), 2), np.float32)
    for p, q in zip(me.polygons, b.uv):
        if q: uv[p.loop_start:p.loop_start + len(q)] = q
    u.data.foreach_set('uv', uv.ravel()); a = me.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', b.part); o = D.objects.new(name, me); sc.collection.objects.link(o); return o
OB = {n: make(n, b) for n, b in BAGS.items()}
# sky and sun
w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = [n for n in t.nodes if n.type == 'BACKGROUND'][0]; e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = D.images.load(f'{PH}{SKY}.hdr'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = TURN; tc = t.nodes.new('ShaderNodeTexCoord'); cl = t.nodes.new('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs[0].default_value = 1; cl.inputs[7].default_value = (9, 9, 9, 1); t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], cl.inputs[6]); t.links.new(cl.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = SKYK
if SUN: l = D.objects.new('sun', D.lights.new('sun', 'SUN')); l.data.color, l.data.energy = SUN[0], SUN[1]; l.data.angle = .03; l.rotation_euler = (AX.to_3x3() @ Vector(SUN[2])).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(l)
if NAME == 'flood': me = D.meshes.new('pond'); me.from_pydata([(-40, -30, WATER), (40, -30, WATER), (40, 60, WATER), (-40, 60, WATER)], [], [(0, 1, 2, 3)]); me.materials.append(MATS[material('mud', (.17, .12, .07), streak=0, dirt=0)]); pond = D.objects.new('pond', me); sc.collection.objects.link(pond)
ball_cams = []
for p, l, f in CAMS:
    c = D.objects.new('cam', D.cameras.new('cam')); sc.collection.objects.link(c); c.location = AX @ Vector(p); c.rotation_euler = (AX.to_3x3() @ (Vector(p) - Vector(l))).to_track_quat('Z', 'Y').to_euler(); c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(f); ball_cams.append(c)
print('BUILT', NAME, {n: len(o.data.polygons) for n, o in OB.items()}, 'cars', len(CARS), 'people', len(PEOPLE), flush=True)
if LOOK:
    sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1100, 540; sc.view_settings.exposure = .5
    for i, c in enumerate(ball_cams):
        if i in {'flood': (0, 3), 'zoo': (0, 3), 'street': (0, 3), 'morning': (0, 2), 'mrt': (0, 3)}[NAME]: sc.camera = c; sc.render.filepath = f'{OUT}/sets/look_{NAME}_{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
# ---- only what a film camera can see (or its mirror image in the water) gets a place in the picture; the rest stays for the light
def seen(o):
    me = o.data; n = len(me.polygons); N = np.empty(n * 3, np.float32); C = np.empty(n * 3, np.float32); A = np.empty(n, np.float32); me.polygons.foreach_get('normal', N); me.polygons.foreach_get('center', C); me.polygons.foreach_get('area', A); N, C = N.reshape(-1, 3), C.reshape(-1, 3); ok = np.zeros(n, bool); near = np.full(n, 1e9); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); st = np.empty(n, np.int32); me.polygons.foreach_get('loop_start', st); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); both = o.name == 'thin'; L = [(Vector(p), Vector(l), f) for p, l, f in CAMS]
    if WATER is not None: L += [(Vector((p.x, 2 * WATER - p.y, p.z)), Vector((l.x, 2 * WATER - l.y, l.z)), f) for p, l, f in L]
    for p, l, f in L:
        p = np.array(AX @ p); d = np.array(AX @ l) - p; d /= np.linalg.norm(d); half = math.atan(math.tan(math.radians(f / 2)) * 2.5) + .12; to = C - p; r = np.linalg.norm(to, axis=1); hit = (to @ d) / r > math.cos(half)
        for k in range(3): q = V[li[st + k]] - p; hit |= (q @ d) / np.maximum(np.linalg.norm(q, axis=1), 1e-4) > math.cos(half)
        hit |= A > 12; hit &= ((-to * N).sum(1) > -1e-4) | both; ok |= hit; near = np.where(hit, np.minimum(near, r), near)
    return ok, near
def cut(o, keep, name):
    """the seen faces as their own mesh, the others stay behind as shade givers"""
    import bmesh
    for k, flag in ((name, keep), (o.name + '_rest', ~keep)):
        if not flag.any(): continue
        me = o.data.copy(); b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.flatnonzero(~flag)], context='FACES'); b.to_mesh(me); b.free(); q = D.objects.new(k, me); sc.collection.objects.link(q); res = q if k == name else None if name not in D.objects else D.objects[name]
    D.objects.remove(o); return D.objects.get(name)
for c in CARS:
    a = c.data.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', [900000 + CARS.index(c)] * len(c.data.polygons)); c.data.uv_layers[0].name = 'src'
    while len(c.data.uv_layers) > 1: c.data.uv_layers.remove(c.data.uv_layers[1])
    for m in c.data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and not n.inputs[0].is_linked: u = m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map = 'src'; m.node_tree.links.new(u.outputs[0], n.inputs[0])
            if n.type == 'UVMAP': n.uv_map = 'src'
if CARS: only(OB['main'], *CARS); bpy.context.view_layer.objects.active = OB['main']; bpy.ops.object.join()
PIC = []
for n, o in list(OB.items()):
    ok, near = seen(o); a = o.data.attributes.new('near', 'FLOAT', 'FACE'); a.data.foreach_set('value', near.astype(np.float32)); k = cut(o, ok, 'x_' + n); print('SEEN', n, int(ok.sum()), 'of', len(ok), flush=True); OB[n] = k
    if n != 'thin' and k: PIC.append(k)
# one unwrap for all: islands of near parts get more picture
for o in PIC: u = o.data.uv_layers.new(name='bake'); o.data.uv_layers.active = u
only(*PIC); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0., scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
for o in PIC:
    me = o.data; n = len(me.polygons); part = np.empty(n, np.int32); near = np.empty(n, np.float32); me.attributes['part'].data.foreach_get('value', part); me.attributes['near'].data.foreach_get('value', near); _, inv = np.unique(part, return_inverse=True); best = np.full(inv.max() + 1, 1e9); np.minimum.at(best, inv, near); f = np.clip(5 / np.maximum(best, .5), .09, 2.2)[inv]; L = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', L); f = np.repeat(f, L); u = me.uv_layers['bake']; a = np.empty(len(me.loops) * 2, np.float32); u.data.foreach_get('uv', a)
    # true size first: smart project gives every object its own scale
    a = a.reshape(-1, 2); st = np.r_[0, np.cumsum(L)[:-1]]; ar = np.empty(n, np.float32); me.polygons.foreach_get('area', ar); x, y = a[:, 0], a[:, 1]; nx = np.arange(len(a)) + 1; nx[st + L - 1] = st; ua = abs(np.add.reduceat(x * y[nx] - x[nx] * y, st)) / 2; s = math.sqrt(float(ar.sum()) / max(1e-12, float(ua.sum()))); a = a * s * f[:, None] * .01; u.data.foreach_set('uv', a.astype(np.float32).ravel())
only(*PIC); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0007, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print('PACKED', flush=True)
# ---- bake: all light that does not depend on the eye
b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = b.use_pass_diffuse = b.use_pass_emit = True; b.use_pass_glossy = b.use_pass_transmission = False; b.margin = 4; b.use_clear = False; sc.cycles.samples = {'zoo': 512, 'mrt': 384, 'street': 256}.get(NAME, 192); sc.cycles.sample_clamp_indirect = 4; S = 4096; im = D.images.new('atlas', S, S, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
for o in PIC:
    for m in {s.material for s in o.material_slots if s.material}: t = m.node_tree; n = t.nodes.get('BAKE') or t.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = im; [setattr(x, 'select', False) for x in t.nodes]; n.select = True; t.nodes.active = n
    o.data.uv_layers['src'].active_render = True; o.data.uv_layers.active = o.data.uv_layers['bake']
only(*PIC); bpy.ops.object.bake(type='COMBINED'); np.save(f'{OUT}/sets/{NAME}.npy', px(im)[::-1, :, :3].astype(np.float16)); print('BAKED', flush=True)
T = OB.get('thin')
if T: a = T.data.color_attributes.new('light', 'FLOAT_COLOR', 'CORNER'); T.data.color_attributes.active_color = a; only(T); b.target = 'VERTEX_COLORS'; sc.cycles.samples = 64; bpy.ops.object.bake(type='COMBINED'); print('THIN', len(T.data.polygons), flush=True)
# ---- own small format: places 16 bit, picture place 16 bit, colour 8 bit
head = {'K': K, 'turn': TURN, 'people': PEOPLE, 'mesh': []}; blob = b''
for n, o in OB.items():
    if not o: continue
    me = o.data; me.calc_loop_triangles(); tl = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1]; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); lo, hi = V.min(0), V.max(0); P = np.round((V[li] - lo) / np.maximum(hi - lo, 1e-6) * 65535).astype(np.uint16)
    if n == 'thin': c = np.empty(len(li) * 4, np.float32); me.color_attributes['light'].data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3]; X = np.round(np.clip(c / K, 0, 1) ** (1 / 2.2) * 255).astype(np.uint16); X = np.c_[X[:, 0] | X[:, 1] << 8, X[:, 2]]
    else: c = np.empty(len(li) * 2, np.float32); me.uv_layers['bake'].data.foreach_get('uv', c); X = np.round(np.clip(c.reshape(-1, 2), 0, 1) * 65535).astype(np.uint16)
    full, inv = np.unique(np.c_[P, X], axis=0, return_inverse=True); I = inv.ravel()[tl].astype(np.uint32); head['mesh'].append(dict(name=n, n=len(full), i=len(I), lo=[round(float(x), 4) for x in lo], size=[round(float(x), 4) for x in hi - lo])); blob += I.tobytes() + np.c_[full[:, :3], np.zeros(len(full), np.uint16)].astype(np.uint16).tobytes() + full[:, 3:].astype(np.uint16).tobytes()
j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(f'{OUT}/sets/{NAME}.bin', 'wb').write(struct.pack('<I', len(j)) + j + blob); print('WROTE', NAME, len(blob) // 1024, 'kB', [(m['name'], m['n']) for m in head['mesh']])
