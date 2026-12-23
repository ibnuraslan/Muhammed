# exec'd from film.py: prop animation on every stage (keyed values only, no Scene Time).
S_SKIN, S_SCOPE, S_CY, S_BORE, S_LEAF = ST['SKIN'], ST['SCOPE'], ST['CY'], ST['BORE'], ST['LEAF']
def keyloc(o, f, loc):
    o.location = loc; o.keyframe_insert('location', frame=f)
def keyrot(o, f, rot_deg):
    o.rotation_euler = [math.radians(a) for a in rot_deg]; o.keyframe_insert('rotation_euler', frame=f)
def const(o):
    set_interp(o, 'CONSTANT')

# ---------------- mosquito wing twitches (wings move only when the buzz SFX plays): S1 4-18, S12 1880-1892
def wing_twitch(arm, frames):
    if arm is None: return
    for bn, sg in (('asa_e_Armature_PERNILONGO', 1), ('asa_d_Armature_PERNILONGO', -1)):
        pb = arm.pose.bones.get(bn)
        if pb is None: continue
        pb.rotation_mode = 'XYZ'
        base = pb.rotation_euler.copy()
        pb.keyframe_insert('rotation_euler', frame=1)
        for (f0, f1) in frames:
            pb.rotation_euler = base; pb.keyframe_insert('rotation_euler', frame=f0)
            for k, f in enumerate(range(f0 + 2, f1, 2)):
                pb.rotation_euler = base.copy(); pb.rotation_euler.z += math.radians(sg * (14 if k % 2 == 0 else 3)); pb.keyframe_insert('rotation_euler', frame=f)
            pb.rotation_euler = base; pb.keyframe_insert('rotation_euler', frame=f1)
wing_twitch(OB.get('Armature_PERNILONGO'), [(4, 18)])
for o in OB:
    if o.type == 'ARMATURE' and o.name.startswith('Armature_PERNILONGO') and o.parent and o.parent.name in ('MQ_Leaf',):
        wing_twitch(o, [(1880, 1892)])
leafarm = [o for o in OB['MQ_Leaf'].children_recursive if o.type == 'ARMATURE']
if leafarm: wing_twitch(leafarm[0], [(1880, 1892)])

# ---------------- S2 scope: tweezers come down to the proboscis base, tick, lift it free (65-155)
TWZ = OB['Tweezers']; SP = OB['Spec_Proboscis']
pts = [SP.matrix_world @ v.co for v in SP.data.vertices]
PB = max(pts, key=lambda p: p.x)                 # proboscis base (next to the head)
PTIP = min(pts, key=lambda p: p.x)
sc['SPEC_PB'] = list(PB); sc['SPEC_PTIP'] = list(PTIP)
TWZ.rotation_euler = (0, math.radians(-28), math.radians(15))
T_DOWN = PB + V((-0.012, 0, 0.004))
for f, p in ((1, T_DOWN + V((0.3, 0, 2.2))), (65, T_DOWN + V((0.25, 0, 1.6))), (90, T_DOWN + V((0.02, 0, 0.12))), (98, T_DOWN), (112, T_DOWN),
             (150, T_DOWN + V((0.0, 0.0, 0.85))), (155, T_DOWN + V((0.0, 0, 0.95)))):
    keyloc(TWZ, f, p)
SP0 = SP.location.copy()
for f, p in ((1, SP0), (112, SP0), (150, SP0 + V((0.0, 0.0, 0.85))), (155, SP0 + V((0.0, 0, 0.95)))):
    keyloc(SP, f, p)

# ---------------- CY stage: the luer group carries the hero tube (TUBE child at local z offset tz)
LUER = OB['LuerTip']; TUBE = OB['Tube']; COAT = OB['TubeCoat']; CRACK = OB['TubeCrack']; HOLDER = OB['TubeHolder']
TUBE.parent = LUER; TUBE.matrix_parent_inverse = Matrix.Identity(4)
LUER_PARTS = [OB[n] for n in ('CyCannula', 'CyHub', 'CyHubRing')] + [c for c in OB['CySyringe'].children_recursive] + [OB['CySyringe']]
BASEZ = 0.55
def tube_pose(f, x, y, z, rot=(0, 0, 0), tz=0.04):
    keyloc(LUER, f, S_CY + V((x, y, z))); keyrot(LUER, f, rot)
    TUBE.location = (0, 0, tz); TUBE.keyframe_insert('location', frame=f)
