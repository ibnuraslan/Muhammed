"""FakeDrainRescue v004, step 10: re-stage the beats that had no person on screen.

v003 had four stretches over 0.7 s with nobody in frame (S09 culvert interior, S14 and S17
trash only, S23-S25 truck and empty top view). Here:
  * S14 (861-1022) and S17 (1122-1226): the woman stands at the right-hand coping above the
    jammed culvert, looking down at it. She is moved there with object keys (CONSTANT
    interpolation, the move falls inside the whip at the beat change), and she gets slow
    head and chest keys (look down, head shake, sigh) so she never holds still.
  * S23 + S25 (1530-1752): ResB stands on the street at the truck's rear while the camera
    reads the DA KRAS FILMS logo; ResA and ResB stay visible on the clean drain's edges for
    the crane-up. The truck waits until f1650, then drives off (8 m, a little less than v003's 10.3 m, so it
    stays a background element).
  * S09: ResA is already at the culvert mouth; only the camera changes (step 11).
Character animation is never time-stretched; only object placement and small extra
head/chest keys are added.

blender -b in.blend --python 10_stage.py -- out.blend
"""
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion, Euler

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
O = bpy.data.objects

def fcurves(idb):
    res = []
    for l in idb.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                res += list(cb.fcurves)
    return res

def key_hide(ob, frame, hidden):
    for kids in [ob] + [c for c in ob.children]:
        kids.hide_render = hidden; kids.hide_viewport = hidden
        kids.keyframe_insert("hide_render", frame=frame)
        kids.keyframe_insert("hide_viewport", frame=frame)
    for fc in fcurves(ob):
        if fc.data_path.startswith("hide"):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"

def root_world(ob, frame):
    sc.frame_set(frame)
    return ob.matrix_world @ ob.pose.bones["spine01"].head

def facing(ob, frame):
    """Direction the character's chest faces (MPFB: left clavicle on the body's left)."""
    sc.frame_set(frame)
    pb = ob.pose.bones
    L = ob.matrix_world @ pb["clavicle.L"].head; R = ob.matrix_world @ pb["clavicle.R"].head
    f = (L - R).cross(Vector((0, 0, 1)))
    f.z = 0
    return f.normalized()

def place(ob, f0, f1, ref_frame, target_xy, face_dir, next_frame=None):
    """From f0 to f1 put the character (as posed at ref_frame) with its root at target_xy,
    chest facing face_dir. Object keys are CONSTANT so the jump happens on one frame."""
    if not any(fc.data_path == "location" for fc in fcurves(ob)):
        ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0)
        ob.keyframe_insert("location", frame=0); ob.keyframe_insert("rotation_euler", frame=0)
    r0 = root_world(ob, ref_frame); f = facing(ob, ref_frame)
    ang = math.atan2(face_dir[1], face_dir[0]) - math.atan2(f.y, f.x)
    Rz = Matrix.Rotation(ang, 4, "Z")
    new_root = Vector((target_xy[0], target_xy[1], r0.z))
    loc = new_root - (Rz @ r0)
    for fr, l, a in ((f0, loc, ang), (f1 + 1, Vector((0, 0, 0)), 0.0)):
        if fr is None: continue
        ob.location = l; ob.rotation_euler = (0, 0, a)
        ob.keyframe_insert("location", frame=fr); ob.keyframe_insert("rotation_euler", frame=fr)
    for fc in fcurves(ob):
        if fc.data_path in ("location", "rotation_euler"):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"

def freeze(ob, f0, f1, ref):
    """Hold the pose of frame `ref` from f0 to f1 (v003 let the root drift between two
    distant shots while the character was hidden; now it is on screen it must stand still)."""
    for fc in fcurves(ob):
        if not fc.data_path.startswith("pose.bones"): continue
        v = fc.evaluate(ref)
        for k in [k for k in fc.keyframe_points if f0 <= k.co.x <= f1][::-1]:
            fc.keyframe_points.remove(k)
        for fr in (f0, f1):
            k = fc.keyframe_points.insert(fr, v); k.interpolation = "LINEAR"
        fc.update()

def alive(ob, bone, keys):
    """keys: [(frame, (x, y, z) degrees)] added on top of the pose at that frame."""
    pb = ob.pose.bones[bone]
    base = {}
    for fr, _ in keys:
        sc.frame_set(fr); base[fr] = pb.rotation_quaternion.copy()
    for fr, e in keys:
        q = base[fr] @ Euler([math.radians(v) for v in e]).to_quaternion()
        pb.rotation_quaternion = q
        pb.keyframe_insert("rotation_quaternion", frame=fr, group=bone)

mom, resa, resb, truck = O["Mom"], O["ResA"], O["ResB"], O["Truck"]

# ---- the woman at the culvert end (S14, S17)
MOM_XY = (2.55, -12.2)
FACE_JAM = (-0.95, -0.3)           # across the drain, the jam at her left front
freeze(mom, 861, 1226, 860)
place(mom, 861, 1022, 860, MOM_XY, FACE_JAM)
place(mom, 1122, 1226, 860, MOM_XY, FACE_JAM)
key_hide(mom, 861, False); key_hide(mom, 1023, True); key_hide(mom, 1122, False); key_hide(mom, 1227, False)
# frustrated looking (head down to the jam, slow shake), then a sigh in S17
alive(mom, "neck01", [(861, (0, 0, 0)), (900, (14, 0, 0)), (1022, (16, 0, 0)),
                      (1122, (12, 0, 0)), (1170, (16, 0, 0)), (1226, (6, 0, 0))])
alive(mom, "head", [(861, (0, 0, 0)), (905, (6, 9, 0)), (945, (8, -9, 0)), (985, (8, 8, 0)), (1022, (6, 0, 0)),
                    (1122, (4, -6, 0)), (1160, (10, 7, 0)), (1200, (2, -4, 0)), (1226, (0, 0, 0))])
alive(mom, "spine03", [(861, (0, 0, 0)), (930, (4, 0, 0)), (1022, (2, 0, 0)),
                       (1122, (2, 0, 0)), (1150, (-3, 0, 0)), (1185, (6, 0, 0)), (1226, (2, 0, 0))])

# ---- rescuers stay on for the truck + clean-drain ending
key_hide(resa, 1530, False); key_hide(resb, 1530, False); key_hide(resa, 1753, True); key_hide(resb, 1753, True)
place(resb, 1530, 1659, 1529, (6.1, 23.25), (-0.95, 0.3))
alive(resb, "head", [(1530, (0, 0, 0)), (1575, (0, 12, 0)), (1620, (-4, -8, 0)), (1659, (0, 0, 0))])
alive(resa, "head", [(1530, (0, 0, 0)), (1640, (6, -10, 0)), (1700, (10, 8, 0)), (1752, (8, 0, 0))])
alive(resb, "head", [(1660, (0, 0, 0)), (1710, (8, -10, 0)), (1752, (6, 4, 0))])

# ---- the truck waits for the logo read, then drives off
for fc in fcurves(truck):
    if fc.data_path == "location" and fc.array_index == 1:
        fc.keyframe_points.clear()
        for fr, y in ((1530, 24.0), (1650, 24.0), (1752, 32.0)):
            k = fc.keyframe_points.insert(fr, y); k.interpolation = "BEZIER"; k.easing = "EASE_IN"
        fc.keyframe_points[0].interpolation = "CONSTANT"
        fc.keyframe_points[1].interpolation = "SINE"; fc.keyframe_points[1].easing = "EASE_IN"
print("STAGE done")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
