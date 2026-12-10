# PoolDrainTrap v005 stage B part 3 (exec'd by 02_animate.py): the ONE camera, the flash into the hospital, the
# underwater grade switch (keyed from the camera height), the catchlight, the VO strip and the render output.
def P(*v): return Vector(v)
def face(rig, f): return eyes_mid(rig, f)
def gogp(f): fs(f); return GOG.matrix_world.translation.copy()
HOLE = P(0.02, 0.0, FZ + 0.05)
CLOCKC = Vector(sc["CLOCK_C"])
AMB_TOP = sc["AMB_TOP"]
RED = P(8.5 - 0.45, REAR_Y - 0.55, AMB_TOP + 0.08)
LOGO = Vector(sc["LOGO_PT"])
def trio(f): return (face(DAD, f) + face(GUARD, f)) / 2 * 0.6 + face(BOY, f) * 0.4
def sM(f, v): return str_M(f) @ Vector(v)
def fam(f): return (face(BOY, f) + face(MOM, f) + face(DAD, f)) / 3 - P(0, 0, 0.30)
def face_cam(f):
    """just above the water, in front of his face (he is in the ring, looking down into the water)"""
    e = face(BOY, f); p = e + P(0.62, -0.42, 0.04); p.z = max(p.z, WZ + 0.14); return p
def q34(rig, f, dist=0.62, side=0.42, up=0.03):
    """a 3/4 close-up of an adult's face from the side away from the boy (his face stays out of the frame centre)"""
    e, fw, upv = face_axes(rig, f); lat = fw.cross(upv).normalized()
    sg = 1 if (e - face(BOY, f)).dot(lat) > 0 else -1
    return e + fw * dist + lat * sg * side + upv * up
