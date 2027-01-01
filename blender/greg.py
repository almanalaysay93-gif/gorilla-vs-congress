# Greg in 14 parts, each in the space of its own joint (limbs hang along -Z).   blender -b Session-1080.blend -P greg.py
import bpy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
gpu(16); D = bpy.data; bpy.context.scene.frame_set(200); J = {}
for a, b in (('Barrel / weight', 'torso'), ('Atlas / look', 'head')): J[a] = b
for s in ('Right', 'Left'):
    for a, b in (('Humerus', 'uarm'), ('Radius', 'farm'), ('Knuckles', 'hand'), ('Femur', 'thigh'), ('Tibia', 'shin'), ('Toes', 'foot')): J[f'{s} / {a}'] = b + s[0]
def joint(o):
    while o and o.name not in J: o = o.parent
    return o
parts = {}; done = []
for o in list(bpy.context.scene.objects):
    j = o.type == 'MESH' and joint(o)
    if not j: continue
    n = plain(o, 'x'); M = j.matrix_world.inverted() @ o.matrix_world; n.matrix_world.identity()
    if n.data.shape_keys:
        for k in n.data.shape_keys.key_blocks:
            for v in k.data: v.co = M @ v.co
            k.value = 0
        for v, c in zip(n.data.vertices, n.data.shape_keys.key_blocks[0].data): v.co = c.co
        if 'face' not in o.name and 'Gums' not in o.name and not o.name.startswith(('Incisor', 'Canine', 'Tongue')): only(n); n.shape_key_clear()
    else: n.data.transform(M)
    if len(n.data.polygons) >= 512 and not n.data.shape_keys and 'Undercoat' not in n.material_slots[0].material.name: m = n.modifiers.new('d', 'DECIMATE'); m.ratio = .3; only(n); bpy.ops.object.modifier_apply(modifier='d')
    if n.data.uv_layers: n.data.uv_layers[0].name = 'uv'
    parts.setdefault(J[j.name], []).append(n)
for k, v in parts.items():
    v.sort(key=lambda o: o.data.shape_keys is None or -len(o.data.polygons)); only(*v); bpy.ops.object.join(); v[0].name = k; done.append(v[0]); print('PART', k, len(v[0].data.polygons), [s.material.name for s in v[0].material_slots], v[0].data.shape_keys and [x.name for x in v[0].data.shape_keys.key_blocks])
# simple materials, the coat is done in the game
for o in done:
    for s in o.material_slots:
        n = s.material.name; im = [x.image for x in s.material.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image] if s.material.node_tree else []
        q = D.materials.get('g_' + n)
        if not q:
            p = [x for x in s.material.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0]; q = D.materials.new('g_' + n); q.use_nodes = True; b = [x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Base Color'].default_value = p.inputs['Base Color'].default_value; b.inputs['Roughness'].default_value = .55
            print('MAT', n, [round(x, 3) for x in p.inputs['Base Color'].default_value], [i.name for i in im], [tuple(i.size) for i in im])
            if 'Facial' in n: t = q.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im[0]; q.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
        s.material = q
    for p in o.data.polygons: p.use_smooth = True
glb(f'{OUT}/greg.glb', *done)
for a in J:
    o = D.objects[a]; print('J', J[a], [round(x, 3) for x in o.matrix_world.translation])
