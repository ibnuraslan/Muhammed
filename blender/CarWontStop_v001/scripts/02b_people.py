# CarWontStop v001 stage B part 2 (exec'd by 02_animate.py): the four passengers.
# Mark drives (front left), his wife beside him (front right), the daughter in the rear centre, the brother-in-law rear right
# (the rear-left seat stays empty: the camera leaves the car through that window in B5). Every rig faces +Y (yaw 180).
MARK, WIFE, DAUG, BRO = O["Mark"], O["Wife"], O["Daughter"], O["Bro"]
RIGS = [MARK, WIFE, DAUG, BRO]
CTRL = {}; HUM = {}
for r in RIGS:
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
    HUM[r.name] = Human(CTRL[r.name])
exec(open(HERE + "/lib_story.py").read())
YAW = 180.0
FLOOR = sc["FLOOR_FR"][2]
CL = {r.name: O[r.name + ".clothes"] for r in RIGS}
def br_(f, per=180.0, ph=0.0): return math.sin(2 * math.pi * f / per + ph)

# ---------------------------------------------------------------- seats (snap the trousers onto the cushion)
SEAT = {"Mark": Vector((-0.37, 0.20, 0.62)), "Wife": Vector((0.37, 0.20, 0.62)),
        "Daughter": Vector((-0.04, -0.60, 0.62)), "Bro": Vector((0.42, -0.60, 0.62))}
CUSH = {"Mark": 0.525, "Wife": 0.525, "Daughter": 0.525, "Bro": 0.525}
REC = {"Mark": -10.0, "Wife": -12.0, "Daughter": -10.0, "Bro": -10.0}      # pelvis recline (deg)
# feet on the floor (the driver's right foot on the brake pedal, keyed below)
FEET = {"Mark": {"L": Vector((-0.50, 0.74, 0)), "R": Vector((-0.30, 0.74, 0))},
        "Wife": {"L": Vector((0.27, 0.74, 0)), "R": Vector((0.47, 0.74, 0))},
        "Daughter": {"L": Vector((-0.14, -0.16, 0)), "R": Vector((0.06, -0.16, 0))},
        "Bro": {"L": Vector((0.32, -0.16, 0)), "R": Vector((0.52, -0.16, 0))}}
for n, d in FEET.items():
    for s, v in d.items(): v.z = FLOOR + CTRL[n].BN["foot." + s].head_local.z - 0.005

def key_foot_m(ctrl, s, f, ankle, pitch=0.0, yaw=YAW):
    a = ctrl.BN["foot." + s].head_local
    M = Matrix.Translation(ankle) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Translation(-a) @ ctrl.rest("IK_foot." + s)
    ctrl.key_world("IK_foot." + s, f, M)
    key_pole(ctrl, s, f, Vector(ankle) + yaw_dir(yaw) * 0.8 + Vector((0, 0, 0.55)), kind="knee")

def seated(n, f, flex=0.0, twist=0.0, side=0.0, dz=0.0, dy=0.0):
    H, C = HUM[n], CTRL[n]
    p = SEAT[n] + Vector((0, dy, dz))
    H.key_root(f, p, yaw=YAW, flex=REC[n] + flex * 0.3, side=side * 0.3)
    key_spine(C, f, flex=flex * 0.7, twist=twist, side=side * 0.7)

fs(1)
for r in RIGS:
    n = r.name
    seated(n, 1); [key_foot_m(CTRL[n], s_, 1, FEET[n][s_]) for s_ in "LR"]
for r in RIGS:
    n = r.name; z = seat_snap(HUM[n], CTRL[n], 1, SEAT[n], YAW, CL[n], CUSH[n], (SEAT[n].x, SEAT[n].y - 0.04), r=0.10, flex=REC[n])
    SEAT[n].z = z

