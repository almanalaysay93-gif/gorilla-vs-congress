# The Supreme Speaker and his podium suit, one node for each moving part.   blender -b Cabinet.blend -P boss.py
import bpy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *; from face import build, split
gpu(24); D = bpy.data; col = [c for c in D.collections if 'Supreme Speaker' in c.name][0]; E = [o for o in col.objects if o.type == 'EMPTY']; rig = [o for o in col.objects if o.type == 'ARMATURE'][0]
for o in D.objects: o.hide_render = True
bpy.context.view_layer.update(); new = {}
for e in E: n = D.objects.new('n_' + e.name.split('/')[-1].strip().replace(' ', '_'), None); bpy.context.scene.collection.objects.link(n); n.matrix_world = e.matrix_world.copy(); new[e.name] = n; print('E', e.name, 'P', e.parent and e.parent.name, [round(x, 2) for x in e.matrix_world.translation])
for e in E:
    if e.parent and e.parent.name in new: w = new[e.name].matrix_world.copy(); new[e.name].parent = new[e.parent.name]; bpy.context.view_layer.update(); new[e.name].matrix_world = w
man = [o for o in col.objects if o.type == 'MESH' and o.parent == rig and len(o.data.polygons) > 20000][0]; man.data = man.data.copy(); grid = split(man, rig); face = build(grid, 'pilot_face', bpy.context.scene.collection); grid.hide_render = True
H = rig.pose.bones['Head']; M = rig.matrix_world @ H.matrix @ H.bone.matrix_local.inverted() @ rig.matrix_world.inverted() @ man.matrix_world
for k in face.data.shape_keys.key_blocks:
    for v in k.data: v.co = M @ v.co
for v, k in zip(face.data.vertices, face.data.shape_keys.key_blocks[0].data): v.co = k.co
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); G = {}; pilot = []
for o in list(col.objects):
    if o.type not in ('MESH', 'FONT', 'CURVE'): continue
    me = D.meshes.new_from_object(o.evaluated_get(dg)); n = D.objects.new('p', me); bpy.context.scene.collection.objects.link(n); n.matrix_world = o.matrix_world.copy(); p = o.parent
    print('O', o.name, p and p.name, len(me.polygons)) if len(me.polygons) > 400 else 0
    (pilot if p == rig or p is None else G.setdefault(p.name, [])).append(n)
out = list(new.values())
for k, v in G.items():
    only(*v); bpy.ops.object.join(); w = v[0].matrix_world.copy(); v[0].name = 'm_' + new[k].name[2:] if k in new else 'm_x'; 
    if k in new: v[0].parent = new[k]; bpy.context.view_layer.update(); v[0].matrix_world = w
    out.append(v[0])
only(*pilot); bpy.ops.object.join(); q = pilot[0]; q.name = 'pilot'; q.data.uv_layers[0].name = 'src'; q = body_light(q); only(face, q); bpy.ops.object.join(); q = face; q.name = 'pilot'; print('PILOT', [k.name for k in q.data.shape_keys.key_blocks], sum(len(p.vertices) - 2 for p in q.data.polygons)); bpy.context.scene.world = bpy.context.scene.world or D.worlds.new('w'); bpy.context.scene.world.light_settings.distance = .035; atlas(q, 'pilot'); out.append(q)
t = [e for e in E if 'Turret' in e.name]
if t: w = q.matrix_world.copy(); q.parent = new[t[0].name]; bpy.context.view_layer.update(); q.matrix_world = w
for o in out:
    if o.type == 'MESH' and o is not q:
        for s in o.material_slots:
            a = s.material; z = D.materials.get('b_' + a.name)
            if not z:
                p = [x for x in a.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0]; z = D.materials.new('b_' + a.name); z.use_nodes = True; b = [x for x in z.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0]
                for i in ('Base Color', 'Metallic', 'Roughness', 'Emission Color', 'Emission Strength'): b.inputs[i].default_value = p.inputs[i].default_value
                print('MAT', a.name, [round(x, 3) for x in p.inputs['Base Color'].default_value], p.inputs['Base Color'].is_linked)
            s.material = z
glb(f'{OUT}/speaker.glb', *out)
