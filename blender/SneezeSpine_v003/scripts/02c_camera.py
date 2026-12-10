# SneezeSpine v001 stage B part 3 (exec'd by 02_animate.py): the ONE camera, the light transitions, the catchlight, the VO.
# Each segment is a PCHIP path through framings; segments meet inside a light that fills the frame (flash card).
def P(*v): return Vector(v)
def face(f, rig=None): return EYE(rig or NORA, f) - Vector((0, 0, 0.02))
def fdir(f, rig=None):
    rig = rig or NORA; e = EYE(rig, f); h = Wh(rig, "head"); d = e - h; d.z = 0; return d.normalized()
def orbit(c, r, ang_deg, z):
    a = math.radians(ang_deg); return Vector((c.x + r * math.sin(a), c.y - r * math.cos(a), z))
GLOWP = lambda f: (fs(f), GLOW.matrix_world.translation.copy())[1]
BULB = Vector(sc["LIV_BULB"])
HOT = O["SP_Root_L04_R"]
def hot_pt(u=0.35):
    sp = HOT.data.splines[0]; pts = [Vector(p.co[:3]) for p in sp.points]
    i = min(len(pts) - 2, int(u * (len(pts) - 1))); t = u * (len(pts) - 1) - i
    return pts[i].lerp(pts[i + 1], t)
HP = hot_pt(0.62)
LAMP0 = O["OR_LampLens0"].matrix_world.translation.copy(); LAMP1 = O["OR_LampLens1"].matrix_world.translation.copy()
fs(X4 + 30); FACE_BED = face(X4 + 30)
LOGOB = Vector(sc["LOGO_BED"])
BLAMPP = O["BED_Lamp"].matrix_world.translation + Vector((0, 0, 0.31))
PILLP = lambda f: (fs(f), O["BED_PillHero"].matrix_world.translation.copy())[1]
C0 = Vector((P0.x, P0.y, 1.35))
SG = 1.0 if (HP - C45).dot(LA45) >= 0 else -1.0          # view the x-ray from the side of the trapped (right L4) root
def XV(f, a, b, c):
    la, po, up = XAX(f); return LUMB(f) + la * (a * SG) + po * b + up * c
def XVF(f, a, b, c):                                    # OR: from the -Y side of the table (the surgeon stands at +Y)
    la, po, up = XAX(f); s_ = 1.0 if la.y < 0 else -1.0; return LUMB(f) + la * (a * s_) + po * b + up * c
