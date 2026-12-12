"""PenguinReturns v001, simplify round (on the VO-timed file, VO frames).
blender --factory-startup -b d.blend --python 05_fixes.py -- out.blend
Fixes by cutting and reframing, not rebuilding:
- every elbow bent >= ~25 deg (IK targets pulled toward the shoulder when the arm is nearly straight)
- heads apart in the wash (his spine extends), penguin out of his shirt during the lift (offset)
- laugh / smile keys, silver hair + a stoop for the older man
- rocks that pass in front of the lens removed
- the camera rebaked per frame with hard cuts (new pose keyed at the half frame, so motion blur never ghosts),
  reframes for head cuts, reaction shots of the man over every surface entry/exit of the penguin."""
import bpy, sys, math, json, os
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects; END = sc.frame_end
MAN, PENG, cam = O["Man"], O["Peng"], sc.camera; cd = cam.data
UP = Vector((0, 0, 1))
def fs(f):
    fi = int(math.floor(f)); sc.frame_set(fi, subframe=f - fi)
def wb(r, b, t=False): pb = r.pose.bones[b]; return r.matrix_world @ (pb.tail if t else pb.head)
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action; out = []
    for L in act.layers:
        for st in L.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
def fc_find(idb, path, idx=0):
    for fc in fcurves(idb):
        if fc.data_path == path and fc.array_index == idx: return fc
    return None
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def ramp_w(f, a, b, r):
    if f < a - r or f > b + r: return 0.0
    if f < a: return ss((f - (a - r)) / r)
    if f > b: return ss(((b + r) - f) / r)
    return 1.0
LOG = []
def log(*x): print("FIX", *x); LOG.append(" ".join(str(y) for y in x))

# ======================================================================= 1. bone-rotation offsets (additive, ramped)
def bone_keyframes(rig, bone):
    fc = fc_find(rig, f'pose.bones["{bone}"].rotation_quaternion', 0)
    return sorted({k.co.x for k in fc.keyframe_points}) if fc else []
def add_rot(rig, bone, a, b, r, axis, deg):
    """multiply the bone's local rotation by axis/deg (weighted by the ramp) on every key in range, plus guard keys"""
    pb = rig.pose.bones[bone]
    frames = [x for x in bone_keyframes(rig, bone) if a - r <= x <= b + r]
    frames = sorted(set(frames + [a - r, a, (a + b) / 2, b, b + r]))
    vals = []
    for f in frames:
        fs(f); vals.append((f, pb.rotation_quaternion.copy()))
    for f, q in vals:
        w = ramp_w(f, a, b, r)
        pb.rotation_quaternion = q @ Quaternion(Vector(axis), math.radians(deg * w))
        pb.keyframe_insert("rotation_quaternion", frame=f)
def head_gap(f):
    fs(f); return (wb(PENG, "head").lerp(wb(PENG, "head", True), .5) - wb(MAN, "head").lerp(wb(MAN, "head", True), .5)).length

# --- wash (VO 220-330): heads touch (0.14-0.19 m). Extend his upper spine and neck away from the penguin.
SP = ["spine03", "spine04", "spine05", "neck01"]
fs(280); g0 = head_gap(280)
best = None
for sgn in (1, -1):
    saved = {b: MAN.pose.bones[b].rotation_quaternion.copy() for b in SP}
    for b in SP: MAN.pose.bones[b].rotation_quaternion = saved[b] @ Quaternion((1, 0, 0), math.radians(5 * sgn))
    bpy.context.view_layer.update()
    g = (wb(PENG, "head").lerp(wb(PENG, "head", True), .5) - wb(MAN, "head").lerp(wb(MAN, "head", True), .5)).length
    for b in SP: MAN.pose.bones[b].rotation_quaternion = saved[b]
    if best is None or g > best[1]: best = (sgn, g)
SGN_BACK = best[0]
for b in SP: add_rot(MAN, b, 222, 330, 10, (1, 0, 0), 5.0 * SGN_BACK)
log("wash spine extension sign", SGN_BACK, "head gap at 280:", round(g0, 3), "->", round(head_gap(280), 3))

