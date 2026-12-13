"""PenguinReturns v001 stage B: staging, acting, props and FX (keyed per beat), then the ONE camera (02c_camera.py).
blender -b a.blend --python 02_animate.py -- <out.blend> [vo.mp3]
Beat frames: BEAT below (2.4 words/s blocking from 0.3 s until the client VO arrives; every beat keyed in its own block).
Characters relocate only while the camera cannot see them (checked by the frustum test in 02c_camera.py)."""
import bpy, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 else None
random.seed(6)
sc = bpy.context.scene
O = bpy.data.objects
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
END = sc.frame_end
BEAT = json.load(open(os.path.join(HERE, "beats_blocking.json")))
B = {int(b["beat"]): b["frame"] for b in BEAT}
def bf(n, k=0): return int(B[n] + k)

# ---------------------------------------------------------------- terrain (same as 01_build)
def sand_h(x, y):
    if y >= 0: z = 0.055 * y - 0.0006 * y * y if y < 30 else 0.0
    elif y > -2: z = 0.13 * y
    elif y > -12: z = -0.26 + 0.5 * (y + 2)
    else: z = -5.26 + 0.03 * (y + 12)
    z = max(z, -6.5) if y < 0 else min(z, 1.25)
    z += 0.025 * math.sin(x * 1.7 + y * 0.6) * math.sin(y * 2.3 - x * 0.4)
    return z
def ground_z(x, y): return sand_h(x, y)

MAN, PENG = O["Man"], O["Peng"]
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
T_TOP, B_X, B_Y, B_H = sc["T_TOP"], sc["B_X"], sc["B_Y"], sc["B_H"]
PERCH = O["PerchRock"]

# ================================================================ rigs
CTRL = {}
CTRL["Man"] = make_human_ctrl(MAN); add_hand_limits(MAN)
for pb in MAN.pose.bones: pb.rotation_mode = 'QUATERNION'
for s in "LR":
    lo = MAN.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
MC = CTRL["Man"]; HM = Human(MC); HUM = {"Man": HM}
exec(open(HERE + "/lib_story.py").read())
PR = Rig(PENG)

def ray_top(obj, x, y, z0=5.0):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg)
    inv = obj.matrix_world.inverted()
    ok, loc, nrm, idx = e.ray_cast(inv @ Vector((x, y, z0)), inv.to_3x3() @ Vector((0, 0, -1)))
    return (obj.matrix_world @ loc).z if ok else None
def top_near(obj, x, y, r=0.16):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh()
    zs = [(obj.matrix_world @ v.co) for v in me.vertices]; e.to_mesh_clear()
    zs = [p.z for p in zs if (p.x - x) ** 2 + (p.y - y) ** 2 < r * r]
    return sorted(zs)[int(len(zs) * 0.7)] if zs else None
