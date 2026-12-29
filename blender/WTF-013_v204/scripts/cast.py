# exec'd after anim.py. MAIN = the field naturalist: stands behind the web (+Y side) facing -Y, leans in over the clamped
# magnifier, hands relaxed at his sides (no grips). Then the magnifier is aimed along his eye line and clamped on a gooseneck stake.
C_CH = coll('CHAR')
P_ = 'mixamorig:'
GROOT, RIGO, BODY = CH.append_grafter(RIG, C_CH)
GROOT.location = (0.0, 0.44, -0.022); GROOT.rotation_euler = (0, 0, math.radians(-90))
vl.update()
def bw(name): b = RIGO.pose.bones[P_ + name]; return RIGO.matrix_world @ b.head
# ---- posture keys: Spine/Spine1/Spine2 lean (local X), Head/Neck (X nod, Y turn, Z tilt)
LEAN = os.environ.get('LEAN_SIGN', '1'); LS = float(LEAN)
def body_pose(f, lean, nod, turn=0.0, tilt=0.0):
    CH.key_pose(RIGO, f, {'Spine': (LS * lean * 0.35, 0, 0), 'Spine1': (LS * lean * 0.35, 0, 0), 'Spine2': (LS * lean * 0.3, 0, 0),
                          'Neck': (LS * nod * 0.4, turn * 0.4, tilt * 0.4), 'Head': (LS * nod * 0.6, turn * 0.6, tilt * 0.6)})
POSE = [  # frame, lean, nod, turn, tilt.  v204: each MAIN cutaway has its own action (director final review)
    (1, 16, 22, 4, -3), (40, 17, 24, -3, 2), (84, 18, 25, 2, 0), (300, 18, 25, 0, 0), (430, 18, 24, 0, 0),
    # C1 "next meal": leaning in at the lens, then a startled jolt back, head up, brows raised
    (446, 17, 23, 0, 0), (452, 11, 15, -3, 2), (461, 1, 2, -7, 4), (482, 0, 4, -9, 5), (506, 2, 6, -4, 3), (522, 17, 24, 0, 0),
    # C2 "...of dead insects to it": upright, then leans right in to the magnifier, nods
    (780, 17, 24, 0, 0), (800, 3, 8, 5, -3), (812, 4, 9, 3, -2), (846, 21, 27, 0, 0), (872, 22, 28, -3, 1), (894, 21, 26, 3, -1), (915, 21, 27, 0, 0), (932, 18, 24, 0, 0),
    (990, 19, 25, 0, 0), (1040, 21, 28, -5, 3), (1070, 18, 24, 0, 0),
    # C3 "it can remain inside the web": stands up a little and points at the web with his right hand, knowing look
    (1088, 6, 10, -4, 2), (1104, 7, 12, -9, 0), (1130, 6, 13, -6, -2), (1161, 6, 12, -4, 0), (1176, 18, 24, 0, 0),
    (1500, 19, 25, 0, 0), (1556, 18, 25, 0, 0),
    # C4 "eat that one, too": watching at the lens, recoils with a disgusted grimace, then leans back in to the magnifier
    (1562, 18, 25, 0, 0), (1569, 9, 12, 6, 4), (1584, 6, 9, 9, 5), (1602, 7, 10, 6, 3), (1628, 12, 18, 2, 1), (1662, 17, 23, -2, 0),
    (1690, 18, 24, 0, 0), (FEND, 18, 24, 1, 0)]
for f, le, no, tu, ti in POSE: body_pose(f, le, no, tu, ti)
# breathing on top of the lean (Spine2 only, small)
for f in range(1, FEND + 1, 20):
    CH.key_pose(RIGO, f, {'Spine1': (LS * (6 + 1.2 * math.sin(f * 0.16)), 0, 0)})
# arms: relaxed at his sides, a slight bend (FK shoulders/elbows; no IK, no grips)
for f in (1, FEND):
    CH.key_pose(RIGO, f, {'LeftArm': (0, 0, 6), 'RightArm': (0, 0, -6), 'LeftForeArm': (0, 0, 0), 'RightForeArm': (0, 0, 0)})
