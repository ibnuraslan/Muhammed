# exec'd from film.py: the performance. Root keys, FK body/legs, IK hands + finger presets, faces and blinks for MAIN,
# the judge (gavel in his fist, Child Of the hand) and the two guards (stride in, grip MAIN's upper arms on the sleeves,
# escort). Every hand target is a world point; contacts are computed from the props / MAIN's bones, never by eye.
P_ = 'mixamorig:'
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(Mx): return [math.degrees(a) for a in Mx.to_euler('XYZ')]
def rkey(a, f, loc, rot=(0, 0, 0), interp='CONSTANT'):
    a.RK = [k for k in a.RK if k[0] != f]; a.RK.append((f, V(loc), tuple(rot), interp)); a.RK.sort(key=lambda k: k[0])
def RM(a, f):
    ks = a.RK
    prev = [k for k in ks if k[0] <= f]; k0 = prev[-1] if prev else ks[0]
    nxt = [k for k in ks if k[0] > f]
    loc, rot = k0[1], V(k0[2])
    if nxt and k0[3] == 'LINEAR':
        k1 = nxt[0]; t = (f - k0[0]) / float(k1[0] - k0[0])
        loc = k0[1].lerp(k1[1], t); rot = V(k0[2]).lerp(V(k1[2]), t)
    return Matrix.Translation(loc) @ Euler([math.radians(x) for x in rot], 'XYZ').to_matrix().to_4x4()
