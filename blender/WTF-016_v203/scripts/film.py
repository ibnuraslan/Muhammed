# WTF-016 v203 film part (exec'd from build.py; shares its namespace). Director full audit (12 points) + client rules (Dec 28).
SH = {'1': (1, 193), '2': (194, 431), '3a': (432, 500), '3b': (501, 592), '3c': (593, 658), '4': (659, 790), '5a': (791, 826),
      '5b': (827, 868), '6': (869, 936), '7a': (937, 1000), '7b': (1001, 1079), '8': (1080, 1200), '9': (1201, 1262),
      '10a': (1263, 1340), '10b': (1341, 1410), '11': (1411, 1513), '12': (1514, 1630), '13': (1631, 1786), '14': (1787, 1876),
      '15': (1877, 1960), '16a': (1961, 2040), '16b': (2041, FEND)}
def rng(s): return SH[s]
PARK = V((-40.0, -40.0, 0.0))

# ================= ROOM + the print (no logos anywhere: client rule)
sets.build_room(AS, C_ROOM, None)
face = sets.build_canvas(C_ROOM, os.path.join(PH, 'photo.png'))
PRINT_GAMMA = 2.0; PRINT_SAT = 2.2; PRINT_EMIT = 2.6
cm = face.material_slots[0].material; N = cm.node_tree.nodes; L = cm.node_tree.links; P = N['Principled BSDF']
base = N[cm['img']]
lk = [l for l in L if l.to_socket == P.inputs['Base Color']][0]; src = lk.from_socket; L.remove(lk)
gm = N.new('ShaderNodeGamma'); gm.inputs['Gamma'].default_value = PRINT_GAMMA; L.new(src, gm.inputs[0])
hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = PRINT_SAT; L.new(gm.outputs[0], hs.inputs['Color'])
col = hs.outputs['Color']
# neon outline glow on a figure IN the print (its own silhouette edge), keyed only while the VO names it
NEON = '#fff07a'
def glow_png(name):
    return os.path.join(PH, f'glow_{name}.png')      # made by scripts/make_glow.py (system Python + PIL)
GLOW = {}
uvc = N.new('ShaderNodeTexCoord')
for name in ('man', 'brother', 'girls'):
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(glow_png(name)); t.image.colorspace_settings.name = 'Non-Color'
    L.new(uvc.outputs['UV'], t.inputs['Vector'])
    k = N.new('ShaderNodeValue'); k.name = f'Glow_{name}'; k.outputs[0].default_value = 0.0
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.use_clamp = True; L.new(t.outputs['Color'], mu.inputs[0]); L.new(k.outputs[0], mu.inputs[1])
    mxg = N.new('ShaderNodeMix'); mxg.data_type = 'RGBA'; L.new(mu.outputs[0], mxg.inputs['Factor']); L.new(col, mxg.inputs[6])
    mxg.inputs[7].default_value = (*srgb(NEON), 1); col = mxg.outputs[2]; GLOW[name] = k
