"""FloodedRestaurant v004 stage B: acting, props, water, section, lights, and the ONE camera.
blender -b a.blend --python 02_animate.py -- <out.blend>
Timing: blocked at 2.4 words/s from 0.3 s (beat frames in beats.json); every beat keyed in its own block for the VO retime."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Quaternion, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = "/home/user/Muhammed/blender/pipeline"
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
exec(open(os.path.join(HERE, "lib_anim.py")).read())
exec(open(os.path.join(HERE, "lib_water.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]
random.seed(160)
sc = bpy.context.scene; O = bpy.data.objects
BEATS = json.load(open(os.path.join(os.path.dirname(HERE), "beats_blocking_2.4wps.json")))
BF = {b["beat"]: b["frame"] for b in BEATS}
sc.frame_end = 2802      # v004: blocking end 2700 -> 2802 (VO 2170 -> 2260): a 90-frame silent hold on the river wide
F_END = sc.frame_end
WK0, WK1, WT1 = 2541, 2677, 2700   # v004 end: he walks out to his front door (WK0-WK1), turns to the river (WK1-WT1), stands there
WALK_D = 2.6                       # walk length along -Y (A spot y 2.9 -> 0.3, just inside the threshold)
DOOR_YAW = 62.0                    # turned toward the river (+X)
LOG = []
def log(*a): print(*a); LOG.append(" ".join(str(x) for x in a))

# ------------------------------------------------------------------ owner rig
OWR = O["Owner"]
R = make_human_ctrl(OWR); H = Human(R)
add_hand_limits(OWR)
for s in "LR":   # MPFB rest elbow ~46 deg: open the IK limit so arms can hang straight-ish (LESSONS 8)
    pb = OWR.pose.bones["lowerarm01." + s]; pb.use_ik_limit_x = False
OX, OY = 0.3, 2.9
ROOT_Z = OWR.data.bones["root"].head_local.z
def stand(f, dz=0.0, flex=0.0, twist=0.0, side=0.0, head=(0.0, 0.0), yaw=0.0):
    H.key_root(f, Vector((OX, OY, ROOT_Z - 0.015 + dz)), yaw=yaw, flex=flex * 0.4, side=side)
    H.key_spine(f, flex=flex, twist=twist, side=side * 0.5, head=head)
for s, dx in (("L", 0.13), ("R", -0.13)):
    for f in (1, WK0):
        H.key_foot(s, f, Vector((OX + dx, OY + 0.0)), (8 if s == "L" else -8))
# breathing + idle sway on the spine, key every 30 frames; head direction set per beat below
HEAD = {}   # frame -> (pitch, yaw) deg ; pitch + = look down
def head_at(f, pitch, yaw): HEAD[f] = (pitch, yaw)
SP = [(1, 6, (12, -18)), (150, 5, (6, -30)), (300, 4, (2, -10)), (BF["b2"], 5, (10, -25)), (BF["b3"], 4, (4, 0)),
      (BF["b6"], 5, (10, -25)), (BF["b6"] + 120, 3, (0, -5)), (BF["b6"] + 230, 4, (4, 8)), (1440, 6, (14, -10)), (1500, 4, (2, 0)),
      (BF["b7"] + 120, 2, (-2, 0)), (BF["b7"] + 170, 3, (0, 28)), (BF["b7"] + 330, 3, (0, -24)), (BF["b7"] + 470, 2, (-2, 5)),
      (BF["b8"] + 100, 4, (8, 25)), (BF["b8"] + 200, 4, (14, 10)), (BF["b9"] + 10, 1, (-18, 0)), (BF["b9"] + 70, 2, (-4, 10)),
      (BF["b10"], 2, (0, 0)), (BF["b10"] + 25, 7, (2, 0)), (WK0 - 4, 6, (2, 0))]
for f, fl, hd in SP:
    stand(f, flex=fl, head=hd)
upd()

# ------------------------------------------------------------------ nozzle hold (right hand), B1/B2/B6
NOZ = O["PR_Nozzle"]; GP = O["GP_NozzleGrip"]
def nozzle_matrix(f):
    """world matrix of the nozzle (grip centre origin; barrel = local +Y, handle down = local -Z)"""
    sway = math.sin(f / 47.0) * 0.12 + math.sin(f / 19.0) * 0.03
    tgt = Vector((-2.7 + 0.5 * math.sin(f / 61.0), 2.9 + 0.9 * math.sin(f / 37.0), 0.7))
    pos = Vector((OX - 0.21, OY - 0.42, 1.06 + 0.02 * math.sin(f / 23.0)))
    if f > 1440:   # lowering: nozzle down beside the right thigh
        u = smoothstep((f - 1440) / 28.0)
        pos = pos.lerp(Vector((OX - 0.27, OY - 0.24, 0.92)), u); tgt = tgt.lerp(pos + Vector((0, -0.4, -1.2)), u)
    y = (tgt - pos).normalized(); z_hint = Vector((0, 0, 1)) - y * 0.15
    M = frame_from(y, z_hint, pos)
    M = M @ Matrix.Rotation(sway * 0.4, 4, 'Z')
    return M
GRIP_F = 1
_pb = OWR.pose.bones["Pole_elbow.R"]; _pb.location = R.rest("Pole_elbow.R").to_3x3().inverted() @ (Vector((OX - 0.36, OY + 0.30, 0.70)) - R.BN["Pole_elbow.R"].head_local)
_pb.keyframe_insert("location", frame=1, group="Pole_elbow.R"); upd()
NOZ.matrix_world = nozzle_matrix(GRIP_F); upd()
gc = GP.matrix_world.translation.copy(); barrel_dir = (NOZ.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
rep = grip_object(OWR, "R", GRIP_F, GP, gc, barrel_dir)
log("GRIP nozzle", rep)
upd(); fs(GRIP_F)
IKR = OWR.pose.bones["IK_hand.R"]
M_ik0 = OWR.matrix_world @ IKR.matrix
REL = NOZ.matrix_world.inverted() @ M_ik0
R_REL_POSE = {n: OWR.pose.bones[n].rotation_quaternion.copy() for n in OWR.pose.bones.keys() if n.startswith("finger") and n.endswith(".R")}
RELEASE = 1472
def key_pole(s_, f, pole):
    pb = OWR.pose.bones["Pole_elbow." + s_]; nme = "Pole_elbow." + s_
    pb.location = R.rest(nme).to_3x3().inverted() @ (Vector(pole) - R.BN[nme].head_local)
    pb.keyframe_insert("location", frame=f, group=nme)
for f in range(1, RELEASE, 4):
    R.key_world("IK_hand.R", f, OWR.matrix_world.inverted() @ (nozzle_matrix(f) @ REL))
for f in (1, RELEASE - 30): key_pole("R", f, (OX - 0.36, OY + 0.30, 0.70))      # elbow down and back beside the ribs
key_pole("R", RELEASE + 20, (OX - 0.55, OY + 0.60, 1.0))
# nozzle rides the right wrist (Child Of), released at RELEASE
NOZ.matrix_world = nozzle_matrix(GRIP_F); upd()
c = NOZ.constraints.new('CHILD_OF'); c.name = "own_hand"; c.target = OWR; c.subtarget = "wrist.R"
fs(GRIP_F); c.inverse_matrix = (OWR.matrix_world @ OWR.pose.bones["wrist.R"].matrix).inverted() @ NOZ.matrix_world
NOZ.rotation_mode = 'QUATERNION'; NOZ.matrix_basis = Matrix.Identity(4)
c.influence = 1.0; c.keyframe_insert("influence", frame=1)
for k in ("location", "rotation_quaternion", "scale"): NOZ.keyframe_insert(k, frame=1)
# release: hand opens, nozzle falls into the water and lies on the floor in front of his feet
owner_switch(NOZ, RELEASE, None, log=log)
fs(RELEASE); M0 = NOZ.matrix_world.copy()
land = Matrix.Translation(Vector((OX - 0.35, OY - 0.55, 0.045))) @ Euler((math.radians(90), 0, math.radians(30))).to_matrix().to_4x4()
for i, f in enumerate(range(RELEASE + 2, RELEASE + 32, 3)):
    u = (f - RELEASE) / 30.0; uu = u * u
    loc = M0.translation.lerp(land.translation, uu); q = M0.to_quaternion().slerp(land.to_quaternion(), smoothstep(u))
    key_basis(NOZ, f, Matrix.Translation(loc) @ q.to_matrix().to_4x4())
key_basis(NOZ, RELEASE + 33, land)
set_interp(NOZ, 'LINEAR')
for _f in (RELEASE - 40, RELEASE - 2):          # hold the wrap grip until the release (no slow drift to relaxed)
    for _n, _q in R_REL_POSE.items():
        _pb = OWR.pose.bones[_n]; _pb.rotation_quaternion = _q; _pb.keyframe_insert("rotation_quaternion", frame=_f, group=_n)
apply_pose(OWR, "R", "relaxed", RELEASE + 8)
# right arm after release: hangs relaxed beside the thigh (palm to the body)
def hang(s, f, fwd=0.0, out=0.0, up=0.0):
    sx = 1 if s == "L" else -1
    p = Vector((OX + sx * (0.215 + out), OY - 0.17 - fwd, 0.885 + up))
    place_hand(OWR, s, f, p, Vector((-sx, 0.45, 0)), Vector((0.0, -0.35, -1)), skin=0.04)
for f in (RELEASE + 14, RELEASE + 40):
    hang("R", f, fwd=0.02)
# left hand: relaxed at the side the whole film, with gestures
apply_pose(OWR, "L", "relaxed", 1)
for f in range(1, 1650, 60): hang("L", f, fwd=0.03 + 0.01 * math.sin(f / 40), out=0.02)

# ------------------------------------------------------------------ hose (curve hooked to the nozzle coupling)
HOSE = O["PR_Hose"]; sp = HOSE.data.splines[0]
fs(1)
NZW = NOZ.matrix_world
cpl = NZW @ Vector((0, 0, -0.10)); cpl2 = NZW @ Vector((0, 0, -0.40))
pts = [cpl, cpl2 + Vector((0.05, 0.1, -0.1)), Vector((OX - 0.1, OY + 0.45, 0.04)), Vector((1.2, 4.6, 0.04)), Vector((2.9, 6.9, 0.04)), Vector((3.0, 8.2, 0.04))]
for bp, p in zip(sp.bezier_points, pts):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
HOSE.data.update_tag(); upd()
for bp in sp.bezier_points: bp.handle_left_type = bp.handle_right_type = 'ALIGNED'
for i, (idx, off) in enumerate(((0, Vector((0, 0, -0.10))), (1, Vector((0, 0, -0.40))))):
    e = bpy.data.objects.new("HK_Hose%d" % i, None); bpy.context.collection.objects.link(e)
    e.parent = NOZ; e.matrix_parent_inverse = Matrix.Identity(4); e.location = off + (Vector((0.05, 0.1, -0.1)) if i else Vector())
    e.hide_render = True
    upd()
    hk = HOSE.modifiers.new("hook%d" % i, 'HOOK'); hk.object = e
    hk.vertex_indices_set([3 * idx, 3 * idx + 1, 3 * idx + 2])
    hk.matrix_inverse = e.matrix_world.inverted() @ Matrix.Identity(4)
    hk.center = e.matrix_world.translation

# ------------------------------------------------------------------ jet + spray drops (hand-keyed from the nozzle)
JETS = [O["FX_Jet%d" % k] for k in range(3)]; FOAM = O["FX_Foam"]
DROPS = sorted([o for o in O if o.name.startswith("FX_Drop")], key=lambda o: o.name)
JET_OFF = 1440
def water_level_A(f):
    pass
LEVEL_KEYS = [(1, 0.50), (BF["b2"], 0.78), (BF["b3"], 0.82), (BF["b6"], 0.86), (BF["b6"] + 280, 1.0), (BF["b8"] + 120, 1.0), (BF["b9"] - 4, -0.03)]
def levelA(f):
    for (f0, l0), (f1, l1) in zip(LEVEL_KEYS, LEVEL_KEYS[1:]):
        if f0 <= f <= f1: return l0 + (l1 - l0) * smoothstep((f - f0) / max(1, f1 - f0)) if f1 > BF["b8"] else l0 + (l1 - l0) * (f - f0) / max(1, f1 - f0)
    return LEVEL_KEYS[-1][1] if f > LEVEL_KEYS[-1][0] else LEVEL_KEYS[0][1]
IMPACT = {}
for f in range(1, JET_OFF + 2, 2):
    fs(f); M = NOZ.matrix_world; tip = M @ Vector((0, 0.205, 0.075)); d = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    v0 = 9.0; g = 9.81; lv = levelA(f)
    # ballistic: find t where z hits the water
    vz = d.z * v0; disc = vz * vz + 2 * g * (tip.z - lv); t = (vz + math.sqrt(max(0, disc))) / g
    hit = tip + d * v0 * t + Vector((0, 0, -0.5 * g * t * t)); hit.z = lv
    mid = tip + d * v0 * t * 0.5 + Vector((0, 0, -0.5 * g * (t * 0.5) ** 2))
    IMPACT[f] = hit.copy()
    side = d.cross(Vector((0, 0, 1))).normalized()
    for k, J in enumerate(JETS):
        sp_k = J.data.splines[0]; wob = 0.03 * k * math.sin(f / (5.0 + k))
        for j, (bp, p) in enumerate(zip(sp_k.bezier_points, (tip, mid + side * wob + Vector((0, 0, -0.02 * k)), hit + side * (0.08 * (k - 1))))):
            bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = (0.7, 1.4, 2.4)[j]
            bp.keyframe_insert("co", frame=f); bp.keyframe_insert("handle_left", frame=f); bp.keyframe_insert("handle_right", frame=f)
    FOAM.location = hit + Vector((0, 0, 0.005)); FOAM.rotation_euler = (0, 0, f / 7.0)
    sc_ = 1.0 + 0.15 * math.sin(f / 3.0); FOAM.scale = (sc_, sc_ * 0.9, 1.0)
    FOAM.keyframe_insert("location", frame=f); FOAM.keyframe_insert("rotation_euler", frame=f); FOAM.keyframe_insert("scale", frame=f)
for J in JETS + [FOAM]: vis(J, 1, True); vis(J, JET_OFF, False)
for i, dr in enumerate(DROPS):
    per = 26 + (i % 7) * 3; ph = random.randint(0, per)
    vel = Vector((random.uniform(-1.0, 1.0), random.uniform(-1.0, 1.0), random.uniform(1.2, 2.6)))
    vis(dr, 1, True); vis(dr, JET_OFF + 20, False)
    for f in range(1, JET_OFF + 20, 2):
        k = (f + ph) % per; f0 = max(1, min(JET_OFF, f - k)); f0 -= f0 % 2
        base = IMPACT.get(f0, IMPACT[max(IMPACT)]) ; t = k / 60.0
        p = base + vel * t + Vector((0, 0, -0.5 * 9.81 * t * t))
        if p.z < levelA(f) - 0.05 or f > JET_OFF: p = Vector((0, 0, -5))
        dr.location = p; dr.keyframe_insert("location", frame=f)
    set_interp(dr, 'LINEAR', "location")

# ------------------------------------------------------------------ inside water A + floating chairs
W_IN = O["A_WaterIn"]
for f, l in LEVEL_KEYS: wkey(W_IN, f, Level=l)
for f in range(1, F_END + 1, 60): wkey(W_IN, f, Time=f / 60.0)
set_interp(W_IN, 'LINEAR')
vis(W_IN, 1, True); vis(W_IN, BF["b9"], False)
VOL = O["A_WaterVolume"]
for f in range(1, F_END + 1, 6):
    VOL.scale.z = max(0.001, levelA(f) - 0.05); VOL.keyframe_insert("scale", frame=f)
vis(VOL, 1, True); vis(VOL, BF["b9"], False)
FN = bpy.data.materials["M_Floor"].node_tree.nodes
VOR = FN["CAUSTIC_VOR"].inputs["W"]; CA = FN["CAUSTIC_AMT"].inputs[1]
VOR.default_value = 0.0; VOR.keyframe_insert("default_value", frame=1); VOR.default_value = F_END / 60.0 * 0.6; VOR.keyframe_insert("default_value", frame=F_END)
for f, v in ((1, 0.32), (BF["b8"] + 120, 0.32), (BF["b9"] - 4, 0.0)):
    CA.default_value = v; CA.keyframe_insert("default_value", frame=f)
for fc in iter_fcurves(bpy.data.materials["M_Floor"].node_tree.animation_data.action):
    if "CAUSTIC_VOR" in fc.data_path:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# wet trousers/shirt below the waterline (darker), drying after the drain
WET = []
for m in O["Owner.clothes"].data.materials:
    nt = m.node_tree; pr = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']
    if not pr or not pr[0].inputs["Base Color"].is_linked: continue
    p_ = pr[0]; src = p_.inputs["Base Color"].links[0].from_socket
    gz = nt.nodes.new("ShaderNodeNewGeometry"); sz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gz.outputs["Position"], sz.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.name = "WETZ"; nt.links.new(sz.outputs["Z"], lt.inputs[0])
    am = nt.nodes.new("ShaderNodeMath"); am.operation = 'MULTIPLY'; am.name = "WETAMT"; nt.links.new(lt.outputs[0], am.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["B"].default_value = (0.45, 0.45, 0.5, 1)
    nt.links.new(am.outputs[0], mx.inputs["Factor"]); nt.links.new(src, mx.inputs["A"]); nt.links.new(mx.outputs["Result"], p_.inputs["Base Color"])
    WET.append(nt)
for nt in WET:
    zin = nt.nodes["WETZ"].inputs[1]; amt = nt.nodes["WETAMT"].inputs[1]
    for f in range(1, BF["b9"] + 1, 30):
        zin.default_value = max(levelA(ff) for ff in range(1, f + 1, 10)) + 0.03; zin.keyframe_insert("default_value", frame=f)
    for f, v in ((1, 1.0), (BF["b9"] + 20, 1.0), (BF["b10"] + 40, 0.35)):
        amt.default_value = v; amt.keyframe_insert("default_value", frame=f)
CHAIRS_A = [o for o in O if o.name.startswith("A_Chair")]
TABLES_A = {i: O["A_Table%d" % i] for i in range(5)}
for c in CHAIRS_A:
    ti = int(c.name.split("Chair")[1].split("_")[0]); t = TABLES_A[ti]
    p0 = c.location.copy(); r0 = c.rotation_euler.copy()
    out = (p0 - t.location); out.z = 0; out = out.normalized()
    ph = random.uniform(0, 6.28); drift = out * random.uniform(0.32, 0.45) + Vector((random.uniform(-0.12, 0.12), random.uniform(-0.12, 0.12), 0))
    yaw = math.radians(random.uniform(-25, 25))
    for f in range(1, F_END + 1, 6):
        lv = levelA(f); fl = max(0.0, lv - 0.47)                    # half submerged: buoyant above ~0.47 m of water
        u = min(1.0, fl / 0.25)
        z = fl + (0.025 * math.sin(f / 23.0 + ph) * u)
        c.location = p0 + drift * u + Vector((0, 0, z))
        c.rotation_euler = (r0.x + math.radians(5 * math.sin(f / 31.0 + ph)) * u, r0.y + math.radians(4 * math.sin(f / 27.0 + ph)) * u, r0.z + yaw * u)
        if f > BF["b9"] - 10:
            c.location = p0; c.rotation_euler = r0
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)

# ------------------------------------------------------------------ outside flood + river + logs (A)
W_OUT = O["OUT_Flood"]
for f in range(1, F_END + 1, 60): wkey(W_OUT, f, Time=f / 60.0)
wkey(W_OUT, 1, Level=1.45); wkey(W_OUT, BF["b8"] + 30, Level=1.45); wkey(W_OUT, BF["b8"] + 115, Level=-0.12)
wkey(W_OUT, BF["b8"] + 30, AmpRiver=0.9); wkey(W_OUT, BF["b8"] + 115, AmpRiver=0.25)
set_interp(W_OUT, 'LINEAR')
LOGS = sorted([o for o in O if o.name.startswith("OUT_Log")], key=lambda o: o.name)
for i, lg in enumerate(LOGS):
    x = 9.5 + (i % 3) * 3.2; y0 = 26 - i * 9; sp_ = 4.2 + i * 0.3; rz = random.uniform(0, 6.3); ph = random.uniform(0, 6)
    for f in range(1, F_END + 1, 4):
        y = y0 - sp_ * f / 60.0
        while y < -30: y += 60
        lv = 1.25 if f < BF["b8"] else max(-0.32, 1.25 - (f - BF["b8"]) / 90.0 * 1.57)
        lg.location = (x + 0.3 * math.sin(f / 40 + ph), y, lv - 0.12 + 0.08 * math.sin(f / 17 + ph))
        lg.rotation_euler = (math.radians(8 * math.sin(f / 21 + ph)), math.radians(12 * math.sin(f / 33 + ph)), rz + f / 180.0)
        lg.keyframe_insert("location", frame=f); lg.keyframe_insert("rotation_euler", frame=f)
    set_interp(lg, 'LINEAR')
    # wrap-around jumps happen far up/down the river (|y| = 30 m, out of every framing)
for i, br in enumerate([o for o in O if o.name.startswith("OUT_Branch")]):
    x = 8.5 + i * 2.1; y0 = 15 - i * 7; ph = random.uniform(0, 6)
    for f in range(1, BF["b8"] + 1, 4):
        y = y0 - 3.6 * f / 60.0
        while y < -30: y += 60
        br.location = (x, y, 1.25 + 0.06 * math.sin(f / 13 + ph)); br.rotation_euler = (0, 0, f / 90.0 + ph)
        br.keyframe_insert("location", frame=f); br.keyframe_insert("rotation_euler", frame=f)
    vis(br, 1, True); vis(br, BF["b8"] + 30, False)

# ------------------------------------------------------------------ restaurant B (memory): surge, doors, tables, chairs, debris, lights
BX = 100.0
W_B = O["B_Surge"]; YB = W_B.location.y      # local front = world - YB
# v003 memory, staged on the VO phrases (blocking frames; VO = 645 + (f - 844) * 0.863):
#   844-896  "the river overflowed"            muddy water runs down the street toward the open front door, he watches it
#   896-995  "dirty water filled with mud"     a mud film rolls over the threshold and across the floor round his shoes; he steps back
#   995-1035 "and debris"                      logs and branches float up to the door, one slams the jamb; he flinches
#   1035-1130 "would force its way into the restaurant"  a surge wave pours through the doorway and shoves him back into the room
fb0 = BF["b5"]; F_FILM = 930; F_LOG = 1010; fdoor = 1042
# W_B = the mud film (thin, first); W_S2 = the surge wave (a copy of the same water setup)
W_S2 = W_B.copy(); W_S2.name = "B_SurgeWave"; W_B.users_collection[0].objects.link(W_S2); W_S2.animation_data_clear()
W_B.animation_data_clear()
FILM = [(1, -40.0), (fb0, -9.0), (875, -3.0), (905, -0.4), (F_FILM, 0.6), (1000, 4.0), (1100, 7.3)]
for f, yw in FILM: wkey(W_B, f, Front=yw - YB)
wkey(W_B, 1, Level=-0.6); wkey(W_B, fb0 - 1, Level=-0.6); wkey(W_B, fb0, Level=0.055); wkey(W_B, 1, Amp=0.04); wkey(W_B, 1, Lip=0.04)
FRONT = [(1, -40.0), (990, -16.0), (fdoor, 0.5), (fdoor + 70, 7.3)]
for f, yw in FRONT: wkey(W_S2, f, Front=yw - YB)
wkey(W_S2, 1, Level=0.62); wkey(W_S2, fdoor + 60, Level=0.62)
wkey(W_S2, BF["b6"] - 60, Level=0.85); wkey(W_S2, BF["b6"] - 12, Level=1.25); wkey(W_S2, BF["b6"] + 2, Level=1.75)
wkey(W_S2, 1, Lip=0.5); wkey(W_S2, fdoor + 70, Lip=0.4); wkey(W_S2, fdoor + 95, Lip=0.0)
for w_ in (W_B, W_S2):
    for f in range(1, F_END + 1, 60): wkey(w_, f, Time=f / 60.0)
    set_interp(w_, 'LINEAR')
def _pl(keys, f):
    for (f0, y0), (f1, y1) in zip(keys, keys[1:]):
        if f0 <= f <= f1: return y0 + (y1 - y0) * (f - f0) / (f1 - f0)
    return keys[-1][1] if f > keys[-1][0] else keys[0][1]
def front_y(f): return _pl(FRONT, f)
def film_y(f): return _pl(FILM, f)
def f_at_y(y):
    for f in range(fb0, BF["b6"]):
        if front_y(f) >= y: return f
    return BF["b6"]
M_SPB = bpy.data.materials.new("M_SurgeSpray"); M_SPB.use_nodes = True
_p = M_SPB.node_tree.nodes["Principled BSDF"]; _p.inputs["Base Color"].default_value = (0.80, 0.70, 0.55, 1); _p.inputs["Roughness"].default_value = 0.2
_p.inputs["Transmission Weight"].default_value = 0.3
SPRAYB = []
for i in range(45):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.012, 0.03), location=(BX, -20, -3))
    d = bpy.context.active_object; d.name = "FX_SurgeDrop%d" % i; d.data.materials.append(M_SPB); bpy.ops.object.shade_smooth()
    d.scale = (1.0, 1.0, random.uniform(1.2, 2.0)); O["B_Surge"].users_collection[0].objects.link(d); bpy.context.collection.objects.unlink(d)
    d.cycles.use_motion_blur = False; SPRAYB.append(d)
for i, d in enumerate(SPRAYB):
    x = BX - 4.5 + 9.0 * random.random(); per = random.randint(18, 30); ph = random.randint(0, per)
    v = Vector((random.uniform(-0.8, 0.8), random.uniform(2.0, 4.5), random.uniform(2.0, 4.5)))
    for f in range(1, BF["b5"] + 140, 2):
        if f < fdoor - 45 or f > fdoor + 110:
            d.location = (BX, -20, -3)
        else:
            k = (f + ph) % per; t = k / 60.0; y0 = front_y(f - k)
            boost = 1.8 if abs(y0 + 0.3) < 0.8 else 1.0
            d.location = Vector((x, y0, 0.62 + 0.75)) + v * boost * t + Vector((0, 0, -0.5 * 9.81 * t * t))
            if d.location.z < 0.5: d.location = (BX, -20, -3)
        d.keyframe_insert("location", frame=f)
    set_interp(d, 'CONSTANT', "location")
# doors: propped open (restaurant open for business), the water walks straight in
for k, sgn in ((0, 1), (1, -1)):
    d = O["B_Door%d" % k]; d.rotation_mode = 'XYZ'; d.rotation_euler = (0, 0, math.radians(sgn * 92)); d.keyframe_insert("rotation_euler", frame=1)
# tables tip + slide; cloths ride their tables; chairs tumble downstream
for i in range(5):
    t = O["B_Table%d" % i]; cl = O["B_Cloth%d" % i]
    cl.parent = t; cl.matrix_parent_inverse = t.matrix_world.inverted() if False else Matrix.Identity(4)
    cl.location = (0, 0, 0); cl.rotation_euler = (0, 0, 0); cl.scale = (1, 1, 1)
    p0 = t.location.copy(); r0 = t.rotation_euler.copy(); fh = f_at_y(p0.y - 0.4)
    t.keyframe_insert("location", frame=fh); t.keyframe_insert("rotation_euler", frame=fh)
    smax = max(0.3, 5.4 - p0.y)
    for df, slide, tip_, lift in ((10, 0.5, 35, 0.15), (24, 1.3, 78, 0.35), (45, 2.0, 88, 0.45), (120, 2.6, 92, 0.5)):
        t.location = p0 + Vector((random.uniform(-0.15, 0.15), min(slide, smax), lift)); t.rotation_euler = (r0.x + math.radians(tip_), r0.y, r0.z + math.radians(random.uniform(-10, 10)))
        t.keyframe_insert("location", frame=fh + df); t.keyframe_insert("rotation_euler", frame=fh + df)
for c in [o for o in O if o.name.startswith("B_Chair")]:
    p0 = c.location.copy(); r0 = c.rotation_euler.copy(); fh = f_at_y(p0.y - 0.3)
    c.keyframe_insert("location", frame=fh); c.keyframe_insert("rotation_euler", frame=fh)
    ax = random.choice((0, 1)); sg = random.choice((-1, 1)); dist = min(random.uniform(1.4, 2.6), max(0.4, 5.6 - p0.y))
    for df, u in ((8, 0.25), (20, 0.6), (40, 0.9), (90, 1.0)):
        c.location = p0 + Vector((random.uniform(-0.2, 0.2) * u, dist * u, (0.5 + 0.35 * math.sin(u * 3)) * u))
        rr = [r0.x, r0.y, r0.z + math.radians(40 * sg * u)]; rr[ax] += math.radians(sg * 95 * u)
        c.rotation_euler = rr; c.keyframe_insert("location", frame=fh + df); c.keyframe_insert("rotation_euler", frame=fh + df)
    pe = c.location.copy(); re_ = c.rotation_euler.copy(); ph2 = random.uniform(0, 6)
    for f in range(fh + 100, BF["b6"] + 1, 12):
        k = (f - fh - 90) / 60.0
        c.location = pe + Vector((0.25 * math.sin(k * 0.9 + ph2), min(0.12 * k, max(0.0, 6.0 - pe.y)), 0.05 * math.sin(k * 3 + ph2)))
        c.rotation_euler = (re_.x + 0.08 * math.sin(k * 2 + ph2), re_.y, re_.z + 0.15 * k * sg)
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
# logs + branches: ride the mud film down the street to the threshold (one slams the right jamb at F_LOG), then the wave carries them in
LOGS_B = [o for o in O if o.name.startswith("B_Log")] + [o for o in O if o.name.startswith("B_Branch")]
for i, lg in enumerate(LOGS_B):
    ph = random.uniform(0, 6)
    if i == 0: xo, stop, arr = BX + 1.45, -0.42, F_LOG
    else: xo, stop, arr = BX - 3.2 + (i * 1.9) % 6.4, -0.6 - 0.5 * (i % 3), F_LOG - 25 + 9 * i
    for f in range(1, BF["b6"] + 1, 2):
        if f < fb0 + 20: lg.location = (xo, -20, -3.0); lg.keyframe_insert("location", frame=f); lg.keyframe_insert("rotation_euler", frame=f); continue
        u = min(1.0, max(0.0, (f - (arr - 70)) / 70.0)); y = -6.5 + (stop + 6.5) * smoothstep(u)
        bump = 0.0
        if i == 0 and F_LOG <= f <= F_LOG + 14: bump = -0.18 * math.sin((f - F_LOG) / 14.0 * math.pi)
        fy = front_y(f) - 0.6 - 0.45 * i
        if fy > y: y = min(fy, 6.0 - 0.3 * i)
        z = -0.06 if f < fdoor + 4 else _pl([(fdoor, 0.0), (fdoor + 20, 0.55), (BF["b6"] - 60, 0.78)], f)
        lg.location = (xo + 0.15 * math.sin(f / 15 + ph), y + bump, z)
        lg.rotation_euler = (math.radians(6 * math.sin(f / 9 + ph)), math.radians(8 * math.sin(f / 11 + ph)), (math.radians(80) if i == 0 else ph) + 0.004 * f)
        lg.keyframe_insert("location", frame=f); lg.keyframe_insert("rotation_euler", frame=f)
    set_interp(lg, 'LINEAR')
# ------------------------------------------------------------------ lights: shared bulb material (A off until the drain is done; B on until the surge)
BUL = bpy.data.materials["M_Bulb"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def bulb(f, s):
    BUL.default_value = s; BUL.keyframe_insert("default_value", frame=f)
F_ON = BF["b9"] + 40
for f, s in ((1, 0.0), (fb0 - 1, 0.0), (fb0, 9.0), (fdoor + 20, 9.0), (fdoor + 22, 0.5), (fdoor + 25, 8.0), (fdoor + 28, 0.0), (fdoor + 33, 6.0), (fdoor + 35, 0.0),
             (BF["b6"], 0.0), (F_ON, 0.0), (F_ON + 3, 9.0), (F_ON + 6, 2.0), (F_ON + 9, 9.0)):
    bulb(f, s)
act = bpy.data.materials["M_Bulb"].node_tree.animation_data.action
for fc in iter_fcurves(act):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for o in O:
    if o.type == 'LIGHT' and "_Bulb" in o.name:
        isA = o.name.startswith("A_")
        seq = [(1, 0.0), (F_ON, 0.0), (F_ON + 3, 40.0), (F_ON + 6, 10.0), (F_ON + 9, 40.0)] if isA else \
              [(1, 0.0), (fb0, 40.0), (fdoor + 20, 40.0), (fdoor + 22, 2.0), (fdoor + 25, 35.0), (fdoor + 28, 0.0), (fdoor + 33, 25.0), (fdoor + 35, 0.0)]
        for f, e in seq:
            o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
        for fc in iter_fcurves(o.data.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# A floor: wet (glossy) while flooded and draining, dry after
FL = bpy.data.materials["M_Floor"].node_tree.nodes["Principled BSDF"].inputs["Roughness"]
for f, r_ in ((1, 0.08), (BF["b9"], 0.08), (BF["b9"] + 70, 0.45)):
    FL.default_value = r_; FL.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ cross-section: hide the front, show the cut + arrows
SEC_ON, SEC_OFF = BF["b7"] + 8, BF["b9"] + 6
FRONT_OBJS = [o for o in O if o.name.startswith(("A_WallFront", "A_WinF1", "A_WinF2", "A_Awning", "A_WainscotFront", "OUT_StreetFront", "OUT_BankWallFront", "A_SignBoard", "A_SignPosts", "A_Logo"))]
for o in FRONT_OBJS:
    vis(o, 1, True); vis(o, SEC_ON, False); vis(o, SEC_OFF, True)
for o in [o for o in O if o.name.startswith("A_Door")]:
    vis(o, 1, True); vis(o, SEC_ON, False)
SEC_OBJS = [o for o in O if o.name.startswith("SEC_")]
for o in SEC_OBJS:
    vis(o, 1, False); vis(o, SEC_ON, True); vis(o, SEC_OFF, False)
wkey(W_OUT, 1, CutY=-1000.0); wkey(W_OUT, SEC_ON - 1, CutY=-1000.0); wkey(W_OUT, SEC_ON, CutY=-0.3); wkey(W_OUT, SEC_OFF - 1, CutY=-0.3); wkey(W_OUT, SEC_OFF, CutY=-1000.0)
for fc in iter_fcurves(W_OUT.animation_data.action):
    if "CutY" in fc.data_path or W_OUT["_ws"]["CutY"] in fc.data_path:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# section faces follow the levels (inside: levelA; outside: 1.2 -> 0.12 over b8..b8+90)
SIN, SE, SWf = O["SEC_WaterInFace"], O["SEC_FloodFaceEast"], O["SEC_FloodFaceWest"]
for f in range(SEC_ON, SEC_OFF + 1, 4):
    SIN.scale.z = max(0.001, levelA(f)); SIN.keyframe_insert("scale", frame=f)
    lo = 1.45 if f < BF["b8"] else max(0.001, 1.45 - (f - BF["b8"]) / 90.0 * 1.57)
    for o in (SE, SWf): o.scale.z = lo; o.keyframe_insert("scale", frame=f)
# arrows: grow in, pulse toward the wall, fade out when the river drops
ARR = [o for o in O if o.name.startswith("SEC_Arr")]
for o in ARR:
    isin = "ArrIn" in o.name; side = 1 if "_E" in o.name else -1; p0 = o.location.copy()
    f_in = BF["b7"] + 225 if isin else BF["b7"] + 258
    d = Vector((side, 0, 0)) if isin else Vector((-side, 0, 0))
    o.scale = (0.01, 0.01, 0.01); o.keyframe_insert("scale", frame=1); o.keyframe_insert("scale", frame=f_in)
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f_in + 18)
    for f in range(f_in, BF["b8"] + 60, 6):
        o.location = p0 + d * (0.25 * (0.5 + 0.5 * math.sin((f - f_in) / 9.0))); o.keyframe_insert("location", frame=f)
    o.keyframe_insert("scale", frame=BF["b8"] + 40); o.scale = (0.01, 0.01, 0.01); o.keyframe_insert("scale", frame=BF["b8"] + 70)
# ------------------------------------------------------------------ pump (patio, drain beat): hidden until the river drops; shakes while it runs
PUMP = O["PR_Pump"]; PUMP.location = (6.05, 4.1, -0.2); P0 = PUMP.location.copy()
vis(PUMP, 1, False); vis(PUMP, BF["b8"] + 30, True)
PUMP.rotation_mode = 'XYZ'; PR0 = PUMP.rotation_euler.copy()
for f in range(BF["b8"] + 30, F_END + 1, 2):
    run = BF["b8"] + 110 <= f <= BF["b9"]
    a_ = 0.004 if run else 0.0
    PUMP.location = P0 + Vector((random.uniform(-a_, a_), random.uniform(-a_, a_), random.uniform(0, a_)))
    PUMP.keyframe_insert("location", frame=f)
# hoses: suction (into the open window, down into the room) and discharge (over the bank wall), as bevelled curves
def hose_curve(name, pts, r=0.035):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4
    s_ = cu.splines.new('BEZIER'); s_.bezier_points.add(len(pts) - 1)
    for bp, p in zip(s_.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); O["PR_Pump"].users_collection[0].objects.link(o)
    cu.materials.append(bpy.data.materials.get("M_DischargeHose") or mat_hose()); return o
def mat_hose():
    m = bpy.data.materials.new("M_DischargeHose"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (0.05, 0.25, 0.85, 1); p.inputs["Roughness"].default_value = 0.4
    return m
SUC = hose_curve("PR_SuctionHose", [P0 + Vector((-0.30, 0.0, 0.35)), Vector((5.6, 4.1, 1.9)), Vector((5.15, 4.1, 2.25)), Vector((4.6, 4.1, 1.5)), Vector((4.2, 4.2, 0.05))])
DIS = hose_curve("PR_DischargeHose", [P0 + Vector((0.30, 0.0, 0.35)), Vector((6.75, 4.0, 0.75)), Vector((7.3, 3.8, 0.4)), Vector((7.6, 3.6, -0.2))])
for o in (SUC, DIS): vis(o, 1, False); vis(o, BF["b8"] + 30, True)
# discharge gush (a short jet from the hose end) while the pump runs
GUSH = O["FX_Jet0"].copy(); GUSH.data = O["FX_Jet0"].data.copy(); GUSH.name = "FX_Gush"; O["FX_Jet0"].users_collection[0].objects.link(GUSH)
GUSH.animation_data_clear(); GUSH.data.animation_data_clear()
gp_ = GUSH.data.splines[0].bezier_points
for bp, p in zip(gp_, (Vector((7.6, 3.6, -0.18)), Vector((8.1, 3.4, -0.45)), Vector((8.4, 3.3, -1.0)))):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
GUSH.data.bevel_depth = 0.05
vis(GUSH, 1, False); vis(GUSH, BF["b8"] + 112, True); vis(GUSH, BF["b9"], False)
# hose + nozzle on the floor are tidied away for the spotless end (hidden while the camera is outside in the section)
for o in (HOSE, NOZ): vis(o, 1, True); vis(o, BF["b8"] + 100, False)

# ------------------------------------------------------------------ acting beats (head, spine, face, gestures)
blinks(OWR, [40, 230, 410, 700, 1230, 1400, 1580, 1760, 1990, 2190, 2350, 2470, 2600])
# spine/head per beat; head pitch + looks down, yaw + turns to his left (+X)
for f in range(20, F_END, 40):   # breathing on the root (chest rise) between the beat keys
    pass
# face: calm in the hose beats, satisfied smile at "filled the building first", relief at the lights, warm smile at the end
for f, kw in ((1, dict(smile=0.4, brow=0.25)), (BF["b6"] + 240, dict(smile=0.4, brow=0.2)), (BF["b6"] + 280, dict(smile=0.85, brow=0.4)),
              (BF["b7"] + 100, dict(smile=0.3)), (BF["b7"] + 200, dict(smile=0.55, brow=0.35)), (BF["b7"] + 420, dict(smile=0.7, brow=0.3)), (BF["b7"] + 300, dict(smile=0.0, brow=-0.3, squint=0.2)), (BF["b8"] + 120, dict(smile=0.2, brow=0.1)),
              (BF["b9"] + 45, dict(smile=0.7, brow=0.6)), (BF["b10"], dict(smile=0.95, brow=0.35)), (F_END, dict(smile=1.0, brow=0.35))):
    key_face(OWR, f, **kw)
# left-hand gesture: points at the east wall in the section ("pushed outward against the walls")
GF = BF["b7"] + 160
place_hand(OWR, "L", GF, Vector((OX + 0.62, OY - 0.30, 1.30)), Vector((0, 0, -1)), Vector((1, -0.25, 0.1)), skin=0.02)
apply_pose(OWR, "L", "relaxed", GF - 20); apply_pose(OWR, "L", "point", GF); apply_pose(OWR, "L", "point", GF + 90); apply_pose(OWR, "L", "relaxed", GF + 120)
hang("L", GF - 30, fwd=0.03); hang("L", GF + 130, fwd=0.03)
for f in range(GF + 160, BF["b10"] - 10, 60): hang("L", f, fwd=0.03 + 0.01 * math.sin(f / 40), out=0.02)
for f in range(RELEASE + 70, BF["b10"] - 10, 60): hang("R", f, fwd=0.03 + 0.01 * math.sin(f / 37), out=0.02)
# end: both arms open, palms up, welcoming (no contact)
EF = BF["b10"] + 25
for s in "LR":
    sx = 1 if s == "L" else -1
    hang(s, BF["b10"] - 5, fwd=0.03)
    place_hand(OWR, s, EF, Vector((OX + sx * 0.27, OY - 0.42, 1.10)), Vector((0, 0, 1)), Vector((sx * 0.35, -1, 0.1)), skin=0.02)
    place_hand(OWR, s, WK0 - 14, Vector((OX + sx * 0.29, OY - 0.43, 1.12)), Vector((0, 0, 1)), Vector((sx * 0.4, -1, 0.1)), skin=0.02)
    for f_ in (EF - 10, WK0 - 14): key_pole(s, f_, (OX + sx * 0.50, OY + 0.25, 0.85))
    apply_pose(OWR, s, "relaxed", BF["b10"]); apply_pose(OWR, s, "open_alarm", EF)
for s in "LR":
    pb = OWR.pose.bones["Pole_elbow." + s]

# ------------------------------------------------------------------ idle arms in FK (the IK solve twisted the upper arm and ballooned the sleeve)
def _axis_for(bone, probe, want, ang):
    pb = OWR.pose.bones[bone]; pb.rotation_mode = 'QUATERNION'; q0 = pb.rotation_quaternion.copy(); best = None
    for ax in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        for d in (1, -1):
            pb.rotation_quaternion = Quaternion(ax, math.radians(ang * d)); upd()
            v = (OWR.matrix_world @ OWR.pose.bones[probe].head).dot(Vector(want))
            if best is None or v > best[0]: best = (v, ax, d)
    pb.rotation_quaternion = q0; upd()
    return best[1], best[2]
FKAX = {}
_cons = [c_ for s_ in "LR" for c_ in (OWR.pose.bones["lowerarm02." + s_].constraints[0],) + tuple(c for c in OWR.pose.bones["wrist." + s_].constraints if c.type == 'COPY_ROTATION')]
_old = [(c_, c_.influence, c_.mute) for c_ in _cons]
for c_ in _cons: c_.mute = True
upd()
for s_ in "LR":
    FKAX["sh" + s_] = _axis_for("shoulder01." + s_, "wrist." + s_, (0, 0, -1), 8)
    FKAX["ua" + s_] = _axis_for("upperarm01." + s_, "wrist." + s_, (0, 0, -1), 38)
    FKAX["fl" + s_] = _axis_for("lowerarm01." + s_, "wrist." + s_, (0, -1, 0), 20)
# forearm twist so the idle palm faces the thigh (not up/forward)
def _palm_n(s_):
    PB = OWR.pose.bones; Mw = OWR.matrix_world
    d = (Mw @ PB["finger3-1." + s_].head) - (Mw @ PB["wrist." + s_].head); a = (Mw @ PB["finger2-1." + s_].head) - (Mw @ PB["finger5-1." + s_].head)
    n = d.cross(a) if s_ == "L" else a.cross(d); return n.normalized()
for s_ in "LR":
    for key, bone, ang in (("sh", "shoulder01.", 7.0), ("ua", "upperarm01.", 39.0), ("fl", "lowerarm01.", 10.0)):
        ax, d = FKAX[key + s_]; OWR.pose.bones[bone + s_].rotation_quaternion = Quaternion(ax, math.radians(ang * d))
    upd(); best = None
    body = Vector((-1 if s_ == "L" else 1, 0, 0))
    for tw in range(-90, 91, 10):
        OWR.pose.bones["lowerarm02." + s_].rotation_quaternion = Quaternion((0, 1, 0), math.radians(tw)); upd()
        v = -_palm_n(s_).dot(body) if False else _palm_n(s_).dot(body)
        if best is None or v > best[0]: best = (v, tw)
    FKAX["tw" + s_] = best[1]
    for bone in ("shoulder01.", "upperarm01.", "lowerarm01.", "lowerarm02."): OWR.pose.bones[bone + s_].rotation_quaternion = Quaternion()
for c_, inf, mu in _old: c_.mute = mu
upd(); log("FKAX", FKAX)
def fk_hang(s_, f, swing=0.0, bend=10.0):
    pbt = OWR.pose.bones["lowerarm02." + s_]; pbt.rotation_mode = 'QUATERNION'
    pbt.rotation_quaternion = Quaternion((0, 1, 0), math.radians(FKAX["tw" + s_])); pbt.keyframe_insert("rotation_quaternion", frame=f, group=pbt.name)
    for key, bone, ang in (("sh", "shoulder01.", 7.0), ("ua", "upperarm01.", 39.0), ("fl", "lowerarm01.", bend)):
        ax, d = FKAX[key + s_]; pb = OWR.pose.bones[bone + s_]; pb.rotation_mode = 'QUATERNION'
        q = Quaternion(ax, math.radians(ang * d))
        if key == "ua" and swing:
            q = q @ Quaternion(FKAX["fl" + s_][0], math.radians(swing * FKAX["fl" + s_][1]))
        pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
def ik_amount(s_, f, v):
    for c_ in (OWR.pose.bones["lowerarm02." + s_].constraints[0], [c for c in OWR.pose.bones["wrist." + s_].constraints if c.type == 'COPY_ROTATION'][0]):
        c_.influence = v; c_.keyframe_insert("influence", frame=f)
def fk_span(s_, f0, f1):
    for f in list(range(f0, f1, 40)) + [f1]:
        fk_hang(s_, f, swing=2.0 * math.sin(f / 53.0 + (0 if s_ == "L" else 1.7)), bend=9 + 3 * math.sin(f / 71.0))
ik_amount("L", 1, 0.0); fk_span("L", 1, GF - 5)
ik_amount("L", GF - 30, 0.0); ik_amount("L", GF - 8, 1.0); ik_amount("L", GF + 122, 1.0); ik_amount("L", GF + 146, 0.0)
fk_span("L", GF + 120, BF["b10"] + 5)
ik_amount("R", 1, 1.0); ik_amount("R", RELEASE + 6, 1.0); ik_amount("R", RELEASE + 30, 0.0)
fk_span("R", RELEASE + 4, BF["b10"] + 5)
for s_ in "LR":
    ik_amount(s_, BF["b10"] + 2, 0.0); ik_amount(s_, EF - 2, 1.0)
# v004 end: the welcome releases into a walk out to the front door (FK arms swinging), then he stands at the door facing the river
for s_ in "LR":
    ik_amount(s_, WK0 - 14, 1.0); ik_amount(s_, WK0 + 8, 0.0)
    ph_ = 0.0 if s_ == "L" else math.pi
    for f in range(WK0 + 8, WK1 + 1, 6):
        u_ = (f - WK0) / float(WK1 - WK0); cyc_ = (u_ * WALK_D / 0.72) * math.pi      # one arm swing per step, opposite the same-side leg
        fk_hang(s_, f, swing=14.0 * math.sin(cyc_ + ph_ + math.pi), bend=14)
    for f in (WK1 + 10, WT1, F_END - 40, F_END): fk_hang(s_, f, swing=2.0 * math.sin(f / 30.0), bend=12)
    apply_pose(OWR, s_, "relaxed", WK0 + 8); apply_pose(OWR, s_, "relaxed", F_END)
def _wpath(f):
    u_ = min(1.0, max(0.0, (f - WK0) / float(WK1 - WK0)))
    return Vector((OX, OY - WALK_D * u_, 0.0))
H.walk(_wpath, lambda f: 0.0, WK0, WK1, stride=0.72, lift=0.07, bob=0.02, crouch=0.02, lean=4.0)
# turn toward the river: a two-step pivot on the spot
PD = Vector((OX, OY - WALK_D))
for s_, f0_ in (("L", WK1 + 2), ("R", WK1 + 11)):
    a0 = H.foot_xy(s_, PD, 0.0); a1 = H.foot_xy(s_, PD, DOOR_YAW)
    H.key_foot(s_, f0_, a0, 8 if s_ == "L" else -8)
    H.key_foot(s_, f0_ + 5, a0.lerp(a1, 0.5), (8 if s_ == "L" else -8) + DOOR_YAW * 0.5, lift=0.05)
    H.key_foot(s_, f0_ + 10, a1, (8 if s_ == "L" else -8) + DOOR_YAW)
    H.key_foot(s_, F_END, a1, (8 if s_ == "L" else -8) + DOOR_YAW)
for f, yw, fl, hd in ((WK1 + 2, 0.0, 4, (2, 0)), (WK1 + 12, DOOR_YAW * 0.55, 3, (0, 10)), (WT1, DOOR_YAW, 2, (-2, 8)), (F_END - 50, DOOR_YAW, 2, (-3, 12)), (F_END, DOOR_YAW, 2, (-3, 6))):
    H.key_root(f, Vector((PD.x, PD.y, ROOT_Z - 0.015)), yaw=yw, flex=fl * 0.4)
    H.key_spine(f, flex=fl, head=hd)

# ------------------------------------------------------------------ the memory (b5): he stands in his open front door as the river comes in
MB0, MB1 = BF["b5"], BF["b6"] - 1
OFFB = Vector((100.0 - OX, 0.5 - OY, 0.0))         # A spot (0.3, 2.9) -> B front doorway (100.0, 0.5), facing the street (-Y)
for f_, loc_ in ((1, Vector()), (MB0 - 1, Vector()), (MB0, OFFB), (MB1, OFFB), (MB1 + 1, Vector())):
    OWR.location = loc_; OWR.keyframe_insert("location", frame=f_)
for fc in iter_fcurves(OWR.animation_data.action):
    if fc.data_path == "location":
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for o_ in [NOZ, HOSE] + JETS + [FOAM] + DROPS + [O[n] for n in ("HK_Hose0", "HK_Hose1") if n in O]:
    vis(o_, MB0, False); vis(o_, MB1 + 1, True)
# root path back into the room (A coords: dy along +Y = backwards into the restaurant)
ROOTM = [(MB0, 0.0), (945, 0.0), (985, 0.36), (1008, 0.36), (1020, 0.52), (fdoor, 0.52), (fdoor + 14, 1.05), (fdoor + 34, 1.75), (fdoor + 60, 1.95), (MB1, 2.1)]
def rdy(f): return _pl(ROOTM, f)
def mstand(f, flex=0.0, head=(0.0, 0.0), side=0.0, twist=0.0, dz=0.0):
    H.key_root(f, Vector((OX, OY + rdy(f), ROOT_Z - 0.015 + dz)), flex=flex * 0.4, side=side)
    H.key_spine(f, flex=flex, twist=twist, side=side * 0.5, head=head)
#   flex + = lean forward, head (pitch + = down, yaw + = to his left)
for f_, fl, hd, sd, tw, dz in ((MB0, 4, (4, 28), 0, 6, 0), (870, 5, (6, 34), 0, 8, 0), (896, 6, (12, 20), 0, 4, 0),
                               (925, 10, (30, 4), 0, 0, -0.01), (945, 12, (36, 0), 0, 0, -0.02), (965, 6, (30, -6), 3, 0, -0.01), (985, 8, (26, 4), -3, 0, -0.01),
                               (1003, 4, (6, 30), 0, 10, 0), (1010, -8, (-4, 26), 0, 12, 0.01), (1022, -10, (-2, 16), 0, 6, 0.0), (fdoor - 4, -4, (4, 10), 0, 0, 0),
                               (fdoor + 6, -18, (-12, 0), 4, -6, 0.02), (fdoor + 20, -14, (-6, -10), -6, 8, -0.03), (fdoor + 40, 6, (16, 6), 4, 0, -0.06),
                               (fdoor + 80, 8, (20, -8), 0, -4, -0.05), (MB1 - 40, 4, (8, 0), 0, 0, -0.04), (MB1, 6, (12, 0), 0, 0, -0.04)):
    mstand(f_, flex=fl, head=hd, side=sd, twist=tw, dz=dz)
stand(MB0 - 1, flex=5, head=(10, -25)); stand(MB1 + 1, flex=5, head=(10, -25))
# feet: planted in the doorway, two steps back from the mud, braced on the flinch, swept back by the wave (under water then)
def mfoot(s_, f, dy, lift=0.0, yaw=None):
    dx = 0.13 if s_ == "L" else -0.13
    H.key_foot(s_, f, Vector((OX + dx, OY + dy)), yaw if yaw is not None else (8 if s_ == "L" else -8), lift=lift)
for s_ in "LR":
    H.key_foot(s_, MB0 - 1, Vector((OX + (0.13 if s_ == "L" else -0.13), OY)), 8 if s_ == "L" else -8)
    H.key_foot(s_, MB1 + 1, Vector((OX + (0.13 if s_ == "L" else -0.13), OY)), 8 if s_ == "L" else -8)
for s_, keys in (("L", [(MB0, 0.0), (945, 0.0), (953, 0.17, 0.07), (961, 0.36), (1012, 0.36), (1017, 0.46, 0.05), (1022, 0.55), (fdoor + 2, 0.55), (fdoor + 14, 1.0, 0.1), (fdoor + 26, 1.45), (fdoor + 40, 1.85), (MB1, 2.1)]),
                 ("R", [(MB0, 0.0), (961, 0.0), (969, 0.17, 0.07), (977, 0.36), (1022, 0.36), (fdoor + 2, 0.4), (fdoor + 20, 1.15, 0.12), (fdoor + 34, 1.7), (fdoor + 50, 1.95), (MB1, 2.05)])):
    for k in keys:
        mfoot(s_, k[0], k[1], lift=(k[2] if len(k) > 2 else 0.0))
# arms (FK): relaxed watching, out for balance on the steps, up in front on the flinch, flung up by the wave, out wading
def fk_arm(s_, f, ua=39.0, bend=10.0, fwd=0.0):
    pbt = OWR.pose.bones["lowerarm02." + s_]; pbt.rotation_mode = 'QUATERNION'
    pbt.rotation_quaternion = Quaternion((0, 1, 0), math.radians(FKAX["tw" + s_])); pbt.keyframe_insert("rotation_quaternion", frame=f, group=pbt.name)
    for key, bone, ang in (("sh", "shoulder01.", 7.0), ("ua", "upperarm01.", ua), ("fl", "lowerarm01.", bend)):
        ax, d = FKAX[key + s_]; pb = OWR.pose.bones[bone + s_]; pb.rotation_mode = 'QUATERNION'
        q = Quaternion(ax, math.radians(ang * d))
        if key == "ua" and fwd: q = q @ Quaternion(FKAX["fl" + s_][0], math.radians(fwd * FKAX["fl" + s_][1]))
        pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
_ARMB = tuple(b + s_ for b in ("shoulder01.", "upperarm01.", "lowerarm01.", "lowerarm02.") for s_ in "LR")
for fc in iter_fcurves(OWR.animation_data.action):
    if any('"%s"' % b in fc.data_path for b in _ARMB):
        for kp in [kp for kp in fc.keyframe_points if MB0 <= kp.co.x <= MB1][::-1]: fc.keyframe_points.remove(kp)
for s_ in "LR":
    ik_amount(s_, MB0 - 1, 1.0 if s_ == "R" else 0.0); ik_amount(s_, MB0, 0.0); ik_amount(s_, MB1, 0.0); ik_amount(s_, MB1 + 1, 1.0 if s_ == "R" else 0.0)
    m = 1 if s_ == "L" else -1
    for f_, ua, bend, fwd in ((MB0, 37, 12, 4), (896, 36, 14, 6), (940, 28, 24, 10), (962, 22, 30, 8), (985, 30, 20, 8), (1004, 34, 14, 4),
                              (1010, 20, 95, 55), (1024, 24, 85, 45), (fdoor - 4, 26, 60, 30),
                              (fdoor + 6, -5, 35, 40), (fdoor + 20, 2, 30, 30), (fdoor + 40, 16, 35, 22), (fdoor + 80, 20, 30, 18), (MB1 - 30, 22, 30, 15), (MB1, 22, 30, 15)):
        fk_arm(s_, f_, ua=ua + (2 * m if f_ % 2 else 0), bend=bend, fwd=fwd)
for f_ in (MB0 - 1, MB1 + 1):
    for _n, _q in R_REL_POSE.items():
        _pb = OWR.pose.bones[_n]; _pb.rotation_quaternion = _q; _pb.keyframe_insert("rotation_quaternion", frame=f_, group=_n)
    apply_pose(OWR, "L", "relaxed", f_)
for f_ in (MB0, 1004, MB1):
    apply_pose(OWR, "R", "relaxed", f_); apply_pose(OWR, "L", "relaxed", f_)
for f_ in (1010, fdoor + 6, fdoor + 40):
    apply_pose(OWR, "R", "open_alarm", f_); apply_pose(OWR, "L", "open_alarm", f_)
for f_, kw in ((MB0 - 1, dict(smile=0.4, brow=0.25)), (MB0, dict(smile=-0.1, brow=0.6)), (890, dict(smile=-0.3, brow=0.9, jaw=0.1)),
               (935, dict(smile=-0.4, brow=1.0, jaw=0.2)), (1004, dict(smile=-0.3, brow=0.8, jaw=0.1)), (1010, dict(smile=-0.5, brow=1.0, jaw=0.55, squint=0.3)),
               (fdoor + 4, dict(smile=-0.5, brow=1.0, jaw=0.6, squint=0.4)), (fdoor + 40, dict(smile=-0.4, brow=1.0, jaw=0.45)),
               (MB1, dict(smile=-0.35, brow=0.9, jaw=0.35)), (MB1 + 1, dict(smile=0.4, brow=0.25))):
    key_face(OWR, f_, **kw)
blinks(OWR, [MB0 + 30, 1005, fdoor + 70])
quat_continuity(OWR)

# ------------------------------------------------------------------ the ONE camera
cd = bpy.data.cameras.new("CAM_Film"); cd.lens = 24; cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 400
cam = bpy.data.objects.new("CAM_Film", cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("CAM_Target", None); sc.collection.objects.link(tgt)
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = tgt; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
cd.dof.use_dof = False
exec(open(os.path.join(HERE, "02c_camera.py")).read())
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
json.dump(LOG, open(os.path.join(os.path.dirname(HERE), "review", "animate_log.json"), "w"), indent=0)
print("ANIM_OK", OUT)
