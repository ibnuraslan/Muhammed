"""WorldWalker v001 stage B: acting, props, the route line, the WORLD transitions and the ONE camera.
blender -b world.blend --python 03_animate.py -- <beats.json> <out.blend> [vo.mp3]
Every action is keyed from its beat's start frame (beats.json), so the film is rebuilt to the client VO by re-running
this script with the VO beat frames (character actions keep their real speed; only the waits change)."""
import bpy, sys, os, math, json, random
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"; HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read()); exec(open(PIPE + "/hand_poses.py").read()); exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_world.py").read()); exec(open(HERE + "/lib_build.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
BEATS, OUT = args[0], args[1]; VO = args[2] if len(args) > 2 else None
random.seed(20)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects; sc = bpy.context.scene
bj = json.load(open(BEATS))
B = {b["beat"]: (b["frame"], b["end_frame"]) for b in bj["beats"]}
END = bj["frame_end"]
sc.frame_start, sc.frame_end = 1, END
def Fb(b, t): return int(B[b][0] + round(t * 60))
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
WORLD = O["WORLD"]; CAM = O["CAM_Film"]; SUN = O["Sun"]

# ================================================================== rigs
CTRL, HUM = {}, {}
NAMES = ("WalkA", "WalkB", "WalkC", "WalkS", "Guard1", "Guard2", "Greeter")
for n in NAMES:
    r = O[n]; CTRL[n] = make_human_ctrl(r); add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
    HUM[n] = Human(CTRL[n])
exec(open(HERE + "/lib_story.py").read())
GZ_OFF = {"v": 0.0}
def ground_z(x, y): return drop(x, y) + GZ_OFF["v"]

def rig_vis(n, f, show):
    for o in [O[n]] + list(O[n].children): vis(o, f, show)
def window(n, f0, f1):
    rig_vis(n, 0, False); rig_vis(n, f0, True); rig_vis(n, f1, False)

# ---- walking helpers (site-local = Blender world while that site is current)
def walk_seg(n, pts, f0, f1, stride=0.72, lift=0.08, bob=0.02, lean=5.0, arms=True, amp=0.10, end_yaw=None):
    path = path_fn(pts); yf = yaw_from_path(path, f0, f1, end_yaw=end_yaw)
    HUM[n].walk(path, yf, f0, f1, stride=stride, duty=0.62, lift=lift, bob=bob, lean=lean, step=2)
    if arms: walk_arms(CTRL[n], path, f0, f1, stride=stride, amp=amp, step=4)
    return path, yf
def breathe_stand(n, f0, f1, pos, yaw, step=10, flex=3.0, seed=0.0):
    for f in list(range(f0, f1, step)) + [f1]:
        br = math.sin(2 * math.pi * f / 190.0 + seed)
        stand(HUM[n], CTRL[n], f, Vector((pos[0], pos[1], drop(pos[0], pos[1]) + GZ_OFF["v"])), yaw, flex=flex + 1.0 * br)

# ================================================================== props on the body
def attach_rucksack(n):
    bp = O["Rucksack_src"].copy(); bp.data = O["Rucksack_src"].data; bp.name = n + ".rucksack"; sc.collection.objects.link(bp)
    bp.hide_render = False; bp.hide_viewport = False
    r = O[n]; fs(-300)
    for pb in r.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    upd()
    sp = r.data.bones["spine03"]; hd = sp.head_local; sh = (r.data.bones["upperarm01.L"].head_local + r.data.bones["upperarm01.R"].head_local) / 2
    # rest faces -Y: the back is +Y. Asset +Y = harness side -> turn 180 so the harness lies on the back
    S = Matrix.Diagonal(Vector((0.62, 0.55, 0.92, 1.0)))
    M = Matrix.Translation((0, hd.y + 0.215, sh.z - 0.56)) @ Matrix.Rotation(math.pi, 4, 'Z') @ S
    bp.matrix_world = M
    c = bp.constraints.new('CHILD_OF'); c.target = r; c.subtarget = "spine03"
    c.inverse_matrix = (r.matrix_world @ r.data.bones["spine03"].matrix_local).inverted()
    lg = None
    if n == "WalkA":
        lg = O["Logo_Rucksack"]; lg.hide_render = False; lg.hide_viewport = False
        # on the outer panel (+Y at rest), upright, facing +Y
        zc = sh.z - 0.56 + 0.92 * 0.62 * 0.5
        ymax = max((bp.matrix_world @ v.co).y for v in bp.data.vertices if abs((bp.matrix_world @ v.co).z - zc) < 0.08 and abs((bp.matrix_world @ v.co).x) < 0.06)
        Mr = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).transposed().to_4x4() if False else Matrix(((-1, 0, 0, 0), (0, 0, 1, ymax + 0.006), (0, 1, 0, zc + 0.02), (0, 0, 0, 1)))
        lg.matrix_world = Mr
        cl = lg.constraints.new('CHILD_OF'); cl.target = r; cl.subtarget = "spine03"; cl.inverse_matrix = c.inverse_matrix.copy()
    return bp, lg
RUCK = {}
m_capg = mat("M_GuardCap", (0.16, 0.22, 0.10), rough=0.6); m_band = mat("M_CapBand", (0.55, 0.05, 0.04), rough=0.5); m_peak = mat("M_CapPeak", (0.04, 0.04, 0.04), rough=0.3, coat=0.6)
def guard_cap(n):
    r = O[n]; fs(-300)
    for pb in r.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    upd()
    pts = []
    for c in r.children:
        if c.type == 'MESH' and c.name.endswith(".body"):
            dg = bpy.context.evaluated_depsgraph_get(); ev_ = c.evaluated_get(dg)
            pts += [c.matrix_world @ v.co for v in ev_.data.vertices]
    hd = r.data.bones["head"].head_local
    top = max(p.z for p in pts if (p.xy - hd.xy).length < 0.13)
    zb = top - 0.085      # skull-fitted: the band sits on the hairline, the crown covers the hair
    ring = [p for p in pts if abs(p.z - zb) < 0.008 and (p.xy - hd.xy).length < 0.14]
    cx = sum(p.x for p in ring) / len(ring); cy = sum(p.y for p in ring) / len(ring)
    rad = max((p.xy - Vector((cx, cy))).length for p in ring) + 0.002
    parts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rad, depth=0.075, location=(cx, cy, zb + 0.0375)); cr = bpy.context.active_object
    cr.data.materials.append(m_capg); parts.append(cr)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rad * 1.22, depth=0.022, location=(cx, cy, zb + 0.083)); tp = bpy.context.active_object
    tp.data.materials.append(m_capg); parts.append(tp)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rad + 0.003, depth=0.02, location=(cx, cy, zb + 0.018)); bd = bpy.context.active_object
    bd.data.materials.append(m_band); parts.append(bd)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rad * 0.9, depth=0.008, location=(cx, cy - rad * 0.55, zb + 0.004)); pk = bpy.context.active_object
    pk.scale = (1.0, 0.75, 1.0); pk.rotation_euler = (math.radians(-12), 0, 0); pk.data.materials.append(m_peak); parts.append(pk)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = cr; bpy.ops.object.join(); cap_ = bpy.context.active_object; cap_.name = n + ".cap"
    bv_ = cap_.modifiers.new("b", 'BEVEL'); bv_.width = 0.004; bv_.segments = 2
    bpy.ops.object.shade_smooth()
    c = cap_.constraints.new('CHILD_OF'); c.target = r; c.subtarget = "head"; c.inverse_matrix = (r.matrix_world @ r.data.bones["head"].matrix_local).inverted()
    log("cap", n, "radius", round(rad, 3), "bottom", round(zb, 3))
    return cap_
CAPS = {n: guard_cap(n) for n in ("Guard1", "Guard2")}
for _n in ("Rucksack_src",):
    O[_n].hide_render = True; O[_n].hide_viewport = True
for _n in ("MiniPine", "MiniBroad"):
    O[_n].location = (0, 0, -3000)
