# WTF-016 film part (exec'd from build.py: shares its namespace).
# ================= ROOM
PRINT_GAMMA = 2.0; PRINT_SAT = 2.2; PRINT_EMIT = 2.6     # calibrated: the print matches the live beach at the push-through cuts
sets.build_room(AS, C_ROOM, LOGO)
face = sets.build_canvas(C_ROOM, os.path.join(PH, 'photo.png'))
# hi-res inset over the family region (same camera, 4x density): mix by UV box
cm = face.material_slots[0].material; N = cm.node_tree.nodes; L = cm.node_tree.links; P = N['Principled BSDF']
base = N[cm['img']]
ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(os.path.join(PH, 'inset.png')); ti.extension = 'EXTEND'
tc = N.new('ShaderNodeTexCoord'); u0, u1, v0, v1 = INSET
mp = N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-u0 / (u1 - u0), -v0 / (v1 - v0), 0)
mp.inputs['Scale'].default_value = (1 / (u1 - u0), 1 / (v1 - v0), 1); L.new(tc.outputs['UV'], mp.inputs['Vector']); L.new(mp.outputs[0], ti.inputs['Vector'])
sp = N.new('ShaderNodeSeparateXYZ'); L.new(mp.outputs[0], sp.inputs[0])
def inr(sock):
    a = N.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = 0.004; L.new(sock, a.inputs[0])
    b = N.new('ShaderNodeMath'); b.operation = 'LESS_THAN'; b.inputs[1].default_value = 0.996; L.new(sock, b.inputs[0])
    c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY'; L.new(a.outputs[0], c.inputs[0]); L.new(b.outputs[0], c.inputs[1]); return c.outputs[0]
mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L.new(inr(sp.outputs['X']), mk.inputs[0]); L.new(inr(sp.outputs['Y']), mk.inputs[1])
mxi = N.new('ShaderNodeMix'); mxi.data_type = 'RGBA'; L.new(mk.outputs[0], mxi.inputs['Factor'])
lk = [l for l in L if l.to_socket == P.inputs['Base Color']][0]; srcs = lk.from_socket; L.remove(lk)
L.new(srcs, mxi.inputs[6]); L.new(ti.outputs['Color'], mxi.inputs[7])
# the textures are display-referred (AgX-rendered): undo the tone curve so the print matches the live 3D beach (gamma + saturation)
gm = N.new('ShaderNodeGamma'); gm.name = 'PrintGamma'; gm.inputs['Gamma'].default_value = PRINT_GAMMA; L.new(mxi.outputs[2], gm.inputs[0])
hs = N.new('ShaderNodeHueSaturation'); hs.name = 'PrintSat'; hs.inputs['Saturation'].default_value = PRINT_SAT; L.new(gm.outputs[0], hs.inputs['Color'])
bm = N.new('ShaderNodeMix'); bm.data_type = 'RGBA'; bm.blend_type = 'MULTIPLY'; bm.inputs['Factor'].default_value = 1.0
L.new(hs.outputs['Color'], bm.inputs[6]); bm.inputs[7].default_value = (0.25, 0.25, 0.25, 1); L.new(bm.outputs[2], P.inputs['Base Color'])
P.inputs['Specular IOR Level'].default_value = 0.2
L.new(hs.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = PRINT_EMIT

S_CAN = CANVAS['w'] / GW          # ground -> canvas scale
def ground_to_canvas(p):
    u, v = ground_to_uv(p); return canvas_point(u, v)

# room lights: warm window key (right), soft cool fill from the camera side, sunlit door spill (left), ceiling bounce
area('L_Win', 420, 1.6, (2.3, 1.9, 2.0), (-0.4, 2.2, 1.2), '#fff0d8', shape='SQUARE')
area('L_Fill', 260, 2.6, (0.0, -1.2, 2.2), (0.0, 2.5, 1.3), '#e8f7ff')
area('L_Door', 380, 1.4, (-3.4, 0.95, 1.9), (-1.8, 0.95, 0.9), '#fff3dc')
area('L_DoorFace', 160, 1.2, (-1.2, 0.6, 1.9), (-2.6, 0.95, 1.5), '#ffffff')
area('L_Ceil', 140, 3.0, (0.0, 1.0, 2.6), (0.0, 1.0, 0.0), '#ffffff')
area('L_Canvas', 140, 1.4, (0.0, 1.6, 2.5), (0.0, 2.98, 1.5), '#ffffff')
area('L_Porch', 600, 3.0, (-5.0, 0.9, 3.0), (-3.6, 1.0, 0.8), '#fff6e6', C=C_ROOM)

# ================= CAST: MAIN (the father) and WOMAN (an adult daughter)
MR, MRIG, MBODY, MC = append_char(MAINB, 'Main', C_CH, 'MAIN_ROOT')
hm = bpy.data.materials.get('Main_Hair')
if hm:
    N2 = hm.node_tree.nodes; L2 = hm.node_tree.links; P2 = next(n for n in N2 if n.type == 'BSDF_PRINCIPLED')
    lk2 = [l for l in L2 if l.to_node == P2 and l.to_socket.name == 'Base Color']
    if lk2:
        s2 = lk2[0].from_socket; m2 = N2.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1.0
        L2.new(s2, m2.inputs[6]); m2.inputs[7].default_value = (*srgb('#4a3a2c'), 1); L2.new(m2.outputs[2], P2.inputs['Base Color'])
    P2.inputs['Sheen Weight'].default_value = 0.08
WR, WRIG, WBODY, WC = append_char(WOMB, 'Woman', C_CH, 'WOMAN_ROOT')
Y_, Z_, X_ = (0, 1, 0), (0, 0, 1), (1, 0, 0)
MAT_STAND = V((MAT_POS.x - 0.17, MAT_POS.y, -0.022))
POS_B = V((-0.98, 2.50, -0.022)); ROT_B = -38.0
POS_W = V((1.00, 2.50, -0.018)); ROT_W = -142.0
POS_PORCH = V((-3.75, 1.20, -0.018)); ROT_PORCH = 0.0
def place(root, f, p, rz):
    root.location = p; root.rotation_euler = (0, 0, math.radians(rz))
    root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
place(MR, 1, MAT_STAND, 0); place(MR, 431, MAT_STAND, 0); place(MR, 432, POS_B, ROT_B)
place(WR, 1, POS_PORCH, ROT_PORCH); place(WR, 431, POS_PORCH, ROT_PORCH); place(WR, 432, POS_W, ROT_W)
for o in (MR, WR):
    for fc in iter_fcurves(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# WOMAN is not on screen in S3 (side-by-side of MAIN + print) except at the frame edge: keep her there (she is in the room)
mperf.palm_info(MRIG)
TM = add_ik(MRIG, C_CH, 'M')
def body(rig, f, rots, off=(0, 0, 0)): mperf.key_body(rig, f, rots, off)
def look(yaw=0.0, pitch=0.0, lean=0.0, side=0.0, tw=0.0):
    """yaw +left (deg, spread over spine/neck/head), pitch +down, lean = forward bend at the hips, side = lateral lean (+ to his left)"""
    r = []
    if lean: r += [('Hips', Y_, lean), ('LeftUpLeg', Y_, -lean), ('RightUpLeg', Y_, -lean)]
    if side: r += [('Spine', X_, -side * 0.5), ('Spine1', X_, -side * 0.5)]
    r += [('Spine1', Z_, yaw * 0.15 + tw), ('Spine2', Z_, yaw * 0.2), ('Neck', Z_, yaw * 0.3), ('Head', Z_, yaw * 0.35),
          ('Neck', Y_, pitch * 0.4), ('Head', Y_, pitch * 0.6)]
    return r
# ---- MAIN body timeline
MB = [  # (frame, look kwargs)
    (1, dict(yaw=-25, pitch=-6)), (40, dict(yaw=-32, pitch=-8)), (90, dict(yaw=10, pitch=-4)), (140, dict(yaw=28, pitch=-6)), (186, dict(yaw=12, pitch=-2)),
    (187, dict(yaw=-8, pitch=0)), (205, dict(yaw=-6, pitch=0)), (214, dict(yaw=34, pitch=-2)), (226, dict(yaw=30, pitch=-3)), (238, dict(yaw=12, pitch=0)),
    (252, dict(yaw=40, pitch=-6, lean=3)), (330, dict(yaw=44, pitch=-6, lean=5)), (431, dict(yaw=46, pitch=-5, lean=6)),
    # S3 at the canvas (rooted -38 deg: the canvas is ~50 deg to his left)
    (432, dict(yaw=48, pitch=4, lean=4)), (470, dict(yaw=52, pitch=6, lean=6, side=3)), (524, dict(yaw=55, pitch=5, lean=10, side=6)),
    (580, dict(yaw=56, pitch=4, lean=12, side=7)), (612, dict(yaw=30, pitch=0, lean=8, side=4)), (630, dict(yaw=-4, pitch=-2, lean=4)), (658, dict(yaw=-6, pitch=-2, lean=3)),
    # S4 two-shot: looks at her (right, -yaw), back to the print
    (659, dict(yaw=40, pitch=3, lean=4)), (700, dict(yaw=46, pitch=4, lean=6)), (740, dict(yaw=-30, pitch=0, lean=3)), (775, dict(yaw=-34, pitch=0, lean=2)),
    (805, dict(yaw=48, pitch=5, lean=8, side=4)), (868, dict(yaw=50, pitch=5, lean=9, side=4)),
    (869, dict(yaw=48, pitch=4, lean=6)), (960, dict(yaw=40, pitch=2, lean=4)), (1000, dict(yaw=10, pitch=4, lean=2)), (1079, dict(yaw=14, pitch=2)),
    # S6 phone call: confused, listening, then looks up at the print
    (1080, dict(yaw=-6, pitch=18)), (1130, dict(yaw=-10, pitch=22, tw=-4)), (1175, dict(yaw=-12, pitch=20, tw=-4)), (1220, dict(yaw=-8, pitch=16)),
    (1250, dict(yaw=40, pitch=-4)), (1296, dict(yaw=48, pitch=-6)),
    # S9 back in the room: looks at the print, at her, then turns to the camera with a disbelieving grin, head shake
    (1787, dict(yaw=46, pitch=-2, lean=4)), (1850, dict(yaw=40, pitch=0, lean=3)), (1900, dict(yaw=-38, pitch=0)), (1950, dict(yaw=-30, pitch=0)),
    (1990, dict(yaw=44, pitch=-2)), (2025, dict(yaw=6, pitch=0)), (2045, dict(yaw=-8, pitch=0)), (2060, dict(yaw=7, pitch=0)), (2078, dict(yaw=-6, pitch=0)),
    (2100, dict(yaw=2, pitch=-2)), (2160, dict(yaw=18, pitch=-2)), (FEND, dict(yaw=24, pitch=-2)),
]
for f, kw in MB:
    body(MRIG, f, look(**kw))
# breathing / idle sway on the hips (small, continuous)
# ---- MAIN arms: relaxed rest (arms down); S3 left-hand point (no contact), S6 phone at the right ear
def shoulder(rig, s):
    bpy.context.view_layer.update(); return rig.matrix_world @ rig.pose.bones['mixamorig:' + ('Left' if s == 'L' else 'Right') + 'Arm'].head
def relax(T, s, f):
    tgt, po, ik, cr = T[s]; ik.influence = 0; ik.keyframe_insert('influence', frame=f); cr.influence = 0; cr.keyframe_insert('influence', frame=f)
for s in 'LR':
    relax(TM, s, 1)
grip(MRIG, 1, 'L', 'relaxed'); grip(MRIG, 1, 'R', 'relaxed')
def fwd_of(rz): return V((math.cos(math.radians(rz)), math.sin(math.radians(rz)), 0))
# S3 point at the young-MAIN figure on the print (f548 up, hold, f620 down)
PT = ground_to_canvas(YR.location)
def point_at(f, tgt, reach=0.25):
    sc.frame_set(f); sh = shoulder(MRIG, 'L'); d = (tgt - sh).normalized()
    tip = sh + d * reach
    M = mperf.hand_rot('L', d, V((0, 0, -1)))
    key_ik_m(TM, 'L', f, tip, M, sh + V((0, 0, -0.45)) + fwd_of(ROT_B - 90) * 0.25)
relax(TM, 'L', 562)
point_at(578, PT); point_at(606, PT); grip(MRIG, 562, 'L', 'relaxed'); grip(MRIG, 578, 'L', 'point'); grip(MRIG, 606, 'L', 'point')
relax(TM, 'L', 632); grip(MRIG, 632, 'L', 'relaxed')
# S6 phone: in the right hand from the start of S6, raised to the right ear by f1150, held to f1296
def head_pt(off):
    bpy.context.view_layer.update(); hb = MRIG.pose.bones['mixamorig:Head']; Mh = MRIG.matrix_world @ hb.matrix
    return Mh @ V(off), Mh.to_3x3()
def phone_hand(f, up):
    sc.frame_set(f)
    rz = ROT_B; fw = fwd_of(rz); rt = fwd_of(rz - 90)
    sh = shoulder(MRIG, 'R')
    if up:
        ear = sh + V((0, 0, 0.20)) + rt * 0.06 + fw * 0.02
        M = mperf.hand_rot('R', V((0, 0, 1)) + fw * 0.35, -rt)        # fingers up, palm facing the head
        key_ik_m(TM, 'R', f, ear, M, sh + V((0, 0, -0.35)) + rt * 0.35 - fw * 0.15)
    else:
        lo = sh + V((0, 0, -0.30)) + fw * 0.32 + rt * 0.02
        M = mperf.hand_rot('R', fw + V((0, 0, 0.2)), V((0, 0, 1)) + rt * 0.3)  # palm up, phone screen to his face
        key_ik_m(TM, 'R', f, lo, M, sh + V((0, 0, -0.45)) + rt * 0.3)
relax(TM, 'R', 1060)
phone_hand(1080, False); phone_hand(1150, False); phone_hand(1296, False)
grip(MRIG, 1060, 'R', 'relaxed'); grip(MRIG, 1080, 'R', 'cup'); grip(MRIG, 1296, 'R', 'cup')
relax(TM, 'R', 1297); grip(MRIG, 1297, 'R', 'relaxed')
for o in (MRIG,) + tuple(TM['L'][:2]) + tuple(TM['R'][:2]): set_interp(o, 'BEZIER')
# the phone (Sketchfab CC-BY), bone-parented to the right hand, visible in S6 only
phr, phms = import_glb(os.path.join(AS, 'glb', 'phone.glb'), C_CH, 'PhoneImp', target_size=0.150, axis='max')
PHONE = bake_root(phr, C_CH, 'Phone')
sc.frame_set(1150); bpy.context.view_layer.update()
hb = MRIG.pose.bones['mixamorig:RightHand']; Mh = MRIG.matrix_world @ hb.matrix
M3 = Mh.to_3x3().normalized(); Yh = M3.col[1].normalized()
_, Yp, Np = mperf.PALM['R']
# palm normal in the current pose: rest palm normal rotated by the hand's rotation since rest
Nh = (M3 @ (mperf.PALM['R'][0].inverted() @ Np)).normalized()
dims = PHONE.dimensions; ax_long = max(range(3), key=lambda i: dims[i]); ax_thin = min(range(3), key=lambda i: dims[i])
PHONE.parent = MRIG; PHONE.parent_type = 'BONE'; PHONE.parent_bone = 'mixamorig:RightHand'
bpy.context.view_layer.update()
# orientation: long axis along the fingers, screen (thin axis) facing away from the palm
cols = [None, None, None]
cols[ax_long] = Yh; cols[ax_thin] = Nh
rest = 3 - ax_long - ax_thin; cols[rest] = cols[(rest + 1) % 3].cross(cols[(rest + 2) % 3]).normalized() if cols[(rest + 1) % 3] is not None and cols[(rest + 2) % 3] is not None else Yh.cross(-Nh)
Mrot = Matrix((cols[0], cols[1], cols[2])).transposed()
loc = Mh.translation + Yh * 0.075 + Nh * 0.030
PHONE.matrix_world = Matrix.Translation(loc) @ Mrot.to_4x4() @ Matrix.Diagonal((*PHONE.scale, 1))
show_ranges(PHONE, [(1080, 1296)], FEND)
# lit call screen (icons only, no text) on the palm-up face of the phone, bone-parented like the phone
scr = sets.img_mat('CallScreen', os.path.join(HERE, '..', 'timing', 'callscreen.png'), rough=0.3, emit=1.6)
bpy.ops.mesh.primitive_plane_add(size=1); SCR = bpy.context.object; SCR.name = 'PhoneScreen'; link_to(SCR, C_CH); SCR.data.materials.append(scr)
ln_, wd_ = sorted(PHONE.dimensions)[2], sorted(PHONE.dimensions)[1]
SCR.parent = MRIG; SCR.parent_type = 'BONE'; SCR.parent_bone = 'mixamorig:RightHand'; bpy.context.view_layer.update()
Xs = Nh.cross(Yh).normalized()
SCR.matrix_world = Matrix.Translation(loc + Nh * (sorted(PHONE.dimensions)[0] / 2 + 0.0015)) @ Matrix((Xs, Yh, Nh)).transposed().to_4x4() @ Matrix.Diagonal((wd_ * 0.9, ln_ * 0.9, 1, 1))
show_ranges(SCR, [(1080, 1296)], FEND)

# ---- WOMAN (adult daughter): S1 on the porch behind him, S3-S9 right of the print
TW = add_ik(WRIG, C_CH, 'W')
for s in 'LR': relax(TW, s, 1)
grip(WRIG, 1, 'L', 'relaxed'); grip(WRIG, 1, 'R', 'relaxed')
WB = [(1, dict(yaw=10, pitch=-4)), (90, dict(yaw=-20, pitch=-4)), (186, dict(yaw=5, pitch=-4)), (431, dict(yaw=20)),
      (432, dict(yaw=-50, pitch=4)), (659, dict(yaw=-50, pitch=4, lean=3)), (700, dict(yaw=-54, pitch=6, lean=9, side=-5)), (745, dict(yaw=30, pitch=0, lean=4)),
      (780, dict(yaw=32, pitch=0, lean=3)), (808, dict(yaw=-55, pitch=6, lean=10, side=-5)), (868, dict(yaw=-55, pitch=6, lean=10, side=-5)),
      (869, dict(yaw=-52, pitch=5, lean=8)), (975, dict(yaw=-10, pitch=8, lean=4)), (1010, dict(yaw=30, pitch=14, lean=2)), (1040, dict(yaw=24, pitch=4)), (1079, dict(yaw=10)),
      (1080, dict(yaw=40, pitch=0)), (1200, dict(yaw=46, pitch=2)), (1296, dict(yaw=-40, pitch=-4)),
      (1787, dict(yaw=-50, pitch=-2, lean=3)), (1880, dict(yaw=-46, pitch=0)), (1905, dict(yaw=36, pitch=0)), (1960, dict(yaw=40, pitch=-2)),
      (2010, dict(yaw=-44, pitch=-2)), (2060, dict(yaw=30, pitch=0)), (FEND, dict(yaw=36, pitch=0))]
for f, kw in WB:
    body(WRIG, f, look(**{k: (-v if k == 'side' else v) for k, v in kw.items()}) if False else look(**kw))
set_interp(WRIG, 'BEZIER')

# ---- faces: expression every ~0.3-0.5 s on story beats, blinks
for k, v in list(EXPR.items()): EXPR[k] = {kk: min(1.5, vv * 1.4) for kk, vv in v.items()}
FBM = [(2, 'smile', 8), (40, 'grin', 10), (100, 'warm', 10), (150, 'halfsmile', 8),
       (190, 'calm', 6), (212, 'eyeswide', 4), (226, 'surprise', 6), (260, 'focus', 8), (330, 'squint', 8), (400, 'think', 8),
       (432, 'focus', 6), (470, 'eyeswide', 6), (525, 'disbelief', 6), (560, 'surprise', 6), (614, 'eyeswide', 4), (632, 'disbelief', 6),
       (660, 'eyeswide', 6), (742, 'talk_O', 6), (762, 'delight', 6), (806, 'surprise', 6), (840, 'grin', 8),
       (870, 'think', 8), (960, 'halfsmile', 8), (1000, 'grin', 8), (1050, 'smile', 8),
       (1080, 'worried', 6), (1110, 'focus', 6), (1150, 'worried', 6), (1190, 'think', 8), (1230, 'talk_O', 6), (1260, 'eyeswide', 6),
       (1787, 'disbelief', 6), (1850, 'eyeswide', 6), (1900, 'talk_O', 6), (1950, 'delight', 6), (2000, 'disbelief', 6), (2025, 'grin', 6),
       (2060, 'smile', 8), (2120, 'grin', 8), (2180, 'smile', 8)]
face_beats(MBODY, FBM, FEND, cap={'happy': 0.6, 'eyes_wide': 0.7})
blinks(MBODY, [70, 160, 300, 420, 520, 700, 900, 1040, 1180, 1270, 1830, 1940, 2090, 2190])
FBW = [(2, 'smile', 8), (100, 'warm', 8), (432, 'focus', 6), (660, 'eyeswide', 6), (702, 'surprise', 6), (746, 'delight', 6), (770, 'laugh', 6),
       (808, 'grin', 6), (870, 'focus', 6), (920, 'eyeswide', 6), (975, 'delight', 6), (1010, 'laugh', 6), (1050, 'smile', 8),
       (1080, 'think', 8), (1200, 'focus', 8), (1787, 'eyeswide', 6), (1905, 'laugh', 6), (1960, 'grin', 6), (2010, 'delight', 6), (2060, 'laugh', 6), (2120, 'smile', 8)]
face_beats(WBODY, FBW, FEND, cap={'happy': 0.7, 'eyes_wide': 0.7})
blinks(WBODY, [50, 250, 480, 690, 860, 1000, 1150, 1830, 1990, 2150])
JAW = MRIG.pose.bones.get('mixamorig:Jaw')
if JAW:
    JAW.rotation_mode = 'QUATERNION'
    for f, d in ((1, 0), (520, 0), (532, 5), (560, 7), (600, 4), (640, 1), (1225, 0), (1235, 4), (1255, 2), (1260, 0), (1895, 0), (1905, 4), (1925, 1), (FEND, 0)):
        JAW.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-d)); JAW.keyframe_insert('rotation_quaternion', frame=f)

