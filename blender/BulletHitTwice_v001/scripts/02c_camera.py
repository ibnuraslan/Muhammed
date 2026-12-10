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
SIDEX = Vector((-HD2.y, HD2.x, 0))
def chase(f, back=0.09, lat=0.045, up=0.018):
    b = bp(f); d = (bp(f + 1) - bp(f - 1)); d = d.normalized() if d.length > 1e-6 else LINE
    return b - d * back + PERP * lat + UP * up
def borb(f, theta, r):
    """the opening macro: the camera on the outside of the bullet's path (its +PERP side), the head behind it"""
    t = math.radians(theta); return bp(f) + (-LINE * math.cos(t) + PERP * math.sin(t)) * r + UP * 0.012
def chase2(f, back=0.16, lat=0.08, up=0.03):
    b = bp(f); d = (HEAD2 - b).normalized(); side = Vector((-d.y, d.x, 0)).normalized()
    return b - d * back - side * lat + UP * up
BDIR = (HEAD2 - EXIT); BDIR.z = 0; BDIR.normalize(); BSIDE = Vector((-BDIR.y, BDIR.x, 0))
SLC = Vector((0, 0, sc["ZC"]))
SEG = [
    # b1: bullet time, orbit round his head from front-right to his right side, the bullet beside the temple
    (1, lambda: borb(1, 40, 0.17), lambda: bp(1).lerp(hd(1), 0.35), 30),
    (60, lambda: borb(60, 58, 0.16), lambda: bp(60).lerp(hd(60), 0.30), 30),
    (E["GRAZE"], lambda: borb(E["GRAZE"], 78, 0.15), lambda: bp(E["GRAZE"]).lerp(hd(E["GRAZE"]), 0.2), 30),
    (160, lambda: borb(160, 96, 0.14), lambda: bp(160), 30),
    (194, lambda: chase(194, back=0.11, lat=0.06), lambda: bp(194) + LINE * 0.02, 30),
    # b2: trailing the bullet to the bark, impact, push into the hole, the cross-section swings into view
    (205, lambda: chase(205), lambda: bp(205) + LINE * 0.03, 28),
    (215, lambda: chase(215), lambda: bp(215) + LINE * 0.03, 28),
    (225, lambda: chase(225), lambda: bp(225) + LINE * 0.03, 28),
    (235, lambda: chase(235), lambda: bp(235) + LINE * 0.03, 28),
    (245, lambda: chase(245), lambda: bp(245) + LINE * 0.03, 28),
    (255, lambda: chase(255), lambda: bp(255) + LINE * 0.03, 28),
    (265, lambda: chase(265), lambda: bp(265) + LINE * 0.03, 28),
    (275, lambda: chase(275), lambda: bp(275) + LINE * 0.03, 28),
    (285, lambda: chase(285), lambda: bp(285) + LINE * 0.03, 28),
    (295, lambda: chase(295), lambda: bp(295) + LINE * 0.03, 28),
    (305, lambda: chase(305), lambda: bp(305) + LINE * 0.03, 28),
    (315, lambda: chase(315), lambda: bp(315) + LINE * 0.03, 28),
    (325, lambda: chase(325), lambda: bp(325) + LINE * 0.03, 28),
    (335, lambda: chase(335), lambda: bp(335) + LINE * 0.03, 28),
    (350, lambda: BARK + BN_ * 0.55 + PERP * 0.12 + UP * 0.04, lambda: bp(350).lerp(BARK, 0.5), 30),
    (E["IMPACT"], lambda: BARK + BN_ * 0.50 + PERP * 0.08 + UP * 0.04, lambda: BARK, 34),
    (415, lambda: BARK + BN_ * 0.45 + PERP * 0.04, lambda: BARK, 34),
    (E["CUT_ON"], lambda: BARK + BN_ * 0.38 - PERP * 0.05, lambda: LODGE, 34),
    (452, lambda: SLC + BN_ * 0.95 + UP * 0.75, lambda: SLC.lerp(LODGE, 0.5), 26),
    (478, lambda: SLC + BN_ * 0.75 + UP * 1.80, lambda: SLC, 24),
    (500, lambda: SLC.lerp(LODGE, 0.7) + BN_ * 0.35 + UP * 0.55, lambda: SLC.lerp(LODGE, 0.85), 28),
    (519, lambda: LODGE + BN_ * 0.06 - PERP * 0.07 + UP * 0.24, lambda: LODGE, 30),
    # b3: pull back and whip to him (the cut band leaves frame before it closes), he looks back, walks away
    (529, lambda: LODGE + BN_ * 0.45 - PERP * 0.35 + UP * 0.22, lambda: LODGE.lerp(hd(529), 0.25), 30),
    (538, lambda: LODGE - PERP * 0.9 + BN_ * 0.8 + UP * 0.15, lambda: hd(538), 28),
    (E["CUT_OFF"], lambda: LODGE - PERP * 1.3 - LINE * 1.2 + UP * 0.25, lambda: hd(E["CUT_OFF"]), 30),
    (590, lambda: hd(590) + (Vector(sc["HIT"]) - hd(590)).normalized() * 1.2 - PERP * 0.35 - UP * 0.05, lambda: hd(590), 32),
    (650, lambda: root_w(650) - W_DIR * 1.2 - PERP * 1.7 + UP * 0.8, lambda: hd(650), 30),
    (719, lambda: root_w(719) - W_DIR * 3.0 - PERP * 1.4 + UP * 2.2, lambda: hd(719), 26),
    # b4: crane up into the time-lapse orbit round the oak; down to him as he comes back
    (728, lambda: root_w(719) - W_DIR * 3.2 - PERP * 1.2 + UP * 3.3, lambda: root_w(719) - W_DIR * 3.2 - PERP * 5.2 + UP * 2.6, 25),
    (742, lambda: root_w(719) - W_DIR * 3.4 - PERP * 1.0 + UP * 4.4, lambda: P(0, 0, 3.0), 24),
    (790, lambda: tl_pos(ang_of(root_w(719) - W_DIR * 3.0) + 10, r=9.0, z=3.0), lambda: P(0, 0, 3.0), 24),
    (850, lambda: tl_pos(a_axe + 180, r=10.5), lambda: P(0, 0, 3.4), 24),
    (930, lambda: tl_pos(a_axe + 180 + 110, r=10.0), lambda: P(0, 0, 3.0), 24),
    (1000, lambda: SCAR_STAND - LINE * 3.2 + PERP * 2.4 + UP * 1.6, lambda: hd(1000).lerp(BARK, 0.4), 26),
    (1044, lambda: SCAR_STAND + PERP * 1.35 - LINE * 0.25 + UP * 1.6, lambda: hd(1044).lerp(BARK, 0.5), 30),
    # b5: the palm on the scar (side), the stuck axe from low beside him, then he looks up the trunk
    (1092, lambda: SCAR_STAND + PERP * 1.15 - LINE * 0.10 + UP * 1.55, lambda: hd(1092).lerp(BARK, 0.5), 32),
    (1108, lambda: SCAR_STAND + PERP * 1.9 - LINE * 0.9 + UP * 1.7, lambda: hd(1108), 28),
    (1126, lambda: AX_STAND - HD2 * 0.45 + SIDEX * 1.25 + UP * 1.05, lambda: hd(1126).lerp(G1, 0.45), 26),
    (1190, lambda: AX_STAND - HD2 * 0.55 + SIDEX * 1.15 + UP * 0.95, lambda: hd(1190).lerp(G1, 0.45), 26),
    (1240, lambda: AX_BACK - HD2 * 1.1 + SIDEX * 0.9 + UP * 1.15, lambda: hd(1240), 24),
    # b6: low past the crates (the logo), up to the bundle, the match, the fuse
    (1262, lambda: AX_BACK + LOGO_N * 2.6 + SIDEX * 1.2 + UP * 2.4, lambda: LOGO, 26),
    (1285, lambda: LOGO + LOGO_N * 1.55 + UP * 0.10 - LINE * 0.15, lambda: LOGO + UP * 0.02, 30),
    (1365, lambda: LOGO + LOGO_N * 1.35 + UP * 0.16 + LINE * 0.15, lambda: LOGO + UP * 0.03, 30),
    (1380, lambda: (-LINE * 0.5 + PERP * 0.87).normalized() * 2.9 + UP * 1.5, lambda: DP, 28),
    (1390, lambda: (-LINE * 0.6 - PERP * 0.8).normalized() * 2.6 + UP * 1.5, lambda: DP.lerp(hd(1390), 0.3), 28),
    (1400, lambda: DP + DN * 0.55 + SIDE * 1.10 + UP * 0.35, lambda: DP.lerp(hd(1400), 0.40), 30),
    (1428, lambda: DP + DN * 0.65 + SIDE * 1.15 + UP * 0.35, lambda: DP.lerp(hd(1428), 0.45), 30),
    (1444, lambda: MBOX + cside * 1.4 + UP * 1.0, lambda: hd(1444), 30),
    (1458, lambda: MBOX + cside * 0.75 + cdir * 0.35 + UP * 0.35, lambda: MBOX.lerp(hd(1458), 0.45), 32),
    (1494, lambda: FEND + DN * 0.55 + SIDE * 0.95 + UP * 0.45, lambda: FEND.lerp(hd(1494), 0.45), 30),
    (1524, lambda: FEND + DN * 1.10 - SIDE * 0.80 + UP * 0.35, lambda: FEND.lerp(hd(1524), 0.5), 26),
    # b7: alongside the run; over his shoulder for the blast; into the fire to the bullet; round behind it
    (1565, lambda: root_w(1565) + PERP * 2.1 + LINE * 0.4 + UP * 0.35, lambda: root_w(1565) + UP * 0.5, 28),
    (1612, lambda: root_w(1612) + PERP * 2.0 + LINE * 0.9 + UP * 0.45, lambda: root_w(1612) + UP * 0.55, 28),
    (1640, lambda: RUN_B - LINE * 1.5 + PERP * 1.0 + UP * 1.55, lambda: P(0, 0, 1.9), 26),
    (1700, lambda: RUN_B + LINE * 2.2 + PERP * 1.2 + UP * 1.3, lambda: EXIT, 26),
    (1765, lambda: bp(1765) - LINE * 0.24 + PERP * 0.14 + UP * 0.05, lambda: bp(1765), 30),
    (E["OUT"], lambda: bp(E["OUT"]) - LINE * 0.16 + PERP * 0.11 + UP * 0.03, lambda: bp(E["OUT"]), 30),
    (1815, lambda: bp(1815) + PERP * 0.12 + UP * 0.02, lambda: bp(1815), 30),
    # b8: chasing it at his face (nothing passes through him); the brief's smash to black before contact
    (1840, lambda: chase2(1840, back=0.085, lat=0.035, up=0.015), lambda: bp(1840) + (HEAD2 - bp(1840)).normalized() * 0.15, 28),
    (1880, lambda: chase2(1880, back=0.085, lat=0.035, up=0.015), lambda: bp(1880) + (HEAD2 - bp(1880)).normalized() * 0.15, 28),
    (1920, lambda: chase2(1920, back=0.085, lat=0.035, up=0.015), lambda: bp(1920) + (HEAD2 - bp(1920)).normalized() * 0.15, 28),
    (1960, lambda: chase2(1960, back=0.085, lat=0.035, up=0.015), lambda: bp(1960) + (HEAD2 - bp(1960)).normalized() * 0.15, 28),
    (2000, lambda: chase2(2000, back=0.085, lat=0.035, up=0.015), lambda: bp(2000) + (HEAD2 - bp(2000)).normalized() * 0.15, 28),
    (2040, lambda: chase2(2040, back=0.085, lat=0.035, up=0.015), lambda: bp(2040) + (HEAD2 - bp(2040)).normalized() * 0.15, 28),
    (2066, lambda: hd(2066) + BSIDE * 1.3 - BDIR * 0.9 + UP * 0.05, lambda: hd(2066) - BDIR * 0.2, 24),
    (2090, lambda: hd(2090) + BSIDE * 0.75 - BDIR * 0.25 + UP * 0.03, lambda: hd(2090) - BDIR * 0.20, 22),
    (E["BLACK"], lambda: hd(E["BLACK"]) + BSIDE * 0.70 - BDIR * 0.25 + UP * 0.03, lambda: hd(E["BLACK"]) - BDIR * 0.20, 22),
    # b9: the hat in the grass, crane up over him and the fallen crown, up into the smoke
    (E["BLACK_END"], lambda: HP0 - LINE * 1.0 + PERP * 0.25 + UP * 0.28, lambda: HP0.lerp(LIE, 0.35) + UP * 0.08, 28),
    (2270, lambda: HP0 - LINE * 1.6 + PERP * 0.6 + UP * 1.6, lambda: LIE + LINE * 1.0, 26),
    (2330, lambda: LIE - LINE * 1.6 + UP * 3.4, lambda: LIE + LINE * 1.5, 26),
    (E["NEWS"] - 1, lambda: LIE - LINE * 1.4 + UP * 3.9, lambda: LIE + LINE * 1.8 + UP * 0.6, 26),
    # b10-b11: the 1905 page from above, then back and up to the clippings and the red-string "?"
    (E["NEWS"], lambda: NP + UP * 0.80 - P(0, 0.10, 0), lambda: NP, 30),
    (2470, lambda: NP + UP * 0.52 - P(0, 0.12, 0), lambda: NP + P(0, 0.02, 0), 30),
    (2580, lambda: NEWS + P(0.10, -0.75, 1.30), lambda: CORK - UP * 0.05, 30),
    (2719, lambda: NEWS + P(0.0, -1.45, 1.55), lambda: CORK, 30),
    (2800, lambda: NEWS + P(-0.10, -1.70, 1.55), lambda: CORK, 30),
    (END, lambda: NEWS + P(0.02, -0.62, 1.60), lambda: CORK, 32),
]
cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.clip_start = 0.004; cam_d.clip_end = 900; cam_d.dof.use_dof = False; cam_d.sensor_width = 36
CAM.rotation_mode = 'QUATERNION'
keys = []
for f, pf, tf, lens in SEG:
    keys.append((f, Vector(pf()), Vector(tf()), lens))
