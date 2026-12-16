"""Rig a prepped Tripo cast mesh (decimated, feet at z=0).
blender -b prep.blend --python rig_cast.py -- out.blend joints.json NAME ROTZ_DEG
Builds a simple FK armature from measured joints (left side, mirrored), skins with bone heat,
fills any vertex the heat solve missed from its nearest bone segment.
"""
import bpy, sys, json, math, mathutils, numpy as np, time
a = sys.argv[sys.argv.index('--') + 1:]
out, jpath, NAME, rotz = a[0], a[1], a[2], float(a[3])
J = json.load(open(jpath))
me = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
me.name = NAME + '_body'
if rotz:
    me.rotation_mode = 'XYZ'; me.rotation_euler = (0, 0, math.radians(rotz))
    bpy.context.view_layer.objects.active = me; me.select_set(True)
    bpy.ops.object.transform_apply(rotation=True)
V = mathutils.Vector
def m(p): return V((-p[0], p[1], p[2]))
bones = [  # name, head, tail, parent
    ('hips', J['pelvis'], J['spine'], None),
    ('spine', J['spine'], J['chest'], 'hips'),
    ('chest', J['chest'], J['neck'], 'spine'),
    ('neck', J['neck'], J['head'], 'chest'),
    ('head', J['head'], J['headtop'], 'neck'),
]
for s, f in (('L', lambda p: V(p)), ('R', m)):
    bones += [
        ('clav.' + s, f(J['clav']), f(J['shoulder']), 'chest'),
        ('upperarm.' + s, f(J['shoulder']), f(J['elbow']), 'clav.' + s),
        ('forearm.' + s, f(J['elbow']), f(J['wrist']), 'upperarm.' + s),
        ('hand.' + s, f(J['wrist']), f(J['handtip']), 'forearm.' + s),
        ('thigh.' + s, f(J['hip']), f(J['knee']), 'hips'),
        ('shin.' + s, f(J['knee']), f(J['ankle']), 'thigh.' + s),
        ('foot.' + s, f(J['ankle']), f(J['toe']), 'shin.' + s),
    ]
arm = bpy.data.armatures.new(NAME + '_arm')
ao = bpy.data.objects.new(NAME, arm)
bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode='EDIT')
for n, h, t, p in bones:
    b = arm.edit_bones.new(n); b.head = V(h); b.tail = V(t)
    # roll: bone x axis points to character's +X (side) for limbs, consistent for FK aiming
    b.align_roll(V((0, -1, 0)) if abs((V(t) - V(h)).normalized().z) > 0.7 else V((0, 0, 1)))
    if p:
        b.parent = arm.edit_bones[p]
        b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
for pb in ao.pose.bones: pb.rotation_mode = 'QUATERNION'
# skin: bone heat on a clean voxel-remeshed proxy, then transfer weights to the real mesh
t = time.time()
px = me.copy(); px.data = me.data.copy(); px.name = 'proxy'
bpy.context.scene.collection.objects.link(px)
for vg in list(px.vertex_groups): px.vertex_groups.remove(vg)
rm = px.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = float(J.get('voxel', 0.01))
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = px; px.select_set(True)
bpy.ops.object.modifier_apply(modifier='rm')
dm = px.modifiers.new('dec', 'DECIMATE'); dm.ratio = min(1.0, 60000 / max(1, len(px.data.vertices)))
bpy.ops.object.modifier_apply(modifier='dec')
print('proxy verts', len(px.data.vertices))
bpy.ops.object.select_all(action='DESELECT')
px.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('heat %.0fs' % (time.time() - t))
for b in bones:
    if b[0] not in me.vertex_groups: me.vertex_groups.new(name=b[0])
dt = me.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = px
dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}
dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = me; me.select_set(True)
bpy.ops.object.modifier_apply(modifier='dt')
bpy.data.objects.remove(px)
me.parent = ao
am = me.modifiers.new('Armature', 'ARMATURE'); am.object = ao
# fill unweighted verts from nearest segment
nv = len(me.data.vertices)
co = np.array([v.co[:] for v in me.data.vertices])
tot = np.zeros(nv)
gi = {g.index: g.name for g in me.vertex_groups}
for v in me.data.vertices:
    tot[v.index] = sum(g.weight for g in v.groups)
miss = np.where(tot < 0.01)[0]
print('unweighted', len(miss), 'of', nv)
if len(miss):
    segs = [(n, np.array(h), np.array(tt)) for n, h, tt, p in bones]
    D = []
    for n, h, tt in segs:
        d = tt - h; L2 = (d * d).sum()
        u = np.clip(((co[miss] - h) @ d) / L2, 0, 1)
        D.append(np.linalg.norm(co[miss] - (h + u[:, None] * d), axis=1))
    D = np.array(D); best = D.argmin(0)
    for k, vi in enumerate(miss):
        n = segs[best[k]][0]
        g = me.vertex_groups.get(n) or me.vertex_groups.new(name=n)
        g.add([int(vi)], 1.0, 'REPLACE')
bpy.ops.wm.save_as_mainfile(filepath=out)
print('RIG_DONE', out)