# --- older man at the end: a stoop (forward flex) from the breach to the end
for b in ["spine03", "spine04", "spine05"]: add_rot(MAN, b, 1676, END + 30, 14, (1, 0, 0), -3.5 * SGN_BACK)
for b in ["neck01", "neck02"]: add_rot(MAN, b, 1676, END + 30, 14, (1, 0, 0), -3.0 * SGN_BACK)
log("older stoop on spine03-05/neck from 1676")

# ======================================================================= 2. penguin out of his shirt during the lift (VO 150-200)
from mathutils.bvhtree import BVHTree
def bvh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
def overlap_count(f):
    fs(f); P = bvh(O["Peng.body"]); return len(P.overlap(bvh(O["Man.clothes"])))
rootfc = [fc_find(PENG, 'pose.bones["root"].location', i) for i in range(3)]
def peng_offset(a, b, r, amount):
    """push the penguin root away from his chest (horizontal), ramped; keys in range plus guards"""
    pb = PENG.pose.bones["root"]
    frames = sorted({k.co.x for fc in rootfc if fc for k in fc.keyframe_points if a - r <= k.co.x <= b + r} | {a - r, a, b, b + r})
    vals = []
    for f in frames:
        fs(f); away = (wb(PENG, "root") - wb(MAN, "spine05")); away.z = 0
        away = away.normalized() if away.length > 1e-4 else Vector((0, -1, 0))
        vals.append((f, pb.matrix.copy(), away))
    for f, M, away in vals:
        w = ramp_w(f, a, b, r); d_arm = PENG.matrix_world.inverted().to_3x3() @ (away * amount * w)
        fs(f); M2 = M.copy(); M2.translation += d_arm; pb.matrix = M2
        pb.keyframe_insert("location", frame=f)
ov0 = max(overlap_count(f) for f in (170, 180, 190))
peng_offset(160, 199, 8, 0.07)
def move_group(a, b, r, vec, bones):
    """move bones together by a world vector (ramped): the penguin root and the hand targets that hold it"""
    for rig, bn in bones:
        pb = rig.pose.bones[bn]
        fx = fc_find(rig, f'pose.bones["{bn}"].location', 0)
        frames = sorted({k.co.x for k in fx.keyframe_points if a - r <= k.co.x <= b + r} | {a - r, a, b, b + r})
        vals = []
        for f in frames:
            fs(f); vals.append((f, pb.matrix.copy()))
        for f, M in vals:
            w = ramp_w(f, a, b, r); M2 = M.copy(); M2.translation += rig.matrix_world.inverted().to_3x3() @ (vec * w)
            fs(f); pb.matrix = M2; pb.keyframe_insert("location", frame=f)
move_group(178, 195, 16, Vector((0, 0, 0.24)), [(PENG, "root"), (MAN, "IK_hand.L"), (MAN, "IK_hand.R")])
ov = max(overlap_count(f) for f in (170, 180, 190))
log("lift: penguin 7 cm off his shirt and lifted 24 cm to his chest with both hands; shirt overlap faces", ov0, "->", ov)

# ======================================================================= 3. faces: laugh (B4) and a warm smile at the snap
from lib_anim import key_face, nudge_q  # noqa: E402  (rest-relative face bone nudges)
for f, s_, j in ((740, 0.0, 0.0), (746, 1.0, 0.45), (752, 1.0, 0.25), (758, 1.0, 0.45), (764, 0.9, 0.3)):
    fs(f); key_face(MAN, f, smile=s_, jaw=j, brow=0.4 if s_ else 0.0, squint=0.5 if s_ else 0.0)
for f, s_ in ((418, 0.2), (424, 0.8), (446, 0.8)):
    fs(f); key_face(MAN, f, smile=s_, jaw=0.1, brow=0.3)
for b_, d_ in (("neck02", 6.0), ("head", 9.0)): add_rot(MAN, b_, 748, 762, 5, (1, 0, 0), d_ * SGN_BACK)
log("face keys: laugh 746-764 (head thrown back), smile 424-446")

