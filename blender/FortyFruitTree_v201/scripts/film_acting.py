# exec'd from film.py: the Grafter's performance, shot by shot (stances, body, head, arms, hands, face, blinks)
# Head axes on this rig: +X pitch down, +Y turn to his right, +Z tilt to his left.

def ray_surface(origin, direction):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, Vector(origin), Vector(direction).normalized(), distance=5.0)
    return (loc, nrm, ob) if hit else (None, None, None)

STANCES = [(1, -0.02, -0.98, 0), (941, 0.14, -1.25, 0), (966, 0.26, -1.48, 0), (1007, 0.14, -1.25, 0),
           (1674, -0.35, -1.45, 90), (1911, 0.32, -1.50, 72), (2013, -0.72, -1.02, 90), (2161, 1.0, 0.02, -90)]
root_keys(root, STANCES)
def stance_at(f):
    s = [x for x in STANCES if x[0] <= f][-1]; return s[1], s[2], s[3]
def pole(side, f):
    x, y, yaw = stance_at(f); return (POLE_R if side == 'R' else POLE_L)(x, y, yaw)

BODY = {}   # frame -> pose dict (spine/neck/head/shoulders), keyed below with idle drift
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    BODY[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}

# ---------------- S01 knife cut (stance A): leaning in, looking down at the cut
body(1, 10, 26, -8); body(60, 10, 28, -6); body(95, 9, 24, -4)
grip(rig, 1, 'R', 'fist'); grip(rig, 1, 'L', 'relaxed')
# ---------------- S02 face behind the branch: squint, blink, jaw shift; hand lowers off-frame
body(130, 7, 18, 4, 2); body(150, 8, 22, 6, 3); body(184, 7, 20, 2, 1)
key_ik(IKT, 'R', 140, knife_tip_to_wrist(S1 + N1 * 0.2 + Vector((-0.15, 0.05, -0.15)), knife_frame(G1, D1, N1, 0.5)), eul(knife_frame(G1, D1, N1, 0.5)), pole('R', 140), 1.0)
key_ik(IKT, 'R', 158, knife_tip_to_wrist(S1 + N1 * 0.2 + Vector((-0.2, 0.05, -0.35)), knife_frame(G1, D1, N1, 0.5)), eul(knife_frame(G1, D1, N1, 0.5)), pole('R', 158), 0.0)
key_hide(kn, 1, False); key_hide(kn, 150, True); key_hide(kn, 930, False); key_hide(kn, 1001, True)
for o in (kh, kb): key_hide(o, 1, False); key_hide(o, 150, True); key_hide(o, 930, False); key_hide(o, 1001, True)
# ---------------- S03 pinch: the bud shield slides down into the T (185 -> 228), release, hand away
grip(rig, 160, 'R', 'pinch'); grip(rig, 245, 'R', 'pinch'); grip(rig, 262, 'R', 'relaxed')
for f, slide in ((172, 0.034), (185, 0.030), (200, 0.020), (214, 0.010), (228, 0.0)):
    key_pinch_at(f, seat_matrix(G1, D1, N1, R1, slide))