SEGS = [
  [  # one continuous move from the drain to the ambulance light
    (1,    lambda: P(0.95, -0.55, -1.12), lambda: HOLE.lerp(face(BOY, 1), 0.55), 19),
    (30,   lambda: P(0.82, -0.48, -1.05), lambda: HOLE.lerp(face(BOY, 30), 0.70), 22),
    (60,   lambda: P(0.70, -0.34, -0.90), lambda: face(BOY, 60), 28),
    (94,   lambda: P(0.66, -0.26, -0.80), lambda: face(BOY, 94), 30),
    (112,  lambda: P(0.95, -0.45, -0.60), lambda: face(BOY, 112), 24),
    (124,  lambda: P(0.85, -0.50, -0.22), lambda: P(-0.4, 0.1, 0.9), 22),
    (134,  lambda: P(0.20, -0.45, 0.10), lambda: P(-2.2, 0.2, 0.4), 22),
    (150,  lambda: P(-0.45, 0.70, 0.34), lambda: face(BOY, 150), 24),
    (190,  lambda: P(ring_center(190).x + 1.40, 1.05, 0.24), lambda: face(BOY, 190).lerp(LOGO, 0.10), 24),
    (225,  lambda: P(ring_center(225).x + 1.25, 0.98, 0.20), lambda: face(BOY, 225).lerp(LOGO, 0.08), 26),
    (252,  lambda: P(ring_center(252).x + 1.15, 0.90, 0.28), lambda: face(BOY, 252).lerp(LOGO, 0.06), 26),
    (272,  lambda: face_cam(272), lambda: face(BOY, 272), 28),       # he comes up from the dunk without his goggles
    (300,  lambda: face_cam(300), lambda: face(BOY, 300), 30),      # director: his face as he looks down for the goggles
    (350,  lambda: face_cam(350), lambda: face(BOY, 350), 32),
    (410,  lambda: face_cam(410), lambda: face(BOY, 410) - P(0, 0, 0.05), 30),
    (426,  lambda: P(0.12, -0.20, -1.19), lambda: gogp(426).lerp(P(0.0, 0.05, FZ), 0.3), 32),   # goggles on the grate: <= 1 s
    (452,  lambda: P(0.08, -0.12, -1.22), lambda: P(0.0, 0.05, FZ - 0.18), 32),
    (482,  lambda: P(0.40, -0.60, -1.28), lambda: P(0.0, 0.0, FZ).lerp(face(BOY, 482), 0.4), 24),
    (530,  lambda: P(0.25, -0.45, -1.32), lambda: face(BOY, 530), 22),
    (578,  lambda: P(0.20, -0.40, -1.28), lambda: face(BOY, 578), 24),
    (606,  lambda: P(0.62, -0.95, -1.06), lambda: face(BOY, 606), 22),
    (645,  lambda: P(-0.15, -1.15, -1.05), lambda: face(BOY, 645), 22),
    (690,  lambda: P(0.05, -1.20, -1.12), lambda: grate_grab(690).lerp(face(BOY, 690), 0.75), 20),
    (735,  lambda: P(0.20, -1.15, -1.05), lambda: grate_grab(735).lerp(face(BOY, 735), 0.6), 20),
    (762,  lambda: P(0.35, -0.95, -1.05), lambda: face(BOY, 762).lerp(P(0.45, 0.0, FZ), 0.3), 21),
    (812,  lambda: P(0.44, -0.32, -1.395), lambda: face(BOY, 812) + P(0, 0, -0.02), 24),   # floor level across the drain: his face, not his hair
    (862,  lambda: P(0.42, -0.28, -1.395), lambda: face(BOY, 862) + P(0, 0, -0.02), 25),
    (905,  lambda: P(0.40, -0.24, -1.39), lambda: face(BOY, 905) + P(0, 0, -0.02), 25),
    (955,  lambda: P(0.62, -0.40, -1.12), lambda: face(BOY, 955), 24),
    (995,  lambda: P(0.78, -0.56, -1.05), lambda: face(BOY, 995), 24),
    (1014, lambda: P(0.95, -0.55, -1.15), lambda: HOLE.lerp(face(BOY, 1014), 0.55), 20),
    (1030, lambda: P(0.85, -0.50, -1.12), lambda: HOLE.lerp(face(BOY, 1030), 0.60), 21),
    (1062, lambda: P(0.66, -0.36, -0.96), lambda: face(BOY, 1062), 28),
    (1120, lambda: P(0.72, -0.16, -0.90), lambda: face(BOY, 1120), 28),
    (1180, lambda: P(0.95, -0.10, -0.98), lambda: face(BOY, 1180), 24),
    (1200, lambda: P(1.20, 0.00, -1.05), lambda: P(0.08, 0.0, -0.40), 20),
    (1242, lambda: P(1.25, 0.00, -0.95), lambda: face(BOY, 1242).lerp(P(0.08, 0, -0.3), 0.4), 20),
    (1270, lambda: P(1.30, 0.00, -0.62), lambda: P(0.08, 0.0, -0.20), 20),
    (1300, lambda: P(1.22, 0.00, -0.70), lambda: trio(1300), 20),
    (1345, lambda: P(1.10, -0.30, -0.62), lambda: face(DAD, 1345).lerp(face(BOY, 1345), 0.3), 24),
    (1392, lambda: P(1.10, 0.30, -0.62), lambda: face(GUARD, 1392).lerp(face(BOY, 1392), 0.3), 24),
    (1425, lambda: P(1.20, 0.00, -0.58), lambda: trio(1425), 22),
    (1472, lambda: P(1.10, -0.20, -0.80), lambda: face(BOY, 1472) - P(0, 0, 0.15), 20),
    (1520, lambda: P(0.75, -0.05, -0.80), lambda: face(BOY, 1520), 26),
    (1585, lambda: P(0.58, -0.03, -0.70), lambda: face(BOY, 1585), 30),
    (1622, lambda: P(1.10, 0.00, -0.55), lambda: trio(1622), 21),
    (1646, lambda: P(1.05, -0.20, -0.45), lambda: trio(1646), 22),                      # v003: people in frame until the whip
    (1655, lambda: P(0.10, -1.30, 1.00), lambda: CLOCKC, 28),                            # fast whip up: clock (no-person <= 0.7 s)
    (1684, lambda: P(-0.30, -1.95, 1.45), lambda: CLOCKC, 38),
    (1696, lambda: P(0.55, -0.80, -0.35), lambda: face(DAD, 1696), 26),
    (1726, lambda: q34(DAD, 1726), lambda: face(DAD, 1726), 26),
    (1764, lambda: q34(DAD, 1764, dist=0.55), lambda: face(DAD, 1764), 28),
    (1800, lambda: q34(GUARD, 1800), lambda: face(GUARD, 1800), 26),
    (1838, lambda: q34(GUARD, 1838, dist=0.55), lambda: face(GUARD, 1838), 28),
    (1872, lambda: q34(DAD, 1872, dist=0.75, side=0.55), lambda: face(DAD, 1872), 24),
    (1908, lambda: q34(GUARD, 1908, dist=0.75, side=0.55), lambda: face(GUARD, 1908), 24),   # the final heave on her face
    (1948, lambda: P(1.40, 0.00, -0.05), lambda: trio(1948), 21),
    (1985, lambda: P(1.40, -0.10, 0.45), lambda: trio(1985), 22),
    (1999, lambda: P(1.55, -0.65, 0.80), lambda: P(3.0, -3.4, 0.9), 24),
    (2012, lambda: sM(2012, (-0.10, 1.65, 1.45)), lambda: face(BOY, 2012).lerp(face(MEDIC, 2012), 0.55), 22),
    (2070, lambda: sM(2070, (0.10, 1.75, 1.50)), lambda: face(BOY, 2070).lerp(face(MEDIC, 2070), 0.55), 22),
    (2130, lambda: sM(2130, (-0.40, 2.70, 2.20)), lambda: face(MEDIC, 2130).lerp(face(BOY, 2130), 0.4), 22),
    (2200, lambda: P(5.00, -4.50, 2.50), lambda: str_xy(2200).lerp(RED, 0.3) + P(0, 0, 0.7), 22),     # lower: no long overhead view
    (2262, lambda: P(6.20, -6.90, 1.75), lambda: str_xy(2262).lerp(face(DAD, 2262), 0.5) + P(0, 0, 0.55), 24),
    (2302, lambda: P(6.55, -7.30, 1.85), lambda: str_xy(2302).lerp(face(DAD, 2302), 0.5) + P(0, 0, 0.60), 26),
    (2332, lambda: P(7.95, REAR_Y + 0.35, AMB_TOP + 0.55), lambda: RED, 30),
  ],
  [  # the hospital: out of the flash, 11 days of sky, the doors open, the family walks out
    (2333, lambda: P(HX + 0.6, -4.5, 1.45), lambda: P(HX, 6.0, 3.6), 22),     # v003: closer facade, short time-lapse
    (2372, lambda: P(HX + 0.2, -1.6, 1.35), lambda: P(HX, 6.0, 1.30), 28),    # the doors open on the family
    (2392, lambda: P(HX - 0.4, -0.9, 1.32), lambda: fam(2392), 30),
    (2440, lambda: P(HX - 0.8, -0.9, 1.30), lambda: fam(2440), 28),
    (2470, lambda: P(HX - 0.92, -1.0, 1.29), lambda: fam(2470), 28),
    (2492, lambda: P(HX - 0.95, -0.85, 1.30), lambda: face(BOY, 2492).lerp(Wh(MOM, "spine03"), 0.5), 28),   # medium two-shot: smiles + Mom's logo
    (2600, lambda: P(HX - 0.70, 0.05, 1.32), lambda: face(BOY, 2600).lerp(Wh(MOM, "spine03"), 0.45) + P(0, 0, 0.06), 30),   # Mom's tee logo stays in frame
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
        cam_d.dof.focus_distance = max(0.15, (t - p).length); cam_d.dof.keyframe_insert("focus_distance", frame=f)
# LINEAR (not CONSTANT) so motion blur sees a continuous move (constant keys double-exposed the frame)
set_interp(CAM, 'LINEAR'); set_interp(cam_d, 'LINEAR')
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 5.6
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.25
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
sc.render.filepath = "//render/PoolDrainTrap_v005_####.png"; sc.render.image_settings.file_format = 'PNG'
log("camera done")
