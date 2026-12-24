"""Rig a supporting cast GLB (Tripo HD, A-pose, facing +X) with MAIN's Mixamo skeleton (same bone names, so char.py works).
blender -b --factory-startup --python rig_support.py -- MAIN_C27.blend IN.glb OUT.blend NAME HEIGHT_M
1. import + scale to HEIGHT, decimate to ~160k faces; 2. MAIN's armature copied and fitted per axis to the new body, arm/leg
joints pulled to the local cross-section centroid; 3. weights: bone heat on a voxel-remeshed watertight proxy, transferred to the
real mesh (nearest face interpolated), normalised. Helper bones (twist/swing/jaw/eyes) do not deform. Fallback rig until the
cast session's rigs land (claude/cast-nl-rigs)."""
import bpy, sys, math
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
MAINB, GLBP, OUT, NAME, HGT = a[0], a[1], a[2], a[3], float(a[4])
P = 'mixamorig:'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
# ---- MAIN skeleton (rest) + MAIN body rest bbox
with bpy.data.libraries.load(MAINB, link=False) as (src, dst):
    dst.objects = ['Main_Rig', 'Main_Body']
mrig, mbody = dst.objects
for o in (mrig, mbody): sc.collection.objects.link(o)
mrig.parent = None; mrig.matrix_world = Matrix.Identity(4); mrig.animation_data_clear(); mrig.data.pose_position = 'REST'
mbody.animation_data_clear()
bpy.context.view_layer.update()
mv = [mbody.matrix_world @ v.co for v in mbody.data.vertices]
mmn = Vector([min(v[i] for v in mv) for i in range(3)]); mmx = Vector([max(v[i] for v in mv) for i in range(3)])
print('MAIN bb', mmn, mmx)
# ---- new body
bpy.ops.import_scene.gltf(filepath=GLBP)
body = [o for o in sc.objects if o.type == 'MESH' and o not in (mbody,)][0]
body.name = NAME + '_Body'
for o in list(sc.objects):
    if o.type == 'EMPTY': bpy.data.objects.remove(o)
body.parent = None
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
v = [x.co for x in body.data.vertices]
mn = Vector([min(p[i] for p in v) for i in range(3)]); mx = Vector([max(p[i] for p in v) for i in range(3)])
s = HGT / (mx.z - mn.z)
body.scale = (s, s, s); body.location = (-(mn.x + mx.x) / 2 * s, -(mn.y + mx.y) / 2 * s, -mn.z * s)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
dec = body.modifiers.new('Dec', 'DECIMATE'); dec.ratio = 165000 / max(1, len(body.data.polygons))
bpy.ops.object.modifier_apply(modifier='Dec')
for p in body.data.polygons: p.use_smooth = True
v = [x.co.copy() for x in body.data.vertices]
mn = Vector([min(p[i] for p in v) for i in range(3)]); mx = Vector([max(p[i] for p in v) for i in range(3)])
print(NAME, 'faces', len(body.data.polygons), 'bb', mn, mx)
kd = KDTree(len(v))
for i, p in enumerate(v): kd.insert(p, i)
kd.balance()
def mapp(p):
    t = Vector([(p[i] - mmn[i]) / (mmx[i] - mmn[i]) for i in range(3)])
    return Vector([mn[i] + t[i] * (mx[i] - mn[i]) for i in range(3)])
def centroid(p, r, side=0, it=3):
    for _ in range(it):
        pts = [v[i] for (_, i, _) in kd.find_range(p, r) if side == 0 or (v[i].y * side > 0.02)]
        if len(pts) < 10: return p
        c = sum(pts, Vector()) / len(pts); p = c
    return p
