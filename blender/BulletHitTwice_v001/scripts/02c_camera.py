# BulletHitTwice v001 stage B part 3 (exec'd by 02_animate.py): the ONE camera (PCHIP path through empty space, level
# horizon, track-to with world up, no DOF), the flash card (the brief's 12-frame smash to black; the white smoke
# into the newspaper room), the catchlight, VO, render output.
def bp(f): fs(f); return BUL.matrix_world.translation.copy()
def hd(f): return eyes(f)
def root_w(f): fs(f); return Wh(MAN, "root")
def P(*v): return Vector(v)
fs(1); HC = hd(1) + LINE * 0.08          # head centre (eyes are ~8 cm in front of it; he faces -LINE)
def orbit(theta, r=0.42, dz=0.01):
    t = math.radians(theta); return HC + (-LINE * math.cos(t) + PERP * math.sin(t)) * r + UP * (TEMPLE.z - HC.z + dz)
NP = Vector(sc["NEWS_PAPER"]); NEWS = NP - Vector((0.0, -0.05, 0.777)); CORK = NEWS + P(0, 0.74, 1.60)
LOGO = Vector(sc["LOGO_PT"]); LOGO_N = Vector(sc["LOGO_N"])
# the time-lapse orbit: round the trunk, on the far side of the axe when it appears (f850), to his arrival side by f960
axe_dir = (G1 - G2); axe_dir.z = 0; axe_dir.normalize()
a_axe = math.degrees(math.atan2(axe_dir.y, axe_dir.x))
def ang_of(v): return math.degrees(math.atan2(v.y, v.x))
def tl_pos(a, r=10.5, z=3.6): t = math.radians(a); return P(r * math.cos(t), r * math.sin(t), z)
SEG = [
    # b1: bullet time, orbit round his head from front-right to his right side, the bullet beside the temple
    (1, lambda: orbit(25), lambda: bp(1).lerp(hd(1), 0.30), 30),
    (60, lambda: orbit(45), lambda: bp(60).lerp(hd(60), 0.25), 30),
    (E["GRAZE"], lambda: orbit(72, r=0.40), lambda: bp(E["GRAZE"]).lerp(hd(E["GRAZE"]), 0.15), 30),
    (160, lambda: orbit(88, r=0.40), lambda: bp(160), 30),
    (194, lambda: orbit(96, r=0.42), lambda: bp(194) + LINE * 0.4, 30),
    # b2: trailing the bullet to the bark, impact, push into the hole, the cross-section swings into view
    (240, lambda: bp(240) - LINE * 0.30 + PERP * 0.22 + UP * 0.05, lambda: bp(240) + LINE * 1.2, 30),
    (300, lambda: bp(300) - LINE * 0.34 + PERP * 0.12 + UP * 0.05, lambda: bp(300) + LINE * 1.2, 30),
    (350, lambda: BARK + BN_ * 0.60 + PERP * 0.08 + UP * 0.05, lambda: BARK, 30),
    (E["IMPACT"], lambda: BARK + BN_ * 0.34 + PERP * 0.05 + UP * 0.03, lambda: BARK, 30),
    (415, lambda: BARK + BN_ * 0.09 + PERP * 0.01, lambda: BARK, 30),
    (E["CUT_ON"], lambda: BARK + BN_ * 0.05, lambda: LODGE, 30),
    (470, lambda: LODGE - PERP * 0.30 + BN_ * 0.12 + UP * 0.03, lambda: LODGE, 30),
    (519, lambda: LODGE - PERP * 0.38 + BN_ * 0.18 + UP * 0.05, lambda: LODGE - LINE * 0.03, 30),
    # b3: pull back and whip to him (the cut band leaves frame before it closes), he looks back, walks away
    (538, lambda: LODGE - PERP * 0.9 + BN_ * 0.8 + UP * 0.15, lambda: LODGE.lerp(hd(538), 0.5), 28),
    (E["CUT_OFF"], lambda: LODGE - PERP * 1.3 - LINE * 1.2 + UP * 0.25, lambda: hd(E["CUT_OFF"]), 30),
    (590, lambda: hd(590) + (Vector(sc["HIT"]) - hd(590)).normalized() * 1.3 - PERP * 0.25 - UP * 0.05, lambda: hd(590), 32),
    (650, lambda: root_w(650) - W_DIR * 1.4 - PERP * 1.6 + UP * 0.8, lambda: hd(650), 30),
    (719, lambda: root_w(719) - W_DIR * 3.0 - PERP * 1.2 + UP * 2.2, lambda: hd(719), 26),
    # b4: crane up into the time-lapse orbit round the oak; down to him as he comes back
    (790, lambda: tl_pos(ang_of(root_w(719) - W_DIR * 3.0) + 10, r=9.0, z=3.0), lambda: P(0, 0, 3.0), 24),
    (850, lambda: tl_pos(a_axe + 180, r=10.5), lambda: P(0, 0, 3.4), 24),
    (930, lambda: tl_pos(a_axe + 180 + 110, r=10.0), lambda: P(0, 0, 3.0), 24),
    (1000, lambda: SCAR_STAND - LINE * 3.2 + PERP * 2.4 + UP * 1.6, lambda: hd(1000).lerp(BARK, 0.4), 26),
    (1044, lambda: SCAR_STAND - LINE * 1.5 + PERP * 1.1 + UP * 1.65, lambda: hd(1044).lerp(BARK, 0.5), 30),
    # b5: the palm on the scar, the stuck axe from low beside him, then he looks up the trunk
    (1092, lambda: SCAR_STAND - LINE * 1.2 + PERP * 0.95 + UP * 1.6, lambda: hd(1092).lerp(BARK, 0.5), 32),
    (1126, lambda: AX_STAND - HD2 * 0.15 + Vector((-HD2.y, HD2.x, 0)) * 1.05 + UP * 0.55, lambda: hd(1126).lerp(G1, 0.5), 26),
    (1190, lambda: AX_STAND - HD2 * 0.25 + Vector((-HD2.y, HD2.x, 0)) * 0.95 + UP * 0.45, lambda: hd(1190).lerp(G1, 0.45), 26),
    (1240, lambda: AX_BACK - HD2 * 1.0 + Vector((-HD2.y, HD2.x, 0)) * 0.6 + UP * 0.55, lambda: hd(1240), 24),
    # b6: low past the crates (the logo), up to the bundle, the match, the fuse
    (1285, lambda: LOGO + LOGO_N * 1.55 + UP * 0.10 - LINE * 0.15, lambda: LOGO + UP * 0.02, 30),
    (1370, lambda: LOGO + LOGO_N * 1.35 + UP * 0.16 + LINE * 0.15, lambda: LOGO + UP * 0.03, 30),
    (1400, lambda: DP + DN * 1.1 + SIDE * 0.95 + UP * 0.25, lambda: DP.lerp(hd(1400), 0.45), 30),
    (1428, lambda: DP + DN * 1.2 + SIDE * 1.1 + UP * 0.30, lambda: DP.lerp(hd(1428), 0.5), 30),
    (1456, lambda: CT + PERP * 0.95 - cdir * 0.55 + UP * 0.45, lambda: CT.lerp(hd(1456), 0.55), 30),
    (1494, lambda: FEND + DN * 0.70 + SIDE * 0.65 + UP * 0.25, lambda: FEND.lerp(hd(1494), 0.35), 30),
    (1524, lambda: FEND + DN * 0.85 - SIDE * 0.55 + UP * 0.05, lambda: FEND + DN * 0.2, 28),
    # b7: alongside the run; over his shoulder for the blast; into the fire to the bullet; round behind it
    (1565, lambda: root_w(1565) + PERP * 2.1 + LINE * 0.4 + UP * 0.35, lambda: root_w(1565) + UP * 0.5, 28),
    (1612, lambda: root_w(1612) + PERP * 2.0 + LINE * 0.9 + UP * 0.45, lambda: root_w(1612) + UP * 0.55, 28),
    (1640, lambda: RUN_B - LINE * 1.5 + PERP * 1.0 + UP * 1.55, lambda: P(0, 0, 1.9), 26),
    (1700, lambda: RUN_B + LINE * 1.8 + PERP * 1.1 + UP * 1.4, lambda: EXIT, 26),
    (1770, lambda: EXIT - LINE * 0.80 + PERP * 0.25 + UP * 0.10, lambda: bp(1770), 28),
    (E["OUT"], lambda: EXIT - LINE * 0.60 + PERP * 0.20 + UP * 0.06, lambda: bp(E["OUT"]), 28),
    (1815, lambda: bp(1815) + PERP * 0.32 + UP * 0.05, lambda: bp(1815), 28),
    (1840, lambda: bp(1840) + (bp(1840) - HEAD2).normalized() * 0.28 + PERP * 0.07 + UP * 0.05, lambda: HEAD2, 28),
    # b8: chasing it at his face (nothing passes through him); the brief's smash to black before contact
    (1950, lambda: bp(1950) + (bp(1950) - HEAD2).normalized() * 0.26 + PERP * 0.06 + UP * 0.045, lambda: HEAD2, 28),
    (2080, lambda: bp(2080) + (bp(2080) - HEAD2).normalized() * 0.24 + PERP * 0.05 + UP * 0.04, lambda: HEAD2, 28),
    (E["BLACK"], lambda: bp(E["BLACK"]) + (bp(E["BLACK"]) - HEAD2).normalized() * 0.22 + PERP * 0.05 + UP * 0.04, lambda: HEAD2, 28),
    # b9: the hat in the grass, crane up over him and the fallen crown, up into the smoke
    (E["BLACK_END"], lambda: HP0 - LINE * 1.0 + PERP * 0.25 + UP * 0.28, lambda: HP0.lerp(LIE, 0.35) + UP * 0.08, 28),
    (2270, lambda: HP0 - LINE * 1.6 + PERP * 0.6 + UP * 1.6, lambda: LIE + LINE * 1.0, 26),
    (2330, lambda: LIE - LINE * 1.2 + UP * 3.0, lambda: LIE + LINE * 2.0 + UP * 2.5, 26),
    (E["WHITE"] + 11, lambda: LIE + UP * 4.0, lambda: LIE + UP * 6.0 + LINE * 0.6, 26),
    # b10-b11: the 1905 page from above, then back and up to the clippings and the red-string "?"
    (E["NEWS"], lambda: NP + UP * 0.80 - P(0, 0.10, 0), lambda: NP, 30),
    (2470, lambda: NP + UP * 0.52 - P(0, 0.12, 0), lambda: NP + P(0, 0.02, 0), 30),
    (2580, lambda: NEWS + P(0.10, -0.75, 1.30), lambda: CORK - UP * 0.05, 30),
    (2719, lambda: NEWS + P(0.0, -1.45, 1.55), lambda: CORK, 30),
    (2860, lambda: NEWS + P(-0.05, -1.85, 1.55), lambda: CORK, 30),
    (END, lambda: NEWS + P(0.0, -1.15, 1.58), lambda: CORK + P(0, 0, 0.02), 30),
]
cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.clip_start = 0.004; cam_d.clip_end = 900; cam_d.dof.use_dof = False; cam_d.sensor_width = 36
CAM.rotation_mode = 'QUATERNION'
keys = []
for f, pf, tf, lens in SEG:
    keys.append((f, Vector(pf()), Vector(tf()), lens))