for n in ("WalkA", "WalkB", "WalkC"):
    RUCK[n] = attach_rucksack(n)

# the machete: a wrap grip in WalkA's right hand (handle across the palm), Child Of the wrist
MACH = O["Machete"]; MACH.data.transform(Matrix.Scale(1.25, 4))
for m_ in MACH.data.materials:
    for n_ in m_.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED':
            n_.inputs["Metallic"].default_value = 1.0; n_.inputs["Roughness"].default_value = 0.22
            if not n_.inputs["Base Color"].is_linked: n_.inputs["Base Color"].default_value = (0.8, 0.82, 0.85, 1)
def handle_end(o):
    vs = [v.co for v in o.data.vertices]; ys = [v.y for v in vs]; y0, y1 = min(ys), max(ys); Lh = y1 - y0
    def zext(a, b):
        zz = [v.z for v in vs if a <= v.y <= b]; return (max(zz) - min(zz)) if zz else 0
    lo = zext(y0, y0 + 0.2 * Lh); hi = zext(y1 - 0.2 * Lh, y1)
    return (y0 + 0.09 * Lh, -1) if lo < hi else (y1 - 0.09 * Lh, 1)   # (grip y, sign of the handle end)
gy, gs = handle_end(MACH)
log("machete handle at y", round(gy, 3), "end sign", gs)
def wrap_axis_rel(rig, s, grip_local, axis_local=Vector((1, 0, 0)), fwd_local=None):
    Ww = calib(rig, s, "wrap_grip")
    wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.85) + n * 0.022
    A = a.normalized(); D = (d - A * d.dot(A)).normalized()
    al = Vector(axis_local).normalized()
    fl = Vector(fwd_local).normalized() if fwd_local is not None else (Vector((0, 1, 0)) if abs(al.y) < 0.9 else Vector((1, 0, 0)))
    fl = (fl - al * fl.dot(al)).normalized()
    Lp = Matrix((al, fl, al.cross(fl))).transposed(); Lw = Matrix((A, D, A.cross(D))).transposed()
    Rm = Lw @ Lp.inverted(); M = Rm.to_4x4(); M.translation = pc - Rm @ Vector(grip_local)
    return Ww.inverted() @ M
# handle axis = machete local -Y*gs... the blade points away from the handle end: blade toward -gs*Y; it runs across the palm
# toward the thumb side so the blade sticks out above the thumb; its edge (local -Z) faces along the fingers
R_MACH = wrap_axis_rel(O["WalkA"], "R", Vector((0, gy, 0)), axis_local=Vector((0, -gs, 0)), fwd_local=Vector((0, 0, -1)))
clear_keys_at(O["WalkA"], CAL)
cm = MACH.constraints.new('CHILD_OF'); cm.target = O["WalkA"]; cm.subtarget = "wrist.R"
cm.inverse_matrix = Matrix.Identity(4)
MACH.matrix_basis = Matrix.Identity(4)
fs(0)
# Child Of with identity inverse: world = wrist_world @ basis -> basis = R_MACH
key_basis(MACH, 0, R_MACH)

# ================================================================== the schedule
F1 = {}
# --- B1 Chile
F1["stomp"] = 14
WA_CH = [(1, (0.0, -0.32)), (14, (0.0, -0.05)), (60, (0.0, 0.55)), (280, (0.0, 5.24))]   # r3: ends before the jungle keys start
# --- B2 Jungle
J0 = Fb(2, -1.3); J1 = B[3][0] - 10   # r3: on him sooner after the globe
CHOP1 = Fb(2, 0.55); CHOP2 = Fb(2, 1.75)
# --- B3/B4 Bering
BER0 = B[3][0] + 40
TAKEOFF = Fb(3, 2.25); LAND = TAKEOFF + 26
GRAB = Fb(4, 2.15)
BOOM_DOWN = (Fb(4, 1.25), Fb(4, 1.65))
LEAD0, LEAD1 = Fb(5, 0.25), Fb(5, 3.47)
HG_FALL = (Fb(5, 2.97), Fb(5, 3.3))   # r3: rises as the camera leaves the guards
# --- B6 return
C_IN1 = Fb(6, 0.0); C_IN0 = Fb(5, 3.97); C_STEP = Fb(6, 2.6); C_OFF = Fb(6, 3.2)
# --- B7 swim
S0 = B[7][0] + 50
# --- B9 Europe
E0 = Fb(9, -1.1); E_STEP = Fb(9, 1.9)
E_LAND = B[8][0] + 205   # r3: lands in Europe early, walks the line up to E0
log("schedule", "J", J0, J1, "chops", CHOP1, CHOP2, "takeoff", TAKEOFF, LAND, "grab", GRAB, "lead", LEAD0, LEAD1, "C", C_IN0, C_STEP, C_OFF, "S0", S0, "E", E0, E_STEP)

# ================================================================== WalkA: Chile (1..330) and the jungle (J0..J1)
GZ_OFF["v"] = 0.0
# frame 1 is already in motion: the right boot is coming down onto the line start (heel strike at f14)
HA, CA = HUM["WalkA"], CTRL["WalkA"]
path_ch, yaw_ch = walk_seg("WalkA", WA_CH[1:], 14, 280, stride=0.74, amp=0.11)
# the stomp: frames 1..14, he stands on the left foot, the right boot descends hard onto the line start
for f in (1, 4, 8, 11, 14):
    u = (f - 1) / 13.0
    HA.key_root(f, Vector((0.0, -0.20 + 0.15 * u, drop(0, 0) + HA.root_head.z - 0.03 - 0.02 * u)), yaw=180, flex=6, side=-2)
    HA.key_foot("L", f, Vector((-0.10, -0.42)), 180, 0.0, 0.0)
    HA.key_foot("R", f, Vector((0.10, -0.05 - 0.12 * (1 - u))), 180, 0.22 * (1 - u) ** 1.6, -12 * (1 - u))
    hang_hand(CA, "L", f, swing=0.10, bend=0.25); hang_hand(CA, "R", f, swing=-0.10, bend=0.25)
window("WalkA", 1, 250)
rig_vis("WalkA", J0 - 25, True); rig_vis("WalkA", J1, False)
for o in RUCK["WalkA"]:
    if o: vis(o, 0, True); vis(o, 250, False); vis(o, J0 - 25, True); vis(o, J1, False)
for n in ("WalkB", "WalkC"):
    vis(RUCK[n][0], 0, False)
# jungle walk: y -3.6 -> 3.8, pausing for the two chops
JP = [(J0, (0.0, -4.2)), (CHOP1 - 24, (0.0, -2.15)), (CHOP1 + 14, (0.0, -1.95)), (CHOP2 - 24, (0.0, 0.45)), (CHOP2 + 14, (0.0, 0.65)), (J1, (0.0, 1.5))]
jpath = path_fn(JP); jyaw = yaw_from_path(jpath, J0, J1, end_yaw=180)
HA.walk(jpath, lambda f: 180.0, J0, J1, stride=0.62, duty=0.64, lift=0.07, bob=0.018, lean=7.0, step=2)
walk_arms(CA, jpath, J0, J1, stride=0.62, sides="L", amp=0.09, step=4)
# the right arm: machete carried low, then two chops (raise above the right shoulder, swing down-left through the vines)
def mach_hand(f, kind, u=0.0):
    fs(f); sh = Wh(O["WalkA"], "upperarm01.R"); fwd = Vector((0, 1, 0)); rt = Vector((1, 0, 0))
    if kind == "carry":
        W_ = sh + Vector((0.10, 0.18, -0.46)); d = (fwd * 0.8 + Vector((0, 0, -0.6))).normalized(); n = -rt
        pole = sh + Vector((0.35, -0.35, -0.25))
    elif kind == "raise":
        W_ = sh + Vector((0.30, 0.02, 0.24)); d = (Vector((0, 0, 1)) * 0.75 + fwd * 0.35 + rt * 0.1).normalized(); n = -rt
        pole = sh + Vector((0.55, -0.2, 0.05))
    else:   # strike: down and across in front of him, at arm's length
        W_ = sh + Vector((0.02 - 0.20 * u, 0.50, -0.12 - 0.30 * u)); d = (fwd * 0.75 + Vector((0, 0, -0.35)) - rt * 0.35 * u).normalized(); n = -rt
        pole = sh + Vector((0.55, 0.0, -0.25))
    apply_pose(O["WalkA"], "R", "wrap_grip", f)
    HA.key_hand("R", f, W_, d, n, pole=pole)