# ======================================================================= 4. silver hair (was a flat mid grey that read as a cap)
for m_ in sc.get("GREY", []):
    n = bpy.data.materials[m_].node_tree.nodes.get("AGE_MIX")
    if not n: continue
    nt = bpy.data.materials[m_].node_tree
    tx = [x for x in nt.nodes if x.type == 'TEX_IMAGE'][0]
    bw = nt.nodes.new('ShaderNodeRGBToBW'); rp = nt.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.0; rp.color_ramp.elements[1].position = 0.15   # short01's texture is dark: map it up to silver
    rp.color_ramp.elements[0].color = (0.46, 0.45, 0.44, 1); rp.color_ramp.elements[1].color = (0.90, 0.89, 0.87, 1)
    nt.links.new(tx.outputs['Color'], bw.inputs['Color']); nt.links.new(bw.outputs['Val'], rp.inputs['Fac'])
    nt.links.new(rp.outputs['Color'], n.inputs['B'])
log("hair AGE_MIX colour -> salt-and-pepper silver from the hair texture strands")

# ======================================================================= 5. arms: no straight elbows
RELOC = (196, 534, 771)
def skip_arm(f, s):
    if any(R - 9 <= f <= R + 8 for R in RELOC): return True     # never key across a hidden relocation
    if s == "L" and 340 <= f <= 450: return True                 # the fish hand: the pinch to the beak stays exact
    return False
def arm_pull(s, min_bend=20.0, target_bend=27.0):
    pb = MAN.pose.bones["IK_hand." + s]
    fx = fc_find(MAN, f'pose.bones["IK_hand.{s}"].location', 0)
    frames = sorted(({k.co.x for k in fx.keyframe_points} if fx else set()) | set(float(x) for x in range(1, END + 1, 2)))
    n = 0
    for f in frames:
        if skip_arm(f, s): continue
        fs(f)
        S = wb(MAN, "upperarm01." + s); E = wb(MAN, "lowerarm01." + s); Wr = wb(MAN, "wrist." + s)
        bend = 180 - math.degrees((S - E).angle(Wr - E))
        if bend >= min_bend: continue
        u = (E - S).length; l = (Wr - E).length
        dmax = math.sqrt(u * u + l * l + 2 * u * l * math.cos(math.radians(target_bend)))
        T = wb(MAN, "IK_hand." + s)
        need = (T - S); D = need.length
        if D <= dmax: continue
        dW = (S + need.normalized() * dmax) - T
        M = pb.matrix.copy(); M.translation += MAN.matrix_world.inverted().to_3x3() @ dW; pb.matrix = M
        pb.keyframe_insert("location", frame=f); n += 1
    return n
for s in "LR":
    log("arm pull", s, "keys moved", arm_pull(s))
def arm_in(s, lim=0.19):
    """hanging hands (well below the shoulder, not on the penguin) come in toward the thighs: no A-pose"""
    pb = MAN.pose.bones["IK_hand." + s]; n = 0
    fx = fc_find(MAN, f'pose.bones["IK_hand.{s}"].location', 0)
    frames = sorted(({k.co.x for k in fx.keyframe_points} if fx else set()) | set(float(x) for x in range(1, END + 1, 2)))
    for f in frames:
        if skip_arm(f, s): continue
        fs(f)
        SL, SR = wb(MAN, "upperarm01.L"), wb(MAN, "upperarm01.R"); S = SL if s == "L" else SR
        T = wb(MAN, "IK_hand." + s)
        if T.z > S.z - 0.30: continue
        Pb = bvh(O["Peng.body"]); hit = Pb.find_nearest(wb(MAN, "wrist." + s))
        if hit[0] is not None and hit[3] < 0.15: continue
        X = SL - SR; X.z = 0; X.normalize(); C = (SL + SR) / 2
        o = (T - C).dot(X); want = lim if s == "L" else -lim
        if (s == "L" and o <= lim) or (s == "R" and o >= -lim): continue
        dW = X * (want - o)
        M = pb.matrix.copy(); M.translation += MAN.matrix_world.inverted().to_3x3() @ dW; pb.matrix = M
        pb.keyframe_insert("location", frame=f); n += 1
    return n
