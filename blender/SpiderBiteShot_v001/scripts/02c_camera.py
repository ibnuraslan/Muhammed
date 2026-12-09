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
CX0 = sc["CHAIR_X"][0]; VXC = (sc["CHAIR_X"][0] + sc["CHAIR_X"][1]) / 2
FACES = lambda f: hd(DI, f).lerp(hd(AS, f), 0.5)
C_CG0 = (D + P(0.09, -0.19, 0.095), D + P(0.0, -0.035, 0.012))     # the CGI view (also the monitor's "live" picture)
C_CG1 = (D + P(-0.07, -0.19, 0.085), D + P(0.0, -0.035, 0.012))
sc["C_CG0"] = [tuple(C_CG0[0]), tuple(C_CG0[1])]; sc["C_CG1"] = [tuple(C_CG1[0]), tuple(C_CG1[1])]
SEGS = [
  [  # A: B1-B3 the prep bench: under the descending spider -> the painting -> onto the brush -> up into the lamp
    (1,   lambda: P(X0 - 0.012, Y0 - 0.050, TRAY_TOP + 0.022), lambda: SPC(1), 40),
    (60,  lambda: P(X0 - 0.016, Y0 - 0.060, TRAY_TOP + 0.022), lambda: SPC(60), 38),
    (130, lambda: P(X0 - 0.030, Y0 - 0.085, TRAY_TOP + 0.024), lambda: SPC(130), 34),
    (175, lambda: P(X0 - 0.050, Y0 - 0.110, TRAY_TOP + 0.034), lambda: SPC(175), 32),
    (215, lambda: P(X0 + 0.02, Y0 + 0.22, TRAY_TOP + 0.10), lambda: SPC(215), 34),
    (265, lambda: P(X0 + 0.10, Y0 + 0.85, 1.12), lambda: SPC(265).lerp(FW(265), 0.62), 28),
    (320, lambda: SPW(320) + P(0.10, 0.03, 0.055), lambda: ABD(320), 44),
    (400, lambda: SPW(400) + P(0.085, 0.07, 0.05), lambda: ABD(400), 48),
    (450, lambda: SPW(450) + P(0.03, 0.12, 0.07), lambda: ABD(450), 44),
    (520, lambda: P(X0 - 0.15, Y0 + 0.85, 1.10), lambda: SPC(520).lerp(FW(520), 0.62), 28),
    (590, lambda: P(X0 - 0.26, Y0 + 0.80, 1.12), lambda: SPC(590).lerp(FW(590), 0.62), 28),
    (650, lambda: P(X0 + 0.15, Y0 - 0.02, TRAY_TOP + 0.05), lambda: SPC(650) + P(0, -0.02, 0), 34),
    (720, lambda: P(X0 + 0.13, Y0 - 0.05, TRAY_TOP + 0.04), lambda: SPC(720), 36),
    (790, lambda: P(X0 + 0.11, Y0 - 0.07, TRAY_TOP + 0.05), lambda: SPC(790), 38),
    (840, lambda: FW(840) + P(0.18, 0.62, -0.08), lambda: SPC(840).lerp(FW(840), 0.4), 30),
    (880, lambda: FW(880) + P(0.14, 0.55, -0.02), lambda: SPC(880).lerp(FW(880), 0.4), 30),
    (900, lambda: BULB + P(0.02, 0.03, -0.16), lambda: BULB, 28),
    (912, lambda: BULB + P(0.0, 0.0, -0.075), lambda: BULB, 28),
    (918, lambda: BULB + P(0.0, 0.0, -0.065), lambda: BULB, 28),
  ],
  [  # B: B4-B6 the film set: out of the overhead softbox -> the ladder climb (wide, the logo case) -> the reach ->
     #    the spider on the brush -> the taps -> ride down the silk -> the landing and the crawl -> the fake bite
    (919,  lambda: OVH + P(0.0, 0.0, -0.06), lambda: OVH + P(0.0, -0.05, -1.0), 26),
    (950,  lambda: P(0.10, -1.30, 3.05), lambda: P(-0.10, -0.40, 1.70), 22),
    (1000, lambda: P(0.85, -2.25, 2.45), lambda: P(0.05, -0.40, 1.20), 22),
    (1080, lambda: P(0.70, -2.05, 2.30), lambda: P(0.0, -0.40, 1.30), 22),
    (1150, lambda: P(-0.05, -1.45, 2.35), lambda: FW(1150).lerp(TIPW(1150), 0.5), 26),
    (1210, lambda: SPC(1210) + P(0.10, -0.24, 0.03), lambda: SPC(1210).lerp(FW(1210), 0.25), 30),
    (1290, lambda: SPC(1290) + P(0.07, -0.17, 0.00), lambda: SPC(1290), 34),
    (1360, lambda: SPC(1360) + P(0.05, -0.15, -0.02), lambda: SPC(1360), 36),
    (1405, lambda: TIPW(1405) + P(0.05, -0.15, -0.04), lambda: SPC(1405), 36),
    (1430, lambda: SPC(1430) + P(0.16, -0.10, 0.02), lambda: SPC(1430), 34),
    (1455, lambda: SPC(1455) + P(0.17, -0.11, 0.03), lambda: SPC(1455), 32),
    (1478, lambda: D + P(0.09, -0.21, 0.12), lambda: SPC(1478), 30),
    (1530, lambda: D + P(0.12, -0.25, 0.12), lambda: SPC(1530).lerp(FA(1530), 0.18), 30),
    (1568, lambda: D + P(0.14, -0.22, 0.10), lambda: SPC(1568).lerp(FA(1568), 0.15), 32),
    (1605, lambda: D + P(0.05, -0.28, 0.12), lambda: SPC(1605).lerp(FA(1605), 0.35), 30),
    (1640, lambda: D + P(0.02, -0.32, 0.14), lambda: SPC(1640).lerp(FA(1640), 0.45), 28),
    (1680, lambda: D + P(-0.07, -0.28, 0.12), lambda: SPC(1680).lerp(FA(1680), 0.35), 30),
    (1718, lambda: D + P(-0.12, -0.27, 0.16), lambda: SPC(1718).lerp(FA(1718), 0.2), 30),
    (1760, lambda: P(-0.50, -1.25, 1.30), lambda: SCR, 30),
    (1795, lambda: SCR + P(0.0, -0.55, 0.0), lambda: SCR, 34),
    (1808, lambda: SCR + P(0.0, -0.26, 0.0), lambda: SCR, 34),
  ],
  [  # C: B7 the CGI view (inside the shot): wireframe hand and spider, the bite is animated, the CG layer peels off
    (1809, lambda: C_CG0[0], lambda: C_CG0[1], 60),
    (1900, lambda: D + P(0.06, -0.20, 0.10), lambda: D + P(0.0, -0.035, 0.012), 44),
    (1990, lambda: D + P(0.00, -0.21, 0.10), lambda: D + P(0.0, -0.035, 0.012), 42),
    (2089, lambda: C_CG1[0], lambda: C_CG1[1], 60),
  ],
  [  # D: B8 video village: out of the monitor -> behind the director's chair (logo) -> round to their faces clapping ->
     #    back behind them, pushing toward the finished shot on the monitor between their heads
    (2090, lambda: SCR + P(0.0, -0.26, 0.0), lambda: SCR, 34),
    (2140, lambda: SCR + P(0.0, -0.60, 0.05), lambda: SCR, 30),
    (2210, lambda: P(CX0 + 0.05, -4.40, 1.20), lambda: P(CX0 + 0.10, -3.0, 0.98), 28),
    (2290, lambda: P(CX0 + 0.10, -4.30, 1.22), lambda: P(CX0 + 0.12, -3.0, 0.98), 29),
    (2370, lambda: P(0.70, -4.05, 1.55), lambda: FACES(2370), 26),
    (2450, lambda: P(0.85, -2.92, 1.20), lambda: FACES(2450) + P(0, 0, -0.12), 24),
    (2540, lambda: P(0.78, -2.82, 1.16), lambda: FACES(2540) + P(0, 0, -0.10), 24),
    (2630, lambda: P(0.62, -4.05, 1.40), lambda: SCR.lerp(FACES(2630), 0.3), 26),
    (2700, lambda: P(VXC, -4.12, 1.26), lambda: SCR, 30),
    (2749, lambda: P(VXC, -3.90, 1.22), lambda: SCR, 34),
  ],
]
FLASH = [(916, (1.0, 0.85, 0.6)), (1808, (0.55, 0.85, 1.0)), (2090, (0.55, 0.85, 1.0))]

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
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 5.6
FOC = bpy.data.objects.new("CAM_Focus", None); sc.collection.objects.link(FOC); cam_d.dof.focus_object = FOC
for ks in seg_data:
    for f, p, t, lens in ks:
        FOC.location = t; FOC.keyframe_insert("location", frame=f)
        # quality bar: shallow depth of field; macros (subject within 0.45 m) f/5.6 so the subject itself stays sharp,
        # medium shots f/4 (background soft)
        dd_ = (t - p).length; cam_d.dof.aperture_fstop = 8.0 if dd_ < 0.2 else (5.6 if dd_ < 0.45 else 8.0)
        cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
# quality bar: strong coloured rim lights per area (backlights behind the subjects)
for nm, loc, tgt, colr, en, size in (("RIM_Bench", (sc["TRAY_C"][0] + 0.25, 0.65, 1.55), (sc["TRAY_C"][0], -0.6, 1.1), (0.35, 0.75, 1.0), 55, 0.6),
                                      ("RIM_BenchSpider", (sc["TRAY_C"][0] - 0.10, -0.05, 1.25), (sc["TRAY_C"][0], -0.43, 1.0), (1.0, 0.45, 0.8), 8, 0.25),
                                      ("RIM_Set", (-0.3, 0.75, 3.0), (-0.3, -0.4, 1.5), (0.4, 0.8, 1.0), 160, 1.0),
                                      ("RIM_Village", (-0.4, -5.2, 2.4), (-0.4, -3.4, 1.1), (1.0, 0.5, 0.85), 110, 1.0)):
    l_ = bpy.data.lights.new(nm, 'AREA'); l_.size = size; l_.energy = en; l_.color = colr
    lo = bpy.data.objects.new(nm, l_); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y')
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
