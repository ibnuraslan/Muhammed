# exec'd from build_c27_anim.py: man in B5/B8/B9, crate timing, camera path, render settings
def yaw_vec(yaw):  # MPFB faces -Y at yaw 0; returns his forward and his left
    fw = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Vector((0, -1, 0)); lf = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Vector((1, 0, 0))
    return fw, lf
def hang_hands(f, pos, yaw, swing=0.0):
    fw, lf = yaw_vec(yaw)
    for s_, sg in (("L", 1), ("R", -1)):
        p = Vector((pos.x, pos.y, 0)) + lf * sg * 0.25 + fw * (0.04 + swing * sg) + Vector((0, 0, 0.86))
        place_hand(RIG, s_, f, p, -lf * sg + Vector((0, 0, 0)), Vector((0, 0, -1)) + fw * 0.15)
        apply_pose(RIG, s_, "relaxed", f)

# ---- B1/B2 left hand hangs relaxed until it reaches for the bud chip
fw0, lf0 = yaw_vec(MAN_YAW)
for f in (1,):
    p = Vector((MAN_POS.x, MAN_POS.y, 0)) + lf0 * 0.25 + fw0 * 0.04 + Vector((0, 0, 0.86))
    place_hand(RIG, "L", f, p, -lf0, Vector((0, 0, -1)) + fw0 * 0.15); apply_pose(RIG, "L", "relaxed", f)
# overwrite the earlier hip key at B1 0.8 with a natural raise toward the chip pick-up
# (the chip is already in his fingers off-frame; hand comes up from below-left)

# ---- man hidden while the camera is inside the macro/section (B3) and the time-lapse (B4)
HIDE1, SHOW1 = fb("B3", 0.55), fb("B4", 0.55)
man_vis(1, True); man_vis(HIDE1, False); man_vis(SHOW1, True)

# ---- B5 at S3: a second chip cut
pts3, rad3, _ = SCAF_PTS["S5"]; i3 = 5; P3 = pts3[i3]; T3 = (pts3[i3 + 1] - pts3[i3]).normalized()
h = Vector((T3.y, -T3.x, 0)).normalized()
if h.y > 0: h = -h                                             # he stands on the -Y side of the branch
POS5 = Vector((P3.x + h.x * 0.43, P3.y + h.y * 0.43, 0)); YAW5 = math.degrees(math.atan2(-(-h).x, (-h).y)) if False else math.degrees(math.atan2(h.x, -h.y)) + 180
# check facing: forward = yaw_vec(YAW5)[0] should be ~ -h
fw5, lf5 = yaw_vec(YAW5)
if fw5.dot(-h) < 0: YAW5 += 180; fw5, lf5 = yaw_vec(YAW5)
print("B5 stance", POS5, YAW5, fw5)
for f in (HIDE1 + 1, fb("B5", 0.0), fb("B5", 0.5), fb("B6", 0.3)):
    stand(f, pos=POS5, yaw=YAW5, flex=9.0, head=(20.0, 0.0))
for s_ in "LR":
    H.key_foot(s_, HIDE1 + 1, H.foot_xy(s_, POS5, YAW5), YAW5)
for f in (HIDE1, ):   # keep the S1 stance up to the hide frame
    stand(f, flex=12.0, head=(22.0, -4.0), twist=-4.0)
    for s_ in "LR": H.key_foot(s_, f, H.foot_xy(s_, MAN_POS, MAN_YAW), MAN_YAW)
# bark frame at P3 for the knife (blade flat on the bark facing him)
GN3 = (-h * 0.0 + h + Vector((0, 0, 0.6))); GN3 = (GN3 - T3 * GN3.dot(T3)).normalized()
R3k = Matrix((T3, (-GN3).cross(T3).normalized(), -GN3)).transposed()
def knife3(u, lift=0.0):
    c = P3 + T3 * u + GN3 * (rad3[i3] + lift)
    return Matrix.Translation(c - (R3k @ Vector((0.0055, 0.03, 0.0)))) @ R3k.to_4x4()
Mhip5 = Matrix.Translation(Vector((POS5.x, POS5.y, 0.92)) - lf5 * 0.28 + fw5 * 0.1) @ Mhip.to_3x3().to_4x4()
K5 = [(HIDE1 + 1, Mhip5), (fb("B5", 0.0), Mhip5), (fb("B5", 0.35), knife3(-0.02, 0.006)), (fb("B5", 0.42), knife3(-0.018, 0.0003)),
      (fb("B5", 0.72), knife3(0.02, 0.0003)), (fb("B5", 0.85), knife3(0.04, 0.02)), (fb("B6", 0.25), Mhip5)]
