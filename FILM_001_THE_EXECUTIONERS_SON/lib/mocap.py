"""Motion capture -> MPFB 'default' rig (163 bones).

Source data: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), as GLB skeleton files
(31-joint CMU skeleton, T-pose rest, root motion, 60 fps). Free to use in commercial products; the raw
data itself must not be resold/redistributed as a dataset.

Pipeline
  src, act = load_clip(path)                       # glTF import of the CMU skeleton + action
  action = retarget(src, rig)                      # baked keyframes on the MPFB rig, source deleted
  action = blend(rig, walk, pickup, at_frame=80, overlap=12)   # chain clips (root aligned, crossfaded)

How the retarget works
  For every mapped bone pair the source bone's WORLD rotation delta from its own rest pose,
  Q(t) = R_src(t) @ R_src_rest^-1, is applied to the MPFB bone after first rotating the MPFB rest bone
  so it points the same way as the CMU rest bone (A-pose -> T-pose correction, C_b):
        R_dst(t) = Yaw @ Q(t) @ C_b @ R_dst_rest
  Bones between mapped joints (spine04, upperarm02, ...) take the same world rotation as their mapped
  neighbour, so the chain moves rigidly as it is at rest. The hips translation is scaled by the leg-length
  ratio (feet keep their stride), then a constant height offset puts the feet on the rig's rest floor.
  An optional foot-lock pass pins planted feet (two-bone IK on the leg) to kill residual sliding.
"""
import math
import os
import bpy
from mathutils import Matrix, Vector, Quaternion

# --------------------------------------------------------------------------------------------- mapping
# dst bones -> (src bone giving the rotation, (src dir from, src dir to), (dst dir from, dst dir to))
# Directions are measured joint-to-joint (glTF bone tails are meaningless: they all point +Z).
def _side_map(s, S):
    """s: CMU prefix 'l'/'r'; S: MPFB suffix 'L'/'R'."""
    return [
        ((f"clavicle.{S}", f"shoulder01.{S}"), f"{s}clavicle", (f"{s}clavicle", f"{s}humerus"),
         (f"clavicle.{S}", f"upperarm01.{S}")),
        ((f"upperarm01.{S}", f"upperarm02.{S}"), f"{s}humerus", (f"{s}humerus", f"{s}radius"),
         (f"upperarm01.{S}", f"lowerarm01.{S}")),
        ((f"lowerarm01.{S}", f"lowerarm02.{S}"), f"{s}radius", (f"{s}radius", f"{s}wrist"),
         (f"lowerarm01.{S}", f"wrist.{S}")),
        ((f"wrist.{S}",), f"{s}hand", (f"{s}hand", f"{s}fingers"),
         (f"wrist.{S}", f"finger3-1.{S}")),
        ((f"upperleg01.{S}", f"upperleg02.{S}"), f"{s}femur", (f"{s}femur", f"{s}tibia"),
         (f"upperleg01.{S}", f"lowerleg01.{S}")),
        ((f"lowerleg01.{S}", f"lowerleg02.{S}"), f"{s}tibia", (f"{s}tibia", f"{s}foot"),
         (f"lowerleg01.{S}", f"foot.{S}")),
        ((f"foot.{S}",), f"{s}foot", (f"{s}foot", f"{s}toes"),
         (f"foot.{S}", f"toe3-1.{S}")),
    ]


MAP = [
    (("spine05", "spine04"), "lowerback", ("lowerback", "upperback"), ("spine05", "spine03")),
    (("spine03", "spine02"), "upperback", ("upperback", "thorax"), ("spine03", "spine01")),
    (("spine01",), "thorax", ("thorax", "lowerneck"), ("spine01", "neck01")),
    (("neck01", "neck02"), "lowerneck", ("lowerneck", "upperneck"), ("neck01", "neck03")),
    (("neck03",), "upperneck", ("upperneck", "head"), ("neck03", "head")),
    (("head",), "head", ("head", "head_end"), ("head", None)),        # None: use the bone's own tail
] + _side_map("l", "L") + _side_map("r", "R")

LIMBS = ("upperarm", "lowerarm", "wrist", "upperleg", "lowerleg", "foot")   # get A->T rest alignment
ROOT_SRC = "root"          # CMU hips
ROOT_DST = "root"          # MPFB root (its TAIL is the hip centre where the pelvis bones start)


# --------------------------------------------------------------------------------------------- utils
def _clean_name(path):
    n = os.path.splitext(os.path.basename(path))[0]
    return n[:-9] if n.endswith("_skeleton") else n