def W(a, f, l): return RM(a, f) @ V(l)
def WD(a, f, d): return RM(a, f).to_3x3() @ V(d)
def body(a, f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    a.BP[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
def legs(a, f, kind, phase=0.0, d=None):
    if kind == 'stand': dd = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
    elif kind == 'sit': dd = 0.40; ul = (86, 86); lg = (-88, -88); ft = (2, 2)
    elif kind == 'lie': dd = 0.0; ul = (4, 6); lg = (-8, -5); ft = (-20, -18)
    elif kind == 'longsit': dd = 0.0; ul = (88, 86); lg = (-6, -8); ft = (-15, -15)
    elif kind == 'walk':
        s = math.sin(phase); dd = 0.015 + 0.012 * abs(math.cos(phase))
        ul = (20 * s, -20 * s); lg = (-8 - 32 * max(0, math.cos(phase)), -8 - 32 * max(0, -math.cos(phase))); ft = (4 - 9 * s, 4 + 9 * s)
    a.LG[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
               'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': dd if d is None else d}
def walk_cycle(a, f0, f1, steps_per_s=1.9, phase0=0.0):
    n = max(2, int((f1 - f0) / 5))
    for i in range(n + 1):
        f = f0 + round((f1 - f0) * i / n); ph = phase0 + 2 * math.pi * steps_per_s / 2 * (f - f0) / 60.0
        legs(a, f, 'walk', ph)
def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, Mx, side):
    pn = -Mx.col[2] if side == 'R' else Mx.col[2]
    return V(palm_c) - Mx.col[1] * 0.085 - pn * 0.028
def pole(a, side, f, kind='low'):
    sg = -1 if side == 'R' else 1
    if kind == 'low': return W(a, f, (-0.35, sg * 0.75, 0.85))
    if kind == 'out': return W(a, f, (0.1, sg * 1.0, 1.2))
    if kind == 'high': return W(a, f, (0.25, sg * 0.95, 1.9))
    if kind == 'front': return W(a, f, (0.6, sg * 0.6, 1.0))
    if kind == 'back': return W(a, f, (-0.6, sg * 0.5, 1.0))
def hand(a, side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    Mx = handM(side, fingers, palm); CH.key_ik(a.IK, side, f, wrist_for(palm_c, Mx, side), eul(Mx), pole(a, side, f, pk), infl)
def handL(a, side, f, lpalm, lfing, lpn, infl=1.0, pk='low'):
    """hand target in the actor's root-local frame (fwd X, left Y, up Z)"""
    hand(a, side, f, W(a, f, lpalm), WD(a, f, lfing), WD(a, f, lpn), infl, pk)
def rest(a, side, f):
    tgt, po, ik, cr = a.IK[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
def grip(a, f, side, preset): CH.grip(a.rig, f, side, preset)
def fb(f, name, ramp=8): MAIN.FACE.append((f, name, ramp))
CH.EXPR.update({
    'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5}, 'executed_peak': {'eyes_wide': 1.0, 'surprised': 1.0, 'brows_up': 0.9, 'vis_O': 0.35},
    'surprise_peak': {'surprised': 1.3, 'eyes_wide': 0.7, 'brows_up': 0.6, 'vis_O': 0.3}, 'frown_s': {'frown': 0.7, 'brows_down': 0.5},
    'swallow': {'vis_M': 0.7, 'brows_sad': 0.5}, 'worried': {'brows_sad': 0.8, 'frown': 0.3}, 'think': {'brows_down': 0.55, 'vis_M': 0.35},
    'stubborn_s': {'stubborn': 0.8, 'brows_down': 0.3}, 'sly': {'smile_R': 0.7, 'brows_up': 0.35}, 'sly_L': {'smile_L': 0.7, 'brows_up': 0.3},
    'smug': {'smile': 0.55, 'smile_L': 0.3, 'brows_up': 0.25}, 'happy_s': {'happy': 0.8, 'brows_up': 0.3}, 'happy_peak': {'happy': 1.3, 'brows_up': 0.6, 'smile': 0.3},
    'grin': {'happy': 1.0, 'smile': 0.45, 'brows_up': 0.35}, 'squint': {'brows_down': 0.8, 'brows_angry': 0.35, 'smile_R': 0.25, 'vis_M': 0.3},
    'annoyed_s': {'annoyed': 0.7, 'brows_down': 0.3}, 'shock_peak': {'surprised': 1.05, 'eyes_wide': 0.45, 'brows_up': 0.55, 'vis_O': 0.5},
    'sad_s': {'sad': 0.75, 'brows_sad': 0.5}, 'regret_s': {'regret': 0.85, 'brows_sad': 0.4}, 'dawn': {'brows_up': 0.8, 'eyes_wide': 0.4, 'vis_O': 0.2},
    'exhale': {'sad': 0.3, 'vis_O': 0.4, 'brows_sad': 0.3}, 'soft_smile': {'smile': 0.35, 'happy': 0.25}, 'vis_O_s': {'vis_O': 0.5, 'brows_up': 0.3},
    'neutral': {},
    'end_s': {'brows_up': 0.45, 'eyes_wide': 0.3},   # v205: final shot, quiet realisation
    # v204 (director): neutral-concerned faces for the 0:19 close-up (the happy/executed peaks squeezed one eye shut and skewed the mouth)
    'concern': {'brows_sad': 0.3, 'frown': 0.15}, 'concern2': {'brows_sad': 0.2, 'brows_down': 0.15},
    # v202: corridor close-ups without the regret lump on the brow or lips parting onto a white tooth block
    'sad_c': {'sad': 0.5, 'brows_sad': 0.35}, 'dawn_c': {'brows_up': 0.7, 'eyes_wide': 0.35}, 'surp_c': {'eyes_wide': 0.6, 'brows_up': 0.6},
    'eyes_c': {'eyes_wide': 0.8, 'brows_up': 0.5},   # (no mouth keys: the lip keys pout the lower lip in this side view)
})

# ================================================================== JUDGE (seated behind the bench, facing -Y)
JR = (0.0, 7.55, 0.45)
rkey(JUDGE, 1, JR, (0, 0, -90))
legs(JUDGE, 1, 'sit', d=0.16)      # pelvis ON the seat (seat check: d=0.30 sank 1,585 verts into it)
SB = OB['SoundBlock']; SB.location = (-0.36, 6.9, BENCH_TOP + 0.0175)        # on his right (-X), within reach
BLOCK_TOP = V((SB.location.x, SB.location.y, BENCH_TOP + 0.035))
# the gavel: one baked mesh, handle along its longest axis
gimp = OB['GavelImport']
for o_ in [o_ for o_ in gimp.children_recursive if 'Wood_02' in o_.name]: bpy.data.objects.remove(o_, do_unlink=True)   # the model's own base (we use our block)
GAV = bake_root(gimp, C_FX, 'Gavel'); GAV.pass_index = 1
gv = [v.co for v in GAV.data.vertices]
ext = [max(p[i] for p in gv) - min(p[i] for p in gv) for i in range(3)]
ax = ext.index(max(ext))
lo_ = min(p[ax] for p in gv); hi_ = max(p[ax] for p in gv)
def xsec(c0, c1): return [p for p in gv if c0 <= p[ax] <= c1]
end_lo = xsec(lo_, lo_ + 0.04 * (hi_ - lo_)); end_hi = xsec(hi_ - 0.04 * (hi_ - lo_), hi_)
def spread(ps):
    o_ = [i for i in range(3) if i != ax]; return sum(max(p[i] for p in ps) - min(p[i] for p in ps) for i in o_) if ps else 0
head_hi = spread(end_hi) > spread(end_lo)     # the head end is the wider slice (checked numerically)
# head axis = the larger perpendicular extent near the head end
hs = end_hi if head_hi else end_lo
hcand = [i for i in range(3) if i != ax]
hext = {i: max(p[i] for p in xsec(hi_ - 0.25 * (hi_ - lo_), hi_) if True) - min(p[i] for p in xsec(hi_ - 0.25 * (hi_ - lo_), hi_)) for i in hcand} if head_hi else \
       {i: max(p[i] for p in xsec(lo_, lo_ + 0.25 * (hi_ - lo_))) - min(p[i] for p in xsec(lo_, lo_ + 0.25 * (hi_ - lo_))) for i in hcand}
hax = max(hext, key=hext.get)
U = V((0, 0, 0)); U[ax] = 1.0 if head_hi else -1.0          # handle axis, pointing to the head
Hh = V((0, 0, 0)); Hh[hax] = 1.0                              # head axis
head_c = V((0, 0, 0)); head_c[ax] = hi_ - 0.12 * (hi_ - lo_) if head_hi else lo_ + 0.12 * (hi_ - lo_)
for i in range(3):
    if i != ax: head_c[i] = sum(p[i] for p in hs) / max(1, len(hs))
grip_c = head_c - U * 0.19                                     # where the fist closes on the handle
print('GAVEL axis', ax, 'head_hi', head_hi, 'head axis', hax, 'len', hi_ - lo_)
# gavel frame in its own mesh space: X = handle (to head), Y = head axis, origin at the grip
Gm = Matrix((U, Hh, U.cross(Hh))).transposed().to_4x4(); Gm.translation = grip_c
# hand bone frame (right hand): the handle runs across the fist (bone X, towards the index side), the head axis along bone Y
JPB = JRIG.pose.bones
ri = (JRIG.data.bones[P_ + 'RightHandIndex1'].head_local - JRIG.data.bones[P_ + 'RightHandPinky1'].head_local)
hb_ = JRIG.data.bones[P_ + 'RightHand']; hbm = hb_.matrix_local.to_3x3()
sgn = 1.0 if ri.dot(hbm.col[0]) > 0 else -1.0
# gavel world = HandBone_world @ Hrel ; Hrel maps gavel frame -> bone frame
Hrel = Matrix(((sgn, 0, 0, 0), (0, 1, 0, 0), (0, 0, sgn, 0), (0, 0, 0, 1)))
Hrel.translation = V((0.0, 0.075, -0.03))                      # fist centre: along the fingers + toward the palm
GAV_IN_BONE = Hrel @ Gm.inverted()                             # mesh space -> bone space
def hand_for_gavel(head_world, handle_dir_world, headaxis_world):
    """the right-hand bone world matrix that puts the gavel head at head_world (handle pointing from the head to the hand)."""
    Xw = -V(handle_dir_world).normalized()                     # gavel X points from the grip to the head
    Yw = V(headaxis_world); Yw = (Yw - Yw.dot(Xw) * Xw).normalized(); Zw = Xw.cross(Yw)
    Gw = Matrix((Xw, Yw, Zw)).transposed().to_4x4(); Gw.translation = V(head_world) - Xw * 0.19   # grip point world
    Bw = Gw @ Hrel.inverted()                                  # bone world = gavel-frame world @ (bone<-gavel)^-1
    return Bw
def key_hand_matrix(a, side, f, Bw, pk='low'):
    tgt, po, ik, cr = a.IK[side]
    tgt.location = Bw.translation; tgt.rotation_euler = Bw.to_3x3().to_euler('XYZ'); po.location = pole(a, side, f, pk)
    tgt.keyframe_insert('location', frame=f); tgt.keyframe_insert('rotation_euler', frame=f); po.keyframe_insert('location', frame=f)
    ik.influence = 1.0; ik.keyframe_insert('influence', frame=f); cr.influence = 1.0; cr.keyframe_insert('influence', frame=f)
for c in list(JRIG.pose.bones[P_ + 'RightForeArm'].constraints): pass
# IK tail = the wrist (forearm tail) = the hand bone head: the target sits at the bone head, rotation copied to the hand
HANDLE_DIR = V((0.30, 1.0, 0.40)).normalized()   # fist lifted clear of the bench top (seat/bench check)     # from the head back toward his fist (toward the judge, up a little)
def slam(f_imp, rise=10, up=0.30):
    """raise -> strike the block at f_imp -> small rebound -> rest on the block"""
    for df, dz, tilt in ((-rise - 8, 0.06, 0.0), (-rise, up, 0.55), (-3, 0.10, 0.2), (0, 0.0, 0.0), (3, 0.025, 0.0), (7, 0.0, 0.0)):
        hd = BLOCK_TOP + V((0, 0, 0.032 + dz))
        hdir = (HANDLE_DIR + V((0, 0, -tilt))).normalized()
        key_hand_matrix(JUDGE, 'R', f_imp + df, hand_for_gavel(hd, hdir, V((0, 0, 1))), 'out')
def rest_gavel(f, lift=0.0):
    hd = BLOCK_TOP + V((0.0, 0.02, 0.032 + lift)); key_hand_matrix(JUDGE, 'R', f, hand_for_gavel(hd, HANDLE_DIR, V((0, 0, 1))), 'out')
# frame 1 is MID-DOWNSTROKE (hook), impact f8
for df, dz, tilt in ((1, 0.16, 0.3), (5, 0.05, 0.1), (8, 0.0, 0.0), (11, 0.025, 0.0), (15, 0.0, 0.0)):
    hd = BLOCK_TOP + V((0, 0, 0.032 + dz)); hdir = (HANDLE_DIR + V((0, 0, -tilt))).normalized()
    key_hand_matrix(JUDGE, 'R', df, hand_for_gavel(hd, hdir, V((0, 0, 1))), 'out')
rest_gavel(40); rest_gavel(320)
# 1h (333-380): lifts the gavel and tilts it toward MAIN (handle level, head forward), back to rest by 420
for df, dz in ((-12, 0.0), (-5, 0.07), (0, 0.0), (4, 0.01), (8, 0.0)):     # 1h: a small tap toward him (no lift near the face)
    rest_gavel(362 + df, dz)
rest_gavel(420); rest_gavel(468)
slam(490); rest_gavel(520); rest_gavel(2800)
# 5d gentle tap (2888)
for df, dz in ((-14, 0.0), (-6, 0.09), (0, 0.0), (5, 0.012), (10, 0.0)):
    rest_gavel(2888 + df, dz)
rest_gavel(FEND)
grip(JUDGE, 1, 'R', 'fist'); grip(JUDGE, FEND, 'R', 'fist')
# gavel: Child Of the judge's right hand, always (it never leaves his fist)
co = GAV.constraints.new('CHILD_OF'); co.target = JRIG; co.subtarget = P_ + 'RightHand'
co.set_inverse_pending = False
co.inverse_matrix = Matrix.Identity(4)
GAV.matrix_parent_inverse = Matrix.Identity(4)
GAV.matrix_basis = GAV_IN_BONE @ GAV.matrix_basis.inverted() @ GAV.matrix_basis if False else GAV_IN_BONE
# (Child Of with identity inverse: world = bone_world @ basis -> basis = mesh->bone transform)
# left hand: on the bench at rest, the "one condition" finger 229-280 and 2796-2840
JL_REST = lambda f: (W(JUDGE, f, (0.50, 0.24, 1.03)), WD(JUDGE, f, (0.9, 0.1, -0.2)), WD(JUDGE, f, (0, 0, -1)))
for f in (1, 225, 290, 2790, 2850, FEND):
    hand(JUDGE, 'L', f, *JL_REST(f), 1.0, 'out'); grip(JUDGE, f, 'L', 'relaxed')
# ("one condition"): no raised finger (his fused fingers read as a claw up close); the left palm presses flat on the bench
for f0 in (229, 2800):
    for f, dz in ((f0 + 6, 0.05), (f0 + 14, 0.0), (f0 + 44, 0.0)):
        p_, fi_, pn_ = JL_REST(f); hand(JUDGE, 'L', f, p_ + V((0, 0, dz)), fi_, pn_, 1.0, 'out')
    grip(JUDGE, f0 + 6, 'L', 'flat'); grip(JUDGE, f0 + 50, 'L', 'relaxed')
# judge's body: looks down at the prisoner; leans in on "sometime", nods with the strikes
for f, ln, pt, yw, tl in ((1, 6, 8, 0, 0), (8, 9, 12, 0, 0), (40, 6, 6, 4, 2), (85, 8, 4, 0, 0), (100, 14, 6, -3, 0), (130, 12, 5, 0, -2),
                          (229, 8, 3, 6, 2), (280, 8, 5, 0, 0), (333, 10, 6, -4, 0), (380, 11, 5, 0, 2), (480, 8, 6, 0, 0), (490, 12, 12, 0, 0),
                          (526, 8, 6, 0, 0), (2796, 6, 2, 8, 3), (2830, 7, 4, -4, 0), (2888, 10, 10, 0, 0), (FEND, 8, 6, 0, 0)):
    body(JUDGE, f, ln, pt, yw, tl)

# ================================================================== MAIN
# ---- COURT (1-526): seated at the defendant's table, facing the bench (+Y)
TBL = OB['C_DefTable']; vl.update()
tp = [o.matrix_world @ V(c) for o in TBL.children_recursive if o.type == 'MESH' for c in o.bound_box]
TABLE_TOP = max(p.z for p in tp); TABLE_Y0 = min(p.y for p in tp)
print('TABLE top', TABLE_TOP, 'near edge y', TABLE_Y0)
CHAIR_Y = TABLE_Y0 - 0.34
OB['C_DefChair'].location.y = CHAIR_Y - 0.02
rkey(MAIN, 1, (0.0, CHAIR_Y, 0.0), (0, 0, 90))
legs(MAIN, 1, 'sit', d=0.42)
def table_hand(side, f, dx=0.0, lift=0.0, palm_up=False):
    sg = -1 if side == 'R' else 1                         # facing +Y: his right is +X ... local left = +Y local
    lp = (TABLE_Y0 + 0.17 - CHAIR_Y, sg * 0.19 + dx, TABLE_TOP + 0.012 + lift)
    if palm_up: handL(MAIN, side, f, lp, (1, 0, 0.1), (0, 0, 1), 1.0, 'low')
    else: handL(MAIN, side, f, lp, (1, -sg * 0.15, -0.05), (0, 0, -1), 1.0, 'low')
for f in (1, 280, 333, 434, 500, 526):
    for s_ in ('R', 'L'): table_hand(s_, f); grip(MAIN, f, s_, 'flat')
# 1g finger drum 281-332 (right hand fingers lift/press, the palm stays on the table)
for k, f in enumerate(range(284, 332, 6)):
    grip(MAIN, f, 'R', 'relaxed' if k % 2 else 'flat')
# 1j hands lift off the table, palms up (437-480)
for f in (440, 470):
    for s_ in ('R', 'L'): table_hand(s_, f, 0.0, 0.10, palm_up=True); grip(MAIN, f, s_, 'flat')
for f, ln, pt, yw, tl in ((1, 12, -2, 0, 0), (41, 13, -4, -3, 0), (74, 8, -8, 0, 3), (100, 10, -6, 4, 0), (131, 11, -9, 2, -2), (177, 12, -4, -10, 0),
                          (200, 12, -4, 10, 2), (229, 12, -6, 0, 0), (281, 14, 6, 0, 0), (333, 12, -5, 4, -2), (381, 12, -8, -6, 0),
                          (435, 6, -10, 0, 0), (450, 4, -12, 0, 3), (481, 10, -4, 0, 0), (526, 10, -4, 0, 0)):
    body(MAIN, f, ln, pt, yw, tl)
fb(2, 'worried'); fb(41, 'neutral', 6); fb(52, 'brows_up' if 'brows_up' in CH.EXPR else 'eyeswide', 6); fb(68, 'executed_peak', 6); fb(90, 'eyeswide', 8)
fb(108, 'vis_O_s', 8); fb(131, 'eyeswide', 6); fb(150, 'vis_O_s', 6); fb(165, 'swallow', 8); fb(185, 'worried', 6); fb(205, 'think', 8); fb(222, 'frown_s', 6)
fb(240, 'worried', 6); fb(258, 'think', 8); fb(281, 'frown_s', 8); fb(300, 'stubborn_s', 8); fb(318, 'worried', 6); fb(340, 'think', 6); fb(360, 'eyeswide', 8)
fb(381, 'frown_s', 6); fb(400, 'worried', 8); fb(420, 'eyeswide', 6); fb(432, 'surprise_peak', 5); fb(452, 'surprise_peak', 8); fb(470, 'frown_s', 8); fb(500, 'worried', 8)
CH.EXPR['brows_up'] = {'brows_up': 0.8}

# ---- CELL: sitting on the cot edge, facing -Y (527-936)
SIT = (29.85, 3.30, 0.0)
rkey(MAIN, 527, SIT, (0, 0, -90))
legs(MAIN, 527, 'sit', d=0.30); legs(MAIN, 540, 'sit', d=0.36); legs(MAIN, 890, 'sit', d=0.36)
def knee_hands(f):
    for s_, sg in (('R', -1), ('L', 1)):
        handL(MAIN, s_, f, (0.40, sg * 0.13, 0.60), (0.9, 0, -0.4), (0, 0, -1), 1.0, 'low'); grip(MAIN, f, s_, 'relaxed')
for f in (527, 545, 566, 650, 700, 890): knee_hands(f)
# 2b index finger raised beside his head (575-640), no contact
for f in (578, 600, 636):          # seated: his head is ~0.35 m lower than standing
    handL(MAIN, 'R', f, (0.34, -0.30, 0.92 + (0.02 if f == 600 else 0)), (0.05, 0.0, 1.0), (1.0, 0.2, 0.0), 1.0, 'out')   # in front of the shoulder, clear of the head
grip(MAIN, 575, 'R', 'relaxed'); grip(MAIN, 580, 'R', 'point'); grip(MAIN, 636, 'R', 'point'); grip(MAIN, 652, 'R', 'relaxed')
# looks up over his left shoulder at the calendar (yaw +) / back to front; nods
for f, ln, pt, yw, tl, tw in ((527, 6, 8, 0, 0, 0), (545, 4, 2, 0, 0, 0), (571, 2, -10, 10, 4, 0), (600, 2, -16, 18, 6, 0), (621, 0, -20, 45, 4, 14),
                              (650, 0, -22, 55, 2, 18), (665, 2, -6, 8, 0, 4), (700, 2, -18, 50, 0, 15), (713, 2, -22, 58, 2, 18), (771, 2, -24, 62, 0, 20),
                              (800, 2, -20, 58, 0, 18), (831, 4, -4, 6, 0, 2), (845, 4, 6, 4, 0, 0), (855, 4, -6, 4, 0, 0), (865, 4, 6, 4, 0, 0), (890, 6, 0, 0, 0, 0)):
    body(MAIN, f, ln, pt, yw, tl, tw)
fb(527, 'exhale', 8); fb(545, 'frown_s', 8); fb(560, 'think', 8); fb(571, 'think', 6); fb(590, 'stubborn_s', 8); fb(606, 'dawn', 6); fb(622, 'sly_L', 8)
fb(640, 'squint', 8); fb(665, 'think', 8); fb(684, 'vis_O_s', 6); fb(700, 'brows_up', 8); fb(718, 'think', 8); fb(736, 'squint', 6); fb(754, 'dawn', 6)
fb(771, 'think', 8); fb(790, 'eyeswide', 6); fb(806, 'sly', 8); fb(831, 'sly', 6); fb(846, 'brows_up', 6); fb(862, 'smug', 8); fb(878, 'annoyed_s', 8)
# 2h stands up in place (891-930), turns to face the board under the eye ECU (937-978)
legs(MAIN, 893, 'sit', d=0.36); legs(MAIN, 914, 'stand')
for f in (893, 902): knee_hands(f)
rest(MAIN, 'R', 912); rest(MAIN, 'L', 912)
body(MAIN, 893, 22, 6, 0); body(MAIN, 904, 26, 4, 0); body(MAIN, 914, 6, -4, 0); body(MAIN, 920, 2, -6, 0)
rkey(MAIN, 893, SIT, (0, 0, -90), 'LINEAR'); rkey(MAIN, 914, (29.85, 3.02, 0.0), (0, 0, -90))
STAND = (29.85, 2.55, 0.0)
rkey(MAIN, 917, (29.85, 3.02, 0.0), (0, 0, -90), 'LINEAR'); rkey(MAIN, 950, STAND, (0, 0, 90))
walk_cycle(MAIN, 917, 950, 1.8); legs(MAIN, 952, 'stand')
fb(893, 'annoyed_s', 8); fb(906, 'stubborn_s', 8); fb(922, 'think', 6); fb(938, 'sly', 6); fb(951, 'squint', 6); fb(966, 'sly', 8)
# ---- STANDING, facing the board (+Y) 980-2022.  His right = +X (FRI side).
CARD_W = {d: CARDS[d].matrix_world.translation.copy() for d in CARDS}
def point_at(f, d, reach=0.42, z=1.45, side='R'):
    sg = -1 if side == 'R' else 1
    sh = W(MAIN, f, (0.05, sg * 0.2, 1.45))
    tgt = CARD_W[d]; dirn = (tgt - sh).normalized()
    palm = sh + dirn * reach
    up = V((0, 0, 1)); pn = (up.cross(dirn)).normalized() * (-sg)
    hand(MAIN, side, f, palm, dirn, pn, 1.0, 'out'); grip(MAIN, f, side, 'point')
def side_hands(f, sides=('R', 'L')):
    for s_ in sides: rest(MAIN, s_, f); grip(MAIN, f, s_, 'relaxed')
side_hands(980)
# 2k nod 1031-1062 ; 2l wind-up 1063-1093 ; 2m jab at FRI f1127 (30 cm air gap) ; 2n fist pump f1165
handL(MAIN, 'R', 1066, (0.12, -0.26, 1.30), (0.2, 0, 1), (1, 0, 0), 1.0, 'out'); grip(MAIN, 1062, 'R', 'relaxed'); grip(MAIN, 1066, 'R', 'point')
handL(MAIN, 'R', 1100, (0.10, -0.27, 1.40), (0.3, 0.1, 1), (1, 0, 0), 1.0, 'out')
point_at(1118, 'FRI', 0.30); point_at(1127, 'FRI', 0.48); point_at(1137, 'FRI', 0.46)
handL(MAIN, 'R', 1150, (0.22, -0.25, 1.48), (0.1, 0.1, 1), (0.2, 1, 0), 1.0, 'out'); grip(MAIN, 1146, 'R', 'fist')
handL(MAIN, 'R', 1160, (0.24, -0.25, 1.56), (0.1, 0.1, 1), (0.2, 1, 0), 1.0, 'out')
handL(MAIN, 'R', 1167, (0.24, -0.25, 1.30), (0.2, 0.1, 1), (0.2, 1, 0), 1.0, 'out')
handL(MAIN, 'R', 1178, (0.22, -0.25, 1.34), (0.2, 0.1, 1), (0.2, 1, 0), 1.0, 'out'); grip(MAIN, 1178, 'R', 'fist')
side_hands(1200, ('R',))
# 2q finger taps the air (1295-1335)
for k, f in enumerate(range(1296, 1336, 8)):
    handL(MAIN, 'R', f, (0.33, -0.2, 1.28 + (0.03 if k % 2 else 0.0)), (0.9, 0, -0.2), (0, 0, -1), 1.0, 'low')
grip(MAIN, 1294, 'R', 'point'); grip(MAIN, 1336, 'R', 'relaxed'); side_hands(1345, ('R',))
# 2v shrug with open palms (1556-1600)
# (the two-hand shrug read as an arm across his body with a clawed hand at the lens: dropped; a smug head tilt carries the beat)
side_hands(1550)
# 2w points at THU (1612-1660)
point_at(1614, 'THU', 0.34); point_at(1630, 'THU', 0.46); point_at(1658, 'THU', 0.45); side_hands(1672, ('R',))
# 2y both index fingers up like a conductor (1725-1764), hands 40+ cm apart
# ("using the same logic"): hands stay down (a raised fist sat at the frame edge, big and blurred); a knowing nod carries it
side_hands(1722)
# 3d open arms "ta-da" (1935-1972), elbows bent
for f in (1937, 1952, 1970):
    for s_, sg in (('R', -1), ('L', 1)):
        handL(MAIN, s_, f, (0.30, sg * 0.30, 1.58 + (0.04 if f == 1952 else 0)), (0.05, sg * 0.1, 1.0), (0.9, 0, 0.2), 1.0, 'out'); grip(MAIN, f, s_, 'fist')
side_hands(1990)
for f, ln, pt, yw, tl, tw in ((980, 2, -12, 0, 0, 0), (1031, 2, -8, 0, 0, 0), (1040, 2, 4, 0, 0, 0), (1049, 2, -8, 0, 0, 0), (1058, 2, 4, 0, 0, 0),
                              (1063, -2, -12, -6, 2, -6), (1094, -2, -14, 4, 0, 8), (1127, 4, -12, 10, 0, 12), (1141, 0, -6, 0, 0, 0), (1165, -3, -10, 0, 4, 0),
                              (1181, 0, -10, -18, 0, -6), (1237, 2, -12, -16, 0, -4), (1291, 2, -6, 0, 0, 0), (1338, 2, -12, 0, 0, 0), (1397, 2, -10, -6, 0, 0),
                              (1448, 2, -12, -10, 0, 0), (1510, 2, -6, 0, 0, 0), (1551, -2, -4, 0, 6, 0), (1575, -2, -4, 0, -6, 0), (1604, 2, -10, -8, 0, -4),
                              (1663, 0, -6, 0, 0, 0), (1700, 0, -4, 0, 2, 0), (1723, -2, -10, 0, 0, 0), (1735, 0, 2, 0, 0, 0), (1747, 0, -10, 0, 0, 0), (1757, 0, 0, 0, 0, 0), (1767, 0, -12, 0, 0, 0), (1815, 0, -14, 20, 0, 6),
                              (1855, 0, -14, 6, 0, 2), (1898, 0, -14, -14, 0, -4), (1931, -4, -12, 0, 0, 0), (1977, 0, -4, 0, 0, 0), (2000, 2, 10, 0, 0, 0), (2022, 2, 14, 0, 0, 0)):
    body(MAIN, f, ln, pt, yw, tl, tw)
for f, n_ in ((980, 'sly'), (996, 'think'), (1012, 'brows_up'), (1031, 'brows_up'), (1046, 'smug'), (1063, 'stubborn_s'), (1080, 'squint'), (1094, 'stubborn_s'),
              (1112, 'squint'), (1127, 'concern'), (1141, 'concern'), (1158, 'concern2'), (1176, 'concern'), (1192, 'smug'), (1212, 'think'), (1237, 'frown_s'),
              (1291, 'think'), (1308, 'brows_up'), (1322, 'vis_O_s'), (1338, 'think'), (1356, 'squint'), (1372, 'dawn'), (1397, 'brows_up'), (1414, 'vis_O_s'),
              (1430, 'think'), (1448, 'sly'), (1466, 'squint'), (1486, 'sly_L'), (1510, 'sly_L'), (1528, 'smug'), (1551, 'smug'), (1568, 'happy_s'), (1586, 'smug'),
              (1604, 'stubborn_s'), (1622, 'grin'), (1646, 'happy_peak'), (1663, 'happy_s'), (1680, 'eyeswide'), (1696, 'grin'), (1712, 'smug'), (1723, 'stubborn_s'),
              (1740, 'smug'), (1756, 'brows_up'), (1815, 'grin'), (1840, 'happy_s'), (1855, 'grin'), (1880, 'happy_peak'), (1900, 'grin'), (1931, 'happy_peak'),
              (1955, 'happy_s'), (1977, 'smug'), (1994, 'soft_smile'), (2010, 'smug')):
    fb(f, n_, 6)
# ---- LYING on the cot (2023-2504): head on the pillow at -X, face up. Root rotation (0,-90,0): up -> -X, forward -> +Z.
HIPW = V((29.70, COT_C.y, MAT_TOP + 0.10))
def lie_root(f, interp='CONSTANT'):
    R = Euler((0, math.radians(-90), 0), 'XYZ').to_matrix()
    loc = HIPW - R @ V((0, 0, 0.92)); rkey(MAIN, f, loc, (0, -90, 0), interp)
lie_root(2023)
legs(MAIN, 2023, 'lie')
for f, ln, pt, yw, tl in ((2023, -4, 16, 0, 0), (2040, -2, 12, 4, 2), (2060, -2, 14, -4, -2), (2081, -2, 14, 6, 3), (2133, -2, 16, 0, 0), (2190, -2, 14, 8, 2),
                          (2273, -2, 15, 4, 2), (2401, -2, 14, -4, 0), (2463, -2, 14, 0, 0), (2470, 2, 28, -6, 0), (2504, 2, 30, -10, 0)):
    body(MAIN, f, ln, pt, yw, tl)
def belly_hands(f, br=0.0):
    for s_, sg in (('R', -1), ('L', 1)):
        handL(MAIN, s_, f, (0.16 + br, sg * 0.085, 1.02), (0.1, -sg * 0.7, 0.55), (-1, 0, 0), 1.0, 'low'); grip(MAIN, f, s_, 'relaxed')
belly_hands(2023)        # hands land on his belly at once (an IK blend from rest swung the arm up through the air)
belly_hands(2048)
for k, f in enumerate(range(2232, 2272, 6)):
    MAIN.LG[f] = dict(MAIN.LG[2023]); MAIN.LG[f]['RightFoot'] = (-20 + (14 if k % 2 else -4), 0, (8 if k % 2 else -6)); MAIN.LG[f]['_d'] = 0.0
for f in range(2060, 2505, 30): belly_hands(f, 0.008 * math.sin(f / 30 * math.pi))
# eyes: closed asleep 2190-2504 (smile), snap open 2505
kbs = BODY.data.shape_keys.key_blocks
def eyes(f, v):
    for k in ('blink_L', 'blink_R'): kbs[k].value = v; kbs[k].keyframe_insert('value', frame=f)
eyes(2150, 0.0); eyes(2160, 1.0); eyes(2504, 1.0); eyes(2506, 0.0)
eyes(2405, 1.0); eyes(2409, 0.82); eyes(2412, 1.0)       # blink-flutter in his sleep (4c)
for f, n_ in ((2023, 'smug'), (2040, 'soft_smile'), (2062, 'happy_s'), (2081, 'grin'), (2100, 'soft_smile'), (2118, 'happy_s'), (2133, 'happy_peak'), (2152, 'smug'),
              (2170, 'sly_L'), (2190, 'soft_smile'), (2273, 'soft_smile'), (2320, 'happy_s'), (2401, 'soft_smile'), (2470, 'frown_s'), (2505, 'worried'),
              (2516, 'vis_O_s'), (2532, 'frown_s')):     # (eyes-wide keys showed white discs over his eyes as he sat up)
    fb(f, n_, 6)
# ---- 4f sits up to the cot edge (2505-2544): orientation slerp about the fixed hip, legs swing down
SITQ = Euler((0, 0, math.radians(-90)), 'XYZ').to_quaternion()
LIEQ = Euler((0, math.radians(-90), 0), 'XYZ').to_quaternion()
SITHIP = V((29.85, 3.30, MAT_TOP + 0.08))
_pe = None
for i, f in enumerate(range(2505, 2546, 4)):
    t = min(1.0, (f - 2505) / 36.0); t = t * t * (3 - 2 * t)
    q = LIEQ.slerp(SITQ, t); R = q.to_matrix(); hip = HIPW.lerp(SITHIP, t)
    dd = 0.36 * t
    loc = hip - R @ V((0, 0, 0.92 - dd))
    e = q.to_euler('XYZ', _pe) if _pe is not None else q.to_euler('XYZ'); _pe = e
    rkey(MAIN, f, loc, tuple(math.degrees(x) for x in e), 'LINEAR')
    LG0 = {'LeftUpLeg': 4, 'RightUpLeg': 6}; legs(MAIN, f, 'sit', d=dd)
    a_ = MAIN.LG[f]
    for k_ in ('LeftUpLeg', 'RightUpLeg'): a_[k_] = (4 + 82 * t, 0, 0)
    for k_ in ('LeftLeg', 'RightLeg'): a_[k_] = (-8 - 80 * t, 0, 0)
rkey(MAIN, 2546, SITHIP - SITQ.to_matrix() @ V((0, 0, 0.92 - 0.36)), tuple(math.degrees(x) for x in SITQ.to_euler('XYZ', _pe)))
legs(MAIN, 2546, 'sit', d=0.36)
# hands: belly (lying) -> pushing on the mattress beside his hips -> on his knees while seated (never hanging through the cot)
belly_hands(2506)
for f in (2540, 2560, 2578): knee_hands(f)
for s_ in ('R', 'L'): rest(MAIN, s_, 2596); grip(MAIN, 2596, s_, 'relaxed')
body(MAIN, 2516, 10, -6, 0); body(MAIN, 2544, 6, -8, 0)
# ---- 4g lifted to standing by the guards (2575-2600), 4h-4j led toward the door (2600-2724)
SITROOT = SITHIP - SITQ.to_matrix() @ V((0, 0, 0.92 - 0.36))
rkey(MAIN, 2575, (SITROOT.x, SITROOT.y, 0.0) if False else SITROOT, (0, 0, -90), 'LINEAR')
STAND2 = V((29.85, 2.92, 0.0))
rkey(MAIN, 2600, STAND2, (0, 0, -90))
legs(MAIN, 2575, 'sit', d=0.36); legs(MAIN, 2600, 'stand')
body(MAIN, 2575, 14, -4, 0); body(MAIN, 2590, 8, -8, 0); body(MAIN, 2605, 2, -6, 40, 0, 12); body(MAIN, 2625, 2, -8, 55, 0, 16)
body(MAIN, 2640, 0, -4, 0, 0, 0); body(MAIN, 2691, 2, -6, 50, 0, 14); body(MAIN, 2724, 2, -6, 55, 0, 16)
WALK1 = (2604, 2724, STAND2, V((30.40, 0.95, 0.0)))
yaw1 = math.degrees(math.atan2(WALK1[3].y - WALK1[2].y, WALK1[3].x - WALK1[2].x))
rkey(MAIN, 2601, STAND2, (0, 0, yaw1), 'CONSTANT'); rkey(MAIN, 2604, STAND2, (0, 0, yaw1), 'LINEAR'); rkey(MAIN, 2724, WALK1[3], (0, 0, yaw1))
walk_cycle(MAIN, 2604, 2724, 1.7)
for f, n_ in ((2545, 'surprise_peak'), (2562, 'worried'), (2578, 'vis_O_s'), (2591, 'worried'), (2606, 'frown_s'), (2618, 'eyeswide'), (2634, 'shock_peak'),
              (2660, 'shock_peak'), (2676, 'sad_s'), (2691, 'regret_s'), (2708, 'vis_O_s')):
    fb(f, n_, 6)
# ---- CORRIDOR (2725-3188): walking -X between the guards; looks back; stops at 3155
COR0 = V((30.6, -1.3, 0.0)); SPD = 1.0
COR_STOP = 3155
def cor_pos(f): return COR0 + V((-SPD * (min(f, COR_STOP) - 2725) / 60.0, 0, 0))
rkey(MAIN, 2725, COR0, (0, 0, 180), 'LINEAR'); rkey(MAIN, COR_STOP, cor_pos(COR_STOP), (0, 0, 180))
walk_cycle(MAIN, 2725, COR_STOP, 1.8); legs(MAIN, COR_STOP + 6, 'stand')
for f, ln, pt, yw, tl, tw in ((2725, 2, -2, 0, 0, 0), (2762, 2, 2, -8, 0, 0), (2796, 2, 0, 0, 0, 0), (2951, 0, -2, 45, 0, 12), (2975, 0, -4, 55, 2, 16),
                              (2990, 4, 10, 0, 0, 0), (3020, 6, 16, 0, -3, 0), (3081, 2, 2, 0, 0, 0), (3153, 0, 2, 0, 0, 0), (3180, 0, 2, 0, 0, 0), (FEND, 0, 2, 0, 0, 0)):
    body(MAIN, f, ln, pt, yw, tl, tw)
for f, n_ in ((2725, 'sad_s'), (2742, 'annoyed_s'), (2762, 'vis_O_s'), (2775, 'regret_s'), (2888, 'sad_c'), (2951, 'dawn'), (2966, 'squint'), (2980, 'annoyed_s'),
              (2990, 'frown_s'), (3006, 'sad_s'), (3081, 'stubborn_s'), (3098, 'sad_c'), (3153, 'eyes_c'), (3166, 'dawn_c'), (3176, 'surp_c'), (3200, 'end_s')):
    fb(f, n_, 6)
for s_ in ('R', 'L'): rest(MAIN, s_, 2600); grip(MAIN, 2600, s_, 'relaxed')

# ================================================================== GUARDS
GOFF = {GA: -1, GB: 1}         # A on MAIN's right, B on his left (local Y sign)
for g in (GA, GB):
    rkey(g, 1, (60.0, -10.0, -5.0), (0, 0, 0))
    for o in g.meshes + [g.badge]: show_ranges(o, [(2427, FEND)])
    legs(g, 1, 'stand')
    for s_ in ('R', 'L'): rest(g, s_, 1); grip(g, 1, s_, 'relaxed')
# 4d corridor march toward the lens (2427-2462), facing -X
for g, y, dx in ((GA, -0.95, 0.0), (GB, -1.70, 0.85)):
    rkey(g, 2427, (33.2 + dx, y, 0.0), (0, 0, 180), 'LINEAR'); rkey(g, 2462, (32.2 + dx, y, 0.0), (0, 0, 180))
    walk_cycle(g, 2427, 2462, 2.2, 0.0 if g is GA else math.pi)
    body(g, 2427, 4, 4, 0 if g is GA else -12); body(g, 2462, 4, 2, 0 if g is GA else 10)
# 4e: B shoves the barred door open (bang 2468) and strides in; A follows
DP = OB['CellDoorPivot']
for f, rz in ((1, 0), (2466, 0), (2472, -96), (2476, -88), (2480, -92), (FEND, -92)):
    DP.rotation_euler = (0, 0, math.radians(rz)); DP.keyframe_insert('rotation_euler', frame=f)
rkey(GB, 2463, (30.80, -0.42, 0.0), (0, 0, 90))
handL(GB, 'R', 2463, (0.40, -0.02, 1.10), (0.3, 0.0, 1.0), (1, 0, 0), 1.0, 'front')
grip(GB, 2463, 'R', 'flat')
handL(GB, 'R', 2468, (0.46, -0.02, 1.12), (0.3, 0.0, 1.0), (1, 0, 0), 1.0, 'front')
rest(GB, 'R', 2478)
GB_END = V((30.47, 2.96, 0.0)); GA_END = V((29.23, 2.96, 0.0))
rkey(GB, 2470, (30.80, -0.42, 0.0), (0, 0, 90), 'LINEAR'); rkey(GB, 2548, (30.70, 2.40, 0.0), (0, 0, 98), 'LINEAR'); rkey(GB, 2566, GB_END, (0, 0, -90))
walk_cycle(GB, 2470, 2548, 2.4); walk_cycle(GB, 2548, 2566, 1.6); legs(GB, 2568, 'stand')
rkey(GA, 2463, (31.0, -1.0, 0.0), (0, 0, 120), 'LINEAR'); rkey(GA, 2476, (30.85, -0.40, 0.0), (0, 0, 100), 'LINEAR')
rkey(GA, 2550, (29.40, 2.35, 0.0), (0, 0, 112), 'LINEAR'); rkey(GA, 2568, GA_END, (0, 0, -90))
walk_cycle(GA, 2463, 2550, 2.4, math.pi); walk_cycle(GA, 2550, 2568, 1.6); legs(GA, 2570, 'stand')
for g in (GA, GB):
    body(g, 2470, 6, 0, 0); body(g, 2540, 8, 6, 0); body(g, 2568, 14, 18, 0)
# grips: the inner hand on MAIN's upper arm (on the sleeve), baked per 2 frames from MAIN's evaluated bones (2572-3188)
def actor_anim_build(a):
    """write root keys, FK, legs, hips drop (shared by all actors)."""
    for (f, loc, rot, interp) in a.RK:
        a.root.location = loc; a.root.rotation_euler = Euler([math.radians(x) for x in rot], 'XYZ')
        a.root.keyframe_insert('location', frame=f); a.root.keyframe_insert('rotation_euler', frame=f)
    lin = {k[0] for k in a.RK if k[3] == 'LINEAR'}
    for fc in iter_fcurves(a.root.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR' if int(round(k.co.x)) in lin else 'CONSTANT'
    rng_ = random.Random(hash(a.name) % 1000)
    fr = sorted(a.BP)
    for f in fr: CH.key_pose(a.rig, f, a.BP[f])
    for f in range(1, FEND, 36):        # breathing / micro drift between body keys
        prev = [g_ for g_ in fr if g_ <= f]
        if not prev: continue
        nxt = [g_ for g_ in fr if g_ > f]
        if (nxt and nxt[0] - f < 12) or f - prev[-1] < 12: continue
        br = 1.0 * math.sin(f / 36 * math.pi)
        CH.key_pose(a.rig, f, {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rng_.uniform(-0.5, 0.5), v[1] + rng_.uniform(-1.2, 1.2), v[2]) for k, v in a.BP[prev[-1]].items()})
    hips = a.rig.pose.bones[P_ + 'Hips']
    for f in sorted(a.LG):
        d_ = a.LG[f]; CH.key_pose(a.rig, f, {k: v for k, v in d_.items() if not k.startswith('_')})
        hips.location = (0, -d_['_d'], 0); hips.keyframe_insert('location', frame=f)
for a in ACTORS: actor_anim_build(a)
# badges on the guards' chests (Spine2, left side)
for g in (GA, GB):
    b_ = g.badge; c_ = b_.constraints.new('CHILD_OF'); c_.target = g.rig; c_.subtarget = P_ + 'Spine2'; c_.inverse_matrix = Matrix.Identity(4)
    sc.frame_set(1); vl.update()
    pbm = g.rig.matrix_world @ g.rig.pose.bones[P_ + 'Spine2'].matrix
    # chest surface: cast forward from the bone along the root's facing direction
    fwd = (g.rig.matrix_world.to_3x3() @ V((1, 0, 0))).normalized(); lft = (g.rig.matrix_world.to_3x3() @ V((0, 1, 0))).normalized()
    o0 = pbm.translation + lft * 0.09 + V((0, 0, 0.06))
    dg = bpy.context.evaluated_depsgraph_get(); hit, loc, nrm, idx, ob_, mw_ = sc.ray_cast(dg, o0 + fwd * 0.4, -fwd, distance=0.6)
    target = (loc + nrm * 0.004) if hit else o0 + fwd * 0.16
    Mw = Matrix.Translation(target) @ (nrm if hit else fwd).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    b_.matrix_basis = pbm.inverted() @ Mw
# MAIN's evaluated upper-arm points (fast: rig only)
def arm_point(f, side):
    pb = RIGO.pose.bones[P_ + ('RightArm' if side == 'R' else 'LeftArm')]
    Mw = RIGO.matrix_world @ pb.matrix
    h = Mw.translation; t = Mw @ V((0, pb.length, 0))
    p = h.lerp(t, 0.45)
    sp = RIGO.matrix_world @ RIGO.pose.bones[P_ + 'Spine2'].matrix.translation
    out = p - sp; out.z = 0; out.normalize()
    fwd = (RIGO.matrix_world.to_3x3() @ (RIGO.pose.bones[P_ + 'Spine2'].matrix.to_3x3() @ V((0, 0, 1))))
    return p, out, fwd
mute = []
for a in ACTORS:
    for o in a.meshes:
        for md in o.modifiers:
            if md.show_viewport: mute.append(md); md.show_viewport = False
GRIP0 = 2572
TELE = (2724, 2725)      # MAIN teleports cell -> corridor here: bake both frames, hold (constant) across
for f in sorted(set(list(range(GRIP0 - 8, 3190, 2)) + list(TELE))):
    sc.frame_set(f)
    for g, side_main, g_side in ((GA, 'R', 'L'), (GB, 'L', 'R')):
        p, out, fwd = arm_point(f, side_main)
        palm = p + out * (0.10 if f >= 2600 else 0.125)            # on the sleeve surface (limb check: 0.075 sank into it)
        fingers = (fwd.normalized() * 0.8 + V((0, 0, -0.35))).normalized()
        pn = -out
        infl = 0.0 if f < GRIP0 else 1.0
        Mx = handM(g_side, fingers, pn)
        tgt, po, ik, cr = g.IK[g_side]
        tgt.location = wrist_for(palm, Mx, g_side); tgt.rotation_euler = Mx.to_euler('XYZ')
        po.location = palm + out * 0.45 + V((0, 0, -0.35)) - fwd * 0.25
        for o_, pth in ((tgt, 'location'), (tgt, 'rotation_euler'), (po, 'location')): o_.keyframe_insert(pth, frame=f)
        ik.influence = infl; cr.influence = infl; ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
for g in (GA, GB):
    for s_ in ('R', 'L'):
        for o_ in g.IK[s_][:2]:
            if o_.animation_data and o_.animation_data.action:
                for fc in iter_fcurves(o_.animation_data.action):
                    for k in fc.keyframe_points:
                        if int(round(k.co.x)) == TELE[0]: k.interpolation = 'CONSTANT'
for g, gs in ((GA, 'L'), (GB, 'R')):
    grip(g, GRIP0 - 6, gs, 'relaxed'); grip(g, GRIP0, gs, 'cup'); grip(g, FEND, gs, 'cup')
for md in mute: md.show_viewport = True
# guards follow MAIN as he rises/walks: roots keyed at his side every 4 frames from 2575
for f in sorted(set(list(range(2575, FEND + 1, 4)) + list(TELE))):
    sc.frame_set(f)
    Mr = RM(MAIN, f); fwd = (Mr.to_3x3() @ V((1, 0, 0))); fwd.z = 0; fwd.normalize(); lft = V((0, 0, 1)).cross(fwd)
    yaw = math.degrees(math.atan2(fwd.y, fwd.x))
    base = Mr.translation.copy(); base.z = 0
    if f < 2600:   # MAIN still rising from the cot: the guards stay planted
        continue
    for g, sg in ((GA, -1), (GB, 1)):
        loc = base + lft * (sg * 0.62) - fwd * 0.06
        g.root.location = loc; g.root.rotation_euler = (0, 0, math.radians(yaw))
        g.root.keyframe_insert('location', frame=f); g.root.keyframe_insert('rotation_euler', frame=f)
for g in (GA, GB):
    for fc in iter_fcurves(g.root.animation_data.action):
        for k in fc.keyframe_points:
            if k.co.x >= 2600: k.interpolation = 'CONSTANT' if int(round(k.co.x)) == TELE[0] else 'LINEAR'
    # the guards walk with MAIN (same cadence); stand while he stands
    walk_cycle(g, 2604, 2724, 1.7, 0.0 if g is GA else math.pi); walk_cycle(g, 2725, COR_STOP, 1.8, 0.0 if g is GA else math.pi)
    g.LG = {f: v for f, v in g.LG.items() if f >= 2604}
    legs(g, 2600, 'stand'); legs(g, COR_STOP + 6, 'stand')
    hips = g.rig.pose.bones[P_ + 'Hips']
    for f in sorted(g.LG):
        d_ = g.LG[f]; CH.key_pose(g.rig, f, {k: v for k, v in d_.items() if not k.startswith('_')})
        hips.location = (0, -d_['_d'], 0); hips.keyframe_insert('location', frame=f)
    body(g, 2600, 6, 10, 0); body(g, 2700, 4, 8, 6); body(g, 2725, 2, 4, 0); body(g, 2900, 2, 6, 10); body(g, 3100, 2, 4, -6); body(g, FEND, 2, 4, 0)
    for f in (2600, 2700, 2725, 2900, 3100, FEND): CH.key_pose(g.rig, f, g.BP[f])
# corridor face key light on in the walk-away
ckl = OB['Cor_FaceKey']
for f, e in ((1, 0), (2724, 0), (2725, 160), (FEND, 160)): ckl.data.energy = e; ckl.data.keyframe_insert('energy', frame=f)
ckl.parent = None
# keep the face key in front of MAIN in the corridor
for f in range(2725, FEND + 1, 30):
    p = cor_pos(f); ckl.location = p + V((-1.5, -0.6, 1.9)); ckl.rotation_euler = ((p + V((0, 0, 1.6))) - ckl.location).to_track_quat('-Z', 'Y').to_euler()
    ckl.keyframe_insert('location', frame=f); ckl.keyframe_insert('rotation_euler', frame=f)
# ================================================================== hold-gaps + faces + blinks
def hold_gaps(idb, gap=40, path_filter=None):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        if path_filter and not any(p in fc.data_path for p in path_filter): continue
        kp = fc.keyframe_points
        for i in range(len(kp) - 1):
            if kp[i + 1].co.x - kp[i].co.x > gap: kp[i].interpolation = 'CONSTANT'
for g in (GA, GB):     # the guards' IK on/off states must not ramp across long gaps (an arm crept toward the door for 2,400 frames)
    hold_gaps(g.rig, 40, ['constraints'])
for a in ACTORS:
    hold_gaps(a.rig, 60, ['Hips', 'UpLeg', 'Leg"', 'Foot'])
    for s_ in ('R', 'L'):
        for o in a.IK[s_][:2]: hold_gaps(o, 60)
# set-change frames: everything snaps (constant) at the jumps between sets
JUMPS = (526, 1022, 2022, 2462, 2544, 2724)
# v203 (director): natural faces in the court/cell close-ups 0:01.25, 0:07.5 and 0:16-17 -> every key of those beats at 35 % (court) / 55 % (cell)
TONE = ((36, 86), (430, 482), (936, 1064), (2880, 2960))
for _i, (_f, _n, _r) in enumerate(MAIN.FACE):
    if any(a <= _f <= b for a, b in TONE) and _n in CH.EXPR:
        _k = 0.55 if _f > 900 else 0.35          # the 0:01-0:08 court close-ups showed the brow crease even at 55 %
        CH.EXPR[_n + '_t'] = {k: v * _k for k, v in CH.EXPR[_n].items()}; MAIN.FACE[_i] = (_f, _n + '_t', _r)
CH.face_beats(BODY, MAIN.FACE, FEND)
bl = [96, 180, 262, 352, 418, 560, 640, 700, 760, 822, 975, 1046, 1104, 1190, 1262, 1330, 1388, 1460, 1540, 1620, 1700, 1770, 1840, 1908, 1980, 2052, 2110,
      2560, 2626, 2700, 2785, 2860, 2940, 3020, 3110, 3240]
CH.blinks(BODY, bl)
print('PERF_OK')
# v202: the teeth are separate meshes that ignore the lip shape keys; in the corridor look-back (side view, lips closed) they
# poked through the lips as a white block. Hidden for the two look-back close-ups only (2944-3011, 3140-3209).
for _tn in ('Main_TeethUpper', 'Main_TeethLower', 'Main_Tongue'):
    _t = bpy.data.objects.get(_tn)
    if _t:
        for _f, _h in ((1, False), (2890, True), (3012, False), (3140, True), (3210, False)):
            _t.hide_render = _h; _t.keyframe_insert('hide_render', frame=_f)
        for _fc in _t.animation_data.action.fcurves if hasattr(_t.animation_data.action, 'fcurves') else []:
            for _k in _fc.keyframe_points: _k.interpolation = 'CONSTANT'
        _t.hide_render = False
exec(open(os.path.join(HERE, 'cam.py')).read())