for f, Mk in K5:
    key_obj_matrix(KNIFE, f, Mk); R.key_world("IK_hand.R", f, Mk @ OFF_R)
hang_hands(HIDE1 + 2, POS5, YAW5)
# right hand: keep the knife grip fingers (keyed at frame 1) -> re-key grip pose at B5 frames
for f in (HIDE1 + 1, fb("B6", 0.25)):
    for k in (1, 2, 3, 4, 5):
        for j in (1, 2, 3):
            pb = RIG.pose.bones["finger%d-%d.R" % (k, j)]
            fc = [c for c in fcurves_of(RIG) if c.data_path == 'pose.bones["%s"].rotation_quaternion' % pb.name]
            if fc:
                q = [c.evaluate(1) for c in sorted(fc, key=lambda c: c.array_index)]
                pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
for f, Mk in K5:
    R.key_world("IK_hand.R", f, Mk @ OFF_R)
# left hand B5: relaxed at side (re-key after hang_hands keyed both)
HIDE2 = fb("B6", 0.32); man_vis(HIDE2, False)

# ---- B8/B9: under the finished tree, looking up
POS8 = Vector((0.55, -0.72, 0)); CAMEND = Vector((1.75, -2.35, 0.5))
want = ((CAMEND - POS8).to_2d().normalized() * 0.65 + (-POS8).to_2d().normalized() * 0.35).normalized()
YAW8 = 0.0
for yy in range(0, 360, 2):
    if yaw_vec(yy)[0].to_2d().dot(want) > yaw_vec(YAW8)[0].to_2d().dot(want): YAW8 = float(yy)
fw8, lf8 = yaw_vec(YAW8)
SHOW2 = fb("B8", 0.35)
man_vis(SHOW2, True)
KN_AWAY = Matrix.Translation(Vector((0, 0, -5))) @ Mhip5
key_vis(KNIFE, SHOW2, False)
for c in KNIFE.children: key_vis(c, SHOW2, False)
stand(SHOW2 - 1, pos=POS8, yaw=YAW8, flex=0.0, head=(-5.0, 0.0))
for s_ in "LR": H.key_foot(s_, SHOW2 - 1, H.foot_xy(s_, POS8, YAW8), YAW8)
for f, hd, tw in ((fb("B8", 0.6), (-18.0, 6.0), 4.0), (fb("B8", 0.95), (-26.0, -4.0), -2.0), (fb("B9", 0.4), (-30.0, -10.0), -6.0), (fb("B9", 0.8), (-24.0, 6.0), 3.0), (END, (-22.0, 8.0), 4.0)):
    stand(f, pos=POS8, yaw=YAW8, flex=-4.0, head=hd, twist=tw)
for f in (SHOW2 - 1, fb("B8", 0.7), fb("B9", 0.3), fb("B9", 0.75), END):
    hang_hands(f, POS8, YAW8, swing=0.02 * math.sin(f * 0.05))
# eyes look up in wonder
for s_ in "LR":
    pb = RIG.pose.bones["eye." + s_]; pb.rotation_mode = 'QUATERNION'
    for f, ang in ((1, 0.0), (SHOW2, 0.0), (fb("B8", 0.75), -14.0), (END, -12.0)):
        pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(ang)); pb.keyframe_insert("rotation_quaternion", frame=f)
# crate appears while the camera is down in the soil cutaway
for o in [CRATE] + list(CRATE.children) + [LOGO, CF]:
    if o.type == 'MESH': key_vis(o, 1, False); key_vis(o, fb("B7", 0.5), True)
CRATE.location = Vector((1.08, -1.32, 0.0))
_d = (CAMEND - CRATE.location).to_2d().normalized(); CRATE.rotation_euler = (0, 0, math.atan2(_d.x, -_d.y))

# ================================================================== camera path (location + target + lens + fstop, PCHIP-smooth, keyed per frame)
def G_(u, s_, n_): return gmat(u, s_, n_)
NOTCHC = G_(0.0, 0.0, GR - 0.002)
bpy.context.view_layer.update()
def wpos(ob): return ob.matrix_world.translation.copy()
# graft cluster targets for B8 (fruit centroid of 4 grafts, at full size)
def fruit_center(ob):
    vs = [ob.matrix_world @ v for v in [Vector(p) for p in [a.vector for a in ob.data.attributes["piv"].data]]]
    return sum(vs, Vector()) / max(1, len(vs))
