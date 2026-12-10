"""CaveWrongTurn v001 stage B: all animation + the one camera.
blender -b build.blend --python 02_animate.py -- <out.blend> [beats.json]
Beats (2.4 wps blocking, start 0.3 s; retimed per beat when the VO arrives):
 B1 19 crawl  B2 490 tight  B3 636 read/open up (map)  B4 1157 wrong turn  B5 1353 not the passage
 B6 1599 tighter  B7 1870 stuck upside down  B8 2066 rescuers  B9 2312 never got him out  B10 2508 sealed  B11 2729 still inside
 end 2874"""
import bpy, sys, os, math, json, random
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.join(HERE, "..", "..", "pipeline")
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
exec(open(os.path.join(HERE, "lib_anim.py")).read())
import random
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
sc = bpy.context.scene; O = bpy.data.objects
B = dict(B1=19, B2=490, B3=636, B4=1157, B5=1353, B6=1599, B7=1870, B8=2066, B9=2312, B10=2508, B11=2729, END=2874)
if len(a) > 1 and os.path.exists(a[1]):
    B.update({k: v for k, v in json.load(open(a[1])).items() if k in B})
sc.frame_start, sc.frame_end = 1, B["END"]
PASS = eval(sc["PASS"]); CH = eval(sc["CHAMBERS"])
R_ = math.radians
def lerp(a_, b_, u): return a_ + (b_ - a_) * u
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def ramp(f, f0, f1): return ss((f - f0) / max(1, f1 - f0))

# ------------------------------------------------------------------ rock BVHs for floor / ceiling queries
def bvh_of(o):
    me = o.data; M = o.matrix_world
    return BVHTree.FromPolygons([M @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
BV_BACK = bvh_of(O["ROCK_Back"]); BV_FRONT = bvh_of(O["ROCK_Front"])
def cast(p, d, back=True, dist=3.0):
    h = (BV_BACK if back else BV_FRONT).ray_cast(Vector(p), Vector(d).normalized(), dist)
    return h[0]
def floor_at(x, z_from, y=0.08):
    h = cast((x, y, z_from), (0, 0, -1)); return h.z if h else None
def ceil_at(x, z_from, y=0.08):
    h = cast((x, y, z_from), (0, 0, 1)); return h.z if h else None

# ------------------------------------------------------------------ the caver's route: WRONG centre line + into the pocket to the crack lip
def catmull_pts(pts, n=10):
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i] * 2 - P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1] * 2 - P[i]
        p1, p2 = P[i], P[i + 1]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1]); return out
ROUTE_C = catmull_pts([(x, 0, z) for x, z, h, w in PASS["WRONG"]] + [(6.45, 0, -4.75)], 12)
# floor points along the route (ray down from the centre line), smoothed
Y_OFF = 0.08          # his crawl line sits 12 cm toward the back wall, so both hands plant over real floor in the cut views
FL = []
for c in ROUTE_C:
    z = floor_at(c.x, c.z, Y_OFF)
    FL.append(Vector((c.x, Y_OFF, z if z is not None else c.z - 0.3)))
for _ in range(3):
    FL = [FL[0]] + [(FL[i - 1] + FL[i] * 2 + FL[i + 1]) / 4 for i in range(1, len(FL) - 1)] + [FL[-1]]
ARC = [0.0]
for p, q in zip(FL, FL[1:]): ARC.append(ARC[-1] + (q - p).length)
def fl(s):
    s = max(0.0, min(ARC[-1], s))
    i = max(j for j in range(len(ARC) - 1) if ARC[j] <= s) if s < ARC[-1] else len(ARC) - 2
    u = (s - ARC[i]) / max(1e-6, ARC[i + 1] - ARC[i]); return FL[i].lerp(FL[i + 1], u)
def tan_at(s, span=0.5):
    return (fl(s + span / 2) - fl(s - span / 2)).normalized()
def up_of(t):
    u = Vector((-t.z, 0, t.x))
    return u if u.z > 0 else -u
print("ROUTE length", round(ARC[-1], 2))

# ------------------------------------------------------------------ rigs
CAV = O["Caver"]; R1 = O["Rescuer1"]; R2 = O["Rescuer2"]
CTRL = {}
for rg in (CAV, R1, R2):
    CTRL[rg.name] = make_human_ctrl(rg)
    add_hand_limits(rg)
    for s in "LR":   # MPFB rest elbow ~46deg: open the elbow so arms can straighten (LESSONS 8)
        lo = rg.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = R_(-40); lo.ik_max_x = R_(145)
def leg_ik(rg, on):
    for s in "LR":
        for c in rg.pose.bones["lowerleg02." + s].constraints:
            if c.type == 'IK': c.influence = 1.0 if on else 0.0
        for c in rg.pose.bones["foot." + s].constraints:
            if c.type == 'COPY_ROTATION': c.influence = 1.0 if on else 0.0
leg_ik(CAV, False)
HC = Human(CTRL["Caver"]); RC = CTRL["Caver"]

def body_R(y_axis, z_axis):
    """rotation taking body +Y to y_axis and body +Z (head) to z_axis"""
    z = Vector(z_axis).normalized(); y = Vector(y_axis); y = (y - z * y.dot(z)).normalized(); x = y.cross(z)
    return Matrix((x, y, z)).transposed()
def key_root_M(H, rig, f, pos, R3):
    M = Matrix.Translation(pos) @ R3.to_4x4() @ Matrix.Translation(-H.root_head) @ rig.rest("root")
    rig.key_world("root", f, M)
def key_pole(rig, name, f, pole):
    pb = rig.PB[name]; pb.location = rig.rest(name).to_3x3().inverted() @ (Vector(pole) - rig.BN[name].head_local)
    pb.keyframe_insert("location", frame=f, group=name)
FOOT_X = float(os.environ.get('FOOT_X', '35'))
def leg_fk(rig, s, f, hip_flex=0.0, hip_abd=0.0, knee=0.0):
    sx = 1 if s == "L" else -1
    rig.key_rot("upperleg01." + s, f, [("X", hip_flex), ("Y", -sx * hip_abd)])
    rig.key_rot("lowerleg01." + s, f, [("X", knee)])
    rig.key_rot("foot." + s, f, [("X", FOOT_X)])