def load_clip(path):
    """Import a CMU GLB skeleton clip. Returns (source armature, action).
    Extra objects in the file (a marker icosphere) are deleted. The scene fps at import time is stored
    on the armature ('mocap_fps') because the glTF importer converts key times to scene frames."""
    before = set(bpy.data.objects)
    acts_before = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    for o in new:
        if o is not arm and o.parent is not arm:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(arm.children):
        if o.type == "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    act = arm.animation_data.action if arm.animation_data else None
    if act is None:
        act = next(a for a in bpy.data.actions if a not in acts_before)
    arm["mocap_fps"] = float(bpy.context.scene.render.fps) / bpy.context.scene.render.fps_base
    arm["mocap_clip"] = _clean_name(path)
    act.name = "src_" + _clean_name(path)
    return arm, act


def _rot(m):
    return m.to_3x3().normalized()


def _quat_cont(qs):
    """Make a quaternion sequence sign-continuous."""
    for i in range(1, len(qs)):
        if qs[i].dot(qs[i - 1]) < 0:
            qs[i] = -qs[i]
    return qs


def _smooth_quats(qs, radius):
    if radius <= 0:
        return qs
    out = []
    n = len(qs)
    for i in range(n):
        acc = Vector((0, 0, 0, 0))
        wsum = 0.0
        for k in range(-radius, radius + 1):
            j = min(n - 1, max(0, i + k))
            w = 1.0 - abs(k) / (radius + 1)
            q = qs[j] if qs[j].dot(qs[i]) >= 0 else -qs[j]
            acc += Vector(q) * w
            wsum += w
        out.append(Quaternion(acc / wsum).normalized())
    return out


def _smooth_vecs(vs, radius):
    if radius <= 0:
        return vs
    n = len(vs)
    out = []
    for i in range(n):
        acc = Vector((0, 0, 0))
        wsum = 0.0
        for k in range(-radius, radius + 1):
            j = min(n - 1, max(0, i + k))
            w = 1.0 - abs(k) / (radius + 1)
            acc += vs[j] * w
            wsum += w
        out.append(acc / wsum)
    return out


def _channelbag(action, rig):
    """Blender 4.4+/5.x layered actions: get (creating) the channelbag for this rig's slot."""
    from bpy_extras import anim_utils
    ad = rig.animation_data or rig.animation_data_create()
    ad.action = action
    slot = ad.action_slot
    if slot is None:
        slot = action.slots.new(id_type="OBJECT", name=rig.name)
        ad.action_slot = slot
    return anim_utils.action_ensure_channelbag_for_slot(action, slot)


def _write(action, rig, chans, frames):
    """chans: {(data_path, index, group): [values per frame]}"""
    cb = _channelbag(action, rig)
    for (path, idx, grp), vals in chans.items():
        fc = cb.fcurves.find(path, index=idx)
        if fc is None:
            fc = cb.fcurves.new(path, index=idx, group_name=grp)
        else:
            fc.keyframe_points.clear()
        fc.keyframe_points.add(len(frames))
        co = []
        for f, v in zip(frames, vals):
            co += [f, v]
        fc.keyframe_points.foreach_set("co", co)
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def fcurves(action, rig=None):
    """All fcurves of an action (layered-action aware)."""
    out = []
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
    except AttributeError:
        out = list(action.fcurves)
    return out


def clip_range(action):
    fr = action.frame_range
    return int(round(fr[0])), int(round(fr[1]))


# --------------------------------------------------------------------------------------------- IK helpers
def _two_bone(a, c_len_ab, c_len_bc, target, pole):
    """Return knee position for a two-bone chain from hip a to target, bending toward pole."""
    d = target - a
    L = d.length
    L = min(max(L, abs(c_len_ab - c_len_bc) + 1e-4), c_len_ab + c_len_bc - 1e-4)
    dn = d.normalized()
    x = (c_len_ab ** 2 - c_len_bc ** 2 + L ** 2) / (2 * L)
    h = math.sqrt(max(0.0, c_len_ab ** 2 - x ** 2))
    pv = pole - a
    pv = (pv - dn * pv.dot(dn))
    pv = pv.normalized() if pv.length > 1e-6 else Vector((0, -1, 0))
    return a + dn * x + pv * h, a + dn * L


# --------------------------------------------------------------------------------------------- rest alignment
def _frame(primary, secondary):
    """Orthonormal 3x3 (columns) from a primary direction and a secondary hint."""
    x = primary.normalized()
    y = secondary - x * secondary.dot(x)
    y.normalize()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed()


