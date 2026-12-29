# exec'd from film.py: performances. MAIN (lead): OR table (1998), ward, kitchen at home, kitchen at 54, OR scanner + surgery (2016),
# ward at 54, OR (1998 loop). SECOND = 1998 lead surgeon (stitches) + 2016 assistant. OLDER = 2016 lead surgeon.
# IK targets are parented to each root and keyed in root space (rig faces +X, left = +Y); roots jump only inside whips.

def hand_frame(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def hand_local(T, side, f, palm_c, fingers, palm, pole, infl=1.0):
    M = hand_frame(side, fingers, palm); key_ik_m(T, side, f, wrist_for(palm_c, M, side), M, V(pole), infl)
ROOTPOSE = {}
def root_at(root, f):
    """root world matrix at f from our own stance table (no depsgraph needed)"""
    ks = [k for k in ROOTPOSE[root.name] if k[0] <= f]
    return (ks[-1] if ks else ROOTPOSE[root.name][0])[1]
def hand_world(T, root, side, f, palm_c, fingers, palm, pole):
    Mi = root_at(root, f).inverted(); R3 = Mi.to_3x3()
    M = hand_frame(side, fingers, palm); w = wrist_for(palm_c, M, side)
    key_ik_m(T, side, f, Mi @ w, (R3 @ M).normalized(), Mi @ V(pole))
def put(root, f, M4):
    root.matrix_world = M4; root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    ROOTPOSE.setdefault(root.name, []).append((f, M4.copy())); ROOTPOSE[root.name].sort(key=lambda k: k[0])
def stand(root, f, x, y, yaw):
    put(root, f, Matrix.Translation(V((x, y, 0))) @ yawM(yaw).to_4x4())
def stand_arms(T, f, h=1.0, sway=0.0):
    for s, sg in (('R', -1), ('L', 1)):
        hand_local(T, s, f, (0.06 + sway * sg, sg * 0.215, 0.80 * h), (0.10, sg * 0.05, -1), (0, -sg, 0), (-0.45, sg * 0.35, 1.05 * h))
def stand_legs(rig, f):
    key_pose(rig, f, {'LeftUpLeg': (2, 0, 0), 'RightUpLeg': (2, 0, 0), 'LeftLeg': (-3, 0, 0), 'RightLeg': (-3, 0, 0)})
def headk(rig, f, pitch=0.0, yaw=0.0, tilt=0.0, lean=0.0):
    key_pose(rig, f, {'Spine': (lean * 0.3, 0, 0), 'Spine1': (lean * 0.35, yaw * 0.2, 0), 'Spine2': (lean * 0.35, yaw * 0.2, 0),
                      'Neck': (pitch * 0.4, yaw * 0.3, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.5, tilt * 0.6)})
def talk(f0, f1, moods=('talk_A', 'talk_E', 'talk_O', 'talk_M'), step=(7, 10), extra=None):
    out = []; f = f0; i = 0
    while f < f1:
        nm = moods[i % len(moods)] if rnd.random() > 0.25 else rnd.choice(moods)
        if extra and rnd.random() < 0.18: nm = rnd.choice(extra)
        out.append((f, nm, 3)); f += rnd.randint(*step); i += 1
    return out
def vis_char(cname, extra, ranges):
    objs = [o for o in bpy.data.collections[cname].objects if o.type == 'MESH'] + [OB[n] for n in extra]
    for o in objs: show_ranges(o, ranges, FEND)

# rest hip heights with the roots at identity
for r_ in (MR, OR_, SR): r_.matrix_world = Matrix.Identity(4)
vl.update()
HZ_M = (MRIG.matrix_world @ MRIG.pose.bones[P + 'Hips'].head).z
print('HZ_M', HZ_M)

# ------------------------------------------------------------------ MAIN: placements
HIPW = V((0, 0.12, TOP + 0.11))
def lie_or(f):
    Rflat = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))
    put(MR, f, Matrix.Translation(HIPW - Rflat @ V((0, 0, HZ_M))) @ Rflat.to_4x4())
BED = WARD + V((0.55, 6.13, 0.0)); TH_W = 17.0
def lie_ward(f):
    Rw = Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))); R = Matrix.Rotation(math.radians(TH_W), 3, 'Y') @ Rw
    put(MR, f, Matrix.Translation(V((BED.x, BED.y, 0.82)) - R @ V((0, 0, HZ_M))) @ R.to_4x4())