def body_track(n, f0, f1, flexf, twistf=lambda f: 0.0, sidef=lambda f: 0.0, step=8, feet=True, ph=0.0):
    for f in list(range(f0, f1, step)) + [f1]:
        b = 1.0 * br_(f, 170, ph); jig = 0.6 * math.sin(f * 1.7 + ph) * 0.5      # breathing + the road buzz
        seated(n, f, flex=flexf(f) + b + jig, twist=twistf(f), side=sidef(f))
        if feet:
            for s in "LR":
                if n == "Mark" and s == "R": continue
                key_foot_m(CTRL[n], s, f, FEET[n][s], pitch=0.0)

# ---------------------------------------------------------------- Mark: the brake pedal (pumping), hands locked on the wheel
BRK = O["Brake_Pivot"]; PAD = O["Brake_Pad"]
def pedal_angle_fn():
    k = [(1, 12.0)]
    a3, e3 = B["B3"]
    k += [(a3 - 30, 12.0), (a3, 14.0), (a3 + 18, 6.0), (a3 + 30, 27.0), (a3 + 58, 27.0), (a3 + 74, 8.0), (a3 + 86, 28.0),
          (a3 + 118, 28.0), (a3 + 132, 10.0), (a3 + 144, 28.5), (e3, 28.5)]
    a5, e5 = B["B5"]
    k += [(a5, 28.0), (a5 + 20, 9.0), (a5 + 32, 28.5), (a5 + 60, 28.5), (a5 + 74, 10.0), (a5 + 86, 28.5), (e5, 28.5)]
    k += [(B["B9"][0], 28.5), (FRAME_END, 28.5)]
    return pchip(k)
PEDAL = pedal_angle_fn()
BRK.rotation_mode = 'XYZ'
for f in list(range(1, FRAME_END + 1, 2)) + [FRAME_END]:
    BRK.rotation_euler = (math.radians(PEDAL(f)), 0, 0); BRK.keyframe_insert("rotation_euler", index=0, frame=f)
def pad_frame(f):
    fs(f); M = PAD.matrix_world; me = PAD.data
    pts = [M @ v.co for v in me.vertices]; c = sum(pts, Vector()) / len(pts)
    nrm = (M.to_3x3() @ Matrix.Rotation(math.radians(-62), 3, 'X') @ Vector((0, -1, 0))).normalized()
    return c, nrm
def mark_right_foot(f, extra=0.0):
    c, nrm = pad_frame(f)
    # sole on the pad: the ankle sits behind and above the ball of the foot; pitch follows the pad
    ang = math.degrees(math.atan2(nrm.z, -nrm.y))            # pad face tilt from vertical
    ankle = c + nrm * (0.045 - extra) + Vector((0.0, -0.10, 0.075))
    key_foot_m(CTRL["Mark"], "R", f, ankle, pitch=-(ang - 10.0))
SHOE = [c for c in MARK.children if c.type == 'MESH' and "shoes" in c.name.lower()][0]
FOOT_FIX = {}
def snap_foot(f):
    c, nrm = pad_frame(f)
    off = FOOT_FIX.get("off", 0.0)
    for it in range(2):
        mark_right_foot(f, extra=off); fs(f)
        pts = eval_points(SHOE)
        near = [p for _, p, _ in pts if (p - c).length < 0.10]
        if not near: break
        d = min((p - c).dot(nrm) for p in near)
        off += d - 0.004
    FOOT_FIX["off"] = off
    return off
for f in list(range(1, FRAME_END + 1, 6)) + [FRAME_END]:
    snap_foot(f)
log("brake foot offset", round(FOOT_FIX.get("off", 0), 4))

SW = O["SteeringWheel"]
WC = Vector(sc["WHEEL_C"])
# the wheel plane from its mesh (PCA-free: the two widest axes of the bound box in world)
def wheel_axes():
    vs = [SW.matrix_world @ v.co for v in SW.data.vertices]
    c = sum(vs, Vector()) / len(vs)
    ex = Vector((1, 0, 0))
    # the in-plane 'up': the direction from the centre to the highest rim points
    top = sorted(vs, key=lambda v: v.z)[-12:]; u = (sum(top, Vector()) / len(top) - c); u = (u - ex * u.dot(ex)).normalized()
    n = ex.cross(u).normalized()
    if n.y > 0: n = -n
    R = max(abs((v - c).dot(ex)) for v in vs)
    return c, ex, u, n, R