# ================= DRONE (Sketchfab CC-BY): flies up over the water in S7; prop blur discs
dr, dms = import_glb(os.path.join(AS, 'glb', 'drone.glb'), C_BEACH, 'DroneImp', target_size=0.55, axis='max')
bpy.context.view_layer.update()
pts = [o.matrix_world @ V(c) for o in dms for c in o.bound_box]
mn = V([min(p[i] for p in pts) for i in range(3)]); mx_ = V([max(p[i] for p in pts) for i in range(3)])
thin = min(range(3), key=lambda i: (mx_ - mn)[i])
DRONE = bpy.data.objects.new('Drone', None); C_BEACH.objects.link(DRONE)
ctr = (mn + mx_) / 2
dr.parent = DRONE; dr.location = dr.location - ctr
if thin == 1: dr.rotation_euler = (math.radians(90), 0, 0); dr.location = Matrix.Rotation(math.radians(90), 3, 'X') @ dr.location
blade_m = mat_basic('PropBlur', '#f7e7a0', rough=0.4)
P3 = blade_m.node_tree.nodes['Principled BSDF']; P3.inputs['Alpha'].default_value = 0.35
for o in dms:
    if 'Yellow' in o.name and o.dimensions[ (0, 1, 2)[0] ] < 1e9:
        bpy.context.view_layer.update()
        b_pts = [o.matrix_world @ V(c) for c in o.bound_box]
        bc = sum(b_pts, V()) / 8; ln = max((b_pts[i] - b_pts[j]).length for i in range(8) for j in range(8))
        if ln > 0.08:
            o.hide_render = True; o.hide_viewport = True
            bpy.ops.mesh.primitive_circle_add(vertices=40, radius=ln / 2, fill_type='NGON', location=bc)
            dsk = bpy.context.object; dsk.name = 'PropDisc'; link_to(dsk, C_BEACH); dsk.data.materials.append(blade_m)
            mw_ = dsk.matrix_world.copy(); dsk.parent = DRONE; dsk.matrix_world = mw_
            dsk.visible_shadow = False