KM = KIT + V((0.0, 0.02, 0.0))
def stand_k(f): stand(MR, f, KM.x, KM.y, -90)

# scene table for MAIN (root jumps sit inside whips: CONSTANT)
OR1 = [(1, 'or'), (WH['s4'], 'ward'), (WH['s5'], 'kit'), (WH['s8'], 'or'), (WH['s11'], 'ward'), (WH['s11b'], 'or')]
for f, where in OR1:
    {'or': lie_or, 'ward': lie_ward, 'kit': stand_k}[where](f)
const_interp(MR)
# legs / arms per placement
def legs_or(f): key_pose(MRIG, f, {'LeftUpLeg': (0, 0, 0), 'RightUpLeg': (0, 0, 0), 'LeftLeg': (-6, 0, 0), 'RightLeg': (-6, 0, 0), 'LeftFoot': (-20, 0, 0), 'RightFoot': (-20, 0, 0)})
def legs_w(f): key_pose(MRIG, f, {'LeftUpLeg': (24, 0, 0), 'RightUpLeg': (24, 0, 0), 'LeftLeg': (-4, 0, 0), 'RightLeg': (-4, 0, 0), 'LeftFoot': (-14, 0, 0), 'RightFoot': (-14, 0, 0)})
def arms_or(f):
    for s, sg in (('R', -1), ('L', 1)):
        hand_local(IKM, s, f, (-0.03, sg * 0.26, 0.86), (0.05, sg * 0.1, -1.0), (-1, 0, 0), (0.25, sg * 0.60, 1.0))
def arms_w(f, skip=()):
    for s, sg in (('R', -1), ('L', 1)):
        if s in skip: continue
        hand_local(IKM, s, f, (0.08, sg * 0.25, 0.86), (0.15, sg * 0.1, -1), (-1, 0, -0.2), (0.25, sg * 0.6, 1.0))
def relax(rig, f):
    for s in ('R', 'L'): grip(rig, f, s, 'relaxed')

# ---- S1-S2 (1998 OR), asleep
for f in (1, WH['s4'] - 1): legs_or(f); arms_or(f); headk(MRIG, f, 4, 18, 0)
relax(MRIG, 1)
# ---- S4 ward (recovered, young): head turns to camera, grin, thumbs-up with the left hand
f0 = WH['s4']
legs_w(f0); arms_w(f0); headk(MRIG, f0, 4, -6, 0)
for f, p_, y_, t_ in ((f0 + 20, 8, -14, 0), (f0 + 45, 10, -20, 2), (f0 + 70, 6, -12, 0), (f0 + 95, 8, -18, 0)): headk(MRIG, f, p_, y_, t_)
arms_w(f0 + 22, skip=())
hand_local(IKM, 'L', f0 + 40, (0.40, 0.24, 1.12), (0.3, 0.2, 0.9), (0.2, 0.9, 0.0), (0.0, 0.7, 0.95)); grip(MRIG, f0 + 30, 'L', 'relaxed'); grip(MRIG, f0 + 42, 'L', 'thumb')
hand_local(IKM, 'L', f0 + 90, (0.41, 0.25, 1.13), (0.3, 0.2, 0.9), (0.2, 0.9, 0.0), (0.0, 0.7, 0.95)); grip(MRIG, f0 + 100, 'L', 'thumb')
arms_w(WH['s5'] - 1, skip=('L',)); hand_local(IKM, 'L', WH['s5'] - 1, (0.41, 0.25, 1.13), (0.3, 0.2, 0.9), (0.2, 0.9, 0.0), (0.0, 0.7, 0.95))
legs_w(WH['s5'] - 1); grip(MRIG, WH['s5'] - 1, 'L', 'thumb'); grip(MRIG, f0, 'R', 'relaxed'); grip(MRIG, WH['s5'] - 1, 'R', 'relaxed')

# ---- S5-S7 kitchen
fk = WH['s5']
stand_legs(MRIG, fk); stand_legs(MRIG, WH['s8'] - 1)
MUG_POS = V((KIT.x - 0.10, ISL_Y0 - 0.13, ISL_TOP))
def mug_palm(mug_base):                     # right palm on the mug's -X side, mid-height
    return mug_base + V((-0.062, 0.0, 0.052))
