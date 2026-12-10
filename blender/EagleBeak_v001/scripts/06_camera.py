"""One continuous camera: keyed framings evaluated against the animated subjects, baked every 2 frames with
PCHIP (monotone) interpolation, Track-To-style level horizon, focus empty on the subject.
blender -b in.blend --python 06_camera.py -- out.blend"""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector, Matrix
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; D = bpy.data.objects
rig = D["Eagle"]; HB = rig.data.bones["head"].matrix_local.inverted()
FZ = 1.0; TZ = FZ + 0.88
def ev(f):
    if sc.frame_current != int(f): sc.frame_set(int(f))
def beak(f):  # front of the beak (stump front edge), world
    ev(f); return rig.matrix_world @ rig.pose.bones["head"].matrix @ HB @ Vector((0, -0.47, 0.07))
def tipp(f):
    ev(f); return rig.matrix_world @ rig.pose.bones["head"].matrix @ HB @ Vector((0, -0.515, 0.06))
def eye(f):
    ev(f); return rig.matrix_world @ rig.pose.bones["head"].matrix @ HB @ Vector((0.0, -0.41, 0.105))
def body(f):
    ev(f); return rig.matrix_world @ rig.pose.bones["spine"].matrix @ Vector((0, 0.13, 0))
def objp(name, off=(0, 0, 0)):
    return lambda f: (ev(f), D[name].matrix_world @ Vector(off))[1]
def rel(fn, off):
    return lambda f: fn(f) + Vector(off)
def fixed(*p):
    return lambda f: Vector(p)