for f, side in ((1, 'R'), (1, 'L')): CH.grip(RIGO, f, side, 'relaxed')
# C3: right hand points at the web (solved FK: hand ~10 cm in front of the web, forearm aimed at the hub; limb-checked)
ARM_REST = {'RightArm': (0, 0, -6), 'RightForeArm': (0, 0, 0)}
ARM_POINT = {'RightArm': (37, -6, 34), 'RightForeArm': (-1, 0, 84)}
for f in (1060, 1094): CH.key_pose(RIGO, f, ARM_REST)
for f in (1112, 1150): CH.key_pose(RIGO, f, ARM_POINT)
CH.key_pose(RIGO, 1124, {'RightArm': (39, -6, 34), 'RightForeArm': (-1, 0, 80)})
CH.key_pose(RIGO, 1182, ARM_REST)
CH.grip(RIGO, 1096, 'R', 'relaxed'); CH.grip(RIGO, 1108, 'R', 'point'); CH.grip(RIGO, 1154, 'R', 'point'); CH.grip(RIGO, 1178, 'R', 'relaxed')
CH.EXPR['curious'] = {'brows_up': 0.55, 'smile_L': 0.35, 'vis_M': 0.2}
CH.EXPR['wary'] = {'brows_sad': 0.5, 'brows_up': 0.45, 'eyes_wide': 0.55, 'vis_O': 0.15}
CH.EXPR['impressed'] = {'brows_up': 0.8, 'vis_O': 0.35, 'smile': 0.3, 'eyes_wide': 0.3}
CH.EXPR['squintc'] = {'brows_down': 0.7, 'brows_angry': 0.2, 'vis_M': 0.3}
CH.EXPR['aghast'] = {'surprised': 1.3, 'eyes_wide': 0.8, 'brows_up': 0.6, 'vis_O': 0.5, 'frown': 0.3}
CH.EXPR['wry'] = {'smile_L': 0.55, 'brows_up': 0.55, 'annoyed': 0.2}
CH.EXPR['startle'] = {'brows_up': 1.0, 'eyes_wide': 0.9, 'surprised': 0.7, 'vis_O': 0.35}
CH.EXPR['disgust'] = {'frown': 0.9, 'brows_down': 0.55, 'brows_angry': 0.5, 'annoyed': 0.8, 'smile_R': 0.35, 'vis_E': 0.35}
CH.EXPR['disgust_soft'] = {'frown': 0.55, 'brows_down': 0.45, 'annoyed': 0.5, 'brows_angry': 0.25}
CH.face_beats(BODY, [(1, 'curious', 6), (60, 'focus', 14), (100, 'curious', 12), (440, 'focus', 6), (455, 'startle', 5), (492, 'wary', 10),
                     (520, 'focus', 14), (800, 'curious', 6), (840, 'focus', 10), (868, 'impressed', 8), (905, 'curious', 10),
                     (995, 'squintc', 10), (1060, 'curious', 12), (1092, 'knowing', 10), (1140, 'halfsmile', 12),
                     (1540, 'focus', 8), (1566, 'disgust', 5), (1604, 'disgust', 10), (1640, 'squintc', 14), (1676, 'disgust_soft', 14)], FEND)
CH.blinks(BODY, [52, 210, 380, 494, 690, 822, 1010, 1100, 1350, 1520, 1612, 1680])
vl.update()
sc.frame_set(1); vl.update()
EYE = (bw('LeftEye') + bw('RightEye')) / 2 if RIGO.pose.bones.get(P_ + 'RightEye') else bw('LeftEye')
sc.frame_set(470); vl.update(); EYE_W = bw('LeftEye').copy()
sc.frame_set(850); vl.update(); EYE_I = bw('LeftEye').copy()
sc.frame_set(1); vl.update()
print('EYE_W', tuple(EYE_W), 'EYE_I', tuple(EYE_I))
print('EYE f1', tuple(round(v, 3) for v in EYE), 'HEAD', tuple(round(v, 3) for v in bw('Head')))

# ---- magnifier: lens on MAIN's eye line to the caterpillar's start, clamped on a dark gooseneck from a stake in the planter
AW = W0 + V((-0.012, -0.004, -0.085))
d = (AW - EYE).normalized()
LC = EYE + (AW - EYE) * 0.40
MS = 0.62
mn, mx = MAG_BB; lens_local = V((0, 0, mx.z - (mx.x - mn.x) / 2))
q = d.to_track_quat('Y', 'Z')
MAGR.scale = (MS, MS, MS); MAGR.rotation_mode = 'QUATERNION'; MAGR.rotation_quaternion = q
MAGR.location = LC - (q.to_matrix() @ (lens_local * MS))
vl.update()
HANDLE_END = MAGR.matrix_world @ V((0, 0, mn.z))
print('LENS', tuple(round(v, 3) for v in LC), 'handle end', tuple(round(v, 3) for v in HANDLE_END))
pb_pts = [o.matrix_world @ V(c) for o in PB if o.type == 'MESH' for c in o.bound_box]
PB_TOP = max(p.z for p in pb_pts); print('PLANTER bbox', tuple(round(min(p[i] for p in pb_pts), 3) for i in range(3)), tuple(round(max(p[i] for p in pb_pts), 3) for i in range(3)))
M_GOOSE = mat_basic('Gooseneck', '#2E3236', rough=0.35, metal=0.8)
STAKE_B = V((-0.20, 0.10, PB_TOP - 0.05))
gn = tube_curve('Gooseneck', [tuple(HANDLE_END + (HANDLE_END - LC).normalized() * -0.01), tuple(HANDLE_END + V((-0.03, 0.0, -0.08))),
                              tuple(V((-0.16, 0.10, 1.10))), tuple(V((-0.20, 0.10, 0.75))), tuple(STAKE_B)], 0.0055, M_GOOSE)