FING_MUG = V((0.15, -1.0, 0.0)); PALM_MUG = V((1.0, 0.0, 0.0))
POLE_R = V((-0.25, -0.55, 1.0))             # root space: elbow out/back
G0, G1, G2, G3, G4 = fk + 10, fk + 30, fk + 76, fk + 100, fk + 112          # reach, grab-lift, hold.., set down, release
LIFT = V((KIT.x - 0.14, ISL_Y0 + 0.02, 1.08))           # close to the chest, elbow bent (was a straight-arm hold)
# arms idle on the counter (left hand flat on the top; right hand near the mug)
def left_counter(f, x=0.20, y=-0.36):
    hand_world(IKM, MR, 'L', f, V((KIT.x + x, KIT.y + y, ISL_TOP + 0.012)), V((0.1, -1, 0)), V((0, 0, -1)), V((0.3, 0.6, 1.0)))
left_counter(fk); left_counter(fk + 180)
grip(MRIG, fk, 'L', 'flat'); grip(MRIG, fk, 'R', 'relaxed')
hand_world(IKM, MR, 'R', fk, mug_palm(MUG_POS) + V((-0.04, 0.06, 0.06)), FING_MUG, PALM_MUG, POLE_R)
hand_world(IKM, MR, 'R', G0, mug_palm(MUG_POS), FING_MUG, PALM_MUG, POLE_R); grip(MRIG, G0 - 4, 'R', 'cup'); grip(MRIG, G0, 'R', 'wrap')
hand_world(IKM, MR, 'R', G1, mug_palm(LIFT), FING_MUG, PALM_MUG, POLE_R)
hand_world(IKM, MR, 'R', G1 + 22, mug_palm(LIFT + V((0.0, 0.0, 0.02))), FING_MUG, PALM_MUG, POLE_R)
hand_world(IKM, MR, 'R', G2, mug_palm(LIFT + V((0.01, 0.0, 0.0))), FING_MUG, PALM_MUG, POLE_R)
hand_world(IKM, MR, 'R', G3, mug_palm(MUG_POS), FING_MUG, PALM_MUG, POLE_R); grip(MRIG, G3, 'R', 'wrap')
hand_world(IKM, MR, 'R', G4, mug_palm(MUG_POS), FING_MUG, PALM_MUG, POLE_R); grip(MRIG, G4, 'R', 'wrap'); grip(MRIG, G4 + 6, 'R', 'cup')
hand_world(IKM, MR, 'R', G4 + 10, mug_palm(MUG_POS) + V((-0.03, 0.05, 0.05)), FING_MUG, PALM_MUG, POLE_R); grip(MRIG, G4 + 10, 'R', 'relaxed')
# spine: slight lean in on the reach, upright with the mug, laugh bob
for f, p_, y_, t_, ln in ((fk, 4, 0, 0, 4), (G0, 8, 4, 0, 9), (G1, 2, -4, 0, 2), (G1 + 18, -4, -6, 3, 0), (G1 + 30, 2, 2, -2, 1),
                          (G2, 4, 0, 0, 2), (G3, 10, 4, 0, 9), (G4 + 4, 6, 0, 0, 5)):
    headk(MRIG, f, p_, y_, t_, ln)
# the pat: right flat palm on the belly, two pats, a content look down then up (f ~G4+20 .. s6s)
sc.frame_set(G4 + 24); vl.update()
def belly_pt(rig=MRIG, fwd=0.135, up=0.02):
    sp = rig.matrix_world @ rig.pose.bones[P + 'Spine'].head
    fr = (MR.matrix_world.to_3x3() @ V((1, 0, 0))).normalized()
    return sp + fr * fwd + V((0, 0, up)), fr
PAT0 = G4 + 24
headk(MRIG, PAT0, 14, 0, 0, 3)
for i, f in enumerate((PAT0, PAT0 + 10, PAT0 + 18, PAT0 + 28, PAT0 + 36)):
    sc.frame_set(f); vl.update(); bp_, fr = belly_pt()
    off = 0.06 if i % 2 == 0 else 0.035
    hand_world(IKM, MR, 'R', f, bp_ + fr * off + V((-0.02, 0, 0)), V((1.0, 0, -0.35)), -fr, POLE_R)
    grip(MRIG, f, 'R', 'flat')
