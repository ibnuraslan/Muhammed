# EscapeArtist v011 stage B part 3 (exec'd by 02_animate.py): the ONE camera, the light pushes, VO, render output.
# Every scene change happens while a real light fills the frame (a lamp, a police light, a searchlight, the door slot,
# the bright exit doorway, the window), plus one matched key macro (the filed key on the desk -> the same key in the lock).
def hd(rig, f): fs(f); return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
def ow(obj, f, off=(0, 0, 0)): fs(f); return obj.matrix_world @ Vector(off)
def P(*v): return Vector(v)
for o in O:
    if o.name.startswith("COR_LampCage"): o.hide_render = True; o.hide_viewport = True
# fix the searchlight beam direction (spot along the pivot's -Y, where the lens is)
O["YARD_SearchSpot"].rotation_euler = (math.radians(-90), 0, 0)
GLARE_A = O["CELLA_WinGlare"]
M_GA = GLARE_A.data.materials[0].node_tree.nodes["Emission"]
for f, v in ((1, 0.6), (1195, 0.6), (1238, 40.0), (1250, 0.6)):
    M_GA.inputs["Strength"].default_value = v; M_GA.inputs["Strength"].keyframe_insert("default_value", frame=f)
# a glare card outside the solitary window (moonlit searchlight sweep) for the push at 1857, and day glare at 2179
bpy.ops.mesh.primitive_plane_add(size=1, location=(5.10, 3.75, 1.44), rotation=(math.radians(90), 0, 0))
GS = bpy.context.active_object; GS.name = "SOL_WinGlare"; GS.scale = (1.2, 1.0, 1); GS.visible_shadow = False
mg = bpy.data.materials.new("M_SolGlare"); mg.use_nodes = True; nt_ = mg.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
em_ = nt_.nodes.new("ShaderNodeEmission"); tr_ = nt_.nodes.new("ShaderNodeBsdfTransparent"); mx_ = nt_.nodes.new("ShaderNodeMixShader")
em_.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1)
nt_.links.new(tr_.outputs[0], mx_.inputs[1]); nt_.links.new(em_.outputs[0], mx_.inputs[2]); nt_.links.new(mx_.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
GS.data.materials.append(mg)
for f, v, s_ in ((1, 0.0, 0.0), (1815, 0.0, 0.0), (1855, 1.0, 40.0), (1862, 0.0, 0.0), (2178, 0.0, 0.0), (2179, 1.0, 30.0), (2215, 0.0, 0.0)):
    mx_.inputs["Fac"].default_value = v; mx_.inputs["Fac"].keyframe_insert("default_value", frame=f)
    em_.inputs["Strength"].default_value = s_; em_.inputs["Strength"].keyframe_insert("default_value", frame=f)

FILED = O["FiledKey"]
def key_desk_cam(rel): return KEY_DESK @ Vector(rel)
def key_lock_cam(rel): return key_lock(0.0) @ Vector(rel)
REL_P, REL_T = (-0.006, -0.004, 0.0175), (-0.006, 0.0, 0.0)
BULB = Vector(sc["WS_BULB"])
LOGO = Vector(sc["LOGO_PT"])
GP = lambda f: ow(O["GuardKey"], f, (0.032, -0.002, 0.0014))
def runner(f): fs(f); return Wh(PRIS, "spine03")
def lens_pt(f): fs(f); return O["YARD_SearchLens"].matrix_world.translation.copy()
def beam_dir(f): fs(f); return (O["YARD_SearchPivot"].matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
FACE_A = lambda f: hd(PRIS, f)

SEGS = [
  [  # A: cell A night: his face -> the guard's key (macro, glow) -> swing to the desk -> filing -> the key bow macro
    (1,   lambda: P(-0.19, 0.11, 1.63), lambda: FACE_A(1), 26),
    (20,  lambda: P(-0.17, 0.12, 1.60), lambda: FACE_A(20).lerp(GP(20), 0.25), 28),
    (63,  lambda: P(-0.08, 0.17, 1.47), lambda: GP(63), 62),
    (120, lambda: P(-0.075, 0.12, 1.36), lambda: GP(120), 95),
    (181, lambda: P(-0.075, 0.10, 1.32), lambda: GP(181), 105),
    (228, lambda: P(-0.075, 0.10, 1.32), lambda: GP(228), 100),
    (241, lambda: P(0.30, 0.55, 1.45), lambda: P(1.6, 0.9, 1.2), 30),
    (256, lambda: P(1.30, 1.70, 1.18), lambda: P(0.98, 2.08, 0.80), 30),
    (300, lambda: P(1.27, 1.74, 1.10), lambda: P(0.95, 2.07, 0.82).lerp(FACE_A(300), 0.25), 30),
    (360, lambda: P(1.20, 1.86, 0.98), lambda: P(0.99, 2.09, 0.77), 40),
    (400, lambda: P(1.12, 1.95, 0.90), lambda: P(0.99, 2.09, 0.765), 46),
    (418, lambda: key_desk_cam((0.02, -0.05, 0.10)), lambda: key_desk_cam((0.0, 0.0, 0.0)), 46),
    (432, lambda: key_desk_cam(REL_P), lambda: key_desk_cam(REL_T), 50),
    (446, lambda: key_desk_cam(REL_P), lambda: key_desk_cam(REL_T), 50),
  ],
  [  # A2: the same key in the lock (matched macro) -> pull back: the turn, the door, out to the corridor lamp
    (447, lambda: key_lock_cam(REL_P), lambda: key_lock_cam(REL_T), 50),
    (452, lambda: key_lock_cam(REL_P), lambda: key_lock_cam(REL_T), 50),
    (470, lambda: LOCK_IN + P(-0.16, 0.16, 0.07), lambda: LOCK_IN + P(0.0, 0.05, 0.02), 34),
    (492, lambda: P(-0.22, 0.20, 1.45), lambda: LOCK_IN.lerp(FACE_A(492), 0.5), 26),
    (512, lambda: P(0.40, 0.12, 1.85), lambda: P(0.55, -1.2, 2.2), 24),
    (528, lambda: P(0.55, -0.35, 2.05), lambda: P(0.0, -1.2, 2.87), 26),
    (543, lambda: P(0.02, -1.19, 2.80), lambda: P(0.0, -1.2, 2.88), 30),
  ],
  [  # B: the workshop memory: out of the bench lamp -> the boy and the gears -> the father's toolbox (logo) -> police lights
    (544, lambda: BULB + P(-0.02, -0.035, -0.012), lambda: BULB, 30),
    (566, lambda: BULB + P(-0.08, -0.14, 0.04), lambda: hd(BOY, 566).lerp(BULB, 0.3), 26),
    (600, lambda: P(WX + 0.24, BENCH_Y - 0.06, 1.12), lambda: hd(BOY, 600).lerp(O["WS_Gear1"].location, 0.45), 26),
    (700, lambda: P(WX + 0.20, BENCH_Y - 0.13, 1.02), lambda: hd(BOY, 700).lerp(O["WS_Gear1"].location, 0.55), 28),
    (760, lambda: P(WX + 0.10, BENCH_Y - 0.18, 1.04), lambda: hd(BOY, 760).lerp(O["WS_Gear1"].location, 0.5), 28),
    (800, lambda: P(WX - 0.42, 0.05, 1.12), lambda: LOGO.lerp(hd(BOY, 800), 0.42), 24),
    (860, lambda: P(WX - 0.45, 0.10, 1.10), lambda: LOGO.lerp(hd(BOY, 860), 0.40), 25),
    (910, lambda: P(WX - 0.40, 0.14, 1.08), lambda: LOGO.lerp(hd(BOY, 910), 0.45), 25),
    (960, lambda: P(WX + 0.42, BENCH_Y - 0.72, 1.22), lambda: hd(BOY, 960).lerp(P(WX, 1.25, 1.55), 0.35), 26),
    (1050, lambda: P(WX + 0.36, BENCH_Y - 0.64, 1.28), lambda: hd(BOY, 1050).lerp(P(WX, 1.25, 1.55), 0.45), 27),
    (1100, lambda: P(WX + 0.30, BENCH_Y - 0.15, 1.62), lambda: P(WX + 0.26, 1.3, 1.78), 28),
    (1147, lambda: P(WX + 0.26, 1.16, 1.79), lambda: P(WX + 0.24, 4.5, 1.70), 30),
  ],
  [  # C: four years: back at the bars in cell A -> up to the back window, the searchlight glare
    (1148, lambda: P(-0.20, 0.10, 1.62), lambda: FACE_A(1148), 27),
    (1190, lambda: P(-0.22, 0.12, 1.64), lambda: FACE_A(1190), 28),
    (1218, lambda: P(-0.20, 0.75, 2.12), lambda: P(-0.05, 3.1, 2.2), 26),
    (1242, lambda: P(-0.02, 2.70, 2.22), lambda: P(0.0, 3.4, 2.2), 30),
  ],
  [  # D: the yard: out of the searchlight -> along the beam to the blanket on the wire -> over the fence -> him, the run
    (1243, lambda: lens_pt(1243) + beam_dir(1243) * 0.25, lambda: lens_pt(1243), 30),
    (1262, lambda: lens_pt(1262) + beam_dir(1262) * 1.8, lambda: P(-4.0, 10.0, 3.3), 30),
    (1290, lambda: P(-4.9, 8.7, 4.3), lambda: P(-4.0, 10.0, 3.2), 32),
    (1310, lambda: P(-3.7, 10.5, 4.25), lambda: P(-4.0, 10.6, 1.6), 28),
    (1345, lambda: P(-2.7, 12.5, 2.0), lambda: hd(PRIS, 1345).lerp(P(-4.0, 10.0, 3.0), 0.25), 28),
    (1391, lambda: P(-2.6, 12.9, 1.75), lambda: hd(PRIS, 1391), 30),
    (1420, lambda: runner(1420) + P(1.7, 2.1, 0.35), lambda: runner(1420) + P(0, 0, 0.25), 30),
    (1450, lambda: runner(1450) + P(1.7, 2.1, 0.35), lambda: runner(1450) + P(0, 0, 0.25), 30),
    (1475, lambda: runner(1475) + P(1.2, 1.8, 0.45), lambda: runner(1475).lerp(lens_pt(1475), 0.25), 28),
    (1495, lambda: runner(1495) + P(0.6, 1.0, 0.75), lambda: lens_pt(1495), 34),
  ],
  [  # E: solitary: out of the door slot's light -> him at the window -> the saw -> sawing the bar -> the window glare
    (1496, lambda: P(5.05, 0.075, 1.50), lambda: P(5.05, 0.0, 1.50), 30),
    (1525, lambda: P(5.00, 0.85, 1.62), lambda: P(5.05, 0.0, 1.45), 24),
    (1560, lambda: P(4.55, 2.55, 1.70), lambda: hd(PRIS, 1560), 26),
    (1610, lambda: P(4.48, 2.90, 1.62), lambda: hd(PRIS, 1610).lerp(P(5.1, 3.2, 1.6), 0.3), 26),
    (1660, lambda: P(5.10, 2.62, 1.55), lambda: P(5.36, 3.04, 1.14).lerp(hd(PRIS, 1660), 0.4), 28),
    (1700, lambda: P(5.22, 2.66, 1.46), lambda: P(5.36, 3.04, 1.15).lerp(hd(PRIS, 1700), 0.3), 30),
    (1730, lambda: P(5.66, 2.70, 1.56), lambda: P(5.24, 3.10, 1.31).lerp(hd(PRIS, 1730), 0.3), 30),
    (1790, lambda: P(5.62, 2.76, 1.50), lambda: P(5.23, 3.11, 1.30).lerp(hd(PRIS, 1790), 0.2), 34),
    (1830, lambda: P(5.50, 2.80, 1.55), lambda: P(5.18, 3.3, 1.42), 30),
    (1857, lambda: P(5.30, 2.95, 1.47), lambda: P(5.10, 3.75, 1.44), 30),
  ],
  [  # F: the corridor: out of the doorway's daylight -> the toothpaste "gun" -> pointed at the guards -> he runs out
    (1858, lambda: P(-8.45, -0.95, 1.65), lambda: P(-9.9, -1.0, 1.6), 30),
    (1880, lambda: P(-7.95, -0.55, 1.62), lambda: P(-9.0, -1.15, 1.5), 26),
    (1910, lambda: P(-7.20, -0.72, 1.55), lambda: hd(PRIS, 1910), 28),
    (1950, lambda: P(-7.38, -0.92, 1.38), lambda: ow(TUBE, 1950).lerp(hd(PRIS, 1950), 0.35), 34),
    (2000, lambda: P(-7.36, -0.95, 1.36), lambda: ow(TUBE, 2000).lerp(hd(PRIS, 2000), 0.35), 36),
    (2040, lambda: P(-6.40, -1.05, 1.52), lambda: hd(PRIS, 2040).lerp(ow(TUBE, 2040), 0.4), 30),
    (2100, lambda: P(-6.20, -1.10, 1.50), lambda: hd(PRIS, 2100).lerp(ow(TUBE, 2100), 0.4), 31),
    (2140, lambda: P(-7.10, -1.12, 1.58), lambda: P(-9.6, -1.2, 1.3), 28),
    (2178, lambda: P(-8.30, -1.18, 1.60), lambda: P(-9.9, -1.2, 1.5), 30),
  ],
  [  # G: the decades in solitary -> out through the window to the protest at the fence -> back to the old man at the bars
    (2179, lambda: P(5.10, 2.88, 1.45), lambda: P(5.10, 3.7, 1.45), 30),
    (2215, lambda: P(4.70, 2.55, 1.40), lambda: P(4.12, 2.2, 1.25), 26),
    (2265, lambda: P(4.62, 1.95, 1.32), lambda: P(4.12, 1.45, 1.15).lerp(hd(PRIS, 2265), 0.25), 26),
    (2330, lambda: P(4.70, 1.15, 1.30), lambda: hd(PRIS, 2330), 28),
    (2440, lambda: P(4.98, 1.32, 1.27), lambda: hd(PRIS, 2440), 34),
    (2500, lambda: P(5.05, 0.72, 1.45), lambda: hd(PRIS, 2500), 30),
    (2550, lambda: P(5.45, 0.62, 1.60), lambda: hd(PRIS, 2550).lerp(P(5.1, 3.1, 1.45), 0.3), 28),
    (2580, lambda: P(5.10, 2.05, 1.48), lambda: P(5.10, 3.2, 1.44), 34),
    (2600, lambda: P(5.10, 2.90, 1.44), lambda: P(5.10, 4.0, 1.46), 35),
    (2612, lambda: P(5.10, 3.42, 1.50), lambda: P(5.10, 6.0, 1.9), 35),
    (2636, lambda: P(5.10, 6.4, 3.4), lambda: P(5.2, 10.2, 2.6), 30),
    (2656, lambda: P(5.20, 9.9, 4.25), lambda: P(5.2, 10.6, 0.6), 28),
    (2684, lambda: P(5.25, 11.75, 1.35), lambda: P(5.15, 10.3, 0.55), 30),
    (2700, lambda: P(5.22, 11.85, 1.45), lambda: P(5.15, 10.25, 0.75), 30),
    (2716, lambda: P(5.18, 10.2, 4.15), lambda: P(5.1, 3.2, 1.6), 30),
    (2742, lambda: P(5.12, 5.2, 2.1), lambda: P(5.11, 2.9, 1.65), 34),
    (2768, lambda: P(5.10, 3.98, 1.66), lambda: hd(PRIS, 2768), 42),
    (2815, lambda: P(5.10, 4.38, 1.62), lambda: hd(PRIS, 2815), 40),
  ],
]
FLASH = [(543, (1.0, 0.85, 0.6)), (1147, (0.35, 0.55, 1.0)), (1242, (0.85, 0.92, 1.0)), (1495, (1.0, 0.98, 0.92)),
         (1857, (0.85, 0.92, 1.0)), (2178, (1.0, 0.92, 0.78))]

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
    for f, v in ((tf_ - 9, 0.0), (tf_ - 3, 1.0), (tf_ + 3, 1.0), (tf_ + 10, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (tf_ - 9, tf_ + 10):
        fe.inputs["Color"].default_value = (*colr, 1); fe.inputs["Color"].keyframe_insert("default_value", frame=f)
# catchlight: a tiny specular-only light just above the lens (eyes read alive, no fill on the set)
cl_ = bpy.data.lights.new("CAM_Catch", 'POINT'); cl_.energy = 0.6; cl_.shadow_soft_size = 0.01; cl_.color = (1.0, 0.95, 0.9)
CLO = bpy.data.objects.new("CAM_Catch", cl_); sc.collection.objects.link(CLO); CLO.parent = CAM; CLO.location = (0, 0.06, 0.02)
CLO.visible_diffuse = False; CLO.visible_transmission = False; CLO.visible_volume_scatter = False
# VO
if not sc.sequence_editor: sc.sequence_editor_create()
try:
    se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
    snd = strips.new_sound("VO", VO, 1, 1)
except Exception as e:
    log("vo strip failed", e)
sc.frame_start, sc.frame_end = 1, END
sc.frame_set(1)
sc.render.filepath = "//render/EscapeArtist_v011_####.png"; sc.render.image_settings.file_format = 'PNG'
log("camera done")