ZT = 1.0275
WIN = Vector((0, 5.0, 2.62))
MON = (D['CAD_bg'].matrix_world.translation.copy() if 'CAD_bg' in D else Vector((0.6, 10.5, 1.98))); PRN = (D['Print_part'].matrix_world.translation.copy() if 'Print_part' in D else Vector((2.25, 10.6, 1.96)))
sc.frame_set(1); bpy.context.view_layer.update(); MON = D['CAD_bg'].matrix_world.translation.copy(); PRN = D['Print_part'].matrix_world.translation.copy() + Vector((0, 0, 0.025))
print('MON', MON, 'PRN', PRN)
# (frame, position, aim, focus, lens, fstop)
K = [
 # B1 bullet-time orbit around the beak tip, then the pull-back as she dives
 (1,   rel(tipp, (0.30, -0.16, 0.03)), tipp, tipp, 50, 11),
 (40,  rel(tipp, (0.22, -0.24, 0.04)), tipp, tipp, 50, 11),
 (70,  rel(tipp, (0.12, -0.29, 0.05)), tipp, tipp, 50, 11),
 (110, rel(tipp, (-0.02, -0.30, 0.06)), tipp, tipp, 50, 11),
 (140, rel(tipp, (-0.10, -0.32, 0.08)), beak, beak, 50, 11),
 (158, rel(beak, (0.42, -0.25, 0.30)), beak, beak, 40, 8),
 (180, rel(body, (1.1, -1.3, 0.8)), body, body, 35, 5.6),
 (210, rel(body, (-0.8, -2.2, 0.8)), body, body, 35, 5.6),
 (244, rel(body, (-1.0, -2.1, 0.25)), body, body, 35, 5.6),
 # B2 low over the water, landing, two failed bites, macro on the stump
 (280, fixed(-1.4, -2.4, 1.45), body, body, 35, 5.6),
 (310, fixed(-0.35, -1.75, ZT + 0.25), rel(body, (0, 0, 0.1)), body, 40, 5.6),
 (345, fixed(0.55, -1.05, ZT + 0.30), rel(beak, (0.02, 0, -0.05)), beak, 45, 8),
 (375, fixed(0.80, -0.62, ZT + 0.36), rel(beak, (0.0, 0, -0.04)), beak, 50, 11),
 (400, fixed(0.86, -0.66, ZT + 0.24), fixed(0.60, -0.05, ZT + 0.08), fixed(0.60, -0.05, ZT + 0.08), 50, 11),
 (430, fixed(0.55, -0.85, ZT + 0.40), rel(beak, (0, 0, -0.04)), beak, 45, 8),
 (465, fixed(0.78, -0.55, ZT + 0.38), rel(beak, (0, 0, -0.04)), beak, 50, 11),
 (492, fixed(0.95, -0.85, ZT + 0.30), fixed(0.45, -0.05, ZT + 0.22), fixed(0.55, -0.05, ZT + 0.12), 45, 8),
 (507, rel(beak, (0.28, -0.40, 0.06)), beak, beak, 45, 8),
 (525, rel(beak, (0.16, -0.20, 0.03)), beak, beak, 50, 11),
 (560, rel(beak, (0.05, -0.26, 0.04)), rel(beak, (-0.04, 0, 0.01)), eye, 50, 11),
 (594, fixed(0.25, -0.95, ZT + 0.75), rel(body, (0, 0, 0.25)), body, 35, 5.6),
 # B3 up over the rock, across the bank, through the open window; rescuer + towelled eagle; push to the putty macro
 (622, fixed(0.45, 0.6, 2.65), fixed(0, 5.0, 2.55), (lambda f: WIN), 30, 5.6),
 (646, fixed(0.15, 3.2, 2.66), fixed(0, 7.0, 2.35), fixed(0, 7.0, 2.35), 30, 5.6),
 (664, fixed(0.0, 4.75, 2.70), fixed(-0.1, 7.2, 2.45), fixed(-0.1, 7.2, 2.35), 30, 5.6),
 (680, fixed(-0.05, 5.55, 2.66), fixed(-0.15, 7.3, 2.35), fixed(-0.15, 7.3, 2.25), 32, 5.6),
 (712, fixed(-0.65, 6.0, 2.40), fixed(-0.15, 7.25, 2.25), fixed(-0.25, 7.2, 2.2), 35, 5.6),
 (750, fixed(-0.85, 6.35, 2.22), rel(beak, (0.05, 0.05, 0.02)), beak, 40, 8),
 (790, rel(beak, (-0.36, -0.42, 0.02)), rel(beak, (0, 0, 0.03)), beak, 50, 11),
 (819, rel(beak, (-0.26, -0.40, 0.02)), rel(beak, (0, 0, 0.03)), beak, 50, 11),
 # B4 mold reveal + laser (orbit), then rise toward the desk
 (870, rel(beak, (-0.12, -0.42, 0.10)), rel(beak, (0.04, 0.04, 0.06)), rel(beak, (0.04, 0.04, 0.06)), 45, 8),
 (930, rel(objp('Putty'), (0.16, -0.60, 0.10)), rel(objp('Putty'), (0.04, 0.05, 0.05)), objp('Putty'), 40, 8),
 (990, rel(objp('Putty'), (0.22, -0.58, 0.08)), rel(objp('Putty'), (0.04, 0.05, 0.05)), objp('Putty'), 40, 8),
 (1015, fixed(0.3, 6.55, 2.80), fixed(0.6, 10.62, 1.98), fixed(0.6, 10.62, 1.98), 35, 5.6),
 (1044, fixed(1.5, 6.70, 2.60), fixed(0.6, 10.62, 1.98), fixed(0.6, 10.62, 1.98), 35, 5.6),
 (1062, fixed(1.35, 8.6, 2.45), (lambda f: MON), (lambda f: MON), 35, 5.6),
 # B5 CAD screen push, whip to the printer, print growing
 (1080, (lambda f: MON + Vector((0.02, -0.72, 0.05))), (lambda f: MON), (lambda f: MON), 40, 5.6),
 (1125, (lambda f: MON + Vector((0.0, -0.42, 0.01))), (lambda f: MON), (lambda f: MON), 45, 8),
 (1138, fixed(1.55, 9.45, 2.15), (lambda f: PRN), (lambda f: PRN), 28, 5.6),
 (1150, (lambda f: PRN + Vector((-0.30, -0.40, 0.08))), (lambda f: PRN), (lambda f: PRN), 40, 8),
 (1190, (lambda f: PRN + Vector((-0.12, -0.24, 0.05))), (lambda f: PRN), (lambda f: PRN), 50, 11),
 (1235, (lambda f: PRN + Vector((-0.03, -0.20, 0.04))), (lambda f: PRN), (lambda f: PRN), 50, 11),
 (1269, (lambda f: PRN + Vector((0.06, -0.20, 0.05))), (lambda f: PRN), (lambda f: PRN), 50, 11),
 # transit back to the table around the rescuer (in front of the table, +X side)
 (1285, fixed(1.2, 6.4, 2.6), fixed(-0.1, 7.3, 2.2), fixed(-0.1, 7.3, 2.2), 30, 5.6),
 (1305, fixed(1.0, 6.35, 2.35), rel(beak, (0, 0, 0)), beak, 35, 5.6),
 # B6 pin macro (orbit slowly)
 (1340, rel(beak, (-0.12, -0.55, 0.14)), rel(beak, (0, 0.05, 0.06)), beak, 40, 11),
 (1420, rel(beak, (-0.22, -0.50, 0.12)), rel(beak, (0, 0.05, 0.05)), beak, 40, 11),
 (1448, rel(eye, (0.03, -0.30, 0.07)), eye, eye, 50, 11),
 (1540, rel(eye, (0.08, -0.27, 0.05)), eye, eye, 50, 11),
 # B7 slide on (tight on the beak: only the tweezer tips and the printed tip enter), glue + UV
 (1572, rel(beak, (0.04, -0.50, 0.16)), rel(beak, (-0.04, 0.02, 0.02)), beak, 40, 8),
 (1614, rel(beak, (0.00, -0.46, 0.15)), rel(beak, (-0.03, 0.02, 0.02)), beak, 40, 8),
 (1645, rel(beak, (0.05, -0.40, 0.08)), beak, beak, 45, 11),
 (1700, rel(beak, (-0.06, -0.30, -0.03)), rel(beak, (0, 0.01, 0.01)), beak, 45, 11),
 (1780, rel(beak, (0.02, -0.32, -0.03)), rel(beak, (0, 0.01, 0.01)), beak, 45, 11),
 (1843, rel(beak, (0.05, -0.36, 0.04)), rel(beak, (0.04, 0, 0)), eye, 50, 11),
 # B8 pull back: she stands, rescuer smiles, take-off, chase out through the window
 (1890, fixed(-0.80, 6.20, 2.25), rel(body, (0, 0, 0.1)), body, 35, 5.6),
 (1950, fixed(-1.0, 6.35, 2.40), fixed(0.0, 7.3, 2.25), body, 30, 5.6),
 (1995, fixed(-1.25, 6.55, 2.85), rel(body, (0, -0.4, 0.0)), body, 30, 5.6),
 (2025, fixed(-0.05, 6.0, 2.68), rel(body, (0, -0.5, 0)), body, 30, 5.6),
 (2050, fixed(-0.05, 4.3, 2.75), rel(body, (0, -0.5, -0.1)), body, 30, 5.6),
 (2062, fixed(-0.8, 3.4, 3.3), rel(body, (0, -0.3, -0.1)), body, 30, 5.6),
 (2090, fixed(-2.3, 0.0, 2.5), rel(body, (0.3, 0, 0)), body, 32, 5.6),
 # B9 landing, fish held (eats), mantle to the camera, low rush-in
 (2125, fixed(-0.4, -2.0, ZT + 0.45), rel(body, (0, 0, 0.15)), body, 35, 5.6),
 (2165, fixed(1.15, -0.95, ZT + 0.30), rel(beak, (0, 0, -0.03)), beak, 45, 8),
 (2205, fixed(0.95, -0.62, ZT + 0.35), rel(beak, (0, 0, -0.02)), beak, 50, 11),
 (2250, fixed(1.25, -1.1, ZT + 0.30), rel(beak, (0, 0, -0.05)), beak, 40, 8),
 (2300, fixed(1.25, -1.45, ZT + 0.06), rel(body, (0, 0, 0.30)), body, 24, 5.6),
 (2350, fixed(0.95, -1.12, ZT + 0.04), rel(body, (0, 0, 0.32)), body, 24, 5.6),
 (2400, fixed(0.78, -0.92, ZT + 0.03), rel(body, (0, 0, 0.34)), body, 24, 5.6),
]
# bake: at every frame, evaluate the 4 neighbouring framings AT THAT FRAME (so subject-relative keys keep tracking)
# and blend them with monotone PCHIP over the key frames -> continuous velocity, no overshoot.
fr = np.array([k[0] for k in K], float)
def pchip4(x, y, xv):
    x = np.asarray(x, float); y = np.asarray(y, float); n = len(x); h = np.diff(x); d = np.diff(y, axis=0) / h[:, None]
    m = np.zeros_like(y)
    for i in range(n):
        if i == 0: m[i] = d[0] if n > 1 else 0
        elif i == n - 1: m[i] = d[-1]
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            ok = d[i - 1] * d[i] > 0
            m[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, d[i - 1], 1) + w2 / np.where(ok, d[i], 1)), 0)
    i = min(max(np.searchsorted(x, xv) - 1, 0), n - 2); t = (xv - x[i]) / h[i]
    h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
    return h00 * y[i] + h10 * h[i] * m[i] + h01 * y[i + 1] + h11 * h[i] * m[i + 1]
