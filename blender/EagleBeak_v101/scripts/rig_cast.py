# Hand-built armature + automatic (bone heat) weights for a Tripo cast mesh (decimated, standing, facing +X,
# arms hanging at the sides, feet at z=0).  Landmarks measured from mesh slices (arm gaps at z 0.45-0.66 H).
import bpy, math
from mathutils import Vector, Matrix

def _sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def _weights(o, yS, gap66, gap50):
    """rule weights: arm = outside the measured arm/torso gap; torso/legs by height; smooth joint blends"""
    H = o.dimensions.z
    G = {}
    for n in ("hips", "spine", "chest", "neck", "head") + tuple(b + s for b in ("clavicle.", "upperarm.", "forearm.", "hand.", "thigh.", "shin.", "foot.") for s in "LR"):
        G[n] = o.vertex_groups.new(name=n)
    def add(n, i, w):
        if w > 0.002: G[n].add([i], w, 'REPLACE')
    for v in o.data.vertices:
        x, y, z = v.co; s = "L" if y > 0 else "R"; ay = abs(y); zn = z / H
        thr = gap66 + (gap50 - gap66) * _sm(0.66, 0.50, zn)       # gap between arm and torso
        arm = 0.0
        if zn < 0.70:
            arm = _sm(thr - 0.006, thr + 0.006, ay)
        else:   # shoulder cap: blend chest -> upper arm sideways
            arm = _sm(yS * 0.55, yS * 0.95, ay) * (1 - _sm(0.80, 0.86, zn))
        # arm chain along height
        ua = _sm(0.60, 0.645, zn); fa = (1 - ua) * _sm(0.455, 0.49, zn); hd = 1 - ua - fa
        add("upperarm." + s, v.index, arm * ua); add("forearm." + s, v.index, arm * fa); add("hand." + s, v.index, arm * hd)
        t = 1 - arm
        if t <= 0.002: continue
        if zn < 0.50:    # legs (blend into hips near the crotch)
            hb = _sm(0.44, 0.52, zn)
            add("hips", v.index, t * hb)
            lw = t * (1 - hb)
            th = _sm(0.26, 0.31, zn); sh = (1 - th) * _sm(0.04, 0.07, zn); ft = 1 - th - sh
            add("thigh." + s, v.index, lw * th); add("shin." + s, v.index, lw * sh); add("foot." + s, v.index, lw * ft)
            continue
        ks = [("hips", 0.0), ("spine", 0.58), ("chest", 0.68), ("neck", 0.80), ("head", 0.865)]
        ws = []
        for k, (n, z0) in enumerate(ks):
            lo = _sm(z0 - 0.02, z0 + 0.02, zn) if k else 1.0
            hi = 1 - _sm(ks[k + 1][1] - 0.02, ks[k + 1][1] + 0.02, zn) if k + 1 < len(ks) else 1.0
            ws.append(lo * hi)
        sw = sum(ws) or 1.0
        for (n, _), w in zip(ks, ws): add(n, v.index, t * w / sw)

def rig_cast(o, yS, yE, yW, gap66=0.157, gap50=0.205):
    """yS/yE/yW: |y| of shoulder, elbow, wrist (m). Returns the armature object (mesh parented, weights computed)."""
    H = o.dimensions.z
    arm = bpy.data.armatures.new(o.name + "_rig"); rig = bpy.data.objects.new(o.name + "_rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    rig.matrix_world = o.matrix_world.copy()
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active = rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    def nb(n, h, t, p=None, conn=False):
        b = eb.new(n); b.head = Vector(h); b.tail = Vector(t); b.parent = p; b.use_connect = conn
        b.roll = 0.0; return b
    hips = nb("hips", (0, 0, 0.50 * H), (0, 0, 0.58 * H))
    spine = nb("spine", (0, 0, 0.58 * H), (0, 0, 0.68 * H), hips, True)
    chest = nb("chest", (0, 0, 0.68 * H), (0, 0, 0.80 * H), spine, True)
    neck = nb("neck", (0, 0, 0.80 * H), (0, 0.0, 0.865 * H), chest, True)
    head = nb("head", (0, 0, 0.865 * H), (0, 0, 1.0 * H), neck, True)
    for s, sg in (("L", 1), ("R", -1)):
        cl = nb("clavicle." + s, (0, sg * 0.03 * H, 0.79 * H), (0, sg * yS, 0.81 * H), chest)
        ua = nb("upperarm." + s, (0, sg * yS, 0.81 * H), (0.01, sg * yE, 0.62 * H), cl, True)
        fa = nb("forearm." + s, (0.01, sg * yE, 0.62 * H), (0.015, sg * yW, 0.47 * H), ua, True)
        nb("hand." + s, (0.015, sg * yW, 0.47 * H), (0.02, sg * (yW + 0.004), 0.39 * H), fa, True)
        th = nb("thigh." + s, (0, sg * 0.055 * H, 0.50 * H), (0, sg * 0.06 * H, 0.28 * H), hips)
        sh = nb("shin." + s, (0, sg * 0.06 * H, 0.28 * H), (0, sg * 0.06 * H, 0.05 * H), th, True)
        nb("foot." + s, (0, sg * 0.06 * H, 0.05 * H), (0.12, sg * 0.06 * H, 0.0), sh, True)
    bpy.ops.object.mode_set(mode='OBJECT')
    _weights(o, yS, gap66, gap50)
    mw = o.matrix_world.copy(); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); o.matrix_world = mw
    m = o.modifiers.new("Armature", 'ARMATURE'); m.object = rig
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    nw = sum(1 for v in o.data.vertices if len(v.groups) == 0)
    print("RIGCAST", o.name, "unweighted verts", nw, "of", len(o.data.vertices))
    return rig

def cast_q(rig, name, Rw):
    """local quaternion for a rotation Rw given in the rig's object space (rest-relative)"""
    B = rig.data.bones[name].matrix_local.to_3x3().normalized()
    return (B.inverted() @ Rw @ B).to_quaternion()

def cast_pose(rig, f, **deg):
    """deg keys: lean (spine+chest pitch fwd, +X), head_pitch, head_yaw, head_roll, uarm_L/R (swing fwd),
    farm_L/R (elbow bend fwd), uarm_out_L/R (abduct)"""
    Y = Vector((0, 1, 0)); Z = Vector((0, 0, 1)); X = Vector((1, 0, 0))
    def R(axis, a): return Matrix.Rotation(math.radians(a), 3, axis)
    lean = deg.get("lean", 0.0)
    spec = {"spine": R(Y, lean * 0.45), "chest": R(Y, lean * 0.55),
            "neck": R(Y, deg.get("head_pitch", 0) * 0.4) @ R(Z, deg.get("head_yaw", 0) * 0.4),
            "head": R(Y, deg.get("head_pitch", 0) * 0.6) @ R(Z, deg.get("head_yaw", 0) * 0.6) @ R(X, deg.get("head_roll", 0))}
    for s, sg in (("L", 1), ("R", -1)):
        spec["upperarm." + s] = R(Y, -deg.get("uarm_" + s, 0)) @ R(X, sg * deg.get("uarm_out_" + s, 0))
        spec["forearm." + s] = R(Y, -deg.get("farm_" + s, 0))
    for n, Rw in spec.items():
        pb = rig.pose.bones[n]; pb.rotation_quaternion = cast_q(rig, n, Rw)
        pb.keyframe_insert("rotation_quaternion", frame=f)
