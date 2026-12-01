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
for f, v in ((1, 0.6), (1222, 0.6), (1240, 40.0), (1246, 0.6)):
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
for f, v, s_ in ((1, 0.0, 0.0), (1488, 0.0, 0.0), (1494, 1.0, 30.0), (1504, 0.0, 0.0), (2178, 0.0, 0.0), (2179, 1.0, 30.0), (2215, 0.0, 0.0)):
    mx_.inputs["Fac"].default_value = v; mx_.inputs["Fac"].keyframe_insert("default_value", frame=f)
    em_.inputs["Strength"].default_value = s_; em_.inputs["Strength"].keyframe_insert("default_value", frame=f)

FILED = O["FiledKey"]
_RP, _RT = (-0.006, -0.004, 0.0175), (-0.006, 0.0, 0.0)
BULB = Vector(sc["WS_BULB"])
LOGO = Vector(sc["LOGO_PT"])
GP = lambda f: ow(O["GuardKey"], f, (0.032, -0.002, 0.0014))
def runner(f): fs(f); return Wh(PRIS, "spine03")
def lens_pt(f): fs(f); return O["YARD_SearchLens"].matrix_world.translation.copy()
def beam_dir(f): fs(f); return (O["YARD_SearchPivot"].matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
FACE_A = lambda f: hd(PRIS, f)

SEGS = [
  [  # A: cell A night, one place: his face -> the guard's key through the door bars (glow) -> back to him -> the filing
     #    -> he stands, steps to the door, the key turns, the door opens -> up through the doorway to the corridor lamp
    (1,   lambda: P(0.82, 0.33, 1.33), lambda: FACE_A(1), 26),
    (30,  lambda: P(0.78, 0.28, 1.31), lambda: FACE_A(30), 28),
    (44,  lambda: P(0.72, 0.21, 1.24), lambda: GP(44), 52),
    (63,  lambda: P(0.705, 0.18, 1.21), lambda: GP(63), 70),
    (116, lambda: P(0.700, 0.14, 1.15), lambda: GP(116), 95),
    (140, lambda: P(0.76, 0.24, 1.27), lambda: FACE_A(140).lerp(GP(140), 0.3), 34),
    (181, lambda: P(0.84, 0.36, 1.31), lambda: FACE_A(181), 32),
    (220, lambda: P(0.86, 0.38, 1.30), lambda: FACE_A(220), 30),
    (255, lambda: P(1.24, 1.10, 1.22), lambda: P(0.975, 0.82, 0.87).lerp(FACE_A(255), 0.45), 30),
    (300, lambda: P(1.20, 1.06, 1.12), lambda: P(edge_x(300), VY, cz(300)).lerp(FACE_A(300), 0.35), 34),
    (360, lambda: P(1.16, 1.02, 1.06), lambda: P(edge_x(360), VY, cz(360)).lerp(FACE_A(360), 0.30), 38),
    (392, lambda: P(1.20, 1.00, 1.18), lambda: P(edge_x(392), VY, cz(392)).lerp(FACE_A(392), 0.50), 32),
    (420, lambda: P(1.30, 0.32, 1.45), lambda: FACE_A(420), 26),
    (450, lambda: P(1.10, 0.18, 1.45), lambda: LOCK_IN.lerp(FACE_A(450), 0.5), 26),
    (470, lambda: P(0.76, 0.25, 1.22), lambda: LOCK_IN, 32),
    (492, lambda: P(0.86, 0.30, 1.50), lambda: LOCK_IN.lerp(FACE_A(492), 0.5), 26),
    (512, lambda: P(0.62, 0.10, 1.95), lambda: P(0.55, -1.2, 2.2), 24),
    (528, lambda: P(0.50, -0.45, 2.15), lambda: P(0.0, -1.2, 2.87), 26),
    (543, lambda: P(0.03, -1.17, 2.80), lambda: P(0.0, -1.2, 2.88), 30),
  ],
  [  # B: the workshop memory: out of the bench lamp -> the boy and the gears (low, his face) -> his father's toolbox (logo,
     #    his face turned to it) -> police lights on his face -> into the window
    (544, lambda: BULB + P(-0.02, -0.035, -0.012), lambda: BULB, 30),
    (570, lambda: P(WX + 0.42, 1.00, 1.02), lambda: hd(BOY, 570).lerp(BULB, 0.25), 24),
    (600, lambda: P(WX + 0.38, 1.00, 0.97), lambda: hd(BOY, 600).lerp(O["WS_Gear1"].location, 0.40), 24),
    (650, lambda: P(WX + 0.30, 0.98, 0.90), lambda: O["WS_Gear1"].location.lerp(hd(BOY, 650), 0.35), 30),
    (700, lambda: P(WX + 0.22, 1.04, 0.95), lambda: hd(BOY, 700).lerp(O["WS_Gear1"].location, 0.45), 28),
    (760, lambda: P(WX + 0.36, 1.00, 1.06), lambda: hd(BOY, 760).lerp(O["WS_Gear1"].location, 0.40), 26),
    (785, lambda: P(WX + 0.05, 0.62, 1.55), lambda: hd(BOY, 785).lerp(LOGO, 0.5), 24),
    (815, lambda: P(WX - 0.95, 0.32, 1.10), lambda: LOGO.lerp(hd(BOY, 815), 0.45), 24),
    (860, lambda: P(WX - 0.92, 0.36, 1.08), lambda: LOGO.lerp(hd(BOY, 860), 0.42), 25),
    (910, lambda: P(WX - 0.88, 0.40, 1.08), lambda: LOGO.lerp(hd(BOY, 910), 0.45), 25),
    (960, lambda: P(WX - 0.12, 1.05, 1.22), lambda: hd(BOY, 960), 26),
    (1010, lambda: P(WX + 0.02, 1.00, 1.18), lambda: hd(BOY, 1010), 30),
    (1050, lambda: P(WX + 0.10, 1.06, 1.32), lambda: hd(BOY, 1050), 34),
    (1085, lambda: P(WX + 0.10, 1.06, 1.40), lambda: hd(BOY, 1085).lerp(P(WX + 0.2, 1.25, 1.55), 0.5), 30),
    (1096, lambda: P(WX + 0.14, 1.05, 1.50), lambda: P(WX + 0.2, 1.4, 1.6), 28),
    (1108, lambda: P(WX + 0.18, 1.04, 1.62), lambda: P(WX + 0.22, 3.4, 1.45), 28),
    (1147, lambda: P(WX + 0.26, 1.16, 1.79), lambda: P(WX + 0.20, 3.4, 1.40), 30),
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
    (1290, lambda: P(-5.6, 8.3, 4.8), lambda: P(-4.0, 10.0, 3.2), 32),
    (1312, lambda: P(-2.6, 9.4, 5.4), lambda: P(-4.0, 10.8, 1.0), 26),
    (1345, lambda: P(-2.7, 12.5, 2.0), lambda: hd(PRIS, 1345).lerp(P(-4.0, 10.0, 3.0), 0.25), 28),
    (1391, lambda: P(-2.6, 12.9, 1.75), lambda: hd(PRIS, 1391), 30),
    (1420, lambda: runner(1420) + P(1.7, 2.1, 0.35), lambda: runner(1420) + P(0, 0, 0.25), 30),
    (1450, lambda: runner(1450) + P(1.7, 2.1, 0.35), lambda: runner(1450) + P(0, 0, 0.25), 30),
    (1475, lambda: runner(1475) + P(1.2, 1.8, 0.45), lambda: runner(1475).lerp(lens_pt(1475), 0.25), 28),
    (1495, lambda: runner(1495) + P(0.6, 1.0, 0.75), lambda: lens_pt(1495), 34),
  ],
  [  # E: solitary, seen from OUTSIDE the barred window (his face between the bars): out of the window glare -> him
     #    looking out -> the saw on the sill -> sawing the bar (his face above it) -> the searchlight finds the window
    (1496, lambda: P(5.10, 4.30, 1.60), lambda: hd(PRIS, 1496), 30),
    (1530, lambda: P(5.10, 4.05, 1.56), lambda: hd(PRIS, 1530), 34),
    (1600, lambda: P(5.06, 3.86, 1.52), lambda: hd(PRIS, 1600), 36),
    (1650, lambda: P(5.20, 3.80, 1.42), lambda: P(5.42, 3.04, 1.15).lerp(hd(PRIS, 1650), 0.45), 34),
    (1700, lambda: P(5.22, 3.74, 1.38), lambda: P(5.42, 3.04, 1.16).lerp(hd(PRIS, 1700), 0.35), 34),
    (1730, lambda: P(5.18, 3.64, 1.40), lambda: P(5.24, 3.10, 1.31).lerp(hd(PRIS, 1730), 0.40), 34),
    (1790, lambda: P(5.14, 3.60, 1.42), lambda: P(5.23, 3.11, 1.30).lerp(hd(PRIS, 1790), 0.40), 38),
    (1830, lambda: P(5.12, 3.82, 1.50), lambda: hd(PRIS, 1830), 32),
    (1857, lambda: P(5.00, 4.45, 1.85), lambda: lens_pt(1857), 30),
  ],
  [  # F: the corridor: out of the doorway's daylight -> the toothpaste "gun" -> pointed at the guards -> he runs out
    (1858, lambda: P(-7.90, -0.55, 1.62), lambda: P(-9.3, -1.2, 1.40).lerp(hd(PRIS, 1858), 0.6), 30),
    (1880, lambda: P(-7.50, -0.55, 1.60), lambda: hd(PRIS, 1880), 26),
    (1910, lambda: P(-7.20, -0.72, 1.55), lambda: hd(PRIS, 1910), 28),
    (1950, lambda: P(-7.30, -0.88, 1.40), lambda: ow(TUBE, 1950).lerp(hd(PRIS, 1950), 0.15), 34),
    (2000, lambda: P(-7.02, -1.02, 1.36), lambda: ow(TUBE, 2000).lerp(hd(PRIS, 2000), 0.25), 34),
    (2040, lambda: P(-6.70, -0.45, 1.52), lambda: hd(PRIS, 2040).lerp(ow(TUBE, 2040), 0.45), 30),
    (2100, lambda: P(-6.45, -0.62, 1.50), lambda: hd(PRIS, 2100).lerp(ow(TUBE, 2100), 0.45), 32),
    (2140, lambda: P(-7.10, -1.12, 1.58), lambda: P(-9.6, -1.2, 1.3), 28),
    (2178, lambda: P(-8.30, -1.18, 1.60), lambda: P(-9.9, -1.2, 1.5), 30),
  ],
  [  # G: the decades in solitary -> out through the window to the protest at the fence -> back to the old man at the bars
    (2179, lambda: P(5.10, 2.88, 1.45), lambda: P(5.10, 3.7, 1.45), 30),
    (2210, lambda: P(4.38, 0.40, 1.35), lambda: P(4.12, 1.9, 1.15).lerp(hd(PRIS, 2210), 0.45), 22),
    (2265, lambda: P(4.45, 0.62, 1.30), lambda: P(4.12, 1.6, 1.10).lerp(hd(PRIS, 2265), 0.6), 24),
    (2330, lambda: P(4.70, 1.20, 1.05), lambda: hd(PRIS, 2330), 28),
    (2440, lambda: P(4.98, 1.35, 1.10), lambda: hd(PRIS, 2440), 34),
    (2500, lambda: P(5.05, 0.72, 1.45), lambda: hd(PRIS, 2500), 30),
    (2550, lambda: P(5.45, 0.62, 1.60), lambda: hd(PRIS, 2550).lerp(P(5.1, 3.1, 1.45), 0.3), 28),
    (2580, lambda: P(5.10, 2.05, 1.48), lambda: P(5.10, 3.2, 1.44), 34),
    (2600, lambda: P(5.10, 2.90, 1.44), lambda: P(5.10, 4.0, 1.46), 35),
    (2612, lambda: P(5.10, 3.42, 1.50), lambda: P(5.10, 6.0, 1.9), 35),
    (2632, lambda: P(6.40, 7.5, 4.6), lambda: P(6.5, 11.5, 2.0), 30),
    (2641, lambda: P(7.00, 10.0, 4.6), lambda: P(6.0, 11.6, 1.6), 30),
    (2652, lambda: P(7.60, 12.4, 2.6), lambda: P(5.8, 11.4, 1.6), 28),
    (2664, lambda: P(7.30, 13.7, 1.70), lambda: P(5.6, 11.3, 1.55), 26),
    (2690, lambda: P(6.20, 14.1, 1.65), lambda: P(5.0, 11.3, 1.55), 26),
    (2700, lambda: P(5.70, 13.3, 3.4), lambda: P(5.1, 4.5, 1.8), 28),
    (2710, lambda: P(5.40, 10.3, 4.6), lambda: P(5.1, 3.3, 1.6), 30),
    (2724, lambda: P(5.20, 6.6, 2.7), lambda: hd(PRIS, 2724), 32),
    (2742, lambda: P(5.12, 4.7, 1.8), lambda: hd(PRIS, 2742), 36),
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
    for f, v in ((tf_ - 6, 0.0), (tf_ - 2, 1.0), (tf_ + 2, 1.0), (tf_ + 7, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (tf_ - 6, tf_ + 7):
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