# S4c tip beside the hair (tube lying on the slide, tip toward -X, slight tilt so the tip touches)
tube_pose(1, 0.20, 0.0, 0.0101, (0, 88.93, 0))
# S5-S6 hanging in the holder (base up)
tube_pose(591, 0.0, 0.0, BASEZ - 0.04)
# S7 the luer slides down the axis and seats (tube fixed in the world)
for f, tz in ((951, -0.30), (1000, -0.12), (1026, 0.04)):
    tube_pose(f, 0.0, 0.0, BASEZ - tz, (0, 0, 0), tz)
const(LUER); const(TUBE)
for fc in list(iter_fcurves(LUER.animation_data.action)) + list(iter_fcurves(TUBE.animation_data.action)):
    for k in fc.keyframe_points:
        if 951 <= k.co.x < 1026: k.interpolation = 'LINEAR'
# S9a / S10 / S11 / S13: tip on the slide, drawing; positions keyed below
TIPZ = 0.36 + 0.0024      # LUER z so the tip end sits just on the slide (tip local -0.36)
LINE_X0, LINE_X1 = -0.62, 0.62
LAT = OB['Lattice']; LAT.location = S_CY + V((-0.30, -0.30, 0.0))
INKL = OB['InkLine']; cu = INKL.data
cu.splines[0].points[0].co = (LINE_X0, 0, 0, 1); cu.splines[0].points[1].co = (LINE_X1, 0, 0, 1)
INKL.location = S_CY + V((0, 0, 0.0012))
tube_pose(1066, LINE_X0, 0.0, TIPZ)
tube_pose(1381, LINE_X0, 0.0, TIPZ)
XE = 0.52
for f in range(1381, 1571, 6):
    t = (f - 1381) / (1570 - 1381); x = LINE_X0 + (XE - LINE_X0) * t
    tube_pose(f, x, 0.0, TIPZ)
    cu.bevel_factor_end = (x - LINE_X0) / (LINE_X1 - LINE_X0); cu.keyframe_insert('bevel_factor_end', frame=f)
cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=1380)
SAND = OB['SandGrain']; SAND.location = S_CY + V((0.25, 0.085, 0.034))
# S11a lattice rises under the tip (raster), layers keyed on; S13a keeps printing the top layer
LX, LY = LAT.location.x - S_CY.x, LAT.location.y - S_CY.y
LAYERS = sorted([o for o in LAT.children], key=lambda o: o.name)
LH = 0.0011 * 1.8
for i, o in enumerate(LAYERS):
    show_ranges(o, [(1575 + i * 6, FEND)])
