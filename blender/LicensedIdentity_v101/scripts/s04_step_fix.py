"""Foot-slide fix, run on the saved film after s03:  blender -b film.blend --python s04_step_fix.py -- film_checks.json
For every slide span film_checks.py found, the foot's two bracketing IK keys (a, b) are made into a real step:
the foot is held planted at its 'a' pose until b-W, then lifts 6 cm at b-W/2 and lands at its 'b' pose on b.
The left foot steps first, the right foot W frames later (no hop). Spans inside a walk (keys < 6 frames apart) are skipped.
Saves in place."""
import bpy, sys, json
from mathutils import Vector
a_ = sys.argv[sys.argv.index("--") + 1:]
CH = json.load(open(a_[0]))
S = bpy.context.scene
W = 12


def ranges(fr):
    rs = []
    for f in sorted(fr):
        if rs and f - rs[-1][1] <= 3: rs[-1][1] = f
        else: rs.append([f, f])
    return rs


def key_frames(rig, bone):
    out = set()
    ad = rig.animation_data
    for L in ad.action.layers:
        for st in L.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    if fc.data_path.startswith('pose.bones["%s"]' % bone):
                        out |= {int(round(k.co.x)) for k in fc.keyframe_points}
    return sorted(out)


def world(rig, pb, f):
    S.frame_set(f)
    return (rig.matrix_world @ pb.matrix).copy()


def put(rig, pb, Wm, f):
    S.frame_set(f)                        # the IK bones are children of the root: solve against the root at f
    pb.matrix = rig.matrix_world.inverted() @ Wm
    pb.keyframe_insert("location", frame=f)
    if pb.rotation_mode == 'QUATERNION':
        pb.keyframe_insert("rotation_quaternion", frame=f)
    else:
        pb.keyframe_insert("rotation_euler", frame=f)


n_fix = 0
for name, v in CH["SLIDE"].items():
    if not v.get("frames"):
        continue
    rig = bpy.data.objects[name]
    for r0, r1 in ranges(v["frames"]):
        for k, sd in enumerate("LR"):
            pb = rig.pose.bones.get("IK_foot." + sd)
            if pb is None:
                continue
            kf = key_frames(rig, "IK_foot." + sd)
            a = max([f for f in kf if f <= r0 - 1], default=None)
            b = min([f for f in kf if f >= r1], default=None)
            if a is None or b is None or b - a < 6 or b - a > 120:   # > 120: a missing walk, fix in the shot script
                print("STEPFIX skip", name, sd, r0, r1, a, b); continue
            Wa, Wb = world(rig, pb, a), world(rig, pb, b)
            if (Wa.translation - Wb.translation).to_2d().length < 0.01 and (Wa.to_quaternion().rotation_difference(Wb.to_quaternion()).angle < 0.05):
                continue
            w = max(3, min(W, (b - a - 2) // 2))   # short spans: quicker steps, still one foot after the other
            end = b - (w if (sd == "R" and b - a >= 2 * w + 2) else 0)
            start = end - w
            if sd == "R" and end != b:      # right foot lands first frames before b: hold its b pose until b
                put(rig, pb, Wb, b)
            Wm = Wa.copy(); put(rig, pb, Wm, start)
            mid = Wa.lerp(Wb, 0.5) if hasattr(Wa, "lerp") else None
            M2 = Wa.copy()
            q = Wa.to_quaternion().slerp(Wb.to_quaternion(), 0.5)
            t = Wa.translation.lerp(Wb.translation, 0.5) + Vector((0, 0, 0.06))
            M2 = q.to_matrix().to_4x4(); M2.translation = t
            sc_ = Wa.to_scale(); M2 = M2 @ __import__("mathutils").Matrix.Diagonal((*sc_, 1.0))
            put(rig, pb, M2, (start + end) // 2)
            put(rig, pb, Wb, end)
            n_fix += 1
            print("STEPFIX", name, sd, "span", r0, r1, "keys", a, b, "step", start, end)
print("STEPFIX total", n_fix)
S.frame_set(1)
bpy.ops.wm.save_mainfile(compress=True)
