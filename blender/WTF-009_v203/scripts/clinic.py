# WTF-009 v202 clinic (exec'd from build.py; uses its globals): a copy of the lab room at CO, a treatment couch with a
# cantilevered top (pedestal at the head end), a ring magnet on floor rails that slides over the patient (OLDER, lying), a console
# with a dial for MAIN. Director audit Dec 28: "a patient lying with the magnet ring AROUND their body, MAIN operating it".
CO = V((0.0, 12.0, 0.0))
C_CLI = coll('CLINIC'); C_PAT = coll('PATIENT')
SKIP = ('Bench_', 'Microscope', 'Tube', 'Flask', 'Petri', 'Mon_', 'Monitor', 'L_')
def skip(o):
    p = o
    while p is not None:
        if p.name.startswith(SKIP) or p.type in ('LIGHT', 'CAMERA'): return True
        p = p.parent
    return False
mp = {}
for o in list(C_LAB.all_objects):
    if skip(o): continue
    n = o.copy(); n.name = 'CL_' + o.name; C_CLI.objects.link(n); mp[o] = n
for o, n in mp.items():
    if o.parent is not None and o.parent in mp:
        n.parent = mp[o.parent]; n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    elif o.parent is None:
        n.location = o.location + CO
    if n.animation_data: n.animation_data_clear()
CMX = ROOTX                       # MAIN's root in the clinic: (CMX, CO.y)
CCX = CMX + 1.15                   # couch centre line (x); the couch runs along y
TOPZ = 0.75
pad = mat_basic('CouchPad', '#7fd0d6', rough=0.55, coat=0.1)
frame_m = mat_basic('CouchFrame', '#e9eef0', rough=0.35, coat=0.4)
box('Couch_Top', (0.60, 1.86, 0.07), CO + V((CCX, 0.04, TOPZ - 0.06)), frame_m, 0.012, C_CLI)
box('Couch_Pad', (0.56, 1.80, 0.05), CO + V((CCX, 0.04, TOPZ - 0.025)), pad, 0.02, C_CLI)
box('Couch_Pedestal', (0.30, 0.26, TOPZ - 0.09), CO + V((CCX, 0.82, (TOPZ - 0.09) / 2)), frame_m, 0.02, C_CLI)
box('Couch_Base', (0.56, 0.40, 0.04), CO + V((CCX, 0.82, 0.02)), teal, 0.01, C_CLI)
# ring magnet on rails: parked past the foot end, slides to the chest on "magnets"
RR = bpy.data.objects.new('ClinicRing', None); C_CLI.objects.link(RR); RR.location = CO + V((CCX, -1.30, 0))
RZ = TOPZ + 0.13
bpy.ops.mesh.primitive_torus_add(major_radius=0.50, minor_radius=0.08, major_segments=96, minor_segments=24, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
rg = bpy.context.object; rg.name = 'ClinicRing_Housing'; link_to(rg, C_CLI); rg.data.materials.append(white); rg.parent = RR; rg.location = (0, 0, RZ)
for p in rg.data.polygons: p.use_smooth = True
CCOIL = bpy.data.objects.new('ClinicRing_Coil', None); C_CLI.objects.link(CCOIL); CCOIL.parent = RR; CCOIL.location = (0, 0, RZ)
for k in range(16):
    a = 2 * math.pi * k / 16
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.022, location=(0, 0, 0))
    o = bpy.context.object; o.name = 'ClinicCoil%d' % k; link_to(o, C_CLI); o.scale = (1.0, 0.7, 2.4)
    o.data.materials.append(coil_m); o.parent = CCOIL
    o.location = V((0.425 * math.cos(a), 0, 0.425 * math.sin(a))); o.rotation_euler = (0, -a, 0)
    for p in o.data.polygons: p.use_smooth = True
for sx in (-1, 1):
    o = box('ClinicRing_Leg%d' % sx, (0.06, 0.10, RZ - 0.36), V((0, 0, 0)), teal, 0.01, C_CLI); o.parent = RR; o.location = (sx * 0.41, 0, (RZ - 0.36) / 2)
    o = box('ClinicRing_Shoe%d' % sx, (0.10, 0.22, 0.04), V((0, 0, 0)), frame_m, 0.01, C_CLI); o.parent = RR; o.location = (sx * 0.41, 0, 0.05)
    box('ClinicRail%d' % sx, (0.06, 2.10, 0.03), CO + V((CCX + sx * 0.41, -0.55, 0.015)), mat_basic('RailGrey', '#9aa6ad', rough=0.3, metal=0.6), 0.005, C_CLI)