# (v003: hanging arms are natural at the source (lib_story.hang_hand); the old pull-toward-the-body pass is off,
#  it pressed the hands into the thighs)
def hold_reloc(R):
    for s in "LR":
        pb = MAN.pose.bones["IK_hand." + s]
        fs(R - 10); pre = pb.matrix.copy(); fs(R + 9); post = pb.matrix.copy()
        for f in range(R - 9, R):
            fs(f); pb.matrix = pre; pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion", frame=f)
        for f in range(R, R + 9):
            fs(f); pb.matrix = post; pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion", frame=f)
        for i in range(3):
            fc = fc_find(MAN, f'pose.bones["IK_hand.{s}"].location', i)
            for k in fc.keyframe_points:
                if R - 1 - 1e-3 <= k.co.x < R - 1e-3: k.interpolation = 'CONSTANT'
        for i in range(4):
            fc = fc_find(MAN, f'pose.bones["IK_hand.{s}"].rotation_quaternion', i)
            if fc:
                for k in fc.keyframe_points:
                    if R - 1 - 1e-3 <= k.co.x < R - 1e-3: k.interpolation = 'CONSTANT'
for R in RELOC: hold_reloc(R)
log("hand targets held still across the relocations", RELOC)
# ---- the feed: the fish stays in the beak after the snap and is swallowed (shrinks) before it hides
SAR = O["Sardine"]
for fc in fcurves(SAR):
    if fc.data_path in ("hide_render", "hide_viewport"):
        for k in fc.keyframe_points:
            if abs(k.co.x - 432.0) < 0.6: k.co.x = 438.0; k.handle_left.x = 437.5; k.handle_right.x = 438.5
s0 = SAR.scale.copy()
for f, k in ((431, 1.0), (434, 0.55), (437, 0.08)):
    SAR.scale = s0 * k; SAR.keyframe_insert("scale", frame=f)
log("fish snapped at 430.7, swallowed (shrinks) by 437, hidden at 438")
# ---- penguin neck twists (head turned back over the body): damp the neck/head rotation
def damp_rot(rig, bone, a, b, r, keep=0.35):
    pb = rig.pose.bones[bone]; vals = []
    for f in range(a - r, b + r + 1):
        fs(f); vals.append((f, pb.rotation_quaternion.copy()))
    for f, q in vals:
        w = ramp_w(f, a, b, r); pb.rotation_quaternion = q.slerp(Quaternion(), w * (1 - keep)) if True else q
        pb.keyframe_insert("rotation_quaternion", frame=f)
for b_ in ("neck", "head"):
    if b_ in PENG.pose.bones:
        damp_rot(PENG, b_, 292, 324, 8); damp_rot(PENG, b_, 446, 460, 6)
log("penguin neck/head twists damped at 292-324 and 446-460")

# ======================================================================= 6. rocks that pass in front of the lens: removed
def near_rocks():
    hits = {}
    for f in range(1, END + 1, 2):
        fs(f); cp = cam.matrix_world.translation; fw = -(cam.matrix_world.to_3x3() @ Vector((0, 0, 1)))
        for o in O:
            if not o.name.startswith(("UWRock", "Rock_")) or o.hide_render: continue
            c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
            rad = max((o.matrix_world @ Vector(b) - c).length for b in o.bound_box) * 0.7
            d = c - cp
            lim = 3.5 if cp.z < -0.12 else 1.2
            if d.length - rad < lim and d.normalized().dot(fw) > 0.2:
                v = world_to_camera_view(sc, cam, c)
                if -0.3 < v.x < 1.3 and -0.3 < v.y < 1.3: hits.setdefault(o.name, []).append(f)
    return hits
NR = near_rocks()
for nm, frs in NR.items():
    if nm.startswith("UWRock"):
        bpy.data.objects.remove(O[nm], do_unlink=True); log("removed lens-blocking rock", nm, frs[:3], "...")
    else:
        log("near rock kept (above water)", nm, frs[:3])

# ======================================================================= 7. the camera: bake, edit, rebake
N = END + 2
LOC, ROT, LENS = {}, {}, {}
for f in range(1, END + 1):
    fs(f); LOC[f] = cam.matrix_world.translation.copy(); ROT[f] = cam.matrix_world.to_quaternion(); LENS[f] = cd.lens
L2, R2, N2 = dict(LOC), dict(ROT), dict(LENS)
CUTS = set()       # frame c: the new pose starts at c (keyed at c-0.5 after a constant key at c-1)
def look(p, t): return (t - p).to_track_quat('-Z', 'Y')
def hold(a, b, src, cut_in=True, cut_out=False):
    for f in range(a, b + 1): L2[f], R2[f], N2[f] = LOC[src].copy(), ROT[src].copy(), LENS[src]
    if cut_in: CUTS.add(a)
    if cut_out: CUTS.add(b + 1)