headk(MRIG, PAT0 + 40, 6, -4, 0, 1)
# --- S7 at 54: bends at the hips (no kneel), right palm on the belly, left palm on the counter; wince peak on "pains" (f899)
fp = WH['s7'] + 8
set_age(1, 0.0); set_age(WH['s5'], 0.0); set_age(WH['s6s'], 0.0); set_age(WH['s7'], 0.0); set_age(WH['s11b'] - 1, 0.0); set_age(WH['s11b'], 0.0)   # client: MAIN's hair must read dark (only a faint frost at 54)
const_interp(hm.node_tree)
headk(MRIG, WH['s7'], 4, 0, 0, 2); left_counter(WH['s7']); grip(MRIG, WH['s7'], 'L', 'flat')
for f, p_, y_, t_, ln in ((fp + 20, 10, 6, 0, 8), (fp + 50, 16, 4, -4, 22), (899, 8, -2, -4, 26), (920, 12, 4, 2, 24), (945, 6, 0, 0, 22), (WH['s8'] - 1, 8, 0, 0, 22)):
    headk(MRIG, f, p_, y_, t_, ln)
for f in (WH['s7'], fp + 20, fp + 50, 899, 920, 945, WH['s8'] - 1):
    sc.frame_set(f); vl.update(); bp_, fr = belly_pt(fwd=0.15)
    rt_ = (MR.matrix_world.to_3x3() @ V((0, -1, 0))).normalized()
    hand_world(IKM, MR, 'R', f, bp_ + fr * (0.09 if f == WH['s7'] else 0.075) + rt_ * 0.07 + V((0, 0, 0.04)), V((1.0, 0, -0.5)), -fr, V((-0.05, -0.95, 1.05)))
    grip(MRIG, f, 'R', 'flat')
    left_counter(f, x=0.22, y=-0.34)
# ---- S8-S10 (2016 OR) on the table, then S11 ward at 54, then the 1998 loop
for f in (WH['s8'], WH['s11'] - 1): legs_or(f); arms_or(f)
for f, p_, y_ in ((WH['s8'], 6, 10), (1010, 2, -6), (1050, 8, 4), (WH['s10'], 4, 16), (WH['s11'] - 1, 4, 16)): headk(MRIG, f, p_, y_, 0)
relax(MRIG, WH['s8'])
f1 = WH['s11']
legs_w(f1); arms_w(f1); legs_w(WH['s11b'] - 1)
for f, p_, y_, t_ in ((f1, 6, 10, 0), (f1 + 30, 14, 34, 2), (f1 + 80, 16, 38, 2), (f1 + 120, 6, -8, 0), (f1 + 150, 8, -14, 0), (WH['s11b'] - 1, 8, -12, 0)):
    headk(MRIG, f, p_, y_, t_)
relax(MRIG, f1)
# flat right palm onto the belly over the blanket at "54" ... (f1+40 .. f1+120)
for f in (f1 + 40, f1 + 120, WH['s11b'] - 1):
    hand_local(IKM, 'R', f, (0.20, -0.06, 1.05), (0.25, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.2, -0.65, 1.0)); grip(MRIG, f, 'R', 'flat')
for f in (WH['s11b'],):
    legs_or(f); arms_or(f); headk(MRIG, f, 4, 18, 0); relax(MRIG, f)
legs_or(FEND); arms_or(FEND); headk(MRIG, FEND, 4, 20, 0)
# shirt: gown in hospital, mustard at home
shirt(1, GOWN); shirt(WH['s5'], MUSTARD); shirt(WH['s8'], GOWN)
const_interp(bpy.data.materials['Main_Shirt'].node_tree)
OB['Logo_Gown'].hide_render = True; OB['Logo_Gown'].hide_viewport = True

# ---- MAIN face
fbM = [(1, 'sleep', 2), (WH['s4'], 'calm', 2), (WH['s4'] + 18, 'smile', 6), (WH['s4'] + 40, 'grin', 6), (WH['s4'] + 80, 'proud', 8)]
fbM += [(WH['s5'], 'smile', 2), (fk + 30, 'grin', 6)] + talk(fk + 40, fk + 70, moods=('laugh', 'talk_A', 'laugh', 'grin')) + [(fk + 76, 'warm', 6), (PAT0, 'proud', 6)]
fbM += [(WH['s7'], 'neutral', 2), (fp + 20, 'worried', 6), (fp + 50, 'wince', 6), (899, 'squint', 5), (915, 'wince', 6), (945, 'squint', 6)]
fbM += [(WH['s8'], 'worried', 2), (1010, 'neutral', 8), (1040, 'worried', 6), (WH['s10'], 'sleep', 2)]
fbM += [(WH['s11'], 'calm', 2), (WH['s11'] + 30, 'disbelief', 6), (WH['s11'] + 80, 'think', 8), (WH['s11'] + 120, 'wince_smile', 8), (WH['s11'] + 150, 'halfsmile', 8)]
fbM += [(WH['s11b'], 'sleep', 2)]
face_beats(MBODY, fbM, FEND)
CL = [(1, 1.0), (WH['s4'] - 1, 1.0), (WH['s4'], 0.0), (WH['s10'] - 1, 0.0), (WH['s10'], 1.0), (WH['s11'] - 1, 1.0), (WH['s11'], 0.0),
      (WH['s11b'] - 1, 0.0), (WH['s11b'], 1.0), (FEND, 1.0)]
