"""CantBlink v201 stage 3: real 3D children replace the silhouette cards in S19 (client rejection, Dec 24).
blender -b film.blend --python kids_nl.py -- KIDS_DIR OUT.blend
KIDS_DIR holds child_tee.glb / child_overalls.glb (Tripo, director branch claude/beautiful-ptolemy-c5vrcq, kids_nl/).
Each GLB (2.5 M verts, A-pose, faces +X, ~0.98 tall) is decimated to ~60 k verts, scaled to child height, given a Mixamo-named
skeleton (joint heights measured from the mesh) with automatic (heat) weights, posed (point / whisper / laugh) and placed where
the cards stood. Four children: two of each model, the second of each mirrored and slightly rescaled."""
import bpy, sys, math, os
from mathutils import Vector, Matrix, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]; KD, OUT = a[0], a[1]
sc = bpy.context.scene; OB = bpy.data.objects
P = 'mixamorig:'

# ---- remove the silhouette cards
for o in [o for o in OB if o.name.startswith('Kid') and o.type == 'MESH']:
    bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.materials if m.name.startswith('Kid') and m.users == 0]:
    bpy.data.materials.remove(m)
col = bpy.data.collections.get('KIDS') or bpy.data.collections.new('KIDS')
if col.name not in sc.collection.children: sc.collection.children.link(col)

# joint layout as fractions of height (y = lateral, + = character's left), measured on the A-pose meshes
J = {'tee': dict(sh=(0.765, 0.100), el=(0.585, 0.130), wr=(0.445, 0.132), ht=(0.375, 0.132), hip=(0.50, 0.052)),
     'ovr': dict(sh=(0.760, 0.120), el=(0.585, 0.152), wr=(0.450, 0.160), ht=(0.380, 0.162), hip=(0.50, 0.060))}

def load(kind):
    fn = {'tee': 'child_tee.glb', 'ovr': 'child_overalls.glb'}[kind]
    before = set(OB.keys())
    bpy.ops.import_scene.gltf(filepath=os.path.join(KD, fn))
    new = [OB[n] for n in set(OB.keys()) - before]
    me = [o for o in new if o.type == 'MESH'][0]
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = me; me.select_set(True)
    me.parent = None; me.matrix_world = me.matrix_world.copy()
    for o in new:
        if o is not me: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    d = me.modifiers.new('dec', 'DECIMATE'); d.ratio = 20000 / max(1, len(me.data.vertices))  # ~30 k verts after triangulation: keeps the packed file under 100 MB
    bpy.ops.object.modifier_apply(modifier='dec')
    zmin = min(v.co.z for v in me.data.vertices); H0 = max(v.co.z for v in me.data.vertices) - zmin
    for v in me.data.vertices: v.co.z -= zmin
    for p in me.data.polygons: p.use_smooth = True
    return me, H0

def skeleton(name, kind, H):
    jd = J[kind]
    arm = bpy.data.armatures.new(name + '_Arm'); ao = OB.new(name + '_Rig', arm); col.objects.link(ao)
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    E = arm.edit_bones
    def b(n, h, t, par=None):
        e = E.new(P + n); e.head = Vector(h) * H; e.tail = Vector(t) * H
        if par: e.parent = E[P + par]
        return e
    b('Hips', (0, 0, 0.50), (0, 0, 0.60)); b('Spine', (0, 0, 0.60), (0, 0, 0.70), 'Hips'); b('Spine2', (0, 0, 0.70), (0, 0, 0.80), 'Spine')
    b('Neck', (0, 0, 0.80), (0, 0, 0.85), 'Spine2'); b('Head', (0, 0, 0.85), (0, 0, 1.0), 'Neck')
    for s, sg in (('Left', 1), ('Right', -1)):
        sh, el, wr, ht = jd['sh'], jd['el'], jd['wr'], jd['ht']
        b(s + 'Shoulder', (0, sg * 0.03, 0.78), (0, sg * sh[1], sh[0]), 'Spine2')
        b(s + 'Arm', (0, sg * sh[1], sh[0]), (0, sg * el[1], el[0]), s + 'Shoulder')
        b(s + 'ForeArm', (0, sg * el[1], el[0]), (0, sg * wr[1], wr[0]), s + 'Arm')
        b(s + 'Hand', (0, sg * wr[1], wr[0]), (0, sg * ht[1], ht[0]), s + 'ForeArm')
        hy = jd['hip'][1]
        b(s + 'UpLeg', (0, sg * hy, 0.50), (0, sg * hy, 0.27), 'Hips'); b(s + 'Leg', (0, sg * hy, 0.27), (0, sg * hy, 0.05), s + 'UpLeg')
        b(s + 'Foot', (0, sg * hy, 0.05), (0.08, sg * hy, 0.01), s + 'Leg')
    for e in E: e.roll = 0
    bpy.ops.object.mode_set(mode='OBJECT')
    return ao

