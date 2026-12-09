# VenomMan v001 stage B part 3 (exec'd by 02_animate.py): the ONE camera, the light flashes at the scene changes, VO.
# Scene changes happen inside the camera move while a light fills the frame: the venom glow at the needle tip (into
# the blood), the next injection's glow (out of the blood), the window sky (out to the yard), the bite (into the
# blood again) and his glowing blood vial (into the lab). Approved technique (EscapeArtist v011, PrisonKeyCake v011).
def hd(rig, f): fs(f); return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
def ow(obj, f, off=(0, 0, 0)): fs(f); return obj.matrix_world @ Vector(off)
TA, TB, TC, TD, TE = B[3], M0, D0, B[10], F0
FACE = lambda f: hd(MAN, f)
FACE_R = lambda f: hd(RES, f)
COBH = lambda f: (fs(f), COB["rig"].matrix_world @ COB["rig"].pose.bones["sp00"].head)[1]
NEED = lambda f: ow(SYR, f, NEEDLE_TIP)
SYRC = lambda f: ow(SYR, f)
CNTP = Vector(sc["CNT"])
HV = Vector(sc["HISVIAL"]) + P(0, 0, 0.05)
FL = ll(-81, 27)
def vcam(t, a=0.0, r=0.0, look=1.2, la=0.0, lr=0.0):
    return (lambda: vpt(t, a, r)), (lambda: vpt(t + look, la, lr))
def VK(f, t, a, r, look, la, lr, lens):
    pf, tf = vcam(t, a, r, look, la, lr); return (f, pf, tf, lens)

