# SpiderBiteShot v001 stage B part 3 (exec'd by 02_animate.py): the ONE camera, the light pushes, VO, render output.
# Scene changes happen while a real light fills the frame (the bench lamp -> the overhead softbox at 918/919, the monitor
# screen -> the CGI view at 1809, the CGI view -> the monitor at 2090), the approved EscapeArtist v011 method.
def hd(rig, f): fs(f); return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
def ow(obj, f, off=(0, 0, 0)): fs(f); return obj.matrix_world @ Vector(off)
def P(*v): return Vector(v)
SPW = lambda f: ow(SPIDER, f)
SPC = lambda f: ow(SPIDER, f, (0, 0.2, 0.35))          # the spider's body centre
ABD = lambda f: ow(SPIDER, f, (0, 0.35, 0.55))          # its abdomen (the painted pattern)
TIPW = lambda f: ow(BRUSH, f, sc["BRUSH_TIP"])
BULB = Vector(sc["BULB"]); OVH = Vector(sc["OVH"]); SCR = Vector(sc["SCR_C"])
X0, Y0 = SP0.x, SP0.y
FW = lambda f: hd(WR, f); FA = lambda f: hd(AC, f)
C_CG0 = (D + P(0.09, -0.17, 0.085), D + P(0.0, 0.012, 0.012))      # the CGI view (also the monitor's "live" picture)
C_CG1 = (D + P(-0.07, -0.16, 0.07), D + P(0.0, 0.016, 0.012))
SEGS = [
  [  # A: B1-B3 the prep bench: under the descending spider -> the painting -> onto the brush -> up into the lamp
    (1,   lambda: P(X0 - 0.025, Y0 - 0.070, TRAY_TOP + 0.030), lambda: SPC(1), 30),
    (60,  lambda: P(X0 - 0.030, Y0 - 0.085, TRAY_TOP + 0.028), lambda: SPC(60), 30),
    (130, lambda: P(X0 - 0.040, Y0 - 0.105, TRAY_TOP + 0.026), lambda: SPC(130), 30),
    (175, lambda: P(X0 - 0.060, Y0 - 0.130, TRAY_TOP + 0.030), lambda: SPC(175), 30),
    (215, lambda: P(X0 + 0.10, Y0 + 0.16, TRAY_TOP + 0.13), lambda: SPC(215).lerp(FW(215), 0.25), 30),
    (270, lambda: P(X0 + 0.24, Y0 + 0.42, 1.30), lambda: SPC(270).lerp(FW(270), 0.55), 26),
    (320, lambda: P(X0 + 0.10, Y0 + 0.13, TRAY_TOP + 0.07), lambda: ABD(320), 40),
    (400, lambda: P(X0 + 0.065, Y0 + 0.11, TRAY_TOP + 0.06), lambda: ABD(400), 46),
    (470, lambda: P(X0 - 0.04, Y0 + 0.12, TRAY_TOP + 0.065), lambda: ABD(470), 44),
    (540, lambda: P(X0 - 0.18, Y0 + 0.34, 1.25), lambda: SPC(540).lerp(FW(540), 0.6), 28),
    (600, lambda: P(X0 - 0.22, Y0 + 0.30, 1.18), lambda: SPC(600).lerp(FW(600), 0.4), 28),
    (650, lambda: P(X0 + 0.15, Y0 - 0.02, TRAY_TOP + 0.05), lambda: SPC(650) + P(0, -0.02, 0), 34),
    (720, lambda: P(X0 + 0.13, Y0 - 0.05, TRAY_TOP + 0.04), lambda: SPC(720), 36),
    (790, lambda: P(X0 + 0.11, Y0 - 0.07, TRAY_TOP + 0.05), lambda: SPC(790), 38),
    (840, lambda: P(X0 + 0.22, Y0 - 0.12, 1.20), lambda: SPC(840).lerp(FW(840), 0.4), 30),
    (880, lambda: P(X0 + 0.20, Y0 - 0.16, 1.45), lambda: SPC(880).lerp(FW(880), 0.5), 28),
    (905, lambda: BULB + P(0.10, -0.12, -0.28), lambda: BULB, 28),
    (918, lambda: BULB + P(0.0, -0.01, -0.07), lambda: BULB, 28),
  ],
  [  # B: B4-B6 the film set: out of the overhead softbox -> the ladder climb (wide, the logo case) -> the reach ->
     #    the spider on the brush -> the taps -> ride down the silk -> the landing and the crawl -> the fake bite
    (919,  lambda: OVH + P(0.0, 0.0, -0.06), lambda: OVH + P(0.0, -0.05, -1.0), 26),
    (950,  lambda: P(0.10, -1.30, 3.05), lambda: P(-0.10, -0.40, 1.70), 22),
    (1000, lambda: P(0.75, -2.05, 2.55), lambda: P(-0.15, -0.35, 1.45), 22),
    (1080, lambda: P(0.65, -1.85, 2.35), lambda: P(-0.20, -0.40, 1.60), 24),
    (1150, lambda: P(-0.05, -1.45, 2.35), lambda: FW(1150).lerp(TIPW(1150), 0.5), 26),
    (1210, lambda: TIPW(1210) + P(0.10, -0.24, 0.03), lambda: TIPW(1210).lerp(FW(1210), 0.25), 30),
    (1290, lambda: TIPW(1290) + P(0.07, -0.17, 0.00), lambda: TIPW(1290) + P(0, 0, 0.02), 34),
    (1360, lambda: TIPW(1360) + P(0.05, -0.15, -0.02), lambda: TIPW(1360) + P(0, 0, 0.01), 36),
    (1405, lambda: TIPW(1405) + P(0.05, -0.15, -0.04), lambda: SPC(1405), 36),
    (1430, lambda: SPC(1430) + P(0.06, -0.15, 0.03), lambda: SPC(1430), 34),
    (1455, lambda: SPC(1455) + P(0.06, -0.15, 0.04), lambda: SPC(1455), 32),
    (1478, lambda: D + P(0.09, -0.19, 0.12), lambda: D + P(0, 0, 0.02), 30),
    (1530, lambda: D + P(0.12, -0.22, 0.12), lambda: D.lerp(FA(1530), 0.18), 30),
    (1568, lambda: D + P(0.14, -0.18, 0.10), lambda: D.lerp(FA(1568), 0.15), 32),
    (1610, lambda: D + P(0.05, -0.19, 0.07), lambda: D + P(0, 0.02, 0.02), 36),
    (1660, lambda: D + P(-0.07, -0.20, 0.09), lambda: D.lerp(FA(1660), 0.12), 32),
    (1718, lambda: D + P(-0.12, -0.24, 0.16), lambda: D.lerp(FA(1718), 0.2), 30),
    (1760, lambda: P(-0.50, -1.25, 1.30), lambda: SCR, 30),
    (1795, lambda: SCR + P(0.0, -0.40, 0.0), lambda: SCR, 32),
    (1808, lambda: SCR + P(0.0, -0.13, 0.0), lambda: SCR, 34),
  ],
  [  # C: B7 the CGI view (inside the shot): wireframe hand and spider, the bite is animated, the CG layer peels off
    (1809, lambda: C_CG0[0], lambda: C_CG0[1], 34),
    (1900, lambda: D + P(0.07, -0.15, 0.075), lambda: D + P(0.0, 0.014, 0.012), 38),
    (1990, lambda: D + P(0.00, -0.15, 0.075), lambda: D + P(0.0, 0.016, 0.012), 38),
    (2089, lambda: C_CG1[0], lambda: C_CG1[1], 34),
  ],
  [  # D: B8 video village: out of the monitor -> behind the chairs (logos) -> over their heads -> round to their faces
    (2090, lambda: SCR + P(0.0, -0.13, 0.0), lambda: SCR, 34),
    (2140, lambda: SCR + P(0.0, -0.55, 0.05), lambda: SCR, 28),
    (2200, lambda: P(sc["CHAIR_X"][0] * 0.5 + sc["CHAIR_X"][1] * 0.5, -4.55, 1.35), lambda: P(-0.40, -2.6, 1.0), 26),
    (2290, lambda: P(-0.30, -4.50, 1.45), lambda: P(-0.40, -2.6, 1.05), 26),
    (2380, lambda: P(0.55, -4.15, 1.75), lambda: FW(2380).lerp(P(-0.4, -3.4, 1.1), 0.6), 24),
    (2470, lambda: P(1.05, -2.95, 1.35), lambda: hd(AS, 2470).lerp(hd(DI, 2470), 0.5), 26),
    (2560, lambda: P(0.85, -2.62, 1.25), lambda: hd(AS, 2560).lerp(hd(DI, 2560), 0.5), 26),
    (2650, lambda: P(0.45, -2.70, 1.40), lambda: hd(DI, 2650).lerp(SCR, 0.35), 26),
    (2749, lambda: P(0.30, -2.85, 1.45), lambda: hd(DI, 2749).lerp(SCR, 0.5), 28),
  ],
]
FLASH = [(918, (1.0, 0.85, 0.6)), (1808, (0.55, 0.85, 1.0)), (2090, (0.55, 0.85, 1.0))]

cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.004; cam_d.clip_end = 200.0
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
set_interp(CAM, 'CONSTANT'); set_interp(cam_d, 'CONSTANT')
# depth of field: on, f/11 (macros stay sharp), focus on a moving empty keyed to the subject
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 11.0
FOC = bpy.data.objects.new("CAM_Focus", None); sc.collection.objects.link(FOC); cam_d.dof.focus_object = FOC
for ks in seg_data:
    for f, p, t, lens in ks:
        FOC.location = t; FOC.keyframe_insert("location", frame=f)
# flash card: a plane 8 mm in front of the lens, transparent except around each scene change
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
    for f, v in ((tf_ - 5, 0.0), (tf_ - 1, 1.0), (tf_ + 2, 1.0), (tf_ + 7, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (tf_ - 5, tf_ + 7):
        fe.inputs["Color"].default_value = (*colr, 1); fe.inputs["Color"].keyframe_insert("default_value", frame=f)
# catchlight: a tiny specular-only light just above the lens (eyes read alive)
cl_ = bpy.data.lights.new("CAM_Catch", 'POINT'); cl_.energy = 0.6; cl_.shadow_soft_size = 0.01; cl_.color = (1.0, 0.95, 0.9)
CLO = bpy.data.objects.new("CAM_Catch", cl_); sc.collection.objects.link(CLO); CLO.parent = CAM; CLO.location = (0, 0.06, 0.02)
CLO.visible_diffuse = False; CLO.visible_transmission = False; CLO.visible_volume_scatter = False
# VO
if VO != "none":
    if not sc.sequence_editor: sc.sequence_editor_create()
    try:
        se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
        snd = strips.new_sound("VO", VO, 1, 1)
    except Exception as e:
        log("vo strip failed", e)
sc.frame_start, sc.frame_end = 1, END
sc.frame_set(1)
sc.render.filepath = "//render/SpiderBiteShot_v001_####.png"; sc.render.image_settings.file_format = 'PNG'
log("camera done")