def _secondary(dst, sh, dh, vs, vd):
    """Twist reference for a limb group: (src vector, dst vector), or None.
    Arms: the thumb side (CMU T-pose: palms down, thumbs forward), elbow flexion side for the upper arm.
    Legs: the foot's forward direction; the foot itself uses the shin direction."""
    S = dst[-1]
    s = S.lower()
    fwd_src = sh[f"{s}toes"] - sh[f"{s}foot"]
    fwd_src.z = 0
    if dst.startswith(("upperarm", "lowerarm", "wrist")):
        thumb_src = sh[f"{s}thumb_end"] - sh[f"{s}hand"] if f"{s}thumb_end" in sh else fwd_src
        knuck = dh[f"finger2-1.{S}"] - dh[f"finger5-1.{S}"]
        if dst.startswith("upperarm"):
            fore = dh[f"wrist.{S}"] - dh[f"lowerarm01.{S}"]
            return thumb_src, fore            # elbow bends toward the thumb side in the T-pose
        return thumb_src, knuck
    if dst.startswith(("upperleg", "lowerleg")):
        fwd_dst = dh[f"toe3-1.{S}"] - dh[f"foot.{S}"]
        fwd_dst.z = 0
        return fwd_src, fwd_dst
    if dst.startswith("foot"):
        return sh[f"{s}tibia"] - sh[f"{s}foot"], dh[f"lowerleg01.{S}"] - dh[f"foot.{S}"]
    return None