for f in range(J0, J1 + 1, 4):
    near = min(abs(f - CHOP1), abs(f - CHOP2))
    c0 = CHOP1 if abs(f - CHOP1) < abs(f - CHOP2) else CHOP2
    if near > 28: mach_hand(f, "carry")
for c0 in (CHOP1, CHOP2):
    mach_hand(c0 - 26, "carry"); mach_hand(c0 - 16, "raise"); mach_hand(c0 - 5, "raise")
    mach_hand(c0, "strike", 0.45); mach_hand(c0 + 4, "strike", 1.0); mach_hand(c0 + 10, "strike", 1.0); mach_hand(c0 + 22, "carry")
vis(MACH, 0, False); vis(MACH, J0 - 25, True); vis(MACH, J1, False)
# his face: strain on each chop, head toward the vines
for c0 in (CHOP1, CHOP2):
    key_face(CA.o, c0 - 12, jaw=0.0, brow=0.0); key_face(CA.o, c0, jaw=0.25, brow=-0.6, squint=0.5); key_face(CA.o, c0 + 18, jaw=0.05, brow=0.0)

# vines: on each chop the bottom halves of that row fall over and drop, the top halves swing
def vine_fall(row, f0):
    for k in range(5):
        top = O.get("Vine_%d_%d_top" % (row, k)); bot = O.get("Vine_%d_%d_bot" % (row, k))
        if not bot: continue
        sp = bot.data.splines[0].points; p_cut = Vector(sp[0].co[:3]); p_end = Vector(sp[-1].co[:3])
        Fs = FR["JUNGLE"]; Fi = Fs.inverted()
        lc = Fi @ p_cut; le = Fi @ p_end
        side = 1 if k % 2 == 0 else -1
        for i, (df, ang, dz) in enumerate(((0, 0, 0), (4, 12, 0.05), (10, 45, 0.25), (16, 80, 0.55), (22, 88, 0.9))):
            f = f0 + df + k
            piv = Vector((le.x, le.y, le.z))
            dzc = min(dz, max(0.0, le.z - 0.03))
            Rl = Matrix.Translation(piv - Vector((0, 0, dzc))) @ Matrix.Rotation(math.radians(side * ang), 4, 'Y') @ Matrix.Translation(-piv)
            M = Fs @ Rl @ Fi
            bot.matrix_basis = M; bot.keyframe_insert("location", frame=f); bot.keyframe_insert("rotation_euler", frame=f); bot.keyframe_insert("scale", frame=f)
            if i == 0:
                bot.keyframe_insert("location", frame=0); bot.keyframe_insert("rotation_euler", frame=0)
        if top:
            ltop = Fi @ Vector(top.data.splines[0].points[0].co[:3])
            sd = 1 if ltop.x >= 0.05 else -1
            for df, ang in ((0, 0), (5, 40), (12, 78), (24, 70), (40, 74)):
                Rl = Matrix.Translation(ltop) @ Matrix.Rotation(math.radians(-sd * ang), 4, 'Y') @ Matrix.Translation(-ltop)
                top.matrix_basis = Fs @ Rl @ Fi; top.keyframe_insert("location", frame=f0 + df); top.keyframe_insert("rotation_euler", frame=f0 + df)
vine_fall(0, CHOP1 + 1); vine_fall(1, CHOP2 + 1)
# leaf burst on each chop: small leaves flung out of the cut
m_leaf = bpy.data.materials.get("M_VineLeaf")
LEAVES = []
for c0, yrow in ((CHOP1, -1.2), (CHOP2, 1.6)):
    for k in range(12):
        bpy.ops.mesh.primitive_plane_add(size=0.07); lf = bpy.context.active_object; lf.name = "Leaf_%d_%d" % (c0, k)
        lf.data.materials.append(m_leaf); lf.parent = WORLD
        rnd = random.Random(c0 * 31 + k)
        p0 = Vector((rnd.uniform(-0.4, 0.5), yrow + rnd.uniform(-0.1, 0.1), rnd.uniform(1.0, 1.5)))
        v0 = Vector((rnd.uniform(-1.2, 1.2), rnd.uniform(0.3, 1.5), rnd.uniform(0.5, 2.0)))
        lf.rotation_mode = 'XYZ'
        for i, df in enumerate(range(0, 46, 3)):
            t = df / 60.0; p = p0 + v0 * t + Vector((0, 0, -4.9 * t * t))
            if p.z < 0.02: p.z = 0.02
            lf.matrix_basis = FR["JUNGLE"] @ Matrix.Translation(p) @ Matrix.Rotation(t * 9 + k, 4, Vector((1, 0.5, 0.2)).normalized())
            lf.keyframe_insert("location", frame=c0 + df); lf.keyframe_insert("rotation_euler", frame=c0 + df)
        vis(lf, 0, False); vis(lf, c0, True); vis(lf, J1, False)
        LEAVES.append(lf)

# ================================================================== WalkB: the floe run, the jump, the shore, the arrest
HB_, CB_ = HUM["WalkB"], CTRL["WalkB"]
FT = sc["FLOE_TOP"]
GZ_OFF["v"] = FT
p_run = [(BER0, (0.0, -9.3)), (TAKEOFF - 40, (0.0, -6.0)), (TAKEOFF, (0.0, -4.20))]
pr = path_fn(p_run)
HB_.walk(pr, lambda f: 180.0, BER0, TAKEOFF, stride=0.95, duty=0.55, lift=0.10, bob=0.025, crouch=0.04, lean=9.0, step=2)
def run_arms(n, f, ph, amp=1.0):
    fs(f); fwd = Vector((0, 1, 0))
    for s in "LR":
        sg = 1 if s == "L" else -1
        sh = Wh(O[n], "upperarm01." + s); lat = Vector((-fwd.y, fwd.x, 0)) * sg
        sw = math.sin(ph + (0 if s == "L" else math.pi)) * amp
        Wp = sh + fwd * (0.10 + 0.20 * sw) + Vector((0, 0, -0.34 + 0.10 * max(0, sw))) + lat * 0.10
        d = (fwd * 0.9 + Vector((0, 0, 0.25 + 0.3 * sw)) - lat * 0.25).normalized()
        apply_pose(O[n], s, "relaxed", f, amount=1.0); apply_pose(O[n], s, "power_fist", f, amount=0.5)
        HUM[n].key_hand(s, f, Wp, d, -lat, pole=sh + Vector((0, 0, -0.30)) - fwd * 0.45 + lat * 0.20)
dist = 0.0; prev = pr(BER0)
for f in range(BER0, TAKEOFF + 1, 3):
    p = pr(f); dist += (p - prev).length; prev = p
    run_arms("WalkB", f, 2 * math.pi * dist / 1.9, amp=0.9)