RING_Y0, RING_Y1 = -1.30, 0.47
for f, y in ((1, RING_Y0), (880, RING_Y0), (950, RING_Y1), (FEND, RING_Y1)):
    RR.location = CO + V((CCX, y, 0)); RR.keyframe_insert('location', frame=f)
for fc in iter_fcurves(RR.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.easing = 'AUTO'
# console (MAIN's right hand), same reach as the lab dial
CBc = CO + V((CMX + 0.45, -0.30, 0.0))
box('Console_Ped', (0.085, 0.22, 1.09), CBc + V((-0.0145, 0.0, 0.545)), white, 0.012, C_CLI)
box('Console_Panel', (0.004, 0.18, 0.08), CBc + V((0.0305, 0.0, 1.02)), teal, 0.002, C_CLI)
DIALc = CBc + V((-0.02, 0.02, 1.09 + 0.012))
dialc = cyl('Console_Dial', 0.026, 0.024, DIALc, mat=bpy.data.materials['DialGrey'], C=C_CLI)
# lights
area('CL_Key', 320, 1.6, CO + V((1.9, -1.4, 2.6)), CO + V((CCX - 0.3, 0.0, 1.0)), '#fff1dc', C_CLI)
area('CL_Fill', 140, 2.0, CO + V((-1.2, 1.4, 2.3)), CO + V((CCX - 0.5, 0.0, 1.1)), '#dff4ff', C_CLI)
area('CL_Rim', 200, 1.0, CO + V((-1.0, -1.2, 2.2)), CO + V((CMX, 0.0, 1.4)), '#9fefff', C_CLI)
area('CL_Top', 160, 1.2, CO + V((CCX, 0.4, 2.4)), CO + V((CCX, 0.4, 0.9)), '#ffffff', C_CLI)

# ---- OLDER, the patient, lying on his back, head toward +y
OR_, ORIG, OBODY, OC = append_char(OLDER_BLEND, 'Older', C_PAT, 'OLDER_ROOT')
OR_.rotation_mode = 'XYZ'
OR_.rotation_euler = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_euler('XYZ')   # columns: X->Z (face up), Y->X, Z->Y (head +y)
OR_.location = CO + V((CCX, -0.86, 1.0)); bpy.context.view_layer.update()
def min_z(objs):
    dg = bpy.context.evaluated_depsgraph_get(); z = 9.0
    for o in objs:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
        z = min(z, min((M @ v.co).z for v in me.vertices)); e.to_mesh_clear()
    return z
OMS = [o for o in OC.all_objects if o.type == 'MESH']
OR_.location.z += (TOPZ + 0.004) - min_z(OMS); bpy.context.view_layer.update()
hz = min((ORIG.matrix_world @ ORIG.pose.bones['mixamorig:Head'].head).z, 9)
hb = ORIG.matrix_world @ ORIG.pose.bones['mixamorig:Head'].head
pillow = box('Couch_Pillow', (0.36, 0.26, 0.035), V((hb.x, hb.y + 0.08, TOPZ + 0.0175)), mat_basic('Pillow', '#f6f8f9', rough=0.6), 0.015, C_CLI)
# OLDER IK (own palm frames)
MAIN_PALM = dict(mperf.PALM); mperf.palm_info(ORIG); OLDER_PALM = dict(mperf.PALM); mperf.PALM.clear(); mperf.PALM.update(MAIN_PALM)
TO = add_ik(ORIG, C_PAT, 'O')
def oshoulder(s):
    bpy.context.view_layer.update(); return ORIG.matrix_world @ ORIG.pose.bones['mixamorig:' + ('Left' if s == 'L' else 'Right') + 'Arm'].head
def chest_point(dy=0.0):
    bpy.context.view_layer.update(); M = ORIG.matrix_world; pb = ORIG.pose.bones
    c = M @ ((pb['mixamorig:Spine2'].head + pb['mixamorig:Spine2'].tail) / 2)
    return c
def o_clutch(f, slide=0.0):
    """right hand flat on the chest (left of centre), fingers toward his left shoulder"""
    mperf.PALM.clear(); mperf.PALM.update(OLDER_PALM)
    c = chest_point(); sz = CHEST_Z
    tgt = V((c.x - 0.15, c.y - 0.08 + slide, CHEST_ZR + 0.03))      # wrist on his right chest (camera side): fingers over the sternum
    M = mperf.hand_rot('R', V((1.0, 0.15, -0.25)), V((0.1, 0, -1)))   # fingers across the chest, not toward the throat
    key_ik_m(TO, 'R', f, tgt, M, oshoulder('R') + V((-0.35, -0.05, 0.15)))
    mperf.PALM.clear(); mperf.PALM.update(MAIN_PALM)
def o_release(f):
    for side in 'LR':
        tgt, po, ik, cr = TO[side]; ik.influence = 0; ik.keyframe_insert('influence', frame=f); cr.influence = 0; cr.keyframe_insert('influence', frame=f)
o_release(1)
bpy.context.scene.frame_set(380); _c = chest_point(); _dg = bpy.context.evaluated_depsgraph_get()
_hit, _loc, *_r = bpy.context.scene.ray_cast(_dg, V((_c.x + 0.05, _c.y, _c.z + 0.4)), V((0, 0, -1)))
CHEST_Z = _loc.z if _hit else _c.z + 0.12
_hit2, _loc2, *_r2 = bpy.context.scene.ray_cast(_dg, V((_c.x - 0.12, _c.y - 0.08, _c.z + 0.4)), V((0, 0, -1)))
CHEST_ZR = _loc2.z if _hit2 else CHEST_Z - 0.03
print('CHESTR', CHEST_ZR, _r2[2].name if _hit2 else None)
print('CHEST', _c, CHEST_Z, _r[2].name if _hit else None)
for f in (387, 430, 470, 776):
    bpy.context.scene.frame_set(f); o_clutch(f, 0.012 * math.sin(f / 9.0))
grip(ORIG, 387, 'R', 'cup')
o_release(866)
for side in 'LR':
    for o in TO[side][:2]:
        if o.animation_data: set_interp(o, 'BEZIER')
# breathing / pain: chest heave and head roll while clutching (P1 f387-493, P2 f701-776), calmer in S5
OYa = (0, 1, 0)
def obreath(f, amp, roll):
    mperf.reset(ORIG, ['Spine1', 'Spine2', 'Neck', 'Head'])
    mperf.apply_rots(ORIG, [('Spine1', (0, 1, 0), -amp), ('Spine2', (0, 1, 0), -amp * 0.8), ('Neck', (1, 0, 0), roll * 0.5), ('Head', (1, 0, 0), roll), ('Head', (0, 1, 0), -6)])
    for b in ('Spine1', 'Spine2', 'Neck', 'Head'): ORIG.pose.bones['mixamorig:' + b].keyframe_insert('rotation_quaternion', frame=f)
for f in range(381, 500, 12): obreath(f, 2.5 + 1.5 * math.sin(f / 4.0), 3 * math.sin(f / 15.0))
for f in range(695, 782, 12): obreath(f, 2.5 + 1.5 * math.sin(f / 4.0), -2 + 3 * math.sin(f / 15.0))
for f in range(860, 1030, 20): obreath(f, 1.2 * math.sin(f / 8.0), 3 * math.sin(f / 30.0) + 6)
for f in range(1180, 1480, 20): obreath(f, 1.2 * math.sin(f / 8.0), 3 * math.sin(f / 30.0) + 6)   # v203 cutaways CA/CB
# v203 (director): real pain, no grin. 'wince' carried smile_R + vis_E (read as a grin with the mouth open) -> pain presets, lips pressed
EXPR['o_pain'] = {'brows_sad': 0.9, 'frown': 0.8, 'brows_down': 0.35, 'vis_M': 0.6, 'sad': 0.4}
EXPR['o_grimace'] = {'brows_angry': 0.55, 'brows_down': 0.6, 'frown': 1.0, 'regret': 0.4, 'vis_M': 0.8}
FBO = [(380, 'o_pain', 2), (392, 'o_grimace', 6), (420, 'o_pain', 6), (450, 'o_grimace', 6), (478, 'o_pain', 6),
       (700, 'o_pain', 4), (712, 'o_grimace', 6), (745, 'o_pain', 6), (770, 'o_grimace', 6),
       (870, 'worried', 6), (910, 'eyeswide', 6), (950, 'worried', 8), (990, 'relief', 8), (1205, 'eyeswide', 6), (1240, 'relief', 8), (1405, 'relief', 6)]
face_beats(OBODY, FBO, FEND)
blinks(OBODY, [440, 735, 930])