# ================================================================== CAVER: crawl B1..B7
F_SLIDE = B["B7"] + 15          # starts to tip over the lip
S0, S_LIP = 1.3, ARC[-1] - 0.95  # pelvis arc position at f1 and at the start of the slide
def s_pelvis(f):
    """slow continuous progress with a surge on every arm pull (cycle 84 f)"""
    u = (f - 1) / (F_SLIDE - 1)
    base = S0 + (S_LIP - S0) * u
    return base + 0.035 * math.sin(2 * math.pi * f / 84.0)
CYC = 84
PELV_UP = 0.135                 # pelvis centre above the floor when prone
def prone_frame(f):
    s = s_pelvis(f); p = fl(s); t = tan_at(s + 0.35, 0.9); n = up_of(t)
    return s, p + n * PELV_UP, t, n
def caver_prone_keys(f):
    s, pos, t, n = prone_frame(f)
    R3 = body_R(n, t)
    key_root_M(HC, RC, f, pos, R3)
    ph = (f % CYC) / CYC
    # spine: undulates a little with the pulls; head lifted to look ahead, turned to his right (toward the open side)
    turn = -38.0 if f < B["B3"] + 80 else -30.0
    pitch = -60.0 if f < B["B2"] else (-70.0 if B["B6"] - 40 <= f else (-70.0 if f < B["B3"] + 20 else -50.0))   # B2: chin up so the face clears the helmet
    if B["B6"] - 40 <= f: turn = -48.0
    HC.key_spine(f, flex=-6 + 4 * math.sin(2 * math.pi * ph), twist=5 * math.sin(2 * math.pi * ph), side=3 * math.sin(2 * math.pi * ph),
                 head=(pitch, turn))
    # legs: follow the passage behind him (hip bends with the tube's curve), alternating toe pushes
    d_leg = -tan_at(s - 0.5, 0.7)
    curve = math.degrees(math.asin(max(-1.0, min(1.0, d_leg.dot(n)))))      # + = the passage behind rises: legs lift
    for s_, off in (("L", 0.0), ("R", 0.5)):
        k = 0.5 + 0.5 * math.sin(2 * math.pi * (ph + off))
        leg_fk(RC, s_, f, hip_flex=curve + 2 * k, hip_abd=3 + 4 * k, knee=8 + 26 * k)