eyelid(MBODY, ['blink_L', 'blink_R'], CL)
kbM = MBODY.data.shape_keys.key_blocks
for fc in iter_fcurves(MBODY.data.shape_keys.animation_data.action):
    if 'blink' in fc.data_path:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# open-eye blinks (inserted after the CONSTANT lids)
def blink_at(f):
    for k in ('blink_L', 'blink_R'):
        for ff, v in ((f - 1, 0.0), (f + 3, 1.0), (f + 5, 1.0), (f + 10, 0.0)):
            kbM[k].value = v; kbM[k].keyframe_insert('value', frame=ff)
for f in (WH['s4'] + 60, fk + 20, fk + 95, PAT0 + 45, WH['s7'] + 30, 960, 1030, WH['s11'] + 60, WH['s11'] + 140):
    blink_at(f)

# ------------------------------------------------------------------ SECOND: 1998 lead (stitches), 2016 assistant
SX = 0.60
stand(SR, 1, SX, INC_Y, 180)
stand(SR, WH['s3'], 1.47, 2.42, 180)                 # off to the gantry side (not in shot) during the slice / ward / kitchen
stand(SR, WH['s10'], SX, INC_Y + 0.02, 180)
stand(SR, WH['s11'], 1.47, 2.42, 180)
stand(SR, WH['s11b'], SX, INC_Y, 180)
const_interp(SR)
for f in (1, WH['s3'], WH['s10'], WH['s11b'], FEND): stand_legs(SRIG, f)
# S1 stitch: right hand pinches the thread above the last stitch and pulls it taut up and out (f1-60), lets go (f70),
# straightens, both open palms up "done" (f216-250), relaxes
def stitch_anim(f0, done=True):
    ls = LAST_ST.location
    seq = [(f0, ls + V((0.07, 0.0, 0.13)), 'cup'), (f0 + 25, ls + V((0.10, 0.02, 0.17)), 'cup'), (f0 + 50, ls + V((0.13, 0.03, 0.22)), 'cup'),
           (f0 + 62, ls + V((0.13, 0.03, 0.22)), 'cup')]
    for f, pc, g in seq:
        hand_world(IKS, SR, 'R', f, pc, V((-0.8, 0.2, -0.5)), V((0.0, -0.3, -1.0)), V((SX + 0.2, INC_Y - 0.7, 1.1)))
        grip(SRIG, f, 'R', g)
    for f in (f0 + 82, f0 + 140):                      # then rests flat on the drape, clear of the field (no hand left hanging)
        hand_world(IKS, SR, 'R', f, V((0.20, INC_Y - 0.24, PZ + 0.0)), V((-0.9, -0.3, 0)), V((0, 0, -1)), V((SX + 0.2, INC_Y - 0.7, 1.1)))
        grip(SRIG, f, 'R', 'flat')
    # left hand rests on the drape edge beside the field (flat), clear of the patient's body midline
    for f in (f0, f0 + 120):
        hand_world(IKS, SR, 'L', f, V((0.20, INC_Y + 0.27, PZ + 0.0)), V((-0.9, 0.3, 0)), V((0, 0, -1)), V((SX + 0.2, INC_Y + 0.7, 1.1)))
        grip(SRIG, f, 'L', 'flat')
    for f, p_, y_, t_, ln in ((f0, 30, 0, 0, 24), (f0 + 40, 26, 6, 0, 20), (f0 + 75, 18, 0, 0, 14), (f0 + 120, 22, -6, 0, 18)):
        headk(SRIG, f, p_, y_, t_, ln)
    # thread end follows the pinch: bake the B empty to the right index tip
    for f in range(f0, f0 + 63, 2):
        sc.frame_set(f); vl.update()
        tip = SRIG.matrix_world @ SRIG.pose.bones[P + 'RightHandIndex4'].head if (P + 'RightHandIndex4') in SRIG.pose.bones else SRIG.matrix_world @ SRIG.pose.bones[P + 'RightHandIndex3'].tail
        thb = SRIG.matrix_world @ SRIG.pose.bones[P + 'RightHandThumb4'].head if (P + 'RightHandThumb4') in SRIG.pose.bones else tip
        TH_B.location = tip; TH_B.keyframe_insert('location', frame=f)