# ---- armature: copy MAIN's, refit in edit mode
arm = mrig.data.copy(); arm.name = NAME + '_Armature'; arm.pose_position = 'POSE'
rig = bpy.data.objects.new(NAME + '_Rig', arm); sc.collection.objects.link(rig)
bpy.data.objects.remove(mrig); bpy.data.objects.remove(mbody)
bpy.context.view_layer.objects.active = rig
for o in sc.objects: o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones
old = {b.name: (b.head.copy(), b.tail.copy(), b.roll) for b in eb}
new_head = {n: mapp(h) for n, (h, t, r) in old.items()}
H = HGT
for sd, S in ((1, 'Left'), (-1, 'Right')):
    # Mixamo Left = character's left; this rig faces +X so its left is +Y
    side = 1 if new_head[P + 'LeftArm'].y > 0 else -1
    side = side if S == 'Left' else -side
    for j, r in (('Arm', 0.045), ('ForeArm', 0.035), ('Hand', 0.03), ('UpLeg', 0.07), ('Leg', 0.05), ('Foot', 0.045)):
        n = P + S + j
        c = centroid(new_head[n], r * H / 1.7, side)
        d = c - new_head[n]
        if j == 'Hand':        # move the whole hand (fingers) with the wrist
            for k in list(new_head):
                if k.startswith(P + S + 'Hand'): new_head[k] = new_head[k] + d
        else:
            new_head[n] = c
for n in (P + 'Neck', P + 'Head'):
    c = centroid(new_head[n], 0.05 * H / 1.7, 0); new_head[n] = Vector((c.x, 0.0, new_head[n].z))
for b in eb:
    h, t, r = old[b.name]
    nh = new_head[b.name]
    ch = [c for c in b.children if c.use_connect]
    kids = [c for c in b.children]
    if kids:
        tgt = new_head[kids[0].name] if (ch or len(kids) == 1) else nh + (mapp(t) - mapp(h))
        if (tgt - nh).length < 0.005: tgt = nh + (mapp(t) - mapp(h))
    else:
        tgt = nh + (mapp(t) - mapp(h))
    b.head = nh; b.tail = tgt; b.roll = r
for b in eb:
    if any(k in b.name for k in ('Twist', 'Swing', 'Raise', 'Jaw', 'Eye')): b.use_deform = False
bpy.ops.object.mode_set(mode='OBJECT')
# ---- proxy + bone heat, transferred to the real mesh
prox = body.copy(); prox.data = body.data.copy(); prox.name = 'Proxy'; sc.collection.objects.link(prox)
rm = prox.modifiers.new('R', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.009
bpy.context.view_layer.objects.active = prox
for o in sc.objects: o.select_set(o == prox)
bpy.ops.object.modifier_apply(modifier='R')
dc = prox.modifiers.new('D', 'DECIMATE'); dc.ratio = min(1.0, 70000 / max(1, len(prox.data.polygons)))
bpy.ops.object.modifier_apply(modifier='D')
print('proxy faces', len(prox.data.polygons))
for o in sc.objects: o.select_set(o in (prox, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
nonzero = sum(1 for vv in prox.data.vertices if any(g.weight > 0.01 for g in vv.groups))
print('proxy weighted verts', nonzero, '/', len(prox.data.vertices))
for g in prox.vertex_groups: body.vertex_groups.new(name=g.name)
dt = body.modifiers.new('DT', 'DATA_TRANSFER'); dt.object = prox; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.context.view_layer.objects.active = body
for o in sc.objects: o.select_set(o == body)
bpy.ops.object.modifier_apply(modifier='DT')
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
bpy.data.objects.remove(prox)
body.parent = rig
am = body.modifiers.new('Armature', 'ARMATURE'); am.object = rig
col = bpy.data.collections.new(NAME); sc.collection.children.link(col)
for o in (rig, body):
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o)
# unweighted islands (glasses lenses etc.): copy the groups of the nearest weighted vertex
wv = [vv for vv in body.data.vertices if vv.groups]
kw = KDTree(len(wv))
for i, vv in enumerate(wv): kw.insert(vv.co, i)
kw.balance()
for vv in body.data.vertices:
    if not vv.groups:
        _, i, _ = kw.find(vv.co)
        for g in wv[i].groups: body.vertex_groups[g.group].add([vv.index], g.weight, 'REPLACE')
un = sum(1 for vv in body.data.vertices if not vv.groups)
print('RIGGED', NAME, 'unweighted', un)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
