import bpy, os, math
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); ROOT = os.path.abspath(os.path.join(OUT, '../../../outputs'))
def gpu(samples=16):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = False
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'
def only(*obs):
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        if o: o.select_set(False)
    for o in obs: o.hide_set(False); o.hide_viewport = False; o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
def plain(o, name, keys=True):
    """a free copy of a mesh in world space, modifiers off"""
    n = o.copy(); n.data = o.data.copy(); n.name = name; n.modifiers.clear(); n.animation_data_clear(); n.hide_render = False
    n.parent = None; n.matrix_world = o.matrix_world.copy(); bpy.context.scene.collection.objects.link(n); return n
def bake_target(o, img):
    for s in o.material_slots:
        t = s.material.node_tree; n = t.nodes.get('BAKE') or t.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = img
        for x in t.nodes: x.select = False
        n.select = True; t.nodes.active = n
def bake(o, kind, size, name, **k):
    img = bpy.data.images.new(name, size, size, float_buffer=k.pop('hdr', False), is_data=kind in ('NORMAL', 'AO')); bake_target(o, img); only(o); bpy.ops.object.bake(type=kind, margin=6, **k); return img
def px(img):
    import numpy as np
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)
def put(img, a): img.pixels.foreach_set(a.ravel()); img.update()
def glb(path, *obs):
    only(*obs); bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_animations=False, export_image_format='WEBP', export_image_quality=84, export_morph_normal=False, export_apply=False, export_yup=True, export_attributes=True)
    print('WROTE', path, os.path.getsize(path) // 1024, 'kB')
def baked_material(name, col, nor=None, rough=.75):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Roughness'].default_value = rough
    c = t.nodes.new('ShaderNodeTexImage'); c.image = col; col.pack(); t.links.new(c.outputs[0], b.inputs['Base Color'])
    if nor: n = t.nodes.new('ShaderNodeTexImage'); n.image = nor; nor.pack(); q = t.nodes.new('ShaderNodeNormalMap'); t.links.new(n.outputs[0], q.inputs['Color']); t.links.new(q.outputs[0], b.inputs['Normal'])
    return m
def face_first(me, src):
    """the front of the face keeps its own flat map as one large island: people look at faces"""
    k = [i for i, m in enumerate(me.materials) if m and m.name.endswith('/ Portrait')]; P = [p for p in me.polygons if p.material_index in k]
    if not k or not P: return
    a, b = me.uv_layers[src].data, me.uv_layers['bake'].data; L = [l for p in P for l in p.loop_indices]; x = [a[l].uv.x for l in L]; y = [a[l].uv.y for l in L]; x0, y0, s = min(x), min(y), .62 / max(max(x) - min(x), max(y) - min(y)); skip = set(L)
    for l in range(len(b)):
        if l in skip: b[l].uv = ((a[l].uv.x - x0) * s + .002, (a[l].uv.y - y0) * s + .002)
    only(bpy.context.view_layer.objects.active); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
def atlas(o, name, size=1024, ao=.18):
    """own colour, folds and contact shade of the object in one picture"""
    me = o.data; src = me.uv_layers[0].name; me.uv_layers[0].active_render = True; u = me.uv_layers.new(name='bake'); me.uv_layers.active = u
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); face_first(me, src); me.uv_layers[src].active_render = True; me.uv_layers.active = me.uv_layers['bake']
    c = bake(o, 'DIFFUSE', size, name + '_col', pass_filter={'COLOR'}); a = bake(o, 'AO', size, name + '_ao'); n = bake(o, 'NORMAL', size, name + '_nor')
    p = px(c); p[..., :3] *= (1 - ao + ao * px(a)[..., :3]); put(c, p)
    me.materials.clear(); me.materials.append(baked_material(name, c, n)); me.polygons.foreach_set('material_index', [0] * len(me.polygons))
    me.uv_layers.remove(me.uv_layers[src]); me.uv_layers['bake'].active_render = True

def wake():
    """switch every collection on, so that all places are computed"""
    def go(l): l.exclude = False; l.hide_viewport = False; l.collection.hide_viewport = False; [go(c) for c in l.children]
    go(bpy.context.view_layer.layer_collection)
    for o in bpy.context.scene.objects: o.hide_viewport = False
    bpy.context.view_layer.update()
def body_light(o):
    """each loose piece (shirt, sleeve, leg, hair cap, button) gets its own share, else the small pieces eat the shirt"""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); bins = {}
    for k, p in enumerate(list(bpy.context.selected_objects)):
        hair = any('Hair' in p.material_slots[f.material_index].material.name for f in list(p.data.polygons)[:2]); t = sum(len(f.vertices) - 2 for f in p.data.polygons); d = max(p.dimensions); r = .14 if t > 9000 else .17 if t > 2500 else .09 if t > 1000 else (.5 if d > .05 else .12) if t > 200 else .2 if t > 40 else .6
        if not hair and 90 < t <= 260: r = .999                                                              # collar, cuffs: thin, keep them whole
        if hair and 40 < t < 100 and k % 2: bpy.data.objects.remove(p); continue
        bins.setdefault(r, []).append(p)
    out = []
    for r, l in bins.items():
        only(*l); (bpy.ops.object.join() if len(l) > 1 else None); m = l[0].modifiers.new('d', 'DECIMATE'); m.ratio = r; only(l[0]); bpy.ops.object.modifier_apply(modifier='d'); out.append(l[0])
    only(*out); bpy.ops.object.join(); print('BODY', o.name, sum(len(f.vertices) - 2 for f in out[0].data.polygons)); return out[0]

def far_light(o):
    """for the gallery, 12 m away: buttons and single hair strands go, shirt, head, legs stay closed"""
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); keep = []
    for p in list(bpy.context.selected_objects):
        t = sum(len(f.vertices) - 2 for f in p.data.polygons); d = sorted(p.dimensions)
        if t < 60 and d[1] < .05 or d[2] < .05: bpy.data.objects.remove(p); continue
        r = .28 if t > 1000 else .42 if t > 300 else .6
        if t > 80: m = p.modifiers.new('d', 'DECIMATE'); m.ratio = r; only(p); bpy.ops.object.modifier_apply(modifier='d')
        keep.append(p)
    only(*keep); bpy.ops.object.join(); return keep[0]
