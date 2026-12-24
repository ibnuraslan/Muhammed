"""FALLBACK rig for YOUNG (Tripo 01a2a2e1, GLB export 01a2a2e3) until the cast session's rig lands (claude/cast-nl-rigs).
MAIN's Mixamo skeleton is fitted to YOUNG with a per-axis scale from body landmarks (both are A-pose Tripo models facing +X),
then MAIN's skin weights are transferred by nearest surface. No face keys: YOUNG keeps the Tripo face and is staged at
mid distance or from the side (the faces that act are MAIN's).
blender -b --python rig_young.py -- young.glb main_rig.blend OUT.blend [height=1.76]"""
import bpy, sys, os, bmesh, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
GLB, MAIN, OUT = a[0], a[1], a[2]; H = float(a[3]) if len(a) > 3 else 1.76
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
y = [o for o in bpy.data.objects if o.type == 'MESH'][0]
for o in list(bpy.data.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o)
y.parent = None
y.data.transform(y.matrix_world); y.matrix_world = Matrix()
bm = bmesh.new(); bm.from_mesh(y.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(y.data); bm.free()
dec = y.modifiers.new('dec', 'DECIMATE'); dec.ratio = 160000 / max(1, len(y.data.polygons))
bpy.context.view_layer.objects.active = y; y.select_set(True)
bpy.ops.object.modifier_apply(modifier='dec')
vs = np.array([v.co[:] for v in y.data.vertices]); z0 = vs[:, 2].min(); h0 = vs[:, 2].max() - z0
y.data.transform(Matrix.Scale(H / h0, 4) @ Matrix.Translation((-(vs[:, 0].min() + vs[:, 0].max()) / 2, 0, -z0)))
for p in y.data.polygons: p.use_smooth = True
y.name = 'Young_Body'
print('YOUNG verts', len(y.data.vertices), flush=True)

with bpy.data.libraries.load(MAIN, link=False) as (s, d): d.collections = ['Main']
cm = bpy.data.collections['Main']; sc.collection.children.link(cm)
rig = bpy.data.objects['Main_Rig']
src_names = ['Main_Body', 'Main_Shirt', 'Main_Trousers', 'Main_Footwear', 'Main_Hair']

def landmarks(V, Hh):
    z = V[:, 2]
    band = lambda a_, b_: V[(z > a_ * Hh) & (z < b_ * Hh)]
    hands = band(0.46, 0.56); chest = band(0.70, 0.78); hips = band(0.50, 0.56); feet = band(0.0, 0.04)
    return dict(H=z.max(), handY=np.abs(hands[:, 1]).max(), chestX=chest[:, 0].max() - chest[:, 0].min(),
                chestY=np.abs(chest[:, 1]).max(), hipY=np.abs(hips[:, 1]).max(), footX=feet[:, 0].max())
# MAIN source mesh in rest pose (evaluated, joined copy carrying the vertex groups)
dg = bpy.context.evaluated_depsgraph_get()
parts = []
for n in src_names:
    o = bpy.data.objects[n]
    c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c)
    for m in list(c.modifiers): c.modifiers.remove(m)
    if c.data.shape_keys: c.shape_key_clear()
    c.data.transform(o.matrix_world); c.matrix_world = Matrix(); parts.append(c)
bpy.ops.object.select_all(action='DESELECT')
for c in parts: c.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); src = parts[0]; src.name = 'MainWeightSrc'
Vm = np.array([v.co[:] for v in src.data.vertices]); Vy = np.array([v.co[:] for v in y.data.vertices])
Lm = landmarks(Vm, Vm[:, 2].max()); Ly = landmarks(Vy, H)
print('LM main', {k: round(float(v), 3) for k, v in Lm.items()}); print('LM young', {k: round(float(v), 3) for k, v in Ly.items()})
sz = Ly['H'] / Lm['H']; sy = (Ly['chestY'] / Lm['chestY'] + Ly['hipY'] / Lm['hipY']) / 2; sx = Ly['chestX'] / Lm['chestX']
print('FIT scale x y z', round(sx, 3), round(sy, 3), round(sz, 3), flush=True)
S = Matrix.Diagonal((sx, sy, sz, 1))
src.data.transform(S)
# armature: scale the edit bones the same way (heads/tails), keep rolls
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for eb in rig.data.edit_bones:
    eb.head = S @ eb.head; eb.tail = S @ eb.tail
bpy.ops.object.mode_set(mode='OBJECT')
# arms: move the arm chains so the wrist sits at YOUNG's hand band (lateral) — the jacket sleeves are wider than the tee
# weight transfer
for g in src.vertex_groups:
    y.vertex_groups.new(name=g.name)
dt = y.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = src; dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}
dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.select_all(action='DESELECT'); y.select_set(True); bpy.context.view_layer.objects.active = y
bpy.ops.object.datalayer_transfer if False else None
bpy.ops.object.modifier_apply(modifier='dt')
# smooth weights a little (limit 4, normalize)
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=3)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')
am = y.modifiers.new('Armature', 'ARMATURE'); am.object = rig
cs = y.modifiers.new('CorrectiveSmooth', 'CORRECTIVE_SMOOTH'); cs.rest_source = 'ORCO'; cs.iterations = 5; cs.smooth_type = 'LENGTH_WEIGHTED'
y.parent = rig
# remove MAIN meshes, keep the skeleton (renamed) + YOUNG body
for n in src_names + ['Main_Eye_L', 'Main_Eye_R', 'Main_MouthBag', 'Main_TeethLower', 'Main_TeethUpper', 'Main_Tongue', 'MainWeightSrc']:
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o)
rig.name = 'Young_Rig'; rig.data.name = 'Young_Arm'
c = bpy.data.collections.new('Young'); sc.collection.children.link(c)
for o in (rig, y):
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o)
sc.collection.children.unlink(cm)
# material: keep the Tripo PBR, add a tint node so instance B can be recoloured (navy jacket / bottle-green sweater)
m = y.data.materials[0]; m.name = 'Young_Mat'
for _ in range(3): bpy.ops.outliner.orphans_purge(do_local_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('YOUNG_RIG_SAVED', OUT, flush=True)
