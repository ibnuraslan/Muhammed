"""v205: director final review of v204 (FAIL, close). Applied to the v204 file. Film frames (60 fps).
 1  5.75-8.75 s 'the man kept talking' (f346-526): the camera no longer pulls out to a wide; it holds a medium shot
    (head to waist, 40 mm, ~0.95 -> 0.85 m) on the same orbit, so his mouth (visemes were already keyed 4.6-10 s),
    eye movement, blinks, small head turns and a right-hand gesture read.
 2  22.5-25.0 s (f1351-1500) and 29.5-31.25 s (f1766-1879): OLDER acts. WIDE_A: he leans in over the patient's head,
    his right hand hovers above the knife handle, his eyes on the knife, then back to the monitor. WIDE_C: he points
    at the boom monitor (explaining the cross-section), then leans in and his hand goes to hover over the knife,
    flowing into the grasp the original animation starts at f1938.
 3  37.75-39.75 s macro (f2246-2392): was 120 mm at 0.55 m, a 16 cm frame filled by the nose. Now 60 mm at 0.50 m
    (about 30 cm frame: whole face, eye pad, knife), same camera orientation and roll.
usage: blender -b --factory-startup IN.blend --python patch_v205.py -- OUT.blend"""
import bpy, sys, os, math, random
from mathutils import Vector as V, Quaternion as Q
D = bpy.data; sc = bpy.context.scene
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_audit_v204_b.py')).read()
exec(src[src.index('def fcs_of'):src.index('MON = V(')])          # fcs_of, CF, chan, ORIG, orig_eval, ...
def smooth(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)

# ---------------------------------------------------------------- camera re-distance (items 1 and 3)
CH = ('location', 'rotation_quaternion', 'lens', 'dof.focus_distance')
def orig_cam(f):
    L = V([orig_eval(('location', i), f) for i in range(3)]); q = Q([orig_eval(('rotation_quaternion', i), f) for i in range(4)]).normalized()
    return L, q, orig_eval(('lens', 0), f), orig_eval(('dof.focus_distance', 0), f)
def write_cam(a, b, posef):
    """replace every camera key in [a, b] (location, rotation, lens, focus) with posef(f) -> (L, q, lens, fd) every 0.5 f."""
    poses = []; f = a; prev = None
    while f <= b + 1e-6:
        L, q, l, d = posef(f)
        if prev is not None and q.dot(prev) < 0: q = -q
        prev = q; poses.append((f, L, q, l, d)); f += 0.5
    for fc in CF:
        dp, i = chan(fc)
        if dp not in CH: continue
        for k in reversed(list(fc.keyframe_points)):
            if a - 1e-6 <= k.co.x <= b + 1e-6: fc.keyframe_points.remove(k, fast=True)
        for (f, L, q, l, d) in poses:
            y = L[i] if dp == 'location' else q[i] if dp == 'rotation_quaternion' else l if dp == 'lens' else d
            kp = fc.keyframe_points.insert(f, y, options={'FAST'}); kp.interpolation = 'LINEAR'
        fc.update()
def look(L, T):
    return (V(T) - V(L)).to_track_quat('-Z', 'Y')
# 1: a steady medium shot from the side of his close-ups (face, chest, gesturing hand), blended in/out of the original move
def shot1(f):
    u = smooth((f - 346) / 180.0)
    Ln = V((-0.80, 0.04, 1.82)).lerp(V((-0.70, 0.12, 1.77)), u); Tn = V((-0.07, 0.46, 1.30)).lerp(V((-0.04, 0.50, 1.34)), u)
    qn = look(Ln, Tn); ln = 42.0; dn = (Tn - Ln).length
    L, q, l, d = orig_cam(f); w = smooth((f - 328) / 18.0) * smooth((548 - f) / 22.0)
    return L.lerp(Ln, w), q.slerp(qn, w), l + (ln - l) * w, d + (dn - d) * w
write_cam(328, 548, shot1)
# 3: macro at 60 mm: same orientation and roll and aim point, camera further back
def shot3(f):
    L, q, l, d = orig_cam(f); w = smooth((l - 40.0) / 70.0)
    fwd = q @ V((0, 0, -1)); T = L + fwd * d; d2 = d + (0.50 - d) * w
    return T - fwd * d2, q, l + (60.0 - l) * w, d2
write_cam(2244, 2393, shot3)
print('CAM done')

# ---------------------------------------------------------------- 1: MAIN talks (gesture, head, eyes, blinks)
MR = D.objects['Main_Rig']; MB = D.objects['Main_Body']
def key_obj_loc(o, pts):
    for f, p in pts: o.location = p; o.keyframe_insert('location', frame=f)
def clear_keys(idb, dp_pred, a, b):
    for fc in fcs_of(idb):
        if dp_pred(fc.data_path):
            for k in reversed(list(fc.keyframe_points)):
                if a < k.co.x < b: fc.keyframe_points.remove(k)
            fc.update()
def to_local(o, p):
    return (o.parent.matrix_world @ o.matrix_parent_inverse).inverted() @ p if o.parent else V(p)
def key_world(o, pts):
    for f, p in pts: o.location = to_local(o, V(p)); o.keyframe_insert('location', frame=f)
tr = D.objects['M_IKT_R']; sc.frame_set(350); r0 = tr.matrix_world.translation.copy(); sc.frame_set(540); r1 = tr.matrix_world.translation.copy()
clear_keys(tr, lambda dp: dp == 'location', 349, 541)
# right hand comes up in front of his chest (shoulder ~(-0.18, 0.54, 1.32), table tilted ~45 deg) and gestures
H = V((-0.29, 0.42, 1.39))
key_world(tr, [(350, r0), (386, H + V((0.02, -0.04, -0.04))), (410, H), (434, H + V((-0.04, 0.03, 0.03))),
               (458, H + V((0.01, -0.02, -0.02))), (482, H + V((-0.05, 0.04, 0.04))), (506, H + V((0.0, -0.01, 0.0))), (540, r1)])