CL = {}
for ob, fol, kind in GRAFTS:
    if "fruit" in fol and kind not in CL:
        # evaluate at full scale: graft scale keyed 1 later -> use the rest matrix with scale 1
        Mw = ob.parent.matrix_world @ ob.matrix_parent_inverse @ Matrix.Translation(ob.location)
        vs = [Mw @ Vector(a.vector) for a in fol["fruit"].data.attributes["piv"].data]
        CL[kind] = sum(vs, Vector()) / len(vs)
print("CLUSTERS", {k: tuple(round(x, 2) for x in v) for k, v in CL.items()})
FACE8 = Vector((POS8.x, POS8.y, 1.62)) + fw8 * 0.08
TREE_C = Vector((0.0, 0.0, 1.6))
CAMK = []   # (frame, loc, target, lens, fstop)
def ck(f, loc, tgt, lens=35, fs=8.0): CAMK.append((int(f), Vector(loc), Vector(tgt), lens, fs))
# B1: blade mid-stroke (fist on the handle in frame), push + orbit onto the notch, chip pops, sap glistens
FACE1 = Vector((MAN_POS.x, MAN_POS.y + 0.1, 1.6))
ck(1, GP + GN * 0.10 + GT * 0.10 + GS * 0.03, GP - GS * 0.03 + GN * 0.01, 32, 11)
ck(F(1.3), GP + GN * 0.085 + GT * 0.06 + GS * 0.02, NOTCHC - GS * 0.012, 38, 11)
ck(F(2.6), GP + GN * 0.075 + GT * 0.03 + GS * 0.02, NOTCHC, 42, 12)
ck(F(4.2), GP + GN * 0.05 + GT * 0.06 + GS * 0.06, NOTCHC, 40, 12)
# B2: rise to his right side: the fingers seat the bud chip, his face above, looking down at it
ck(fb("B2", 0.0), GP + GN * 0.10 + GT * 0.05 - GS * 0.02, NOTCHC, 40, 11)
ck(fb("B2", 0.5), GP + GT * 0.17 + GN * 0.07 - GS * 0.04, NOTCHC + GS * 0.01, 34, 9)
ck(fb("B2", 0.95), GP + GT * 0.16 + GN * 0.06 - GS * 0.02, NOTCHC, 36, 11)
# B3: dive at the bud -> section face (camera on the cut side), slow orbit
ck(fb("B3", 0.25), GP + GN * 0.10 + GT * 0.11 + GS * 0.06, NOTCHC, 38, 11)
ck(fb("B3", 0.5), GP + GS * 0.12 + GN * 0.03 - GT * 0.03, G_(0.0, 0.0, GR * 0.6), 38, 14)
ck(fb("B3", 0.95), GP + GS * 0.11 + GN * 0.02 + GT * 0.045, G_(0.0, 0.0, GR * 0.6), 38, 14)
# B4: ride the shoot upward, then pull back to the whole tree
TOPG0 = wpos(G0) + Vector((0, 0, 0.6))
ck(fb("B4", 0.15), bud_base + GS * 0.12 + GN * 0.05 + Vector((0, 0, 0.03)), bud_base + Vector((0, 0, 0.02)), 35, 11)
ck(fb("B4", 0.45), bud_base + GS * 0.22 + GN * 0.12 + Vector((0, 0, 0.25)), bud_base + Vector((0, 0, 0.25)), 32, 8)
ck(fb("B4", 0.75), bud_base + GS * 0.45 + GN * 0.35 + Vector((0, 0, 0.5)), bud_base + Vector((0, 0, 0.4)), 30, 8)
ck(fb("B4", 1.0), Vector((-1.0, -2.9, 1.55)), Vector((-0.1, 0.0, 1.35)), 30, 8)
# B5: swing round his left side (never through him) to a 3/4 front on his face, then rise away to the canopy
FACE5 = Vector((POS5.x, POS5.y, 1.6)) + fw5 * 0.08
ck(fb("B5", 0.15), FACE5 - lf5 * 1.2 - fw5 * 0.1 + Vector((0, 0, -0.05)), FACE5.lerp(P3, 0.3), 32, 8)
ck(fb("B5", 0.55), FACE5 + fw5 * 0.75 - lf5 * 0.75 + Vector((0, 0, -0.15)), FACE5.lerp(P3, 0.35), 32, 8)
ck(fb("B5", 0.95), FACE5 - lf5 * 1.3 + fw5 * 0.6 + Vector((0, 0, 0.5)), FACE5.lerp(P3, 0.5) + Vector((0, 0, 0.3)), 30, 8)
def az_of(v): return math.degrees(math.atan2(v.y, v.x))
def arc_keys(f0, a0, f1, a1, r, z0, z1, tgt0, tgt1, lens, fs, step=22.0):
    n = max(1, int(abs(a1 - a0) / step))
    for k in range(1, n):
        u = k / n; a = math.radians(a0 + (a1 - a0) * u)
        ck(int(f0 + (f1 - f0) * u), Vector((math.cos(a) * r, math.sin(a) * r, z0 + (z1 - z0) * u)), tgt0.lerp(tgt1, u), lens, fs)