def head_c(f): fs(f); return wb(MAN, "head").lerp(wb(MAN, "head", True), 0.45)
def face_dir(f):
    fs(f); d = (wb(MAN, "eye.L") + wb(MAN, "eye.R")) / 2 - wb(MAN, "head"); d.z = 0; return d.normalized()
def smooth(seq, k):
    out = []
    for i in range(len(seq)):
        w = seq[max(0, i - k): i + k + 1]; out.append(sum(w, Vector()) / len(w))
    return out
def clear_ray(p, t, me="Man"):
    dg = bpy.context.evaluated_depsgraph_get(); d = t - p; Lr = d.length
    hit, loc, n_, i_, ob, m_ = sc.ray_cast(dg, p, d.normalized(), distance=Lr - 0.12)
    if not hit: return True
    o = ob
    while o is not None and o.name not in ("Man", "Peng"): o = o.parent
    return o is not None and o.name == me
def face_shot(a, b, dist=1.25, side=0.45, dz=0.02, lens=45, push=0.20, prefer=1):
    """a reaction shot on the man's face, 3/4, static position with a slow push-in, aim follows the head"""
    m = (a + b) // 2; H = head_c(m); F = face_dir(m); S = F.cross(UP).normalized()
    pick = None
    for sgn in (prefer, -prefer):
        p = H + F * dist + S * side * sgn + UP * dz
        fs(m)
        if clear_ray(p, H) and pick is None: pick = sgn
    sgn = pick if pick is not None else prefer
    Hs = smooth([head_c(f) for f in range(a, b + 1)], 6)
    for i, f in enumerate(range(a, b + 1)):
        u = i / max(1, b - a); dd = dist - push * u
        p = Hs[i] * 0 + H + F * dd + S * side * sgn * (dd / dist) + UP * dz
        L2[f] = p; R2[f] = look(p, Hs[i] - UP * 0.02); N2[f] = lens
    CUTS.add(a); CUTS.add(b + 1)
    log("face shot", a, b, "side", sgn, "clear" if pick is not None else "NOT CLEAR")
def fit_lens(p, q, pts, lens_max, fill=0.82):
    R = q.to_matrix(); need = 0.0
    for x in pts:
        c = R.transposed() @ (x - p)
        if c.z >= -0.05: continue
        need = max(need, abs(c.y / c.z) / 18.0, abs(c.x / c.z) / 10.125)
    if need <= 0: return lens_max
    return min(lens_max, fill / need)
def fit_shot(a, b, pts_fn, yaw, pitch, lens=32, margin=0.80, dmin=1.2, k=12):
    """fixed view direction (deg), distance per frame so all points fit, smoothed"""
    y, pt = math.radians(yaw), math.radians(pitch)
    fw = Vector((math.sin(y) * math.cos(pt), math.cos(y) * math.cos(pt), math.sin(pt)))
    q = fw.to_track_quat('-Z', 'Y'); R = q.to_matrix()
    th, tw = 18.0 / lens * margin, 10.125 / lens * margin
    cps = []
    for f in range(a, b + 1):
        pts = pts_fn(f); c = sum(pts, Vector()) / len(pts); D = dmin
        for x in pts:
            l = R.transposed() @ (x - c)          # camera axes: x right, y up, -z forward
            D = max(D, abs(l.y) / th + l.z, abs(l.x) / tw + l.z)
        cps.append((c, D))
    cs = smooth([c for c, D in cps], k); Ds = [sum(D for c, D in cps[max(0, i - k): i + k + 1]) / len(cps[max(0, i - k): i + k + 1]) for i in range(len(cps))]
    for i, f in enumerate(range(a, b + 1)):
        p = cs[i] - fw * Ds[i]; L2[f] = p; R2[f] = q.copy(); N2[f] = lens
    CUTS.add(a); CUTS.add(b + 1)
    log("fit shot", a, b, "yaw", yaw, "pitch", pitch, "dist", round(min(Ds), 2), "-", round(max(Ds), 2))