bm = N.new('ShaderNodeMix'); bm.data_type = 'RGBA'; bm.blend_type = 'MULTIPLY'; bm.inputs['Factor'].default_value = 1.0
L.new(col, bm.inputs[6]); bm.inputs[7].default_value = (0.25, 0.25, 0.25, 1); L.new(bm.outputs[2], P.inputs['Base Color'])
L.new(col, P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = PRINT_EMIT; P.inputs['Specular IOR Level'].default_value = 0.2
def key_glow(name, a, b, peak=1.0):
    k = GLOW[name].outputs[0]
    for f, v in ((1, 0), (a, 0), (a + 18, peak), (b - 18, peak), (b, 0)):
        k.default_value = v; k.keyframe_insert('default_value', frame=f)
key_glow('man', 440, 500); key_glow('brother', 795, 826); key_glow('girls', 1640, 1700, 0.0)
# the canvas group (for S11: the owner levels the print on the wall)
CGRP = bpy.data.objects.new('CanvasGroup', None); C_ROOM.objects.link(CGRP); CGRP.location = CANVAS['c']; bpy.context.view_layer.update()
for o in [o for o in C_ROOM.objects if o.name.startswith(('Canvas', 'Fr_')) and o is not CGRP]:
    mw_ = o.matrix_world.copy(); o.parent = CGRP; o.matrix_world = mw_
for f, a in ((1, 0.0), (1411, 3.2), (1440, 3.2), (1478, 0.0), (1513, 0.0)):
    CGRP.rotation_euler = (0, math.radians(a), 0); CGRP.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(CGRP.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if kp.co.x in (1, 1513) else 'BEZIER'
def canvas_world(u, v):
    """point on the (possibly tilted) canvas face for print UV"""
    bpy.context.view_layer.update(); c, w_, h_ = CANVAS['c'], CANVAS['w'], CANVAS['h']
    local = V(((u - 0.5) * w_, -0.02, (v - 0.5) * h_))
    return CGRP.matrix_world @ local
def print_point(p):
    u, v = photo_uv(p); return canvas_point(u, v)

# room lights (as v201)
area('L_Win', 420, 1.6, (2.3, 1.9, 2.0), (-0.4, 2.2, 1.2), '#fff0d8', shape='SQUARE')
area('L_Fill', 260, 2.6, (0.0, -1.2, 2.2), (0.0, 2.5, 1.3), '#e8f7ff')
area('L_Door', 380, 1.4, (-3.4, 0.95, 1.9), (-1.8, 0.95, 0.9), '#fff3dc')
area('L_DoorFace', 160, 1.2, (-1.2, 0.6, 1.9), (-2.6, 0.95, 1.5), '#ffffff')
area('L_Ceil', 140, 3.0, (0.0, 1.0, 2.6), (0.0, 1.0, 0.0), '#ffffff')
area('L_Canvas', 140, 1.4, (0.0, 1.6, 2.5), (0.0, 2.98, 1.5), '#ffffff')
area('L_Porch', 600, 3.0, (-5.0, 0.9, 3.0), (-3.6, 1.0, 0.8), '#fff6e6')

# ================= the owner's room and the house exterior (separate sets far from the room)
OFFO = V((60.0, 0.0, 0.0)); sets.build_office(AS, C_X, OFFO)
area('L_OffKey', 380, 1.6, OFFO + V((1.6, -1.2, 2.3)), OFFO + V((0.0, 0.6, 1.4)), '#fff0dc', C=C_X)
area('L_OffFill', 220, 2.0, OFFO + V((-0.5, -2.0, 1.8)), OFFO + V((0.0, 0.6, 1.4)), '#e6f6ff', C=C_X)
HOUSE = V((-150.0, 0.0, 0.0)); house = sets.build_house(AS, C_X, HOUSE)

# ================= CAST
MR, MRIG, MBODY, MC = append_char(RIG['main'], 'Main', C_CH, 'MAIN_ROOT'); darken_hair('Main_Hair')
WR, WRIG, WBODY, WC = append_char(RIG['woman'], 'Woman', C_CH, 'WOMAN_ROOT')                 # daughter 1 (rugby shirt)
DR, DRIG, DBODY, DC = append_copy(RIG['woman'], 'Woman', C_CH, '_D2')                          # daughter 2 (coral shirt)
shirt_colour(DC, '#ff7a62'); DR.scale = (0.96,) * 3
for o in DC.all_objects:                    # lighter brown hair for the younger sister
    if o.type == 'MESH' and 'Hair' in o.name:
        for sl in o.material_slots:
            m = sl.material.copy(); sl.material = m; Pp = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            lk2 = [l for l in m.node_tree.links if l.to_socket == Pp.inputs['Base Color']]
            if lk2:
                hs2 = m.node_tree.nodes.new('ShaderNodeHueSaturation'); hs2.inputs['Value'].default_value = 1.45
                m.node_tree.links.new(lk2[0].from_socket, hs2.inputs['Color']); m.node_tree.links.new(hs2.outputs[0], Pp.inputs['Base Color'])
SR, SRIG, SMESH = append_kid(C_CH, '_S')                                                       # the son today (same boy)
OR_, ORIG, OBODY, OC = append_char(RIG['older'], 'Older', C_CH, 'OLDER_ROOT')                  # the owner
PR, PRIG, PBODY, PC = append_char(RIG['second'], 'Second', C_CH, 'SECOND_ROOT')                # the photographer
Y_, Z_, X_ = (0, 1, 0), (0, 0, 1), (1, 0, 0)
def fwd_of(rz): return V((math.cos(math.radians(rz)), math.sin(math.radians(rz)), 0))
def place(root, f, p, rz, s=None):
    root.location = p; root.rotation_euler = (0, 0, math.radians(rz))
    root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
def const(o):
    for fc in iter_fcurves(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def look(yaw=0.0, pitch=0.0, lean=0.0, side=0.0, tw=0.0):
    r = []
    if lean: r += [('Hips', Y_, lean), ('LeftUpLeg', Y_, -lean), ('RightUpLeg', Y_, -lean)]
    if side: r += [('Spine', X_, -side * 0.5), ('Spine1', X_, -side * 0.5)]
    r += [('Spine1', Z_, yaw * 0.15 + tw), ('Spine2', Z_, yaw * 0.2), ('Neck', Z_, yaw * 0.3), ('Head', Z_, yaw * 0.35),
          ('Neck', Y_, pitch * 0.4), ('Head', Y_, pitch * 0.6)]
    return r
def body(rig, f, **kw): sc.frame_set(f); mperf.key_body(rig, f, look(**kw), (0, 0, 0))
def headp(rig, f, dz=0.0, bone='mixamorig:Head'):
    sc.frame_set(f); bpy.context.view_layer.update(); pb = rig.pose.bones[bone]
    return rig.matrix_world @ pb.head.lerp(pb.tail, 0.45) + V((0, 0, dz))
def shoulder(rig, s):
    bpy.context.view_layer.update(); return rig.matrix_world @ rig.pose.bones['mixamorig:' + ('Left' if s == 'L' else 'Right') + 'Arm'].head
def relax(T, s, f):
    tgt, po, ik, cr = T[s]; ik.influence = 0; ik.keyframe_insert('influence', frame=f); cr.influence = 0; cr.keyframe_insert('influence', frame=f)

# ---------------- positions (per shot, constant between keys)
MAT_IN = V((-1.95, 1.05, -0.02))
POS = dict(MB=(V((-1.0, 2.40, -0.022)), -38.0),
           D1_look=(V((0.98, 2.08, -0.018)), 158.0), D2_look=(V((1.40, 1.86, -0.018)), 150.0), S_look=(V((0.36, 2.14, -0.0)), 100.0),
           D1_end=(V((1.0, 2.50, -0.018)), -142.0), D2_end=(V((1.42, 2.22, -0.018)), -150.0), S_end=(V((0.42, 2.05, 0.0)), -95.0))

# ================= S1: the family arrives (walks through the door with suitcases), camera moving with them
# trolley suitcases (Sketchfab CC-BY), one for the father, one (recoloured) for the older daughter
def make_trolley(name, tint=None):
    r, ms = import_glb(os.path.join(AS, 'glb', 'trolley1.glb'), C_CH, name + 'Imp', target_size=1.0, axis='z')
    if tint: sets.recolor(ms, tint, fac=0.7)
    o = bake_root(r, C_CH, name); bpy.context.view_layer.update()
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    top = max(v.z for v in vs); hv = [v for v in vs if v.z > top - 0.03]; Hh = sum(hv, V()) / len(hv)
    bot = min(v.z for v in vs); wx = max(v.x for v in vs if v.z < bot + 0.03)
    inv = o.matrix_world.inverted()
    return walk.Trolley(o, inv @ Hh, inv @ V((wx, 0, bot)), tilt_deg=38.0)
TRM = make_trolley('TrolleyM'); TRW = make_trolley('TrolleyW', '#3fb7b0')
WALK = {}
def walker(key, rig, root, bmap, tag):
    WALK[key] = walk.Walker(rig, root, bmap, C_CH, tag); return WALK[key]
place(MR, 1, V((-4.9, 1.0, -0.022)), 0); place(WR, 1, V((-6.4, 1.0, -0.018)), 0)
place(DR, 1, V((-7.3, 0.85, -0.018)), 0); place(SR, 1, V((-4.1, 0.85, 0.0)), 0)
wm = walker('M', MRIG, MR, walk.MIX, 'M'); ww = walker('W', WRIG, WR, walk.MIX, 'W')
wd = walker('D', DRIG, DR, walk.MIX, 'D'); ws = walker('S', SRIG, SR, walk.KID, 'S')
wm.walk(4, 186, (-4.9, 1.0, -0.022), MAT_IN, stride=0.62, swing_arms='L')
ww.walk(16, 196, (-6.4, 1.0, -0.018), (-3.45, 1.0, -0.018), stride=0.56, swing_arms='L')
wd.walk(26, 200, (-7.3, 0.85, -0.018), (-4.35, 0.85, -0.018), stride=0.52, swing_arms='LR')
ws.walk(1, 160, (-4.1, 0.85, 0.0), (-1.45, 0.62, 0.0), stride=0.36, lift=0.06, bob=0.015, swing_arms='LR', arm_swing=22)
mperf.palm_info(MRIG); TM = add_ik(MRIG, C_CH, 'M')
for s in 'LR': relax(TM, s, 1)
def tow(trol, rig, T, root, f0, f1, side='R', back=0.92, lat=0.24):
    mperf.palm_info(rig)
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        rp = root.matrix_world.translation.copy(); yaw = root.rotation_euler.z
        fw = V((math.cos(yaw), math.sin(yaw), 0)); rt = V((math.sin(yaw), -math.cos(yaw), 0)) * (1 if side == 'R' else -1)
        top = trol.key(f, V((rp.x, rp.y, 0)) - fw * back + rt * lat, yaw)
        sh = shoulder(rig, side)
        M = mperf.hand_rot(side, (top - sh).normalized(), rt)
        key_ik_m(T, side, f, top + V((0, 0, 0.015)), M, sh + V((0, 0, -0.45)) + rt * 0.3 - fw * 0.2)
    grip(rig, f0, side, 'wrap')
tow(TRM, MRIG, TM, MR, 1, 431)
TW = add_ik(WRIG, C_CH, 'W')
for s in 'LR': relax(TW, s, 1)
tow(TRW, WRIG, TW, WR, 1, 431, back=0.85, lat=0.22)
relax(TM, 'R', 432); relax(TW, 'R', 432); grip(MRIG, 432, 'R', 'relaxed'); grip(WRIG, 432, 'R', 'relaxed')
for tr in (TRM, TRW):         # the suitcases stay by the door after S2
    sc.frame_set(431); bpy.context.view_layer.update(); mw_ = tr.o.matrix_world.copy()
    tr.o.matrix_world = Matrix.Translation(V((-2.55, -0.15 if tr is TRM else -0.75, tr.o.dimensions.z / 2 + 0.002))) @ Matrix.Rotation(math.radians(90), 4, 'Z')
    tr.o.keyframe_insert('location', frame=432); tr.o.keyframe_insert('rotation_euler', frame=432)
    for fc in iter_fcurves(tr.o.animation_data.action):
        for kp in fc.keyframe_points:
            if kp.co.x >= 431: kp.interpolation = 'CONSTANT'
for k_ in WALK.values(): k_.ik_on(432, False)
for r_ in (MR, WR, DR, SR):      # hold the walk-end spot until the cut at 432
    sc.frame_set(260); bpy.context.view_layer.update()
    r_.keyframe_insert('location', frame=431); r_.keyframe_insert('rotation_euler', frame=431)

# ---------------- placements after the arrival (cuts)
place(MR, 432, *POS['MB']); place(WR, 432, *POS['D1_look']); place(DR, 432, *POS['D2_look']); place(SR, 432, *POS['S_look'])
place(WR, 1787, *POS['D1_end']); place(DR, 1787, *POS['D2_end']); place(SR, 1787, *POS['S_end'])
for r_ in (MR, WR, DR, SR):             # the family is not in the rental yet in S11 (the owner hangs the print)
    loc, rz = r_.location.copy(), math.degrees(r_.rotation_euler.z)
    sc.frame_set(1410); place(r_, 1411, PARK + V((0, 0, 0)), 0); sc.frame_set(1786)
for r_, key in ((MR, 'MB'), (WR, 'D1_look'), (DR, 'D2_look'), (SR, 'S_look')):
    place(r_, 1514, *POS[key])
place(WR, 1787, *POS['D1_end']); place(DR, 1787, *POS['D2_end']); place(SR, 1787, *POS['S_end'])
for r_ in (MR, WR, DR, SR):
    fcs_ = [fc for fc in iter_fcurves(r_.animation_data.action)]
    for fc in fcs_:
        for kp in fc.keyframe_points:
            if kp.co.x >= 432: kp.interpolation = 'CONSTANT'
place(OR_, 1, PARK, 0); place(OR_, 1201, OFFO + V((0.1, 0.55, -0.02)), -80.0); place(OR_, 1263, PARK, 0)
place(OR_, 1411, V((-1.16, 2.58, -0.02)), 45.0); place(OR_, 1514, PARK, 0); const(OR_)
SEC_POS = BX + V((-4.6, SHORE_Y + 1.6, 0.02))
place(PR, 1, SEC_POS, -95.0); const(PR)

# ---------------- MAIN body + face (yaw +left)
MB = [(194, dict(yaw=-4)), (212, dict(yaw=-2)), (226, dict(yaw=36, pitch=-2)), (245, dict(yaw=42, pitch=-4)), (431, dict(yaw=46, pitch=-4, lean=3)),
      (432, dict(yaw=50, pitch=2, lean=4)), (593, dict(yaw=48, pitch=0, lean=6, side=3)), (620, dict(yaw=10, pitch=-2, lean=3)), (658, dict(yaw=4)),
      (659, dict(yaw=44, pitch=2)), (869, dict(yaw=40)), (1079, dict(yaw=30, pitch=2)),
      (1080, dict(yaw=-6, pitch=6)), (1125, dict(yaw=-4, pitch=4)), (1160, dict(yaw=8, pitch=0)), (1200, dict(yaw=20, pitch=-2)),
      (1514, dict(yaw=44)), (1787, dict(yaw=46, pitch=-2, lean=3)), (1840, dict(yaw=40)), (1961, dict(yaw=44, pitch=-2)),
      (2000, dict(yaw=-34, pitch=0)), (2045, dict(yaw=-40, pitch=0)), (2085, dict(yaw=40, pitch=-2)), (2130, dict(yaw=8, pitch=0)),
      (2175, dict(yaw=-24)), (FEND, dict(yaw=-30))]
body(MRIG, 1)
for f, kw in MB: body(MRIG, f, **kw)
set_interp(MRIG, 'BEZIER')
# phone to his ear in S8 (Sketchfab CC-BY phone, bone-parented to the right hand)
def ear_pose(rig, T, side, f, root_yaw, palm_up=False):
    sc.frame_set(f); bpy.context.view_layer.update()
    hb = rig.pose.bones['mixamorig:Head']; hc = rig.matrix_world @ hb.head.lerp(hb.tail, 0.35)
    fw = fwd_of(root_yaw); rt = fwd_of(root_yaw - 90) * (1 if side == 'R' else -1); up = V((0, 0, 1))
    wrist = hc + rt * 0.135 - up * 0.10 + fw * 0.035
    M = mperf.hand_rot(side, (up * 0.9 + fw * 0.35).normalized(), -rt)
    sh = shoulder(rig, side)
    key_ik_m(T, side, f, wrist, M, sh + V((0, 0, -0.45)) + rt * 0.35 - fw * 0.2)
def low_pose(rig, T, side, f, root_yaw):
    sc.frame_set(f); bpy.context.view_layer.update()
    fw = fwd_of(root_yaw); rt = fwd_of(root_yaw - 90) * (1 if side == 'R' else -1)
    sh = shoulder(rig, side); lo = sh + V((0, 0, -0.30)) + fw * 0.30 + rt * 0.02
    M = mperf.hand_rot(side, (fw + V((0, 0, 0.2))).normalized(), (V((0, 0, 1)) + rt * 0.3).normalized())
    key_ik_m(T, side, f, lo, M, sh + V((0, 0, -0.45)) + rt * 0.3)
mperf.palm_info(MRIG)
relax(TM, 'R', 1070); low_pose(MRIG, TM, 'R', 1082, POS['MB'][1]); ear_pose(MRIG, TM, 'R', 1122, POS['MB'][1]); ear_pose(MRIG, TM, 'R', 1200, POS['MB'][1])
relax(TM, 'R', 1201); grip(MRIG, 1070, 'R', 'relaxed'); grip(MRIG, 1082, 'R', 'wrap'); grip(MRIG, 1200, 'R', 'wrap'); grip(MRIG, 1201, 'R', 'relaxed')
for o in (MRIG,) + tuple(TM['L'][:2]) + tuple(TM['R'][:2]): set_interp(o, 'BEZIER')
def phone_in_hand(rig, side, f, name):
    r_, ms_ = import_glb(os.path.join(AS, 'glb', 'phone.glb'), C_CH, name + 'Imp', target_size=0.150, axis='max')
    ph = bake_root(r_, C_CH, name)
    sc.frame_set(f); bpy.context.view_layer.update()
    S_ = 'Right' if side == 'R' else 'Left'
    hb = rig.pose.bones[f'mixamorig:{S_}Hand']; Mh = rig.matrix_world @ hb.matrix
    mperf.palm_info(rig); M3 = Mh.to_3x3().normalized(); Yh = M3.col[1].normalized()
    Nh = (M3 @ (mperf.PALM[side][0].inverted() @ mperf.PALM[side][2])).normalized()
    dims = ph.dimensions; al = max(range(3), key=lambda i: dims[i]); at = min(range(3), key=lambda i: dims[i])
    ph.parent = rig; ph.parent_type = 'BONE'; ph.parent_bone = f'mixamorig:{S_}Hand'; bpy.context.view_layer.update()
    cols = [None, None, None]; cols[al] = Yh; cols[at] = -Nh; rest = 3 - al - at
    cols[rest] = cols[(rest + 1) % 3].cross(cols[(rest + 2) % 3]).normalized()
    loc = Mh.translation + Yh * 0.07 + Nh * 0.022
    ph.matrix_world = Matrix.Translation(loc) @ Matrix((cols[0], cols[1], cols[2])).transposed().to_4x4()
    return ph
PHONE = phone_in_hand(MRIG, 'R', 1122, 'PhoneM'); show_ranges(PHONE, [(1080, 1200)], FEND)
# faces (brow-led, no visemes on MAIN: his teeth show between the lips in tight frontal close-ups -> hidden in his close-ups)
for k, v in list(EXPR.items()): EXPR[k] = {kk: min(1.5, vv * 1.4) for kk, vv in v.items()}
EXPR['wide_up'] = {'brows_up': 0.6}; EXPR['stunned'] = {'brows_up': 0.85, 'frown': 0.25}; EXPR['realize'] = {'brows_up': 0.5, 'smile': 0.3}
EXPR['listen'] = {'brows_sad': 0.45}; EXPR['beam'] = {'smile': 0.55, 'brows_up': 0.4}
face_beats(MBODY, [(2, 'smile', 8), (60, 'beam', 10), (200, 'calm', 6), (222, 'wide_up', 4), (300, 'stunned', 8), (432, 'wide_up', 6),
                   (596, 'stunned', 6), (628, 'realize', 8), (660, 'wide_up', 8), (1082, 'listen', 6), (1125, 'stunned', 8), (1170, 'realize', 8),
                   (1787, 'wide_up', 6), (1961, 'stunned', 6), (2000, 'wide_up', 6), (2045, 'realize', 8), (2100, 'beam', 8), (2160, 'smile', 8)],
           FEND, cap={'happy': 0.6, 'eyes_wide': 0.0})
blinks(MBODY, [70, 160, 300, 420, 700, 900, 1040, 1150, 1830, 1990, 2120])
for tn in ('Main_TeethUpper', 'Main_TeethLower'):
    t = bpy.data.objects.get(tn)
    if t: t.hide_render = True; t.hide_viewport = True

# ---------------- daughters + son: lean in, recognise, laugh; the son reacts
def woman_beats(rig, bodyo, lean_ph=0.0):
    body(rig, 1); body(rig, 431)
    for f, kw in ((432, dict(yaw=0, pitch=6, lean=6)), (659, dict(yaw=0, pitch=8, lean=10)), (700, dict(yaw=4, pitch=10, lean=16, side=-3)),
                  (745, dict(yaw=-3, pitch=12, lean=18, side=-4)), (790, dict(yaw=2, pitch=10, lean=16)), (1001, dict(yaw=0, pitch=4, lean=8)),
                  (1030, dict(yaw=30 if rig is WRIG else -30, pitch=0, lean=4)), (1079, dict(yaw=24 if rig is WRIG else -26, pitch=-2)),
                  (1787, dict(yaw=-50, pitch=-2, lean=3)), (1961, dict(yaw=-48, pitch=0)), (2005, dict(yaw=34 if rig is WRIG else 20)),
                  (2060, dict(yaw=-44)), (2110, dict(yaw=30 if rig is WRIG else 22)), (FEND, dict(yaw=36 if rig is WRIG else 26))):
        body(rig, f + int(lean_ph), **kw)
    set_interp(rig, 'BEZIER')
woman_beats(WRIG, WBODY); woman_beats(DRIG, DBODY, 6)
face_beats(WBODY, [(2, 'smile', 8), (100, 'warm', 8), (662, 'focus', 6), (705, 'eyeswide', 6), (750, 'surprise', 6), (1004, 'delight', 6),
                   (1030, 'laugh', 6), (1060, 'grin', 6), (1787, 'eyeswide', 6), (1965, 'surprise', 6), (2005, 'laugh', 6), (2060, 'eyeswide', 6),
                   (2110, 'grin', 6)], FEND, cap={'happy': 0.7, 'eyes_wide': 0.7})
face_beats(DBODY, [(2, 'warm', 8), (668, 'focus', 6), (712, 'surprise', 6), (756, 'eyeswide', 6), (1008, 'grin', 6), (1034, 'laugh', 6),
                   (1787, 'eyeswide', 6), (1970, 'surprise', 6), (2010, 'grin', 6), (2065, 'delight', 6)], FEND, cap={'happy': 0.7, 'eyes_wide': 0.7})
blinks(WBODY, [50, 250, 690, 860, 1050, 1830, 2010, 2150]); blinks(DBODY, [80, 300, 720, 900, 1070, 1850, 2040, 2180])
for f, rots in ((432, {'Head': (0, -14, 0), 'Chest': (0, 0, 0)}), (869, {'Head': (0, -16, 0)}), (890, {'Head': (8, -12, 0), 'Chest': (4, 0, 0)}),
                (912, {'Head': (-6, -10, 0)}), (936, {'Head': (0, -14, 0)}), (1787, {'Head': (0, -12, 0)}), (1980, {'Head': (0, -6, 12)}),
                (2040, {'Head': (0, -10, -10)}), (FEND, {'Head': (0, -8, 6)})):
    kid_rot(SRIG, f, rots)
set_interp(SRIG, 'BEZIER')

# ---------------- OLDER: answers the call (S9), levels the print in the empty rental (S11)
TO = add_ik(ORIG, C_CH, 'O'); mperf.palm_info(ORIG)
for s in 'LR': relax(TO, s, 1)
relax(TO, 'L', 1201); relax(TO, 'L', 1262)          # IK target follows him into the study (else the free arm reaches back)
body(ORIG, 1201, yaw=-10, pitch=2); body(ORIG, 1230, yaw=6, pitch=0); body(ORIG, 1262, yaw=-4, pitch=2)
ear_pose(ORIG, TO, 'R', 1201, -80.0); ear_pose(ORIG, TO, 'R', 1262, -80.0); grip(ORIG, 1201, 'R', 'wrap'); relax(TO, 'R', 1263)
PHONEO = phone_in_hand(ORIG, 'R', 1230, 'PhoneO'); show_ranges(PHONEO, [(1201, 1262)], FEND)
face_beats(OBODY, [(1202, 'talk_A', 4), (1214, 'talk_E', 4), (1226, 'talk_O', 4), (1238, 'talk_A', 4), (1250, 'smile', 6),
                   (1412, 'focus', 6), (1470, 'smile', 8), (1495, 'warm', 8)], FEND)
mperf.palm_info(ORIG)
def hands_on_frame(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    for s, (u, v) in (('L', (-0.012, 0.78)), ('R', (-0.012, 0.22))):
        p = canvas_world(u, v) + V((0, -0.035, 0))
        sh = shoulder(ORIG, s); fwd_ = (p - sh).normalized()
        M = mperf.hand_rot(s, (V((0, 0, 1)) * 0.6 + fwd_ * 0.4).normalized(), V((1, 0, 0)))
        key_ik_m(TO, s, f, p, M, sh + V((0, 0, -0.4)) + fwd_of(45 + (90 if s == 'L' else -90)) * 0.3)
body(ORIG, 1411, yaw=8, pitch=8, lean=6); body(ORIG, 1478, yaw=6, pitch=6, lean=6); body(ORIG, 1495, yaw=-8, pitch=-2, lean=-3); body(ORIG, 1513, yaw=-14, pitch=-4, lean=-4)
for f in (1411, 1440, 1460, 1478): hands_on_frame(f)
grip(ORIG, 1411, 'L', 'flat'); grip(ORIG, 1411, 'R', 'flat')
relax(TO, 'L', 1490); relax(TO, 'R', 1490); grip(ORIG, 1490, 'L', 'relaxed'); grip(ORIG, 1490, 'R', 'relaxed')
for o in (ORIG,) + tuple(TO['L'][:2]) + tuple(TO['R'][:2]): set_interp(o, 'BEZIER')

# ---------------- SECOND: the photographer flies the drone from the beach (RC in both hands; the screen shows the shot)
r_, ms_ = import_glb(os.path.join(AS, 'glb', 'rc.glb'), C_BEACH, 'RCImp', target_size=0.24, axis='max')
RC = bake_root(r_, C_BEACH, 'RC')
TP = add_ik(PRIG, C_CH, 'P'); mperf.palm_info(PRIG)
body(PRIG, 1, yaw=0, pitch=-12); body(PRIG, 1300, yaw=6, pitch=-18); body(PRIG, 1340, yaw=-6, pitch=-10)
body(PRIG, 1514, yaw=0, pitch=22, lean=6); body(PRIG, 1630, yaw=0, pitch=24, lean=7)
yawP = math.radians(-95.0); fwP = fwd_of(-95.0); rtP = fwd_of(-185.0)
sc.frame_set(1300); bpy.context.view_layer.update()
RC_POS = SEC_POS + fwP * 0.30 + V((0, 0, 1.08))
RC.matrix_world = Matrix.Translation(RC_POS) @ (Matrix.Rotation(yawP, 4, 'Z') @ Matrix.Rotation(math.radians(-35), 4, 'Y'))
# the screen (phone clamped on the RC) shows the photograph being taken
scr_m = sets.img_mat('RCScreen', os.path.join(PH, 'photo.png'), rough=0.3, emit=1.4)
ne = scr_m.node_tree.nodes['Principled BSDF']
for f, v in ((1, 1.4), (1584, 1.4), (1586, 6.0), (1590, 1.4)):
    ne.inputs['Emission Strength'].default_value = v; ne.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
bpy.ops.mesh.primitive_plane_add(size=1); SCR = bpy.context.object; SCR.name = 'RCScreen'; link_to(SCR, C_BEACH); SCR.data.materials.append(scr_m)
SCR.scale = (0.16, 0.10, 1); SCR.parent = RC; SCR.matrix_parent_inverse = RC.matrix_world.inverted()
SCR.matrix_world = Matrix.Translation(RC_POS + V((0, 0, 0.075)) - fwP * 0.01) @ (Matrix.Rotation(yawP, 4, 'Z') @ Matrix.Rotation(math.radians(-58), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'Z')) @ Matrix.Diagonal((0.16, 0.10, 1, 1))
bz = sets.box('RCScreenBezel', (0.172, 0.112, 0.008), (0, 0, 0), mat_basic('Bezel', '#1b1b1b', rough=0.4), C_BEACH, 0.003)
bz.matrix_world = SCR.matrix_world.normalized() @ Matrix.Translation(V((0, 0, -0.005))); bz.parent = RC; bz.matrix_parent_inverse = RC.matrix_world.inverted()
bpy.context.view_layer.update()
rcv = [RC.matrix_world @ v.co for v in RC.data.vertices]
def rc_grip(side):
    sgn = 1 if side == 'L' else -1
    pts = sorted(rcv, key=lambda p: -sgn * (p - RC_POS).dot(rtP))[:200]
    return sum(pts, V()) / len(pts)
for f in (1, 1263, 1340, 1514, 1630):
    sc.frame_set(f)
    for s in 'LR':
        g = rc_grip(s); sh = shoulder(PRIG, s)
        M = mperf.hand_rot(s, (fwP * 0.7 + V((0, 0, 0.2))).normalized(), (rtP * (-1 if s == 'L' else 1) * 0.6 + V((0, 0, 0.4))).normalized())
        key_ik_m(TP, s, f, g, M, sh + V((0, 0, -0.45)) + rtP * (-0.3 if s == 'L' else 0.3))
grip(PRIG, 1, 'L', 'wrap'); grip(PRIG, 1, 'R', 'wrap')
face_beats(PBODY, [(1264, 'focus', 6), (1300, 'think', 8), (1515, 'focus', 6), (1580, 'eyeswide', 4), (1592, 'smile', 8)], FEND)
for o in (PRIG,) + tuple(TP['L'][:2]) + tuple(TP['R'][:2]): set_interp(o, 'BEZIER')

# ================= DRONE (Sketchfab CC-BY): rises in front of the photographer and flies out over the water
dr, dms = import_glb(os.path.join(AS, 'glb', 'drone.glb'), C_BEACH, 'DroneImp', target_size=0.55, axis='max')
bpy.context.view_layer.update()
pts = [o.matrix_world @ V(c) for o in dms for c in o.bound_box]
mn = V([min(p[i] for p in pts) for i in range(3)]); mx_ = V([max(p[i] for p in pts) for i in range(3)])
thin = min(range(3), key=lambda i: (mx_ - mn)[i])
DRONE = bpy.data.objects.new('Drone', None); C_BEACH.objects.link(DRONE)
dr.parent = DRONE; dr.location = dr.location - (mn + mx_) / 2
if thin == 1: dr.rotation_euler = (math.radians(90), 0, 0); dr.location = Matrix.Rotation(math.radians(90), 3, 'X') @ dr.location
blade_m = mat_basic('PropBlur', '#f7e7a0', rough=0.4); blade_m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.35
for o in dms:
    if 'Yellow' in o.name:
        bpy.context.view_layer.update(); b_pts = [o.matrix_world @ V(c) for c in o.bound_box]
        bc = sum(b_pts, V()) / 8; ln = max((b_pts[i] - b_pts[j]).length for i in range(8) for j in range(8))
        if ln > 0.08:
            o.hide_render = True; o.hide_viewport = True
            bpy.ops.mesh.primitive_circle_add(vertices=40, radius=ln / 2, fill_type='NGON', location=bc)
            dsk = bpy.context.object; dsk.name = 'PropDisc'; link_to(dsk, C_BEACH); dsk.data.materials.append(blade_m)
            mw_ = dsk.matrix_world.copy(); dsk.parent = DRONE; dsk.matrix_world = mw_; dsk.visible_shadow = False
DP = [(1263, SEC_POS + fwP * 2.0 + V((0, 0, 1.6))), (1300, SEC_POS + fwP * 3.0 + V((0.6, 0, 3.6))), (1340, SEC_POS + fwP * 5.5 + V((1.6, 0, 5.8))),
      (1410, FAMC + V((-0.8, -3.6, 8.2))), (1630, FAMC + V((0.9, -10.5, 8.4)))]
fx = [pchip([p[0] for p in DP], [p[1][i] for p in DP]) for i in range(3)]
for f in range(1255, 1640, 2):
    DRONE.location = V([g(f) for g in fx]); DRONE.rotation_euler = (math.radians(5 * math.sin(f / 37)), math.radians(-6), math.radians(-95 + 6 * math.sin(f / 61)))
    DRONE.keyframe_insert('location', frame=f); DRONE.keyframe_insert('rotation_euler', frame=f)

# ================= neon outline shells on the live figures (their own silhouette edge glows; original colours kept)
def rim_glow(objs, name, ranges, peak=2.2, power=4.0):
    """neon edge glow on the figure's own silhouette (view-facing rim added to its own materials, original colours kept),
    faded in/out ~0.3 s while the VO names it"""
    k = None; done = set()
    for o in objs:
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if not m or m.name in done: continue
            done.add(m.name); Nn = m.node_tree.nodes; Ll = m.node_tree.links
            out = next(n for n in Nn if n.type == 'OUTPUT_MATERIAL' and n.is_active_output) if any(n.type == 'OUTPUT_MATERIAL' for n in Nn) else None
            if out is None or not out.inputs['Surface'].is_linked: continue
            src = out.inputs['Surface'].links[0].from_socket
            lw = Nn.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
            pw = Nn.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power; Ll.new(lw.outputs['Facing'], pw.inputs[0])
            kv = Nn.new('ShaderNodeValue'); kv.name = 'RimK'
            mu = Nn.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Ll.new(pw.outputs[0], mu.inputs[0]); Ll.new(kv.outputs[0], mu.inputs[1])
            em = Nn.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(NEON), 1); Ll.new(mu.outputs[0], em.inputs['Strength'])
            ad = Nn.new('ShaderNodeAddShader'); Ll.new(src, ad.inputs[0]); Ll.new(em.outputs[0], ad.inputs[1]); Ll.new(ad.outputs[0], out.inputs['Surface'])
            kk = kv.outputs[0]; kk.default_value = 0.0; kk.keyframe_insert('default_value', frame=1)
            for a_, b_ in ranges:
                for f, v in ((a_, 0), (a_ + 18, peak), (b_ - 18, peak), (b_, 0)):
                    kk.default_value = v; kk.keyframe_insert('default_value', frame=f)
rim_glow(list(YC.all_objects), 'Man', [(501, 592)])
rim_glow([KYM], 'Brother', [(827, 868)])
rim_glow([o for o in list(G1C.all_objects) + list(G2C.all_objects) if 'Shirt' in o.name or 'Body' in o.name], 'Girls', [(937, 1000)])

# ================= CAMERA
exec(open(os.path.join(HERE, 'camera.py')).read())

# ================= render settings + save
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.render.motion_blur_position = 'START'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.render.fps = 60; sc.frame_start, sc.frame_end = 1, FEND
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/WTF016_'
sc['FEND'] = FEND
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