gn.data.bevel_resolution = 4
# ribbed gooseneck look: wave bump along the tube
nt = M_GOOSE.node_tree; Nn = nt.nodes; wv = Nn.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 900.0
bmp = Nn.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.5; nt.links.new(wv.outputs['Fac'], bmp.inputs['Height'])
nt.links.new(bmp.outputs['Normal'], Nn['Principled BSDF'].inputs['Normal'])
clamp = tube_curve('Clamp', [tuple(HANDLE_END + (LC - HANDLE_END).normalized() * 0.03), tuple(HANDLE_END - (LC - HANDLE_END).normalized() * 0.012)], 0.009, M_GOOSE)
print('CAST_DONE')
# v203: one consistent hair look in every MAIN shot (director: no clay, dark near-black): the softer shading tested in v202
HN = bpy.data.materials['Main_Hair'].node_tree.nodes
HN['Math'].inputs[1].default_value = 0.35; HN['Map Range'].inputs['To Min'].default_value = 0.55; HN['Map Range'].inputs['To Max'].default_value = 0.85
HN['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.30; HN['Bump'].inputs['Strength'].default_value = 0.25
# v204: dark brown hair (director: not a black silhouette): lift the near-black texture to a dark brown floor, keep the strand variation
HT = bpy.data.materials['Main_Hair'].node_tree
HN['Map Range.001'].inputs['To Min'].default_value = 0.8; HN['Map Range.001'].inputs['To Max'].default_value = 1.3
lift = HN.new('ShaderNodeMix'); lift.data_type = 'RGBA'; lift.blend_type = 'LIGHTEN'; lift.inputs['Factor'].default_value = 1.0
lift.inputs[7].default_value = (*srgb('#2E1E14'), 1)
HT.links.new(HN['Mix'].outputs[2], lift.inputs[6]); HT.links.new(lift.outputs[2], HN['Principled BSDF'].inputs['Base Color'])
HN['Principled BSDF'].inputs['Coat Weight'].default_value = 0.0
# eye target that follows his head (camera aims here in MAIN shots)
EYET = bpy.data.objects.new('EyeTgt', None); C_CH.objects.link(EYET); EYET.parent = RIGO; EYET.parent_type = 'BONE'; EYET.parent_bone = P_ + 'Head'
vl.update(); sc.frame_set(1); vl.update()
EYET.matrix_world = Matrix.Translation(EYE); vl.update()
# MAIN + magnifier only in the MAIN shots: the macro inserts are separate close-ups of the web and leaves (director: physical scale)
MAIN_SHOTS = [(1, 58), (446, 506), (800, 915), (1088, 1161), (1562, FEND)]
for ob in [o for o in C_CH.all_objects if o.type == 'MESH'] + [o for o in MAG if o.type == 'MESH'] + [gn, clamp]:
    show_ranges(ob, MAIN_SHOTS)
# the web must read at human scale in the MAIN shots: silk drawn thicker there only (macro inserts keep the fine silk)
for ob in [o for o in bpy.data.objects if o.type == 'CURVE' and o.name.startswith('Web_')]:
    d0 = ob.data.bevel_depth; ob.data.bevel_depth = d0; ob.data.keyframe_insert('bevel_depth', frame=1)
    for a_, b_ in MAIN_SHOTS[:-1]:
        for f, v in ((a_, d0 * 3.2), (b_ + 1, d0)):
            ob.data.bevel_depth = v; ob.data.keyframe_insert('bevel_depth', frame=f)
    for fc in iter_fcurves(ob.data.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
dsz = OB['DewDrop']; dsz.keyframe_insert('scale', frame=1); s0 = tuple(dsz.scale)
for a_, b_ in MAIN_SHOTS[:-1]:
    dsz.scale = tuple(x * 1.8 for x in s0); dsz.keyframe_insert('scale', frame=a_); dsz.scale = s0; dsz.keyframe_insert('scale', frame=b_ + 1)
for fc in iter_fcurves(dsz.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
print('MAIN_SHOTS', MAIN_SHOTS)
# v204 face light (director: light his face, eyes readable): a soft key from the camera side, a little below eye level so the face
# reads while he looks down at the web, plus a warm rim from behind for the hair. Both light MAIN only (light linking), so the web,
# critters and set keep the v203 look.
def char_light(name, kind, energy, size, col, loc, aim):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = srgb(col)
    if kind == 'AREA': ld.shape = 'DISK'; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    tc = lo.constraints.new('TRACK_TO'); tc.target = EYET; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    lo.light_linking.receiver_collection = C_CH
    return lo
FACEKEY = char_light('FaceKey', 'AREA', float(os.environ.get('KEY_W', '4.5')), 0.45, '#FFE9D2', (0.42, -0.30, 1.50), EYET)
HAIRRIM = char_light('HairRim', 'AREA', float(os.environ.get('RIM_W', '4')), 0.30, '#FFF1DE', (-0.30, 0.95, 1.95), EYET)
FILLK = char_light('FaceFill', 'AREA', float(os.environ.get('FILL_W', '1.5')), 0.6, '#D8F0FF', (-0.45, -0.25, 1.55), EYET)