def reaim(a, b, r, target_fn, pts_fn=None, k=6):
    T = smooth([target_fn(f) for f in range(a - r, b + r + 1)], k)
    for i, f in enumerate(range(a - r, b + r + 1)):
        w = ramp_w(f, a, b, r); p = LOC[f]; q = ROT[f].slerp(look(p, T[i]), w); R2[f] = q
        if pts_fn: N2[f] = LENS[f] * (1 - w) + fit_lens(p, q, pts_fn(f), LENS[f]) * w
    log("reaim", a, b)
def yaw_pitch_of(f):
    fw = ROT[f].to_matrix() @ Vector((0, 0, -1))
    return math.degrees(math.atan2(fw.x, fw.y)), math.degrees(math.asin(max(-1, min(1, fw.z))))
def man_pts(f):
    fs(f); return [wb(MAN, "head", True) + UP * 0.05, wb(MAN, "root") - UP * 0.25]
def man_peng_pts(f):
    fs(f); return [wb(MAN, "head", True) + UP * 0.06, wb(MAN, "head"), wb(PENG, "head", True) + UP * 0.03, wb(PENG, "root"), wb(MAN, "root")]

# --- B1 lift (150-195): penguin pressed into his chest at crotch height -> a two-shot of both heads, from the side, higher
F = face_dir(182); fw3 = -(Matrix.Rotation(math.radians(35), 3, 'Z') @ F)
fit_shot(150, 195, lambda f: (fs(f), [wb(MAN, "head", True) + UP * 0.05, wb(MAN, "head"), wb(PENG, "head", True) + UP * 0.02, wb(PENG, "chest")])[1],
         math.degrees(math.atan2(fw3.x, fw3.y)), -4, lens=40, margin=0.80, dmin=1.1)
# whip to the yard table: hard cut on the relocation frame (196)
hold(196, 198, 199)
# --- B2 logo shot: head cut at 332-363 -> re-aim between his head and the logo, lens opens to fit both
LG = O["Logo_Cooler"]
def logo_pts(f):
    fs(f); return [wb(MAN, "head", True) + UP * 0.05, LG.matrix_world @ Vector(LG.bound_box[0]), LG.matrix_world @ Vector(LG.bound_box[6])]
reaim(330, 366, 8, lambda f: sum(logo_pts(f), Vector()) / 3, logo_pts)
# --- B3 the snap (419-447): his warm smile, tight on the face (the fish leaves the frame below)
pass  # the feed is now a side-on two-shot (see side_shot below)
# --- B3->B4 whip: hold the table, hard cut on the relocation (534) to the shore pose
hold(524, 533, 523); hold(534, 556, 557)
# --- B4 laugh with the penguin beside him (738-764), then hard cut to the shore (penguin relocates at 765)
yw, pt = yaw_pitch_of(752)
if False: fit_shot(738, 764, lambda f: (fs(f), [wb(MAN, "head", True) + UP * 0.06, wb(MAN, "head"), wb(PENG, "head", True) + UP * 0.03, wb(PENG, "chest")])[1],
         yw, -4, lens=38, margin=0.82, dmin=1.4)
hold(765, 770, 771)
# --- B5: the penguin enters the surf (816-879) -> on the man watching (his standing shot), continuous from 880
def wave_pts(f):
    fs(f); return [wb(MAN, "head", True) + UP * 0.07, wb(MAN, "spine03"), wb(MAN, "wrist.L"), wb(MAN, "wrist.R"), wb(MAN, "head")]
yw8, pt8 = yaw_pitch_of(880)
fit_shot(796, 879, wave_pts, yw8, -3, lens=40, margin=0.84, dmin=1.6)
# --- B6: he walks off frame right (990-1031) -> keep him framed, head in
reaim(990, 1031, 10, lambda f: (fs(f), wb(MAN, "root").lerp(wb(MAN, "head", True), 0.55))[1], man_pts)
# --- B7: the burst out of the water (1032-1067) -> stay on him walking home, cut to the penguin on the sand
hold(1032, 1067, 1031)
# --- B7 reunion, head cut and crotch read (1234-1290) -> a wider two-shot from a little higher
# reunion 1165-1290: one side-on two-shot (see side_shot below)
# --- B8: the penguin walks back into the sea (1291-1365) -> his face watching it go; cut under water at 1366
face_shot(1278, 1365, dist=1.35, side=0.5, dz=0.04, lens=42, push=0.25)
# --- B10: the breach (1662-1691) -> on him kneeling, waiting; cut to the penguin on the sand at 1692
face_shot(1662, 1691, dist=1.0, side=0.35, dz=0.06, lens=55, push=0.10, prefer=-1)