WCc, WEX, WUP, WN, WR = wheel_axes()
log("wheel", tuple(round(x, 3) for x in WCc), "up", tuple(round(x, 3) for x in WUP), "n", tuple(round(x, 3) for x in WN), "R", round(WR, 3))
RIM = WR - 0.016
def rim_pt(phi):
    a = math.radians(phi); return WCc + (WEX * math.cos(a) + WUP * math.sin(a)) * RIM
def wheel_grip(f, s, phi):
    a = math.radians(phi); rad = (WEX * math.cos(a) + WUP * math.sin(a)).normalized()
    tng = (-WEX * math.sin(a) + WUP * math.cos(a)).normalized()
    appr = (-WN * 0.55 - rad * 0.85).normalized()          # palm comes from the outside-back of the rim
    fd = tng.cross(appr).normalized()
    sh = Wh(MARK, "upperarm01." + s)
    if fd.dot(rim_pt(phi) - sh) < 0: fd = -fd
    grip_object(MARK, s, f, SW, rim_pt(phi) - appr * 0.005, appr, finger_dir=fd)
    key_pole(CTRL["Mark"], s, f, sh + Vector((-0.30 if s == "L" else 0.30, 0.05, -0.30)))

# ---------------------------------------------------------------- the phone (Bro, left hand at his left ear)
PH = O["Phone"]
PH.rotation_mode = 'QUATERNION'
def calib_phone(rig, s):
    ctrl = CTRL[rig.name]; fs(CAL)
    HUM[rig.name].key_root(CAL, Vector((0, 0, HUM[rig.name].root_head.z)), yaw=0)
    sh = Wh(rig, "upperarm01." + s); sg = 1 if s == "L" else -1
    HUM[rig.name].key_hand(s, CAL, sh + Vector((0.15 * sg, -0.35, -0.25)), Vector((0, -1, -0.3)), Vector((0, 0, -1)))
    apply_pose(rig, s, "hold_flat_object", CAL); fs(CAL)
    wr, d, n, a = hand_frame_world(rig, s)
    pc = wr.lerp(Wh(rig, "finger3-1." + s), 0.75) + n * 0.017
    Y = d.normalized(); Z = n.normalized(); Z = (Z - Y * Z.dot(Y)).normalized(); X = Y.cross(Z)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = pc
    return W(rig, "wrist." + s).inverted() @ M
R_PHONE = calib_phone(BRO, "L")
def phone_at_ear(f, away=0.0):
    fs(f)
    hm = W(BRO, "head"); ear = Wh(BRO, "head").lerp(Wh(BRO, "eye.L"), 0.25)
    fwd = ((Wh(BRO, "eye.L") + Wh(BRO, "eye.R")) / 2 - Wh(BRO, "head")); fwd.z = 0; fwd.normalize()
    left = Vector((-fwd.y, fwd.x, 0))
    ear = Wh(BRO, "head") + left * 0.085 + Vector((0, 0, 0.055)) - fwd * 0.005
    c = ear + left * (0.022 + away) + fwd * 0.03 + Vector((0, 0, -0.035))
    Y = (Vector((0, 0, 1)) * 0.85 - fwd * 0.55).normalized()        # top of the phone up and back, the bottom toward the mouth
    Z = -left; Z = (Z - Y * Z.dot(Y)).normalized(); X = Y.cross(Z)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = c
    return M