key_ik(IKT, 'R', 160, hand_target(seat_matrix(G1, D1, N1, R1, 0.045) @ Vector((0.014, 0, 0.002)) + N1 * 0.06, PM, C_PINCH), eul(PM), pole('R', 160), 0.0)
key_ik(IKT, 'R', 170, hand_target(seat_matrix(G1, D1, N1, R1, 0.04) @ Vector((0.014, 0, 0.002)) + N1 * 0.01, PM, C_PINCH), eul(PM), pole('R', 170), 1.0)
key_ik(IKT, 'R', 240, hand_target(SEAT1 @ Vector((0.014, 0, 0.002)) + N1 * 0.03, PM, C_PINCH), eul(PM), pole('R', 240), 1.0)
key_ik(IKT, 'R', 262, hand_target(SEAT1 @ Vector((0.014, 0, 0.002)) + N1 * 0.12 + Vector((0, -0.05, -0.12)), PM, C_PINCH), eul(PM), pole('R', 262), 1.0)
key_ik(IKT, 'R', 290, hand_target(SEAT1 @ Vector((0.014, 0, 0.002)) + N1 * 0.2 + Vector((0, -0.1, -0.35)), PM, C_PINCH), eul(PM), pole('R', 290), 0.0)
body(185, 9, 27, -6); body(230, 9, 28, -5); body(262, 8, 22, -2); body(336, 6, 14, 2)
# ---------------- S04 MCU between peach (FG left) and plum (FG right): eyes flick, "aha", point at the plum, nod
body(337, 3, 4, 0); body(356, 3, 2, -16, 2); body(372, 3, 2, -16, 2); body(392, 3, 0, 14, -2); body(408, 2, -6, 12, -3)
body(420, 2, 6, 10, 0); body(432, 2, -2, 8, 0); body(461, 3, 2, 0, 0)
grip(rig, 395, 'R', 'relaxed'); grip(rig, 404, 'R', 'point'); grip(rig, 446, 'R', 'point'); grip(rig, 458, 'R', 'relaxed')
xA, yA, _ = stance_at(400)
PLUM_AIM = PBP[4] + (PBP[5] - PBP[4]) * 0.5 + Vector((0, 0, -0.05))
WR = Vector((0.24, -1.24, 1.30))
RPM = frame_from((PLUM_AIM - WR).normalized(), Vector((0, 0, -1)))
key_ik(IKT, 'R', 394, Vector((xA + 0.05, yA - 0.3, 0.95)), eul(RPM), pole('R', 394), 0.0)
key_ik(IKT, 'R', 404, WR, eul(RPM), pole('R', 404), 1.0)
key_ik(IKT, 'R', 440, WR + Vector((0.01, 0.0, 0.015)), eul(RPM), pole('R', 440), 1.0)
key_ik(IKT, 'R', 458, Vector((xA + 0.05, yA - 0.3, 0.95)), eul(RPM), pole('R', 458), 0.0)
# ---------------- S05 thumb holds the tape start, lifts at 500
TM = knife_frame(G1, D1, N1)
t0 = TAPE1P[0] + N1 * 0.0005
key_ik(IKT, 'R', 440, hand_target(t0 + N1 * 0.15 + Vector((0, -0.1, -0.2)), TM, C_THUMB), eul(TM), pole('R', 440), 0.0)
key_ik(IKT, 'R', 455, hand_target(t0 + N1 * 0.01, TM, C_THUMB), eul(TM), pole('R', 455), 1.0)
grip(rig, 440, 'R', 'thumbpress')
for f in (462, 480, 498): key_ik(IKT, 'R', f, hand_target(t0, TM, C_THUMB), eul(TM), pole('R', f), 1.0)
key_ik(IKT, 'R', 508, hand_target(t0 + N1 * 0.025, TM, C_THUMB), eul(TM), pole('R', 508), 1.0)
key_ik(IKT, 'R', 540, hand_target(t0 + N1 * 0.2 + Vector((0, -0.1, -0.3)), TM, C_THUMB), eul(TM), pole('R', 540), 0.0)
grip(rig, 545, 'R', 'relaxed')
body(462, 9, 26, -4); body(520, 8, 24, -2); body(572, 6, 16, 0)
# ---------------- S06-S07 (no face on screen): idle, watching the branch
body(640, 5, 12, 0); body(760, 4, 6, 0, 0); body(820, 3, -4, 4); body(886, 3, 0, 2)
# ---------------- S08 face CU: half smile, blink, determined; then two more cuts (stances B, C)
body(887, 3, 2, -6, 2); body(905, 3, 0, -4, 3); body(925, 4, 6, -2, 0); body(940, 6, 16, -2)
grip(rig, 930, 'R', 'fist')
for (G_, D_, N_, R_, cut, f0, st) in ((G2, D2, N2, R2, CUT2, 941, 'B'), (G3, D3, N3, R3, CUT3, 966, 'C')):
    V_, H_ = cut[2], cut[3]
    for k, ff in enumerate((f0, f0 + 6, f0 + 12, f0 + 17)):
        key_ik(IKT, 'R', ff, knife_tip_to_wrist(V_[min(12, k * 4)] + N_ * 0.0005, knife_frame(G_, D_, N_)), eul(knife_frame(G_, D_, N_)), pole('R', ff), 1.0)
    for k, ff in enumerate((f0 + 19, f0 + 22, f0 + 25)):
        Mk = knife_frame(G_, D_, N_, -0.36 + 0.36 * k)
        key_ik(IKT, 'R', ff, knife_tip_to_wrist(H_[k * 6] + N_ * 0.0005, Mk), eul(Mk), pole('R', ff), 1.0)
    body(f0, 10, 26, -6); body(f0 + 20, 10, 27, -5)
key_ik(IKT, 'R', 999, knife_tip_to_wrist(G3 + N3 * 0.12 + Vector((0, -0.1, -0.2)), knife_frame(G3, D3, N3)), eul(knife_frame(G3, D3, N3)), pole('R', 999), 1.0)
key_ik(IKT, 'R', 1004, knife_tip_to_wrist(G3 + N3 * 0.2 + Vector((0, -0.1, -0.35)), knife_frame(G3, D3, N3)), eul(knife_frame(G3, D3, N3)), pole('R', 1004), 0.0)
# ---------------- S09 pinch inserts a second bud into cut 2 (cherry)
BUD2, BUD2B, BUD2_BSDF = bud_shield('BudShield2')
SEAT2 = seat_matrix(G2, D2, N2, R2)
PM2 = knife_frame(G2, D2, N2)
grip(rig, 1005, 'R', 'pinch'); grip(rig, 1050, 'R', 'pinch'); grip(rig, 1062, 'R', 'relaxed')
def key_pinch2(f, M_bud, infl=1.0, off=Vector()):
    c = M_bud @ Vector((0.014, 0, 0.002)) + off
    key_ik(IKT, 'R', f, hand_target(c, PM2, C_PINCH), eul(PM2), pole('R', f), infl)