frames = list(range(1, 2401, 2)) + [2400]
rows = []
for f in frames:
    i = min(max(int(np.searchsorted(fr, f, side="right")) - 1, 0), len(K) - 2)
    idx = [j for j in (i - 1, i, i + 1, i + 2) if 0 <= j < len(K)]
    ys = []
    for j in idx:
        k = K[j]; ys.append(list(k[1](f)[:]) + list(k[2](f)[:]) + list(k[3](f)[:]) + [k[4], k[5]])
    rows.append(pchip4(fr[idx], np.array(ys), f))
rows = np.array(rows)
Pb, Ab, Fb, Lb, Sb = rows[:, 0:3], rows[:, 3:6], rows[:, 6:9], rows[:, 9], rows[:, 10]
cam = D.get("Camera")
if not cam:
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_fit = 'AUTO'; cam.data.sensor_width = 36; cam.data.clip_start = 0.01; cam.data.clip_end = 500
cam.data.dof.use_dof = True
foc = D.get("Cam_focus") or bpy.data.objects.new("Cam_focus", None)
if foc.name not in sc.collection.objects: sc.collection.objects.link(foc)
cam.data.dof.focus_object = foc
cam.animation_data_clear(); cam.data.animation_data_clear(); foc.animation_data_clear()
up = Vector((0, 0, 1))
for j, f in enumerate(frames):
    p = Vector(Pb[j]); a = Vector(Ab[j]); d = (a - p).normalized()
    q = d.to_track_quat('-Z', 'Y')          # level horizon (world up)
    cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.lens = float(Lb[j]); cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.aperture_fstop = float(Sb[j]); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    foc.location = Vector(Fb[j]); foc.keyframe_insert("location", frame=f)
print("CAMERA_DONE", len(frames))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