stitch_anim(1)
f2 = 216
for f, g in ((f2, 'relaxed'), (f2 + 12, 'open'), (f2 + 40, 'open'), (f2 + 54, 'relaxed')):
    for s, sg in (('R', -1), ('L', 1)):
        if f in (f2 + 12, f2 + 40):
            hand_local(IKS, s, f, (0.30, sg * 0.26, 1.10), (0.6, sg * 0.25, 0.6), (0, sg * -0.2, 1.0) if s == 'L' else (0, 0.2, 1.0), (-0.3, sg * 0.6, 1.0))
        grip(SRIG, f, s, g)
hand_world(IKS, SR, 'L', f2, V((0.20, INC_Y + 0.27, PZ + 0.0)), V((-0.9, 0.3, 0)), V((0, 0, -1)), V((SX + 0.2, INC_Y + 0.7, 1.1)))
stand_arms(IKS, f2 + 60)
headk(SRIG, f2, 18, 0, 0, 12); headk(SRIG, f2 + 14, 4, 10, 0, 0); headk(SRIG, f2 + 40, 6, -8, 0, 0); headk(SRIG, f2 + 60, 8, 0, 0, 0)
stand_arms(IKS, WH['s3']); headk(SRIG, WH['s3'], 4, 0, 0, 0)
# S10 assisting: hands at the right edge of the field, small working motions (fast-forward feel)
f10 = WH['s10']
for i, f in enumerate(range(f10, 1477, 7)):
    j = 0.018 * math.sin(i * 1.7); k_ = 0.015 * math.cos(i * 2.3)
    hand_world(IKS, SR, 'R', f, V((0.085 + j, INC_Y - 0.07 + k_, PZ + 0.035)), V((-0.85, 0.1, -0.5)), V((0.1, 0, -1)), V((SX + 0.2, INC_Y - 0.7, 1.1)))
    hand_world(IKS, SR, 'L', f, V((0.09 - k_, INC_Y + 0.10 + j, PZ + 0.03)), V((-0.85, -0.1, -0.5)), V((0.1, 0, -1)), V((SX + 0.2, INC_Y + 0.7, 1.1)))
    headk(SRIG, f, 28 + 4 * math.sin(i), 6 * math.sin(i * 0.7), 0, 22)
grip(SRIG, f10, 'R', 'pinch'); grip(SRIG, f10, 'L', 'pinch')
stand_arms(IKS, WH['s11']); headk(SRIG, WH['s11'], 4, 0, 0, 0); relax(SRIG, WH['s11'])
stitch_anim(WH['s11b'])
stand_arms(IKS, FEND - 30)
fbS = [(1, 'focus', 2), (60, 'squint', 6), (f2 + 10, 'halfsmile', 6), (f2 + 40, 'relief', 8), (WH['s10'], 'focus', 2), (WH['s11b'], 'focus', 2), (WH['s11b'] + 60, 'squint', 6)]
face_beats(SBODY, fbS, FEND, cap={'vis_A': 0.5, 'vis_O': 0.5, 'surprised': 0.5})
blinks(SBODY, [90, 180, 260, 1330, 1420, 1720, 1810])

# ------------------------------------------------------------------ OLDER: 2016 lead surgeon (monitor, surgery, the dish)
OMX = (0.38, 1.42, -48)
stand(OR_, 1, 1.9, 3.2, 180)                          # out of the room corner (hidden)
stand(OR_, WH['s8'], *OMX)
stand(OR_, WH['s10'], -0.60, 0.08, 0)
stand(OR_, WH['s11'], 1.9, 3.2, 180)
const_interp(OR_)
for f in (1, WH['s8'], WH['s10'], WH['s11'], FEND): stand_legs(ORIG, f); stand_arms(IKO, f)
relax(ORIG, 1)
# S9 reaction at the monitor: leans in, brows up, glasses glint; right hand points at the screen (no contact)
for f, p_, y_, t_, ln in ((WH['s8'], -4, 0, 0, 0), (1040, -6, 4, 0, 2), (1057, -10, 0, 0, 8), (1075, -8, -4, 2, 10), (1100, -12, 0, 0, 12), (WH['s9s'], -10, 0, 0, 10)):
    headk(ORIG, f, p_, y_, t_, ln)
