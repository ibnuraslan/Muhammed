# v202 (director review): break the 9 s Set C cross-section (f1411-1941) into beats of 2 s or less, with hard cuts to two OR reaction shots.
#  C1 1411-1530 | A: MAIN profile CU + knife, slow push 1531-1650 | C2 1651-1770 | B: team + boom monitor (cross-section) 1771-1840 | C3 1841-1941
import bpy, sys
from mathutils import Vector as V, Quaternion as Q
sc = bpy.context.scene; cam = bpy.data.objects['FilmCam']; a = cam.animation_data.action
fcs = [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
E = V((-0.044, 0.825, 1.16))   # MAIN's knife eye (Knife_HeadPivot) during Set C time
SHOTS = [  # (a, b, loc0, loc1, tgt0, tgt1, lens, fstop)
    (1531, 1650, E + V((-0.45, -0.30, 0.30)), E + V((-0.37, -0.245, 0.255)), E, E + V((0, 0.01, 0.0)), 40, 8.0),
    (1771, 1840, V((-1.20, -0.90, 1.70)), V((-1.12, -0.85, 1.68)), V((0.18, 0.94, 1.55)), V((0.21, 0.94, 1.56)), 24, 8.0),
]
def ease(t): return t * t * (3 - 2 * t) * 0.5 + t * 0.5   # gentle ease, never stops
def pose(sh, f):
    a_, b_, l0, l1, t0, t1, ln, fs = sh; t = ease(min(max((f - a_) / (b_ + 0.5 - a_), 0), 1))
    l = l0.lerp(l1, t); tg = t0.lerp(t1, t); q = (tg - l).to_track_quat('-Z', 'Y')
    return {'location': list(l), 'rotation_quaternion': list(q), 'lens': [ln], 'dof.focus_distance': [(tg - l).length], 'dof.aperture_fstop': [fs]}
def key(fc, x, y, interp='LINEAR'):
    k = fc.keyframe_points.insert(x, y, options={'FAST'}); k.interpolation = interp; return k
for sh in SHOTS:
    a_, b_ = sh[0], sh[1]
    for fc in fcs:
        pre = {x: fc.evaluate(x) for x in (a_ - 1, a_ - 0.5)}; post = {x: fc.evaluate(x) for x in (b_ + 1, b_ + 1.5, b_ + 2)}
        for k in reversed(list(fc.keyframe_points)):
            if a_ - 1 - 1e-6 <= k.co.x <= b_ + 2 + 1e-6: fc.keyframe_points.remove(k, fast=True)
        key(fc, a_ - 1, pre[a_ - 1]); key(fc, a_ - 0.5, pre[a_ - 0.5], 'CONSTANT')   # hard cut, no blur smear
        prevq = None; f = a_
        while f <= b_ + 0.5 + 1e-6:
            p = pose(sh, f)
            name = fc.data_path.split('.')[-1] if fc.data_path.startswith('dof') else fc.data_path
            key_ = fc.data_path if fc.data_path in p else ('dof.' + name)
            key(fc, f, p[key_][fc.array_index], 'CONSTANT' if f >= b_ + 0.5 - 1e-6 else 'LINEAR'); f += 0.5
        for x, y in post.items(): key(fc, x, y)
        fc.update()
print('PATCHED', [(s[0], s[1]) for s in SHOTS])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], compress=True)