def raise_cam(a, b, r, dz_max=1.6):
    """per frame the smallest lift (aim point kept) that puts the penguin's head below his crotch on screen; smoothed"""
    need = {}
    for f in range(a, b + 1):
        fs(f); p = L2[f]; fw = R2[f].to_matrix() @ Vector((0, 0, -1)); crotch = wb(MAN, "root") - UP * 0.12
        A = p + fw * max(1.0, (wb(MAN, "root") - p).dot(fw)); ph = wb(PENG, "head", True) + UP * 0.02
        best = dz_max
        for i in range(0, 17):
            dz = i * 0.1; p2 = p + UP * dz; q2 = look(p2, A); Rt = q2.to_matrix().transposed()
            c1 = Rt @ (ph - p2); c2 = Rt @ (crotch - p2)
            if c1.z >= -0.05 or c2.z >= -0.05: continue
            y1, y2 = c1.y / -c1.z, c2.y / -c2.z; x1, x2 = c1.x / -c1.z, c2.x / -c2.z
            if y1 < y2 - 0.10 or abs(x1 - x2) > 0.25: best = dz; break
        need[f] = best
    for f in range(a - r, b + r + 1):
        w = ramp_w(f, a, b, r); fc_ = min(b, max(a, f)); dz = max(need[g] for g in range(max(a, fc_ - 8), min(b, fc_ + 8) + 1)) * w
        if dz <= 0: continue
        fs(f); p = L2[f]; fw = R2[f].to_matrix() @ Vector((0, 0, -1))
        A = p + fw * max(1.0, (wb(MAN, "root") - p).dot(fw)); p2 = p + UP * dz
        L2[f] = p2; R2[f] = look(p2, A)
    log("raise cam", a, b, "max lift", round(max(need.values()), 2))

def side_shot(a, b, pitch=-8, lens=34, margin=0.80, dmin=1.6):
    """side-on two-shot: the penguin beside his legs in profile (no crotch read), camera on his face side"""
    m = (a + b) // 2; fs(m); ax = wb(PENG, "root") - wb(MAN, "root"); ax.z = 0; ax.normalize(); F = face_dir(m)
    best = None
    for sgn in (1, -1):
        fw = Matrix.Rotation(math.radians(90 * sgn), 3, 'Z') @ ax
        if best is None or fw.dot(F) < best[1]: best = (fw, fw.dot(F))
    fw = best[0]
    fit_shot(a, b, man_peng_pts, math.degrees(math.atan2(fw.x, fw.y)), pitch, lens=lens, margin=margin, dmin=dmin)
side_shot(640, 665); side_shot(1736, 1800, pitch=-6)
side_shot(738, 764, pitch=-5); side_shot(1165, 1277, pitch=-6)
def feed_pts(f):
    fs(f); return [wb(MAN, "head", True) + UP * 0.05, wb(MAN, "head"), wb(PENG, "head", True) + UP * 0.03, wb(PENG, "beak", True),
                   O["Sardine"].matrix_world.translation, wb(MAN, "wrist.L")]
def side_feed(a, b):
    """the camera direction that best shows BOTH his face and the penguin's beak meeting the fish (at the snap)"""
    m = 428; fs(m); F = face_dir(m)
    PF = wb(PENG, "beak", True) - wb(PENG, "head"); PF.z = 0; PF.normalize()
    best = None
    for k in range(0, 360, 10):
        y = math.radians(k); fw = Vector((math.sin(y), math.cos(y), 0))
        sc_ = min(-fw.dot(F), -fw.dot(PF))
        if best is None or sc_ > best[1]: best = (k, sc_)
    log("feed camera yaw", best[0], "min facing score", round(best[1], 2))
    fit_shot(a, b, feed_pts, best[0], -6, lens=40, margin=0.80, dmin=0.9)
side_feed(398, 447)
# finale: keep both whole in frame (the penguin was cut by the left edge)
for f in range(1830, END + 1):
    pass
