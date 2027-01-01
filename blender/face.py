# The face again from the sculpt's own grid (81 rows x 113 columns, lips between rows 16 and 17, columns 49-63): many lines at lips and eyes, few elsewhere.
# The mouth gets a closed cavity, two rows of teeth and a tongue, and five shapes: jaw, wide (ee), round (oo), fear, blink.
import bpy, math
from mathutils import Vector
ga = lambda x, w: math.exp(-(x / w) ** 2)
ROWS = [0, 3, 6, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 25, 28, 31, 34, 36, 38, 40, 41, 42, 43, 44, 46, 48, 50, 53, 57, 62, 68, 74, 80]
COLS = [0, 6, 12, 18, 23, 27, 30, 33, 36, 39, 41, 43, 45, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 67, 69, 71, 73, 76, 79, 82, 85, 89, 94, 100, 106, 112]
def build(src, name, collection):
    K = {k.name: [v.co.copy() for v in k.data] for k in src.data.shape_keys.key_blocks}; B = [v.copy() for v in K['Basis']]; O0 = K['Basis']; d0 = src.data; uv0 = d0.uv_layers[0].data; tex = {}; slot = {}
    for p in d0.polygons:
        for l in p.loop_indices: tex[d0.loops[l].vertex_index] = tuple(uv0[l].uv)
        slot[min(p.vertices)] = p.material_index
    for i in range(49, 64):                                                                       # the sculpt leaves a slit between the lips: both rows meet in the middle, a little fuller
        a, b = B[16 * 113 + i], B[17 * 113 + i]; m = (a + b) / 2; f = 1 - abs(i - 56) / 7; lo, hi = m.copy(), m.copy(); lo.y -= .0012 * f; hi.y -= .0016 * f; lo.z -= .0001; hi.z += .0001; B[16 * 113 + i], B[17 * 113 + i] = lo, hi
    V, T, kind, F, M = [], [], [], [], []; idx = {}
    for j in ROWS:
        for i in COLS: idx[j, i] = len(V); V.append(B[j * 113 + i]); T.append(tex.get(j * 113 + i, (0, 0))); kind.append(('skin', j, i))
    for a, b in zip(ROWS, ROWS[1:]):
        for i, k in zip(COLS, COLS[1:]):
            if a == 16 and 49 <= i < 63: continue
            F.append((idx[a, i], idx[a, k], idx[b, k], idx[b, i])); M.append(slot.get(a * 113 + i, 0))
    lip = [c for c in COLS if 49 <= c <= 63]; mid = len(lip) // 2; cx = B[16 * 113 + 56].x
    U = [B[17 * 113 + i] for i in lip]; L = [B[16 * 113 + i] for i in lip]
    def row(pts, back, up, squeeze, k): r = len(V); [(V.append(Vector((cx + (p.x - cx) * squeeze, p.y + back, p.z + up))), T.append((0, 0)), kind.append((k, 0, lip[n]))) for n, p in enumerate(pts)]; return r
    u0 = [idx[17, i] for i in lip]; l0 = [idx[16, i] for i in lip]; n = len(lip)
    rows = [u0] + [list(range(r, r + n)) for r in (row(U, .006, .0005, .97, 'up'), row(U, .016, .007, .9, 'up'), row(U, .038, .006, .7, 'up'), row(L, .038, -.004, .7, 'low'), row(L, .016, -.006, .9, 'low'), row(L, .006, -.0005, .97, 'low'))] + [l0]
    for s, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n - 1): F.append((a[i], a[i + 1], b[i + 1], b[i])); M.append(2)
    for side in (0, n - 1): F.append(tuple(r[side] for r in rows)); M.append(2)                       # the corners are closed, nothing leaks out of a shut mouth
    def teeth(pts, top, bot, k):
        q = pts[2:-2]; rs = []
        for back, up in ((.0155, top), (.0145, (top + bot) / 2), (.0155, bot), (.02, bot)):
            r = len(V); rs.append(r)
            for m, p in enumerate(q): c = 1 - abs(m / (len(q) - 1) * 2 - 1) ** 2; base = -.0075 if k == 'low' else .0045; V.append(Vector((cx + (p.x - cx) * .97, p.y + back + .006 * (1 - c), q[len(q) // 2].z + base + (up - base) * (.35 + .65 * c ** .5)))); T.append((0, 0)); kind.append((k, 0, lip[m + 2]))
        for a, b in zip(rs, rs[1:]):
            for i in range(len(q) - 1): F.append((a + i, a + i + 1, b + i + 1, b + i)); M.append(3)
    teeth(U, .0045, -.0068, 'up'); teeth(L, -.0075, .0026, 'low')
    c = L[mid]; r0 = len(V)
    for a in range(5):
        for b in range(9): u = a / 4; g = b / 8 * math.pi; w = .0165 * (1 - .45 * u ** 3); V.append(Vector((cx - math.cos(g) * w, c.y + .034 - u * .021, c.z - .0045 + math.sin(g) * .0058 * (1 - .35 * u)))); T.append((0, 0)); kind.append(('low', 0, 56))
    for a in range(4):
        for b in range(8): q = r0 + a * 9 + b; F.append((q, q + 1, q + 10, q + 9)); M.append(4)
    F.append(tuple(r0 + 36 + b for b in range(9))); M.append(4)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); mats = [d0.materials[0], d0.materials[1]]
    for nm, col in (('mouth_in', (.085, .014, .013)), ('teeth', (.46, .4, .31)), ('tongue', (.42, .11, .1))):
        m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); m.use_nodes = True; [x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0].inputs['Base Color'].default_value = (*col, 1); mats.append(m)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(M)); u = me.uv_layers.new(name='src')
    for l in me.loops: u.data[l.index].uv = T[l.vertex_index]
    me.validate(); me.update(); o = bpy.data.objects.new(name, me); collection.objects.link(o); o.vertex_groups.new(name='Head').add(list(range(len(V))), 1, 'REPLACE'); o.shape_key_add(name='Basis'); S = {k: o.shape_key_add(name=k) for k in ('jaw', 'wide', 'round', 'fear', 'blink')}
    for q, (k, j, i) in enumerate(kind):
        x = V[q].x - cx; u = abs(x); e = max(0, 1 - (abs(i - 56) / 7) ** 2) ** .62; J = S['jaw'].data[q].co; W = S['wide'].data[q].co; O = S['round'].data[q].co
        if k == 'skin':
            for nm, parts in (('fear', ('Brows up', 'Eyes wide')), ('blink', ('Blink',))): S[nm].data[q].co = V[q] + sum((K[p][j * 113 + i] - O0[j * 113 + i] for p in parts), Vector())
            if j <= 16: chin = ga(u, .062); near = min(1, j / 16) ** 1.6; J.z -= .027 * e * near + .017 * chin * (1 - near); J.y += .006 * chin
            else: J.z += .0035 * e * ga(j - 17, 3.5)
            g = ga(j - 16.5, 5); W.x += math.copysign(1, x) * .0055 * ga(u - .026, .016) * g; W.z += .0045 * ga(u - .027, .012) * g - (.006 * e * near if j <= 16 else -.003 * e * ga(j - 17, 3)); W.y += .003 * ga(u, .03) * g
            O.x -= x * .36 * ga(j - 16.5, 5) * ga(u, .045); O.y -= .008 * g * ga(u, .03); O.z += (-.009 * e * near if j <= 16 else .002 * e * ga(j - 17, 3.5))
        elif k == 'low': e2 = max(e, .55) if j == 0 and i not in (49, 63) else e; J.z -= .027 * e2; W.z -= .006 * e2; O.z -= .009 * e2; O.x -= x * .36
        else: J.z += .0035 * e; W.z += .003 * e; O.x -= x * .36; O.z += .002 * e
    return o

def split(o, rig):
    """takes the face grid out of a figure that is still one piece. Gives back the face with its first shapes; the figure keeps the rest"""
    import bmesh
    me = o.data; uv = me.uv_layers.active.data; first = next(p for p in me.polygons if p.material_index == 1).vertices[0] - 26; n = 81 * 113; C = [me.vertices[first + i].co.copy() for i in range(n)]; T = {}; slot = {}
    for p in me.polygons:
        if first <= min(p.vertices) < first + n:
            slot[min(p.vertices) - first] = p.material_index
            for l in p.loop_indices: T[me.loops[l].vertex_index - first] = tuple(uv[l].uv)
    w = max(abs(C[16 * 113 + i].x - C[16 * 113 + 56].x) for i in (49, 63)); print('FACE of', o.name, 'starts at', first, 'materials', {me.materials[v].name for v in slot.values()}, 'mouth half width', round(w, 4))
    F = [(a, a + 1, a + 114, a + 113) for j in range(80) for a in (j * 113 + i for i in range(112))]; d = bpy.data.meshes.new('grid'); d.from_pydata(C, [], F); skin = sorted({v for v in slot.values() if v != 1}, key=lambda v: -list(slot.values()).count(v)); d.materials.append(me.materials[1]); d.materials.append(me.materials[skin[0] if skin else 1])
    for k, p in enumerate(d.polygons): p.material_index = 0 if slot.get(min(p.vertices), 1) == 1 else 1
    u = d.uv_layers.new(name='src')
    for l in d.loops: u.data[l.index].uv = T.get(l.vertex_index, (0, 0))
    f = bpy.data.objects.new('grid', d); bpy.context.scene.collection.objects.link(f); f.shape_key_add(name='Basis'); S = {k: f.shape_key_add(name=k) for k in ('Brows up', 'Eyes wide', 'Blink')}
    for q in range(n):
        j, i = divmod(q, 113); x, z = C[q].x, C[q].z; u_ = abs(x)
        if abs(i - 56) > 23: continue
        eye = C[42 * 113 + i].z; S['Brows up'].data[q].co.z += .016 * ga(j - 48, 4.3) * ga(u_ - .035, .035); S['Eyes wide'].data[q].co.z += .82 * (z - eye) * ga(j - 42, 3.3) * ga(u_ - .038, .025); S['Blink'].data[q].co.z -= .96 * (z - eye) * ga(j - 42, 3.8) * ga(u_ - .038, .027)
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[first + i] for i in range(n)], context='VERTS'); b.to_mesh(me); b.free(); me.update(); return f
