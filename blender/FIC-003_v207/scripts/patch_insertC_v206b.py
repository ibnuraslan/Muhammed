import bpy, sys, math, os
from mathutils import Vector, Quaternion, Matrix
from bpy_extras import anim_utils
from mathutils import Vector, Quaternion, Matrix
from bpy_extras import anim_utils
A = sys.argv[sys.argv.index('--') + 1:]; OUT, TEX = A[0], A[1]
sc = bpy.context.scene; OB = bpy.data.objects; cam = sc.camera; arm = OB['Main_Rig']
HB = arm.pose.bones['mixamorig:Head']; Z = Vector((0, 0, 1)); FEND = 3144
def cbag(idb):
    ad = idb.animation_data; return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
CF = {(f.data_path, f.array_index): f for f in cbag(cam).fcurves}
DF = {f.data_path: f for f in cbag(cam.data).fcurves}
FCS = [CF[('location', i)] for i in range(3)] + [CF[('rotation_quaternion', i)] for i in range(4)] + \
      [DF['lens'], DF['dof.focus_distance'], DF['dof.aperture_fstop']]
OLD = {f: [fc.evaluate(f) for fc in FCS] for f in range(1, FEND + 1)}          # snapshot of the v205 camera
def eye(f):
    sc.frame_set(f); return arm.matrix_world @ ((HB.head + HB.tail) / 2)
def look(loc, tgt):
    return (tgt - loc).to_track_quat('-Z', 'Y')
def vals(loc, tgt, lens, fstop, focus=None):
    q = look(loc, tgt); return [loc.x, loc.y, loc.z, q.w, q.x, q.y, q.z, lens, focus or (tgt - loc).length, fstop]
def blend(v0, v1, s):           # s: 0 -> v0, 1 -> v1 (slerp the quaternion)
    q0 = Quaternion(v0[3:7]); q1 = Quaternion(v1[3:7])
    if q0.dot(q1) < 0: q1 = -q1
    q = q0.slerp(q1, s); out = [a + (b - a) * s for a, b in zip(v0, v1)]; out[3:7] = [q.w, q.x, q.y, q.z]; return out
def write_shot(a, b, fn, label):
    """Replace camera frames a..b with fn(f) -> 10 values; hard cuts on both sides with motion-blur holds."""
    new = {f: fn(f) for f in range(a, b + 1)}
    prevq = None
    for f in range(a, b + 1):                                     # quaternion sign continuity
        q = Quaternion(new[f][3:7])
        if prevq is not None and q.dot(prevq) < 0: new[f][3:7] = [-x for x in new[f][3:7]]
        prevq = Quaternion(new[f][3:7])
    after = OLD.get(b + 1)
    for i, fc in enumerate(FCS):
        for k in [k for k in fc.keyframe_points if a - 1 < k.co.x < b + 1][::-1]: fc.keyframe_points.remove(k)
        kp = fc.keyframe_points.insert(a - 1, OLD[a - 1][i], options={'FAST'}); kp.interpolation = 'CONSTANT'
        kp = fc.keyframe_points.insert(a - 0.45, new[a][i], options={'FAST'}); kp.interpolation = 'LINEAR'
        for f in range(a, b + 1):
            kp = fc.keyframe_points.insert(f, new[f][i], options={'FAST'}); kp.interpolation = 'CONSTANT' if f == b else 'LINEAR'
        if after is not None:
            kp = fc.keyframe_points.insert(b + 0.55, after[i], options={'FAST'}); kp.interpolation = 'LINEAR'
            if not any(abs(k.co.x - (b + 1)) < 1e-3 for k in fc.keyframe_points):
                fc.keyframe_points.insert(b + 1, after[i], options={'FAST'}).interpolation = 'LINEAR'
LOTE_H = Vector((93.5, 36.0, 19.0))
def ots(f, tgt, back=0.65, side=0.30, up=0.10, lens=32, fs=8.0):
    e = eye(f); g = (tgt - e).normalized(); r = g.cross(Z).normalized()
    return vals(e - g * back + r * side + Z * up, tgt, lens, fs)
import os
V = os.environ.get('V', 'd')
P = {'d': (0.70, 0.22, 0.12, 2.0, 24), 'e': (0.80, 0.28, 0.20, 2.5, 26), 'f': (0.60, -0.25, 0.14, 2.0, 24)}[V]
def ots2(f):
    back, side, up, D, lens = P
    e = eye(f); g = (LOTE_H - e).normalized(); r = g.cross(Z).normalized()
    loc = e - g * back + r * side + Z * up
    return vals(loc, e + g * D, lens, 8.0, focus=(LOTE_H - loc).length)
write_shot(671, 710, ots2, 'ots C2 ' + V)
if OUT != '-': bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