# hand plants: each hand alternately plants ahead on the floor and pulls the body forward
SH_AHEAD = 0.40     # plant distance ahead of the shoulder
def shoulder_s(f): return s_pelvis(f) + 0.52
def caver_hand_keys(f0, f1):
    for s_, off in (("L", 0), ("R", CYC // 2)):
        sy = 0.12 if s_ == "L" else -0.12          # body +X (his left) maps to world +Y
        k = (f0 - off) // CYC - 1
        while True:
            fp = off + k * CYC                       # plant frame
            if fp > f1: break
            fr = fp + int(0.68 * CYC)                # release frame
            sp = min(shoulder_s(fp) + SH_AHEAD, ARC[-1] - 0.06)
            t = tan_at(sp); n = up_of(t); c0 = fl(sp) + Vector((0, sy, 0)) + n * 0.3
            hits = [h_ for h_ in (cast(c0, -n, True, 0.6), cast(c0, -n, False, 0.6)) if h_ is not None]
            P = max(hits, key=lambda h_: h_.dot(n)) if hits else fl(sp) + Vector((0, sy, 0))
            P = P + n * 0.021
            for f in (fp, fp + 6, fr):
                if f0 <= f <= f1:
                    place_hand(CAV, s_, f, P, -n, t, skin=0.026)
                    apply_pose(CAV, s_, "flat_palm", f, amount=0.85)
            # the reach: lift and swing forward to the next plant
            fm = fr + (CYC - int(0.68 * CYC)) // 2
            if f0 <= fm <= f1:
                sp2 = shoulder_s(fm) + SH_AHEAD * 0.75
                P2 = fl(sp2) + Vector((0, sy * 1.1, 0)) + up_of(tan_at(sp2)) * 0.09
                place_hand(CAV, s_, fm, P2, -up_of(tan_at(sp2)), tan_at(sp2), skin=0.016)
                apply_pose(CAV, s_, "relaxed", fm)
            # elbow poles: out to the side and up
            for f in (fp, fm):
                if f0 <= f <= f1:
                    sh = fl(shoulder_s(f)); n_ = up_of(tan_at(shoulder_s(f)))
                    key_pole(RC, "Pole_elbow." + s_, f, sh + Vector((0, sy * 0.9, 0)) + n_ * 0.75)
            k += 1
for f in range(1, F_SLIDE + 1, 3):
    caver_prone_keys(f)
caver_hand_keys(1, F_SLIDE - 40)

# ------------------------------------------------------------------ B7 slide head-first into the crack, stuck upside down, facing the open side (-Y)
crack_top = Vector((6.72, 0, floor_at(6.72, -4.4) or -5.0))
print("CRACK top", crack_top)
s_l, pos_l, t_l, n_l = prone_frame(F_SLIDE)
R_prone = body_R(n_l, t_l).to_quaternion()
R_down = body_R(Vector((0, 1, 0)), Vector((0, 0, -1))).to_quaternion()     # head down, back to +Y, face to -Y (camera side)
R_mid = body_R(Vector((-0.2, 0.6, 0.7)), Vector((0.8, 0, -0.6))).to_quaternion()
P_END = Vector((6.73, -0.02, crack_top.z - 0.52))        # pelvis just inside the crack mouth
P_MID = Vector((6.42, 0.0, crack_top.z + 0.18))
F_TIP, F_STUCK = F_SLIDE + 40, F_SLIDE + 95
slide = [(F_SLIDE, pos_l, R_prone), (F_TIP, P_MID, R_mid), (F_STUCK, P_END, R_down)]
for f in range(F_SLIDE, F_STUCK + 1, 2):
    if f <= F_TIP:
        u = ss((f - F_SLIDE) / (F_TIP - F_SLIDE)); p = pos_l.lerp(P_MID, u); q = R_prone.slerp(R_mid, u)
    else:
        u = (f - F_TIP) / (F_STUCK - F_TIP); u2 = 1 - (1 - u) ** 2.2          # accelerates in, wedges hard
        p = P_MID.lerp(P_END, u2) + Vector((0, 0, 0.06 * math.sin(math.pi * u))); q = R_mid.slerp(R_down, ss(u))
    key_root_M(HC, RC, f, p, q.to_matrix())
    w = ramp(f, F_SLIDE, F_STUCK); wh = ramp(f, F_SLIDE - 10, F_SLIDE + 40)    # head comes round to us early
    HC.key_spine(f, flex=lerp(-6, 4, w), head=(lerp(-66, -10, ss(wh)), lerp(-42, 0, ss(wh))))   # chin up and turned to us while he tips in
    for s_ in "LR":
        leg_fk(RC, s_, f, hip_flex=lerp(-14, -25, w), hip_abd=lerp(18, 8, w), knee=lerp(30, 55, w))
# after: stuck. Kicks B7 end, weak kicks in B8, slip down in B9, still from B10
F_SLIP0, F_SLIP1 = B["B9"] + 40, B["B9"] + 70
def stuck_pos(f):
    d = 0.0 if f < F_SLIP0 else 0.12 * ss((f - F_SLIP0) / (F_SLIP1 - F_SLIP0))
    lift = 0.0
    if B["B8"] + 30 <= f < F_SLIP0:   # the rope takes a little weight: he rises 4 cm in pulses
        lift = 0.04 * ss((f - B["B8"] - 30) / 60.0) * (0.7 + 0.3 * math.sin(2 * math.pi * (f - B["B8"]) / 70))
    return P_END + Vector((0, 0, lift - d))
for f in range(F_STUCK + 2, B["END"] + 1, 4):
    key_root_M(HC, RC, f, stuck_pos(f), R_down.to_matrix())
    kick = 1.0 if f < B["B8"] - 50 else (0.35 if f < F_SLIP0 else (0.6 if f < F_SLIP1 + 20 else 0.0))
    for s_, off in (("L", 0.0), ("R", 0.5)):
        k = 0.5 + 0.5 * math.sin(2 * math.pi * ((f - F_STUCK) / 34.0 + off))
        leg_fk(RC, s_, f, hip_flex=-22 - 22 * k * kick, hip_abd=8, knee=45 + 40 * k * kick)
    HC.key_spine(f, flex=4 + 3 * math.sin(f / 30.0) * (1 if f < B["B10"] else 0), side=4 * math.sin(f / 23.0) * (1 if f < B["B10"] else 0),
                 head=(-12, 6 * math.sin(f / 40.0) * (1 if f < B["B10"] else 0)))
# arms during/after the slide: reaching down the crack past the head, palms toward the crack walls (2 cm off)
for f in list(range(F_SLIDE - 34, F_STUCK + 1, 6)) + list(range(F_STUCK + 6, B["END"] + 1, 30)):   # reach starts right after the last crawl plant
    sc.frame_set(f)
    hd = CAV.matrix_world @ CAV.pose.bones["head"].head; sh = {s_: CAV.matrix_world @ CAV.pose.bones["upperarm01." + s_].head for s_ in "LR"}
    down = (hd - (CAV.matrix_world @ CAV.pose.bones["spine03"].head)).normalized()
    for s_ in "LR":
        side = (sh[s_] - hd); side = (side - down * side.dot(down)).normalized()
        wide = 0.13 + 0.17 * (1 - ss(min(1.0, max(0.0, (f - (F_STUCK - 30)) / 30.0))))   # arms spread wide while he tips in, so they frame his face
        P = hd + down * (0.36 - 0.06 * (wide - 0.13) / 0.17) + side * wide   # = round-3 pose once he is wedged
        if f >= F_STUCK - 20:
            P = P + Vector((0, -0.04, 0))
        palm_n = side
        place_hand(CAV, s_, f, P, palm_n, down, skin=0.015)
        apply_pose(CAV, s_, "relaxed", f)
        key_pole(RC, "Pole_elbow." + s_, f, sh[s_] + side * (0.4 + 2 * (wide - 0.13)) + Vector((0, 0.3, 0)) - down * 0.1)

# face acting + blinks
for f, kw in ((1, dict(brow=-0.7, jaw=0.18, squint=0.45, smile=-0.4)), (150, dict(brow=-0.2, jaw=0.15, squint=0.2)), (B["B2"], dict(brow=-0.6, jaw=0.3, squint=0.5)),
              (B["B3"], dict(brow=0.1, jaw=0.1, smile=0.15)), (B["B6"], dict(brow=-0.7, jaw=0.35, squint=0.6)), (B["B6"] + 140, dict(brow=-0.8, jaw=0.45, squint=0.7)),
              (B["B7"], dict(brow=0.9, jaw=0.55)), (F_STUCK, dict(brow=0.8, jaw=0.6, squint=0.2)), (B["B8"] + 60, dict(brow=0.6, jaw=0.35)),
              (B["B10"] - 45, dict(brow=0.3, jaw=0.25)), (B["B10"] + 5, dict(brow=0.0, jaw=0.06, squint=0.0)), (B["END"], dict(brow=0.0, jaw=0.06))):
    key_face(CAV, f, **kw)
# eyelid close direction must be solved in the REST pose (else it is solved in whatever pose the rig is in and the lid slides sideways)
sc.frame_set(1)
_hd = (CAV.matrix_world @ CAV.pose.bones["head"].matrix).to_3x3() @ Vector((0, 1, 0))
for s_ in "LR":
    _NUDGE.pop((CAV.name, "orbicularis03." + s_, (0.0, 0.0, -1.0)), None)
    nudge_q(CAV, "orbicularis03." + s_, -_hd.normalized(), 26)          # "down" in the head's own frame
    _NUDGE[(CAV.name, "orbicularis03." + s_, (0.0, 0.0, -1.0))] = _NUDGE[(CAV.name, "orbicularis03." + s_, tuple(round(x, 2) for x in -_hd.normalized()))]
blinks(CAV, [60, 200, 420, 560, 760, 990, 1200, 1500, 1640])
eyes_closed(CAV, B["B10"] - 45, B["END"] + 90, ramp=55)        # eyes close slowly as he dies

# lamp flicker in the squeeze (B6) and dimming at the end
beam = O["Caver_Beam"].data; lens_m = bpy.data.materials["M_LampLens"]
def key_beam(f, e):
    beam.energy = 45.0 * e; beam.keyframe_insert("energy", frame=f)
for f, e in ((1, 1), (B["B6"] + 60, 1), (B["B6"] + 64, 0.25), (B["B6"] + 68, 1), (B["B6"] + 130, 1), (B["B6"] + 133, 0.15), (B["B6"] + 140, 0.9),
             (B["B6"] + 146, 0.3), (B["B6"] + 152, 1), (B["B10"] - 10, 1), (B["B10"] - 5, 0.4), (B["B10"] + 1, 0.9), (B["B10"] + 9, 0.2),
             (B["B10"] + 15, 0.6), (B["B10"] + 27, 0.0), (B["END"], 0.0)):
    key_beam(f, e)
# his own lens material, so only his lamp dies; the face bounce light goes with it
lens_c = bpy.data.materials["M_LampLens"].copy(); lens_c.name = "M_LampLensCaver"; O["Caver_LampLens"].data.materials[0] = lens_c
[n for n in lens_c.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0].inputs["Base Color"].default_value = (0.12, 0.12, 0.11, 1)   # dead lamp = dark glass
le = [n for n in lens_c.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0].inputs["Emission Strength"]
fl_l = O["Caver_Face"].data
for f, e in ((1, 1.0), (B["B10"] - 10, 1.0), (B["B10"] - 5, 0.4), (B["B10"] + 1, 0.9), (B["B10"] + 9, 0.2), (B["B10"] + 15, 0.6), (B["B10"] + 27, 0.0)):
    le.default_value = 0.8 * e; le.keyframe_insert("default_value", frame=f)
    fl_l.energy = 3.0 * max(e, 0.35); fl_l.keyframe_insert("energy", frame=f)

# breath puffs (B1): from the mouth forward, grow and fade
for k in range(4):
    o = O["FX_Breath%d" % k]
    for f0 in range(8 + k * 21, B["B3"], 84):
        sc.frame_set(f0)
        m = CAV.matrix_world @ CAV.pose.bones["jaw"].tail
        hd = CAV.matrix_world @ CAV.pose.bones["head"].head
        fwd = (m - hd).normalized()
        o.location = m + fwd * 0.03; o.scale = (0.2,) * 3
        o.keyframe_insert("location", frame=f0); o.keyframe_insert("scale", frame=f0)
        o.location = m + fwd * 0.22 + Vector((0, -0.04, 0.02)); o.scale = (1.4,) * 3
        o.keyframe_insert("location", frame=f0 + 40); o.keyframe_insert("scale", frame=f0 + 40)
        o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=f0 + 44); o.keyframe_insert("scale", frame=f0 + 83)
    vis(o, 1, False)

O["Caver_BeamVol"].hide_render = True; O["Caver_BeamVol"].hide_viewport = True   # beam haze removed: it pushed tunnel frames over the 120 s render budget
for nm_ in ("Caver", "Rescuer1", "Rescuer2"):
    O[nm_ + "_Strap"].hide_render = True; O[nm_ + "_Strap"].hide_viewport = True
for s_ in "LR":
    O["Caver_KneePad." + s_].hide_render = True; O["Caver_KneePad." + s_].hide_viewport = True
# ================================================================== RESCUERS (B8-B9): seated hauling on the pocket floor
RB = {}
def floor_pt(x, y, ztop=-4.2):
    h = cast((x, y, ztop), (0, 0, -1)); return h
SEATS = {"Rescuer2": (5.92, 0.06), "Rescuer1": (5.42, 0.5)}
YAWS = {"Rescuer2": 68.0, "Rescuer1": 82.0}
FOOTD = {"Rescuer2": 0.28, "Rescuer1": 0.42}
YAW = 68.0
for rg in (R1, R2):
    H = Human(CTRL[rg.name]); RB[rg.name] = H
for rg in (R1, R2):
    H = RB[rg.name]; rr = CTRL[rg.name]; x0, y0 = SEATS[rg.name]
    fp = floor_pt(x0, y0); print("SEAT", rg.name, fp)
    YAW = YAWS[rg.name]; yaw_m = Matrix.Rotation(R_(YAW), 3, 'Z')
    fwd = yaw_m @ Vector((0, -1, 0)); left = yaw_m @ Vector((1, 0, 0))
    ph0 = 0.0 if rg is R2 else 0.35
    for f in range(B["B8"] - 30, B["B11"] - 38, 3):
        if f < B["B9"] + 18:
            cyc = 0.5 - 0.5 * math.cos(2 * math.pi * ((f - B["B8"]) / 70.0 + ph0))      # 0 = forward, 1 = leaning back pulling
            lean = -8 - 22 * cyc
            fall = 0.0
        else:
            u = ramp(f, B["B9"] + 18, B["B9"] + 40)
            lean = lerp(-30, -48 if rg is R1 else -34, u) + (10 if rg is R1 else 18) * ramp(f, B["B9"] + 70, B["B9"] + 130); fall = u
        pos = fp + Vector((0, 0, 0.115)) - fwd * 0.05 * fall
        Rm = Matrix.Rotation(R_(YAW), 3, 'Z') @ Matrix.Rotation(R_(lean), 3, 'X')
        key_root_M(H, rr, f, pos, Rm)
        H.key_spine(f, flex=8 + 6 * (1 - abs(lean + 19) / 30.0), head=(lerp(10, -15, ramp(f, B["B9"] + 18, B["B9"] + 40)), 6))
        # braced feet: IK feet planted ahead on the floor
        for s_ in "LR":
            sx = 1 if s_ == "L" else -1
            fpt = floor_pt(fp.x + fwd.x * FOOTD[rg.name] + left.x * sx * 0.16, fp.y + fwd.y * FOOTD[rg.name] + left.y * sx * 0.16)
            fz = fpt.z if fpt else fp.z
            a_ = H.ankle[s_]
            tgt = Vector((fp.x + fwd.x * FOOTD[rg.name] + left.x * sx * 0.16, fp.y + fwd.y * FOOTD[rg.name] + left.y * sx * 0.16, fz + a_.z))
            M = Matrix.Translation(tgt) @ Matrix.Rotation(R_(YAW), 4, 'Z') @ Matrix.Rotation(R_(-15), 4, 'X') @ Matrix.Translation(-a_) @ rr.rest("IK_foot." + s_)
            rr.key_world("IK_foot." + s_, f, M)
            key_pole(rr, "Pole_knee." + s_, f, tgt + Vector((0, 0, 0.7)) + left * sx * 0.25 - fwd * 0.1)
# visibility: rescuers only around B8-B9
for rg in (R1, R2):
    objs = [rg] + list(rg.children)
    for o in objs:
        vis(o, 1, False); vis(o, B["B8"] - 30, True); vis(o, B["B11"] - 40, False)

# the chute only shows for the pour
for o in [O["CHUTE"], O["MIXER"]] + [x for x in O if x.name.startswith("CHUTE_Side")]:
    vis(o, 1, False); vis(o, B["B10"] + 20, True); vis(o, B["B11"] + 20, False)
# the equipment case sits on the pocket floor at the left, logo toward the open side
CASE = O["CASE"]; CASE.location = (5.0, 0.15, (floor_at(5.0, -4.3, 0.15) or -5.0) + 0.165); CASE.rotation_euler = (0, R_(12), 0)
O["ROPE_Coil"].location = (5.24, 0.45, (floor_at(5.24, -4.3, 0.45) or -5.0) + 0.033)
# ------------------------------------------------------------------ the rope line: ankle loop -> over the pulley -> through both rescuers' fists -> tail -> coil
PUL = O["PULLEY"]; ROPE = O["ROPE"]; HANG = O["ANCHOR_Hanger"]
WC = PUL.location.copy()
F_FAIL = B["B9"] + 18
def hand_rope_pts(rg, f):
    """where the rope passes through the fist: centre of the curled fingers (evaluated)"""
    out = []
    for s_ in "RL":
        M = rg.matrix_world; pb = rg.pose.bones
        palm = M @ pb["wrist." + s_].head.lerp(pb["finger3-1." + s_].head, 0.75)
        tips = M @ ((pb["finger3-2." + s_].tail + pb["finger4-2." + s_].tail) / 2)
        out.append(palm.lerp(tips, 0.5))
    return out
# first pass: key the rescuers' IK hands on a rope line from the pulley toward them, then wrap the fingers
for rg in (R2, R1):
    H = RB[rg.name]; rr = CTRL[rg.name]; x0, y0 = SEATS[rg.name]
    for f in range(B["B8"] - 30, B["B11"] - 38, 3):
        sc.frame_set(f)
        chest = rg.matrix_world @ rg.pose.bones["spine02"].head
        sh = {s_: rg.matrix_world @ rg.pose.bones["upperarm01." + s_].head for s_ in "LR"}
        top = WC + Vector((-0.045, 0, 0)) if f < F_FAIL else Vector((6.3, 0.12, -4.95))
        d = (top - chest); d = d.normalized()
        # hands 34 cm and 56 cm out from the chest along the rope (R2 front), slack sag after the failure
        for s_, dist in (("R", 0.50), ("L", 0.30)):
            P = chest + d * dist + Vector((0, 0, -0.06))
            perp = d.cross(Vector((0, 0, 1))).normalized()
            if perp.length < 0.5: perp = Vector((0, 1, 0))
            place_hand(rg, s_, f, P + Vector((0, 0, 0.022)), Vector((0, 0, -1)), perp if perp.y < 0 else -perp, skin=0.0)
            key_pole(rr, "Pole_elbow." + s_, f, sh[s_] + Vector((0, 0, -0.5)) + (rg.matrix_world.to_3x3() @ Vector((0.4 if s_ == "L" else -0.4, 0.2, 0))))
for rg in (R1, R2):
    for s_ in "LR":
        apply_pose(rg, s_, "wrap_grip", B["B8"] - 30)
        apply_pose(rg, s_, "wrap_grip", F_FAIL)
        apply_pose(rg, s_, "relaxed", F_FAIL + 14)
        apply_pose(rg, s_, "relaxed", B["B10"] + 60)
# the anchor fails: hanger and pulley drop to the floor
fz = floor_at(6.22, -4.3) or -5.1
for o, z_end in ((PUL, fz + 0.06), (HANG, fz + 0.03)):
    o.keyframe_insert("location", frame=F_FAIL); o.keyframe_insert("rotation_euler", frame=F_FAIL)
    p0 = o.location.copy()
    for k in range(1, 9):
        u = k / 8.0; o.location = Vector((lerp(p0.x, 6.22, u), p0.y, lerp(p0.z, z_end, u * u)))
        o.keyframe_insert("location", frame=F_FAIL + int(18 * math.sqrt(u)))
    o.rotation_euler = (0, R_(70), 0); o.keyframe_insert("rotation_euler", frame=F_FAIL + 18)
# rope keys every 2 frames over B8-B10
spl = ROPE.data.splines[0]; NRP = len(spl.bezier_points)
def rope_points(f):
    sc.frame_set(f)
    ank = CAV.matrix_world @ CAV.pose.bones["foot.L"].head
    pc = PUL.matrix_world.translation
    h2 = hand_rope_pts(R2, f); h1 = hand_rope_pts(R1, f)
    if f < F_FAIL:
        w = [pc + Vector((0.045, 0, -0.005)), pc + Vector((0, 0, 0.047)), pc + Vector((-0.045, 0, -0.005))]
    else:
        u = ramp(f, F_FAIL, F_FAIL + 20)
        mid = ank.lerp(h2[0], 0.5) + Vector((0, 0, -0.15))
        w = [p.lerp(q, u) for p, q in zip([pc + Vector((0.045, 0, -0.005)), pc + Vector((0, 0, 0.047)), pc + Vector((-0.045, 0, -0.005))],
                                          [ank.lerp(mid, 0.33), mid, mid.lerp(h2[0], 0.5)])]
    coil = O["ROPE_Coil"].location
    tail = h1[1] + (h1[1] - h1[0]).normalized() * 0.35; tail.z = (floor_at(tail.x, -4.4) or tail.z) + 0.008
    return [ank + Vector((0, 0.0, -0.02))] + w + [h2[0], h2[1], h1[0], h1[1], tail, coil + Vector((0.12, 0, 0.03))]
for bp in spl.bezier_points: bp.handle_left_type = bp.handle_right_type = 'VECTOR'
for f in range(B["B8"] - 30, B["B11"] - 38, 2):
    pts = rope_points(f)
    for i in range(NRP):
        bp = spl.bezier_points[i]; bp.co = pts[min(i, len(pts) - 1)]
        bp.keyframe_insert("co", frame=f)
for o in (ROPE, O["ROPE_Coil"], PUL, HANG) + tuple(PUL.children):
    vis(o, 1, False); vis(o, B["B8"] - 30, True); vis(o, B["B11"] - 40, False)
vis(O["ROPE_AnkleLoop"], 1, False)
for o in [O["CASE"]] + list(O["CASE"].children):
    vis(o, 1, False); vis(o, B["B8"] - 30, True); vis(o, B["B10"] + 12, False)     # no logo in the death beat

# ================================================================== map, front half, concrete
F_OPEN = B["B3"] + 14
FR = O["ROCK_Front"]
for f, y in ((1, 0.0), (F_OPEN - 2, 0.0), (F_OPEN + 8, -0.35), (F_OPEN + 26, -4.5)):
    FR.location = (0, y, 0); FR.keyframe_insert("location", frame=f)
set_interp(FR, 'BEZIER')
vis(FR, 1, True); vis(FR, F_OPEN + 40, False)
BEL = O["MAP_Belief"].data; REAL = O["MAP_Real"].data
def key_bev(cd, f, v):
    cd.bevel_factor_end = v; cd.keyframe_insert("bevel_factor_end", frame=f)
key_bev(BEL, 1, 0.0); key_bev(BEL, B["B3"] + 100, 0.0); key_bev(BEL, B["B3"] + 285, 1.0)
key_bev(REAL, 1, 0.0); key_bev(REAL, B["B4"] + 5, 0.0); key_bev(REAL, B["B4"] + 90, 0.62); key_bev(REAL, B["B5"] + 140, 0.78)
for o in (O["MAP_Belief"], O["MAP_Real"]):
    vis(o, 1, False); vis(o, F_OPEN + 20, True); vis(o, B["B5"] + 70, False); vis(o, B["B11"] + 50, True)
vis(O["MAP_Belief"], F_OPEN + 20, False); vis(O["MAP_Belief"], B["B3"] + 104, True)
gl_em = [n for n in bpy.data.materials["M_ChamberGlow"].node_tree.nodes if n.type == 'EMISSION'][0].inputs["Strength"]
vis(O["MAP_ChamberGlow"], 1, False); vis(O["MAP_ChamberGlow"], B["B3"] + 272, True); vis(O["MAP_ChamberGlow"], B["B5"] + 70, False); vis(O["MAP_ChamberGlow"], B["B11"] + 50, True)
for f, v in ((1, 0.6), (B["B3"] + 272, 0.6), (B["B3"] + 310, 4.0), (B["B4"], 4.0), (B["B4"] + 60, 1.5), (B["B5"] + 120, 1.5)):
    gl_em.default_value = v; gl_em.keyframe_insert("default_value", frame=f)
bel_em = [n for n in bpy.data.materials["M_MAP_Belief"].node_tree.nodes if n.type == 'EMISSION'][0].inputs["Strength"]
for f, v in ((1, 9), (B["B4"] + 20, 9), (B["B4"] + 70, 2.0), (B["B11"], 1.5)):
    bel_em.default_value = v; bel_em.keyframe_insert("default_value", frame=f)
FORK = O["MAP_ForkRing"]
vis(FORK, 1, False); vis(FORK, B["B4"] - 10, True); vis(FORK, B["B5"] + 70, False)
for k, f in enumerate(range(B["B4"] - 10, B["B5"] + 70, 30)):
    FORK.scale = (1.0 + (0.35 if k % 2 else 0.0),) * 3; FORK.keyframe_insert("scale", frame=f)
# concrete (B10): plug fills from the bottom; stream on while filling
PLUG = O["CONCRETE_Plug"]; PLUG_H = max(v.co.z for v in O["CONCRETE_Plug"].data.vertices); STR = O["CONCRETE_Stream"]; CH_ = O["CHUTE"]
F_C0, F_C1 = B["B10"] + 50, B["B11"] - 10
for f, v in ((1, 0.001), (F_C0, 0.001), (F_C1, 1.0)):
    PLUG.scale = (1, 1, v); PLUG.keyframe_insert("scale", frame=f)
for f in range(F_C0, F_C1 + 1, 4):
    top_z = PLUG.location.z + PLUG_H * ((f - F_C0) / (F_C1 - F_C0))
    ce = Vector(sc["CHUTE_END"]); STR.location = ce + Vector((0.02, 0, -0.03)); STR.scale = (1, 1, max(0.01, ce.z - 0.03 - top_z)); STR.keyframe_insert("location", frame=f); STR.keyframe_insert("scale", frame=f)
vis(STR, 1, False); vis(STR, F_C0 - 5, True); vis(STR, F_C1 + 6, False)
STR.scale = (1, 1, 0.01); STR.keyframe_insert("scale", frame=F_C1 + 6)

# while the front rock slides away, the camera sees night-black instead of sky through the gap
wnt = sc.world.node_tree; bgn = wnt.nodes["Background"]; src = bgn.inputs["Color"].links[0].from_socket
vm = wnt.nodes.new("ShaderNodeMix"); vm.data_type = 'RGBA'; vm.inputs["B"].default_value = (0.0, 0.0, 0.0, 1)
wnt.links.new(src, vm.inputs["A"]); wnt.links.new(vm.outputs["Result"], bgn.inputs["Color"])
for f, v in ((1, 0.0), (F_OPEN - 4, 0.0), (F_OPEN - 3, 1.0), (F_OPEN + 45, 1.0), (F_OPEN + 46, 0.0)):
    vm.inputs["Factor"].default_value = v; vm.inputs["Factor"].keyframe_insert("default_value", frame=f)
set_interp(sc.world.node_tree, 'CONSTANT')
# ================================================================== lights per range
KEY = O["L_MapKey"].data; RIM = O["L_MapRim"].data; SUN = O["L_Surface"].data
for f, k, r_, s_ in ((1, 0, 0, 0), (F_OPEN - 1, 0, 0, 0), (F_OPEN + 30, 1400, 250, 0), (B["B6"], 1100, 200, 0), (B["B10"], 1300, 250, 9.0), (B["END"], 1300, 250, 9.0)):
    KEY.energy = k; RIM.energy = r_; SUN.energy = s_
    for L_ in (KEY, RIM, SUN): L_.keyframe_insert("energy", frame=f)
# a soft fill riding with the camera (keeps faces readable in the tunnel; <= 10 W)
CAM = bpy.data.objects.new("CAM_Film", bpy.data.cameras.new("CAM_Film")); sc.collection.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'AUTO'; CAM.data.clip_start = 0.02; CAM.data.clip_end = 200
fill = bpy.data.objects.new("L_CamFill", bpy.data.lights.new("L_CamFill", 'POINT')); sc.collection.objects.link(fill)
fill.data.energy = 3.0; fill.data.color = (1.0, 0.85, 0.72); fill.data.shadow_soft_size = 0.3; fill.parent = CAM; fill.location = (0.15, 0.25, 0.05)
for f, e in ((1, 6.0), (170, 6.0), (230, 10.0), (B["B2"], 10.0), (B["B2"] + 40, 6.0), (F_OPEN, 6.0), (F_OPEN + 60, 0.0), (B["B6"] - 30, 0.0), (B["B6"], 4.0), (B["B10"], 4.0), (B["B10"] + 80, 0.0)):
    fill.data.energy = e; fill.data.keyframe_insert("energy", frame=f)

# ================================================================== CAMERA: one continuous move
def bone_w(rg, bn, f, off=(0, 0, 0)):
    sc.frame_set(f); return rg.matrix_world @ rg.pose.bones[bn].head + Vector(off)
def head_w(f, off=(0, 0, 0)): return bone_w(CAV, "head", f, off)
CK = []      # (frame, cam location, target, lens)
def K(f, loc, tgt, lens): CK.append((f, Vector(loc), Vector(tgt), lens))
def tk(f):
    h = head_w(f); t = tan_at(s_pelvis(min(f, F_SLIDE)) + 0.8); n = up_of(t); return h, t, n
# B1-B2 inside the tunnel: always ahead of his face and above his hands (no foreground arms), slow orbit side to side
h, t, n = tk(1);   K(1, h + t * 0.62 + n * 0.07 + Vector((0, -0.14, 0)), h + n * 0.02, 22)
h, t, n = tk(110); K(110, h + t * 0.66 + n * 0.11 + Vector((0, -0.04, 0)), h, 22)
h, t, n = tk(220); K(220, h + t * 0.64 + n * 0.12 + Vector((0, 0.08, 0)), h, 22)
h, t, n = tk(B["B2"] + 20);  K(B["B2"] + 20, h + t * 0.56 + n * 0.18 + Vector((0, -0.10, 0)), h + n * 0.03, 30)       # "extremely tight": push in
h, t, n = tk(B["B2"] + 105); K(B["B2"] + 105, h + t * 0.50 + n * 0.14 + Vector((0, -0.14, 0)), h + n * 0.03, 30)
h, t, n = tk(F_OPEN); K(F_OPEN, h + t * 0.46 + n * 0.16 + Vector((0, -0.04, 0)), h, 22)     # tight on his face while the front rock slides away
K(F_OPEN + 60, Vector((h.x, -2.2, h.z + 0.1)), Vector((h.x, 0.3, h.z - 0.05)), 24)
K(B["B3"] + 220, Vector((3.2, -12.4, -2.3)), Vector((3.1, 0.3, -2.6)), 36)                      # the map: whole cave, centred
K(B["B4"] - 10, Vector((3.0, -10.6, -2.7)), Vector((3.0, 0.3, -2.8)), 36)                     # slow push while the white route draws
K(B["B4"] + 130, Vector((3.8, -5.8, -3.3)), Vector((3.9, 0.3, -3.6)), 32)                       # push toward the fork and him
h = head_w(B["B5"] + 120)
K(B["B5"] + 120, Vector((h.x - 0.2, -2.0, h.z + 0.15)), Vector((h.x, 0.3, h.z)), 30)            # lands on him in the wrong branch
h, t, n = tk(B["B6"] + 20)
K(B["B6"] + 20, h + t * 0.45 + n * 0.26 + Vector((0, -0.52, 0)), h + Vector((0, 0.05, 0.02)), 24)   # the squeeze: low front, face between the arms
h, t, n = tk(B["B7"] - 10)
K(B["B7"] - 10, h + t * 0.66 + n * 0.30 + Vector((0, -0.38, 0)), h + Vector((0, 0.05, 0)), 24)
hs = head_w(F_STUCK)
hh = head_w(F_SLIDE + 15); K(F_SLIDE + 15, hh + t_l * 0.62 + Vector((0, -0.45, 0.0)), hh, 24)        # low and to the side: his face stays visible over the lip
hh = head_w(F_TIP); K(F_TIP, hh + Vector((-0.3, -1.3, -0.3)), hh, 24)
K(F_STUCK + 10, Vector((hs.x - 0.05, -0.72, hs.z + 0.02)), Vector((hs.x, 0.3, hs.z + 0.06)), 30)  # his upside-down face
K(B["B8"] - 5, Vector((6.1, -1.7, -5.45)), Vector((6.7, 0.3, -5.55)), 24)                         # side crane: whole body in the crack + the pocket above
K(B["B8"] + 25, Vector((5.05, -1.55, -4.74)), Vector((5.3, 0.3, -4.88)), 26)                       # logo case large; slow orbit while they haul                       # logo case large, rescuers hauling beside it
K(B["B8"] + 80, Vector((5.32, -1.48, -4.58)), Vector((5.38, 0.3, -4.86)), 26)
K(B["B8"] + 150, Vector((5.38, -1.62, -4.64)), Vector((5.4, 0.3, -4.84)), 26)
K(B["B8"] + 172, Vector((5.85, -2.7, -4.6)), Vector((5.9, 0.3, -4.75)), 24)                        # the pocket: rescuers, rope, pulley, him
K(B["B9"] - 20, Vector((6.0, -2.6, -4.6)), Vector((6.05, 0.3, -4.75)), 24)
K(B["B9"] + 60, Vector((6.1, -2.7, -4.8)), Vector((6.2, 0.3, -4.95)), 24)                          # bolt gone, rescuers fallen, his boots slip
hs2 = head_w(B["B10"] + 20)
K(B["B10"] + 5, Vector((hs2.x - 0.08, -0.74, hs2.z + 0.02)), Vector((hs2.x, 0.3, hs2.z + 0.06)), 30)
K(B["B10"] + 38, Vector((hs2.x - 0.05, -0.66, hs2.z + 0.03)), Vector((hs2.x, 0.3, hs2.z + 0.06)), 30)      # hold on his face while the lamp dies      # his face, lamp still on
K(B["B10"] + 70, Vector((6.35, -2.8, -5.7)), Vector((6.5, 0.3, -5.8)), 26)                         # ease out of the face close-up (no pop)
K(B["B10"] + 110, Vector((4.4, -10.5, -3.4)), Vector((4.4, 0.3, -3.7)), 26)                        # pull back: the whole cave, the pour at the top, him far below
K(B["B11"] - 45, Vector((0.55, -3.5, 0.7)), Vector((0.5, 0.6, 0.15)), 24)                          # chute edge, the pour, the memorial stone                         # mixer, chute, pour into the shaft, memorial stone
K(B["B11"] + 15, Vector((1.25, -1.3, 0.55)), Vector((1.4, 0.65, 0.32)), 24)                        # the plaque
K(B["B11"] + 50, Vector((1.1, -6.5, 0.35)), Vector((0.9, 0.3, -0.25)), 28)                       # back out with the sealed shaft + plaque in frame                          # back out first, then down
K(B["END"], Vector((3.2, -15.5, -2.9)), Vector((3.2, 0.3, -3.1)), 30)                               # the whole sealed cave, him still inside
CK.sort(key=lambda k: k[0])
fx = pchip([(k[0], k[1].x) for k in CK]); fy = pchip([(k[0], k[1].y) for k in CK]); fz = pchip([(k[0], k[1].z) for k in CK])
tx = pchip([(k[0], k[2].x) for k in CK]); ty = pchip([(k[0], k[2].y) for k in CK]); tz = pchip([(k[0], k[2].z) for k in CK])
fl_ = pchip([(k[0], k[3]) for k in CK])
CAM.rotation_mode = 'QUATERNION'; prevq = None
RIM_O = O["L_Rim"]
for f, e in ((1, 0.0),):      # the follow rim light lit the tunnel roofs into pale arcs: off (the map rim light stays)
    RIM_O.data.energy = e; RIM_O.data.keyframe_insert("energy", frame=f)
for f in range(1, B["END"] + 1):
    loc = Vector((fx(f), fy(f), fz(f))); tgt = Vector((tx(f), ty(f), tz(f)))
    q = (tgt - loc).to_track_quat('-Z', 'Y')
    if prevq is not None and prevq.dot(q) < 0: q = -q
    prevq = q
    CAM.location = loc; CAM.rotation_quaternion = q; CAM.data.lens = fl_(f)
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); CAM.data.keyframe_insert("lens", frame=f)
    dist = (tgt - loc).length
    CAM.data.dof.focus_distance = dist; CAM.data.dof.aperture_fstop = 4.0 if dist < 0.9 else (5.6 if dist < 2.0 else 11.0)
    CAM.data.dof.keyframe_insert("focus_distance", frame=f); CAM.data.dof.keyframe_insert("aperture_fstop", frame=f)
    if f % 2 == 1:   # rim light: behind/above the subject, opposite the camera (inside the open void)
        back = (tgt - loc); back.z = 0; back = back.normalized() if back.length > 1e-3 else Vector((0, 1, 0))
        RIM_O.location = tgt + back * 0.35 + Vector((0, 0, 0.45)); RIM_O.rotation_euler = (loc - RIM_O.location).to_track_quat('-Z', 'Y').to_euler()
        RIM_O.keyframe_insert("location", frame=f); RIM_O.keyframe_insert("rotation_euler", frame=f)
CAM.data.dof.use_dof = True
for o in (CAV, R1, R2): quat_continuity(o)
json.dump(B, open(os.path.join(os.path.dirname(OUT), "beats_used.json"), "w"))
for L_ in [o for o in O if o.type == 'LIGHT']:
    L_.visible_camera = False                     # area/spot lights never show up as shapes in frame
O["ROCK_Front"].cycles.use_motion_blur = False  # the sliding cutaway reads as a clean slide, not a ghost
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_DONE", OUT)