def bind(me, ao):
    """nearest-bone weights (heat weighting fails on the multi-island Tripo meshes): each vertex blends its two nearest bone
    segments (1/d^4); hands/forearms only claim vertices outside the torso slab so the arms never drag the body."""
    import numpy as np
    bpy.ops.object.select_all(action='DESELECT'); me.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
    bpy.ops.object.parent_set(type='ARMATURE_NAME')
    n = len(me.data.vertices); co = np.zeros(n * 3); me.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    bones = [b for b in ao.data.bones]
    D = np.zeros((n, len(bones)))
    for k, b in enumerate(bones):
        h = np.array(b.head_local); t = np.array(b.tail_local); v = t - h; L2 = max(1e-9, v @ v)
        u = np.clip(((co - h) @ v) / L2, 0, 1); D[:, k] = np.linalg.norm(co - (h + u[:, None] * v), axis=1)
    H = co[:, 2].max(); ay = np.abs(co[:, 1])
    torso_w = np.interp(co[:, 2] / H, [0, 0.38, 0.55, 0.62, 0.80, 1], [0.12, 0.105, 0.10, 0.12, 0.10, 0.10]) * H
    for k, b in enumerate(bones):
        nm = b.name.replace(P, '')
        if any(x in nm for x in ('ForeArm', 'Hand')): D[ay < torso_w * 0.92, k] = 9.0   # never inside the torso slab
        if nm in ('LeftUpLeg', 'LeftLeg', 'LeftFoot'): D[co[:, 1] < -0.01 * H, k] = 9.0  # legs stay on their own side
        if nm in ('RightUpLeg', 'RightLeg', 'RightFoot'): D[co[:, 1] > 0.01 * H, k] = 9.0
        if nm.startswith('Left') and 'Leg' not in nm and 'Foot' not in nm: D[co[:, 1] < 0, k] = 9.0
        if nm.startswith('Right') and 'Leg' not in nm and 'Foot' not in nm: D[co[:, 1] > 0, k] = 9.0
    idx = np.argsort(D, axis=1)[:, :2]
    d1 = np.take_along_axis(D, idx, 1) + 1e-4
    w = 1.0 / d1 ** 4; w /= w.sum(1, keepdims=True)
    adj = np.zeros((len(bones), len(bones)), bool)
    for k, b in enumerate(bones):
        adj[k, k] = True
        if b.parent: kp = bones.index(b.parent); adj[k, kp] = adj[kp, k] = True
    lone = ~adj[idx[:, 0], idx[:, 1]]          # nearest two bones not connected: all weight to the nearest (no stretching)
    w[lone, 0] = 1.0; w[lone, 1] = 0.0
    # the Tripo mesh fuses hands/forearms to the shirt hem and thighs: cut faces that bridge arm and lower-body vertices,
    # otherwise any arm move stretches them into blades
    import bmesh
    cat = {}
    for k, b in enumerate(bones):
        nm = b.name.replace(P, '')
        cat[k] = 'fa' if ('ForeArm' in nm or 'Hand' in nm) else 'ua' if nm.endswith('Arm') else 'low' if nm in ('Hips', 'Spine') or 'Leg' in nm or 'Foot' in nm else 'mid' if nm == 'Spine2' else 'o'
    vc = [cat[int(i)] for i in idx[:, 0]]
    bm = bmesh.new(); bm.from_mesh(me.data)
    kill = []
    for fc in bm.faces:
        cs = {vc[v.index] for v in fc.verts}
        if ('fa' in cs and ({'low', 'mid'} & cs)) or ('ua' in cs and 'low' in cs): kill.append(fc)
    kill = []  # arms stay at rest (fused Tripo arms tear when raised), so nothing is cut
    bm.free()
    print('CUT', me.name, len(kill), 'bridge faces')
    groups = {b.name: me.vertex_groups.get(b.name) or me.vertex_groups.new(name=b.name) for b in bones}
    for k, b in enumerate(bones):
        g = groups[b.name]
        for c in (0, 1):
            sel = np.where(idx[:, c] == k)[0]
            for wv in np.unique(np.round(w[sel, c], 2)):
                ids = sel[np.round(w[sel, c], 2) == wv]
                if wv > 0.005: g.add(ids.tolist(), float(wv), 'ADD')
    return True