# the jump: takeoff on the left foot at y=-4.2 (floe edge -3.9), flight over the water, land both feet on the shore y=-2.3
GZ_OFF["v"] = 0.0
y_land = -2.25
for i, f in enumerate(range(TAKEOFF, LAND + 1, 2)):
    u = (f - TAKEOFF) / (LAND - TAKEOFF)
    y = -4.20 + (y_land - (-4.20)) * u
    zfl = FT * (1 - u)
    hz = 0.42 * math.sin(math.pi * u)
    HB_.key_root(f, Vector((0, y, drop(0, y) + zfl + HB_.root_head.z - 0.03 + hz - 0.10 * math.sin(math.pi * u) ** 6)), yaw=180, flex=12 - 6 * u)
    tuck = math.sin(math.pi * u)
    HB_.key_foot("L", f, Vector((-0.10, y - 0.28 * (1 - u) + 0.05)), 180, zfl + hz * 0.9 + 0.12 * tuck, 20 * tuck)
    HB_.key_foot("R", f, Vector((0.10, y + 0.22 * (1 - u) * 0.6)), 180, zfl + hz * 0.9 + 0.20 * tuck, 25 * tuck)
    fs(f)
    for s in "LR":
        sg = 1 if s == "L" else -1; sh = Wh(O["WalkB"], "upperarm01." + s); lat = Vector((-sg, 0, 0))
        Wp = sh + Vector((0, 0.30, -0.05 - 0.20 * (1 - tuck))) + lat * 0.22
        apply_pose(O["WalkB"], s, "relaxed", f)
        HB_.key_hand(s, f, Wp, (Vector((0, 1, 0.1)) + lat * 0.4).normalized(), Vector((0, 0, -1)), pole=sh + lat * 0.4 + Vector((0, -0.2, -0.2)))
# landing: knees absorb, then he walks on through the border to his stop (right foot on the footprint at y = 0.45)
FPX, FPY = sc["STOP_FOOT"]
for f, dz in ((LAND, -0.16), (LAND + 6, -0.12), (LAND + 14, -0.04)):
    stand(HB_, CB_, f, Vector((0, y_land, drop(0, y_land))), 180, flex=16 + 60 * dz * -1, dz=dz)
WALK_B0 = LAND + 16
p_sh = [(WALK_B0, (0.0, y_land + 0.1)), (GRAB - 8, (0.0, FPY - 0.15))]
psh = path_fn(p_sh)
HB_.walk(psh, lambda f: 180.0, WALK_B0, GRAB - 8, stride=0.66, duty=0.62, lift=0.07, bob=0.02, lean=5.0, step=2)
walk_arms(CB_, psh, WALK_B0, GRAB - 8, stride=0.66, amp=0.1, step=4)
# the grab: he stops dead, the right foot planted on the footprint, shoulders up, head turns to Guard1
STOP_POS = Vector((0.0, FPY - 0.15, 0.0))
def stop_pose(f, flex=2.0, head=0.0):
    HB_.key_root(f, Vector((0.0, FPY - 0.15, drop(0, FPY) + HB_.root_head.z - 0.025)), yaw=180, flex=flex)
    HB_.key_foot("R", f, Vector((FPX, FPY)), 180, 0.0, 0.0)
    HB_.key_foot("L", f, Vector((-0.11, FPY - 0.32)), 180, 0.0, 0.0)
for f in (GRAB - 6, GRAB, GRAB + 10, GRAB + 30, GRAB + 60, LEAD0):
    stop_pose(f, flex=2.0 - 4.0 * (f > GRAB))
# guards: Guard1 from the hut door (+X), Guard2 from behind the snow bank (-X); they run in, each grabs an upper arm
GZ_OFF["v"] = 0.0
G_RUN0 = GRAB - 80
def guard_path(n, start, end, f0, f1):
    pth = path_fn([(f0, start), (f1, end)]); yf = yaw_from_path(pth, f0, f1)
    HUM[n].walk(pth, yf, f0, f1, stride=0.95, duty=0.5, lift=0.10, bob=0.025, crouch=0.04, lean=9.0, step=2)
    d = 0.0; prev = pth(f0)
    for f in range(f0, f1 + 1, 3):
        p = pth(f); d += (p - prev).length; prev = p
        run_arms(n, f, 2 * math.pi * d / 1.9, amp=0.8)
    return pth, yf
g1s, g1e = (3.3, 1.3), (0.66, FPY - 0.05)
g2s, g2e = (-3.6, 0.4), (-0.66, FPY - 0.20)
guard_path("Guard1", g1s, g1e, G_RUN0, GRAB - 4)
guard_path("Guard2", g2s, g2e, G_RUN0 + 6, GRAB - 2)
def arm_surface_point(n, s, f, toward):
    """a point on the outside of the walker's upper arm (mid bicep), pushed out of the sleeve toward the grabbing guard"""
    fs(f); a = Wh(O[n], "upperarm01." + s); b = Wh(O[n], "lowerarm01." + s)
    mid = a.lerp(b, 0.55); out = (Vector(toward) - mid); out.z = 0; out.normalize()
    return mid + out * 0.075, out
def guard_grab(n, side_walker, f, yaw):
    """the guard's near hand (the hand on the walker's side) closes on the walker's upper arm; the far hand rests on his own belt"""
    fs(f)
    gpos = Wh(O[n], "root")
    p, out = arm_surface_point("WalkB", side_walker, f, gpos)
    near = "R" if n == "Guard1" else "L"; far = "L" if near == "R" else "R"
    fwd = (p - Wh(O[n], "upperarm01." + near)); fwd.z = 0; fwd.normalize()
    W_ = p + out * 0.045 + Vector((0, 0, 0.02))
    apply_pose(O[n], near, "wrap_grip", f, amount=0.65)
    HUM[n].key_hand(near, f, W_, (Vector((0, 0, -1)) * 0.3 - out * 0.9 + fwd * 0.2).normalized(), -out,
                    pole=Wh(O[n], "upperarm01." + near) + Vector((0, 0, -0.45)) - fwd * 0.2)
    hang_hand(CTRL[n], far, f, swing=0.05, bend=0.3, out=0.02)
for n, yaw_g, sidew in (("Guard1", 270.0 - 15, "R"), ("Guard2", 90.0 + 15, "L")):
    pos = g1e if n == "Guard1" else g2e
    for f in (GRAB - 4, GRAB, GRAB + 12, GRAB + 30, GRAB + 60, LEAD0):
        stand(HUM[n], CTRL[n], f, Vector((pos[0], pos[1], drop(*pos))), yaw_g, flex=5.0)
        fs(f)
        if f >= GRAB: guard_grab(n, sidew, f, yaw_g)
        else: hang_hand(CTRL[n], "L", f, swing=0.15, bend=0.4); hang_hand(CTRL[n], "R", f, swing=0.15, bend=0.4)
# WalkB's arms while held: hang, slightly lifted (startled), head turns toward Guard1 then down
for f in (GRAB - 6, GRAB, GRAB + 10, GRAB + 30, GRAB + 60, LEAD0):
    for s in "LR": hang_hand(CB_, s, f, swing=0.02, bend=0.30, out=0.06, lift=0.02 if f > GRAB else 0.0)
look_at(CB_, GRAB - 6, Vector((3, FPY + 1.0, 1.6)), blend=0.6)
look_at(CB_, GRAB + 8, Vector((1.0, FPY + 0.1, 1.6)), blend=1.0)
look_at(CB_, GRAB + 60, Vector((-1.0, FPY + 0.5, 1.5)), blend=0.8)
look_at(CB_, LEAD0, Vector((0.2, FPY + 1.4, 0.2)), blend=0.8)
key_face(CB_.o, GRAB - 6, brow=0.0); key_face(CB_.o, GRAB + 6, brow=0.9, jaw=0.25); key_face(CB_.o, GRAB + 60, brow=0.4, jaw=0.05)
# they lead him away toward the hut (+X, +Y): all three walk together, the guards' hands stay on his arms
lead = lambda f, base: Vector(base) + (Vector((2.6, 1.7, 0)) * smoothstep((f - LEAD0) / (LEAD1 - LEAD0)))
pw = path_fn([(LEAD0, (0.0, FPY - 0.15)), (LEAD0 + 90, (0.25, FPY + 1.9)), (LEAD1, (0.6, FPY + 4.1))]); yw = yaw_from_path(pw, LEAD0, LEAD1)
HB_.walk(pw, yw, LEAD0, LEAD1, stride=0.6, duty=0.62, lift=0.06, bob=0.015, lean=6.0, step=2)
for n, (ox, oy) in (("Guard1", (0.66, 0.10)), ("Guard2", (-0.66, -0.05))):
    gp = path_fn([(LEAD0, (ox, FPY - 0.15 + oy)), (LEAD0 + 90, (0.25 + ox, FPY + 1.9 + oy)), (LEAD1, (0.6 + ox, FPY + 4.1 + oy))])
    HUM[n].walk(gp, yaw_from_path(gp, LEAD0, LEAD1), LEAD0, LEAD1, stride=0.6, duty=0.62, lift=0.06, bob=0.015, lean=5.0, step=2)
    walk_arms(CTRL[n], gp, LEAD0, LEAD1, stride=0.6, amp=0.08, step=4)