# --------------------------------------------------------------------------------------------- retarget
def retarget(src_arm, dst_rig, start_frame=1, fps=24, scale_auto=True, in_place=False, face="start",
             src_range=None, smooth=1, ground=True, foot_lock=True, keep_source=False, name=None,
             shoulder_follow=0.3, scale=None, max_hip_drop=0.035):
    """Bake the source armature's motion onto the MPFB rig. Returns the new action (assigned to dst_rig).

    start_frame : first frame of the baked action on the rig.
    fps         : output frame rate (source time is resampled; 60 fps CMU -> 24 fps).
    scale_auto  : scale root translation by leg-length ratio (dst / src). `scale` overrides it.
    in_place    : drop horizontal root travel (keeps bob/sway in height).
    face        : 'start' rotates the clip so the performer faces the rig's -Y at the first frame;
                  None keeps the capture-volume heading; a number = extra yaw in degrees after 'start'.
    src_range   : (t0, t1) seconds of the source clip to use (None = all).
    smooth      : quaternion/position smoothing radius in output frames (kills 60->24 fps jitter).
    ground      : shift height so the planted foot sits at the rig's rest floor level.
    foot_lock   : detect planted feet and pin them with leg IK (removes residual sliding).
    max_hip_drop: hips may sink up to this (m) where a planted foot would otherwise be out of reach.
    shoulder_follow : fraction of the upper-arm swing (vs MPFB rest) given to shoulder01 (deltoid shape).
    """
    scene = bpy.context.scene
    src_fps = float(src_arm.get("mocap_fps", scene.render.fps))
    sact = src_arm.animation_data.action
    a0, a1 = sact.frame_range
    t_total = (a1 - a0) / src_fps
    t0, t1 = (0.0, t_total) if src_range is None else (max(0.0, src_range[0]), min(t_total, src_range[1]))
    n = int(math.floor((t1 - t0) * fps + 1e-6)) + 1

    sbones = src_arm.data.bones
    smw = src_arm.matrix_world
    srest = {b.name: _rot(smw @ b.matrix_local) for b in sbones}
    shead = {b.name: smw @ b.head_local for b in sbones}

    dbones = dst_rig.data.bones
    drest = {b.name: b.matrix_local.copy() for b in dbones}
    dhead = {b.name: b.head_local.copy() for b in dbones}
    dtail = {b.name: b.tail_local.copy() for b in dbones}

    # ---- rest alignment per mapped group (A-pose -> T-pose)
    groups = []
    for dsts, srcb, (sa, sb), (da, db) in MAP:
        if srcb not in sbones or any(d not in dbones for d in dsts):
            continue
        if not any(k in dsts[0] for k in LIMBS):
            # torso / neck / head / clavicle: both rests are neutral standing -> pure delta on MPFB rest
            groups.append((dsts, srcb, Matrix.Identity(3)))
            continue
        vs = shead[sb] - shead[sa]
        vd = (dtail[da] if db is None else dhead[db]) - dhead[da]
        sec = _secondary(dsts[0], shead, dhead, vs, vd)
        if sec is None:
            C = vd.normalized().rotation_difference(vs.normalized()).to_matrix()
        else:
            C = _frame(vs, sec[0]) @ _frame(vd, sec[1]).transposed()
        groups.append((dsts, srcb, C))

    # ---- leg-length ratio
    def chain_len(h, names):
        return sum((h[names[i + 1]] - h[names[i]]).length for i in range(len(names) - 1))
    src_leg = chain_len(shead, ["lfemur", "ltibia", "lfoot"])
    dst_leg = chain_len(dhead, ["upperleg01.L", "lowerleg01.L", "foot.L"])
    s = scale if scale is not None else (dst_leg / src_leg if scale_auto else 1.0)

    # ---- sample the source
    samples = []            # per frame: {srcbone: world rot}, root pos
    for k in range(n):
        t = t0 + k / fps
        f = a0 + t * src_fps
        scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        rots = {}
        for dsts, srcb, C in groups:
            rots[srcb] = _rot(smw @ src_arm.pose.bones[srcb].matrix)
        rm = smw @ src_arm.pose.bones[ROOT_SRC].matrix
        rots[ROOT_SRC] = _rot(rm)
        feet_s = {S: (smw @ src_arm.pose.bones[f"{S.lower()}foot"].head, smw @ src_arm.pose.bones[f"{S.lower()}toes"].head)
                  for S in ("L", "R")}
        samples.append((rots, rm.translation.copy(), feet_s))

    # ---- delta quaternions, smoothed
    names = [ROOT_SRC] + [g[1] for g in groups]
    dq = {nm: _quat_cont([(smp[0][nm] @ srest[nm].inverted()).to_quaternion() for smp in samples]) for nm in names}
    dq = {nm: _smooth_quats(v, smooth) for nm, v in dq.items()}
    rpos = _smooth_vecs([smp[1] for smp in samples], smooth)

    # ---- heading alignment
    yaw = Matrix.Identity(3)
    if face is not None:
        fwd = dq[ROOT_SRC][0].to_matrix() @ Vector((0, -1, 0))
        a = math.atan2(fwd.y, fwd.x)
        extra = math.radians(face) if isinstance(face, (int, float)) and not isinstance(face, bool) else 0.0
        yaw = Matrix.Rotation(-math.pi / 2 - a + extra, 3, "Z")
    yq = yaw.to_quaternion()

    # ---- root translation (hip centre)
    hip_rest_dst = dtail[ROOT_DST]                      # = pelvis heads
    src_hip_rest = shead[ROOT_SRC]
    p_start = rpos[0]
    hips = []
    for k in range(n):
        p = rpos[k]
        ref = Vector((p.x, p.y, src_hip_rest.z)) if in_place else Vector((p_start.x, p_start.y, src_hip_rest.z))
        off = s * (p - ref)
        hips.append(hip_rest_dst + yaw @ off)

    # ---- world (armature-space) target rotations per dst bone
    target = {}             # dst bone -> list of 3x3
    root_rest = _rot(drest[ROOT_DST])
    target[ROOT_DST] = [(yq @ dq[ROOT_SRC][k]).to_matrix() @ root_rest for k in range(n)]
    for dsts, srcb, C in groups:
        for d in dsts:
            R0 = _rot(drest[d])
            target[d] = [(yq @ dq[srcb][k]).to_matrix() @ C @ R0 for k in range(n)]

    # ---- shoulder follow: shoulder01 takes part of the upper arm's swing away from its rest direction
    # (MPFB is skinned in A-pose; dropping the arm 40 deg more otherwise pinches the deltoid upward)
    if shoulder_follow > 0:
        for S in ("L", "R"):
            sh, ua, la, chest = f"shoulder01.{S}", f"upperarm01.{S}", f"lowerarm01.{S}", "spine01"
            if not all(x in target for x in (sh, ua, chest)):
                continue
            rest_dir = dhead[la] - dhead[ua]
            ua_rest_inv = _rot(drest[ua]).inverted()
            ch_rest_inv = _rot(drest[chest]).inverted()
            for k in range(n):
                now = target[ua][k] @ ua_rest_inv @ rest_dir
                ref = target[chest][k] @ ch_rest_inv @ rest_dir
                D = ref.rotation_difference(now)
                part = Quaternion().slerp(D, shoulder_follow)
                target[sh][k] = part.to_matrix() @ target[sh][k]

    # ---- forward kinematics -> pose matrices (needed for basis + ground + foot lock)
    order = sorted(dbones, key=lambda b: len(b.parent_recursive))
    basis_static = {b.name: dst_rig.pose.bones[b.name].matrix_basis.copy() for b in dbones}

    def fk(k, root_head):
        P = {}
        for b in order:
            nm = b.name
            if b.parent is None:
                if nm == ROOT_DST:
                    P[nm] = Matrix.Translation(root_head) @ target[nm][k].to_4x4()
                else:
                    P[nm] = drest[nm] @ basis_static[nm]
                continue
            pp = P[b.parent.name]
            loc = pp @ drest[b.parent.name].inverted() @ drest[nm]
            if nm in target:
                P[nm] = Matrix.Translation(loc.translation) @ target[nm][k].to_4x4()
            else:
                P[nm] = loc @ basis_static[nm]
        return P

    def root_head_for(k):
        R = target[ROOT_DST][k]
        return hips[k] - R @ root_rest.inverted() @ (hip_rest_dst - dhead[ROOT_DST])

    feet = ["foot.L", "foot.R"]
    toes = [b.name for b in dbones if b.name.startswith("toe") and b.name.endswith(("-1.L", "-1.R", "-3.L", "-3.R"))]
    poses = [fk(k, root_head_for(k)) for k in range(n)]

    # ---- ground: planted foot at rest floor level
    if ground:
        def contact(P):
            zs = [P[f].translation.z for f in feet] + [(P[t] @ Vector((0, dbones[t].length, 0))).z for t in toes if t in P]
            return min(zs)
        rest_c = min([dhead[f].z for f in feet] + [dtail[t].z for t in toes])
        cs = sorted(contact(P) for P in poses)
        ref = cs[int(0.2 * (len(cs) - 1))]
        dz = rest_c - ref
        if os.environ.get("MOCAP_DEBUG"):
            print("MOCAP ground dz", round(dz, 3), "rest_c", round(rest_c, 3), "s", round(s, 3), "leg", round(dst_leg, 3), round(src_leg, 3))
        hips = [h + Vector((0, 0, dz)) for h in hips]
        poses = [fk(k, root_head_for(k)) for k in range(n)]

    # ---- foot lock: pin planted feet with two-bone IK
    if foot_lock and n > 4:
        contacts = _contacts([smp[2] for smp in samples], fps, s)
        # hips drop where a planted foot is out of reach (different hip/leg proportions), smoothed
        short = _foot_lock(poses, target, dbones, drest, contacts, dry=True)
        if max(short) > 0.002:
            R = 3
            spread = [max(short[max(0, k - 1):k + 2]) for k in range(n)]
            drop = [min(max_hip_drop, v.x) for v in _smooth_vecs([Vector((x, 0, 0)) for x in spread], R)]
            hips = [h - Vector((0, 0, d)) for h, d in zip(hips, drop)]
            if os.environ.get("MOCAP_DEBUG"):
                print("MOCAP hipdrop max", round(max(drop), 3), "mean", round(sum(drop) / n, 3))
            poses = [fk(k, root_head_for(k)) for k in range(n)]
        _foot_lock(poses, target, dbones, drest, contacts)
    else:
        contacts = None

    # ---- bases
    for nm in target:
        pb = dst_rig.pose.bones[nm]
        pb.rotation_mode = "QUATERNION"
    chans = {}
    frames = [start_frame + k for k in range(n)]
    for nm in target:
        b = dbones[nm]
        qs = []
        locs = []
        for k in range(n):
            P = poses[k]
            if b.parent is None:
                base = drest[nm]
            else:
                base = P[b.parent.name] @ drest[b.parent.name].inverted() @ drest[nm]
            B = base.inverted() @ P[nm]
            qs.append(B.to_quaternion())
            locs.append(B.translation)
        qs = _quat_cont(qs)
        for i in range(4):
            chans[(f'pose.bones["{nm}"].rotation_quaternion', i, nm)] = [q[i] for q in qs]
        if b.parent is None:
            for i in range(3):
                chans[(f'pose.bones["{nm}"].location', i, nm)] = [v[i] for v in locs]
    clip = src_arm.get("mocap_clip", sact.name)
    action = bpy.data.actions.new(name or f"{dst_rig.name}|{clip}")
    action.use_fake_user = True
    # reset bases so un-keyed state does not leak in
    for nm in target:
        pb = dst_rig.pose.bones[nm]
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
    _write(action, dst_rig, chans, frames)
    action["mocap_clip"] = clip
    if contacts:     # per-frame contact labels (h = heel planted, t = toe planted, . = free), for debugging
        for S in ("L", "R"):
            action[f"mocap_contacts_{S}"] = "".join({"heel": "h", "toe": "t", None: "."}[c] for c in contacts[S])
    action["mocap_scale"] = s
    if not keep_source:
        _remove_source(src_arm, sact)
    scene.frame_set(start_frame)
    return action