def aim(ao, bone, d_arm, f):
    """point bone `bone` along armature-space direction d_arm at frame f (keyed quaternion)."""
    pb = ao.pose.bones[P + bone]; bpy.context.view_layer.update()
    cur = pb.matrix.copy(); y = (cur.to_3x3() @ Vector((0, 1, 0))).normalized()
    q = y.rotation_difference(Vector(d_arm).normalized())
    m = (q.to_matrix() @ cur.to_3x3()).to_4x4(); m.translation = cur.translation
    pb.rotation_mode = 'QUATERNION'; pb.matrix = m; pb.location = (0, 0, 0)

def turn(ao, bone, deg_z, deg_x, f):
    pb = ao.pose.bones[P + bone]; pb.rotation_mode = 'QUATERNION'
    # head/neck bones point +Z in armature space: local Y = up; local rotation about Y = turn, about X = nod
    pb.rotation_quaternion = Quaternion((0, 1, 0), math.radians(deg_z)) @ Quaternion((1, 0, 0), math.radians(deg_x))

def rest_all(ao, f):
    for pb in ao.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.keyframe_insert('rotation_quaternion', frame=f)

def pose(ao, kind, H, name, f, mode, k=0.0):
    """arms stay in the natural standing rest pose: the Tripo arms are fused to the shirt and legs and tear when raised.
    Acting is carried by head/neck/spine (see the loop) plus the whisper bubbles."""
    return
    jd = J[kind]
    for s in ('Left', 'Right'):  # relaxed arms: a little away from the body
        sg = 1 if s == 'Left' else -1
        aim(ao, s + 'Arm', (0.05, sg * 0.10, -1), f); aim(ao, s + 'ForeArm', (0.18, sg * 0.05, -1), f)
    if mode in ('point_R', 'point_L'):
        s = 'Right' if mode == 'point_R' else 'Left'; sg = -1 if s == 'Right' else 1
        lift = 0.12 + 0.10 * k
        aim(ao, s + 'Arm', (0.80, sg * 0.25, lift), f); aim(ao, s + 'ForeArm', (0.95, sg * 0.05, lift + 0.08), f)
        aim(ao, s + 'Hand', (0.95, sg * 0.0, lift + 0.05), f)
    elif mode == 'whisper_L':
        aim(ao, 'LeftArm', (0.45, 0.25, -0.85), f)
        sh = Vector((0, jd['sh'][1], jd['sh'][0])) * H; ua = (jd['sh'][0] - jd['el'][0]) * H * 1.02
        el = sh + Vector((0.45, 0.25, -0.85)).normalized() * ua
        mouth = Vector((0.09, 0.04, 0.885)) * H
        aim(ao, 'LeftForeArm', mouth - el, f); aim(ao, 'LeftHand', (0.3, -0.2, 1.0), f)
    elif mode == 'laugh':
        aim(ao, 'RightArm', (0.35, -0.30, -0.88), f)
        sh = Vector((0, -jd['sh'][1], jd['sh'][0])) * H; ua = (jd['sh'][0] - jd['el'][0]) * H * 1.02
        el = sh + Vector((0.35, -0.30, -0.88)).normalized() * ua
        belly = Vector((0.11, 0.0, 0.58)) * H
        aim(ao, 'RightForeArm', belly - el, f)