SEGS = [
  [  # A: the snake room. Frame 1: the cobra lunging at the lens over the jar -> fangs through the membrane, venom drips
     #    -> up to him (face) with the cobra reared -> his forearm, the needle goes in -> push to the needle tip (glow)
    (1,  lambda: P(-0.50, -0.36, TT + 0.20), lambda: P(0.02, -0.15, TT + 0.26), 32),
    (12, lambda: P(-0.46, -0.34, TT + 0.21), lambda: MEM_TOP + P(0.04, 0, 0.06), 34),
    (40, lambda: P(-0.43, -0.30, TT + 0.20), lambda: MEM_TOP + P(0.01, 0, -0.03), 40),
    (75, lambda: P(-0.45, -0.46, TT + 0.27), lambda: MEM_TOP.lerp(COBH(75), 0.5), 36),
    (115, lambda: P(-0.40, -0.98, 1.36), lambda: FACE(115).lerp(COBH(115), 0.45), 30),
    (B[2], lambda: P(-0.18, -1.00, 1.50), lambda: FACE(B[2]).lerp(COBH(B[2]), 0.25), 32),
    (B[2] + 45, lambda: P(-0.48, -0.62, 1.34), lambda: FACE(B[2] + 45).lerp(INJ, 0.55), 32),
    (B[2] + 95, lambda: P(-0.34, -0.30, 1.16), lambda: FACE(B[2] + 95).lerp(INJ, 0.70), 36),
    (B[2] + 150, lambda: INJ + P(-0.12, -0.20, 0.13), lambda: INJ, 45),
    (TA - 12, lambda: INJ + P(-0.035, -0.06, 0.04), lambda: INJ, 50),
    (TA - 1, lambda: INJ + P(-0.018, -0.03, 0.02), lambda: INJ, 50),
  ],
  [  # B: the blood stream: the venom cloud bursts in; red cells tumble; the plasma cell sheds antibodies that catch it
    VK(TA, 0.2, math.radians(90), 0.12, 1.4, math.radians(200), 0.1, 26),
    VK(TA + 60, 0.5, math.radians(110), 0.12, 1.4, math.radians(240), 0.15, 26),
    VK(B[4] - 60, 1.4, math.radians(80), 0.12, 1.6, math.radians(200), 0.10, 28),
    VK(B[4] + 20, 2.6, math.radians(40), 0.12, 1.8, math.radians(200), 0.30, 26),
    VK(B[4] + 120, 3.4, math.radians(-20), 0.12, 1.4, math.radians(160), 0.20, 28),
    VK(B[4] + 220, 4.4, math.radians(-60), 0.12, 1.2, math.radians(120), 0.15, 30),
    VK(B[5] - 50, 5.8, math.radians(-90), 0.12, 1.6, 0.0, 0.0, 28),
    VK(TB - 1, 7.6, math.radians(-90), 0.05, 1.2, 0.0, 0.0, 30),
  ],
  [  # C: the 20 years: out of the needle in his arm -> an arc in front of him (counter, calendar, window behind)
     #    -> the bigger doses -> the counter at 700 -> into the window's sky
    (TB, lambda: INJ + P(-0.02, -0.035, 0.022), lambda: INJ, 48),
    (TB + 50, lambda: P(-0.34, -0.42, 1.22), lambda: FACE(TB + 50).lerp(INJ, 0.55), 34),
    (B[6], lambda: P(-0.95, -1.05, 1.45), lambda: P(0.0, 0.8, 1.40), 30),
    (B[6] + 100, lambda: P(-0.05, -1.35, 1.55), lambda: P(0.15, 0.9, 1.45), 30),
    (B[6] + 200, lambda: P(0.85, -1.00, 1.45), lambda: P(0.2, 0.8, 1.42), 30),
    (B[7], lambda: P(0.55, -0.55, 1.22), lambda: FACE(B[7]).lerp(SYRC(B[7]), 0.55), 34),
    (B[7] + 110, lambda: P(0.10, -0.38, 1.12), lambda: FACE(B[7] + 110).lerp(INJ, 0.6), 36),
    (B[8] - 70, lambda: P(0.55, -0.40, 1.70), lambda: CNTP, 40),
    (B[8] - 35, lambda: P(-1.20, 0.05, 1.70), lambda: P(-3.1, 0.35, 1.70), 30),
    (TC - 1, lambda: P(-2.70, 0.33, 1.70), lambda: P(-3.6, 0.35, 1.70), 30),
  ],
  [  # D: the yard, 200 bites: out of the sky, down to him on the crate -> mamba, cobra, rattlesnake strike his
     #    forearm (low, ground-skimming) -> his shrug -> push into the last bite
    (TC, lambda: P(CX - 0.6, CY - 3.6, 3.2), lambda: P(CX, CY - 0.4, 0.7), 26),
    (B[8] + 25, lambda: P(CX + 1.35, CY - 1.70, 0.55), lambda: BP["mamba"].lerp(FACE(B[8] + 25), 0.35), 30),
    (B[8] + 60, lambda: P(CX + 0.95, CY - 1.05, 0.70), lambda: BP["mamba"].lerp(FACE(B[8] + 60), 0.4), 32),
    (B[8] + 130, lambda: P(CX + 0.30, CY - 1.75, 0.42), lambda: BP["cobra"].lerp(FACE(B[8] + 130), 0.3), 30),
    (B[8] + 175, lambda: P(CX - 0.15, CY - 1.35, 0.80), lambda: BP["cobra"].lerp(FACE(B[8] + 175), 0.45), 32),
    (B[9] + 40, lambda: P(CX - 0.85, CY - 1.15, 0.45), lambda: BP["rattle"].lerp(FACE(B[9] + 40), 0.3), 30),
    (B[9] + 85, lambda: P(CX - 0.55, CY - 1.00, 0.85), lambda: BP["rattle"].lerp(FACE(B[9] + 85), 0.5), 32),
    (SHRUG + 10, lambda: P(CX - 0.15, CY - 1.15, 1.05), lambda: FACE(SHRUG + 10), 38),
    (SHRUG + 60, lambda: P(CX + 0.05, CY - 0.95, 1.00), lambda: FACE(SHRUG + 60), 40),
    (TD - 25, lambda: BP["rattle"] + P(-0.10, -0.14, 0.12), lambda: BP["rattle"], 40),
    (TD - 1, lambda: BP["rattle"] + P(-0.02, -0.03, 0.03), lambda: BP["rattle"], 45),
  ],
  [  # E: his blood: a swarm of golden antibodies
    VK(TD, 13.2, math.radians(70), 0.1, 1.4, math.radians(200), 0.1, 26),
    VK(TD + 80, 14.4, math.radians(20), 0.12, 1.5, math.radians(180), 0.2, 26),
    VK(TD + 160, 15.8, math.radians(-40), 0.12, 1.4, math.radians(140), 0.2, 28),
    VK(TE - 1, 17.0, math.radians(-90), 0.12, 1.0, 0.0, 0.0, 30),
  ],
  [  # F: the lab: out of his glowing vial -> the researcher at the microscope (the cooler with the logo) -> down into
     #    the world map -> the shield spreads; up to the two of them at the map
    (TE, lambda: HV + P(0.0, -0.05, 0.03), lambda: HV, 45),
    (TE + 70, lambda: P(0.45, BENCH_Y - 0.95, 1.20), lambda: HV.lerp(FACE_R(TE + 70), 0.45), 32),
    (TE + 150, lambda: P(-0.05, BENCH_Y - 1.05, 1.32), lambda: FACE_R(TE + 150).lerp(MIC + P(0, 0, 0.3), 0.3), 34),
    (TE + 230, lambda: P(-0.55, BENCH_Y - 0.85, 1.52), lambda: FACE_R(TE + 230), 38),
    (B[12] - 55, lambda: P(-0.75, MAPC.y + 0.05, 1.25), lambda: FL + P(0.1, 0, 0), 30),
    (B[12] - 20, lambda: FL + P(0.05, -0.35, 0.32), lambda: FL, 32),
    (B[12] + 40, lambda: FL + P(0.15, -0.55, 0.40), lambda: FL + P(0.2, 0.05, 0), 30),
    (B[12] + 120, lambda: P(-0.40, MAPC.y - 1.10, 1.45), lambda: P(0.0, MAPC.y + 0.05, MT), 28),
    (END - 60, lambda: P(-0.10, MAPC.y - 1.35, 1.75), lambda: P(0.0, MAPC.y + 0.35, 1.05), 28),
    (END, lambda: P(0.35, MAPC.y - 1.30, 1.80), lambda: P(0.0, MAPC.y + 0.40, 1.15), 30),
  ],
]
FLASH = [(TA, (1.0, 0.95, 0.35)), (TB, (1.0, 0.95, 0.35)), (TC, (0.85, 0.93, 1.0)), (TD, (1.0, 0.55, 0.45)), (TE, (0.6, 0.85, 1.0))]

cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.004; cam_d.clip_end = 200.0
cam_d.dof.use_dof = False
CAM.rotation_mode = 'QUATERNION'
seg_data = []
for seg in SEGS:
    ks = []
    for f, pf, tf, lens in seg:
        p = pf(); t = tf(); ks.append((f, Vector(p), Vector(t), lens))
    seg_data.append(ks)
prev_q = None
CAMKEYS = {}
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
        CAMKEYS[f] = (p, q, fl(f))
for f in sorted(CAMKEYS):
    p, q, l = CAMKEYS[f]
    CAM.location = p; CAM.rotation_quaternion = q; cam_d.lens = l
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cam_d.keyframe_insert("lens", frame=f)
set_interp(CAM, 'CONSTANT'); set_interp(cam_d, 'CONSTANT')
# the vessel lights ride with the camera (one warm light at the lens, one ahead)
VL, VF = O["VES_CamLight"], O["VES_FarLight"]
for f in sorted(CAMKEYS):
    if (TA <= f < TB) or (TD <= f < TE):
        if f % 4: continue
        p, q, l = CAMKEYS[f]
        fwd = q @ Vector((0, 0, -1))
        VL.location = p + fwd * 0.15; VL.keyframe_insert("location", frame=f)
        VF.location = p + fwd * 2.2; VF.keyframe_insert("location", frame=f)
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
    for f, v in ((tf_ - 7, 0.0), (tf_ - 2, 1.0), (tf_ + 2, 1.0), (tf_ + 8, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (tf_ - 7, tf_ + 8):
        fe.inputs["Color"].default_value = (*colr, 1); fe.inputs["Color"].keyframe_insert("default_value", frame=f)
# catchlight: a tiny specular-only light just above the lens
cl_ = bpy.data.lights.new("CAM_Catch", 'POINT'); cl_.energy = 0.6; cl_.shadow_soft_size = 0.01; cl_.color = (1.0, 0.95, 0.9)
CLO = bpy.data.objects.new("CAM_Catch", cl_); sc.collection.objects.link(CLO); CLO.parent = CAM; CLO.location = (0, 0.06, 0.02)
CLO.visible_diffuse = False; CLO.visible_transmission = False; CLO.visible_volume_scatter = False
# VO
if VO != "none" and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    try:
        se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
        snd = strips.new_sound("VO", VO, 1, 1)
    except Exception as e:
        log("vo strip failed", e)
sc.frame_start, sc.frame_end = 1, END
sc.frame_set(1)
sc.render.filepath = "//render/VenomMan_v001_####.png"; sc.render.image_settings.file_format = 'PNG'
log("camera done")