def _remove_source(arm, act):
    for o in list(arm.children):
        bpy.data.objects.remove(o, do_unlink=True)
    data = arm.data
    bpy.data.objects.remove(arm, do_unlink=True)
    if data and data.users == 0:
        bpy.data.armatures.remove(data)
    if act and act.users == 0:
        bpy.data.actions.remove(act)


def _contacts(src_feet, fps, scale, v_th=0.25, h_th=0.025, ht_th=0.03):
    """Per foot and frame: 'heel' (ankle planted), 'toe' (ball planted) or None, from the SOURCE motion,
    where contacts are clean. Thresholds in source metres (m/s for speed)."""
    n = len(src_feet)
    out = {}
    for S in ("L", "R"):
        ank = [f[S][0] for f in src_feet]
        toe = [f[S][1] for f in src_feet]
        W = int(fps)                     # local floor: rolling minimum over +-1 s (capture floors drift)
        amins = [min(p.z for p in ank[max(0, k - W):k + W + 1]) for k in range(n)]
        tmins = [min(p.z for p in toe[max(0, k - W):k + W + 1]) for k in range(n)]

        def speed(seq, k):
            a, b = max(0, k - 1), min(n - 1, k + 1)
            d = seq[b] - seq[a]
            return math.hypot(d.x, d.y) * fps / max(1, b - a)
        lab = []
        for k in range(n):
            if ank[k].z < amins[k] + h_th and speed(ank, k) < v_th:
                lab.append("heel")
            elif toe[k].z < tmins[k] + ht_th and speed(toe, k) < v_th:
                lab.append("toe")
            else:
                lab.append(None)
        # drop 1-frame blips
        for k in range(1, n - 1):
            if lab[k] != lab[k - 1] and lab[k] != lab[k + 1] and lab[k - 1] == lab[k + 1]:
                lab[k] = lab[k - 1]
        out[S] = lab
    return out