# path: starts low behind the family (seen from above at the push-through), rises toward the photo point, banks to the houses
DP = [(1297, FAMC + V((1.0, -2.6, 2.2))), (1340, FAMC + V((0.9, -0.3, 5.2))), (1385, FAMC + V((0.8, -1.0, 7.6))), (1440, FAMC + V((-3.0, -0.4, 9.0))), (1513, FAMC + V((-5.7, 0.0, 8.6))), (1786, FAMC + V((-9.0, 1.0, 9.0)))]
fx = [pchip([p[0] for p in DP], [p[1][i] for p in DP]) for i in range(3)]
for f in range(1290, 1790, 2):
    DRONE.location = V([g(f) for g in fx]); DRONE.rotation_euler = (math.radians(6 * math.sin(f / 40)), math.radians(-8), math.radians(80 + 0.05 * (f - 1297)))
    DRONE.keyframe_insert('location', frame=f); DRONE.keyframe_insert('rotation_euler', frame=f)

# ================= DEVICES: yellow highlight rings (camera-facing), viewfinder brackets (S8)
cam_data = bpy.data.cameras.new('Cam'); CAM = bpy.data.objects.new('Cam', cam_data); sc.collection.objects.link(CAM); sc.camera = CAM
def pop_scale(o, on_off, r):
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=1)
    for a, b in on_off:
        for f, k in ((a, 0), (a + 5, 1.2), (a + 9, 1.0), (b - 6, 1.0), (b, 0)):
            o.scale = (r * k,) * 3; o.keyframe_insert('scale', frame=f)