for f in range(LEAD0, LEAD1 + 1, 4):
    for s in "LR": hang_hand(CB_, s, f, swing=0.0, bend=0.3, out=0.06)
window("WalkB", BER0 - 30, LEAD1 + 2)
vis(RUCK["WalkB"][0], BER0 - 30, True); vis(RUCK["WalkB"][0], LEAD1 + 2, False)
for n in ("Guard1", "Guard2"):
    window(n, G_RUN0 - 2, LEAD1 + 2); vis(CAPS[n], 0, False); vis(CAPS[n], G_RUN0 - 2, True); vis(CAPS[n], LEAD1 + 2, False)
# the barrier boom: up (vertical) until he has passed, then it swings down behind him
BP = O["BoomPivot"]; base = BP.matrix_basis.copy()
BP.rotation_mode = 'XYZ'
for f, ang in ((0, 88), (BOOM_DOWN[0], 88), (BOOM_DOWN[1] - 4, -3), (BOOM_DOWN[1], 2), (BOOM_DOWN[1] + 5, 0)):
    BP.matrix_basis = base @ Matrix.Rotation(math.radians(-ang), 4, 'Y')
    BP.keyframe_insert("rotation_euler", frame=f); BP.keyframe_insert("location", frame=f)
# the footprint glows once his foot has left it; the hourglass drops in beside it; the time-lapse snow
FOOT = O["StopFootprint"]; FM = FOOT.data.materials[0].node_tree.nodes["Principled BSDF"]
FOOT.scale = (1.3, 1.3, 1.0)
for f, e in ((0, 0.0), (LEAD0 + 12, 0.0), (LEAD0 + 30, 9.0)):
    FM.inputs["Emission Strength"].default_value = e; FM.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
vis(FOOT, 0, False); vis(FOOT, LEAD0 + 12, True)
HG = O["Hourglass"]; hb = HG.matrix_basis.copy()
vis(HG, 0, False); vis(HG, HG_FALL[0], True)
for f, h in ((HG_FALL[0], -1.45), (HG_FALL[1] + 20, 0.0)):
    HG.matrix_basis = hb @ Matrix.Translation((0, 0, h)); HG.keyframe_insert("location", frame=f)
SNOWC = O["StopSnow"]; sb = SNOWC.matrix_basis.copy()
TL0, TL1 = Fb(5, 3.1), B[6][0] - 10
SNOWC.scale = (0.0001, 0.0001, 0.0001)
TLL = TL1 - TL0
for f, sxy, sz in ((0, 0.001, 0.001), (TL0 + int(0.08 * TLL), 0.001, 0.001), (TL0 + int(0.25 * TLL), 0.5, 0.6), (TL0 + int(0.45 * TLL), 0.75, 1.2),
                   (TL0 + int(0.65 * TLL), 0.75, 1.0), (TL0 + int(0.80 * TLL), 0.55, 0.4), (TL1 - 10, 0.001, 0.001)):
    SNOWC.matrix_basis = sb @ Matrix.Diagonal(Vector((sxy, sxy, sz, 1)))
    SNOWC.keyframe_insert("scale", frame=f); SNOWC.keyframe_insert("location", frame=f)
vis(SNOWC, 0, False); vis(SNOWC, TL0 + int(0.08 * TLL) - 2, True); vis(SNOWC, TL1 - 8, False)

# ================================================================== WalkC: years later, back to the exact footprint
HC_, CC_ = HUM["WalkC"], CTRL["WalkC"]
GZ_OFF["v"] = 0.0
cin = [(C_IN0, (4.26, -1.71)), (C_IN1, (2.7, -0.75)), (C_STEP - 60, (1.4, 0.05)), (C_STEP - 22, (0.45, 0.30))]
pc = path_fn(cin); yc = yaw_from_path(pc, C_IN0, C_STEP - 22, end_yaw=150)
HC_.walk(pc, yc, C_IN0, C_STEP - 22, stride=0.68, duty=0.62, lift=0.07, bob=0.02, lean=5.0, step=2)
walk_arms(CC_, pc, C_IN0, C_STEP - 22, stride=0.68, amp=0.1, step=4)
# he stops beside the print (left foot at (-0.12, 0.30)), looks down at it, then lifts the right boot and sets it INTO the print
def c_pose(f, rfoot_lift, ry, yaw=180.0, flex=10.0):
    HC_.key_root(f, Vector((0.0, 0.25, drop(0, 0.25) + HC_.root_head.z - 0.03)), yaw=yaw, flex=flex)
    HC_.key_foot("L", f, Vector((-0.12, 0.22)), yaw, 0.0, 0.0)
    HC_.key_foot("R", f, Vector((FPX, ry)), 180.0, rfoot_lift, -8 * (rfoot_lift > 0.01))
for f, lift, ry, fl in ((C_STEP - 22, 0.0, 0.10, 6), (C_STEP - 14, 0.0, 0.10, 12), (C_STEP - 8, 0.10, 0.30, 14), (C_STEP - 3, 0.05, 0.42, 14),
                        (C_STEP, 0.0, FPY, 12), (C_STEP + 14, 0.0, FPY, 8)):
    c_pose(f, lift, ry, flex=fl)
for f in (C_STEP - 22, C_STEP - 8, C_STEP, C_STEP + 14):
    for s in "LR": hang_hand(CC_, s, f, swing=0.03, bend=0.3, out=0.04)
look_at(CC_, C_STEP - 40, Vector((FPX, FPY + 0.2, 0.0)), blend=0.8)
look_at(CC_, C_STEP + 10, Vector((FPX, FPY + 0.4, 0.0)), blend=0.9)
look_at(CC_, C_OFF - 6, Vector((0.0, 6.0, 1.2)), blend=1.0)
key_face(CC_.o, C_STEP - 10, brow=0.3); key_face(CC_.o, C_STEP + 8, smile=0.5, brow=0.2); key_face(CC_.o, C_OFF + 30, smile=0.3)
# then he strides on along the line
p_off = [(C_STEP + 20, (0.0, 0.40)), (C_OFF + 30, (0.0, 1.3)), (B[7][0] + 10, (0.0, 3.6))]
poff = path_fn(p_off)
HC_.walk(poff, lambda f: 180.0, C_STEP + 20, B[7][0] + 10, stride=0.76, duty=0.62, lift=0.08, bob=0.022, lean=6.0, step=2)
walk_arms(CC_, poff, C_STEP + 20, B[7][0] + 10, stride=0.76, amp=0.11, step=4)
window("WalkC", C_IN0 - 2, B[7][0] + 12)
vis(RUCK["WalkC"][0], C_IN0 - 2, True); vis(RUCK["WalkC"][0], B[7][0] + 12, False)
# the line re-ignites when the boot lands in the print
LB = O["RouteLine"].data.materials[0].node_tree.nodes["LineBSDF"]
for f, e in ((0, 2.6), (C_STEP, 2.6), (C_STEP + 6, 14.0), (C_STEP + 40, 2.6)):
    LB.inputs["Emission Strength"].default_value = e; LB.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
FMs = FOOT.data.materials[0].node_tree.nodes["Principled BSDF"]
for f, e in ((C_STEP, 5.0), (C_STEP + 5, 16.0), (C_STEP + 30, 3.0)):
    FMs.inputs["Emission Strength"].default_value = e; FMs.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

