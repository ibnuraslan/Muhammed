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
POSE = [  # frame, lean, nod, turn, tilt
    (1, 16, 22, 4, -3), (40, 17, 24, -3, 2), (84, 18, 25, 2, 0), (300, 18, 25, 0, 0),
    (430, 18, 24, 0, 0), (446, 4, 10, -6, 4), (470, 2, 9, -10, 5), (505, 4, 10, -6, 3), (522, 17, 24, 0, 0),   # wary lean-back (head up, as at the end)
    (780, 17, 24, 0, 0), (799, 5, 11, 4, -4), (830, 4, 15, -2, -4), (850, 4, 9, 4, -2), (875, 5, 14, -3, -2), (914, 5, 11, 0, 0), (932, 18, 24, 0, 0),   # impressed nods, head up
    (990, 19, 25, 0, 0), (1040, 21, 28, -5, 3), (1080, 20, 27, 4, -2), (1089, 6, 13, 4, -2), (1118, 5, 15, -4, -3), (1158, 6, 12, 3, 0), (1176, 18, 24, 0, 0),   # cutaway: lifts his head, knowing look
    (1500, 19, 25, 0, 0), (1556, 18, 25, 0, 0), (1568, 4, 12, -4, 4), (1584, 0, 8, 4, 4), (1600, 1, 9, -6, 2),     # recoil
    (1612, 2, 8, 12, 0), (1630, 2, 8, -12, 0), (1648, 2, 8, 10, 0), (1666, 2, 9, -8, 0), (1684, 3, 10, 3, 0), (FEND, 4, 11, 0, 0)]  # head shake
for f, le, no, tu, ti in POSE: body_pose(f, le, no, tu, ti)
# breathing on top of the lean (Spine2 only, small)
for f in range(1, FEND + 1, 20):
    CH.key_pose(RIGO, f, {'Spine1': (LS * (6 + 1.2 * math.sin(f * 0.16)), 0, 0)})
# arms: relaxed at his sides, a slight bend (FK shoulders/elbows; no IK, no grips)
for f in (1, FEND):
    CH.key_pose(RIGO, f, {'LeftArm': (0, 0, 6), 'RightArm': (0, 0, -6), 'LeftForeArm': (0, 0, 0), 'RightForeArm': (0, 0, 0)})
for f, side in ((1, 'R'), (1, 'L')): CH.grip(RIGO, f, side, 'relaxed')
CH.EXPR['curious'] = {'brows_up': 0.55, 'smile_L': 0.35, 'vis_M': 0.2}
CH.EXPR['wary'] = {'brows_sad': 0.5, 'brows_up': 0.45, 'eyes_wide': 0.55, 'vis_O': 0.15}
CH.EXPR['impressed'] = {'brows_up': 0.8, 'vis_O': 0.35, 'smile': 0.3, 'eyes_wide': 0.3}
CH.EXPR['squintc'] = {'brows_down': 0.7, 'brows_angry': 0.2, 'vis_M': 0.3}
CH.EXPR['aghast'] = {'surprised': 1.3, 'eyes_wide': 0.8, 'brows_up': 0.6, 'vis_O': 0.5, 'frown': 0.3}
CH.EXPR['wry'] = {'smile_L': 0.55, 'brows_up': 0.55, 'annoyed': 0.2}
CH.face_beats(BODY, [(1, 'curious', 6), (60, 'focus', 14), (100, 'curious', 12), (440, 'wary', 8), (500, 'focus', 14), (800, 'impressed', 10),
                     (880, 'curious', 14), (995, 'squintc', 10), (1060, 'curious', 12), (1092, 'knowing', 10), (1150, 'halfsmile', 12), (1562, 'aghast', 6), (1594, 'aghast', 10),
                     (1625, 'wry', 18)], FEND)
CH.blinks(BODY, [52, 210, 380, 470, 690, 860, 1010, 1130, 1350, 1520, 1606, 1672])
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
    for a_, b_ in MAIN_SHOTS:
        for f, v in ((a_, d0 * 3.2), (b_ + 1, d0)):
            ob.data.bevel_depth = v; ob.data.keyframe_insert('bevel_depth', frame=f)
    for fc in iter_fcurves(ob.data.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
dsz = OB['DewDrop']; dsz.keyframe_insert('scale', frame=1); s0 = tuple(dsz.scale)
for a_, b_ in MAIN_SHOTS:
    dsz.scale = tuple(x * 1.8 for x in s0); dsz.keyframe_insert('scale', frame=a_); dsz.scale = s0; dsz.keyframe_insert('scale', frame=b_ + 1)
for fc in iter_fcurves(dsz.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
print('MAIN_SHOTS', MAIN_SHOTS)
