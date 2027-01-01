# The chamber: still parts joined by material with baked light, desk and chair apart, tiles of the materials.   blender -b Congress.blend -P hall.py
import bpy, sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import numpy as np; from mathutils import Vector
D = bpy.data; print('SCENES', [(x.name, len(x.objects)) for x in D.scenes]); bpy.context.window.scene = next(x for x in D.scenes if any(c.name == 'Architecture' for c in x.collection.children_recursive)) if any(any(c.name == 'Architecture' for c in x.collection.children_recursive) for x in D.scenes) else bpy.context.scene; wake(); gpu(128); C = {c.name: c for c in D.collections}; sc = bpy.context.scene; keep = [o for c in ('Architecture', 'Architecture / Entrance', 'Presidium') for o in C[c].objects if o.type == 'MESH'] + [o for o in D.objects if o.name in ('Marble', 'Carpet', 'Runner', 'Runner.001')]
seats = [dict(id=int(o.name[1:3]), role=o.name.split(' | ')[2], x=round(o.location.x, 3), z=round(-o.location.y, 3), a=round(o.rotation_euler.z, 3)) for o in [c for n, c in C.items() if n.startswith('Floor')][0].objects if o.type == 'EMPTY']; json.dump(sorted(seats, key=lambda s: s['id']), open(OUT + '/seats.json', 'w'))
dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
def box_uv(o, name='uv'):
    me = o.data; u = me.uv_layers.get(name) or me.uv_layers.new(name=name); W = o.matrix_world; N = W.to_3x3().inverted().transposed()
    for p in me.polygons:
        n = N @ p.normal; a = max(range(3), key=lambda i: abs(n[i])); e = W.to_3x3(); long = None
        for l in p.loop_indices: w = W @ me.vertices[me.loops[l].vertex_index].co; u.data[l].uv = ((w.y, w.z) if a == 0 else (w.x, w.z) if a == 1 else (w.x, w.y))
def world(o, modifiers):
    me = D.meshes.new_from_object(o.evaluated_get(dg)) if modifiers else o.data.copy(); n = D.objects.new('h', me); me.transform(o.matrix_world); sc.collection.objects.link(n)
    for u in list(me.uv_layers): me.uv_layers.remove(u)
    box_uv(n); return n
still, doors = [], {'doorL': [], 'doorR': [], 'lectern': []}
lect = [o for o in C['Presidium'].objects if o.type == 'MESH' and max((o.matrix_world @ Vector(c)).y for c in o.bound_box) < -3.1 and min((o.matrix_world @ Vector(c)).y for c in o.bound_box) > -4.3 and max((o.matrix_world @ Vector(c)).z for c in o.bound_box) < 2.4]; print('LECTERN', len(lect))
for o in keep:
    b = [o.matrix_world @ Vector(c) for c in o.bound_box]; x = sum(c.x for c in b) / 8; small = o.name.split('.')[0] in ('Baluster', 'Flute', 'Roll call', 'Coffer', 'Fluted panel', 'Gallery', 'Wall', 'Ceiling', 'West / East', 'Gallery rail', 'Sconce')
    n = world(o, not small)
    if o.name.split('.')[0] in ('Door', 'Pull', 'Door moulding'): doors['doorL' if x < 0 else 'doorR'].append(n)
    elif o in lect: doors['lectern'].append(n)
    else: still.append(n)
for o in D.objects:
    if o.type not in ('LIGHT', 'CAMERA') and o not in still: o.hide_render = True
for l in doors.values():
    for o in l: o.hide_render = False
only(*still); bpy.ops.object.join(); H = still[0]; H.name = 'hall'; me = H.data; b = [H.matrix_world @ Vector(c) for c in H.bound_box]; print('HALL', len(me.polygons), [round(min(c[i] for c in b), 2) for i in range(3)], [round(max(c[i] for c in b), 2) for i in range(3)])
u = me.uv_layers.new(name='light'); me.uv_layers.active = u; me.uv_layers['uv'].active_render = True; only(H); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=.0008, rotate_method='AXIS_ALIGNED'); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active = me.uv_layers['light']
S = 3072; im = bake(H, 'DIFFUSE', S, 'light', hdr=True, pass_filter={'DIRECT', 'INDIRECT'}); a = px(im)[..., :3]; print('LIGHT mean', a.mean(), 'p99', np.percentile(a, 99)); np.save(OUT + '/light.npy', a.astype(np.float16))
# every material as a tile of 2.4 m
mats = {m.name: m for m in me.materials}; info = {}
bpy.ops.mesh.primitive_plane_add(size=2.4); P = bpy.context.object; P.data.transform(P.matrix_world); H.hide_render = True
sc.cycles.samples = 16
for n, m in mats.items():
    p = [x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0]; i = {k: (list(p.inputs[k].default_value) if hasattr(p.inputs[k].default_value, '__len__') else p.inputs[k].default_value) for k in ('Base Color', 'Metallic', 'Roughness', 'Emission Color', 'Emission Strength')}; i['tile'] = p.inputs['Base Color'].is_linked; info[n] = i
    if i['tile']:
        P.data.materials.clear(); P.data.materials.append(m); met = p.inputs['Metallic'].default_value; p.inputs['Metallic'].default_value = 0; t = bake(P, 'DIFFUSE', 1024, n, pass_filter={'COLOR'}); p.inputs['Metallic'].default_value = met; f = 'tile_' + ''.join(c for c in n.lower() if c.isalpha()) + '.png'; t.filepath_raw = f'{OUT}/{f}'; t.file_format = 'PNG'; t.save(); i['tile'] = f
json.dump(info, open(OUT + '/materials.json', 'w'), indent=1); print(info.keys())
def simple(o):
    for s in o.material_slots:
        q = D.materials.get('h_' + s.material.name) if not s.material.name.startswith('h_') else s.material
        if not q: q = D.materials.new('h_' + s.material.name); q.use_nodes = True
        s.material = q
kit = C['KIT • Delegate station']; K = {'desk': [], 'chair': []}
if not any(o.matrix_world.translation.length for o in kit.objects): print('KIT HAS NO PLACES')
for o in kit.objects:
    if o.type != 'MESH': continue
    n = world(o, True); c = sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8; print('KIT', o.name, [round(x, 2) for x in c]) if 'Back' in o.name or 'Chair' in o.name else 0; K['desk' if c.y < .55 else 'chair'].append(n)
out = [H]
for k, v in {**K, **doors}.items():
    only(*v); bpy.ops.object.join(); o = v[0]; o.name = k; bb = [Vector(c) for c in o.bound_box]; print(k, [round(min(c[i] for c in bb), 3) for i in range(3)], [round(max(c[i] for c in bb), 3) for i in range(3)], len(o.data.polygons)); out.append(o)
for o in out: simple(o)
me.uv_layers['uv'].active_render = True; me.uv_layers.active = me.uv_layers['uv']; glb(OUT + '/hall.glb', *out)
