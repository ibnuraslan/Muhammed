"""WeepingStatue v004, step 2: people in every beat (no stretch over 0.7 s without a person).
v003 had three person-free stretches (frames 1-349, 563-626, 984-1350). The VO frames and shot blocks are unchanged;
inside the object shots people are brought on stage with THEIR OWN acting copied at 1x from another shot
(never time-stretched), and the camera move inside the shot is re-keyed so a face reads while the object action
(drop, cup, drain, pipe, damp streak) stays on screen on its word.
  blender -b look.blend --python 11_stage.py -- out.blend
"""
import bpy, sys, math
from mathutils import Vector, Quaternion, Matrix
sc = bpy.context.scene
V = Vector

exec(open(__file__.replace("11_stage.py", "lib_keys.py")).read())

def eye_yaw(rig):
    pb = rig.pose.bones; mw = rig.matrix_world
    e = (mw @ pb["eye.L"].head + mw @ pb["eye.R"].head) / 2
    # the forward axis: from between the ears (head bone mid) to between the eyes, flattened
    h = mw @ ((pb["head"].head + pb["head"].tail) / 2)
    d = e - h; return math.degrees(math.atan2(d.y, d.x)), mw @ pb["root"].head

def copy_acting(name, src0, f0, f1, at=None, face=None, head_pitch=0.0):
    """the rig's own acting from frames src0.. copied 1:1 onto f0..f1 (never stretched); optionally placed with its
    root at `at` (x, y) and turned so the face looks along world yaw `face` (deg); optional extra head pitch (deg)"""
    rig = bpy.data.objects[name]; n = f1 - f0
    sc.frame_set(src0); yaw0, P = eye_yaw(rig)
    for ob, fc in rig_curves(rig):
        if ob is rig and fc.data_path in ("location", "rotation_euler"): continue
        rekey(fc, f0, f1, {f0 + i: fc.evaluate(src0 + i) for i in range(n + 1)})
    dyaw = math.radians((face - yaw0) if face is not None else 0.0)
    A = V((at[0], at[1], P.z)) if at is not None else P.copy()
    R = Matrix.Rotation(dyaw, 3, 'Z'); loc = A - R @ P
    for path, vals in (("location", loc), ("rotation_euler", (0.0, 0.0, dyaw))):
        for i in range(3):
            fc = next((c for o, c in rig_curves(rig) if o is rig and c.data_path == path and c.array_index == i), None)
            if fc is None:
                rig.keyframe_insert(path, index=i, frame=sc.frame_start)
                fc = next(c for o, c in rig_curves(rig) if o is rig and c.data_path == path and c.array_index == i)
                fc.keyframe_points[0].interpolation = 'CONSTANT'
            rekey(fc, f0, f1, {f0: vals[i], f1: vals[i]}, interp='CONSTANT')
    if head_pitch:
        for bn, w in (("neck02", 0.35), ("head", 0.65)):
            path = 'pose.bones["%s"].rotation_quaternion' % bn
            fcs = sorted([fc for ob, fc in rig_curves(rig) if ob is rig and fc.data_path == path], key=lambda c: c.array_index)
            if len(fcs) != 4: print("NOQUAT", name, bn); continue
            dq = Quaternion((1, 0, 0), math.radians(head_pitch * w))
            qs = [Quaternion([fc.evaluate(f0 + i) for fc in fcs]) @ dq for i in range(n + 1)]
            for i, q in enumerate(qs):
                for c in range(4): kins(fcs[c], f0 + i, q[c], options={'FAST'}, interp='LINEAR')
            for fc in fcs: fc.update()
    print("ACT %-12s src %4d -> %4d-%4d  root (%.2f, %.2f) yaw %.0f -> %s" % (name, src0, f0, f1, A.x, A.y, yaw0, face))

CAM = bpy.data.objects["CAM"]; AIM = bpy.data.objects["CAM_Aim"]
def cam_curves():
    d = {}
    for ob, key in ((CAM, "loc"), (AIM, "aim")):
        for fc in chans(ob):
            if fc.data_path == "location": d[(key, fc.array_index)] = fc
    for fc in chans(CAM.data):
        if fc.data_path == "lens": d[("lens", 0)] = fc
        if fc.data_path == "dof.aperture_fstop": d[("fstop", 0)] = fc
    return d

def set_cam(f0, f1, keys, fstop=None):
    """keys: [(frame, cam_xyz, aim_xyz, lens)] - one smooth move inside the shot (Bezier, auto-clamped)"""
    d = cam_curves()
    for (kind, i), fc in d.items():
        if kind == "fstop":
            if fstop is None: continue
            smp = {f0: fstop, f1: fstop}
        else:
            smp = {}
            for f, c, a, L in keys:
                smp[f] = {"loc": c[i] if kind == "loc" else None, "aim": a[i] if kind == "aim" else None,
                          "lens": L}[kind]
        rekey(fc, f0, f1, smp, interp='BEZIER')
        for k in fc.keyframe_points:
            if f0 - 1e-3 <= k.co.x <= f1 - 1 + 1e-3:
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
    print("CAM", f0, f1, len(keys), "keys")

# ------------------------------------------------------------------ the courtyard object shots
FIRST3 = ["Woman", "CrowdM1", "CrowdW2"]            # the first few believers (the crowd grows on "crowds gathered")
CROWD = ["Woman", "CrowdM1", "CrowdM2", "CrowdM3", "CrowdM4", "CrowdM5", "CrowdM6", "CrowdM7", "CrowdW2", "CrowdW4"]
exec(open(__file__.replace("11_stage.py", "11_stage_shots.py")).read())

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("STAGE saved", out)