# ================================================================== the acting, beat by beat
A1, E1 = B["B1"]; A2, E2 = B["B2"]; A3, E3 = B["B3"]; A4, E4 = B["B4"]; A5, E5 = B["B5"]
A6, E6 = B["B6"]; A7, E7 = B["B7"]; A8, E8 = B["B8"]; A9, E9 = B["B9"]
END = FRAME_END
# --- Mark: braced, arms on the wheel; leans in harder when the pedal goes to the floor; braces back for 'hold on'
body_track("Mark", 1, END, pchip([(1, 4.0), (A3, 4.0), (A3 + 30, 9.0), (E3, 7.0), (A5, 9.0), (E5, 6.0), (A9 + 40, -2.0), (END, -3.0)]),
           twistf=lambda f: 0.0, step=8, ph=0.3)
GRIP_FR = sorted(set(list(range(1, END, 40)) + [END]))
for f in GRIP_FR:
    wheel_grip(f, "L", 152.0); wheel_grip(f, "R", 28.0)
# head: eyes on the road, a glance at the speedometer, at his feet when the pedal sinks, then the road
for f, yw, pt in ((1, 0, 2), (A2 + 60, 0, 2), (A2 + 140, 6, 10), (A2 + 200, 0, 2), (A3 + 20, -2, 16), (A3 + 60, -2, 22),
                  (E3 - 30, 0, 8), (A4 + 40, 0, 0), (A4 + 200, 8, 0), (A4 + 260, 0, 0), (A5, -4, 4), (E5, 0, -2), (END, 0, -4)):
    key_head(CTRL["Mark"], f, yw, pt)
for f, kw in ((1, dict(brow=-0.6, squint=0.4, jaw=0.05)), (A3, dict(brow=-0.6, squint=0.4, jaw=0.1)), (A3 + 40, dict(brow=0.8, jaw=0.35)),
              (E3, dict(brow=-0.8, squint=0.6, jaw=0.05)), (A5, dict(brow=-1.0, squint=0.7, jaw=0.2)), (E5, dict(brow=-0.8, squint=0.6, jaw=0.1)),
              (A9, dict(brow=0.9, jaw=0.4)), (END, dict(brow=1.0, jaw=0.45))):
    key_face(MARK, f, **kw)
blinks(MARK, [90, 330, 610, 1010, 1290, 1590, 1990, 2300])

# --- Wife: holds the door grip and the dash; looks at Mark, at the speedometer, then braces with both hands
body_track("Wife", 1, END, pchip([(1, 2.0), (A4, 3.0), (A6, 6.0), (A9, 8.0), (END, 6.0)]), twistf=pchip([(1, 6.0), (A3, 10.0), (A5, 4.0), (A9, -10.0), (END, -12.0)]), step=8, ph=1.1)
def thigh_point(rig, s, f, u=0.55, up=0.065):
    fs(f); h = Wh(rig, "upperleg01." + s); k = Wh(rig, "lowerleg01." + s); return h.lerp(k, u) + Vector((0, 0, up))
DASH_R = Vector((0.50, 0.70, 1.00))
for f in sorted(set(list(range(1, A9, 40)) + [A9])):
    fs(f)
    # right hand flat on the dash top (braced) from B3 on; before that on her thigh
    if f < A3:
        surface_hand(CTRL["Wife"], "R", f, thigh_point(WIFE, "R", f), Vector((0, 1, 0)), pose="relaxed", normal=(0, 0, -1),
                     pole=Wh(WIFE, "upperarm01.R") + Vector((0.3, -0.2, -0.3)))
    else:
        surface_hand(CTRL["Wife"], "R", f, DASH_R, Vector((0, 1, -0.2)), pose="flat_palm", normal=(0, 0.4, -1),
                     pole=Wh(WIFE, "upperarm01.R") + Vector((0.35, 0.0, -0.35)))
    if f < A9:
        surface_hand(CTRL["Wife"], "L", f, thigh_point(WIFE, "L", f), Vector((0, 1, 0)), pose="relaxed", normal=(0, 0, -1),
                     pole=Wh(WIFE, "upperarm01.L") + Vector((-0.2, -0.2, -0.3)))