def _foot_lock(poses, target, dbones, drest, contacts, blend_n=3, floor=True, dry=False):
    """Pin planted feet: heel spans pin the ankle, toe spans pin the ball of the foot (the foot keeps its
    mocap rotation, so the heel peels up naturally around the pinned toe). Two-bone IK on thigh/shin."""
    n = len(poses)
    shortfall = [0.0] * n
    for S in ("L", "R"):
        thigh, thigh2 = f"upperleg01.{S}", f"upperleg02.{S}"
        shin, shin2 = f"lowerleg01.{S}", f"lowerleg02.{S}"
        foot, toeb = f"foot.{S}", f"toe3-1.{S}"
        lab = contacts[S]
        ank = [P[foot].translation.copy() for P in poses]
        toe = [(P[foot] @ drest[foot].inverted() @ drest[toeb]).translation for P in poses]
        a_rest = drest[foot].translation.z
        t_rest = drest[toeb].translation.z
        goal = [None] * n
        wgt = [0.0] * n
        k = 0
        prev_end = None          # (frame, locked ankle) of the previous span, to chain heel -> toe pins
        while k < n:
            if lab[k] is None:
                k += 1
                continue
            j = k
            while j + 1 < n and lab[j + 1] == lab[k]:
                j += 1
            kind = lab[k]
            pts = ank if kind == "heel" else toe
            mid = (k + j) // 2
            pin = sum((pts[i] for i in range(k, j + 1)), Vector()) / (j - k + 1)
            pin = Vector((pts[mid].x * 0.5 + pin.x * 0.5, pts[mid].y * 0.5 + pin.y * 0.5, pin.z))
            if prev_end is not None and prev_end[0] == k - 1:
                # contiguous with the previous span: continue from where that span left the foot
                pf, pa = prev_end
                pin = pa.copy() if kind == "heel" else pa + (toe[pf] - ank[pf])
            if floor:
                pin.z = a_rest if kind == "heel" else t_rest        # exactly on the rest floor
            for i in range(max(0, k - blend_n), min(n, j + blend_n + 1)):
                w = 1.0 if k <= i <= j else 1.0 - (k - i if i < k else i - j) / (blend_n + 1)
                w = w * w * (3 - 2 * w)
                off = (ank[i] - toe[i]) if kind == "toe" else Vector()
                g = pin + off
                if not (k <= i <= j) and kind == "heel" and floor:
                    g = Vector((g.x, g.y, max(g.z, ank[i].z)))
                if w > wgt[i]:
                    wgt[i], goal[i] = w, g
            prev_end = (j, goal[j].copy())
            k = j + 1
        L1 = (drest[shin].translation - drest[thigh].translation).length
        L2 = (drest[foot].translation - drest[shin].translation).length
        if dry:      # only measure how far the hips must drop so planted feet can be reached
            for k in range(n):
                if wgt[k] <= 0:
                    continue
                hip = poses[k][thigh].translation
                d = goal[k] - hip
                over = d.length - (L1 + L2) * 0.995
                if over > 0:
                    need = over / max(0.75, -d.normalized().z) * wgt[k]
                    shortfall[k] = max(shortfall[k], need)
            continue
        for k in range(n):
            P = poses[k]
            ank0 = P[foot].translation.copy()
            g = ank0.lerp(goal[k], wgt[k]) if wgt[k] > 0 else ank0.copy()
            if floor:          # no heel/toe below the floor, planted or swinging
                deficit = max(0.0, a_rest - g.z, t_rest - (g.z + toe[k].z - ank[k].z))
                g.z += deficit
                if wgt[k] <= 0 and deficit < 1e-4:
                    continue
            elif wgt[k] <= 0:
                continue
            hip = P[thigh].translation.copy()
            knee0 = P[shin].translation.copy()
            pole = knee0 + (knee0 - (hip + ank0) / 2).normalized() * 0.5 if (knee0 - (hip + ank0) / 2).length > 1e-4 \
                else knee0 + _rot(P[thigh]) @ Vector((0, 0, -0.5))
            knee, _ = _two_bone(hip, L1, L2, g, pole)
            r1 = (knee0 - hip).rotation_difference(knee - hip).to_matrix()
            for nm in (thigh, thigh2):
                target[nm][k] = r1 @ target[nm][k]
            ank_after = knee + r1 @ (ank0 - knee0)
            r2 = (ank_after - knee).rotation_difference(g - knee).to_matrix()
            for nm in (shin, shin2):
                target[nm][k] = r2 @ r1 @ target[nm][k]
            _refk_leg(P, target, dbones, drest, k, (thigh, thigh2, shin, shin2, foot))
    return shortfall


