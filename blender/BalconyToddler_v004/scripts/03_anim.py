"""BalconyToddler v004 animation continuity for ONE continuous camera (all at 1x, no time warp).
- Toddler: v003 dropped his whole body 13 cm at the hard cuts f127 and f224. That drop is now eased in
  over the 20 frames before each cut (same end positions, no pop on a continuous camera).
- Grandma: v003 cut between three separately keyed walks (S21/S22/S23, 1.1 m jump at f1353). She now walks
  one continuous path f1256-1404 from the hallway, through the room door, toward the balcony, at v003's
  own pace (~1.3 m/s, stride 0.66 m), with the same studio walk() / walk_arms() generator v003 was built with.
blender -b in.blend --python 03_anim.py -- out.blend
"""
import bpy, sys, math
from mathutils import Vector, Matrix
from bpy_extras.anim_utils import action_get_channelbag_for_slot
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0] if argv else None
P = "/home/user/Muhammed/blender/pipeline/"
exec(open(P + "anim_lib.py").read()); exec(open(P + "hand_poses.py").read())
sc = bpy.context.scene
R_ = math.radians
FLOOR2 = 3.2125
GZ = [FLOOR2]
def ground_z(x, y): return GZ[0]

def fcurves(obj):
    ad = obj.animation_data
    return action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves

# ---------------------------------------------------------------- toddler: ease the cut drops
def ease_jump(obj, b, bones, R=20, rot=False):
    """turn a one-frame pose snap at a former cut into a move over the R frames before it (same end pose)"""
    kinds = ("location", "rotation_quaternion") if rot else ("location",)
    fcs = [fc for fc in fcurves(obj) if fc.data_path.startswith('pose.bones[') and fc.data_path.split('.')[-1] in kinds
           and (bones is None or any(fc.data_path.startswith('pose.bones["%s"]' % n) for n in bones))]
    for fc in fcs:
        v = {f: fc.evaluate(f) for f in range(b - R - 3, b + 3)}
        J = v[b] - (v[b - 1] + (v[b - 1] - v[b - 2]))
        if abs(J) < (1e-3 if "rotation" in fc.data_path else 1e-4): continue
        for f in range(b - R, b):
            u = (f - (b - R)) / float(R); w = u * u * (3 - 2 * u)
            fc.keyframe_points.insert(f, v[f] + J * w, options={'FAST'})
        fc.keyframe_points.insert(b - R - 1, v[b - R - 1], options={'FAST'})
        fc.update()
TOD = bpy.data.objects["Toddler"]
for b in (127, 224):
    ease_jump(TOD, b, ("root", "IK_foot.L", "IK_foot.R", "Pole_knee.L", "Pole_knee.R"))
print("[anim] toddler cut drops eased at 127, 224")
# small v003 re-pose snaps at former cuts that a continuous camera would show
for b in (57, 369, 421, 554, 871):
    ease_jump(TOD, b, ("IK_foot.L", "IK_foot.R", "Pole_knee.L", "Pole_knee.R"), R=16, rot=True)
MAN = bpy.data.objects["Man"]
ease_jump(MAN, 871, None, R=12, rot=True)      # "and grabbed": the hands now travel to the legs
ease_jump(MAN, 915, None, R=12, rot=True)      # fingers settle into the hold
print("[anim] pose snaps eased: toddler feet 57/369/421/554/871, man 871/915")

# ---------------------------------------------------------------- grandma: one continuous walk
GM = bpy.data.objects["Grandma"]
F0, F1 = 1256, 1404
for fc in fcurves(GM):
    for k in [k for k in fc.keyframe_points if F0 <= k.co[0] <= F1][::-1]:
        fc.keyframe_points.remove(k, fast=True)
    fc.update()
R = Rig(GM); H = Human(R)
def Ry(yaw): return Matrix.Rotation(R_(yaw), 3, 'Z')
def armlen(): return (R.BN["upperarm01.L"].head_local - R.BN["wrist.L"].head_local).length
def key_pole(s, f, Pp):
    nm = "Pole_elbow." + s; pb = R.PB[nm]
    pb.location = R.rest(nm).to_3x3().inverted() @ (Vector(Pp) - R.BN[nm].head_local)
    pb.keyframe_insert("location", frame=f, group=nm)
def root_z(gz=0.0, crouch=0.02): return gz + H.root_head.z - crouch
# path: hallway -> straight through the room door -> diagonally toward the balcony door (v003 S21-S23 line)
WP = [(F0, Vector((-1.10, 5.45, 0))), (F0 + 45, Vector((-1.06, 4.50, 0))), (F1, Vector((-0.45, 2.30, 0)))]
L = [0.0]
for a, b in zip(WP, WP[1:]): L.append(L[-1] + (b[1] - a[1]).length)
def path(f):
    s = L[-1] * min(1.0, max(0.0, (f - F0) / float(F1 - F0)))   # constant speed
    for i in range(len(WP) - 1):
        if s <= L[i + 1] or i == len(WP) - 2:
            u = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return WP[i][1].lerp(WP[i + 1][1], min(1, u))
def yaw_fn(f):
    a, b = path(max(F0, f - 6)), path(min(F1, f + 6)); d = b - a
    return math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-4 else 16.0
print("[anim] grandma path length %.2f m over %d frames = %.2f m/s" % (L[-1], F1 - F0, L[-1] / ((F1 - F0) / 60)))
H.walk(path, yaw_fn, F0, F1, stride=0.66, lift=0.06, bob=0.015, lean=9, step=2)
# arms swing opposite to the legs (as v003's walk_arms)
frames = list(range(F0, F1 + 1)); dist = [0.0]
for a_, b_ in zip(frames, frames[1:]): dist.append(dist[-1] + (path(b_) - path(a_)).to_2d().length)
LA = armlen()
for i, f in enumerate(frames):
    if (i % 4) and i != len(frames) - 1: continue
    ph = 2 * math.pi * dist[i] / 0.66; yaw = yaw_fn(f); p = path(f)
    for s, sg in (("L", -1), ("R", 1)):
        sx = 1 if s == "L" else -1
        S = Vector((p.x, p.y, 0)) + Vector((0, 0, root_z(GZ[0]))) + Ry(yaw) @ (R.BN["upperarm01." + s].head_local - H.root_head)
        a = sg * 0.11 * math.sin(ph); bend = 0.05
        palm = S + Ry(yaw) @ Vector((sx * 0.10, -a - 0.04 - bend * 0.5, -(LA * 0.88 + 0.04) + abs(a) * 0.35 + bend * 0.4))
        place_hand(GM, s, f, palm, (Ry(yaw) @ Vector((-sx, 0, 0))).normalized(), (Ry(yaw) @ Vector((0, -0.25 - a - bend, -1))).normalized(), skin=0.0)
        key_pole(s, f, S + Ry(yaw) @ Vector((sx * 0.3, 0.55, -0.3))); apply_pose(GM, s, "relaxed", f, 1.0)
print("[anim] grandma continuous walk keyed", F0, F1)
if OUT:
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[anim] saved", OUT)