hand_local(IKO, 'R', 1090, (0.36, -0.14, 1.30), (1, 0, 0.25), (0, 0.4, -1), (0.0, -0.6, 1.2)); grip(ORIG, 1084, 'R', 'relaxed'); grip(ORIG, 1092, 'R', 'point')
hand_local(IKO, 'R', 1130, (0.38, -0.13, 1.31), (1, 0, 0.25), (0, 0.4, -1), (0.0, -0.6, 1.2)); grip(ORIG, 1130, 'R', 'point')
stand_arms(IKO, WH['s9s'] + 4)
# S10 surgery: hands at the left edge of the field, quick working motions; f1418 turns right, lowers piece B into the dish (f1440)
DROP = 1440
for i, f in enumerate(range(WH['s10'], 1400, 7)):
    j = 0.02 * math.sin(i * 1.3); k_ = 0.016 * math.cos(i * 2.1)
    hand_world(IKO, OR_, 'R', f, V((-0.10 - j, INC_Y - 0.13 + k_, PZ + 0.035)), V((0.85, -0.1, -0.5)), V((-0.1, 0, -1)), V((-1.0, -0.6, 1.1)))
    hand_world(IKO, OR_, 'L', f, V((-0.10 + k_, INC_Y + 0.14 - j, PZ + 0.03)), V((0.85, 0.1, -0.5)), V((-0.1, 0, -1)), V((-1.0, 1.0, 1.1)))
    headk(ORIG, f, 30 + 3 * math.sin(i * 0.9), 5 * math.sin(i * 0.6), 0, 22)
grip(ORIG, WH['s10'], 'R', 'pinch'); grip(ORIG, WH['s10'], 'L', 'pinch')
# the piece in the pinch: hand-held copy rides on the right hand (Child Of the hand bone) from f1400, swaps into the dish at DROP
DP_IN = DPB.matrix_world.copy()
hold_pc = DP_IN.translation + V((0.0, 0.0, 0.13))
pc_lift = V((-0.38, -0.16, PZ + 0.10))
hand_world(IKO, OR_, 'R', 1400, pc_lift, V((0.6, -0.6, -0.6)), V((0, -0.2, -1)), V((-1.0, -0.6, 1.1)))
hand_world(IKO, OR_, 'R', 1420, hold_pc + V((0.0, 0.0, 0.0)), V((0.5, -0.7, -0.6)), V((0, -0.2, -1)), V((-1.0, -0.8, 1.1)))
hand_world(IKO, OR_, 'R', DROP, DP_IN.translation + V((0.0, 0.0, 0.065)), V((0.5, -0.7, -0.6)), V((0, -0.2, -1)), V((-1.0, -0.8, 1.1)))
hand_world(IKO, OR_, 'R', DROP + 14, DP_IN.translation + V((0.02, 0.03, 0.10)), V((0.5, -0.7, -0.6)), V((0, -0.2, -1)), V((-1.0, -0.8, 1.1)))
grip(ORIG, 1400, 'R', 'pinch'); grip(ORIG, DROP, 'R', 'pinch'); grip(ORIG, DROP + 8, 'R', 'relaxed')
hand_world(IKO, OR_, 'L', 1400, V((-0.13, INC_Y + 0.06, PZ + 0.015)), V((0.9, 0.0, -0.2)), V((0, 0, -1)), V((-1.0, 0.8, 1.1))); grip(ORIG, 1400, 'L', 'flat')
for f, p_, y_, t_, ln in ((1400, 24, -10, 0, 18), (1420, 26, -40, 0, 20), (DROP, 28, -42, 0, 22), (DROP + 20, 10, -30, 0, 10), (1476, 4, -20, 0, 4)):
    headk(ORIG, f, p_, y_, t_, ln)