def ring_dev(name, target_loc_fn, r, on_off, col='#ffd21f', thick=0.06):
    piv = bpy.data.objects.new(name, None); C_DEV.objects.link(piv)
    if callable(target_loc_fn):
        target_loc_fn(piv)
    else:
        piv.location = target_loc_fn
    tt = piv.constraints.new('TRACK_TO'); tt.target = CAM; tt.track_axis = 'TRACK_Z'; tt.up_axis = 'UP_Y'
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=thick, major_segments=96, minor_segments=10)
    t = bpy.context.object; t.name = name + '_Ring'; link_to(t, C_DEV); t.parent = piv
    t.data.materials.append(emit_mat(name + '_M', col, 3.0)); t.visible_shadow = False
    pop_scale(t, on_off, r); return piv, t
def on_canvas(p, fwd=0.012): return p + V((0, -fwd, 0))
P_M = ground_to_canvas(YR.location); P_K = ground_to_canvas(KID.location); P_G1 = ground_to_canvas(G1R.location); P_G2 = ground_to_canvas(G2R.location)
R_FIG = 0.045                        # ~4.5 cm on the print
ring_dev('R_Man1', on_canvas(P_M), R_FIG, [(457, 650)])
def head_follow(rig, dz=0.05):
    def f(piv):
        cl = piv.constraints.new('COPY_LOCATION'); cl.target = rig; cl.subtarget = 'mixamorig:Head'; cl.head_tail = 0.4
    return f