for f, yw, pt in ((1, -25, 4), (A2 + 120, -30, 2), (A2 + 220, -10, 10), (A3, -20, 20), (A4, -40, 0), (A4 + 140, -60, -4),
                  (A4 + 220, -30, 0), (A6, 0, 0), (A8, -20, 0), (A9, 40, 6), (END, 30, 4)):
    key_head(CTRL["Wife"], f, yw, pt)
for f, kw in ((1, dict(brow=0.7, jaw=0.15)), (A3, dict(brow=1.0, jaw=0.3)), (A6, dict(brow=0.9, jaw=0.2)), (A9, dict(brow=1.0, jaw=0.35)), (END, dict(brow=1.0, jaw=0.3))):
    key_face(WIFE, f, **kw)
blinks(WIFE, [150, 420, 700, 1100, 1500, 1900, 2250])

# --- Daughter: rear centre, hands on her knees, scared; leans forward and grabs her mother's hand at 'hold on' (B9)
body_track("Daughter", 1, END, pchip([(1, 2.0), (A4, 4.0), (A8, 6.0), (A9, 8.0), (A9 + 50, 10.0), (END, 10.0)]), twistf=pchip([(1, 0.0), (A9, 0.0), (A9 + 50, -6.0), (END, -6.0)]), step=8, ph=2.0)
for f in sorted(set(list(range(1, END, 40)) + [END])):
    fs(f)
    for s in "LR":
        if s == "R" and f > A9: continue
        surface_hand(CTRL["Daughter"], s, f, thigh_point(DAUG, s, f, 0.7), Vector((0, 1, -0.2)), pose="relaxed", normal=(0, 0, -1),
                     pole=Wh(DAUG, "upperarm01." + s) + Vector((0.25 * (1 if s == "L" else -1) * -1, -0.2, -0.3)))
for f, yw, pt in ((1, 10, 0), (A3, 0, 10), (A4, 35, 0), (A6, 0, -2), (A8, 30, 0), (A9, 0, -6), (A9 + 20, 0, -14), (END, 0, -12)):
    key_head(CTRL["Daughter"], f, yw, pt)
for f, kw in ((1, dict(brow=0.8, jaw=0.1)), (A4, dict(brow=1.0, jaw=0.25)), (A9, dict(brow=1.0, jaw=0.35)), (END, dict(brow=1.0, jaw=0.3))):
    key_face(DAUG, f, **kw)
blinks(DAUG, [120, 380, 640, 980, 1420, 1830, 2210])

# --- Bro: rear right, the phone at his left ear, shouting to the dispatcher; braces on the seat in front for 'hold on'
body_track("Bro", 1, END, pchip([(1, 4.0), (A4, 6.0), (A4 + 60, 12.0), (E4, 10.0), (A8, 12.0), (A9, 14.0), (END, 10.0)]),
           twistf=pchip([(1, 0.0), (A4, -6.0), (E4, -6.0), (A9, 0.0), (END, 0.0)]), step=8, ph=0.7)
for f in sorted(set(list(range(1, END, 30)) + [END])):
    fs(f)
    key_prop_hand(CTRL["Bro"], "L", f, phone_at_ear(f), R_PHONE, pose="hold_flat_object",
                  pole=Wh(BRO, "upperarm01.L") + Vector((-0.35, 0.10, -0.35)))
    # right hand on his knee, then on the back of the seat in front
    if f < A8:
        surface_hand(CTRL["Bro"], "R", f, thigh_point(BRO, "R", f, 0.75), Vector((0, 1, -0.2)), pose="relaxed", normal=(0, 0, -1),
                     pole=Wh(BRO, "upperarm01.R") + Vector((0.3, -0.2, -0.3)))
    else:
        surface_hand(CTRL["Bro"], "R", f, Vector((0.44, -0.10, 1.02)), Vector((0, 0, 1)), pose="relaxed", normal=(0, 1, 0),
                     pole=Wh(BRO, "upperarm01.R") + Vector((0.3, -0.1, -0.3)))
