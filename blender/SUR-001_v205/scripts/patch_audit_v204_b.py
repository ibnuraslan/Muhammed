"""v204 director full audit (Dec 28), part B. Applied after patch_audit_v204.py, final film frames (60 fps).
 4  No full-screen diagram over 1 s: f1351-1968 is now the OR, OLDER turned to the boom monitor (which shows the cross-section),
    the camera moving, with three full-screen inserts of <= 1 s:
      1351-1505 OR wide        'because even the slightest movement could slice'
      1506-1560 insert         the artery, outline glowing on 'the artery open'
      1561-1705 OR over OLDER's shoulder onto the monitor   'inside his skull, so surgeons removed'
      1706-1765 insert         the bone flap, outline glowing on 'part of his skull'
      1766-1968 OR wide        'around the blade, giving them access... beside it' (monitor shows the opened skull)
      1880-1938 insert         the artery, outline glowing on 'the blood vessels beside it'
 8  Ending: the patient keeps moving his arms and legs to the last frame; the camera pulls back and rises from the feet
    close-up (f3578-3745) so the whole body is in frame.
usage: blender -b --factory-startup IN.blend --python patch_audit_v204_b.py -- OUT.blend"""
import bpy, sys, math
from mathutils import Vector as V, Quaternion as Q
OUT = sys.argv[-1]; D = bpy.data; sc = bpy.context.scene
def fcs_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    return [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
cam = sc.camera; CF = fcs_of(cam)
def chan(fc): return (fc.data_path, fc.array_index)
ORIG = {chan(fc): [(k.co.x, k.co.y) for k in fc.keyframe_points] for fc in CF}
def orig_eval(ch, x):
    ks = ORIG[ch]
    if x <= ks[0][0]: return ks[0][1]
    for (x0, y0), (x1, y1) in zip(ks, ks[1:]):
        if x0 <= x <= x1: return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ks[-1][1]
def orig_pose(x):
    return {ch: orig_eval(ch, x) for ch in ORIG}
def look_pose(l, t, lens, fs=8.0):
    l = V(l); t = V(t); q = (t - l).to_track_quat('-Z', 'Y')
    p = {}
    for (dp, i) in ORIG:
        if dp == 'location': p[(dp, i)] = l[i]
        elif dp == 'rotation_quaternion': p[(dp, i)] = q[i]
        elif dp == 'lens': p[(dp, i)] = lens
        elif dp.endswith('focus_distance'): p[(dp, i)] = (t - l).length
        elif dp.endswith('aperture_fstop'): p[(dp, i)] = fs
    return p
def ease(u): return u * u * (3 - 2 * u) * 0.5 + u * 0.5
def lerp_look(a, b, l0, l1, t0, t1, lens):
    return lambda f: look_pose(V(l0).lerp(V(l1), ease(min(max((f - a) / (b - a), 0), 1))), V(t0).lerp(V(t1), ease(min(max((f - a) / (b - a), 0), 1))), lens)
def set_segment(a, b, posef, cut_in=True, cut_out=True):
    """replace the camera over [a, b] with posef(frame) keys every 0.5 f; hard cuts get CONSTANT keys (no blur smear)."""
    for fc in CF:
        ch = chan(fc)
        pre = {x: fc.evaluate(x) for x in (a - 1, a - 0.5)}; post = {x: fc.evaluate(x) for x in (b + 1, b + 1.5, b + 2)}
        for k in reversed(list(fc.keyframe_points)):
            if a - 1 - 1e-6 <= k.co.x <= b + 2 + 1e-6: fc.keyframe_points.remove(k, fast=True)
        for x, y in pre.items():
            kp = fc.keyframe_points.insert(x, y, options={'FAST'}); kp.interpolation = 'CONSTANT' if (cut_in and x == a - 0.5) else 'LINEAR'
        f = a; prevq = None
        while f <= b + 0.5 + 1e-6:
            kp = fc.keyframe_points.insert(f, posef(f)[ch], options={'FAST'})
            kp.interpolation = 'CONSTANT' if (cut_out and f >= b + 0.5 - 1e-6) else 'LINEAR'; f += 0.5
        for x, y in post.items():
            kp = fc.keyframe_points.insert(x, y, options={'FAST'}); kp.interpolation = 'LINEAR'
        fc.update()
def fix_quat_signs():
    qf = sorted([fc for fc in CF if fc.data_path == 'rotation_quaternion'], key=lambda f: f.array_index)
    pts = [list(fc.keyframe_points) for fc in qf]; prev = None
    for i in range(len(pts[0])):
        q = Q([pts[c][i].co.y for c in range(4)])
        if prev is not None and q.dot(prev) < 0:
            for c in range(4): pts[c][i].co.y = -pts[c][i].co.y
            q.negate()
        prev = q
    for fc in qf: fc.update()

MON = V((1.02, 0.78, 1.70))                                        # boom monitor screen centre
WIDE_T0, WIDE_T1 = V((0.18, 0.94, 1.55)), V((0.24, 0.92, 1.58))
OTS_L0, OTS_L1, OTS_T = V((-0.90, 1.48, 1.80)), V((-0.82, 1.36, 1.74)), V((0.95, 0.80, 1.62))
INS1 = lambda f: orig_pose(1460 + (f - 1506))                       # replay the C1 cross-section camera (artery + knife in view)
INS3 = lambda f: orig_pose(1470 + (f - 1880) * 0.9)
orig_c2 = {f2: orig_pose(f2) for f2 in [x * 0.5 for x in range(2 * 1705, 2 * 1768)]}
INS2 = lambda f: orig_c2[round(f * 2) / 2]                          # the C2 cross-section camera as it was (flap in view)
WIDE_A = lerp_look(1351, 1505, (-1.38, -0.68, 1.76), (-1.22, -0.86, 1.70), WIDE_T0, WIDE_T1, 24)
OTS = lerp_look(1561, 1705, OTS_L0, OTS_L1, OTS_T, OTS_T + V((0, 0, 0.03)), 32)
WIDE_C = lerp_look(1766, 1968, (-1.25, -0.93, 1.72), (-1.02, -0.78, 1.66), WIDE_T0, WIDE_T1, 24)
set_segment(1351, 1505, WIDE_A)
set_segment(1506, 1560, INS1)
set_segment(1561, 1705, OTS)
set_segment(1706, 1765, INS2)
set_segment(1766, 1879, WIDE_C)
set_segment(1880, 1938, INS3)
set_segment(1939, 1968, WIDE_C)
print('CAM item4 done')

# the monitor switches to the opened-skull still when the flap insert has played (was f1940)
bm = D.objects['BoomMon_Screen'].active_material
for fc in fcs_of(bm.node_tree):
    for k in fc.keyframe_points:
        if abs(k.co.x - 1940) < 0.6 and ('portal_in' in fc.data_path or 'portal_out' in fc.data_path): k.co.x = 1766; k.handle_left.x = k.handle_right.x = 1766
    fc.update()
# the artery outline in insert 1 lasts the whole insert ('the artery open' 25.18-25.46 s)
ng = sc.compositing_node_group; a4 = ng.nodes['GLOW_AMT_4'].outputs[0]
for fc in fcs_of(ng):
    if 'GLOW_AMT_4' in fc.data_path:
        for k in reversed(list(fc.keyframe_points)):
            if 1490 <= k.co.x <= 1570: fc.keyframe_points.remove(k)
for f, v in ((1500, 0.0), (1516, 1.0), (1546, 1.0), (1561, 0.0)): a4.default_value = v; a4.keyframe_insert('default_value', frame=f)

# OLDER turns to the boom monitor while the doctors study the cross-section, scanning it a little
OR_ = D.objects['Older_Rig']
tg = D.objects.new('A_BoomMonLook', None); sc.collection.objects.link(tg); tg.empty_display_size = 0.05
for f, dz, dx in ((1351, 0.0, 0.0), (1480, 0.10, 0.0), (1600, -0.08, 0.04), (1720, 0.05, -0.03), (1850, -0.10, 0.0), (1968, 0.0, 0.0)):
    tg.location = MON + V((dx, 0, dz)); tg.keyframe_insert('location', frame=f)
c = OR_.pose.bones['mixamorig:Head'].constraints.new('TRACK_TO'); c.name = 'LookBoomMonitor'; c.target = tg; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
for f, v in ((1, 0.0), (1340, 0.0), (1372, 0.85), (1955, 0.85), (1985, 0.0)): c.influence = v; c.keyframe_insert('influence', frame=f)

# ---- 8. ending: arms and legs keep moving to the last frame
MR = D.objects['Main_Rig']
ARM_OBJ = [D.objects[n] for n in ('M_IKT_L', 'M_IKT_R', 'M_IKP_L', 'M_IKP_R')]
def copy_keys(idb, pred, src0, src1, off):
    n = 0
    for fc in fcs_of(idb):
        if not pred(fc): continue
        src = [(k.co.x, k.co.y, k.interpolation) for k in fc.keyframe_points if src0 - 0.01 <= k.co.x <= src1 + 0.01]
        for x, y, it in src:
            kp = fc.keyframe_points.insert(x + off, y, options={'FAST'}); kp.interpolation = it; n += 1
        fc.update()
    return n
arm_b = lambda fc: any(s in fc.data_path for s in ('Hand', 'ForeArm'))
leg_b = lambda fc: any(s in fc.data_path for s in ('UpLeg"', 'Leg"', 'Foot"'))
for off in (115, 185):                                              # arm raises (+fingers) again at 3620-3668 and 3690-3738
    for o in ARM_OBJ: copy_keys(o, lambda fc: True, 3505, 3553, off)
    copy_keys(MR, arm_b, 3505, 3553, off)
for off in (120, 168):                                              # leg kicks again at 3664-3698 and 3712-3746
    copy_keys(MR, leg_b, 3544, 3578, off)
# camera: from the feet close-up, pull back and rise so the whole body (arms + legs) is in frame to the end
W = V((20.0, 0.0, 0.0))
p0 = orig_pose(3578); l0 = V([p0[('location', i)] for i in range(3)])
q0 = Q([p0[('rotation_quaternion', i)] for i in range(4)]); t0 = l0 + (q0 @ V((0, 0, -1))) * p0[[ch for ch in ORIG if ch[0].endswith('focus_distance')][0]]
END_L, END_T = V((22.55, 4.75, 2.25)), V((20.70, 6.10, 0.92))
def tail(f):
    u = ease(min(max((f - 3578) / (3745 - 3578), 0), 1))
    return look_pose(l0.lerp(END_L, u), t0.lerp(END_T, u), p0[('lens', 0)] + (24 - p0[('lens', 0)]) * u)
set_segment(3578, 3746, tail, cut_in=False, cut_out=False)
fix_quat_signs()
print('CAM item8 done')
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('AUDIT_B_DONE')