ring_dev('R_Face', head_follow(MRIG), 0.17, [(614, 658)], thick=0.045)
ring_dev('R_Kid', on_canvas(P_K), R_FIG * 0.8, [(803, 868)])
ring_dev('R_Girl', on_canvas(P_G1), R_FIG * 0.9, [(917, 1000)])
ring_dev('R_Man9', on_canvas(P_M), R_FIG, [(2003, 2085)])
# viewfinder corner brackets, parented to the camera (S8): close in on "captured" f1586, flash on the shutter f1626
BR = []
brm = emit_mat('Bracket_M', '#ffffff', 2.5)
for i, (sx, sy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
    piv = bpy.data.objects.new(f'BrPiv{i}', None); C_DEV.objects.link(piv); piv.parent = CAM
    for j, (w_, h_) in enumerate(((0.012, 0.0016), (0.0016, 0.012))):
        bpy.ops.mesh.primitive_plane_add(size=1); b = bpy.context.object; b.name = f'Br{i}{j}'; link_to(b, C_DEV)
        b.scale = (w_, h_, 1); b.parent = piv; b.location = (-sx * w_ / 2 if j == 0 else 0, -sy * h_ / 2 if j == 1 else 0, 0)
        b.data.materials.append(brm); b.visible_shadow = False
    BR.append((piv, sx, sy))
for piv, sx, sy in BR:
    for f, k, z in ((1, 0.0, 1.0), (1580, 0.0, 1.0), (1586, 1.35, 1.0), (1600, 1.0, 1.0), (1780, 1.0, 1.0), (1786, 0.0, 1.0)):
        # frame at 0.1 m in front of the lens: half sizes of the view at lens 35 portrait (vertical 36 mm)
        hh = 0.1 * 18 / 35 * 0.62; hw = hh * 9 / 16
        piv.location = (sx * hw * (k if k else 1.0), sy * hh * (k if k else 1.0), -0.1); piv.keyframe_insert('location', frame=f)
        piv.scale = (1, 1, 1) if k else (0, 0, 0); piv.keyframe_insert('scale', frame=f)
nd = brm.node_tree.nodes['E']
for f, v in ((1, 2.5), (1624, 2.5), (1626, 9.0), (1630, 2.5)):
    nd.inputs['Strength'].default_value = v; nd.inputs['Strength'].keyframe_insert('default_value', frame=f)

# ================= CAMERA
exec(open(os.path.join(HERE, 'camera.py')).read())

# ================= visibility per set (speed + no stray geometry): beach hidden in room shots and vice versa is not needed
# (sets are 300 m apart); the family + drone stay. Render settings + save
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
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/f_'
sc['FEND'] = FEND
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
