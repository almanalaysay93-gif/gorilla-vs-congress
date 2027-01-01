# The five delegates: light body, face with three expressions, one picture each.   blender -b Session-1080.blend -P people.py
import bpy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *; from face import build
from mathutils.kdtree import KDTree
gpu(24); bpy.context.scene.world = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world.light_settings.distance = .035; D = bpy.data; bpy.context.scene.frame_set(1); others = [o for o in bpy.context.scene.objects]
def light(o, tris):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); b.to_mesh(o.data); b.free()
    for _ in range(4):
        have = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if have < tris * 1.1: break
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / have; only(o); bpy.ops.object.modifier_apply(modifier='d')
    print('LIGHT', o.name, have, '->', sum(len(p.vertices) - 2 for p in o.data.polygons))
PICK = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for i, n in enumerate(('Patron', 'Veteran', 'Heir', 'Fixer', 'Enforcer')):
    if PICK and n not in PICK: continue
    body, face = D.objects[f'M0{i+1} / {n}'], D.objects[f'M0{i+1} • expression']; rig = D.objects[f'M0{i+1} / {n} / FK']; rig.animation_data_clear(); rig.data.pose_position = 'REST'
    r = rig.copy(); r.data = rig.data.copy(); r.name = n + '_rig'; bpy.context.scene.collection.objects.link(r); r.matrix_world.identity(); r.data.pose_position = 'REST'; r.animation_data_clear()
    b = plain(body, n + '_b'); b.matrix_world.identity(); b.data.uv_layers[0].name = 'src'; b = body_light(b); f = build(face, n + '_f', bpy.context.scene.collection)
    for o in others: o.hide_render = True
    only(f, b); bpy.ops.object.join(); f.name = n; atlas(f, n); f.parent = r; m = f.modifiers.new('rig', 'ARMATURE'); m.object = r
    print('TRIS', n, sum(len(p.vertices) - 2 for p in f.data.polygons), 'sk', [k.name for k in f.data.shape_keys.key_blocks], 'vg', len(f.vertex_groups)); 
    w = f.copy(); w.data = f.data.copy(); w.name = n + '_far'; w.modifiers.clear(); bpy.context.scene.collection.objects.link(w); only(w); w.shape_key_clear(); w = far_light(w); w.name = n + '_far'; w.parent = r; m = w.modifiers.new('rig', 'ARMATURE'); m.object = r; print('FAR', sum(len(p.vertices) - 2 for p in w.data.polygons))
    glb(f'{OUT}/{n.lower()}.glb', r, f, w); f.hide_render = w.hide_render = True