# ================================================================== WalkS: the Caspian swim (front crawl), the support boat
HS_, CS_ = HUM["WalkS"], CTRL["WalkS"]; RS = O["WalkS"]
S_END = B[8][0] + 118
SW_SPEED = 0.85 / 60.0
SY0 = -3.2
def sy(f): return SY0 + (f - S0) * SW_SPEED
PER = 84.0
def body_rot(yaw, flex, side):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(flex), 3, 'X') @ Matrix.Rotation(math.radians(side), 3, 'Y')
for f in range(S0, S_END + 1, 2):
    ph = ((f - S0) / PER) % 1.0
    y = sy(f); roll = 28 * math.sin(2 * math.pi * ph)
    HS_.key_root(f, Vector((0.0, y, drop(0, y) - 0.05 + 0.015 * math.sin(4 * math.pi * ph))), yaw=180, flex=84, side=roll)
    key_spine(CS_, f, flex=-6.0, twist=-roll * 0.35)
    # breathe to the right (+X, toward the boat and the camera) every second stroke cycle
    cyc = (f - S0) / PER; bph = (cyc % 2.0)
    br = math.sin(math.pi * min(1.0, max(0.0, (bph - 0.25) / 0.6))) if 0.25 < bph < 0.85 else 0.0
    key_head(CS_, f, yaw=-75 * br, pitch=-48 + 12 * br)
    key_face(CS_.o, f, jaw=0.35 * br) if f % 6 == 0 else None
fs(S0)
def swim_hand(f):
    fs(f)
    for s in "LR":
        sx = 1 if s == "R" else -1
        ph = ((f - S0) / PER + (0.0 if s == "R" else 0.5)) % 1.0
        sh = Wh(RS, "upperarm01." + s)
        E = Vector((sx * 0.20, 0.62, -0.06)); C = Vector((sx * 0.14, 0.45, -0.42)); Pp = Vector((sx * 0.13, -0.02, -0.44))
        X = Vector((sx * 0.22, -0.36, 0.02)); Hh = Vector((sx * 0.40, 0.10, 0.42))
        if ph < 0.55:
            u = ph / 0.55; pts = [E, C, Pp, X]
            k = min(2, int(u * 3)); t = u * 3 - k; a_, b_ = pts[k], pts[k + 1]; t = smoothstep(t)
            off = a_.lerp(b_, t)
            d = (Vector((0, 0.15, -1)) if 0.12 < u < 0.85 else Vector((0, 1.0, -0.5))).normalized()
            n = Vector((0, -1, 0)) if 0.12 < u < 0.85 else Vector((0, 0, -1))
            pole = sh + Vector((sx * 0.6, 0.0, 0.3))
        else:
            u = (ph - 0.55) / 0.45
            Mid = Vector((sx * 0.38, 0.42, 0.22))
            off = (X.lerp(Hh, smoothstep(u * 3)) if u < 1/3 else (Hh.lerp(Mid, smoothstep(u * 3 - 1)) if u < 2/3 else Mid.lerp(E, smoothstep(u * 3 - 2))))
            d = Vector((0, 0.6, -0.6)).normalized(); n = Vector((sx * 0.4, 0, -1)).normalized()
            pole = sh + Vector((sx * 0.40, -0.05, 0.95))
        apply_pose(RS, s, "relaxed", f)
        HS_.key_hand(s, f, sh + off, d, n, pole=pole)
        # flutter kick
        hip = Wh(RS, "upperleg01." + s)
        kick = 0.10 * math.sin(2 * math.pi * ((f - S0) / 28.0) + (0 if s == "R" else math.pi))
        tgt = hip + Vector((sx * 0.03, -0.86, kick - 0.05))
        a = CS_.BN["foot." + s].head_local
        Mf = Matrix.Translation(tgt) @ body_rot(180, 84 + 55, 0).to_4x4() @ Matrix.Translation(-a) @ CS_.rest("IK_foot." + s)
        CS_.key_world("IK_foot." + s, f, Mf)
        kp = Wh(RS, "lowerleg01." + s); key_pole(CS_, s, f, kp + Vector((0, 0, -0.6)), kind="knee")
for f in range(S0, S_END + 1, 3): swim_hand(f)
window("WalkS", S0 - 30, S_END)
m_gog = mat("M_Goggle", (0.02, 0.05, 0.10), rough=0.05, metal=0.6, coat=1.0)
fs(-300)
for pb in RS.pose.bones: pb.matrix_basis = Matrix.Identity(4)
upd()
for s_ in "LR":
    e = RS.data.bones["eye." + s_].head_local
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.021); g_ = bpy.context.active_object; g_.name = "Goggle." + s_
    g_.data.transform(Matrix.Diagonal(Vector((1.25, 0.55, 0.85, 1)))); g_.data.materials.append(m_gog); bpy.ops.object.shade_smooth()
    g_.matrix_world = Matrix.Translation(e + Vector((0, -0.016, 0.0)))
    cg = g_.constraints.new('CHILD_OF'); cg.target = RS; cg.subtarget = "head"; cg.inverse_matrix = (RS.data.bones["head"].matrix_local).inverted()
    vis(g_, 0, False); vis(g_, S0 - 30, True); vis(g_, S_END, False)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.004, depth=0.026, rotation=(0, math.radians(90), 0)); br_ = bpy.context.active_object; br_.name = "GoggleBridge"
br_.data.materials.append(m_gog); eL = RS.data.bones["eye.L"].head_local; eR = RS.data.bones["eye.R"].head_local
br_.matrix_world = Matrix.Translation((eL + eR) / 2 + Vector((0, -0.02, 0.0))) @ Matrix.Rotation(math.radians(90), 4, 'Y')
cg = br_.constraints.new('CHILD_OF'); cg.target = RS; cg.subtarget = "head"; cg.inverse_matrix = (RS.data.bones["head"].matrix_local).inverted()
vis(br_, 0, False); vis(br_, S0 - 30, True); vis(br_, S_END, False)
# foam: a white wake behind him and a collar of foam round his shoulders, riding the water surface
m_foam = bpy.data.materials.new("M_Foam"); m_foam.use_nodes = True; ntf = m_foam.node_tree
for n_ in list(ntf.nodes):
    if n_.type != 'OUTPUT_MATERIAL': ntf.nodes.remove(n_)
pf_ = ntf.nodes.new("ShaderNodeBsdfPrincipled"); pf_.inputs["Base Color"].default_value = (1, 1, 1, 1); pf_.inputs["Roughness"].default_value = 0.6
tf_ = ntf.nodes.new("ShaderNodeBsdfTransparent"); mf_ = ntf.nodes.new("ShaderNodeMixShader")
vn = ntf.nodes.new("ShaderNodeTexVoronoi"); vn.inputs["Scale"].default_value = 28.0; vn.feature = 'F1'
tcf = ntf.nodes.new("ShaderNodeTexCoord"); ntf.links.new(tcf.outputs["Object"], vn.inputs["Vector"])
grad = ntf.nodes.new("ShaderNodeSeparateXYZ"); ntf.links.new(tcf.outputs["UV"], grad.inputs[0])
mr1 = ntf.nodes.new("ShaderNodeMapRange"); mr1.inputs[1].default_value = 0.05; mr1.inputs[2].default_value = 0.35; ntf.links.new(vn.outputs["Distance"], mr1.inputs[0])
mul = ntf.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; ntf.links.new(mr1.outputs[0], mul.inputs[0]); ntf.links.new(grad.outputs[1], mul.inputs[1])
ntf.links.new(mul.outputs[0], mf_.inputs[0]); ntf.links.new(tf_.outputs[0], mf_.inputs[1]); ntf.links.new(pf_.outputs[0], mf_.inputs[2])
ntf.links.new(mf_.outputs[0], ntf.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1); WK = bpy.context.active_object; WK.name = "SwimWake"
WK.data.transform(Matrix.Translation((0, -0.5, 0)) @ Matrix.Diagonal(Vector((0.55, 1.0, 1, 1))))
WK.data.transform(Matrix.Diagonal(Vector((1, 2.6, 1, 1))))
WK.data.materials.append(m_foam)
for f in range(S0, S_END + 1, 6):
    y = sy(f) - 0.55
    WK.location = (0.0, y, drop(0, y) + 0.035); WK.keyframe_insert("location", frame=f)
