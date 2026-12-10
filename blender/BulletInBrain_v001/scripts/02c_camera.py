# BulletInBrain v001 stage B part 2 (exec'd by 02_animate.py): the ONE camera, flashes, catchlight, VO, render output.
# The camera relocates only at the three flash frames (668/669, 1780/1781, 2130/2131), where a light fills the frame.
def P(*v): return Vector(v)
def hp(f): return head_pt(SOL, f)
def XL(*v): return W0 + Vector(v)                     # x-ray island local -> world (skull at rest orientation)
def bul(f): fs(f); return BUL.matrix_world.translation.copy()
LOGO = Vector(sc["LOGO_PT"])
def CFL(f): fs(f); return O["TENT_CandleFlame"].matrix_world.translation.copy()
D1H = lambda f: head_pt(D1, f); D2H = lambda f: head_pt(D2, f)
SIDE = Vector((-0.94, 0.33, 0.0)).normalized()
def track_cam(f):
    b = W0 + CK - DIRN * (0.20 - 0.45 * (0.20 - bdist(f)))         # the camera lags: the bullet visibly travels in frame
    ang = 0.55 * min(f, 150) / 150.0                                 # and orbits round its flight line
    SIDE_ = Matrix.Rotation(ang, 3, DIRN) @ SIDE
    return b + SIDE_ * 0.090 + Vector((0, 0, 0.012)) - DIRN * 0.030
def track_tgt(f):
    b = W0 + CK - DIRN * (0.20 - 0.45 * (0.20 - bdist(f)))
    return b + DIRN * 0.032 + Vector((0, 0, 0.004))