def HPW(f): return XPT(HP, f)
TP = Vector((OX - 0.10, -0.88, 1.55))       # v002: the OR tripod spot, high on the -Y side (the surgeon stands at +Y)
SEGS = [
  [  # A: the sneeze in slow motion -> the whip round her right side -> the push into the pain glow on her lower back
    (1,          lambda: face(1) + fdir(1) * 0.80 + P(-0.16, 0, -0.10), lambda: face(1) + fdir(1) * 0.22 + P(-0.12, 0, -0.04), 33),
    (SN,         lambda: face(SN) + fdir(SN) * 0.78 + P(-0.22, 0, -0.06), lambda: face(SN) + P(-0.12, 0, -0.02), 33),
    (WD["sneeze_end"], lambda: face(WD["sneeze_end"]) + fdir(1) * 0.85 + P(-0.30, 0, -0.04), lambda: face(WD["sneeze_end"]) + P(-0.12, 0, 0), 33),
    (JOLT,       lambda: face(JOLT) + fdir(1) * 0.80 + P(-0.42, 0, -0.10), lambda: face(JOLT).lerp(GLOWP(JOLT), 0.15), 33),
    (JOLT + (X1 - JOLT) * 2 // 10,  lambda: orbit(C0, 1.05, 270, 1.30), lambda: face(JOLT + 12).lerp(GLOWP(JOLT + 12), 0.45), 26),
    (JOLT + (X1 - JOLT) * 4 // 10,  lambda: orbit(C0, 1.00, 215, 1.20), lambda: GLOWP(JOLT + (X1 - JOLT) * 4 // 10).lerp(face(JOLT + (X1 - JOLT) * 4 // 10), 0.30), 26),
    (X1 - 30,    lambda: GLOWP(X1 - 30) + P(0.02, 0.75, 0.40), lambda: GLOWP(X1 - 30) + P(0, 0, 0.24), 28),
    # B (director round 3): the rupture as an x-ray inside her lower back; every <=0.7 s of spine cuts back to her face
    (X1,         lambda: XV(X1, 0.66, 0.34, 0.08), lambda: LUMB(X1), 60),
    (X1 + 34,    lambda: XV(X1 + 34, 0.60, 0.30, 0.05), lambda: LUMB(X1 + 34), 66),
    (X1 + 44,    lambda: face(X1 + 44) + fdir(X1 + 44) * 0.50 + P(0, 0, 0.02), lambda: face(X1 + 44), 34),
    (X1 + 76,    lambda: face(X1 + 76) + fdir(X1 + 76) * 0.42 + P(0, 0, 0.01), lambda: face(X1 + 76), 36),
    (X1 + 86,    lambda: XV(X1 + 86, 0.66, 0.26, -0.04), lambda: HPW(X1 + 86), 64),
    (X1 + 116,   lambda: XV(X1 + 116, 0.58, 0.24, -0.05), lambda: HPW(X1 + 116), 72),
    (X1 + 126,   lambda: face(X1 + 126) + fdir(X1 + 126) * 0.85 + P(0, 0, -0.12), lambda: face(X1 + 126) + P(0, 0, -0.18), 30),
    (X1 + 160,   lambda: face(X1 + 160) + fdir(X1 + 160) * 0.70 + P(0, 0, -0.08), lambda: face(X1 + 160) + P(0, 0, -0.12), 32),
    (X1 + 170,   lambda: XV(X1 + 170, 0.62, 0.32, 0.06), lambda: HPW(X1 + 170).lerp(LUMB(X1 + 170), 0.5), 64),
    (X2 - 8,     lambda: XV(X2 - 8, 0.56, 0.28, 0.04), lambda: HPW(X2 - 8).lerp(LUMB(X2 - 8), 0.5), 74),
    # C: back to the living-room wide: the knees buckle, the drop onto the sofa (logo cushion), the pain close-up
    (X2 + 10,    lambda: P(P0.x + 0.15, P0.y - 1.55, 1.05), lambda: face(X2 + 10) + P(0, 0, -0.12), 28),
    (BK + 30,    lambda: P(P0.x + 0.35, P0.y - 1.65, 1.08), lambda: face(BK + 30) + P(0, 0, -0.10), 28),
    (SIT,        lambda: P(-0.30, 0.55, 1.02), lambda: face(SIT).lerp(Vector(sc["LOGO_CUSH"]), 0.40), 26),
    (SIT + (WD["extreme_pain"] - SIT) * 7 // 10,  lambda: P(-0.18, 0.70, 1.05), lambda: face(SIT + (WD["extreme_pain"] - SIT) * 7 // 10).lerp(Vector(sc["LOGO_CUSH"]), 0.26), 27),
    (WD["extreme_pain"], lambda: face(WD["extreme_pain"]) + P(-0.28, -0.55, 0.04), lambda: face(WD["extreme_pain"]), 34),
    (X3 - 12,    lambda: face(X3 - 12) + P(-0.22, -0.45, 0.14), lambda: face(X3 - 12), 34),
    (X3 - 4,     lambda: BULB + P(0.0, -0.18, -0.24), lambda: BULB, 30),
    (X3,         lambda: BULB + P(0.0, -0.08, -0.10), lambda: BULB, 30),
  ],
  [  # D: the OR: down out of the lamp, the three flashes (stepping round the table), her wince
    (X3 + 1,     lambda: LAMP1 + P(0.05, -0.10, -0.10), lambda: face(X3 + 1) + P(0.20, 0, 0), 30),
    (X3 + 22,    lambda: face(X3 + 22) + P(0.25, -0.65, 0.40), lambda: face(X3 + 22) + P(0.12, 0, 0), 30),
    (WD["three"], lambda: P(OX - 1.25, -1.00, 1.60), lambda: P(OX - 0.45, 0.25, 1.15), 22),
    (WD["separate"], lambda: P(OX - 0.90, -1.25, 1.70), lambda: P(OX - 0.45, 0.25, 1.15), 22),
    (WD["times"], lambda: P(OX - 0.50, -1.35, 1.75), lambda: P(OX - 0.45, 0.25, 1.15), 22),
    (WD["nothing"], lambda: face(WD["nothing"]) + P(0.15, -0.50, 0.32), lambda: face(WD["nothing"]), 30),
    (X4 - 10,    lambda: face(X4 - 10) + P(0.05, -0.30, 0.32), lambda: face(X4 - 10), 34),
    (X4,         lambda: LAMP1 + P(-0.03, -0.03, -0.12), lambda: LAMP1, 30),
  ],
  [  # E: the bedroom: out of the bedside lamp, the time-lapse arc, the pill on her palm, the melting room (orbit) -> the pill glow
    (X4 + 1,     lambda: BLAMPP + P(0.03, -0.04, 0.01), lambda: BLAMPP, 28),
    (X4 + 34,    lambda: FACE_BED + P(0.20, -1.75, 1.20), lambda: FACE_BED.lerp(LOGOB, 0.52), 21),
    (WD["two_years"], lambda: FACE_BED + P(0.80, -1.55, 0.85), lambda: FACE_BED.lerp(LOGOB, 0.50) + P(0.06, 0, 0), 21),
    (WD["in_bed"] - 52, lambda: FACE_BED + P(1.15, -1.25, 0.62), lambda: FACE_BED.lerp(LOGOB, 0.48) + P(0.10, 0, 0), 21),
    (WD["in_bed"] - 30, lambda: face(WD["in_bed"] - 30) + P(0.35, -0.70, 0.50), lambda: face(WD["in_bed"] - 30), 26),
    (WD["in_bed"] + 20, lambda: face(WD["in_bed"] + 20) + P(0.60, -0.85, 0.65), lambda: face(WD["in_bed"] + 20), 28),
    (PK,         lambda: P(BX - 1.45, 0.05, 2.05), lambda: face(PK).lerp(PILLP(PK), 0.45), 28),
    (WD["halluc"] - 40, lambda: face(WD["halluc"] - 40) + P(0.95, -0.85, 0.55), lambda: face(WD["halluc"] - 40).lerp(PILLP(WD["halluc"] - 40), 0.35), 30),
    (WD["halluc"], lambda: face(WD["halluc"]) + P(1.05, -0.35, 0.50), lambda: face(WD["halluc"]), 24),
    (X5 - 30,    lambda: face(X5 - 30) + P(0.55, 0.55, 0.55), lambda: face(X5 - 30).lerp(PILLP(X5 - 30), 0.3), 26),
    (X5 - 10,    lambda: PILLP(X5 - 10) + P(0.42, 0.24, 0.30), lambda: PILLP(X5 - 10).lerp(face(X5 - 10), 0.35), 30),
    (X5,         lambda: PILLP(X5 - 1) + P(0.30, 0.16, 0.22), lambda: PILLP(X5 - 1), 30),   # she is on the OR table from X5
  ],
  [  # F (director round 3): back on the OR table; the cage surgery as an x-ray through the drape, cut with her face and the surgeon
    (X5 + 1,     lambda: P(OX - 1.25, -1.00, 1.60), lambda: P(OX - 0.45, 0.25, 1.15), 22),
    (X5 + 30,    lambda: P(OX - 0.95, -1.15, 1.55), lambda: P(OX - 0.45, 0.25, 1.12), 22),
    (X5 + 42,    lambda: P(OX - 0.20, -1.30, 1.90), lambda: P(OX - 0.30, 0.05, 1.00), 22),
    (X5 + 70,    lambda: P(OX - 0.05, -1.20, 1.80), lambda: P(OX - 0.25, 0.05, 1.00), 24),
    # v002 (director): from one high spot beside the table the camera only PANS between the surgeon, the x-ray and her face
    # (nothing travels through the drape -> no blank), shutter shortened during each 14-frame pan (<= 2 blurred frames)
    (X5 + 84,    lambda: TP + P(0.00, 0.00, 0.00), lambda: face(X5 + 84, SURG), 50),
    (X5 + 108,   lambda: TP + P(0.02, 0.01, 0.00), lambda: face(X5 + 108, SURG), 52),
    (X5 + 122,   lambda: TP + P(0.02, 0.02, -0.01), lambda: LUMB(X5 + 122), 66),
    (X5 + 150,   lambda: TP + P(0.03, 0.05, -0.02), lambda: LUMB(X5 + 150), 70),
    (X5 + 164,   lambda: TP + P(0.02, 0.03, 0.00), lambda: face(X5 + 164), 58),
    (X5 + 188,   lambda: TP + P(0.01, 0.05, -0.01), lambda: face(X5 + 188), 60),
    (X5 + 202,   lambda: TP + P(0.01, 0.04, -0.02), lambda: LUMB(X5 + 202), 66),
    (X5 + 230,   lambda: TP + P(0.00, 0.07, -0.03), lambda: LUMB(X5 + 230), 70),
    (X5 + 244,   lambda: TP + P(0.00, 0.05, 0.00), lambda: face(X5 + 244, SURG), 52),
    (X5 + 266,   lambda: TP + P(-0.01, 0.06, 0.00), lambda: face(X5 + 266, SURG), 54),
    (X5 + 280,   lambda: TP + P(-0.01, 0.06, -0.02), lambda: HPW(X5 + 280), 68),
    (X5 + 308,   lambda: TP + P(-0.02, 0.09, -0.03), lambda: HPW(X5 + 308), 72),
    (X5 + 322,   lambda: TP + P(-0.03, 0.08, -0.01), lambda: face(X5 + 322), 58),
    (X6,         lambda: TP + P(-0.10, 0.22, -0.08), lambda: face(X6 - 1), 64),   # she is in the park from X6
  ],
  [  # G: the park: low dolly in front of her walk, rising; side track; the freeze; push in to the panicked face
    (X6 + 1,     lambda: wpath(X6 + 1) + P(0.15, -1.70, 0.85), lambda: face(X6 + 1) + P(0, 0, -0.18), 30),
    (X6 + 90,    lambda: wpath(X6 + 90) + P(0.35, -1.45, 1.40), lambda: face(X6 + 90) + P(0, 0, -0.06), 32),
    (WD["sneeze_caused"], lambda: wpath(WD["sneeze_caused"]) + P(1.15, -1.05, 1.45), lambda: face(WD["sneeze_caused"]), 30),
    (TW,         lambda: face(TW) + P(0.80, -0.70, 0.02), lambda: face(TW), 32),
    (STOP,       lambda: face(STOP) + P(0.45, -0.72, 0.03), lambda: face(STOP) + P(0, 0, -0.02), 34),
    (FING_UP + 20, lambda: face(FING_UP + 20) + P(0.22, -0.62, 0.03), lambda: face(FING_UP + 20) + P(0, 0, -0.02), 38),
    (END,        lambda: face(END) + P(0.06, -0.42, 0.02), lambda: face(END) + P(0, 0, -0.02), 44),
  ],
]
FLASH = [(X3, (1.0, 0.92, 0.75)), (X4, (1.0, 0.97, 0.92)), (X5, (1.0, 0.75, 0.95)),
         (X6, (0.75, 0.88, 1.0))]

cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.004; cam_d.clip_end = 200.0
cam_d.dof.use_dof = False
CAM.rotation_mode = 'QUATERNION'
seg_data = []
for seg in SEGS:
    fr_ = [k[0] for k in seg]
    assert fr_ == sorted(fr_) and len(set(fr_)) == len(fr_), ('camera keys out of order', fr_)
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
        dist = (t - p).length
        xr_close = in_window(f) and (t - LUMB(f)).length < 0.15      # (LUMB changes the frame: evaluate BEFORE setting the keyed values)
        CAM.location = p; CAM.rotation_quaternion = q; cam_d.lens = fl(f)
        cam_d.dof.focus_distance = dist
        cam_d.dof.aperture_fstop = 8.0 if xr_close else (2.8 if dist < 1.3 else 5.6)
        cam_d.dof.keyframe_insert("focus_distance", frame=f); cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
set_interp(CAM, 'CONSTANT'); set_interp(cam_d, 'CONSTANT')
cam_d.dof.use_dof = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
# v002: short shutter during the OR pans (crisp, <= 2 blurred frames per move)
_pans = [(X5 + 108, X5 + 122), (X5 + 150, X5 + 164), (X5 + 188, X5 + 202), (X5 + 230, X5 + 244), (X5 + 266, X5 + 280), (X5 + 308, X5 + 322)]
sc.render.keyframe_insert("motion_blur_shutter", frame=1)
for a_, b_ in _pans:
    for f_, v_ in ((a_ - 1, 0.5), (a_, 0.12), (b_, 0.12), (b_ + 1, 0.5)):
        sc.render.motion_blur_shutter = v_; sc.render.keyframe_insert("motion_blur_shutter", frame=f_)
sc.render.motion_blur_shutter = 0.5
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
    for f, v in ((tf_ - 3, 0.0), (tf_ - 1, 1.0), (tf_ + 1, 1.0), (tf_ + 2, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (tf_ - 3, tf_ + 3):
        fe.inputs["Color"].default_value = (*colr, 1); fe.inputs["Color"].keyframe_insert("default_value", frame=f)
# catchlight: a tiny specular-only light just above the lens
cl_ = bpy.data.lights.new("CAM_Catch", 'POINT'); cl_.energy = 0.6; cl_.shadow_soft_size = 0.01; cl_.color = (1.0, 0.95, 0.9)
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
sc.render.filepath = "//render/SneezeSpine_v003_####.png"; sc.render.image_settings.file_format = 'PNG'
log("camera done")