key_pinch2(1006, seat_matrix(G2, D2, N2, R2, 0.034), 1.0, N2 * 0.01)
for f, slide in ((1007, 0.03), (1020, 0.018), (1032, 0.008), (1040, 0.0)): key_pinch2(f, seat_matrix(G2, D2, N2, R2, slide))
key_pinch2(1052, SEAT2, 1.0, N2 * 0.04); key_pinch2(1075, SEAT2, 0.0, N2 * 0.2 + Vector((0, -0.1, -0.3)))
body(1007, 9, 26, -5); body(1060, 6, 12, 0); body(1146, 3, -10, 0)
# ---------------- S10-S13 (off camera): idle at stance B, looking up at the canopy
body(1200, 2, -14, 4); body(1262, 2, -16, 2, -2); body(1286, 2, -20, -3, 4); body(1312, 1, -22, 4, -3); body(1336, 2, -18, -2, 3); body(1356, 2, -14, 0, 0)
body(1400, 2, -10, -4); body(1600, 2, -6, 0)
arm_rest(1150, 'R'); arm_rest(1150, 'L')
# ---------------- S14 low angle: looking up at the loaded tree, awe peak, blink, slow smile
body(1674, 0, -24, 6, 0); body(1700, -2, -30, 2, -2); body(1730, -3, -34, -2, -3); body(1760, -3, -30, -6, 2); body(1788, -2, -26, -8, 3)
# ---------------- S16 god hand cups a peach on the fork
grip(rig, 1940, 'R', 'relaxed'); grip(rig, 1968, 'R', 'cup'); grip(rig, 2012, 'R', 'cup')
body(1911, 4, 10, 0); body(1960, 6, 18, -6); body(2012, 6, 16, -4)
# ---------------- S17 wrapping a tape band on branch B, looks up, smiles (time passing)
body(2013, 6, 16, -6); body(2040, 7, 20, -8); body(2075, 4, 4, 10, 3); body(2100, 3, -4, 14, 4); body(2130, 3, 2, 6, 0); body(2160, 3, 0, 0)
# ---------------- S18 under the tree: present the tree on "40" (left open palm), proud peak, then right palm on the trunk
body(2161, 2, 0, 0); body(2200, 1, -6, -10, 2); body(2232, 0, -4, -18, 4); body(2256, 0, -2, -12, 2); body(2290, 0, -20, -24, 3); body(2320, -1, -26, -16, -2); body(2345, -1, -22, -10, 2)
grip(rig, 2226, 'L', 'relaxed'); grip(rig, 2236, 'L', 'flat'); grip(rig, 2275, 'L', 'flat'); grip(rig, 2288, 'L', 'relaxed')
xG, yG, yawG = stance_at(2200)
fwdG = Matrix.Rotation(math.radians(yawG), 3, 'Z') @ Vector((1, 0, 0)); leftG = Matrix.Rotation(math.radians(yawG), 3, 'Z') @ Vector((0, 1, 0))
PRES = frame_from((fwdG * 0.4 + leftG * 0.9 + Vector((0, 0, 0.35))).normalized(), Vector((0, 0, 1)))
base = Vector((xG, yG, 0))
key_ik(IKT, 'L', 2226, base + leftG * 0.25 + fwdG * 0.05 + Vector((0, 0, 0.95)), eul(PRES), pole('L', 2226), 0.0)
key_ik(IKT, 'L', 2236, base + leftG * 0.48 + fwdG * 0.28 + Vector((0, 0, 1.38)), eul(PRES), pole('L', 2236), 1.0)
key_ik(IKT, 'L', 2272, base + leftG * 0.50 + fwdG * 0.30 + Vector((0, 0, 1.42)), eul(PRES), pole('L', 2272), 1.0)
key_ik(IKT, 'L', 2290, base + leftG * 0.25 + fwdG * 0.05 + Vector((0, 0, 0.95)), eul(PRES), pole('L', 2290), 0.0)

# ---------------- body keys with idle drift (breath + sway), interpolated smoothly
rngi = random.Random(7)
fr_sorted = sorted(BODY)
for i, f in enumerate(fr_sorted):
    key_pose(rig, f, BODY[f])