stand_arms(IKO, WH['s11'])
fbO = [(WH['s8'], 'focus', 2), (1057, 'surprise', 5), (1080, 'disbelief', 6), (1110, 'stern', 8), (WH['s10'], 'focus', 2), (DROP + 10, 'relief', 8)]
face_beats(OBODY, fbO, FEND)
blinks(OBODY, [1020, 1120, 1350, 1460], keys=('blink_R', 'blink_L'))
# hand-held piece B: parent to the hand bone at its frame-1420 world pose (fingers pinch the ring end)
sc.frame_set(1420); vl.update()
HPB.parent = ORIG; HPB.parent_type = 'BONE'; HPB.parent_bone = P + 'RightHand'; vl.update()
hb = ORIG.pose.bones[P + 'RightHand']
tipw = ORIG.matrix_world @ hb.tail
R_in = DP_IN.to_3x3()
want = Matrix.Translation(tipw + V((0.0, 0.0, -0.012)) - R_in @ (V((0.022, -0.145, 0.0)) * RSC)) @ R_in.to_4x4()
HPB.matrix_world = want
vl.update(); print('HPB', HPB.matrix_world.translation, 'tip', tipw, 'scale', HPB.matrix_world.to_scale())
# then the dish copy is placed exactly where the hand copy is at DROP (no pop at the swap)
sc.frame_set(DROP); vl.update()
DPB.matrix_world = HPB.matrix_world.copy()
DPB.location.z = DISH.location.z + 0.007
vl.update()

# ------------------------------------------------------------------ visibility (characters, OR dressing per era)
vis_char('Older', [], [(WH['s8'], WH['s11'] - 1)])
show_ranges(OB['O_Mask'], [(WH['s10'], WH['s11'] - 1)], FEND)
vis_char('Second', ['S_Mask', 'S_ScrubCap'], [(1, WH['s3'] - 1), (WH['s10'], WH['s11'] - 1), (WH['s11b'], FEND)])
OR_DRAPED = [(1, WH['s3'] - 1), (WH['ins'], WH['s4'] - 1), (WH['s10'], WH['s11'] - 1), (WH['s11b'], FEND)]
for o in (DR, FLD, INC): show_ranges(o, OR_DRAPED, FEND)
for st_ in STITCH: show_ranges(st_, [(1, WH['s3'] - 1), (WH['ins'], WH['s4'] - 1), (WH['s11b'], FEND)], FEND)
for o in (TH,): show_ranges(o, [(1, 62), (WH['s11b'], WH['s11b'] + 62)], FEND)
TH_A.location = LAST_ST.location.copy()
vis(MUG, [(1, G0), (G4 + 1, FEND)]); vis(MUG_H, [(G0 + 1, G4)])
vis(TCL, [(WH['s11b'], FEND)])
vis(SCL, [(WH['s3'], WH['s4'] - 1)]); vis(SCB, [(WH['s6s'], WH['s7'] - 1), (WH['s9s'], WH['s10'] - 1)])
vis(DPA, [(WH['s10'], WH['s11'] - 1)]); vis(DPB, [(DROP + 1, WH['s11'] - 1)]); vis(HPB, [(1400, DROP)])
show_ranges(CRK, [(WH['s6s'], WH['s7'] - 1), (WH['s9s'], WH['s10'] - 1)], FEND)
for o in ('DishPieceA_H', 'DishPieceB_J', 'HandPieceB_J'):
    OB[o].hide_render = True; OB[o].hide_viewport = True
    if OB[o].animation_data: OB[o].animation_data_clear()
    OB[o].hide_render = True; OB[o].hide_viewport = True
show_ranges(DISH, [(WH['s10'], WH['s11'] - 1)], FEND)
# mug: static copy where the hand copy sits at the grab (hand pose solved first)
sc.frame_set(G0); vl.update()
MUG_H.parent = MRIG; MUG_H.parent_type = 'BONE'; MUG_H.parent_bone = P + 'RightHand'; vl.update()
MUG_H.matrix_world = Matrix.Translation(MUG_POS)
MUG.matrix_world = Matrix.Translation(MUG_POS)
# gantry: parked behind the head; rolls over the abdomen on "scanned" (f985-1040), back by f1300 (off camera)
GN = OB['Gantry']
for f, y in ((1, 2.55), (982, 2.55), (1040, 0.40), (1150, 0.40), (1290, 2.55)):
    GN.location.y = y; GN.keyframe_insert('location', frame=f)
LZ = OB.get('Gantry_LaserLine')
if LZ: show_ranges(LZ, [(985, 1075)], FEND)