vis(WK, 0, False)   # the foam ribbon read as a white plank: kept hidden
# the boat: alongside on his right, same speed, bobbing
BOAT = O["SupportBoat"]; LOGO_B = O["Logo_Boat"]
bxs = [(BOAT.matrix_world @ v.co) for v in BOAT.data.vertices]
bminx = min(v.x for v in bxs); bmaxz = max(v.z for v in bxs)
BOAT_X = 2.5
LOGO_B.parent = BOAT; LOGO_B.matrix_parent_inverse = Matrix.Identity(4)
LOGO_B.matrix_basis = Matrix.Translation((bminx - 0.012, 0.15, 0.36)) @ Matrix.Scale(0.62, 4) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(-90), 4, 'Y')
for f in range(S0, S_END + 1, 6):
    y = sy(f) + 0.9
    BOAT.matrix_world = Matrix.Translation((BOAT_X, y, drop(BOAT_X, y) - 0.12 + 0.05 * math.sin(f / 23.0))) @ Matrix.Rotation(math.radians(2.5 * math.sin(f / 31.0)), 4, 'Y') @ Matrix.Rotation(math.radians(1.5 * math.sin(f / 17.0)), 4, 'X')
    BOAT.keyframe_insert("location", frame=f); BOAT.keyframe_insert("rotation_euler", frame=f)
vis(BOAT, 0, False); vis(BOAT, S0 - 30, True); vis(BOAT, S_END, False)
vis(LOGO_B, 0, False); vis(LOGO_B, S0 - 30, True); vis(LOGO_B, S_END, False)
uwl = bpy.data.lights.new("UnderwaterFill", 'POINT'); uwl.energy = 220.0; uwl.color = (0.6, 0.9, 1.0); uwl.shadow_soft_size = 1.0
UWL = bpy.data.objects.new("UnderwaterFill", uwl); sc.collection.objects.link(UWL)
for f in range(S0, S_END + 1, 10):
    UWL.location = (0.2, sy(f) + 1.6, drop(0, sy(f)) - 0.9); UWL.keyframe_insert("location", frame=f)
vis(UWL, 0, False); vis(UWL, S0 + 100, True); vis(UWL, S0 + 300, False)
WS = O["WaveSpace"]; wb = WS.matrix_basis.copy()
for f in (0, END):
    WS.matrix_basis = wb @ Matrix.Translation((0.45 * f / 60.0, 0.2 * f / 60.0, 0)); WS.keyframe_insert("location", frame=f)
set_interp(WS, 'LINEAR')

# ================================================================== WalkC in Europe: the last stretch home
GZ_OFF["v"] = 0.0
rig_vis("WalkC", E_LAND - 40, True); vis(RUCK["WalkC"][0], E_LAND - 40, True)
pw_e = path_fn([(E_LAND - 40, (0.0, -5.6)), (E0 - 14, (0.0, -0.5))])
HC_.walk(pw_e, lambda f: 180.0, E_LAND - 40, E0 - 14, stride=0.72, duty=0.62, lift=0.07, bob=0.02, lean=5.0, step=2)
walk_arms(CC_, pw_e, E_LAND - 40, E0 - 14, stride=0.72, amp=0.1, step=4)
look_at(CC_, E_LAND, Vector((0.3, 8.0, 1.4)), blend=0.5)
for f in range(E0, E_STEP + 1, 10):
    br = math.sin(2 * math.pi * (f - E0) / 150.0)
    stand(HC_, CC_, f, Vector((0.0, -0.5, drop(0, -0.5))), 180, flex=3.0 + 1.5 * br)
    for s in "LR": hang_hand(CC_, s, f, swing=0.03, bend=0.25, out=0.03)
look_at(CC_, E0, Vector((0.0, 6.0, 0.6)), blend=0.6)
look_at(CC_, E0 + 70, Vector((0.6, 11.0, 2.0)), blend=1.0)
look_at(CC_, E_STEP, Vector((0.6, 11.0, 1.8)), blend=1.0)
key_face(CC_.o, E0, smile=0.0); key_face(CC_.o, E0 + 80, smile=0.45, brow=0.3); key_face(CC_.o, E_STEP + 20, smile=0.6)
pe = path_fn([(E_STEP, (0.0, -0.5)), (END, (0.05, 0.75))])
HC_.walk(pe, lambda f: 180.0, E_STEP, END, stride=0.7, duty=0.62, lift=0.07, bob=0.02, lean=5.0, step=2)
walk_arms(CC_, pe, E_STEP, END, stride=0.7, amp=0.1, step=4)
rig_vis("WalkC", E0 - 40, True); vis(RUCK["WalkC"][0], E0 - 40, True)
# ---- the greeter comes out of the house toward him and waves
HG_, CG_ = HUM["Greeter"], CTRL["Greeter"]
GW0, GW1 = E0 + 10, END - 45
gpth = path_fn([(GW0, (0.55, 7.6)), (GW1, (0.25, 3.0))])
HG_.walk(gpth, yaw_from_path(gpth, GW0, GW1, end_yaw=0.0), GW0, GW1, stride=0.62, duty=0.62, lift=0.06, bob=0.015, lean=3.0, step=2)
walk_arms(CG_, gpth, GW0, GW1, stride=0.62, amp=0.09, step=4)
for f in range(GW1, END + 1, 6):
    stand(HG_, CG_, f, Vector((0.25, 3.0, drop(0.25, 3.0))), 0.0, flex=2.0)
    hang_hand(CG_, "L", f, swing=0.02, bend=0.25)
    fs(f); sh = Wh(O["Greeter"], "upperarm01.R")
    wv = math.sin((f - GW1) / 5.0)
    apply_pose(O["Greeter"], "R", "open_alarm", f)
    HG_.key_hand("R", f, sh + Vector((-0.16 + 0.05 * wv, -0.10, 0.30)), Vector((0.15 * wv, 0, 1)).normalized(), Vector((0, -1, 0)),
                 pole=sh + Vector((-0.45, 0.25, -0.15)))
look_at(CG_, GW1, Vector((0.0, 0.5, 1.55)), blend=1.0); look_at(CG_, END, Vector((0.05, 1.4, 1.6)), blend=1.0)
key_face(CG_.o, GW0, smile=0.4); key_face(CG_.o, GW1, smile=0.8, brow=0.4)
look_at(CC_, END - 50, Vector((0.25, 3.0, 1.55)), blend=1.0)
key_face(CC_.o, END - 50, smile=0.6, brow=0.3); key_face(CC_.o, END, smile=1.0, brow=0.4)
window("Greeter", E0 - 40, END + 1)

# ================================================================== blizzard, dust, ring
SNOWCTL = O["SnowClock"]; SN = O["Blizzard"]
for f in (0, END):
    SNOWCTL.location = (3.0 * f / 60.0, 0.4 * f / 60.0, -1.6 * f / 60.0); SNOWCTL.keyframe_insert("location", frame=f)
set_interp(SNOWCTL, 'LINEAR')
vis(SN, 0, False); vis(SN, BER0 - 40, True); vis(SN, Fb(4, 3.2), False)
RING = O["StompRing"]; rb = RING.matrix_basis.copy(); RA = RING.data.materials[0].node_tree.nodes["RingAlpha"]
for f, s_, a_ in ((0, 0.05, 0.0), (F1["stomp"], 0.08, 1.0), (F1["stomp"] + 12, 0.9, 0.8), (F1["stomp"] + 40, 2.2, 0.0)):
    RING.matrix_basis = rb @ Matrix.Scale(s_ / 0.05, 4); RING.keyframe_insert("scale", frame=f)
    RA.inputs[0].default_value = a_; RA.inputs[0].keyframe_insert("default_value", frame=f)