# B6: orbit outside the canopy (r 1.9 m) stopping on each graft as it bursts (one per fruit word); arc keys keep it outside
prev = None
for i, (ob, fol, kind) in enumerate([GRAFTS[i] for i in range(1, 6)]):
    base = ob.matrix_world.translation.copy(); c = base + Vector((0, 0, 0.3)); a = az_of(c)
    if prev is not None:
        while a < prev[1]: a += 360
    f = word_f(GRAFT_SPEC[i][4]) - 10 + 45 if i > 0 else word_f(GRAFT_SPEC[0][4]) + 30; z = c.z + 0.3
    if prev is not None: arc_keys(prev[0], prev[1], f, a, 1.9, prev[2], z, prev[3], c, 45, 8)
    ck(f, Vector((math.cos(math.radians(a)) * 1.9, math.sin(math.radians(a)) * 1.9, z)), c, 45, 8)
    prev = (f, a, z, c)
# B7: dive down the trunk, into the soil cutaway, follow the pulses back up
ck(fb("B7", 0.15), Vector((0.25, -1.3, 1.2)), Vector((0.0, 0.0, 0.8)), 32, 8)
ck(fb("B7", 0.38), Vector((0.1, -1.1, 0.15)), Vector((0.0, -0.09, -0.15)), 26, 8)
ck(fb("B7", 0.62), Vector((0.05, -0.85, -0.35)), Vector((0.0, -0.09, -0.35)), 24, 8)
ck(fb("B7", 0.82), Vector((0.1, -0.95, 0.2)), Vector((0.0, -0.05, 0.6)), 24, 8)
ck(fb("B7", 1.0), Vector((0.2, -1.5, 1.0)), Vector((0.0, 0.0, 1.5)), 26, 8)
# B8: from outside the canopy, push to 4 fruit clusters in turn (arc between them), then down to his face
cl = sorted([(az_of(CL[k]), k) for k in ("cherry", "peach", "apricot", "yplum", "nectarine", "almond", "gplum") if k in CL])
a_face = az_of(FACE8)
pick = [k for a, k in cl if a < a_face + 360][:7]
# go round from the B7 end (front, az ~ -82) increasing; take 4 clusters in increasing azimuth after -82
seq = []
for a, k in cl:
    aa = a
    while aa < -82: aa += 360
    seq.append((aa, k))
seq = sorted(seq)[:4]
prev = (fb("B7", 1.0), az_of(Vector((0.2, -1.5, 0))), 1.0, Vector((0.0, 0.0, 1.5)))
for i, (aa, k) in enumerate(seq):
    c = CL[k]; out = Vector((math.cos(math.radians(aa)), math.sin(math.radians(aa)), 0))
    f = fb("B8", 0.08 + 0.15 * i); rc = Vector((c.x, c.y, 0)).length
    arc_keys(prev[0], prev[1], f - 18, aa, 1.9, prev[2], c.z + 0.1, prev[3], c, 40, 9)
    ck(f - 18, out * 1.9 + Vector((0, 0, c.z + 0.1)), c, 40, 9)
    ck(f + 12, out * (rc + 0.5) + Vector((0, 0, c.z + 0.02)), c, 45, 11)
    prev = (f + 14, aa, c.z + 0.1, c)