LOD = W0 + tp[-1]
SEGS = [
  [  # A: x-ray island: bullet-time beside the bullet -> impact, recoil -> the eye punched out -> over the cranium, the bullet lodges
    (1,   lambda: track_cam(1), lambda: track_tgt(1), 18),
    (60,  lambda: track_cam(60), lambda: track_tgt(60), 18),
    (120, lambda: track_cam(120), lambda: track_tgt(120), 18),
    (150, lambda: track_cam(150) + P(-0.02, -0.03, 0.01), lambda: track_tgt(150), 22),
    (176, lambda: XL(-0.27, -0.30, 0.07), lambda: XL(-0.03, -0.03, 0.02), 40),
    (260, lambda: XL(-0.31, -0.24, 0.04), lambda: XL(-0.03, -0.04, 0.03), 42),
    (340, lambda: XL(-0.23, -0.25, 0.06), lambda: XL(-0.032, -0.05, 0.04), 46),
    (400, lambda: XL(-0.22, -0.30, 0.00), lambda: XL(-0.05, -0.10, -0.01), 40),
    (470, lambda: XL(-0.24, -0.22, 0.10), lambda: XL(-0.03, -0.03, 0.03), 38),
    (530, lambda: XL(-0.16, -0.12, 0.30), lambda: XL(-0.02, -0.01, 0.085), 40),
    (600, lambda: XL(-0.10, -0.05, 0.30), lambda: LOD, 40),
    (668, lambda: XL(-0.07, -0.02, 0.22), lambda: LOD, 44),
  ],
  [  # B+C: night forest -> his face, the eye held open -> medium, explosions behind -> orbit behind him -> up and
     #      THROUGH the tent door -> the logo crate and the x-ray -> the doctors' faces -> the seated soldier -> push in
    (669,  lambda: hp(669) + P(0.10, 0.44, 0.02), lambda: hp(669), 30),
    (740,  lambda: hp(740) + P(-0.10, 0.42, 0.00), lambda: hp(740), 30),
    (800,  lambda: hp(800) + P(0.16, 0.40, 0.02), lambda: hp(800) + P(0.02, 0, 0), 30),
    (880,  lambda: hp(880) + P(0.24, 0.36, 0.00), lambda: hp(880) + P(0.02, 0, 0), 32),
    (960,  lambda: hp(960) + P(0.65, 1.35, -0.10), lambda: hp(960) + P(0, 0, -0.25), 26),
    (1030, lambda: hp(1030) + P(1.35, 0.90, 0.10), lambda: hp(1030) + P(0, 0, -0.30), 26),
    (1058, lambda: hp(1058) + P(1.45, -0.35, 0.30), lambda: hp(1058) + P(0, 0, -0.25), 26),
    (1085, lambda: hp(1085) + P(0.95, -1.25, 0.55), lambda: hp(1085) + P(0, 2.6, -0.25), 24),
    (1115, lambda: hp(1115) + P(0.25, -0.30, 0.45), lambda: P(0.0, 6.0, 1.20), 24),
    (1140, lambda: P(0.0, 5.85, 1.45), lambda: P(1.6, 7.6, 0.9), 22),
    (1160, lambda: P(0.15, 6.50, 1.45), lambda: LOGO + P(0.1, 0.1, 0.1), 24),
    (1195, lambda: P(0.20, 6.75, 1.32), lambda: LOGO.lerp(hp(1195), 0.40), 24),
    (1250, lambda: P(0.30, 7.30, 1.40), lambda: hp(1250).lerp(CFL(1250), 0.5), 26),
    (1310, lambda: P(0.08, 7.65, 1.38), lambda: hp(1310).lerp(CFL(1310), 0.3), 32),
    (1365, lambda: P(0.03, 7.95, 1.33), lambda: hp(1365).lerp(CFL(1365), 0.35), 42),
    (1415, lambda: P(-0.10, 8.20, 1.50), lambda: hp(1415).lerp(D1H(1415), 0.5), 26),
    (1470, lambda: P(-0.13, 8.27, 1.53), lambda: hp(1470).lerp(D1H(1470), 0.5), 24),
    (1530, lambda: P(-0.08, 8.30, 1.55), lambda: hp(1530).lerp(D1H(1530), 0.5), 24),
    (1600, lambda: P(0.02, 8.24, 1.36), lambda: hp(1600), 30),
    (1660, lambda: P(-0.10, 8.40, 1.30), lambda: hp(1660), 34),
    (1720, lambda: P(-0.18, 8.50, 1.29), lambda: hp(1720), 38),
    (1780, lambda: P(-0.22, 8.55, 1.28), lambda: hp(1780), 40),
  ],
  [  # D: x-ray island again, framed like his face -> rise over the cranium; flakes drift to the forehead
    (1781, lambda: XL(0.02, -0.45, 0.05), lambda: XL(0, 0, 0.04), 40),
    (1870, lambda: XL(-0.14, -0.33, 0.24), lambda: XL(0, 0, 0.07), 40),
    (1990, lambda: XL(0.06, -0.24, 0.31), lambda: XL(-0.01, -0.025, 0.085), 42),
    (2130, lambda: XL(0.0, -0.20, 0.22), lambda: XL(0.0, -0.065, 0.08), 48),
  ],
  [  # E: home, decades later -> the armchair time-lapse -> the touch -> push in to the scar
    (2131, lambda: P(HX - 1.10, -1.20, 1.75), lambda: hp(2131) + P(0, 0, -0.2), 26),
    (2220, lambda: P(HX + 0.20, -1.65, 1.30), lambda: hp(2220) + P(0, 0, -0.1), 28),
    (2300, lambda: P(HX + 0.85, -1.00, 1.35), lambda: hp(2300), 32),
    (2360, lambda: P(HX + 0.14, -0.38, 1.20), lambda: hp(2360) + P(0, 0, -0.02), 50),
    (2392, lambda: P(HX + 0.16, -0.40, 1.21), lambda: hp(2392) + P(0, 0, -0.02), 50),
    (2420, lambda: P(HX + 0.24, -0.52, 1.24), lambda: hp(2420) + P(0, 0, 0.03), 40),
    (2480, lambda: P(HX + 0.20, -0.38, 1.22), lambda: hp(2480) + P(0, 0, 0.03), 42),
    (END,  lambda: P(HX + 0.16, -0.30, 1.22), lambda: hp(END) + P(0, 0, 0.035), 46),
  ],
]
FLASH = [(668, (1.0, 0.75, 0.45)), (1780, (0.75, 0.92, 1.0)), (2130, (1.0, 0.92, 0.75))]

cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.004; cam_d.clip_end = 300.0
cam_d.dof.use_dof = True
CAM.rotation_mode = 'QUATERNION'
seg_data = []
for seg in SEGS:
    ks = []
    for f, pf, tf, lens in seg:
        p = pf(); t = tf(); ks.append((f, Vector(p), Vector(t), lens))
    seg_data.append(ks)
prev_q = None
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
        # quality bar: shallow depth of field on the close-ups, focused on the subject every frame
        cam_d.dof.focus_distance = max(0.05, (t - p).length)
        cam_d.dof.aperture_fstop = 2.8 if fl(f) >= 38 else (4.0 if fl(f) >= 30 else 5.6)
        cam_d.dof.keyframe_insert("focus_distance", frame=f); cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
set_interp(CAM, 'CONSTANT'); set_interp(cam_d, 'CONSTANT')
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
# flash card: a plane 8 mm in front of the lens, transparent except around each scene change, where a light fills the frame
bpy.ops.mesh.primitive_plane_add(size=0.05, location=(0, 0, 0))
FC = bpy.context.active_object; FC.name = "CAM_FlashCard"; FC.parent = CAM; FC.location = (0, 0, -0.008); FC.visible_shadow = False
mf = bpy.data.materials.new("M_Flash"); mf.use_nodes = True; nt_ = mf.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
fe = nt_.nodes.new("ShaderNodeEmission"); ftr = nt_.nodes.new("ShaderNodeBsdfTransparent"); fmx = nt_.nodes.new("ShaderNodeMixShader")
fe.inputs["Strength"].default_value = 6.0
nt_.links.new(ftr.outputs[0], fmx.inputs[1]); nt_.links.new(fe.outputs[0], fmx.inputs[2]); nt_.links.new(fmx.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
FC.data.materials.append(mf)
fmx.inputs["Fac"].default_value = 0.0; fmx.inputs["Fac"].keyframe_insert("default_value", frame=1)
for tf_, colr in FLASH:
    for f, v in ((tf_ - 5, 0.0), (tf_ - 1, 1.0), (tf_ + 2, 1.0), (tf_ + 6, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (tf_ - 5, tf_ + 6):
        fe.inputs["Color"].default_value = (*colr, 1); fe.inputs["Color"].keyframe_insert("default_value", frame=f)
# the light that "causes" each flash: the explosion fireball 0 in the forest at 669 is already lit; the lantern flares at 1780
for i in (0, 1):
    li = O["TENT_LanternL%d" % i].data
    for f, e in ((1, 75.0), (1770, 75.0), (1779, 600.0), (1782, 75.0)):
        li.energy = e; li.keyframe_insert("energy", frame=f)
# catchlight: a tiny specular-only light just above the lens
cl_ = bpy.data.lights.new("CAM_Catch", 'POINT'); cl_.energy = 0.5; cl_.shadow_soft_size = 0.01; cl_.color = (1.0, 0.95, 0.9)
CLO = bpy.data.objects.new("CAM_Catch", cl_); sc.collection.objects.link(CLO); CLO.parent = CAM; CLO.location = (0, 0.06, 0.02)
CLO.visible_diffuse = False; CLO.visible_transmission = False; CLO.visible_volume_scatter = False
if VO:
    if not sc.sequence_editor: sc.sequence_editor_create()
    try:
        se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
        strips.new_sound("VO", VO, 1, 1)
    except Exception as e:
        log("vo strip failed", e)
sc.frame_start, sc.frame_end = 1, END
sc.frame_set(1)
sc.render.filepath = "//render/BulletInBrain_v001_####.png"; sc.render.image_settings.file_format = 'PNG'
log("camera done")