fr = list(range(1571, 1661, 3))
for k, f in enumerate(fr):
    layer = min(13, max(0, (f - 1575) // 6))
    sx = 0.013 * math.sin(k * 0.42); sy = 0.012 * math.cos(k * 0.29)      # smooth sweeps (no 3-frame zig-zag smear)
    tube_pose(f, LX + sx, LY + sy, TIPZ + (layer + 1) * LH)
# hold over the lattice through 11c, then S13a printing again
tube_pose(1661, LX, LY, TIPZ + 14 * LH)
for k, f in enumerate(range(1995, 2062, 3)):
    tube_pose(f, LX + 0.012 * math.sin(k * 0.40), LY + 0.011 * math.cos(k * 0.27), TIPZ + 14.5 * LH)
set_interp(LUER, 'LINEAR'); set_interp(TUBE, 'LINEAR')
# hard cuts: make every key CONSTANT except inside the continuous moves
CONT = [(951, 1026), (1381, 1570), (1571, 1660), (1995, 2061)]
for fc in list(iter_fcurves(LUER.animation_data.action)) + list(iter_fcurves(TUBE.animation_data.action)):
    for kp in fc.keyframe_points:
        x = kp.co.x
        kp.interpolation = 'LINEAR' if any(a <= x < b for a, b in CONT) else 'CONSTANT'
# visibility of the luer parts (hub, cannula, syringe): S7 onward
for o in LUER_PARTS: show_ranges(o, [(951, FEND)])
# holder: S5-S7 only
show_ranges(HOLDER, [(591, 1065)])
HOLDER.location = S_CY + V((0, 0, BASEZ - 0.10))
# hair: S4c only, lying next to the tip
HAIR = OB['HumanHair']; HAIR.location = S_CY + V((-0.10, 0.034, 0.0085)); show_ranges(HAIR, [(497, 590)])
# bend: S5a wobble (591-700), S5b sharp bend (701-760), straight after; the coat never bends (callback: stays stiff)
# wobble / kink as shape keys on the tube mesh (local z 0 = base, -LT = tip): reliable, keyed values
TUBE.modifiers.remove(TUBE.modifiers['Bend'])
me_t = TUBE.data
TUBE.shape_key_add(name='Basis', from_mix=False)
sk_sway = TUBE.shape_key_add(name='Sway', from_mix=False); sk_kink = TUBE.shape_key_add(name='Kink', from_mix=False)
LT_ = 0.40; ZK = -0.22
for i, v in enumerate(me_t.vertices):
    z = v.co.z; t = max(0.0, -z / LT_)
    sk_sway.data[i].co = v.co + V((0.045 * t * t, 0, 0.0))
    d = max(0.0, ZK - z)            # below the crack point: rotate about it (sharp bend ~40 deg)
    ang = math.radians(40)
    if d > 0:
        x, zz = v.co.x, z - ZK
        sk_kink.data[i].co = V((x * math.cos(ang) - zz * math.sin(ang), v.co.y, ZK + x * math.sin(ang) + zz * math.cos(ang)))
    else:
        sk_kink.data[i].co = v.co.copy()
sk_sway.slider_min = -1.5; sk_sway.slider_max = 1.5
def ks(f, sway, kink=0.0):
    sk_sway.value = sway; sk_sway.keyframe_insert('value', frame=f); sk_kink.value = kink; sk_kink.keyframe_insert('value', frame=f)
ks(1, 0); ks(591, 0)
for k, f in enumerate(range(598, 700, 8)):
    ks(f, (1.0 if k % 2 == 0 else -0.85) * (0.75 + 0.25 * math.sin(k * 1.3)))
ks(699, 0.2); ks(703, 0.0, 1.0); ks(708, 0.0, 1.12); ks(714, 0.0, 1.0); ks(760, 0.0, 1.0); ks(761, 0.0, 0.0)
for k, f in enumerate(range(911, 929, 3)):     # probe tap on the coated tube: a tiny stiff ring, then still
    ks(f, (0.10 if k % 2 == 0 else -0.08) * (1 - k / 6.0))
ks(930, 0.0)
show_ranges(CRACK, [(703, 760)])
# coat: hidden until 840, wave front 840-905 (keyed value), stays
COATV = bpy.data.materials['Resin'].node_tree.nodes['Coat'].outputs[0]
for f, v in ((1, 0.0), (840, 0.0), (905, 1.0)):
    COATV.default_value = v; COATV.keyframe_insert('default_value', frame=f)
show_ranges(COAT, [(840, FEND)])
# resin dispensing tip drops the bead at the base (823-860), then lifts out
RD = OB['ResinTip']; RB = OB['ResinBead']
for f, p in ((823, V((0.05, -0.02, 0.70))), (842, V((0.016, -0.004, 0.605))), (860, V((0.016, -0.004, 0.61))), (880, V((0.08, -0.03, 0.78)))):
    keyloc(RD, f, S_CY + p)
RD.rotation_euler = (math.radians(-12), math.radians(-25), 0)
show_ranges(RD, [(823, 890)])
RB.location = S_CY + V((0.0, 0.0, BASEZ - 0.004))
for f, s in ((844, 0.001), (850, 0.9), (858, 1.25), (905, 1.25)):
    RB.scale = (s, s, s * 0.8); RB.keyframe_insert('scale', frame=f)
show_ranges(RB, [(844, 1065)])
# steel probe taps the coated tube at 910 (891-950)
PR = OB['Probe']; PR.rotation_euler = (0, math.radians(-70), 0)     # tip (local +Z) points at the tube (-X), slightly up
PRC = V((0.0098 + 0.141, 0, 0.36 - 0.051))                          # centre so the tip touches the coat surface at z 0.36
for f, p in ((891, PRC + V((0.14, 0, 0))), (906, PRC + V((0.012, 0, 0))), (910, PRC), (914, PRC + V((0.006, 0, 0))), (918, PRC + V((0.03, 0, 0))), (950, PRC + V((0.11, 0, 0)))):
    keyloc(PR, f, S_CY + p)
show_ranges(PR, [(891, 950)])
# S9a syringe: ink level stays full, the pusher drives the plunger down on "pushed" (1277)
SY = OB['CySyringe']; PLG = OB['CyPlunger']; PRD = OB['CyPlungerRod']; PSH = OB['CyPusher']
for o, z0 in ((PLG, 0.88), (PRD, 1.2), (PSH, 1.52)):
    for f, dz in ((1, 0.0), (1262, 0.0), (1292, -0.10), (1380, -0.12)):
        o.location.z = z0 + dz; o.keyframe_insert('location', index=2, frame=f)
INK = OB['CyInk']
for f, s in ((1, 1.0), (1262, 1.0), (1292, 0.88), (1380, 0.86)):
    INK.scale.z = s; INK.keyframe_insert('scale', index=2, frame=f)
# S9b half section: the ink front runs down the cannula into the tube (1301-1372)
INKF = OB['InkFront']
for f, s in ((1, 0.0), (1301, 0.0), (1330, 0.17), (1372, 0.52), (1380, 0.53)):
    INKF.scale.z = s; INKF.keyframe_insert('scale', index=2, frame=f)
# S11c brass nozzle lowers beside the tip (1741-1790), extrudes its fat bead (1765-1860)
NOZ = OB['BrassNozzle']; BEAD = OB['BrassBead']
NX, NY = LX + 0.02, LY + 0.42
for f, z in ((1741, 0.38), (1768, 0.046), (1870, 0.046)):
    keyloc(NOZ, f, S_CY + V((NX, NY, z)))
show_ranges(NOZ, [(1741, 1870)])
for o in NOZ.children: show_ranges(o, [(1741, 1870)])
BEAD.location = S_CY + V((NX, NY, 0.021))
for f, v in ((1, 0.0), (1768, 0.0), (1860, 0.42)):
    BEAD.data.bevel_factor_end = v; BEAD.data.keyframe_insert('bevel_factor_end', frame=f)
BEAD.data.splines[0].points[1].co = (-1.0, 0.0, 0.0, 1)
show_ranges(BEAD, [(1768, 1870)])
# sand grain only in S10 (its own beat), section group / section piece only in their beats
show_ranges(SAND, [(1381, 1570)])
show_ranges(OB['TubeSection'], [(341, 412)])
show_ranges(OB['SectionGroup'], [(1301, 1380)])
for o in OB['SectionGroup'].children: show_ranges(o, [(1301, 1380)])
show_ranges(INKL, [(1381, FEND)])
for o in (TUBE, COAT):
    pass

# ---------------- S8a micro-printer builds around the needle (1066-1135): pieces slide in, clicks; gantry moves after
MPP_NAMES = ['MP_Post0', 'MP_Post1', 'MP_Post2', 'MP_Post3', 'MP_TopF', 'MP_TopB', 'MP_TopL', 'MP_TopR', 'MP_RodX0', 'MP_RodX1',
             'MP_GantryL', 'MP_GantryR', 'MP_StepX', 'MP_StepY', 'MP_Belt']
order = [('MP_RodX0', 1076), ('MP_RodX1', 1078), ('MP_GantryL', 1090), ('MP_GantryR', 1092), ('MP_Post0', 1100), ('MP_Post1', 1102),
         ('MP_Post2', 1104), ('MP_Post3', 1106), ('MP_StepX', 1114), ('MP_Belt', 1118), ('MP_TopF', 1122), ('MP_TopB', 1124),
         ('MP_TopL', 1126), ('MP_TopR', 1128), ('MP_StepY', 1130)]
for nm, fs in order:
    o = OB[nm]; p1 = o.location.copy()
    d = (p1 - (MP0 + V((0, 0, 0.25)))); d.z = 0; d = d.normalized() if d.length > 1e-4 else V((1, 0, 0))
    p0 = p1 + d * 0.35 + V((0, 0, 0.12))
    for f, p in ((1, p0), (fs - 8, p0), (fs, p1)):
        keyloc(o, f, p)
    show_ranges(o, [(fs - 8, FEND)])
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path == 'location':
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.easing = 'EASE_OUT'
CAR = OB['MP_Carriage']
c0 = CAR.location.copy()
for f in range(1, FEND + 1, 30):
    dx = 0.0 if f < 1136 else 0.06 * math.sin((f - 1136) / 30.0 * 1.3)
    keyloc(CAR, f, c0 + V((dx, 0, 0)))
for nm in ('MP_Base', 'MP_LogoPlate', 'MP_BedPlate', 'MP_BedPost', 'MP_Slide'):
    pass
print('PROPS_DONE')

# monitor: tube image (S3) -> lattice image (S11b)
SW = bpy.data.materials['MonitorScreen'].node_tree.nodes['ScreenSwitch'].inputs['Factor']
for f, v in ((1, 0.0), (1500, 0.0), (1501, 1.0)):
    SW.default_value = v; SW.keyframe_insert('default_value', frame=f)