fs(1)
PH.matrix_world = W(BRO, "wrist.L") @ R_PHONE
owner_switch(PH, 2, BRO, "wrist.L", log=log)
for f, yw, pt in ((1, 0, 2), (A4, -10, 0), (A4 + 100, -14, -4), (E4, -8, 0), (A8, -6, -2), (A9, 0, 2), (END, 0, 4)):
    key_head(CTRL["Bro"], f, yw, pt)
for f, kw in ((1, dict(brow=0.4, jaw=0.2)), (A4, dict(brow=-0.6, jaw=0.75)), (A4 + 40, dict(brow=-0.8, jaw=0.35)), (A4 + 80, dict(brow=-0.8, jaw=0.85)),
              (A4 + 130, dict(brow=-0.6, jaw=0.3)), (A4 + 180, dict(brow=-0.9, jaw=0.9)), (A4 + 240, dict(brow=-0.7, jaw=0.4)), (A4 + 300, dict(brow=-0.9, jaw=0.85)),
              (E4, dict(brow=-0.6, jaw=0.4)), (A8, dict(brow=-0.8, jaw=0.8)), (A8 + 80, dict(brow=-0.8, jaw=0.4)), (A8 + 160, dict(brow=-0.9, jaw=0.9)),
              (A8 + 260, dict(brow=-0.8, jaw=0.5)), (A9, dict(brow=0.6, jaw=0.95)), (A9 + 120, dict(brow=0.8, jaw=0.9)), (END, dict(brow=0.9, jaw=0.6))):
    key_face(BRO, f, **kw)
blinks(BRO, [200, 520, 900, 1250, 1700, 2100, 2450])
# --- B9 'hold on': the wife reaches back between the front seats, palm up; the daughter's hand closes over it
GRAB = Vector((0.03, -0.30, 1.19))
GA = A9 + 18                     # the hands meet here
for f, u in ((A9, 0.0), (A9 + 10, 0.55), (GA, 1.0)):
    fs(f)
    sh = Wh(WIFE, "upperarm01.L"); start = thigh_point(WIFE, "L", f)
    P_ = start.lerp(GRAB + Vector((0, 0, 0.05 * (1 - u))), u)
    if u < 1.0:
        surface_hand(CTRL["Wife"], "L", f, P_ + Vector((0, 0, 0.25 * math.sin(math.pi * u))), Vector((0, -1, -0.3)), pose="relaxed", normal=(0, 0, -1), pole=sh + Vector((-0.10, -0.05, 0.35)))
for f in sorted(set(list(range(GA, END, 24)) + [END])):
    fs(f)
    jit = Vector((0.004 * math.sin(f * 0.7), 0.003 * math.sin(f * 1.1), 0.004 * math.sin(f * 0.9)))
    G = GRAB + jit
    # wife: palm up, fingers pointing back toward the daughter
    surface_hand(CTRL["Wife"], "L", f, G, Vector((0.1, -1, -0.25)), pose="cup_hold", normal=(0, 0, -1),
                 pole=Wh(WIFE, "upperarm01.L") + Vector((-0.10, -0.05, 0.35)), skin=0.012)
    # daughter: palm down onto the wife's palm, fingers forward, curled round the edge of her mother's hand
    surface_hand(CTRL["Daughter"], "R", f, G - Vector((0, 0, 0.026)), Vector((-0.1, 1, 0.3)), pose="wrap_grip", normal=(0, 0, 1),
                 pole=Wh(DAUG, "upperarm01.R") + Vector((0.30, -0.10, -0.35)), skin=0.012)
for f, u in ((A9, 0.0), (A9 + 10, 0.6)):
    fs(f)
    st = thigh_point(DAUG, "R", f, 0.7); P_ = st.lerp(GRAB - Vector((0, 0, 0.06)), u)
    surface_hand(CTRL["Daughter"], "R", f, P_, Vector((0, 1, -0.2)), pose="relaxed", normal=(0, 0, -1),
                 pole=Wh(DAUG, "upperarm01.R") + Vector((0.30, -0.10, -0.30)))
for r in RIGS:
    quat_continuity(r)
log("people done")