parts = [[k for k in keys if k[0] < E["NEWS"]], [k for k in keys if k[0] >= E["NEWS"]]]
for ks in parts:
    fx = [pchip([(k[0], k[1][i]) for k in ks]) for i in range(3)]
    ft = [pchip([(k[0], k[2][i]) for k in ks]) for i in range(3)]
    fl = pchip([(k[0], k[3]) for k in ks])
    for f in range(ks[0][0], ks[-1][0] + 1):
        p = Vector([fx[i](f) for i in range(3)]); t = Vector([ft[i](f) for i in range(3)])
        d = (t - p)
        if abs(d.normalized().z) > 0.985: d = d + Vector((0, 0.15 * d.length, 0))
        q = d.to_track_quat('-Z', 'Y')
        CAM.location = p; CAM.rotation_quaternion = q; cam_d.lens = fl(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cam_d.keyframe_insert("lens", frame=f)
quat_continuity(CAM)
set_interp(CAM, 'LINEAR'); set_interp(cam_d, 'LINEAR')
# flash card: a plane 8 mm in front of the lens, transparent except the 12 black frames and the short white of the smoke
bpy.ops.mesh.primitive_plane_add(size=0.05)
FC = bpy.context.active_object; FC.name = "FlashCard"; FC.parent = CAM; FC.location = (0, 0, -0.008); FC.visible_shadow = False
mf = bpy.data.materials.new("M_FlashCard"); mf.use_nodes = True; nt_ = mf.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
em_ = nt_.nodes.new("ShaderNodeEmission"); tr_ = nt_.nodes.new("ShaderNodeBsdfTransparent"); mx_ = nt_.nodes.new("ShaderNodeMixShader")
nt_.links.new(tr_.outputs[0], mx_.inputs[1]); nt_.links.new(em_.outputs[0], mx_.inputs[2]); nt_.links.new(mx_.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
FC.data.materials.append(mf)
def flash(f, fac, strength):
    mx_.inputs["Fac"].default_value = fac; mx_.inputs["Fac"].keyframe_insert("default_value", frame=f)
    em_.inputs["Strength"].default_value = strength; em_.inputs["Strength"].keyframe_insert("default_value", frame=f)
em_.inputs["Color"].default_value = (1, 1, 1, 1)
flash(1, 0.0, 0.0); flash(E["BLACK"] - 1, 0.0, 0.0); flash(E["BLACK"], 1.0, 0.0); flash(E["BLACK_END"] - 1, 1.0, 0.0); flash(E["BLACK_END"], 0.0, 0.0)
flash(E["WHITE"] - 6, 0.0, 0.0); flash(E["WHITE"], 1.0, 1.4); flash(E["NEWS"] - 1, 1.0, 1.4); flash(E["NEWS"] + 4, 0.0, 1.4)
for fc_ in iter_fcurves(mf.node_tree.animation_data.action):
    for kp in fc_.keyframe_points: kp.interpolation = 'CONSTANT' if kp.co.x in (E["BLACK"] - 1, E["BLACK"], E["BLACK_END"] - 1) else 'LINEAR'
# catchlight: a tiny specular-only light just above the lens (eyes read alive, no fill on the set)
ld = bpy.data.lights.new("Catchlight", 'POINT'); ld.energy = 2.0; ld.shadow_soft_size = 0.02
CL = bpy.data.objects.new("Catchlight", ld); sc.collection.objects.link(CL); CL.parent = CAM; CL.location = (0, 0.05, 0)
CL.visible_diffuse = False if hasattr(CL, "visible_diffuse") else None
# VO strip + output
if VO and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    try: sc.sequence_editor.strips.new_sound("VO", VO, 1, 1)
    except AttributeError: sc.sequence_editor.sequences.new_sound("VO", VO, 1, 1)
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = "//render/BulletHitTwice_v001_####.png"
log("camera done")