def _refk_leg(P, target, dbones, drest, k, chain):
    for nm in chain:
        b = dbones[nm]
        pp = P[b.parent.name]
        loc = pp @ drest[b.parent.name].inverted() @ drest[nm]
        P[nm] = Matrix.Translation(loc.translation) @ target[nm][k].to_4x4()


# --------------------------------------------------------------------------------------------- chaining
def _sample_action(action, rig, frames):
    """{(path, idx): [values]} for all curves of an action at given frames (holding the ends)."""
    out = {}
    for fc in fcurves(action):
        out[(fc.data_path, fc.array_index, fc.group.name if fc.group else "")] = [fc.evaluate(f) for f in frames]
    return out


def _root_at(vals, i, root=ROOT_DST):
    q = Quaternion([vals[(f'pose.bones["{root}"].rotation_quaternion', j, root)][i] for j in range(4)])
    l = Vector([vals[(f'pose.bones["{root}"].location', j, root)][i] for j in range(3)])
    return q, l


def _yaw_of(rig, q, root=ROOT_DST):
    """Heading (radians) of the root's forward (-Y in armature space) for a root basis quaternion."""
    R = _rot(rig.data.bones[root].matrix_local) @ q.to_matrix()
    f = R @ (_rot(rig.data.bones[root].matrix_local).inverted() @ Vector((0, -1, 0)))
    return math.atan2(f.y, f.x)


def blend(rig, clip_a, clip_b, at_frame, overlap=12, align=True, name=None):
    """Chain clip_b after clip_a: clip_b's first frame lands on `at_frame`, then a smooth crossfade of
    `overlap` frames (clip_a holds its last pose if it ends earlier). With align=True clip_b's root path
    is rotated/translated so it starts where (and facing where) clip_a is at `at_frame` (height kept).
    Returns a new baked action assigned to the rig; chain further by passing it back in as clip_a."""
    a0, a1 = clip_range(clip_a)
    b0, b1 = clip_range(clip_b)
    end = at_frame + (b1 - b0)
    frames = list(range(a0, end + 1))
    A = _sample_action(clip_a, rig, frames)
    B = _sample_action(clip_b, rig, [b0 + (f - at_frame) for f in frames])
    root = ROOT_DST
    if align:
        ia = frames.index(at_frame)
        qa, la = _root_at(A, ia)
        qb, lb = _root_at(B, ia)
        dyaw = _yaw_of(rig, qa) - _yaw_of(rig, qb)
        Ry = Quaternion((0, 0, 1), dyaw)
        R0 = _rot(rig.data.bones[root].matrix_local)
        # in armature space the root head = rest_head + R0 @ loc ; rotate B's motion about Z by dyaw
        head_rest = rig.data.bones[root].head_local
        ha = head_rest + R0 @ la
        hb = head_rest + R0 @ lb
        for i in range(len(frames)):
            q, l = _root_at(B, i)
            h = head_rest + R0 @ l
            rel = h - hb
            nh = Ry @ Vector((rel.x, rel.y, 0)) + Vector((ha.x, ha.y, h.z))
            nl = R0.inverted() @ (nh - head_rest)
            # world rot of root: R0 @ q ; new world = Ry @ R0 @ q  -> new basis = R0^-1 @ Ry @ R0 @ q
            nq = (R0.inverted() @ Ry.to_matrix() @ R0 @ q.to_matrix()).to_quaternion()
            for j in range(4):
                B[(f'pose.bones["{root}"].rotation_quaternion', j, root)][i] = nq[j]
            for j in range(3):
                B[(f'pose.bones["{root}"].location', j, root)][i] = nl[j]
    keys = set(A) | set(B)
    chans = {}
    bones = set(k[2] for k in keys)
    for bn in bones:
        qk = [(f'pose.bones["{bn}"].rotation_quaternion', j, bn) for j in range(4)]
        lk = [(f'pose.bones["{bn}"].location', j, bn) for j in range(3)]
        qs, ls = [], []
        for i, f in enumerate(frames):
            w = 0.0 if f < at_frame else (1.0 if f >= at_frame + overlap else (f - at_frame) / max(1, overlap))
            w = w * w * (3 - 2 * w)
            if all(k in A for k in qk) and all(k in B for k in qk):
                qa = Quaternion([A[k][i] for k in qk])
                qb = Quaternion([B[k][i] for k in qk])
                qs.append(qa.slerp(qb, w))
            elif all(k in A for k in qk) or all(k in B for k in qk):
                src = A if all(k in A for k in qk) else B
                qs.append(Quaternion([src[k][i] for k in qk]))
            if all(k in A for k in lk) and all(k in B for k in lk):
                la = Vector([A[k][i] for k in lk])
                lb = Vector([B[k][i] for k in lk])
                ls.append(la.lerp(lb, w))
        if qs:
            qs = _quat_cont(qs)
            for j in range(4):
                chans[qk[j]] = [q[j] for q in qs]
        if ls:
            for j in range(3):
                chans[lk[j]] = [v[j] for v in ls]
    act = bpy.data.actions.new(name or f"{clip_a.name}+{clip_b.name}")
    act.use_fake_user = True
    _write(act, rig, chans, frames)
    return act