vis(RING, 0, True); vis(RING, F1["stomp"] + 42, False)
DA = bpy.data.materials["M_Dust"].node_tree.nodes["DustAlpha"]
for f, a_ in ((0, 0.0), (F1["stomp"], 0.65), (F1["stomp"] + 30, 0.35), (F1["stomp"] + 60, 0.0)):
    DA.inputs[0].default_value = a_; DA.inputs[0].keyframe_insert("default_value", frame=f)
for k in range(sc["DUST_N"]):
    d = O["Dust_%02d" % k]; rnd = random.Random(k); d.parent = WORLD
    ang = 2 * math.pi * k / sc["DUST_N"] + rnd.uniform(-0.2, 0.2); sp = rnd.uniform(0.9, 1.8)
    for df in range(0, 61, 4):
        t = df / 60.0; r_ = 0.12 + sp * (1 - math.exp(-3 * t)) * 0.6
        p = Vector((0.10 + r_ * math.cos(ang), -0.05 + r_ * math.sin(ang), 0.03 + 0.25 * (1 - math.exp(-4 * t)) * rnd.uniform(0.4, 1.0)))
        d.matrix_basis = FR["CHILE"] @ Matrix.Translation((p.x, p.y, drop(p.x, p.y) + p.z)) @ Matrix.Scale(0.7 + 2.2 * t, 4)
        d.keyframe_insert("location", frame=F1["stomp"] + df); d.keyframe_insert("scale", frame=F1["stomp"] + df)
    vis(d, 0, False); vis(d, F1["stomp"], True); vis(d, F1["stomp"] + 62, False)

# ================================================================== the route line growth and the ghost line
LINE = O["RouteLine"]; GH = O["GhostLine"]
RL = sc["ROUTE_LEN"]; RSS = sc["ROUTE_SITE_START"]; GL = sc["GHOST_LEN"]
def arc_site(site, y): return RSS[site] + (y - SITE_LINE[site][0])
TIP = {}
def tip_key(f, arc): TIP[int(f)] = arc
def foot_y(n, f):
    fs(f); r = O[n]; return max(Wh(r, "foot.L").y, Wh(r, "foot.R").y)
# Chile: a 0.5 m stub under the falling boot, then it grows with his steps
for f in range(1, 250, 6): tip_key(f, max(0.5, foot_y("WalkA", f) + 0.12) if f >= F1["stomp"] else 0.5)
# B1d: the tip races north to the jungle, where he is
JF = 254; JT = J0
tip_key(JF, arc_site("CHILE", 6.3)); tip_key(JT, arc_site("JUNGLE", -3.4))
for f in range(J0 + 2, J1, 6): tip_key(f, arc_site("JUNGLE", foot_y("WalkA", f) + 0.1))
BF0 = J1 + 6; BF1 = BER0 + 10
tip_key(BF0, arc_site("JUNGLE", 3.6)); tip_key(BF1, arc_site("BERING", -9.0))
for f in range(BF1 + 6, GRAB, 6): tip_key(f, arc_site("BERING", min(FPY - 0.22, foot_y("WalkB", f) + 0.1)))
tip_key(GRAB, arc_site("BERING", FPY - 0.22)); tip_key(C_STEP, arc_site("BERING", FPY - 0.22))
for f in range(C_STEP + 20, B[7][0], 6): tip_key(f, arc_site("BERING", max(FPY + 0.12, foot_y("WalkC", f) + 0.1)))
CF0 = B[7][0] + 20; CF1 = S0 + 20
tip_key(CF0, arc_site("BERING", 9.0)); tip_key(CF1, arc_site("CASPIAN", sy(CF1) - 0.6))
for f in range(CF1 + 6, S_END, 6): tip_key(f, arc_site("CASPIAN", sy(f) - 0.6))
EF0 = S_END + 4; EF1 = E_LAND - 10
tip_key(EF0, arc_site("CASPIAN", sy(EF0) - 0.6)); tip_key(EF1, arc_site("EUROPE", -5.35))
for f in range(E_LAND, E_STEP, 6): tip_key(f, arc_site("EUROPE", min(0.0, foot_y("WalkC", f) - 0.35)))
for f in range(E_STEP, END + 1, 6): tip_key(f, arc_site("EUROPE", min(0.0, foot_y("WalkC", f) - 0.35)))
tip_fn = pchip(sorted(TIP.items()))
for f in range(1, END + 1, 2):
    a_ = tip_fn(f)
    LINE.data.bevel_factor_end = max(0.0, min(1.0, a_ / RL)); LINE.data.keyframe_insert("bevel_factor_end", frame=f)
    GH.data.bevel_factor_start = max(0.0, min(1.0, a_ / GL)); GH.data.keyframe_insert("bevel_factor_start", frame=f)
# the ghost (the planned route) races round the globe in B1c, then stays (dashed, ahead of the red tip)
G0 = 228; G1 = 290
for f, e in ((0, 0.003), (G0, 0.003), (G1, 1.0)):
    GH.data.bevel_factor_end = e; GH.data.keyframe_insert("bevel_factor_end", frame=f)
sc["TIP_KEYS"] = {str(k): v for k, v in TIP.items()}
vis(GH, 0, True); vis(GH, S0 - 30, False); vis(GH, S_END, True)   # no dashes crossing the swimmer
def tip_point(f):
    """planet-space point of the red tip at frame f"""
    a_ = tip_fn(f); pts = ROUTE_PTS
    i = max(0, min(len(RARC_) - 2, next((k for k in range(len(RARC_) - 1) if RARC_[k + 1] >= a_), len(RARC_) - 2)))
    u = (a_ - RARC_[i]) / max(1e-6, RARC_[i + 1] - RARC_[i])
    return pts[i].lerp(pts[i + 1], max(0, min(1, u)))
ROUTE_PTS, RARC_, _ = route_points(lift=0.035)

# ================================================================== WORLD: which site sits at the Blender origin
SEG = [("CHILE", 1), ("JUNGLE", None), ("BERING", None), ("CASPIAN", None), ("EUROPE", None)]
TRANS = [("CHILE", "JUNGLE", 252, J0 - 18), ("JUNGLE", "BERING", J1 + 8, BER0 - 12), ("BERING", "CASPIAN", B[7][0] + 14, S0 - 12),
         ("CASPIAN", "EUROPE", S_END + 4, E_LAND - 40)]
log("TRANS", TRANS)
def world_mat(site): return FR[site].inverted()
def key_world_rot(f, M):
    WORLD.matrix_basis = M; WORLD.rotation_mode = 'QUATERNION'
    loc, q, s = M.decompose(); WORLD.location = loc; WORLD.rotation_quaternion = q
    WORLD.keyframe_insert("location", frame=f); WORLD.keyframe_insert("rotation_quaternion", frame=f)
WORLD.rotation_mode = 'QUATERNION'
key_world_rot(0, world_mat("CHILE"))
for a, b, f0, f1 in TRANS:
    Ma, Mb = world_mat(a), world_mat(b)
    qa = Ma.to_quaternion(); qb = Mb.to_quaternion()
    if qa.dot(qb) < 0: qb = -qb
    for f in range(f0, f1 + 1, 2):
        u = smoothstep((f - f0) / (f1 - f0)); q = qa.slerp(qb, u)
        M = q.to_matrix().to_4x4(); M.translation = Vector((0, 0, -R))   # the planet centre stays at (0,0,-R)
        key_world_rot(f, M)
set_interp(WORLD, 'LINEAR')
sc["TRANS"] = [list(t[2:]) for t in TRANS]

exec(open(HERE + "/04_camera.py").read())
exec(open(HERE + "/05_polish.py").read())

# ================================================================== VO + save
if VO:
    if not sc.sequence_editor: sc.sequence_editor_create()
    se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
    snd = strips.new_sound("VO", VO, 1, 1)
fs(1)
for r in [O[n] for n in NAMES]: quat_continuity(r)
json.dump(LOG, open(os.path.join(os.path.dirname(OUT), "anim_log.json"), "w"), indent=0)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_DONE", OUT, "END", END)
