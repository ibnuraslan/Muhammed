# PoolDrainTrap v001 stage B part 3 (exec'd by 02_animate.py): the ONE camera, the flash into the hospital, the
# underwater grade switch (keyed from the camera height), the catchlight, the VO strip and the render output.
def P(*v): return Vector(v)
def face(rig, f): return eyes_mid(rig, f)
def gogp(f): fs(f); return GOG.matrix_world.translation.copy()
HOLE = P(0.02, 0.0, FZ + 0.05)
CLOCKC = Vector(sc["CLOCK_C"])
AMB_TOP = sc["AMB_TOP"]
RED = P(8.5 - 0.45, REAR_Y - 0.55, AMB_TOP + 0.08)
def trio(f): return (face(DAD, f) + face(GUARD, f)) / 2 * 0.6 + face(BOY, f) * 0.4
def sM(f, v): return str_M(f) @ Vector(v)
SEGS = [
  [  # one continuous move from the drain to the ambulance light
    (1,    lambda: P(0.62, -0.60, -1.33), lambda: HOLE.lerp(face(BOY, 1), 0.35), 22),
    (30,   lambda: P(0.66, -0.50, -1.18), lambda: HOLE.lerp(face(BOY, 30), 0.65), 24),
    (60,   lambda: P(0.70, -0.34, -0.90), lambda: face(BOY, 60), 28),
    (94,   lambda: P(0.66, -0.26, -0.80), lambda: face(BOY, 94), 30),
    (112,  lambda: P(0.58, -0.30, -0.55), lambda: face(BOY, 112), 26),
    (124,  lambda: P(0.45, -0.36, -0.24), lambda: P(-0.4, 0.1, 0.9), 22),
    (134,  lambda: P(0.20, -0.45, 0.10), lambda: P(-2.2, 0.2, 0.4), 22),
    (150,  lambda: P(-0.55, -0.62, 0.32), lambda: face(BOY, 150), 24),
    (190,  lambda: P(ring_center(190).x + 1.55, -0.55, 0.22), lambda: face(BOY, 190), 28),
    (225,  lambda: P(ring_center(225).x + 1.25, -0.70, 0.16), lambda: face(BOY, 225), 30),
    (252,  lambda: P(ring_center(252).x + 1.15, -0.55, 0.28), lambda: face(BOY, 252).lerp(gogp(252), 0.4), 28),
    (270,  lambda: P(gogp(270).x + 0.95, gogp(270).y - 0.55, 0.12), lambda: gogp(270), 28),
    (284,  lambda: P(gogp(284).x + 0.85, gogp(284).y - 0.50, -0.02), lambda: gogp(284), 28),
    (300,  lambda: P(gogp(300).x + 0.70, gogp(300).y - 0.45, -0.32), lambda: gogp(300), 30),
    (340,  lambda: P(gogp(340).x + 0.50, gogp(340).y - 0.45, -0.75), lambda: gogp(340), 30),
    (380,  lambda: P(gogp(380).x + 0.42, gogp(380).y - 0.42, -1.05), lambda: gogp(380), 32),
    (410,  lambda: P(0.22, -0.30, -1.16), lambda: gogp(410), 32),
    (428,  lambda: P(0.10, -0.17, -1.20), lambda: P(0.0, 0.05, FZ), 32),
    (452,  lambda: P(0.08, -0.12, -1.22), lambda: P(0.0, 0.05, FZ - 0.18), 32),
    (482,  lambda: P(0.36, -0.55, -1.30), lambda: P(0.0, 0.0, FZ), 26),
    (530,  lambda: P(0.62, -0.90, -1.24), lambda: P(0.0, 0.0, FZ).lerp(face(BOY, 530), 0.5), 22),
    (578,  lambda: P(0.58, -0.95, -1.10), lambda: face(BOY, 578), 24),
    (606,  lambda: P(0.62, -0.95, -1.06), lambda: face(BOY, 606), 22),
    (645,  lambda: P(0.55, -0.92, -1.12), lambda: face(BOY, 645).lerp(grate_grab(645), 0.5), 22),
    (690,  lambda: P(0.18, -0.98, -1.18), lambda: grate_grab(690).lerp(face(BOY, 690), 0.4), 22),
    (735,  lambda: P(0.02, -0.98, -1.12), lambda: grate_grab(735).lerp(face(BOY, 735), 0.5), 22),
    (762,  lambda: P(0.08, -0.88, -1.05), lambda: P(0.45, 0.0, FZ).lerp(face(BOY, 762), 0.4), 22),
    (812,  lambda: P(0.38, -0.66, -1.06), lambda: face(BOY, 812).lerp(HOLE, 0.4), 24),
    (862,  lambda: P(0.46, -0.48, -1.10), lambda: face(BOY, 862).lerp(HOLE, 0.5), 24),
    (905,  lambda: P(0.46, -0.42, -1.14), lambda: face(BOY, 905).lerp(HOLE, 0.5), 24),
    (955,  lambda: P(0.55, -0.50, -1.10), lambda: face(BOY, 955), 24),
    (995,  lambda: P(0.78, -0.56, -1.05), lambda: face(BOY, 995), 24),
    (1014, lambda: P(0.62, -0.42, -1.24), lambda: HOLE, 24),
    (1030, lambda: P(0.46, -0.32, -1.30), lambda: HOLE.lerp(face(BOY, 1030), 0.3), 26),
    (1062, lambda: P(0.66, -0.36, -0.96), lambda: face(BOY, 1062), 28),
    (1120, lambda: P(0.72, -0.16, -0.90), lambda: face(BOY, 1120), 28),
    (1180, lambda: P(0.95, -0.10, -0.98), lambda: face(BOY, 1180), 24),
    (1200, lambda: P(1.20, 0.00, -1.05), lambda: P(0.08, 0.0, -0.40), 20),
    (1242, lambda: P(1.25, 0.00, -0.95), lambda: face(BOY, 1242).lerp(P(0.08, 0, -0.3), 0.4), 20),
    (1270, lambda: P(1.30, 0.00, -0.62), lambda: P(0.08, 0.0, -0.20), 20),
    (1300, lambda: P(1.36, 0.02, -0.08), lambda: P(0.08, 0.0, 0.25), 22),
    (1332, lambda: P(1.45, 0.05, 0.24), lambda: trio(1332), 22),
    (1368, lambda: P(1.30, -0.30, 0.22), lambda: face(DAD, 1368), 26),
    (1395, lambda: P(1.30, 0.00, -0.08), lambda: P(0.08, 0.0, -0.4), 24),
    (1425, lambda: P(1.20, 0.00, -0.58), lambda: face(BOY, 1425).lerp(HOLE, 0.5), 22),
    (1472, lambda: P(0.95, -0.10, -1.15), lambda: HOLE + P(0, 0, 0.1), 22),
    (1520, lambda: P(0.75, -0.05, -0.80), lambda: face(BOY, 1520), 26),
    (1600, lambda: P(0.55, -0.02, -0.68), lambda: face(BOY, 1600), 32),
    (1640, lambda: P(0.62, 0.00, -0.60), lambda: face(BOY, 1640), 30),
    (1668, lambda: P(0.60, -0.30, -0.24), lambda: face(BOY, 1668).lerp(CLOCKC, 0.5), 26),
    (1686, lambda: P(0.30, -0.70, 0.30), lambda: CLOCKC.lerp(face(DAD, 1686), 0.3), 26),
    (1712, lambda: P(-0.25, -1.05, 1.25), lambda: CLOCKC, 26),
    (1790, lambda: P(-0.55, -1.32, 1.35), lambda: CLOCKC, 30),
    (1832, lambda: P(1.30, -0.62, 0.38), lambda: trio(1832), 24),
    (1880, lambda: P(1.36, -0.12, 0.26), lambda: trio(1880), 22),
    (1915, lambda: P(1.40, 0.00, 0.12), lambda: P(0.05, 0.0, -0.30).lerp(trio(1915), 0.4), 22),
    (1950, lambda: P(1.36, 0.00, 0.26), lambda: face(BOY, 1950), 24),
    (1985, lambda: P(1.28, -0.10, 0.36), lambda: face(BOY, 1985), 26),
    (1999, lambda: P(1.55, -0.65, 0.80), lambda: P(3.0, -3.4, 0.9), 24),
    (2012, lambda: sM(2012, (-0.25, 1.45, 1.30)), lambda: face(BOY, 2012), 26),
    (2060, lambda: sM(2060, (-0.40, 1.15, 1.22)), lambda: face(BOY, 2060), 28),
    (2120, lambda: sM(2120, (-0.05, 1.30, 1.40)), lambda: face(BOY, 2120).lerp(face(DAD, 2120), 0.4), 26),
    (2170, lambda: sM(2170, (0.80, 1.60, 1.90)), lambda: face(BOY, 2170).lerp(RED, 0.5), 24),
    (2232, lambda: P(7.35, -7.00, 3.20), lambda: RED, 24),
    (2300, lambda: P(7.95, -8.20, 3.00), lambda: RED, 28),
    (2332, lambda: P(8.05, REAR_Y - 0.40, AMB_TOP + 0.30), lambda: RED, 30),
  ],
  [  # the hospital: out of the flash, 11 days of sky, the doors open, the family walks out
    (2333, lambda: P(HX, -16.0, 1.85), lambda: P(HX, 6.0, 2.6), 24),
    (2468, lambda: P(HX + 0.4, -8.0, 1.60), lambda: P(HX, 6.0, 1.7), 24),
    (2505, lambda: P(HX + 0.25, -1.2, 1.38), lambda: P(HX, 6.0, 1.3).lerp(face(BOY, 2505), 0.5), 26),
    (2560, lambda: P(HX + 0.10, 1.00, 1.22), lambda: face(BOY, 2560), 28),
    (2600, lambda: P(HX + 0.05, 1.75, 1.16), lambda: face(BOY, 2600), 32),
  ],
]
FLASH = [(2332, (1.0, 0.15, 0.10))]
seg_data = []
for seg in SEGS:
    ks = []
    for f, pf, tf, lens in seg:
        p = pf(); t = tf(); ks.append((f, Vector(p), Vector(t), lens))
    seg_data.append(ks)
