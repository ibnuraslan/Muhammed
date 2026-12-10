"""MountainTunnel v004, step 4c: the last hand contacts the per-frame push could not settle.
blender -b --factory-startup in.blend --python 04c_clear_hands.py -- out.blend

1. 8a/8b (1379-1501): the man kneels on the wife's right hand (her fingertips came out through his trouser leg).
   Her right hand now rests on her own stomach instead (palm down on the blouse), eased in/out over 4 frames.
   Replaces the 7 cm tuck of 04b (run on the file before 04b, or after: this sets absolute targets).
2. The man's three walks (4a 463-574, 9a turn 1502-1561, 11c 1747-1824): the arm swing brushed the fingertips through
   the trouser sides for 1-3 frames at a time. Both hands swing 3.5 cm further out from the body for the whole walk
   (eased over 6 frames at each end), so the fingertips pass beside the trousers, never through them.
3. 1150-1158: the wife's right fingertips touched her own skirt for one frame on the stretcher: 2 cm further out.
"""
import bpy, sys
from mathutils import Vector as V

OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
LOG = []

def fcurves(idb):
    out = []
    for layer in idb.animation_data.action.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                out.extend(cb.fcurves)
    return out

def ik_fcs(rig, s):
    return sorted([fc for fc in fcurves(rig) if fc.data_path == f'pose.bones["IK_hand.{s}"].location'],
                  key=lambda f: f.array_index)

def bake(rig, s, frames, target_fn):
    """target_fn(f) -> world-space target for the IK hand at frame f (or None to keep); keys every frame"""
    pb = rig.pose.bones["IK_hand." + s]
    fcs = ik_fcs(rig, s)
    new = {}
    for f in frames:
        sc.frame_set(f)
        t = target_fn(f)
        if t is None:
            continue
        base = pb.location.copy(); M0 = pb.matrix.copy()
        Mn = M0.copy(); Mn.translation = rig.matrix_world.inverted() @ t
        pb.matrix = Mn
        new[f] = pb.location.copy()
        pb.location = base
    for f, v in new.items():
        for fc, x in zip(fcs, v):
            k = fc.keyframe_points.insert(f, x, options={"FAST"}); k.interpolation = "LINEAR"
    for fc in fcs:
        fc.update()
    return len(new)

def wpos(rig, bone, tail=False):
    pb = rig.pose.bones[bone]
    return rig.matrix_world @ (pb.tail if tail else pb.head)

# 1: wife's right hand on her stomach in 8a/8b
W = bpy.data.objects["Wife"]
F0, F1, E = 1379, 1501, 4
def belly(f):
    w = 1.0 if F0 <= f <= F1 else 1.0 - min(abs(f - F0), abs(f - F1)) / (E + 1)
    sc.frame_set(f)
    hand = W.matrix_world @ W.pose.bones["IK_hand.R"].matrix.translation
    sp = wpos(W, "spine03") if "spine03" in W.pose.bones else wpos(W, "spine02")
    pel = wpos(W, "pelvis.R") if "pelvis.R" in W.pose.bones else wpos(W, "root")
    tgt = sp.lerp(pel, 0.45)                      # lower stomach, on her centre line
    tgt.z = max(tgt.z, pel.z) + 0.11              # on top of the blouse (she lies on her back)
    return hand.lerp(tgt, w)
n1 = bake(W, "R", range(F0 - E, F1 + E + 1), belly)
LOG.append(f"wife R hand on her stomach, {n1} frames 1375-1505")

# 2: the man's walks, hands 3.5 cm further out
M = bpy.data.objects["Man"]
for a, b in ((463, 574), (1502, 1561), (1747, 1824)):
    for s in "LR":
        def out_fn(f, a=a, b=b, s=s):
            ease = min(1.0, (f - a + 1) / 6.0, (b - f + 1) / 6.0)
            sc.frame_set(f)
            hand = M.matrix_world @ M.pose.bones["IK_hand." + s].matrix.translation
            root = wpos(M, "root")
            d = hand - root; d.z = 0
            if d.length < 1e-4:
                return None
            return hand + d.normalized() * 0.035 * max(0.0, ease)
        n2 = bake(M, s, range(a, b + 1), out_fn)
    LOG.append(f"man walk {a}-{b}: hands 3.5 cm out")

# 3: wife on the stretcher, one frame of fingertip on her skirt
def out_w(f):
    ease = min(1.0, (f - 1149) / 4.0, (1159 - f) / 4.0)
    sc.frame_set(f)
    hand = W.matrix_world @ W.pose.bones["IK_hand.R"].matrix.translation
    d = hand - wpos(W, "root"); d.z = 0
    return hand + d.normalized() * 0.02 * max(0.0, ease)
bake(W, "R", range(1150, 1159), out_w)
LOG.append("wife R hand 2 cm out 1150-1158")

sc.frame_set(1)
for l in LOG:
    print("CLEAR", l)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