T_end = smooth([(fs(f), (wb(MAN, "head") + wb(PENG, "head")) / 2)[1] for f in range(1820, END + 1)], 8)
for i, f in enumerate(range(1820, END + 1)):
    w = ramp_w(f, 1838, END + 20, 18); p = L2[f]; q = R2[f].slerp(look(p, T_end[i]), w); R2[f] = q
    fs(f); pts = [wb(MAN, "head", True) + UP * 0.05, wb(PENG, "head", True) + UP * 0.03, wb(PENG, "root"), wb(PENG, "chest") + (wb(PENG, "chest") - wb(MAN, "root")).normalized() * 0.15]
    N2[f] = N2[f] * (1 - w) + fit_lens(p, q, pts, N2[f], 0.86) * w
log("finale reframed on both heads, lens fit")
# underwater chase: shorter shutter (less streak blur), and at the fast move after the release
def shutter(f, v):
    sc.render.motion_blur_shutter = v; sc.keyframe_insert("render.motion_blur_shutter", frame=f)
try:
    for f, v in ((1, 0.5), (1594, 0.5), (1600, 0.18), (1660, 0.18), (1663, 0.5)): shutter(f, v)
    log("shutter 0.18 over 1600-1660")
except Exception as e:
    log("shutter keying failed", e)
# ---- rewrite the camera keys
cam.animation_data_clear(); cd.animation_data_clear(); cam.rotation_mode = 'QUATERNION'
prevq = None
for f in range(1, END + 1):
    q = R2[f]
    if prevq is not None and prevq.dot(q) < 0: q = -q
    R2[f] = q; prevq = q
def put(f, p, q, ln):
    cam.location = p; cam.rotation_quaternion = q; cd.lens = ln
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
for f in range(1, END + 1):
    if f in CUTS and f > 1:
        q = R2[f] if R2[f].dot(R2[f - 1]) >= 0 else -R2[f]
        put(f - 0.5, L2[f], q, N2[f])
    put(f, L2[f], R2[f], N2[f])
for fc in fcurves(cam) + fcurves(cd):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT' if (int(kp.co.x) + 1 in CUTS and abs(kp.co.x - round(kp.co.x)) < 1e-6) else 'LINEAR'
log("cuts", sorted(CUTS))
# ---- focus: the subject nearest the frame centre, median within each shot (never across a cut)
cd.dof.use_dof = True
raw = {}
for f in range(1, END + 1):
    fs(f); cm = cam.matrix_world; axis = -(cm.to_3x3() @ Vector((0, 0, 1))); cp = cm.translation
    cands = [wb(PENG, "head").lerp(wb(PENG, "head", True), 0.4), wb(MAN, "head").lerp(wb(MAN, "head", True), 0.5)]
    best = None
    for i_, c in enumerate(cands):
        d = c - cp
        if d.length < 0.05 or d.normalized().dot(axis) < 0.3: continue
        if i_ == 1 and cp.z < 0.0: continue
        ang = d.normalized().angle(axis) * (0.5 if i_ == 0 else 1.0)
        if best is None or ang < best[0]: best = (ang, d.dot(axis))
    raw[f] = best[1] if best else 6.0
seg = 0; segid = {}
for f in range(1, END + 1):
    if f in CUTS: seg += 1
    segid[f] = seg
for f in range(1, END + 1):
    w = [raw[g] for g in range(max(1, f - 6), min(END, f + 6) + 1) if segid[g] == segid[f]]
    dist = sorted(w)[len(w) // 2]; ln = N2[f]
    cd.dof.focus_distance = max(0.25, dist); cd.dof.aperture_fstop = 2.8 if ln >= 36 else (3.5 if ln >= 31 else 4.5)
    for g in ([f - 0.5] if f in CUTS and f > 1 else []) + [f]:
        cd.dof.keyframe_insert("focus_distance", frame=g); cd.dof.keyframe_insert("aperture_fstop", frame=g)
for fc in fcurves(cd):
    if "dof" in fc.data_path:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if (int(kp.co.x) + 1 in CUTS and abs(kp.co.x - round(kp.co.x)) < 1e-6) else 'LINEAR'
maxturn = 0
for f in range(2, END + 1):
    if f in CUTS: continue
    maxturn = max(maxturn, math.degrees(R2[f - 1].rotation_difference(R2[f]).angle))
log("max turn within shots (deg)", round(maxturn, 1))
json.dump(LOG, open(OUT + ".log.json", "w"), indent=0)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("FIXES_DONE", OUT)
