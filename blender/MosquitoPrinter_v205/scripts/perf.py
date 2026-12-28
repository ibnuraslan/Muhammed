# exec'd from film.py: MAIN's performance (stances, body FK, IK hands, grips, face, blinks, idle life).
# Rig faces +X at yaw 0; yaw 90 = facing +Y (toward the bench). Head axes: +X pitch down, +Y turn to his right, +Z tilt left.
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]
STANCES = []
def stance(f, x, y, yaw): STANCES.append((f, x, y, 0.0, yaw))
def stance_at(f):
    s = [x for x in sorted(STANCES) if x[0] <= f]; s = s[-1] if s else sorted(STANCES)[0]
    return s[1], s[2], s[3], s[4]
def W(f, lx, ly, lz):
    x, y, z, yaw = stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
def WD(f, d): return yawM(stance_at(f)[3]) @ V(d)

MIC_Y = FRONT - 0.15
stance(1, -0.85, -0.35, -90)          # 1b: forearm, facing the camera side (-Y)
stance(120, -1.62, MIC_Y, 90)          # S3 at the microscope (v205: from 120)
stance(700, -1.15, -0.02, -90)         # 5c: back to the bench, facing the room
stance(1100, 1.32, FRONT - 0.30, 180)  # 8b right of the micro-printer, facing -X: printer front-right of him
stance(1600, -0.95, FRONT - 0.20, 90)  # 11b at the monitor
stance(1990, 1.32, FRONT - 0.30, 180)  # 13 same mark: leans toward the nozzle, then turns to camera
# v205 reaction beats (director audit: max 2 s without a character): MAIN at the monitor (MF beats) / at the scope while she reacts
for f0, f1 in ((445, 496), (946, 995), (1341, 1380), (1541, 1590)): stance(f0, -0.95, FRONT - 0.20, 90)
for f0 in (497, 591): stance(f0, -1.62, MIC_Y, 90)
stance(996, -1.15, -0.02, -90)
for f0 in (1441, 1811, 1991): stance(f0, -1.62, MIC_Y, 90)
stance(1476, -0.95, FRONT - 0.20, 90); stance(1871, -0.95, FRONT - 0.20, 90); stance(2041, 1.32, FRONT - 0.30, 180)
for (f, x, y, z, yaw) in sorted(STANCES):
    GROOT.location = (x, y, z); GROOT.rotation_euler = (0, 0, math.radians(yaw))
    GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
set_interp(GROOT, 'CONSTANT')

BPOSE = {}
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}

def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def pole(side, f, kind='low'):
    sg = -1 if side == 'R' else 1
    if kind == 'low': return W(f, -0.35, sg * 0.75, 0.85)
    if kind == 'out': return W(f, 0.1, sg * 1.0, 1.2)
    if kind == 'front': return W(f, 0.6, sg * 0.6, 1.0)
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); key_ik(IKT, side, f, wrist_for(palm_c, M, side), eul(M), pole(side, f, pk), infl)
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)

FACE = []
def fb(f, name, ramp=8): FACE.append((f, name, ramp))
EXPR.update({
    'curious': {'brows_up': 0.6, 'eyes_wide': 0.25, 'vis_M': 0.2}, 'peer': {'brows_down': 0.5, 'smile_L': 0.2},
    'wonder_c': {'brows_up': 0.65, 'eyes_wide': 0.4, 'vis_M': 0.15},    # v204: closed-mouth wonder (director: open mouth deformed in the 13b close-up)
    'wonder': {'surprised': 0.7, 'brows_up': 0.6, 'eyes_wide': 0.4, 'vis_O': 0.25},
    'wonder_peak': {'surprised': 1.25, 'eyes_wide': 0.7, 'brows_up': 0.7, 'vis_O': 0.4},
    'disappoint': {'sad': 0.8, 'brows_sad': 0.8, 'frown': 0.5}, 'disappoint_peak': {'sad': 1.25, 'brows_sad': 1.0, 'frown': 0.7, 'vis_O': 0.15},
    'idea': {'brows_up': 0.8, 'smile': 0.5, 'eyes_wide': 0.3}, 'grin': {'happy': 1.0, 'smile': 0.4, 'brows_up': 0.75},
    'proud': {'happy': 0.95, 'brows_up': 0.8, 'smile': 0.3}, 'proud_peak': {'happy': 1.3, 'brows_up': 0.9, 'eyes_wide': 0.25}, 'halfsmile': {'smile': 0.45, 'brows_up': 0.6},
    'grin_peak': {'happy': 1.35, 'brows_up': 0.9, 'eyes_wide': 0.2},
    'ouch': {'brows_down': 0.6, 'brows_sad': 0.4, 'vis_E': 0.35, 'eyes_wide': 0.3}, 'sad': {'sad': 0.8, 'brows_sad': 0.5},
})