LAST_H = [Vector((0, 1, 0))]
parts = [[k for k in keys if k[0] < E["NEWS"]], [k for k in keys if k[0] >= E["NEWS"]]]
for ks in parts:
    fx = [pchip([(k[0], k[1][i]) for k in ks]) for i in range(3)]
    ft = [pchip([(k[0], k[2][i]) for k in ks]) for i in range(3)]
    fl = pchip([(k[0], k[3]) for k in ks])
    for f in range(ks[0][0], ks[-1][0] + 1):
        p = Vector([fx[i](f) for i in range(3)]); t = Vector([ft[i](f) for i in range(3)])
        d = (t - p)
        dn = d.normalized(); hz = Vector((dn.x, dn.y, 0))
        if hz.length < 0.25:          # limit the tilt to ~75 deg and keep the last heading: no flips over vertical
            hz = (hz.normalized() if hz.length > 1e-4 else LAST_H[0])
            dn = (hz * 0.25 + Vector((0, 0, math.copysign(0.968, dn.z))))
        LAST_H[0] = Vector((dn.x, dn.y, 0)).normalized()
        q = dn.to_track_quat('-Z', 'Y')
        CAM.location = p; CAM.rotation_quaternion = q; cam_d.lens = fl(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cam_d.keyframe_insert("lens", frame=f)
CLEAR = [(O["Man.body"], 0.60), (O["Man.clothes"], 0.58), (O["Crate"], 0.30), (O["Crate2"], 0.30), (O["Oak_Stump"], 0.40), (O["Oak_Band"], 0.40), (O["Oak_Top"], 0.40)]
push = {}
for f in range(1, END + 1):
    if f < 560 or E["NEWS"] <= f or 1700 <= f < 2200: continue
    fs(f); cp = CAM.matrix_world.translation.copy(); dg_ = bpy.context.evaluated_depsgraph_get(); tot = Vector()
    for o, cl in CLEAR:
        if o.hide_render: continue
        e_ = o.evaluated_get(dg_); inv = o.matrix_world.inverted()
        ok, loc, nrm, _ = e_.closest_point_on_mesh(inv @ cp)
        if not ok: continue
        w = o.matrix_world @ loc; d = (cp - w).length
        if d < cl:
            n_ = (cp - w).normalized() if d > 1e-4 else (o.matrix_world.to_3x3() @ nrm).normalized()
            if (cp - w).dot(o.matrix_world.to_3x3() @ nrm) < 0: n_ = (o.matrix_world.to_3x3() @ nrm).normalized(); d = -d
            tot += n_ * (cl - d)
    if tot.length > 0: push[f] = tot
if push:
    log("camera clearance frames", len(push), "max", round(max(v.length for v in push.values()), 3))
    sm = {}
    for f in range(1, END + 1):
        acc = Vector(); wsum = 0.0
        for k in range(-14, 15):
            v = push.get(f + k)
            if v is not None: acc += v * (1 - abs(k) / 15.0)
            wsum += (1 - abs(k) / 15.0)
        if acc.length > 0: sm[f] = acc / wsum * 1.6
    for f, v in sm.items():
        fs(f); CAM.location = CAM.location + v; CAM.keyframe_insert("location", frame=f)
quat_continuity(CAM)
cam_d.dof.use_dof = True
tg = []
for ks in parts:
    ft_ = [pchip([(k[0], k[2][i]) for k in ks]) for i in range(3)]
    tg.append((ks[0][0], ks[-1][0], ft_))
for f in range(1, END + 1):
    fs(f); cp = CAM.matrix_world.translation
    if f < 194: foc = BUL.matrix_world.translation.lerp(eyes(f), 0.45)
    elif f <= E["IMPACT"] or E["OUT"] - 40 <= f < E["BLACK"]: foc = BUL.matrix_world.translation
    else:
        a0, a1, ft_ = [t for t in tg if t[0] <= f <= t[1]][0]; foc = Vector([ft_[i](f) for i in range(3)])
    vdir = (CAM.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    d = max(0.03, (foc - cp).dot(vdir))          # Blender focuses on depth along the view axis, not the straight distance
    cam_d.dof.focus_distance = d; cam_d.dof.aperture_fstop = 22.0 if d < 0.2 else ((11.0 if 1830 <= f < 2060 else 5.6) if d < 0.5 else (8.0 if d < 1.5 else 11.0))
    cam_d.dof.keyframe_insert("focus_distance", frame=f); cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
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
flash(E["WHITE"] - 3, 0.0, 1.4); flash(E["WHITE"], 1.0, 1.4); flash(E["NEWS"] - 1, 1.0, 1.4); flash(E["NEWS"] + 3, 0.0, 1.4)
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
from bpy_extras.object_utils import world_to_camera_view
def in_view(objs, f):
    """any bbox corner (or centre) inside the frame and not hidden behind something (ray from the lens)"""
    fs(f); dg_ = bpy.context.evaluated_depsgraph_get(); cp = CAM.matrix_world.translation
    for o in objs:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; pts.append(sum(pts, Vector()) / 8)
        for q in pts:
            v = world_to_camera_view(sc, CAM, q)
            if v.z > 0 and -0.05 <= v.x <= 1.05 and -0.05 <= v.y <= 1.05:
                d = q - cp; hit, loc, *_ = sc.ray_cast(dg_, cp, d.normalized(), distance=d.length - 0.03)
                if not hit: return True
    return False
def appear_unseen(objs, f0, f1, label):
    for o in objs: o.hide_viewport = False; o.hide_render = False
    for f in range(f0, f1):
        if not in_view(objs, f):
            for o in objs: vis(o, 1, False); vis(o, f, True)
            log("appear", label, f); return f
    for o in objs: vis(o, 1, False); vis(o, f1, True)
    log("APPEAR_SEEN", label, f1); return f1
appear_unseen([AXH, O["AxeHead"]] + [o for o in O if o.name.startswith("AxeChip")], 800, 990, "axe")
appear_unseen([O["Crate"], O["Crate2"], O["CrateLid"], O["Matchbox"], O["Logo_Crate"]] + [o for o in O if o.name.startswith("SpareDyn")], 1046, 1280, "crates")
appear_unseen([DYN, STRAP, FUSE], 1230, 1380, "bundle")
for _o in (O["StrapBand"],): vis(_o, 1, False)
for o in [O["Matchbox"]] + [o for o in O if o.name.startswith("SpareDyn")]: vis(o, E["BLAST"], False)
for o in (DYN, STRAP, FUSE): vis(o, E["BLAST"], False)
_prev = None; worst = []
for f in range(1, END + 1):
    fs(f); M = CAM.matrix_world.copy()
    if _prev is not None and f not in (E["NEWS"],):
        ang = math.degrees(_prev.to_quaternion().rotation_difference(M.to_quaternion()).angle); mv = (M.translation - _prev.translation).length
        worst.append((min(ang, 360 - ang), mv, f))
    _prev = M
worst.sort(reverse=True); log("camera worst turns", [(round(a, 1), round(m, 2), f) for a, m, f in worst[:6]])
# the crown is lifted out of the picture while the camera looks down on the slice (it goes and comes back unseen)
CROWN = [O["Oak_Top"]] + [o for o in O if o.name.startswith("Oak_Leaves")]
for f in range(E["CUT_ON"] - 20, 478):
    if not in_view(CROWN, f):
        for o in CROWN: vis(o, 1, True); vis(o, f, False)
        log("crown off", f); break
else:
    log("CROWN_OFF_SEEN")
for f in range(E["CUT_OFF"], 700):
    if not in_view(CROWN, f):
        for o in CROWN: vis(o, f, True)
        log("crown on", f); break
log("camera done")