# head: small turns while talking (re-use the LookAround Track To and its empty, which is unused before 55 s)
sc.frame_set(400); hd = MR.matrix_world @ MR.pose.bones['mixamorig:Head'].head
la = D.objects['A_MainLook']; c = MR.pose.bones['mixamorig:Head'].constraints['LookAround']
sc.frame_set(3301); la0 = la.location.copy()
key_world(la, [(350, hd + V((-0.30, -0.25, 0.30))), (400, hd + V((-0.42, -0.10, 0.28))), (450, hd + V((-0.22, -0.32, 0.33))),
                 (500, hd + V((-0.40, -0.18, 0.30))), (545, hd + V((-0.30, -0.25, 0.30))), (3200, la0)])
for f, v in ((340, 0.0), (372, 0.30), (520, 0.30), (548, 0.0)): c.influence = v; c.keyframe_insert('influence', frame=f)
# eyes: saccades (both eye bones; the right one is under the pad)
for bn in ('mixamorig:LeftEye', 'mixamorig:RightEye'):
    pb = MR.pose.bones[bn]; rnd = random.Random(205)
    for f, (yaw, pitch) in ((346, (0, 0)), (372, (-0.18, 0.05)), (398, (0.10, 0.02)), (426, (-0.12, -0.04)),
                            (452, (0.14, 0.04)), (480, (-0.08, 0.0)), (508, (0.12, 0.03)), (540, (0, 0))):
        pb.rotation_quaternion = Q((1, 0, 0), pitch) @ Q((0, 0, 1), yaw); pb.keyframe_insert('rotation_quaternion', frame=f)
        if f not in (346, 540):            # hold a saccade target for a few frames, then jump
            pb.keyframe_insert('rotation_quaternion', frame=f + 16)
# blinks
kb = MB.data.shape_keys.key_blocks
for f0 in (366, 430, 497):
    for n in ('blink_L', 'blink_R'):
        k = kb[n]; sc.frame_set(f0); base = k.value
        if base > 0.2: continue
        for df, v in ((0, base), (4, 1.0), (9, base)): k.value = v; k.keyframe_insert('value', frame=f0 + df)
print('MAIN done')

# ---------------------------------------------------------------- 2: OLDER acts in the OR wides
OR_ = D.objects['Older_Rig']; ot = D.objects['O_IKT_L']; op = D.objects['O_IKP_L']   # his LEFT arm faces the camera
KN = V((-0.045, 0.824, 1.163))                                      # knife origin (in the eye); handle rises above
sc.frame_set(1360); rest_t = ot.matrix_world.translation.copy(); rest_p = op.matrix_world.translation.copy()
clear_keys(ot, lambda dp: dp == 'location', 1348, 1937); clear_keys(op, lambda dp: dp == 'location', 1348, 1937)
SH = V((-0.32, 1.245, 1.376))                                       # left shoulder
HOV = V((-0.07, 0.90, 1.31)); HOV2 = V((-0.06, 0.89, 1.28))         # palm hovering over the knife handle
MON = V((1.02, 0.78, 1.70)); PNT = SH + (MON - SH).normalized() * 0.52   # pointing at the boom monitor
POLE = V((-0.70, 1.45, 0.95))
key_world(ot, [(1348, rest_t), (1384, rest_t), (1418, HOV), (1440, HOV2), (1462, HOV), (1500, rest_t),
               (1770, rest_t), (1796, PNT), (1812, PNT + V((0.0, 0.02, -0.04))), (1830, PNT), (1852, HOV), (1872, HOV2), (1900, HOV), (1925, rest_t), (1937, rest_t)])
key_world(op, [(1348, rest_p), (1384, rest_p), (1418, POLE), (1462, POLE), (1500, rest_p),
               (1770, rest_p), (1796, POLE), (1900, POLE), (1925, rest_p), (1937, rest_p)])
# lean in (Damped Track on Spine2 to an empty over the patient's head)
le = D.objects.new('A_ORLean', None); sc.collection.objects.link(le); le.location = V((-0.05, 0.86, 0.95)); le.empty_display_size = 0.05
cl = OR_.pose.bones['mixamorig:Spine2'].constraints.new('DAMPED_TRACK'); cl.name = 'LeanOR'; cl.target = le; cl.track_axis = 'TRACK_Y'
for f, v in ((1, 0.0), (1384, 0.0), (1420, 0.25), (1462, 0.25), (1500, 0.0), (1826, 0.0), (1856, 0.25), (1937, 0.25), (1960, 0.0)):
    cl.influence = v; cl.keyframe_insert('influence', frame=f)
# eyes on the knife while his hand hovers (after LookBoomMonitor in the stack, so it wins while on)
ke = D.objects.new('A_KnifeLook', None); sc.collection.objects.link(ke); ke.location = KN + V((0, 0, 0.10)); ke.empty_display_size = 0.05
ck = OR_.pose.bones['mixamorig:Head'].constraints.new('TRACK_TO'); ck.name = 'LookKnife'; ck.target = ke; ck.track_axis = 'TRACK_Z'; ck.up_axis = 'UP_Y'
for f, v in ((1, 0.0), (1392, 0.0), (1414, 0.90), (1466, 0.90), (1492, 0.0), (1840, 0.0), (1860, 0.90), (1937, 0.90), (1950, 0.0)):
    ck.influence = v; ck.keyframe_insert('influence', frame=f)
print('OLDER done')
fix_quat_signs()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], compress=True); print('V205_DONE')