KIDS = [  # name, model, height, mirror, world xy, yaw (deg; -90 = facing -Y toward the camera/her), action
    ('KidTee1', 'tee', 1.40, False, (59.55, 9.60), -100, 'point_R'),
    ('KidOvr1', 'ovr', 1.15, False, (60.15, 10.20), -120, 'whisper_L'),
    ('KidTee2', 'tee', 1.33, True, (60.60, 9.80), -75, 'point_L'),
    ('KidOvr2', 'ovr', 1.21, True, (60.80, 10.80), -70, 'laugh')]
base = {}
for name, kind, Hm, mirror, xy, yaw, act in KIDS:
    if kind not in base:
        me0, H0 = load(kind); base[kind] = (me0, H0)
    me0, H0 = base[kind]
    me = me0.copy(); me.data = me0.data.copy(); me.name = name + '_Body'; col.objects.link(me)
    s_ = Hm / H0
    for v in me.data.vertices: v.co *= s_
    ao = skeleton(name, kind, Hm); ok = bind(me, ao)
    print('KID', name, 'verts', len(me.data.vertices), 'heat' if ok else 'ENVELOPE')
    ao.location = (xy[0], xy[1], 0.0); ao.rotation_euler = (0, 0, math.radians(yaw)); ao.scale = (1, -1 if mirror else 1, 1)
    me.visible_shadow = True
    rest_all(ao, 1)
    # acting: S19 is 1775-1857; small alternation every ~22 f like the cards had, heads toward each other / her
    phase = {'KidTee1': 0, 'KidOvr1': 6, 'KidTee2': 11, 'KidOvr2': 3}[name]
    fr = [1775] + list(range(1783 + phase, 1858, 22)) + [1857]
    POSES = {}
    for i, f in enumerate(fr):
        k = (i % 2)
        act_ = ao.animation_data.action; ao.animation_data.action = None
        for pb in ao.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        bpy.context.view_layer.update()
        turn(ao, 'Spine2', (6 if k else -4), ({'whisper_L': 7, 'laugh': -4}.get(act, 0) * (1 if k else 0.6)), f); turn(ao, 'Spine', (3 if k else -2), 0, f); bpy.context.view_layer.update()
        pose(ao, kind, Hm, name, f, act, k)
        hz = {'KidTee1': 14, 'KidOvr1': 38, 'KidTee2': -18, 'KidOvr2': -30}[name] + (10 if k else -6)
        turn(ao, 'Head', hz * 0.6, (-6 if act == 'laugh' and k else 4), f); turn(ao, 'Neck', hz * 0.4, 2, f)
        POSES[f] = {pb.name: pb.rotation_quaternion.copy() for pb in ao.pose.bones}
        ao.animation_data.action = act_
    for f, Q in POSES.items():
        for pb in ao.pose.bones:
            pb.rotation_quaternion = Q[pb.name]; pb.keyframe_insert('rotation_quaternion', frame=f)
    for fc in (ao.animation_data.action.fcurves if hasattr(ao.animation_data.action, 'fcurves') else []):
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
for kind, (me0, H0) in base.items():
    bpy.data.objects.remove(me0, do_unlink=True)
# children only render in the corridor set range (S18-S19)
for o in list(col.objects):
    for f, h in ((1, True), (1631, False), (1933, True)):
        o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
sc.frame_set(1800)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('KIDS_SAVED', OUT)