def feet_top(obj, x, y):
    """rock surface under the penguin's feet: ray casts on a small grid, median of the hits"""
    hs = [ray_top(obj, x + dx, y + dy) for dx in (-0.07, 0.0, 0.07) for dy in (-0.05, 0.0, 0.05)]
    hs = sorted(h for h in hs if h is not None)
    return hs[len(hs) // 2] if hs else None
PERCH_Z = feet_top(PERCH, -6.2, 0.15) or 0.3
import collections
log("perch top", PERCH_Z)
log("perch top", PERCH_Z)

# ================================================================ penguin helpers
PH = 0.62
def pq(yaw=0.0, pitch=0.0, roll=0.0):
    return Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y')
def p_root(f, pos, yaw=0.0, pitch=0.0, roll=0.0, pivot=0.0):
    """root at pos (feet), or rotating about a point `pivot` m above the feet (swimming: the body centre)"""
    R = pq(yaw, pitch, roll)
    p = Vector(pos)
    if pivot: p = p - (R.to_3x3() @ Vector((0, 0, pivot)))
    PR.key_world("root", f, Matrix.Translation(p) @ R @ PR.rest("root"))
def p_bone(n, f, seq): PR.key_rot(n, f, seq)
def p_pose(f, body=(0, 0, 0), head=(0, 0, 0), neck=(0, 0, 0), flip=(0, 0), flap=(0, 0), feet=None, tail=0.0):
    """body/head/neck: (X pitch fwd+, Y roll, Z yaw) deg; flip: raise L,R (deg out from the body); flap: forward/back (deg)"""
    p_bone("body", f, [("X", body[0] * 0.5), ("Y", body[1] * 0.6), ("Z", body[2] * 0.5)])
    p_bone("chest", f, [("X", body[0] * 0.5), ("Y", body[1] * 0.4), ("Z", body[2] * 0.5)])
    p_bone("neck", f, [("X", neck[0]), ("Y", neck[1]), ("Z", neck[2])])
    p_bone("head", f, [("X", head[0]), ("Y", head[1]), ("Z", head[2])])
    p_bone("flip1.L", f, [("Y", -flip[0]), ("X", flap[0])]); p_bone("flip1.R", f, [("Y", flip[1]), ("X", flap[1])])
    p_bone("flip2.L", f, [("Y", -flip[0] * 0.25)]); p_bone("flip2.R", f, [("Y", flip[1] * 0.25)])
    p_bone("tail", f, [("X", tail)])
    for s in "LR":
        d, rx = (feet or {}).get(s, (Vector((0, 0, 0)), 0.0))
        pb = PENG.pose.bones["foot." + s]
        pb.location = PR.rest("foot." + s).to_3x3().inverted() @ Vector(d); pb.keyframe_insert("location", frame=f, group="foot." + s)
        p_bone("foot." + s, f, [("X", rx)])

def p_swim_pose(f, beat_ph, flapamp=38, head=(0, 0, 0)):
    """body horizontal (root pitched 90), flippers out and beating, feet trailing"""
    b = flapamp * math.sin(beat_ph)
    p_bone("body", f, [("X", 0)]); p_bone("chest", f, [("Z", 0)])
    p_bone("neck", f, [("X", -38 + head[0] * 0.5), ("Z", head[2] * 0.5)]); p_bone("head", f, [("X", -42 + head[0] * 0.5), ("Z", head[2] * 0.5)])
    p_bone("flip1.L", f, [("Z", b), ("Y", -62)]); p_bone("flip1.R", f, [("Z", -b), ("Y", 62)])
    p_bone("flip2.L", f, [("Z", b * 0.4)]); p_bone("flip2.R", f, [("Z", -b * 0.4)])
    p_bone("tail", f, [("X", -10 + 6 * math.sin(beat_ph + 1))])
    for s in "LR":
        pb = PENG.pose.bones["foot." + s]; pb.location = Vector((0, 0, 0)); pb.keyframe_insert("location", frame=f, group="foot." + s)
        p_bone("foot." + s, f, [("X", -72)])

def p_walk(path, f0, f1, yaw_fn, stride=0.13, duty=0.55, lift=0.035, roll=9.0, step=2, head_fn=None, flip=(14, 14), speed_bob=0.012):
    """waddle: feet planted (counter-moved in the root frame), the body rolling side to side over the stance foot"""
    frames = list(range(f0, f1 + 1)); dist = [0.0]
    for a_, b_ in zip(frames, frames[1:]): dist.append(dist[-1] + (path(b_) - path(a_)).to_2d().length)
    for i, f in enumerate(frames):
        if (i % step) and i != len(frames) - 1: continue
        p = path(f); yw = yaw_fn(f)
        feet = {}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            c = (dist[i] / (2 * stride) + ph) % 1.0
            if c < duty:   # stance: foot moves back from +stride/2 to -stride/2 (forward is -Y in the root frame)
                u = c / duty; y = -stride / 2 + stride * u; z = 0.0
            else:
                u = (c - duty) / (1 - duty); y = stride / 2 - stride * smooth(u); z = lift * math.sin(math.pi * u)
            feet[s] = (Vector((0, y, z)), -8 * math.sin(math.pi * u) if c >= duty else 0.0)
        cyc = dist[i] / (2 * stride) * 2 * math.pi
        rl = roll * math.sin(cyc)
        bob = speed_bob * abs(math.sin(cyc))
        p_root(f, Vector((p.x, p.y, ground_z(p.x, p.y) + bob)), yaw=yw, roll=rl * 0.35)
        hd = head_fn(f) if head_fn else (0, 0, 0)
        p_pose(f, body=(4, rl * 0.65, 0), head=(hd[0], -rl * 0.6 + hd[1], hd[2]), flip=(flip[0] + 6 * math.sin(cyc), flip[1] - 6 * math.sin(cyc)), feet=feet)

def p_stand(f, pos, yaw, body=(0, 0, 0), head=(0, 0, 0), neck=(0, 0, 0), flip=(4, 4), flap=(0, 0), z=None):
    zz = ground_z(pos[0], pos[1]) if z is None else z
    p_root(f, Vector((pos[0], pos[1], zz)), yaw=yaw)
    p_pose(f, body=body, head=head, neck=neck, flip=flip, flap=flap)

def pvis(f, show):
    for o in (PENG, O["Peng.body"]): vis(o, f, show)

def T_key(o, f, t):
    """keyed time of a Ballistic FX object"""
    gm = o.modifiers["ballistic"]; inp = getattr(gm.properties.inputs, o["T_ID"])
    inp.value = t; inp.keyframe_insert("value", frame=f)
def burst(o, f, pos=None, dur=1.6):
    """one-shot FX: T 0 at f, dur at f+dur*60, linear"""
    if pos is not None:
        o.location = pos; o.keyframe_insert("location", frame=f - 1)
        for fc in iter_fcurves(o.animation_data.action):
            if fc.data_path == "location":
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    T_key(o, f - 1, 0.0); T_key(o, f, 0.0); T_key(o, f + int(dur * 60), dur)
    T_key(o, f + int(dur * 60) + 1, 0.0)
    for fc in iter_fcurves(o.animation_data.action):
        if "properties" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            for kp in fc.keyframe_points:
                if abs(kp.co.x - (f + int(dur * 60))) < 0.5: kp.interpolation = 'CONSTANT'

def mat_key(m, node, sock, f, val, kind="input"):
    n = m.node_tree.nodes[node]
    s = n.outputs[0] if kind == "output" else n.inputs[sock]
    s.default_value = val; s.keyframe_insert("default_value", frame=f)

# ================================================================ man helpers
def m_stand(f, pos, yaw, flex=3.0, side=0.0, stance=0.11, dz=0.0):
    p = Vector((pos[0], pos[1], ground_z(pos[0], pos[1])))
    stand(HM, MC, f, p, yaw, flex=flex, side=side, stance=stance, dz=p.z + dz)
def m_crouch(f, pos, yaw, depth=0.38, flex=24.0, stance=0.16, side=0.0, fwd=0.0):
    p = Vector((pos[0], pos[1], ground_z(pos[0], pos[1])))
    fw = yaw_dir(yaw)
    HM.key_root(f, Vector((p.x, p.y, HM.root_head.z - 0.015 + p.z - depth)) + fw * fwd, yaw=yaw, flex=flex, side=side)
    lf = Vector((-fw.y, fw.x, 0)); pts = {}
    for s_, sg in (("L", 1), ("R", -1)):
        a = MC.BN["foot." + s_].head_local
        pts[s_] = p + lf * sg * stance + Vector((0, 0, a.z)) + fw * 0.06
    plant_feet(MC, f, pts, yaw, pole_fwd=0.9)
def m_kneel(f, pos, yaw, depth=0.50, flex=10.0, kneel_side="R"):
    """one knee on the sand: front foot flat ahead, back foot behind on its toes, the back knee near the ground"""
    p = Vector((pos[0], pos[1], ground_z(pos[0], pos[1])))
    fw = yaw_dir(yaw); lf = Vector((-fw.y, fw.x, 0))
    HM.key_root(f, Vector((p.x, p.y, HM.root_head.z - 0.015 + p.z - depth)), yaw=yaw, flex=flex)
    for s_, sg in (("L", 1), ("R", -1)):
        back = (s_ == kneel_side)
        xy = (p + lf * sg * 0.14 + fw * (-0.30 if back else 0.30)).to_2d()
        HM.key_foot(s_, f, xy, yaw, lift=0.07 if back else 0.0, pitch=-55 if back else 0.0)
        key_pole(MC, s_, f, Vector((xy.x, xy.y, p.z + 0.5)) + fw * 0.9)
def m_spine(f, flex=0.0, twist=0.0, side=0.0): key_spine(MC, f, flex=flex, twist=twist, side=side)
def m_face(f, smile=0.0, jaw=0.0, brow=0.0, squint=0.0): key_face(MAN, f, smile=smile, jaw=jaw, brow=brow, squint=squint)
def m_hang(f, s="LR", swing=0.0, bend=0.45, out=0.0):
    for s_ in s: hang_hand(MC, s_, f, swing=swing, bend=max(bend, 0.4), out=out, lift=0.06)
def hands_knees(f):
    """both hands resting on his knees (elbows bent)"""
    fs(f); hd = Wh(MAN, "head"); fwd = (Wh(MAN, "eye.L") + Wh(MAN, "eye.R")) / 2 - hd; fwd.z = 0; fwd.normalize()
    for s_ in "LR":
        k = Wh(MAN, "lowerleg01." + s_) + fwd * 0.07 + Vector((0, 0, 0.04))
        apply_pose(MAN, s_, "relaxed", f)
        HM.key_hand(s_, f, k, (fwd * 0.4 + Vector((0, 0, -1))).normalized(), Vector((0, 0, -1))); man_pole(f, s_)
def m_vis(f, show):
    for o in [MAN] + list(MAN.children): vis(o, f, show)

def man_pole(f, s_):
    """elbow pole: below and outside the shoulder, a little behind (elbows down and out, never over the head)"""
    fs(f); sh = Wh(MAN, "upperarm01." + s_); hd = Wh(MAN, "head")
    fwd = (Wh(MAN, "eye.L") + Wh(MAN, "eye.R")) / 2 - hd; fwd.z = 0; fwd.normalize()
    lat = Vector((-fwd.y, fwd.x, 0)) * (1 if s_ == "L" else -1)
    key_pole(MC, s_, f, sh + Vector((0, 0, -0.55)) + lat * 0.45 - fwd * 0.25)

def peng_flank_points(f, side_off=0.150, z=0.30, back=0.0):
    """world points on the penguin's flanks (left/right of its facing), its facing and up vectors"""
    fs(f); M = PENG.matrix_world @ PENG.pose.bones["body"].matrix
    R = (PENG.matrix_world @ PENG.pose.bones["root"].matrix).to_3x3().normalized()
    fwd = R @ Vector((0, -1, 0)); up = R @ Vector((0, 0, 1)); lft = R @ Vector((1, 0, 0))
    base = (PENG.matrix_world @ PENG.pose.bones["root"].matrix).translation
    c = base + up * z + fwd * back
    return c + lft * side_off, c - lft * side_off, fwd, up, lft

def flank_dist(P, toward):
    """surface point of the penguin body from P along `toward` (ray cast on the evaluated body)"""
    body = O["Peng.body"]; upd(); dg = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dg)
    me = e.to_mesh(); from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([body.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear()
    hit = bvh.ray_cast(P, toward.normalized(), 1.0)
    return hit[0], hit[1]

def hands_on_penguin(f, man_side_map, z=0.30, back=0.0, finger="fwd", pose="cup_hold", skin=0.008):
    """both palms on the penguin's flanks at height z (m above its feet): ray-cast to the feather surface"""
    pL, pR, fwd, up, lft = peng_flank_points(f, side_off=0.25, z=z, back=back)
    for man_s, peng_side in man_side_map.items():
        P0 = pL if peng_side == "L" else pR
        toward = (-lft if peng_side == "L" else lft)
        hit, nrm = flank_dist(P0, toward)
        if hit is None: log("FLANK_MISS", f, man_s); continue
        fd = fwd if finger == "fwd" else (-up if finger == "down" else up)
        fd = (fd - toward.normalized() * fd.dot(toward.normalized())).normalized()
        apply_pose(MAN, man_s, pose, f)
        place_hand(MAN, man_s, f, hit, toward.normalized(), fd, skin=skin)
        man_pole(f, man_s)

# ================================================================ BEAT 1  (1-244) the oiled penguin on the rocks, scooped up
P_PERCH = Vector((-6.2, 0.15, PERCH_Z))
f0 = 1
# penguin: struggling on the perch, facing the land (+Y side, toward the camera), oil-black
for f in range(1, 176, 4):
    k = f / 60.0
    wob = math.sin(k * 7.0); jerk = math.sin(k * 13.0 + 1.0)
    slip = 0.0
    p_root(f, P_PERCH + Vector((0.01 * jerk, 0, 0)), yaw=180 + 8 * math.sin(k * 3.0), roll=4 * wob)
    feet = {"L": (Vector((0, 0.02 * max(0, math.sin(k * 6)), 0.015 * max(0, math.sin(k * 6)))), 0.0), "R": (Vector((0, 0, 0)), 0.0)}
    p_pose(f, body=(6 + 4 * jerk, 7 * wob, 0), head=(-10 + 14 * math.sin(k * 5.0), 12 * math.sin(k * 9.0), 15 * math.sin(k * 4.0)),
           neck=(-6, 0, 0), flip=(18 + 26 * max(0, math.sin(k * 8.0)), 18 + 26 * max(0, math.sin(k * 8.0 + 0.8))), feet=feet)
# man: walks in from the land side, crouches beside the rock (penguin's right), facing -X
M1 = Vector((-5.42, 0.23))
path1 = path_fn([(1, (-3.4, 2.2)), (40, (-4.3, 1.4)), (95, (-5.15, 0.4)), (112, (M1.x, M1.y))])
HM.walk(path1, lambda f: yaw_from_path(path1, 1, 112, end_yaw=-90)(f) if f < 104 else -90.0, 1, 112, stride=0.68)
walk_arms(MC, path1, 1, 108)
for f, d in ((112, 0.0), (128, 0.30), (150, 0.40)):
    m_crouch(f, M1, -90, depth=d, flex=14 + 30 * d, stance=0.15)
m_face(1, brow=0.6); m_face(110, brow=0.8, squint=0.0); m_face(150, brow=0.9)
look_at(MC, 60, P_PERCH + Vector((0, 0, 0.3))); look_at(MC, 112, P_PERCH + Vector((0, 0, 0.3))); look_at(MC, 150, P_PERCH + Vector((0, 0, 0.25)), limit=(70, 22))
# reach (hands come from his sides to the flanks), contact 158; the penguin faces +Y, its left is -X... flanks are -/+X sides
m_hang(112, bend=0.25); m_hang(128, bend=0.35)
p_root(176, P_PERCH, yaw=180); p_pose(176, body=(4, 0, 0), head=(-8, 0, 10), flip=(10, 10))
# penguin turned to face the camera/land (yaw 180): its left (+X rest) is world -X -> the man (at +X) holds its RIGHT flank with his
# left? He faces -X: his left hand is on the -Y side, his right on +Y. The penguin's front faces +Y: so man R -> penguin front side.
# Re-stage: the penguin turns side-on to him (yaw 90, facing +X toward the man? no: facing the camera +Y). Hands go on the
# penguin's back (-Y side) and front (+Y side)? -> cleaner: penguin turns to face the man's left (-Y)... keep simple:
# the man's palms press on the penguin's sides along Y (its back and chest) -> use flank_dist along +-Y.
def hold_world(f, back_pt_off=0.30):
    """man L hand on the penguin's back (-Y), R hand on its chest (+Y side), fingers pointing down/forward round it"""
    fs(f); base = (PENG.matrix_world @ PENG.pose.bones["root"].matrix).translation
    R = (PENG.matrix_world @ PENG.pose.bones["root"].matrix).to_3x3().normalized(); up = R @ Vector((0, 0, 1))
    c = base + up * back_pt_off
    for man_s, sgn in (("L", -1), ("R", 1)):
        start = c + Vector((0.08, sgn * 0.3, 0))
        toward = Vector((0, -sgn, 0))
        hit, nrm = flank_dist(start, toward)
        if hit is None: log("HOLD_MISS", f, man_s); continue
        fd = Vector((-0.75, 0, -0.65)).normalized()
        apply_pose(MAN, man_s, "relaxed", f)
        place_hand(MAN, man_s, f, hit, toward, fd, skin=0.016)
        man_pole(f, man_s)
for f in (158, 164, 170, 176):
    m_crouch(f, M1, -90, depth=0.40, flex=26, stance=0.15)
    hold_world(f)
# lift: the penguin rises in his hands to chest height as he stands (176 -> 236), then turns with him
lift = [(176, P_PERCH), (196, P_PERCH + Vector((0.05, 0.0, 0.18))), (222, P_PERCH + Vector((0.40, 0.02, 0.44))), (240, P_PERCH + Vector((0.50, 0.03, 0.48)))]
lp = lambda f: interp_mats([(k, Matrix.Translation(v)) for k, v in lift], f).translation
for f in range(176, 245, 4):
    u = smooth((f - 176) / 60.0)
    p_root(f, lp(f), yaw=180 - 20 * u)
    p_pose(f, body=(0, 0, 0), head=(-10 * u, 0, 15 * math.sin(f / 9.0)), flip=(12 + 22 * abs(math.sin(f / 5.0)) * (1 - u), 12 + 22 * abs(math.sin(f / 5.5)) * (1 - u)),
           feet={"L": (Vector((0, 0.01, 0.01 * math.sin(f / 3.0))), -10 * u), "R": (Vector((0, 0, 0)), -10 * u)})
    d = 0.40 * (1 - u)
    m_crouch(f, M1, -90, depth=d, flex=26 - 18 * u, stance=0.15 - 0.03 * u)
    hold_world(f)
look_at(MC, 200, P_PERCH + Vector((0.3, 0, 0.6))); look_at(MC, 240, P_PERCH + Vector((0.38, 0, 1.15)))
m_face(240, brow=0.9, smile=-0.15)
blinks(MAN, [60, 190])

# ================================================================ BEAT 2  (244-444) cleaning in the wash basin (yard table)
M2 = Vector((B_X, B_Y + 0.62)); P2 = Vector((B_X, B_Y, T_TOP + 0.03))
TC = bf(2)
# relocation behind the camera whip (frustum-checked in 02c): hold at 250, new place at 251
for o in (MAN, PENG): pass
m_stand(TC + 2, M2, 0.0, flex=22)
cut(MAN, TC + 5) if False else None
fpos = lambda f: P2
for f in range(TC + 2, bf(3) + 1, 4):
    k = (f - TC) / 60.0
    shake = math.sin(k * 9.0)
    p_root(f, P2, yaw=8 * math.sin(k * 1.3))
    p_pose(f, body=(3, 4 * shake, 0), head=(-6 + 8 * math.sin(k * 2.3), 6 * math.sin(k * 4.1), 18 * math.sin(k * 1.7)),
           flip=(16 + 10 * math.sin(k * 6.0), 16 + 10 * math.sin(k * 6.0 + 1.2)))
    m_stand(f, M2, 0.0, flex=24 + 2 * math.sin(k * 3), stance=0.13)
    # scrubbing: both palms on the penguin's flanks, moving in circles over its sides
    zz = 0.20 + 0.09 * (0.5 + 0.5 * math.sin(k * 7.0))
    bk = 0.035 * math.cos(k * 7.0)
    hands_on_penguin(f, {"L": "L", "R": "R"}, z=zz, back=bk, finger="fwd", pose="relaxed", skin=0.016)
    look_at(MC, f, P2 + Vector((0, 0, 0.35)))
m_face(TC + 6, brow=0.5); m_face(TC + 120, brow=0.2, smile=0.25); m_face(bf(3), smile=0.4)
blinks(MAN, [TC + 70, TC + 160])
# oil wipes off top-down, the black water clears, foam grows
pm = O["Peng.body"].data.materials[0]
for f, v in ((1, 1.0), (TC + 20, 1.0), (TC + 175, -0.05)):
    mat_key(pm, "OIL", None, f, v, kind="output")
mtw = bpy.data.materials["TubWater"]
for f, c in ((1, (0.01, 0.01, 0.01, 1)), (TC + 40, (0.01, 0.01, 0.01, 1)), (TC + 130, (0.15, 0.18, 0.2, 1)), (TC + 190, (0.30, 0.62, 0.80, 1))):
    mat_key(mtw, "TWB", "Base Color", f, c)
FOAM = O["TubFoam"]
for f, s_ in ((1, 0.0), (TC + 12, 0.0), (TC + 50, 1.0), (bf(3) - 40, 1.0), (bf(3) + 10, 0.0)):
    FOAM.scale = (s_, s_, max(s_, 0.01)); FOAM.keyframe_insert("scale", frame=f)
spl = O["Spl_Tub"]; spl.location = (B_X, B_Y, T_TOP + B_H * 0.6)
T_key(spl, TC + 10, 0.0); T_key(spl, bf(3) - 30, (bf(3) - 30 - TC - 10) / 60.0); T_key(spl, bf(3) - 29, 0.0)
for fc in iter_fcurves(spl.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ================================================================ BEAT 3  (444-769) feeding, healthy, the ocean
F3 = bf(3)
SARD = O["Sardine"]
COOL_MIN, COOL_MAX = Vector(sc["COOLER_MIN"]), Vector(sc["COOLER_MAX"])
cool_c = (COOL_MIN + COOL_MAX) / 2
# the fish: inside the cooler (hidden by the walls) until his left hand lifts it out by the tail
fish_rest = Matrix.Translation(Vector((cool_c.x, cool_c.y, COOL_MIN.z + 0.12))) @ Matrix.Rotation(math.radians(90), 4, 'X')
key_basis(SARD, 1, fish_rest); vis(SARD, 1, False); vis(SARD, F3 + 40, True)
for f in range(F3, bf(4) - 33, 4):
    k = (f - F3) / 60.0
    m_stand(f, M2, 0.0 if f < F3 + 40 else 8.0, flex=18, stance=0.13)
# left hand: into the cooler (F3+10..40), up with the fish (40..95), dangling over the beak (95..140), penguin snaps 140
m_hang(F3, s="R", bend=0.2)
hand_path = [(F3, None), (F3 + 30, cool_c + Vector((0, 0.02, 0.10))), (F3 + 46, cool_c + Vector((0, 0.02, 0.10))),
             (F3 + 80, cool_c + Vector((-0.12, -0.08, 0.32))), (F3 + 110, P2 + Vector((0.42, 0.06, 0.60))), (F3 + 142, P2 + Vector((0.38, 0.04, 0.58)))]
for f, P in hand_path[1:]:
    apply_pose(MAN, "L", "pinch", f)
    place_hand(MAN, "L", f, P, Vector((0, 0.2, -1)).normalized(), Vector((0, -1, -0.2)).normalized(), skin=0.01)
    man_pole(f, "L")
key_pole(MC, "L", F3 + 30, Vector((B_X + 0.9, B_Y + 0.9, T_TOP + 0.6)))
# the sardine rides the left hand (Child Of the wrist) from F3+46 to the snap
fs(F3 + 46)
pinch = (Wt(MAN, "finger1-3.L") + Wt(MAN, "finger2-3.L")) / 2
# the fish hangs head-down from the pinch: find its tail end (max local Y or Z) and put it in the fingers
fv = [v.co for v in SARD.data.vertices]; ax = max(range(3), key=lambda i: max(c[i] for c in fv) - min(c[i] for c in fv))
tail_local = max(fv, key=lambda c: c[ax]); head_local = min(fv, key=lambda c: c[ax])
Rf = (head_local - tail_local).to_track_quat('Y', 'Z')   # local tail->head direction -> world -Z
Mfix = Matrix.Rotation(math.radians(180), 4, 'X') if True else Matrix()
d_local = (head_local - tail_local).normalized()
q = d_local.rotation_difference(Vector((-1, 0, -0.15)).normalized())
Mf = Matrix.Translation(pinch) @ q.to_matrix().to_4x4() @ Matrix.Translation(-tail_local)
key_basis(SARD, F3 + 45, Mf)
owner_switch(SARD, F3 + 46, MAN, "wrist.L")
log("sardine owned", F3 + 46)
# the penguin: looks up, snaps (F3+140), gulps with the head back, then flaps (healthy) and hops
for f in range(F3, bf(4) - 33, 4):
    k = (f - F3) / 60.0
    if f < F3 + 120:
        hd = (-4 - 8 * smooth((f - F3 - 60) / 50.0), 0, 10 * math.sin(k * 3))
        p_stand(f, P2, 90 * smooth((f - F3 - 20) / 50.0), head=hd, neck=(hd[0] * 0.4, 0, 0), flip=(10, 10), z=P2.z)
    elif f < F3 + 150:
        u = (f - F3 - 120) / 30.0
        p_stand(f, P2, 90, head=(-12 + 18 * math.sin(math.pi * u), 0, 0), neck=(-6 + 14 * math.sin(math.pi * u), 0, 0), flip=(16, 16), z=P2.z)
    elif f < F3 + 190:
        u = (f - F3 - 150) / 40.0
        p_stand(f, P2, 90 * (1 - smooth(u)), head=(-55 * math.sin(math.pi * u), 0, 6 * math.sin(f / 3.0)), neck=(-25 * math.sin(math.pi * u), 0, 0), flip=(20, 20), z=P2.z)
    else:
        u = (f - F3 - 190) / 140.0
        fl = 45 + 35 * math.sin(k * 22.0)
        hop = 0.06 * max(0.0, math.sin(k * 11.0)) if f < F3 + 250 else 0.0
        p_root(f, P2 + Vector((0, 0, hop)), yaw=6 * math.sin(k * 2))
        p_pose(f, body=(-4, 5 * math.sin(k * 11.0), 0), head=(-12, 0, 20 * math.sin(k * 3)), flip=(fl, fl), flap=(10 * math.sin(k * 22.0), 10 * math.sin(k * 22.0)))
# the hand brings the fish's head to the beak tip at the snap (pinch point driven onto the target, 3 corrections)
def pinch_to(f, target):
    pb = MAN.pose.bones["IK_hand.L"]
    for _ in range(4):
        fs(f); cur = SARD.matrix_world @ head_local
        d = target - cur
        if d.length < 0.004: break
        M = W(MAN, "IK_hand.L").copy(); M.translation += d; MC.key_world("IK_hand.L", f, M)
    fs(f); log("fish head to beak", f, round((SARD.matrix_world @ head_local - target).length * 1000, 1), "mm")
for f in (F3 + 128, F3 + 140):
    fs(f); tip = Wt(PENG, "beak")
    pinch_to(f, tip + Vector((0.012, 0, 0.0)))
# fish into the beak at the snap: owner -> penguin head, then slide in and hide
fs(F3 + 141)
owner_switch(SARD, F3 + 141, PENG, "head")
fs(F3 + 141); M0 = SARD.matrix_world.copy()
vis(SARD, F3 + 143, False)
m_hang(F3 + 150, s="L", bend=0.25); m_hang(F3 + 200, s="LR", bend=0.15)
look_at(MC, F3 + 60, cool_c); look_at(MC, F3 + 110, P2 + Vector((0, 0, 0.6))); look_at(MC, F3 + 200, P2 + Vector((0.4, -1.2, 0.9)), limit=(60, 10)); look_at(MC, F3 + 250, P2 + Vector((0.3, -1.4, 0.8)), limit=(60, 10))
m_face(F3 + 100, smile=0.3, brow=0.3); m_face(F3 + 150, smile=0.9, brow=0.5); m_face(F3 + 260, smile=0.7)
blinks(MAN, [F3 + 30, F3 + 175, F3 + 280])

# ================================================================ BEAT 4  (769-1069) release at the water line; it follows him
F4 = bf(4)
R4 = Vector((0.6, 0.55)); M4 = Vector((0.6, 1.25))
for f in range(F4 - 30, F4 + 50, 4):
    m_crouch(f, M4, 0.0, depth=0.42, flex=30, stance=0.16)
    p_stand(f, R4, 0, head=(-6, 0, 12 * math.sin(f / 23.0)), flip=(8, 8))
    if f < F4 + 18:
        hands_on_penguin(f, {"L": "L", "R": "R"}, z=0.28, finger="fwd", pose="relaxed", skin=0.016)
# hands slide off and open (release), he rises, gestures to the sea, turns home
apply_pose(MAN, "L", "open_alarm", F4 + 34); apply_pose(MAN, "R", "open_alarm", F4 + 34)
m_hang(F4 + 50, bend=0.3)
for f, d in ((F4 + 50, 0.42), (F4 + 70, 0.2), (F4 + 90, 0.0)):
    m_crouch(f, M4, 0.0, depth=d, flex=30 * d / 0.42 + 4, stance=0.15)
m_stand(F4 + 96, M4, 0.0, flex=4)
# "go on": right arm sweeps toward the sea, palm open
apply_pose(MAN, "R", "flat_palm", F4 + 100)
HM.key_hand("R", F4 + 112, Vector((M4.x - 0.20, M4.y - 0.40, ground_z(M4.x, M4.y) + 1.00)), Vector((0, -1, -0.2)), Vector((0, 0, -1))); man_pole(F4 + 112, "R")
HM.key_hand("R", F4 + 132, Vector((M4.x - 0.30, M4.y - 0.42, ground_z(M4.x, M4.y) + 0.95)), Vector((-0.3, -1, -0.25)), Vector((0, 0, -1))); man_pole(F4 + 132, "R")
m_hang(F4 + 150, s="R", bend=0.28); m_hang(F4 + 110, s="L", bend=0.28)
m_stand(F4 + 140, M4, 0.0, flex=3)
look_at(MC, F4 + 20, R4.to_3d() + Vector((0, 0, 0.3))); look_at(MC, F4 + 110, Vector((0, -12, 0.8))); look_at(MC, F4 + 140, R4.to_3d())
m_face(F4 + 20, smile=0.5); m_face(F4 + 110, smile=0.3, brow=0.4)
# walk home (up the beach to the north-east), the penguin turns and waddles after him
path4 = path_fn([(F4 + 150, (M4.x, M4.y)), (F4 + 175, (M4.x + 0.15, M4.y + 0.5)), (F4 + 250, (M4.x + 1.2, M4.y + 2.4)), (F4 + 262, (M4.x + 1.3, M4.y + 2.55))])
HM.walk(path4, yaw_from_path(path4, F4 + 150, F4 + 262), F4 + 150, F4 + 262, stride=0.66)
walk_arms(MC, path4, F4 + 150, F4 + 258)
# he stops, turns round to it and laughs, hands on his knees
MEND = Vector((M4.x + 1.3, M4.y + 2.55))
for f, yw in ((F4 + 262, yaw_from_path(path4, F4 + 150, F4 + 262)(F4 + 262)), (F4 + 272, 60.0), (F4 + 282, -25.0)):
    m_stand(f, MEND, yw, flex=8)
for f in (F4 + 290, F4 + 298):
    m_stand(f, MEND, -25.0, flex=24)
for f in (F4 + 262, F4 + 272, F4 + 282):
    m_hang(f)
for f in (F4 + 290, F4 + 298):
    hands_knees(f)
look_at(MC, F4 + 282, Vector((M4.x + 0.9, M4.y + 1.6, 0.9)), limit=(70, 10)); look_at(MC, F4 + 298, Vector((M4.x + 0.8, M4.y + 1.4, 1.2)), limit=(70, 6))
m_face(F4 + 262, smile=0.4, brow=0.6); m_face(F4 + 282, smile=1.0, brow=0.8, jaw=0.35); m_face(F4 + 296, smile=1.0, jaw=0.5, squint=0.4)
blinks(MAN, [F4 + 60, F4 + 200])
# penguin: looks to the sea, turns (F4+150..175) and waddles after him to stop 0.6 m short
for f in range(F4 + 50, F4 + 160, 4):
    p_stand(f, R4, 0 + 30 * smooth((f - F4 - 140) / 20.0), head=(-8, 0, 14 * math.sin(f / 13.0)), flip=(10, 10))
ppath4 = path_fn([(F4 + 160, (R4.x, R4.y)), (F4 + 185, (R4.x + 0.05, R4.y + 0.25)), (F4 + 290, (M4.x + 1.0, M4.y + 1.9)), (F4 + 300, (M4.x + 1.03, M4.y + 1.98))])
p_walk(ppath4, F4 + 160, F4 + 300, yaw_from_path(ppath4, F4 + 160, F4 + 300), stride=0.12, head_fn=lambda f: (-10, 0, 0))

# ================================================================ BEAT 5  (1069-1219) into the sea
F5 = bf(5)
P5a = Vector((0.45, 1.25)); P5dive = Vector((0.15, -1.55))
ppath5 = path_fn([(F5 + 4, (P5a.x, P5a.y)), (F5 + 72, (0.18, -0.3)), (F5 + 92, (0.15, -0.7))])
p_walk(ppath5, F5 + 4, F5 + 92, lambda f: 0.0, stride=0.13, roll=10, head_fn=lambda f: (-4, 0, 0))
# the dive: a hop forward, belly down into the surf, gone under
for f in range(F5 + 92, F5 + 126, 2):
    u = (f - F5 - 92) / 34.0
    y = -0.7 - 1.0 * u - 0.6 * u * u; z = (1 - u) * ground_z(0.15, -0.7) + u * (-0.45) + 0.22 * math.sin(math.pi * min(1.0, u * 1.3))
    p_root(f, Vector((0.15, y, z)), yaw=0, pitch=85 * smooth(u * 1.6), pivot=0.28)
    p_pose(f, flip=(30 + 30 * u, 30 + 30 * u))
burst(O["Spl_Dive"], F5 + 110, pos=(0.15, -1.6, -0.1), dur=1.4)
pvis(1, True); pvis(F5 + 128, False)
# the man watches from the beach, waving
M5 = Vector((1.55, 2.3))
for f in range(F5 + 12, bf(6) - 43, 6):
    m_stand(f, M5, -15.0, flex=2)
apply_pose(MAN, "R", "open_alarm", F5 + 30)
for i, f in enumerate(range(F5 + 40, F5 + 130, 12)):
    HM.key_hand("R", f, Vector((M5.x - 0.25 + 0.08 * (i % 2), M5.y - 0.10, ground_z(M5.x, M5.y) + 1.78)), Vector((0.15 * (1 - 2 * (i % 2)), 0, 1)), Vector((0, 1, 0)))
m_hang(F5 + 104, s="R", bend=0.28); m_hang(F5 + 12, s="L", bend=0.28)
look_at(MC, F5 + 30, P5dive.to_3d() + Vector((0, 0, 0.2))); look_at(MC, F5 + 120, Vector((0.1, -3.5, 0.0)))
m_face(F5 + 30, smile=0.6, brow=0.4); m_face(F5 + 140, smile=0.2, brow=0.6)

# ================================================================ BEAT 6  (1219-1444) sunset: he thinks it has gone for good
F6 = bf(6)
M6 = Vector((1.1, 1.0))
path6a = path_fn([(F6 - 40, (M5.x, M5.y)), (F6 + 10, (M6.x, M6.y))])
HM.walk(path6a, lambda f: -15.0 + 0 * f, F6 - 40, F6 + 10, stride=0.6)
walk_arms(MC, path6a, F6 - 40, F6 + 6)
for f in range(F6 + 10, F6 + 118, 8):
    u = smooth((f - F6 - 40) / 60.0)
    m_stand(f, M6, 0.0, flex=4 + 12 * u)
    m_hang(f, bend=0.26 + 0.05 * u)
look_at(MC, F6 + 20, Vector((0.6, -12, 0.6))); look_at(MC, F6 + 80, Vector((0.6, -8, 0.1))); look_at(MC, F6 + 120, Vector((0.3, -3, -0.3)))
m_face(F6 + 10, brow=0.5, smile=0.0); m_face(F6 + 70, brow=-0.5, smile=-0.35); m_face(F6 + 120, brow=-0.6, smile=-0.3)
blinks(MAN, [F6 + 50, F6 + 150])
# he turns and walks home slowly, one look back
path6 = path_fn([(F6 + 120, (M6.x, M6.y)), (F6 + 140, (M6.x + 0.1, M6.y + 0.3)), (F6 + 205, (2.2, 3.3))])
HM.walk(path6, yaw_from_path(path6, F6 + 120, F6 + 205), F6 + 120, F6 + 205, stride=0.62)
walk_arms(MC, path6, F6 + 120, F6 + 204, amp=0.06)
look_at(MC, F6 + 185, Vector((0.5, -6, 0.4)), limit=(75, 30))
m_face(F6 + 190, brow=-0.4, smile=-0.2)

# ================================================================ BEAT 7  (1444-1669) months later: it bursts out of the surf
F7 = bf(7)
M7 = Vector((2.2, 3.3))
for f in range(F7 - 10, F7 + 120, 8):
    m_stand(f, M7, 150 * (1 - smooth((f - F7 + 10) / 40.0)) + 6 * math.sin(f / 30.0), flex=3)
    m_hang(f, bend=0.28)
look_at(MC, F7 + 40, Vector((2.0, -6, 0.5)))
P7 = Vector((2.0, -1.35))
pvis(F7 - 2, True)
for f in range(F7 - 2, F7 + 22, 2):
    u = (f - F7 + 2) / 24.0
    y = -2.0 + 1.4 * u; z = (1 - u) * (-0.4) + u * ground_z(P7.x, -0.6) + 0.5 * math.sin(math.pi * u)
    p_root(f, Vector((P7.x, y, z)), yaw=180, pitch=50 * (1 - u), pivot=0.28)
    p_pose(f, flip=(40, 40), head=(-10, 0, 0))
burst(O["Spl_Burst"], F7 + 2, pos=(P7.x, -1.9, -0.1), dur=1.4)
ppath7 = path_fn([(F7 + 22, (P7.x, -0.6)), (F7 + 38, (P7.x, -0.25)), (F7 + 185, (M7.x - 0.05, M7.y - 0.92)), (F7 + 196, (M7.x - 0.05, M7.y - 0.86))])
p_walk(ppath7, F7 + 22, F7 + 196, yaw_from_path(ppath7, F7 + 22, F7 + 196), stride=0.14, roll=11, head_fn=lambda f: (-8, 0, 0), flip=(22, 22))
# the man sees it: surprise, joy, crouches with open arms
m_face(F7 + 60, brow=1.0, jaw=0.45); m_face(F7 + 90, smile=1.0, brow=0.9, jaw=0.3); m_face(F7 + 170, smile=1.0, brow=0.6)
look_at(MC, F7 + 70, P7.to_3d() + Vector((0, 0, 0.3))); look_at(MC, F7 + 150, Vector((M7.x, M7.y - 1.6, 0.9)), limit=(70, 14))
for f, d in ((F7 + 130, 0.0), (F7 + 160, 0.34), (F7 + 190, 0.40), (F7 + 224, 0.40)):
    m_crouch(f, M7, 0.0, depth=d, flex=8 + 30 * d, stance=0.17)
apply_pose(MAN, "L", "open_alarm", F7 + 150); apply_pose(MAN, "R", "open_alarm", F7 + 150)
for f in (F7 + 160, F7 + 195, F7 + 224):
    fs(f); sh = {s_: Wh(MAN, "upperarm01." + s_) for s_ in "LR"}
    for s_, sg in (("L", 1), ("R", -1)):
        HM.key_hand(s_, f, sh[s_] + Vector((sg * 0.10, -0.36, -0.46)), Vector((0, -1, -0.6)), Vector((-sg, 0, 0.2)))
        man_pole(f, s_)
blinks(MAN, [F7 + 100, F7 + 200])
for f in range(F7 + 196, F7 + 226, 6):
    p_stand(f, (M7.x - 0.05, M7.y - 0.86), 180, head=(-18, 0, 10 * math.sin(f / 8.0)), flip=(25 + 15 * math.sin(f / 4.0), 25 + 15 * math.sin(f / 4.0)))

# ================================================================ BEAT 8  (1669-1869) year after year: back into the sea (camera dives with it)
F8 = bf(8)
for f, d in ((F8 + 10, 0.40), (F8 + 40, 0.1), (F8 + 60, 0.0)):
    m_crouch(f, M7, 0.0, depth=d, flex=8 + 30 * d, stance=0.16)
m_hang(F8 + 40, bend=0.15)
for f in range(F8 + 60, F8 + 200, 10):
    m_stand(f, M7, 0.0, flex=3); m_hang(f, bend=0.28)
apply_pose(MAN, "R", "open_alarm", F8 + 70)
HM.key_hand("R", F8 + 90, Vector((M7.x - 0.28, M7.y - 0.12, ground_z(M7.x, M7.y) + 1.78)), Vector((0.1, 0, 1)), Vector((0, 1, 0)))
HM.key_hand("R", F8 + 104, Vector((M7.x - 0.20, M7.y - 0.12, ground_z(M7.x, M7.y) + 1.78)), Vector((-0.1, 0, 1)), Vector((0, 1, 0)))
m_hang(F8 + 125, s="R", bend=0.28)
m_face(F8 + 60, smile=0.8, brow=0.4)
look_at(MC, F8 + 80, Vector((2.0, -1.5, 0.2)))
ppath8 = path_fn([(F8 + 6, (M7.x - 0.05, M7.y - 0.86)), (F8 + 30, (M7.x - 0.15, M7.y - 0.95)), (F8 + 100, (2.05, -0.7))])
for f in range(F8, F8 + 8, 4):
    p_stand(f, (M7.x - 0.05, M7.y - 0.86), 180, head=(-10, 0, 0))
p_walk(ppath8, F8 + 6, F8 + 100, yaw_from_path(ppath8, F8 + 6, F8 + 100), stride=0.14, roll=10)
P8d = Vector((2.05, -0.7))
for f in range(F8 + 100, F8 + 136, 2):
    u = (f - F8 - 100) / 36.0
    y = P8d.y - 1.2 * u - 0.7 * u * u; z = (1 - u) * ground_z(2.05, P8d.y) + u * (-0.32) + 0.2 * math.sin(math.pi * min(1.0, u * 1.3))
    p_root(f, Vector((2.05, y, z)), yaw=0, pitch=88 * smooth(u * 1.5), pivot=0.28)
    p_pose(f, flip=(40, 40))
burst(O["Spl_Dive2"], F8 + 118, pos=(2.05, -1.6, -0.1), dur=1.4)

# ================================================================ BEAT 9  (1869-2219) the ocean: years of swimming (underwater oner)
F9 = bf(9)
SWIM = [(F8 + 136, (2.05, -2.6, -0.32)), (F8 + 170, (1.6, -5.5, -1.5)), (F9 + 20, (0.8, -10.0, -2.6)), (F9 + 90, (-1.2, -18.0, -3.4)),
        (F9 + 160, (-0.5, -27.0, -3.6)), (F9 + 205, (2.6, -31.0, -3.6)), (F9 + 245, (5.6, -26.5, -3.4)), (F9 + 300, (5.0, -16.0, -3.0)),
        (F9 + 350, (3.2, -7.0, -1.6)), (bf(10) + 20, (2.2, -2.8, -0.35)), (bf(10) + 34, (2.1, -1.9, -0.05))]
sx = pchip([(f, p[0]) for f, p in SWIM]); sy = pchip([(f, p[1]) for f, p in SWIM]); sz = pchip([(f, p[2]) for f, p in SWIM])
def swim_pos(f): return Vector((sx(f), sy(f), sz(f)))
sc["SWIM"] = json.dumps(SWIM)
ph = 0.0
for f in range(F8 + 136, bf(10) + 36, 2):
    p = swim_pos(f); d = swim_pos(f + 2) - swim_pos(f - 2)
    if d.length < 1e-4: d = Vector((0, -1, 0))
    yaw = math.degrees(math.atan2(d.x, -d.y)); pitch = 90 - math.degrees(math.atan2(d.z, d.to_2d().length))
    sp = d.length / (4 / 60.0)
    ph += 2 * math.pi * 2 / 60.0 * (1.0 + sp / 4.0)
    roll = 10 * math.sin(f / 23.0)
    p_root(f, p, yaw=yaw, pitch=pitch, roll=roll, pivot=0.28)
    p_swim_pose(f, ph, flapamp=34, head=(4 * math.sin(f / 17.0), 0, 6 * math.sin(f / 29.0)))
# bubble trail behind it
bub = O["Bub_Dive"]
bub.parent = PENG; bub.parent_type = 'BONE'; bub.parent_bone = "tail"; bub.location = (0, 0, 0)
T_key(bub, F8 + 120, 0.0); T_key(bub, bf(10) + 30, (bf(10) + 30 - F8 - 120) / 60.0)
for fc in iter_fcurves(bub.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
bub.modifiers["ballistic"].show_viewport = True
# seasons: the water colour (fog + dome), keyed
UWC = bpy.data.node_groups["UW"].nodes["UWCOL"].outputs[0]; DOMEC = bpy.data.materials["UW_Dome"].node_tree.nodes["DOMECOL"].outputs[0]
SEASONS = [(1, (0.04, 0.52, 0.66)), (F9 - 10, (0.04, 0.55, 0.70)), (F9 + 70, (0.05, 0.56, 0.62)), (F9 + 110, (0.08, 0.50, 0.40)),
           (F9 + 170, (0.07, 0.46, 0.36)), (F9 + 210, (0.03, 0.26, 0.58)), (F9 + 270, (0.03, 0.25, 0.60)), (F9 + 310, (0.05, 0.60, 0.74)), (END, (0.05, 0.60, 0.74))]
for f, c in SEASONS:
    for s_ in (UWC, DOMEC):
        s_.default_value = (*c, 1); s_.keyframe_insert("default_value", frame=f)
# fish schools on the path (they part around the penguin), the turtle crossing
SCH = [O["School.%d" % i] for i in range(4)]
for o, (fa, fb, off, yaw) in zip(SCH, ((F9 + 30, F9 + 110, (3.8, 0, 1.0), 15), (F9 + 120, F9 + 200, (-3.8, 0, 1.1), -30),
                                       (F9 + 230, F9 + 300, (3.6, 0, 1.0), 40), (F9 + 300, F9 + 360, (-3.6, 0, 1.0), -10))):
    mid = swim_pos((fa + fb) / 2)
    for f, k in ((fa - 60, -1.0), (fa, -0.4), ((fa + fb) // 2, 0.0), (fb, 0.4), (fb + 60, 1.0)):
        o.location = mid + Vector(off) + Vector((math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0)) * 4.0 * k
        o.rotation_euler = (0, 0, math.radians(yaw)); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
TUR = O["Turtle"]
for f, k in ((F9 + 100, -1.0), (F9 + 230, 1.0)):
    c = swim_pos(F9 + 165)
    TUR.location = c + Vector((-6 * k, 5.0, 1.2 - 0.3 * k)); TUR.rotation_euler = (0, 0, math.radians(-90)); TUR.keyframe_insert("location", frame=f)
    TUR.keyframe_insert("rotation_euler", frame=f)

# ================================================================ BEAT 10 (2219-2525) the breach, home to the man, years older
F10 = bf(10)
M10 = Vector((2.25, 1.75))
burst(O["Spl_Breach"], F10 + 30, pos=(2.1, -1.85, 0.0), dur=1.4)
for f in range(F10 + 36, F10 + 56, 2):
    u = (f - F10 - 36) / 20.0
    p_root(f, Vector((2.1, -1.9 + 1.3 * u, (1 - u) * (-0.05) + u * ground_z(2.1, -0.6) + 0.45 * math.sin(math.pi * u))), yaw=180, pitch=50 * (1 - u), pivot=0.28)
    p_pose(f, flip=(35, 35), head=(-10, 0, 0))
ppath10 = path_fn([(F10 + 56, (2.1, -0.6)), (F10 + 72, (2.12, -0.3)), (F10 + 190, (M10.x - 0.02, M10.y - 0.72)), (F10 + 200, (M10.x - 0.02, M10.y - 0.66))])
p_walk(ppath10, F10 + 56, F10 + 200, yaw_from_path(ppath10, F10 + 56, F10 + 200), stride=0.13, roll=10, head_fn=lambda f: (-12, 0, 0), flip=(18, 18))
for f in range(F10 + 200, END + 1, 6):
    k = (f - F10) / 60.0
    p_stand(f, (M10.x - 0.02, M10.y - 0.66), 165, body=(0, 3 * math.sin(k * 2), 0), head=(-30 + 6 * math.sin(k * 1.5), 6 * math.sin(k * 2.3), 8 * math.sin(k * 1.1)),
            flip=(18 + 8 * math.sin(k * 3), 18 + 8 * math.sin(k * 3 + 1)))
# the man (grey now: AGE_MIX), kneeling on one knee, arms open, then his right hand on its back
for m_ in sc["GREY"]:
    n = bpy.data.materials[m_].node_tree.nodes["AGE_MIX"]
    for f, v in ((1, 0.0), (F10 - 40, 0.0), (F10 - 39, 0.25)):
        n.inputs["Factor"].default_value = v; n.inputs["Factor"].keyframe_insert("default_value", frame=f)
        for fc in iter_fcurves(bpy.data.materials[m_].node_tree.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for f in range(F10 - 30, F10 + 130, 10):
    m_kneel(f, M10, 0.0, flex=16)
apply_pose(MAN, "L", "relaxed", F10 - 30); apply_pose(MAN, "R", "relaxed", F10 - 30)
for f in range(F10 - 30, F10 + 140, 20):
    fs(f); sh = {s_: Wh(MAN, "upperarm01." + s_) for s_ in "LR"}
    for s_, sg in (("L", 1), ("R", -1)):
        HM.key_hand(s_, f, sh[s_] + Vector((sg * 0.04, -0.20, -0.40)), Vector((0, -0.4, -1)), Vector((0, 0, -1)))
        man_pole(f, s_)
apply_pose(MAN, "L", "open_alarm", F10 + 150); apply_pose(MAN, "R", "open_alarm", F10 + 150)
for f in (F10 + 150, F10 + 190):
    m_kneel(f, M10, 0.0, flex=18)
    fs(f); sh = {s_: Wh(MAN, "upperarm01." + s_) for s_ in "LR"}
    for s_, sg in (("L", 1), ("R", -1)):
        HM.key_hand(s_, f, sh[s_] + Vector((sg * 0.10, -0.36, -0.46)), Vector((0, -1, -0.6)), Vector((-sg, 0, 0.2)))
        man_pole(f, s_)
for f in range(F10 + 210, END + 1, 8):
    m_kneel(f, M10, 0.0, flex=26)
    # right hand on its back (palm down on the nape/back), left hand rests on his knee
    pL, pR, fwd, up, lft = peng_flank_points(f, side_off=0.0, z=0.95, back=0.06)
    hit, nrm = flank_dist(pL, Vector((0, 0, -1)))
    if hit is not None and hit.z - (PENG.matrix_world @ PENG.pose.bones['root'].head).z < 0.4: log('BACK_LOW', f); hit = None
    if hit is not None:
        apply_pose(MAN, "R", "relaxed", f)
        place_hand(MAN, "R", f, hit, Vector((0, 0, -1)), Vector((0, -1, -0.3)).normalized(), skin=0.016)
        man_pole(f, "R")
    m_hang(f, s="L", bend=0.35)
look_at(MC, F10 + 60, Vector((2.1, -1.0, 0.3))); look_at(MC, F10 + 200, Vector((M10.x, M10.y - 0.66, 0.5)))
look_at(MC, F10 + 260, Vector((M10.x, M10.y - 0.66, 0.6)), limit=(70, 18)); look_at(MC, END, Vector((M10.x + 0.4, M10.y - 1.2, 0.9)), limit=(70, 12))
m_face(F10, brow=0.5); m_face(F10 + 60, smile=0.8, brow=0.8, jaw=0.25); m_face(F10 + 200, smile=1.0, brow=0.5, squint=0.3); m_face(END, smile=0.9, squint=0.3)
blinks(MAN, [F10 + 100, F10 + 250])

# ================================================================ rocks splash, oil drips at the opening
burst(O["Spl_Rock"], 6, dur=1.6); burst(O["Spl_Rock2"], 95, dur=1.6); burst(O["Spl_Rock"], 175, dur=1.4)

# ================================================================ sky: day -> sunset (B6) -> morning (B7) -> golden end (B10)
W = sc.world.node_tree.nodes
def sky_key(f, hor, zen, cloud, skystr, sun_e, sun_col, sun_rot, disc_loc, disc_col):
    for n, c in (("HORIZON", hor), ("ZENITH", zen), ("CLOUD", cloud)):
        W[n].outputs[0].default_value = (*c, 1); W[n].outputs[0].keyframe_insert("default_value", frame=f)
    W["SKYSTR"].outputs[0].default_value = skystr; W["SKYSTR"].outputs[0].keyframe_insert("default_value", frame=f)
    sun = O["Sun"]; sun.data.energy = sun_e; sun.data.color = sun_col; sun.rotation_euler = sun_rot
    sun.data.keyframe_insert("energy", frame=f); sun.data.keyframe_insert("color", frame=f); sun.keyframe_insert("rotation_euler", frame=f)
    sd = O["SunDisc"]; sd.location = disc_loc; sd.keyframe_insert("location", frame=f)
    e = bpy.data.materials["SunDisc"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"]; e.default_value = (*disc_col, 1); e.keyframe_insert("default_value", frame=f)
DAY = ((0.70, 0.90, 1.0), (0.08, 0.45, 0.95), (1, 1, 1), 1.0, 4.2, (1.0, 0.95, 0.86), (math.radians(42), 0, math.radians(-150)), (60, -400, 160), (1.0, 0.95, 0.85))
SUNSET = ((1.0, 0.55, 0.25), (0.25, 0.22, 0.55), (1.0, 0.70, 0.55), 0.85, 2.6, (1.0, 0.55, 0.28), (math.radians(80), 0, math.radians(-170)), (30, -400, 14), (1.0, 0.55, 0.20))
DUSK = ((0.55, 0.32, 0.45), (0.10, 0.10, 0.32), (0.6, 0.45, 0.6), 0.55, 0.9, (0.8, 0.5, 0.5), (math.radians(88), 0, math.radians(-175)), (20, -400, -10), (1.0, 0.4, 0.2))
MORN = ((0.80, 0.92, 1.0), (0.12, 0.52, 0.98), (1, 1, 1), 1.05, 4.4, (1.0, 0.95, 0.88), (math.radians(45), 0, math.radians(-120)), (120, -400, 150), (1.0, 0.95, 0.85))
GOLD = ((1.0, 0.82, 0.55), (0.12, 0.42, 0.90), (1.0, 0.92, 0.80), 1.0, 3.8, (1.0, 0.80, 0.55), (math.radians(65), 0, math.radians(-160)), (40, -400, 60), (1.0, 0.75, 0.45))
for f, k in ((1, DAY), (bf(6) - 20, DAY), (bf(6) + 90, SUNSET), (bf(7) - 50, DUSK), (bf(7) - 20, DUSK), (bf(7) + 25, MORN), (bf(10) - 60, MORN), (bf(10), GOLD), (END, GOLD)):
    sky_key(f, *k)

# hidden relocations: hold the old place up to f, jump at the next key
def hold_cut(rig, f):
    """hidden relocation: hold every channel at its value of frame f (constant) until the next key"""
    ad = rig.animation_data
    for fc in iter_fcurves(ad.action):
        prev = [k for k in fc.keyframe_points if k.co.x <= f + 0.5]
        v = max(prev, key=lambda k: k.co.x).co.y if prev else fc.evaluate(f)
        if not any(abs(k.co.x - f) < 0.5 for k in fc.keyframe_points):
            fc.keyframe_points.add(1); kp = fc.keyframe_points[-1]; kp.co = (f, v); kp.handle_left = (f - 1, v); kp.handle_right = (f + 1, v)
            fc.update()
        for kp in fc.keyframe_points:
            if abs(kp.co.x - f) < 0.5: kp.interpolation = 'CONSTANT'
        nxt = [k for k in fc.keyframe_points if k.co.x > f + 0.5]
        if nxt:
            k0 = min(nxt, key=lambda k: k.co.x); k0.handle_left_type = 'VECTOR'
        fc.update()
for rig_, f_ in ((MAN, 244), (PENG, 244), (MAN, bf(4) - 34), (PENG, bf(4) - 34), (PENG, bf(5)), (MAN, bf(4) + 298)):
    hold_cut(rig_, f_)
sc["BEATS"] = BEAT
json.dump(LOG, open(os.path.join(os.path.dirname(OUT), "anim_log.json"), "w"), indent=0)
quat_continuity(MAN); quat_continuity(PENG)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_DONE", OUT)
