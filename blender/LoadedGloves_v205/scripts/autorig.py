"""Supporting-cast auto rig (C33): Tripo GLB -> merged + decimated mesh (faces +X like MAIN), Mixamo-named skeleton fitted
from MAIN's template (slab-centroid joint refinement), bone rolls aligned to MAIN's, bone-heat weights.
blender -b --python autorig.py -- in.glb out.blend PREFIX HEIGHT main_bones.json"""
import bpy, bmesh, sys, json, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P, HT, TPL = a[0], a[1], a[2], float(a[3]), a[4]
T = json.load(open(TPL))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
ms = [o for o in bpy.data.objects if o.type == 'MESH']
ob = ms[0]
for o in bpy.data.objects:
    if o not in ms: bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
ob.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = ob.data
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(me); bm.free()
n0 = len(me.vertices)
d = ob.modifiers.new('Dec', 'DECIMATE'); d.ratio = min(1.0, 240000 / max(1, len(me.polygons)))
bpy.ops.object.modifier_apply(modifier='Dec')
# face +X (GLB front is already +X), real height, feet on z=0
co = np.array([v.co[:] for v in me.vertices])
S = HT / (co[:, 2].max() - co[:, 2].min())
M = Matrix.Scale(S, 4) @ Matrix.Translation((0, 0, -co[:, 2].min()))
me.transform(M)
co = np.array([v.co[:] for v in me.vertices])
cxy = (co[:, :2].min(0) + co[:, :2].max(0)) / 2
me.transform(Matrix.Translation((-cxy[0], -cxy[1], 0)))
co = np.array([v.co[:] for v in me.vertices])
ob.name = P + '_Body'; me.name = P + '_Body'
print('MESH', n0, '->', len(me.vertices), 'scale', S, 'bbox', co.min(0), co.max(0))
H = co[:, 2].max(); s = H / 1.78

def slab(z, w=0.012): return co[np.abs(co[:, 2] - z) < w]
def centre(z):
    v = slab(z);
    if len(v) == 0: return None
    cy = np.median(v[:, 1]); vv = v[np.abs(v[:, 1] - cy) < 0.06]
    return np.array([(vv[:, 0].min() + vv[:, 0].max()) / 2, cy])
def outer(z, side, gap=0.012, w=0.012):
    v = slab(z, w); v = v[v[:, 1] * side > 0.02]
    if len(v) < 10: return None
    o = np.argsort(-side * v[:, 1]); ys = side * v[o, 1]
    cut = len(ys)
    for i in range(1, len(ys)):
        if ys[i - 1] - ys[i] > gap: cut = i; break
    if cut == len(ys) or cut < 8: return None
    c = v[o[:cut]]
    return np.array([(c[:, 0].min() + c[:, 0].max()) / 2, (c[:, 1].min() + c[:, 1].max()) / 2, z])