# breathing on Spine2 scale-free: small pitch oscillation layered by extra keys between beats
for f in range(1, FEND, 45):
    prev = [g for g in fr_sorted if g <= f]
    if not prev: continue
    pz = dict(BODY[prev[-1]])
    nxt = [g for g in fr_sorted if g > f]
    if nxt and nxt[0] - f < 12 or f - prev[-1] < 12: continue
    br = 1.2 * math.sin(f / 45 * math.pi)
    pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rngi.uniform(-0.6, 0.6), v[1] + rngi.uniform(-1, 1), v[2]) for k, v in pz.items()}
    key_pose(rig, f, pz)

# ---------------- face (NL-E: ~3 changes/s of face time, caricature peaks on key words)
import char as CH
CH.face_beats(bpy.data.objects['Main_Body'], [
    (2, 'focus', 8), (40, 'concentrate', 10), (70, 'focus', 8),
    (130, 'squint', 10), (150, 'concentrate', 8), (176, 'determined', 8),
    (190, 'focus', 8), (230, 'halfsmile', 10), (300, 'focus', 10),
    (337, 'neutral', 6), (352, 'focus', 8), (372, 'squint', 8), (392, 'hopeful', 8), (404, 'aha', 6), (422, 'knowing', 10), (446, 'halfsmile', 8),
    (462, 'concentrate', 8), (505, 'hopeful', 10), (521, 'relief', 8), (560, 'halfsmile', 10),
    (887, 'halfsmile', 8), (900, 'knowing', 8), (918, 'aha', 6), (925, 'determined', 8), (950, 'focus', 8), (975, 'concentrate', 8),
    (1007, 'focus', 8), (1050, 'halfsmile', 10),
    (1259, 'hopeful', 6), (1272, 'aha', 6), (1290, 'awe', 8), (1306, 'awe_smile', 8), (1322, 'knowing', 6), (1336, 'aha', 6), (1348, 'warm', 6),
    (1674, 'hopeful', 8), (1700, 'awe', 10), (1730, 'awe', 8), (1752, 'awe_smile', 10), (1775, 'warm', 10),
    (1911, 'halfsmile', 8), (1960, 'warm', 10), (1990, 'proud', 10),
    (2013, 'concentrate', 8), (2030, 'effort', 8), (2055, 'focus', 8), (2080, 'relief', 8), (2100, 'warm', 8), (2130, 'proud', 10),
    (2161, 'warm', 8), (2200, 'halfsmile', 8), (2232, 'proud', 6), (2238, 'proud_peak', 8), (2258, 'proud', 10), (2290, 'awe_smile', 10), (2312, 'proud', 8), (2330, 'warm', 8)],
    FEND)
CH.blinks(bpy.data.objects['Main_Body'], [24, 112, 170, 250, 318, 360, 395, 452, 530, 650, 780, 912, 1030, 1120, 1250, 1298, 1340, 1450, 1690, 1760,
                                        1900, 1985, 2045, 2092, 2140, 2185, 2262, 2305])
# visemes during "concentrate"/"effort" are part of the composites; jaw opens from vis/A via the rig drivers.

# ---------------- the knife lives in the right fist (hand-local frame: origin at the fist grip, handle along hand X)
sc.frame_set(1); bpy.context.view_layer.update()
_pb = rig.pose.bones[P + 'RightHand']; _HM = rig.matrix_world @ _pb.matrix
_R = _HM.to_3x3().normalized().to_4x4(); _R.translation = _HM @ C_FIST
parent_to_bone(kn, rig, P + 'RightHand', _R)
# ---------------- bud shield in the fingers: parented to the hand so it is EXACTLY the seat at 228 (and 1040 for bud 2)
def hold_then_seat(bud_static, budb_static, name, f_show, f_seat, seat_M):
    held = bud_static.copy(); held.data = bud_static.data; held.name = name + '_Held'; C_FX.objects.link(held)
    heldb = budb_static.copy(); heldb.name = name + '_HeldBud'; C_FX.objects.link(heldb); heldb.parent = held
    sc.frame_set(f_seat); bpy.context.view_layer.update()
    parent_to_bone(held, rig, P + 'RightHand', seat_M)
    for o in (held, heldb):
        key_hide(o, 1, True); key_hide(o, f_show, False); key_hide(o, f_seat + 1, True)
    for o in (bud_static, budb_static):
        key_hide(o, 1, True); key_hide(o, f_seat + 1, False)
    bud_static.matrix_world = seat_M
    return held
BUD_HELD = hold_then_seat(BUD, BUDB, 'BudShield', 160, 228, SEAT1)
BUD2_HELD = hold_then_seat(BUD2, BUD2B, 'BudShield2', 1000, 1040, SEAT2)
for o in (BUD, BUDB, BUD_HELD): o.pass_index = 3
for o in (BUD2, BUD2B): o.pass_index = 0
sc.frame_set(1)
print('ACTING_DONE')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_growth.py')).read())