prev_q = None
UWN = sc.compositing_node_group.nodes["UnderwaterAmt"]
CAMZ = {}
for ks in seg_data:
    f0, f1 = ks[0][0], ks[-1][0]
    fx = [pchip([(k[0], k[1][i]) for k in ks]) for i in range(3)]
    ft = [pchip([(k[0], k[2][i]) for k in ks]) for i in range(3)]
    fl = pchip([(k[0], k[3]) for k in ks])
    for f in range(f0, f1 + 1):
        p = Vector([fx[i](f) for i in range(3)]); t = Vector([ft[i](f) for i in range(3)])
        q = (t - p).to_track_quat('-Z', 'Y')
        if prev_q is not None and prev_q.dot(q) < 0: q = -q
        prev_q = q
        CAM.location = p; CAM.rotation_quaternion = q; cam_d.lens = fl(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cam_d.keyframe_insert("lens", frame=f)
        CAMZ[f] = p.z
set_interp(CAM, 'CONSTANT'); set_interp(cam_d, 'CONSTANT')
# the underwater grade: on while the lens is below the water surface (pool frames only)
prev = None
for f in range(1, END + 1):
    uw = 1 if (f < 2333 and CAMZ.get(f, 1.0) < WZ - 0.01) else 0
    if uw != prev:
        UWN.inputs[1].default_value = 0.55 * uw; UWN.inputs[1].keyframe_insert("default_value", frame=f); prev = uw
set_interp(sc.compositing_node_group, 'CONSTANT')
# flash card: a plane 8 mm in front of the lens, transparent except around the scene change, where the red light fills the frame
bpy.ops.mesh.primitive_plane_add(size=0.05, location=(0, 0, 0))
FC = bpy.context.active_object; FC.name = "CAM_FlashCard"; FC.parent = CAM; FC.location = (0, 0, -0.008); FC.visible_shadow = False
mf = bpy.data.materials.new("M_FlashCard"); mf.use_nodes = True; nt_ = mf.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
fe = nt_.nodes.new("ShaderNodeEmission"); ftr = nt_.nodes.new("ShaderNodeBsdfTransparent"); fmx = nt_.nodes.new("ShaderNodeMixShader")
fe.inputs["Strength"].default_value = 6.0
nt_.links.new(ftr.outputs[0], fmx.inputs[1]); nt_.links.new(fe.outputs[0], fmx.inputs[2]); nt_.links.new(fmx.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
FC.data.materials.append(mf)
fmx.inputs["Fac"].default_value = 0.0; fmx.inputs["Fac"].keyframe_insert("default_value", frame=1)
for tf_, colr in FLASH:
    for f, v in ((tf_ - 6, 0.0), (tf_ - 2, 1.0), (tf_ + 2, 1.0), (tf_ + 7, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (tf_ - 6, tf_ + 1, tf_ + 2, tf_ + 7):
        fe.inputs["Color"].default_value = (*(colr if f <= tf_ else (1.0, 0.97, 0.9)), 1); fe.inputs["Color"].keyframe_insert("default_value", frame=f)
set_interp(mf.node_tree, 'LINEAR')
# catchlight: a tiny specular-only light just above the lens (eyes read alive, no fill on the set)
cl_ = bpy.data.lights.new("CAM_Catch", 'POINT'); cl_.energy = 0.6; cl_.shadow_soft_size = 0.01; cl_.color = (1.0, 0.95, 0.9)
CLO = bpy.data.objects.new("CAM_Catch", cl_); sc.collection.objects.link(CLO); CLO.parent = CAM; CLO.location = (0, 0.06, 0.02)
CLO.visible_diffuse = False; CLO.visible_transmission = False; CLO.visible_volume_scatter = False
# VO
if VO and VO != "none" and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    try:
        se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
        snd = strips.new_sound("VO", VO, 1, 1)
    except Exception as e:
        log("vo strip failed", e)
sc.frame_start, sc.frame_end = 1, END
sc.frame_set(1)
sc.render.filepath = "//render/PoolDrainTrap_v001_####.png"; sc.render.image_settings.file_format = 'PNG'
log("camera done")