af = a_face
while af < prev[1]: af += 360
arc_keys(prev[0], prev[1], fb("B8", 0.8), af, 1.9, prev[2], 1.3, prev[3], FACE8, 36, 8)
ck(fb("B8", 0.85), FACE8 + fw8 * 0.6 + lf8 * 0.2 + Vector((0, 0, -0.32)), FACE8 + Vector((0, 0, 0.05)), 32, 6)
# B9: pull back + 360 orbit of the tree at sunset, end low near the crate
ck(fb("B9", 0.05), FACE8 + fw8 * 0.9 + lf8 * 0.4 + Vector((0, 0, -0.1)), FACE8.lerp(TREE_C, 0.4), 32, 8)
for i, ang in enumerate((-60, 30, 120, 210, 300)):
    a = math.radians(ang); ck(fb("B9", 0.2 + 0.13 * i), Vector((math.cos(a) * 3.6, math.sin(a) * 3.6, 2.3 - 0.2 * i)), TREE_C, 28, 8)
ck(fb("B9", 0.92), CAMEND + Vector((0.12, -0.15, 0.08)), Vector((0.85, -0.95, 0.88)), 20, 8)
ck(END, CAMEND + Vector((0.06, -0.09, 0.04)), Vector((0.85, -0.95, 0.85)), 20, 8)
CAMK.sort(key=lambda k: k[0])
xs = [k[0] for k in CAMK]
def vpchip(keys):
    fs_ = [pchip([(k[0], k[1][i]) for k in keys]) for i in range(3)]
    return lambda x: Vector([g(x) for g in fs_])
fl = vpchip([(k[0], k[1]) for k in CAMK]); ft = vpchip([(k[0], k[2]) for k in CAMK])
flens = pchip([(k[0], k[3]) for k in CAMK]); ffs = pchip([(k[0], k[4]) for k in CAMK])
for f in range(1, END + 1):
    CAM.location = fl(f); CAM.keyframe_insert("location", frame=f)
    TGT.location = ft(f); TGT.keyframe_insert("location", frame=f)
    cd.lens = flens(f); cd.keyframe_insert("lens", frame=f)
    cd.dof.aperture_fstop = ffs(f); cd.dof.keyframe_insert("aperture_fstop", frame=f)
for ob in (CAM, TGT):
    for fc in fcurves_of(ob):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# ================================================================== lights: rim + fill (follow the camera, motivated by the sun)
rim_d = bpy.data.lights.new("Rim", 'AREA'); rim_d.energy = 60; rim_d.size = 0.6; rim_d.color = (1.0, 0.85, 0.65)
RIM = link(bpy.data.objects.new("Rim", rim_d), COLL["Env"])
fill_d = bpy.data.lights.new("Fill", 'AREA'); fill_d.energy = 25; fill_d.size = 1.0; fill_d.color = (0.55, 0.7, 1.0)
FILL = link(bpy.data.objects.new("Fill", fill_d), COLL["Env"])
for ob in (RIM, FILL):
    ob.visible_camera = False; ob.visible_glossy = False
    c = ob.constraints.new('TRACK_TO'); c.target = TGT; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
for f in range(1, END + 1, 10):
    cl, tg = fl(f), ft(f); d = (tg - cl); dist = max(0.08, d.length); dn = d.normalized()
    RIM.location = tg + dn * dist * 1.2 + Vector((0, 0, dist * 0.6)); RIM.keyframe_insert("location", frame=f)
    side = dn.cross(Vector((0, 0, 1))).normalized()
    FILL.location = cl + side * dist * 0.8 + Vector((0, 0, dist * 0.3)); FILL.keyframe_insert("location", frame=f)
    s_ = min(1.0, max(0.05, dist / 2.0))
    rim_d.energy = 60 * s_ * s_ * 4 + 2; rim_d.keyframe_insert("energy", frame=f)
    fill_d.energy = 25 * s_ * s_ * 4 + 1; fill_d.keyframe_insert("energy", frame=f)
    rim_d.size = max(0.05, dist * 0.6); rim_d.keyframe_insert("size", frame=f)
    fill_d.size = max(0.08, dist * 0.8); fill_d.keyframe_insert("size", frame=f)

# ================================================================== render settings
cy = sc.cycles
cy.samples = 64; cy.adaptive_threshold = 0.04; cy.use_adaptive_sampling = True; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1
try: cy.texture_limit_render = '2048'
except Exception: pass
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = "//render/C27_"
sc.frame_set(1)
json.dump({"B": B, "END": END, "HIDE": [HIDE1, SHOW1, HIDE2, SHOW2]}, open(OUT + ".frames.json", "w"))
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)