J = {}   # new heads/tails
def tp(name, k='h'): return np.array(T[name][k]) * s
KEEP = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']
for sd in ('Left', 'Right'):
    KEEP += [sd + x for x in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
    KEEP += [sd + 'Hand' + f + str(i) for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky') for i in (1, 2, 3)]
for b in KEEP: J[b] = [tp(b, 'h'), tp(b, 't')]
# spine column: x,y from slab centres at template z
for b in ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']:
    for k in (0, 1):
        z = J[b][k][2]; c = centre(min(z, H - 0.03))
        if c is not None: J[b][k][0], J[b][k][1] = c[0] + (0.0 if b != 'Head' else 0.0), c[1]
J['Head'][1][2] = H
for sd, sg in (('Left', 1), ('Right', -1)):
    J[sd + 'Arm'][0] = np.array([J['Spine2'][1][0] - 0.02, J[sd + 'Arm'][0][1], J[sd + 'Arm'][0][2]])
    el = outer(J[sd + 'ForeArm'][0][2], sg); wr = outer(J[sd + 'Hand'][0][2], sg)
    print(sd, 'elbow', el, 'wrist', wr)
    if wr is not None: J[sd + 'Hand'][0] = wr
    if el is None:   # sleeve touches the torso: elbow on the shoulder->wrist line at the template fraction, bowed 1 cm back
        sh = J[sd + 'Arm'][0]; wv = J[sd + 'Hand'][0]; tf = (tp(sd + 'Arm')[2] - tp(sd + 'ForeArm')[2]) / max(1e-6, tp(sd + 'Arm')[2] - tp(sd + 'Hand')[2])
        el = sh + tf * (wv - sh) + np.array([-0.01, 0, 0])
    J[sd + 'ForeArm'][0] = el
    # fingertip: lowest vertex of the outer cluster below the wrist
    w0 = J[sd + 'Hand'][0]
    v = co[(np.linalg.norm(co[:, :2] - w0[:2], axis=1) < 0.09) & (co[:, 2] < w0[2]) & (co[:, 2] > w0[2] - 0.25) & (co[:, 1] * sg > abs(w0[1]) - 0.06)]
    tip = v[np.argmin(v[:, 2])] if len(v) else tp(sd + 'HandMiddle3', 't')
    # shoulder joint: keep template z, y at the outer torso edge minus 0.05
    J[sd + 'Arm'][0] = np.array([J['Spine2'][1][0] - 0.02, J[sd + 'Arm'][0][1], J[sd + 'Arm'][0][2]])
    J[sd + 'Shoulder'][1] = J[sd + 'Arm'][0]; J[sd + 'Arm'][1] = J[sd + 'ForeArm'][0]; J[sd + 'ForeArm'][1] = J[sd + 'Hand'][0]
    # hand + fingers: similarity transform template hand -> new hand
    tw = tp(sd + 'Hand'); tt = tp(sd + 'HandMiddle3', 't')
    q = Vector(tt - tw).rotation_difference(Vector(tip - w0)); k = np.linalg.norm(tip - w0) / max(1e-6, np.linalg.norm(tt - tw))
    R = np.array(q.to_matrix())
    for b in [x for x in KEEP if x.startswith(sd + 'Hand')]:
        for i, kk in enumerate(('h', 't')):
            J[b][i] = w0 + k * R @ (tp(b, kk) - tw)
    J[sd + 'ForeArm'][1] = J[sd + 'Hand'][0]
    # legs: knee + ankle centroids of the leg on this side
    for b, kk in ((sd + 'Leg', 0), (sd + 'Foot', 0)):
        z = J[b][kk][2]; vv = slab(z); vv = vv[vv[:, 1] * sg > 0.0]
        if len(vv) > 10: J[b][0][0] = (vv[:, 0].min() + vv[:, 0].max()) / 2; J[b][0][1] = np.median(vv[:, 1])
    J[sd + 'UpLeg'][1] = J[sd + 'Leg'][0]; J[sd + 'Leg'][1] = J[sd + 'Foot'][0]
    ft = J[sd + 'Foot'][0]; vv = co[(co[:, 2] < 0.12) & (co[:, 1] * sg > 0)]
    toe = vv[np.argmax(vv[:, 0])] if len(vv) else tp(sd + 'ToeBase', 't')
    J[sd + 'Foot'][1] = np.array([ft[0] + 0.6 * (toe[0] - ft[0]), ft[1] + 0.6 * (toe[1] - ft[1]), 0.04])
    J[sd + 'ToeBase'][0] = J[sd + 'Foot'][1]; J[sd + 'ToeBase'][1] = np.array([toe[0], toe[1], 0.03])
J['Hips'][1] = J['Spine'][0]
# armature
arm = bpy.data.armatures.new(P + '_Rig'); rig = bpy.data.objects.new(P + '_Rig', arm); bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
E = {}
for b in KEEP:
    e = arm.edit_bones.new('mixamorig:' + b); e.head = Vector(J[b][0]); e.tail = Vector(J[b][1])
    if (e.tail - e.head).length < 0.005: e.tail = e.head + Vector((0, 0, 0.02))
    e.align_roll(Vector(T[b]['z'])); E[b] = e
for b in KEEP:
    p = T[b]['p']
    if p and p.replace('mixamorig:', '') in E: E[b].parent = E[p.replace('mixamorig:', '')]
bpy.ops.object.mode_set(mode='OBJECT')
ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
w = np.zeros(len(me.vertices))
for v in me.vertices: w[v.index] = sum(g.weight for g in v.groups)
print('UNWEIGHTED', int((w < 1e-4).sum()), 'of', len(w))
cs = ob.modifiers.new('CorrectiveSmooth', 'CORRECTIVE_SMOOTH'); cs.iterations = 4; cs.smooth_type = 'LENGTH_WEIGHTED'; cs.rest_source = 'ORCO'
col = bpy.data.collections.new(P); bpy.context.scene.collection.children.link(col)
for o in (rig, ob):
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o)
for m in me.materials: m.name = P + '_Mat'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('RIG_SAVED', OUT)