def push_nla(rig, action, start, track=None, blend_in=0, blend_out=0, influence=1.0):
    """Alternative layering: put an action on an NLA track (e.g. a gesture clip over a base clip)."""
    ad = rig.animation_data or rig.animation_data_create()
    tr = ad.nla_tracks.new()
    tr.name = track or action.name
    st = tr.strips.new(action.name, int(start), action)
    st.blend_in, st.blend_out = blend_in, blend_out
    st.influence = influence
    return st


# --------------------------------------------------------------------------------------------- diagnostics
def foot_report(rig, frame_range=None, contact=0.025):
    """Quality numbers for a baked clip. Per foot: the contact point (ankle or toe, whichever is nearer its
    rest height) counts as planted when within `contact` m of it; reports the worst horizontal drift over a
    planted span (sliding), mean slide speed, floor penetration and knee hyper-extension frames."""
    sc = bpy.context.scene
    f0, f1 = frame_range or clip_range(rig.animation_data.action)
    mw = rig.matrix_world
    bones = rig.data.bones
    out = {}
    rows = {"L": [], "R": []}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        pb = rig.pose.bones
        for S in rows:
            ank = mw @ pb[f"foot.{S}"].head
            toe = mw @ pb[f"toe3-1.{S}"].head
            hip = mw @ pb[f"upperleg01.{S}"].head
            knee = mw @ pb[f"lowerleg01.{S}"].head
            rows[S].append((ank.copy(), toe.copy(), hip, knee))
    act = rig.animation_data.action if rig.animation_data else None
    for S, rr in rows.items():
        labels = act.get(f"mocap_contacts_{S}") if act else None
        if labels and len(labels) != len(rr):
            labels = None if f0 - 1 + len(rr) > len(labels) else labels[f0 - 1:f0 - 1 + len(rr)]
        a_rest = (mw @ bones[f"foot.{S}"].head_local).z
        t_rest = (mw @ bones[f"toe3-1.{S}"].head_local).z
        worst, speeds, run, prev = 0.0, [], None, None
        back = 0
        for fi, (ank, toe, hip, knee) in enumerate(rr):
            ha, ht = ank.z - a_rest, toe.z - t_rest
            if labels:       # use the source contacts baked by retarget(): h = heel, t = toe pivot
                lab = labels[fi]
                planted = lab in "ht"
                p = ank if lab == "h" else toe
                if run is not None and planted and fi > 0 and labels[fi - 1] != lab:
                    run = None
            else:
                p = ank if ha <= ht else toe
                planted = min(ha, ht) < contact
            if planted:
                if run is None:
                    run, prev = p.copy(), p.copy()
                else:
                    speeds.append(math.hypot(p.x - prev.x, p.y - prev.y) * 24)
                    prev = p.copy()
                worst = max(worst, math.hypot(p.x - run.x, p.y - run.y))

            else:
                run = None
            # knee: bent backwards if the knee sits behind the hip-ankle line (in the foot's forward dir)
            fwd = toe - ank
            fwd.z = 0
            if fwd.length > 1e-4 and (knee - (hip + ank) / 2).dot(fwd.normalized()) < -0.015:
                back += 1
        swing = [min(r[0].z - a_rest, r[1].z - t_rest) for i, r in enumerate(rr) if labels and labels[i] == "."]
        out[S] = {"worst_planted_drift_m": round(worst, 3),
                  "swing_peak_clearance_m": round(max(swing), 3) if swing else None,
                  "mean_slide_mps": round(sum(speeds) / len(speeds), 3) if speeds else 0.0,
                  "min_ankle_above_rest": round(min(r[0].z for r in rr) - a_rest, 3),
                  "min_toe_above_rest": round(min(r[1].z for r in rr) - t_rest, 3),
                  "knee_backward_frames": back}
    return out