# idle micro-life: noise on the spine/neck/head quaternions (small, slow)
def idle_noise():
    ad = RIGO.animation_data
    for fc in iter_fcurves(ad.action):
        for bn, amp in (('Spine2', 0.006), ('Neck', 0.008), ('Head', 0.010)):
            if fc.data_path == f'pose.bones["mixamorig:{bn}"].rotation_quaternion' and fc.array_index in (1, 2, 3):
                m = fc.modifiers.new('NOISE'); m.scale = 70 + 13 * fc.array_index; m.strength = amp * 2; m.phase = hash(bn) % 97 + fc.array_index * 11

# ================================================================== 1b (41-64): looks down at the mosquito on his raised left forearm
body(1, 6, 30, -8, 4); body(41, 6, 30, -8, 4); body(44, 7, 34, -10, 6); body(52, 8, 38, -6, 4); body(58, 10, 40, -4, 2); body(64, 10, 40, -4, 2)
ARM_PALM = lambda f: W(f, 0.40, 0.10, 1.30)
for f in (1, 41, 64):
    hand('L', f, ARM_PALM(f) + V((0, 0, 0.004 if f == 64 else 0)), WD(f, (0.28, -0.96, 0.02)), V((0, 0, 1)), 1.0, 'low')
grip(RIGO, 1, 'L', 'relaxed'); rest('R', 1)
fb(1, 'curious', 4); fb(44, 'peer', 6); fb(52, 'curious', 6); fb(58, 'squint', 6)
# ================================================================== S2 (65-155): off camera; arms rest (hands not shown)
rest('L', 70); rest('R', 70)
# ================================================================== S3 (156-340) at the microscope
body(150, 30, 34, 0); body(156, 30, 34, 0); body(160, 26, 20, 0, 2)       # head comes up off the eyepieces
body(173, 12, 2, -4, 3); body(182, 9, -2, -10, 0); body(188, 8, 0, -14, -2)   # leans back, head turns slightly toward camera
body(205, 8, 4, -12, -3); body(215, 8, 4, -12, -2); body(216, 8, 4, -12, -2); body(228, 10, 6, 34, -2); body(230, 16, 6, 36, 0); body(244, 18, 4, 38, 2)
body(262, 16, 6, 34, 0); body(290, 12, 2, 20, 0); body(300, 8, -2, -28, -3); body(318, 8, 6, -30, 2); body(325, 8, -4, -30, 0); body(340, 8, 2, -28, 0)
grip(RIGO, 150, 'R', 'relaxed'); grip(RIGO, 150, 'L', 'relaxed')
# hands rest on the bench edge while at the microscope (palms down)
for side, ly in (('R', -0.20), ('L', 0.20)):
    hand(side, 150, W(150, 0.33, ly, TOP + 0.012), WD(150, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
    hand(side, 186, W(186, 0.31, ly, TOP + 0.012), WD(186, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
grip(RIGO, 150, 'R', 'flat'); grip(RIGO, 150, 'L', 'flat')
# point at the screen (right hand), no contact, 238-276
SCR_C = V(sc['SCREEN_C'])
def point_at(side, f, target, dist=0.42, infl=1.0):
    sh = W(f, 0.05, -0.19 if side == 'R' else 0.19, 1.42)
    d = (target - sh).normalized(); pc = sh + d * dist
    hand(side, f, pc, d, V((0, 0, -1)) if side == 'R' else V((0, 0, -1)), infl, 'out')
hand('R', 232, W(232, 0.31, -0.20, TOP + 0.012), WD(232, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')   # WOMAN points; he leans in on both palms
hand('R', 286, W(286, 0.31, -0.20, TOP + 0.012), WD(286, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
fb(150, 'focus', 4); fb(160, 'curious', 6); fb(173, 'wonder', 6); fb(182, 'curious', 6); fb(196, 'wonder', 8); fb(212, 'aha', 8)
fb(230, 'curious', 6); fb(244, 'idea', 6); fb(252, 'wonder_peak', 6); fb(276, 'knowing', 8); fb(300, 'halfsmile', 8); fb(318, 'grin', 6); fb(332, 'knowing', 8)
# ================================================================== 5c (761-822): high-angle MS, back to the bench: head drops, shake, palms-up shrug
body(700, 4, 6, 0); body(761, 4, 6, 0); body(766, 6, 26, 0, 0); body(772, 6, 28, -10, 2); body(780, 6, 24, 10, -2)
body(788, 5, 20, -10, 3); body(796, 5, 18, 8, -2); body(805, 4, 10, -4, 6); body(822, 4, 8, 0, 4)
rest('R', 700); rest('L', 700)
for side, sg in (('R', -1), ('L', 1)):
    hand(side, 761, W(761, 0.10, sg * 0.24, 0.86), WD(761, (0.3, 0, -1)), WD(761, (0, -sg, 0)), 0.0, 'low')
    hand(side, 774, W(774, 0.30, sg * 0.30, 0.98), WD(774, (0.85, sg * 0.45, 0.1)), V((0, 0, 1)), 1.0, 'low')
    hand(side, 780, W(780, 0.32, sg * 0.34, 1.02), WD(780, (0.8, sg * 0.55, 0.12)), V((0, 0, 1)), 1.0, 'low')
    hand(side, 800, W(800, 0.30, sg * 0.32, 1.00), WD(800, (0.82, sg * 0.5, 0.1)), V((0, 0, 1)), 1.0, 'low')
    hand(side, 816, W(816, 0.16, sg * 0.26, 0.90), WD(816, (0.4, sg * 0.2, -0.8)), WD(816, (0, -sg, 0)), 0.35, 'low')
grip(RIGO, 770, 'R', 'flat'); grip(RIGO, 770, 'L', 'flat'); grip(RIGO, 818, 'R', 'relaxed'); grip(RIGO, 818, 'L', 'relaxed')
fb(700, 'neutral', 4); fb(761, 'disappoint', 5); fb(772, 'disappoint_peak', 6); fb(790, 'sad', 8); fb(805, 'ouch', 8); fb(816, 'disappoint', 6)
rest('R', 830); rest('L', 830)
# ================================================================== 8b (1136-1230): presents the finished printer (front-right of him) with his right palm, turns to camera
body(1100, 4, 6, 20); body(1136, 4, 10, 30, 0); body(1140, 6, 14, 36, -2); body(1158, 6, 16, 38, -3); body(1170, 5, 8, 24, 0)
body(1180, 3, 0, -30, 2); body(1196, 3, -4, -40, 3); body(1212, 4, 6, -32, 0); body(1230, 4, 2, -36, 0)
PR_C = MP0 + V((0.13, -0.04, 0.22))
def present(side, f, infl=1.0):
    sg = 1 if side == 'L' else -1
    sh = W(f, 0.05, sg * 0.19, 1.40); d = (PR_C - sh); d.z = 0; d = d.normalized()
    pc = sh + d * 0.37 + V((0, 0, -0.20))
    hand(side, f, pc, (d + V((0, 0, 0.05))).normalized(), V((0, 0, 1)), infl, 'out')
hand('R', 1136, W(1136, 0.12, -0.24, 0.90), WD(1136, (0.2, -0.1, -1)), WD(1136, (0, 1, 0)), 0.0)
present('R', 1144); present('R', 1176)
hand('R', 1186, W(1186, 0.22, -0.30, 1.10), WD(1186, (0.3, -0.2, -1)), WD(1186, (0, 1, 0)), 1.0, 'out')
hand('R', 1198, W(1198, 0.14, -0.26, 0.92), WD(1198, (0.2, -0.1, -1)), WD(1198, (0, 1, 0)), 0.0)
grip(RIGO, 1138, 'R', 'flat'); grip(RIGO, 1196, 'R', 'relaxed'); rest('L', 1100)
fb(1100, 'halfsmile', 4); fb(1140, 'proud', 6); fb(1158, 'grin', 8); fb(1180, 'knowing', 6); fb(1200, 'proud_peak', 6); fb(1220, 'grin', 8)
rest('R', 1240)
# ================================================================== 11b (1661-1740): at the monitor: lean in, tilt, point, nod
body(1600, 6, 8, 0); body(1661, 6, 8, 2); body(1668, 14, 12, 4, 0); body(1682, 16, 10, 0, 6); body(1700, 16, 8, -2, 8)
body(1712, 15, 10, 2, 0); body(1722, 14, 16, 0, 0); body(1730, 14, 4, 0, 0); body(1740, 12, 10, 2, 0)
for side, ly in (('L', 0.20),):
    hand(side, 1661, W(1661, 0.38, ly, TOP + 0.012), WD(1661, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
    hand(side, 1740, W(1740, 0.40, ly, TOP + 0.012), WD(1740, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
grip(RIGO, 1661, 'L', 'flat')
hand('R', 1661, W(1661, 0.38, -0.20, TOP + 0.012), WD(1661, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
hand('R', 1704, W(1704, 0.36, -0.20, TOP + 0.012), WD(1704, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
hand('R', 1740, W(1740, 0.38, -0.20, TOP + 0.012), WD(1740, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
grip(RIGO, 1661, 'R', 'flat')
fb(1600, 'curious', 4); fb(1661, 'curious', 4); fb(1668, 'wonder', 6); fb(1682, 'wonder_peak', 6); fb(1700, 'idea', 6); fb(1712, 'grin', 6); fb(1730, 'proud', 6)
rest('R', 1760); rest('L', 1760)
# ================================================================== 13 (1995-2190): leaning toward the nozzle, straightens (2076-2086), turns to camera, presents (right palm), nods
body(1990, 22, 30, 34, 0); body(2070, 22, 30, 34, 0); body(2076, 14, 14, 20, 2); body(2084, 6, 2, -10, 0); body(2094, 5, 0, -30, -2)
body(2100, 4, -2, -38, -3); body(2112, 4, 0, -40, -2); body(2126, 4, 4, -36, 3); body(2140, 4, -4, -38, 0); body(2150, 4, 8, -36, 0); body(2160, 4, -2, -38, 2); body(2190, 4, 2, -36, 0); body(2204, 5, 6, -34, 2); body(2220, 4, 0, -36, 0)    # v205: a small nod to the end
rest('L', 1990); rest('R', 1990)
hand('R', 2096, W(2096, 0.12, -0.24, 0.90), WD(2096, (0.2, -0.1, -1)), WD(2096, (0, 1, 0)), 0.0)
hand('R', 2102, W(2102, 0.22, -0.30, 1.14), WD(2102, (0.4, -0.3, -0.8)), WD(2102, (0, 1, 0)), 1.0, 'out')
present('R', 2108); present('R', 2160); present('R', 2190); present('R', 2220)
grip(RIGO, 1990, 'R', 'relaxed'); grip(RIGO, 2102, 'R', 'flat')
fb(1990, 'focus', 4); fb(2070, 'curious', 6); fb(2078, 'wonder_c', 6); fb(2088, 'wonder_c', 6); fb(2100, 'grin', 6); fb(2112, 'proud_peak', 6)
fb(2130, 'proud', 8); fb(2150, 'grin_peak', 6); fb(2170, 'warm', 8)

# ================================================================== key everything
for f in sorted(BPOSE): key_pose(RIGO, f, BPOSE[f])
face_beats(BODY, FACE, FEND)
BL = [12, 48, 166, 214, 262, 306, 336, 776, 812, 1150, 1188, 1222, 1676, 1720, 2010, 2066, 2098, 2142, 2180]
blinks(BODY, BL)
idle_noise()
# the hook mosquito at real scale (x3 for readability) sits on his left forearm in 1b: linked copies of the SKIN-stage bug
MQ_SRC = OB['MQ_Skin']
MQ_DARK = bpy.data.materials['MQ_Body'].copy(); MQ_DARK.name = 'MQ_BodyDark'
for n_ in MQ_DARK.node_tree.nodes:
    if n_.type == 'MIX' and n_.data_type == 'RGBA' and abs(n_.inputs[7].default_value[0] - srgb('#ECEBE6')[0]) < 0.01:
        n_.inputs[7].default_value = (*srgb('#8C8984'), 1)
MQ_WING_DIM = bpy.data.materials['MQ_Wing'].copy(); MQ_WING_DIM.name = 'MQ_WingDim'
MQ_WING_DIM.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.12
MQ_ARM = OB.new('MQ_Arm', None); C_CH.objects.link(MQ_ARM)
for o in MQ_SRC.children_recursive:
    if o.type != 'MESH' or o.hide_render: continue
    n = OB.new(o.name + '_arm', o.data.copy()); C_CH.objects.link(n)
    for i_, m_ in enumerate(n.data.materials):     # darker copy so the tiny bug reads as a mosquito, not a white comb
        if m_ and m_.name == 'MQ_Body': n.data.materials[i_] = MQ_DARK
        if m_ and m_.name == 'MQ_Wing': n.data.materials[i_] = MQ_WING_DIM
    n.matrix_world = MQ_SRC.matrix_world.inverted() @ o.matrix_world
    n.parent = MQ_ARM
sc.frame_set(52); vl.update()
fa = RIGO.pose.bones['mixamorig:LeftForeArm']
p0 = RIGO.matrix_world @ fa.head; p1 = RIGO.matrix_world @ fa.tail
mid = p0.lerp(p1, 0.55)
for o in MQ_ARM.children: o.hide_set(True)
dg_ = bpy.context.evaluated_depsgraph_get()
h_ = sc.ray_cast(dg_, mid + V((0, 0, 0.3)), V((0, 0, -1)))
surf = h_[1] if h_[0] else mid + V((0, 0, 0.035))
print('ARM ray', h_[0], h_[4].name if h_[0] else None, surf)
for o in MQ_ARM.children: o.hide_set(False)
spot = surf + V((0, 0, 2.55 * 0.0055))
MQ_ARM.location = spot; MQ_ARM.scale = (0.0055,) * 3; MQ_ARM.rotation_euler = (0, 0, math.radians(-60))
vl.update()
mw = MQ_ARM.matrix_world.copy()
MQ_ARM.parent = RIGO; MQ_ARM.parent_type = 'BONE'; MQ_ARM.parent_bone = 'mixamorig:LeftForeArm'
vl.update(); MQ_ARM.matrix_world = mw
show_ranges(MQ_ARM, [(1, 70)])
for o in MQ_ARM.children: show_ranges(o, [(1, 70)])
# v204 (director): in the 13b profile close-up (f2076-2099) the add-on teeth meshes poke out below the moustache; the mouth
# is closed there, so the teeth, tongue and dark mouth bag are hidden for that shot only (every other shot unchanged)
for _n in ('Main_TeethUpper', 'Main_TeethLower', 'Main_Tongue', 'Main_MouthBag'):
    show_ranges(bpy.data.objects[_n], [(1, 290), (300, 2075), (2100, 2600)])    # also f291-299: the 3b close-up opens on a profile that shows them
# ---- v205 reaction beats: body, hands on the bench, face
def mon_beat(f0, f1, faces):
    m = (f0 + f1) // 2
    body(f0, 12, 10, 2, 0); body(m, 15, 12, -2, 4); body(f1, 13, 8, 2, 0)
    for side, ly in (('R', -0.20), ('L', 0.20)):
        for f in (f0, f1): hand(side, f, W(f, 0.38, ly, TOP + 0.012), WD(f, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
        grip(RIGO, f0, side, 'flat')
    for f, nm in faces: fb(f, nm, 6)
def mic_hold(f0, f1):
    body(f0, 8, 4, 0, 0); body(f1, 8, 6, 2, 0)
    for side, ly in (('R', -0.20), ('L', 0.20)):
        for f in (f0, f1): hand(side, f, W(f, 0.33, ly, TOP + 0.012), WD(f, (1, 0, -0.05)), V((0, 0, -1)), 1.0, 'low')
        grip(RIGO, f0, side, 'flat')
    fb(f0, 'focus', 4)
mon_beat(445, 496, ((445, 'curious'), (462, 'wonder_c'), (484, 'idea')))
mon_beat(946, 995, ((946, 'concentrate'), (968, 'curious'), (986, 'halfsmile')))
mon_beat(1341, 1380, ((1341, 'curious'), (1356, 'wonder_c')))
mon_beat(1541, 1590, ((1541, 'idea'), (1560, 'grin'), (1580, 'proud')))
for f0, f1 in ((591, 650), (1441, 1475), (1811, 1870), (1991, 2040)): mic_hold(f0, f1)
rest('R', 1000); rest('L', 1000); rest('R', 2045); rest('L', 2045)
print('PERF_DONE', len(BPOSE), len(FACE))
