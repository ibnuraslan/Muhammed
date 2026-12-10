# exec'd from build_c27_film.py: animation, grafts, cutaways, roots, crate, camera
def fb(bid, u):  # frame at fraction u of beat bid
    a, b = B[bid]; return int(round(a + (b - a) * u))
def smooth01(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerpv(a, b, t): return a + (b - a) * t
def notch_depth(u): return D_TOP + (D_BOT - D_TOP) * max(0.0, min(1.0, (u + L_CH / 2) / L_CH))

def key_obj_matrix(ob, f, Mw):
    ob.matrix_world = Mw; ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)

def key_vis(ob, f, visible):
    ob.hide_render = not visible; ob.hide_viewport = not visible
    ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)
    for fc in fcurves_of(ob):
        if fc.data_path in ("hide_render", "hide_viewport"):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def man_vis(f, visible):
    for o in MAN_OBJS:
        if o.type == 'MESH': key_vis(o, f, visible)
    key_vis(KNIFE, f, visible)
    for c in KNIFE.children: key_vis(c, f, visible)

# ================================================================== knife path (B1 stroke, B5 stroke)
XK = GT.copy(); ZK = -GN; YK = ZK.cross(XK).normalized()         # edge leads along +GT, blade flat on the notch floor, handle toward -GS
KROT = Matrix((XK, YK, ZK)).transposed()
def knife_at_notch(u, lift=0.0, pitch=0.0):
    c = gmat(u, 0.0, GR - notch_depth(u) + lift)
    Rk = Matrix.Rotation(math.radians(pitch), 3, XK) @ KROT
    return Matrix.Translation(c - (Rk @ Vector((0.0055, 0.03, 0.0)))) @ Rk.to_4x4()

S_START, S_END = 1, F(1.25)                    # stroke already under way at frame 1
KN_KEYS = []
for f in range(S_START, S_END + 1, 2):
    t = (f - S_START) / (S_END - S_START); u = lerpv(-0.006, L_CH / 2 + 0.002, smooth01(t * 0.85 + 0.15))
    KN_KEYS.append((f, knife_at_notch(u, 0.0004, 4.0 * (1 - t))))
# exit: blade lifts out of the lower lip and away (carrying nothing; the chip springs off at the lip)
for f in range(S_END + 2, F(1.9) + 1, 2):
    t = smooth01((f - S_END) / (F(1.9) - S_END))
    M0 = knife_at_notch(L_CH / 2 + 0.002, 0.0004)
    KN_KEYS.append((f, Matrix.Translation(GT * 0.03 * t + GN * 0.025 * t - GS * 0.03 * t) @ M0))
# lower to his right hip (out of frame), blade down
HIP = Vector((MAN_POS.x + 0.28, MAN_POS.y + 0.12, 0.92))
Mhip = Matrix.Translation(HIP) @ (Matrix.Rotation(math.radians(180), 3, 'X') @ Matrix.Rotation(math.radians(90), 3, 'Z')).to_4x4()
KN_LAST = KN_KEYS[-1][1]
for f, t in ((F(2.6), 0.5), (F(3.4), 1.0)):
    loc = KN_LAST.translation.lerp(HIP, t); q = KN_LAST.to_quaternion().slerp(Mhip.to_quaternion(), t)
    KN_KEYS.append((f, Matrix.Translation(loc) @ q.to_matrix().to_4x4()))

# ================================================================== man stance + hands for B1-B2
def man_block_S1():
    for f in (1, F(3.0), F(6.0), F(9.0)):
        stand(f, flex=10.0 + (2 if f > 1 else 0), head=(22.0, -4.0), twist=-4.0)
    for s_ in "LR":
        H.key_foot(s_, 1, H.foot_xy(s_, MAN_POS, MAN_YAW), MAN_YAW)
man_block_S1()

# right hand: grip the knife handle at the stroke start, then follow the knife (IK target = knife @ offset)
def solve_grip(frame, Mk):
    KNIFE.matrix_world = Mk; bpy.context.view_layer.update()
    ctr = Mk @ Vector((-0.006, -0.05, 0.0))
    rep = grip_object(RIG, "R", frame, KHANDLE, ctr, (Mk.to_3x3() @ Vector((0, 0, 1))).normalized() * -1 if False else -GN * -1)
    sc.frame_set(frame); return rep
sc.frame_set(1)
KNIFE.matrix_world = KN_KEYS[0][1]; bpy.context.view_layer.update()
ctr = KN_KEYS[0][1] @ Vector((-0.006, -0.05, 0.0))
GRIP_R = grip_object(RIG, "R", 1, KHANDLE, ctr, ZK)
print("GRIP_R", GRIP_R)
sc.frame_set(1)
HR0 = RIG.pose.bones["IK_hand.R"].matrix.copy()
OFF_R = KN_KEYS[0][1].inverted() @ HR0
for f, Mk in KN_KEYS:
    key_obj_matrix(KNIFE, f, Mk)
    pb = RIG.pose.bones["IK_hand.R"]; R.key_world("IK_hand.R", f, Mk @ OFF_R)

POLE_R = Vector((MAN_POS.x + 0.6, MAN_POS.y + 0.05, 0.55))
pbp = RIG.pose.bones["Pole_elbow.R"]
pbp.location = RIG.data.bones["Pole_elbow.R"].matrix_local.to_3x3().inverted() @ (POLE_R - RIG.data.bones["Pole_elbow.R"].head_local)
pbp.keyframe_insert("location", frame=1); pbp.keyframe_insert("location", frame=F(3.4))
sc.frame_set(1)
print("FOREARM clearance", min(_dist_to(S1, RIG.pose.bones[b].head.lerp(RIG.pose.bones[b].tail, u)) for b in ("lowerarm01.R", "lowerarm02.R") for u in (0, 0.5, 1)))
# chip: rides on the blade, springs off the lip and tumbles to the ground
CH0 = CHIP.matrix_world.copy()
key_obj_matrix(CHIP, 1, CH0); key_obj_matrix(CHIP, S_END - 10, CH0)
pop = [(S_END, Vector((0, 0, 0)), 0), (S_END + 8, GN * 0.012 + GT * 0.01, 25), (S_END + 20, GN * 0.03 + GT * 0.03 - Vector((0, 0, 0.02)), 80),
       (S_END + 40, GN * 0.05 + GT * 0.05 - Vector((0, 0, 0.17)), 200), (S_END + 70, GN * 0.07 + GT * 0.06 - Vector((0, 0, 0.6)), 380)]
for f, d, ang in pop:
    key_obj_matrix(CHIP, f, Matrix.Translation(d) @ CH0 @ Matrix.Rotation(math.radians(ang), 4, Vector((0.3, 1, 0.2)).normalized()))
key_vis(CHIP, S_END + 71, False)

# sap beads swell after the stroke passes
for i, ob in enumerate(SAP):
    f0 = S_START + 25 + 18 * i
    ob.scale = (0.01, 0.01, 0.01); ob.keyframe_insert("scale", frame=1); ob.keyframe_insert("scale", frame=f0)
    ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=f0 + 70)
    ob.scale = (1.25, 1.25, 1.3); ob.keyframe_insert("scale", frame=fb("B2", 0.6))
    ob.scale = (0.01, 0.01, 0.01); ob.keyframe_insert("scale", frame=fb("B3", 0.05))      # pressed away under the bud chip

# bud chip: enters (left hand, pinching the stalk), seats into the notch
BC_HOME = BUDCHIP_HOME.copy()
BC_SEAT = [(fb("B2", 0.45), Matrix.Translation(GN * 0.03 - GT * 0.015) @ BC_HOME @ Matrix.Rotation(0.12, 4, 'Z')),
           (fb("B2", 0.7), Matrix.Translation(GN * 0.006) @ BC_HOME), (fb("B2", 0.85), BC_HOME)]
# left hand pinches the stalk (solved once at the seated pose); the chip is in his fingers from frame 1
sc.frame_set(BC_SEAT[-1][0]); KEY_SEATED = BC_SEAT[-1][0]
key_obj_matrix(BUDCHIP, KEY_SEATED, BC_HOME)
stub_mid = (STUB.matrix_world @ (sum((v.co for v in STUB.data.vertices), Vector()) / 8))
def pinch_at(frame, C, fdir, pnorm):
    fdir = fdir.normalized(); place_hand(RIG, "L", frame, C - fdir * 0.075, pnorm, fdir); apply_pose(RIG, "L", "pinch", frame)
    pb = RIG.pose.bones["IK_hand.L"]; rest3 = RIG.data.bones["IK_hand.L"].matrix_local.to_3x3().inverted()
    for _ in range(5):
        sc.frame_set(frame)
        pp = (RIG.pose.bones["finger1-3.L"].tail + RIG.pose.bones["finger2-3.L"].tail) / 2
        d = C - pp; pb.location = pb.location + rest3 @ d; pb.keyframe_insert("location", frame=frame, group=pb.name)
    sc.frame_set(frame); pp = (RIG.pose.bones["finger1-3.L"].tail + RIG.pose.bones["finger2-3.L"].tail) / 2
    return (C - pp).length
best = None
nth = sd.cross(GS).normalized()
for fd in (Vector((0.3, 0.5, -1)), Vector((0.5, 0.3, -1)), Vector((0.2, 0.7, -0.8)), Vector((0.6, 0.6, -0.6)), Vector((0.0, 0.8, -0.6)), Vector((0.4, 0.9, -0.2)), Vector((-0.2, 0.6, -0.8))):
    for pn in (nth, -nth, Vector((0, 0, -1)), Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((-1, 0, 0))):
        e = pinch_at(KEY_SEATED, stub_mid + sd * 0.003, fd, pn)
        sc.frame_set(KEY_SEATED); wr = RIG.pose.bones["wrist.L"].head; ik = RIG.pose.bones["IK_hand.L"].head
        clear = min(_dist_to(S1, RIG.pose.bones[b].head.lerp(RIG.pose.bones[b].tail, u)) for b in
                    ["finger%d-%d.L" % (k, j) for k in (2, 3, 4, 5) for j in (1, 2, 3)] + ["wrist.L", "lowerarm02.L"] for u in (0.0, 0.5, 1.0))
        err = e + (wr - ik).length + max(0.0, 0.012 - clear) * 10
        if best is None or err < best[0]: best = (err, fd, pn)
GRIP_L = pinch_at(KEY_SEATED, stub_mid + sd * 0.003, best[1], best[2])
print("GRIP_L pinch error m", round(GRIP_L, 4), best)
sc.frame_set(KEY_SEATED); print("GRIP_L clearance", min(_dist_to(S1, RIG.pose.bones["finger%d-%d.L" % (k, j)].tail) for k in (2, 3, 4, 5) for j in (1, 2, 3)))
sc.frame_set(KEY_SEATED); HL0 = RIG.pose.bones["IK_hand.L"].matrix.copy(); OFF_L = BC_HOME.inverted() @ HL0
LHIP = Vector((MAN_POS.x - 0.24, MAN_POS.y + 0.12, 0.95))
H_HIP = Matrix.Translation(LHIP - HL0.translation) @ HL0
H_RISE = Matrix.Translation(GN * 0.08 + Vector((0, 0, 0.12))) @ HL0
BC_PATH = [(1, H_HIP @ OFF_L.inverted()), (fb("B1", 0.75), H_HIP @ OFF_L.inverted()), (fb("B2", 0.05), H_RISE @ OFF_L.inverted())] + BC_SEAT
for f, Mw in BC_PATH: key_obj_matrix(BUDCHIP, f, Mw)
for f in list(range(1, KEY_SEATED + 1, 3)) + [KEY_SEATED]:
    sc.frame_set(f); R.key_world("IK_hand.L", f, BUDCHIP.matrix_world @ OFF_L)
R.key_world("IK_hand.L", fb("B3", 0.12), BC_HOME @ OFF_L)
R.key_world("IK_hand.L", fb("B3", 0.17), Matrix.Translation(sd * 0.06 + GN * 0.02) @ BC_HOME @ OFF_L)
apply_pose(RIG, "L", "pinch", fb("B3", 0.17)); apply_pose(RIG, "L", "relaxed", fb("B3", 0.26))
R.key_world("IK_hand.L", fb("B3", 0.3), Matrix.Translation(sd * 0.10 + GN * 0.16 - GT * 0.16 + Vector((0, 0, 0.04))) @ BC_HOME @ OFF_L)
R.key_world("IK_hand.L", fb("B3", 0.5), H_HIP)

# ================================================================== B3 longitudinal section (cutaway) on the graft
SEC = bpy.data.objects.new("SectionCut", None); link(SEC, COLL["Section"])
SEC.matrix_world = Matrix.Translation(GP) @ FRAME_G.to_4x4()
CUTTERS = []
for nm, off, mt, targets in (("Bark", 0.0, "barkcap", [S1]), ("Phl", 0.00025, "phloem", [LAYERS[0]]),
                             ("Cam", 0.0005, "cambium", [LAYERS[1]]), ("Wd", 0.00075, "wood", [LAYERS[2]])):
    V = [Vector((u, s_, n_)) for u in (-0.03, 0.03) for s_ in (off, 0.1) for n_ in (-0.05, 0.05)]
    Fc = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = new_mesh_obj("SecCut_" + nm, V, Fc, COLL["Section"], smooth=False); ob.data.materials.append(M[mt]); fix_normals(ob)
    ob.parent = SEC; ob.hide_render = True; ob.display_type = 'WIRE'
    for vis in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"): setattr(ob, vis, False)
    for t in targets:
        md = t.modifiers.new("Sec_" + nm, 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = ob; md.solver = 'EXACT'
    CUTTERS.append(ob)
SEC_FAR = Matrix.Translation(GP + GS * 0.05) @ FRAME_G.to_4x4(); SEC_IN = Matrix.Translation(GP) @ FRAME_G.to_4x4()
for f, Mw in ((1, SEC_FAR), (fb("B3", 0.2), SEC_FAR), (fb("B3", 0.42), SEC_IN), (fb("B3", 0.95), SEC_IN), (fb("B4", 0.12), SEC_FAR)):
    key_obj_matrix(SEC, f, Mw)
# glowing threads from the bud chip's cambium into the branch cambium (on the section face)
gb = Batch("FuseThreads")
for k in range(9):
    u = -L_CH / 2 + 0.004 + k * (L_CH - 0.008) / 8
    p0 = gmat(u, 0.0012, GR - notch_depth(u) + 0.0008); p1 = gmat(u + 0.002 * math.sin(k), 0.0012, GR * 0.83)
    mid = p0.lerp(p1, 0.5) + GT * 0.002 * math.cos(k * 1.7)
    pts = bez(p0, p0.lerp(mid, 0.6), mid.lerp(p1, 0.4), p1, 8)
    V, Fc = tube(pts, [0.0007] * 8, sides=6)
    gb.add((V, Fc), Matrix.Identity(4), tuple(p0), 0.05 * k, 99.0)
# a long thread along the cambium line itself (the two cambiums "lock")
for sgn in (-1, 1):
    pts = [gmat(-0.026 + 0.052 * i / 11, 0.0012, GR * 0.83 + 0.0002) for i in range(12)]
    if sgn > 0: pts.reverse()
    V, Fc = tube(pts, [0.0007] * 12, sides=6); gb.add((V, Fc), Matrix.Identity(4), tuple(pts[0]), 0.5, 99.0)
THREADS = gb.build([M["glow"]], COLL["Section"])
add_grow(THREADS, [(1, 0.0), (fb("B3", 0.45), 0.0), (fb("B3", 0.9), 1.25), (fb("B4", 0.08), 1.25), (fb("B4", 0.1), 0.0)], ramp=0.35)
key_vis(THREADS, 1, False); key_vis(THREADS, fb("B3", 0.44), True); key_vis(THREADS, fb("B4", 0.11), False)

# ================================================================== grafted branches
GRAFTS = []
LEAF_OF = {"peach": "peach", "apricot": "peach", "nectarine": "peach", "cherry": "cherry", "almond": "almond", "plum": "plum", "yplum": "plum", "gplum": "plum"}
BLOSSOM_COL = {"peach": [(0.95, 0.12, 0.40), (0.9, 0.2, 0.5)], "apricot": [(1.0, 0.55, 0.45), (1.0, 0.65, 0.55)], "nectarine": [(0.75, 0.05, 0.45)],
               "cherry": [(1.0, 1.0, 1.0), (0.98, 0.95, 0.96)], "almond": [(1.0, 0.85, 0.9), (1.0, 0.92, 0.94)], "plum": [(1.0, 1.0, 1.0)],
               "yplum": [(1.0, 1.0, 0.98)], "gplum": [(0.98, 1.0, 0.98)]}
FRUIT_COLS = {"peach": [(0.95, 0.35, 0.08), (0.85, 0.15, 0.06)], "apricot": [(1.0, 0.5, 0.05), (0.95, 0.42, 0.04)], "nectarine": [(0.75, 0.06, 0.05), (0.9, 0.25, 0.05)],
              "cherry": [(0.45, 0.0, 0.02), (0.65, 0.02, 0.03), (0.9, 0.7, 0.1)], "almond": [(0.35, 0.55, 0.12), (0.45, 0.6, 0.18)],
              "plum": [(0.15, 0.02, 0.25), (0.35, 0.03, 0.12)], "yplum": [(0.95, 0.8, 0.05), (1.0, 0.65, 0.05)], "gplum": [(0.45, 0.75, 0.1), (0.6, 0.8, 0.15)]}
GLOW_COL = {k: v[0] for k, v in FRUIT_COLS.items()}

def make_graft(name, host, base, out_dir, kind, length, f0, f1, fruit_f0, fruit_f1, n_twigs=2, r0=0.007):
    d = (out_dir.normalized() * 0.7 + Vector((0, 0, 0.75))).normalized()
    pts = branch_curve(base, d, length, bend=0.3, droop=0.0, n=12, rng=rng)
    radii = [r0 * (1 - 0.7 * i / 11) for i in range(12)]
    V, Fc = tube(pts, radii, sides=9); allV, allF = list(V), list(Fc); paths = [pts]
    for j in range(n_twigs):
        i = 5 + 3 * j; p = pts[i]; tg = (pts[i + 1] - pts[i]).normalized()
        side = tg.cross(Vector((0, 0, 1))).normalized() * (1 if j % 2 else -1)
        lp = branch_curve(p, (tg * 0.5 + side * 0.8 + Vector((0, 0, 0.3))), length * 0.45, bend=0.2, n=7, rng=rng)
        V2, F2 = tube(lp, [radii[i] * 0.6 * (1 - 0.7 * k / 6) for k in range(7)], sides=7); o = len(allV)
        allV += V2; allF += [tuple(x + o for x in f) for f in F2]; paths.append(lp)
    ob = new_mesh_obj(name, [v - base for v in allV], allF, COLL["Grafts"]); ob.location = base
    ob.data.materials.append(M["twig"]); ob["glowcol"] = GLOW_COL[kind]
    ob.parent = host; ob.matrix_parent_inverse = host.matrix_world.inverted()
    cols = FRUIT_COLS[kind]
    fol = foliage(name, paths, LEAF_OF[kind], base, ob, leaf_birth=(0.15, 0.85), per_node=2, leaf_step=0.03,
                  blossom={"every": 1, "cols": BLOSSOM_COL[kind], "birth": (0.25, 0.75), "life": 0.5, "n": 4, "scale": 2.4},
                  fruit={"every": 2, "kinds": [(kind, c) for c in cols], "birth": (0.0, 0.6), "scale": 1.15}, coll=COLL["Grafts"])
    # growth: the shoot scales out of the bud, leaves and blossoms follow along its length, blossoms fall, fruit later
    ob.scale = (0.02, 0.02, 0.02); ob.keyframe_insert("scale", frame=1); ob.keyframe_insert("scale", frame=f0)
    for f, s_ in ((f0 + int((f1 - f0) * 0.5), 0.75), (f1, 1.0)):
        ob.scale = (s_, s_, s_); ob.keyframe_insert("scale", frame=f)
    add_grow(fol["leaves"], [(f0, 0.0), (f1, 1.15)])
    if "blossom" in fol: add_grow(fol["blossom"], [(f0, 0.0), (f1, 0.75), (f1 + int((f1 - f0) * 0.8), 1.4)])
    if "fruit" in fol: add_grow(fol["fruit"], [(1, 0.0), (fruit_f0, 0.0), (fruit_f1, 0.75)], ramp=0.3)
    for o_ in [ob] + list(fol.values()):
        key_vis(o_, 1, False); key_vis(o_, f0, True)
    GRAFTS.append((ob, fol, kind)); return ob

# G0: the peach bud in the notch (B4)
G0 = make_graft("G0_peach", S1, bud_base, (budaxis * 0.3 + Vector((0, 0, 1))), "peach", 0.62, fb("B4", 0.08), fb("B4", 0.9),
                fb("B8", 0.05), fb("B8", 0.55), n_twigs=2, r0=0.006)
# bud shrinks into the new shoot


def host_point(nm, t, side=1.0):
    pts, radii, lats = SCAF_PTS[nm]; i = int(t * (len(pts) - 1)); p = pts[i]; tg = (pts[i + 1] - pts[i]).normalized()
    sd_ = tg.cross(Vector((0, 0, 1))).normalized() * side
    return p + sd_ * radii[i] * 0.8, sd_
B6_WORDS = ["He", "added", "buds", "and", "branches", "from", "cherries", "almonds", "peaches", "plums", "and", "other", "related", "fruits"]
def word_f(i): a, b = B["B6"]; return int(round(a + (b - a) * i / len(B6_WORDS)))
GRAFT_SPEC = [("S5", 0.45, 1, "apricot", 2), ("S2", 0.45, -1, "cherry", 6), ("S6", 0.40, 1, "almond", 7), ("S3", 0.30, 1, "peach", 8),
              ("S4", 0.5, -1, "yplum", 9), ("S2", 0.70, 1, "nectarine", 11), ("S3", 0.62, -1, "gplum", 11.5), ("S5", 0.72, -1, "cherry", 12),
              ("S6", 0.68, -1, "apricot", 12.5), ("S4", 0.75, 1, "almond", 13), ("S1", 0.78, 1, "plum", 13.3), ("S3", 0.85, 1, "nectarine", 13.6)]
for gi_, (nm, t, side, kind, wi) in enumerate(GRAFT_SPEC):
    bp, od = host_point(nm, t, side)
    f0 = word_f(wi) - 10; f1 = f0 + int(1.3 * FPS)
    make_graft("G%d_%s" % (gi_ + 1, kind), SCAF_OBJ[nm], bp, od, kind, rng.uniform(0.45, 0.65), f0, f1,
               fb("B8", 0.0 + 0.04 * (gi_ % 6)), fb("B8", 0.5 + 0.04 * (gi_ % 6)))
# the base plum's own fruit also swells in B8 (it is already there in B1: keep it)

# ================================================================== wind sway on scaffolds + grafts (not S1 until B4)
for nm, ob in SCAF_OBJ.items():
    if nm == "S1": continue
    ob.rotation_mode = 'XYZ'; ob.keyframe_insert("rotation_euler", frame=1)
    for fc in fcurves_of(ob):
        if fc.data_path == "rotation_euler":
            m = fc.modifiers.new('NOISE'); m.scale = 90 + 20 * fc.array_index; m.strength = 0.025; m.phase = rng.uniform(0, 100)
for ob, fol, kind in GRAFTS:
    ob.rotation_mode = 'XYZ'; ob.keyframe_insert("rotation_euler", frame=1)
    for fc in fcurves_of(ob):
        if fc.data_path == "rotation_euler":
            m = fc.modifiers.new('NOISE'); m.scale = 70; m.strength = 0.04; m.phase = rng.uniform(0, 100)

# ================================================================== time-lapse sky (B4, B6): HDRI + sun spin; B9 golden sunset
wm = WN["Mapping"]; SUNSET = WN["SunsetMix"]
def key_sky(f, rotz, sunset=0.0, strength=1.0):
    wm.inputs["Rotation"].default_value[2] = math.radians(rotz); wm.inputs["Rotation"].keyframe_insert("default_value", index=2, frame=f)
    SUNSET.inputs["Factor"].default_value = sunset; SUNSET.inputs["Factor"].keyframe_insert("default_value", frame=f)
    WN["BG"].inputs["Strength"].default_value = strength; WN["BG"].inputs["Strength"].keyframe_insert("default_value", frame=f)
    SUN.rotation_euler = Euler((math.radians(42 if sunset < 0.5 else 80), 0, math.radians(-35 + rotz))); SUN.keyframe_insert("rotation_euler", frame=f)
    sun_d.color = (1.0, 0.95, 0.86) if sunset < 0.5 else (1.0, 0.62, 0.32); sun_d.keyframe_insert("color", frame=f)
    sun_d.energy = 4.0 if sunset < 0.5 else 3.2; sun_d.keyframe_insert("energy", frame=f)
key_sky(1, 0); key_sky(fb("B4", 0.08), 0); key_sky(fb("B4", 0.9), 360); key_sky(fb("B6", 0.0), 360); key_sky(fb("B6", 1.0), 1080)
key_sky(fb("B8", 0.6), 1080); key_sky(fb("B9", 0.25), 1080, sunset=1.0, strength=0.85)

# ================================================================== roots + soil cutaway (B7)
M["soilside"] = pbr_box("SoilSection", TX("brown_mud_leaves_01"), None, scale=1.2, bump=0.6, sat=1.2, tint=(0.8, 0.6, 0.45))
M["root"] = simple_mat("Root", (0.26, 0.15, 0.08), rough=0.55)
def box_mesh(name, x0, x1, y0, y1, z0, z1, mat, coll):
    V = [Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    Fc = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = new_mesh_obj(name, V, Fc, coll, smooth=False); ob.data.materials.append(mat); fix_normals(ob); return ob
SOIL = box_mesh("SoilBlock", -1.6, 1.6, -1.6, 1.6, -1.1, -0.0005, M["soilside"], COLL["Roots"])
# lawn becomes a thin solid so it can be cut cleanly
bpy.data.objects.remove(LAWN, do_unlink=True)
LAWN = box_mesh("Lawn", -40, 40, -40, 40, -0.02, 0.0, M["grassground"], COLL["Env"])
SOILCUT = box_mesh("SoilCutter", -1.15, 1.15, -1.25, -0.09, -0.95, 0.4, M["soilside"], COLL["Roots"]); SOILCUT.hide_render = True; SOILCUT.display_type = 'WIRE'
for vis in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"): setattr(SOILCUT, vis, False)
for ob in (SOIL, LAWN, MULCH):
    if ob is MULCH:
        sm = ob.modifiers.new("Solid", 'SOLIDIFY'); sm.thickness = 0.01
    md = ob.modifiers.new("SoilCut", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = SOILCUT; md.solver = 'EXACT'
SC_OUT = Vector((0, 0, -1.6)); SC_IN = Vector((0, 0, 0))
for f, v in ((1, SC_OUT), (fb("B7", 0.18), SC_OUT), (fb("B7", 0.4), SC_IN), (fb("B8", 0.12), SC_IN), (fb("B8", 0.3), SC_OUT)):
    SOILCUT.location = v; SOILCUT.keyframe_insert("location", frame=f)
# grass: delete blades inside the cutter (object-space box test)
g = GRASS.modifiers["Grass"].node_group; N_, L_ = g.nodes, g.links
go = next(n for n in N_ if n.type == 'GROUP_OUTPUT'); last = go.inputs[0].links[0].from_socket
oi2 = N_.new("GeometryNodeObjectInfo"); oi2.inputs["Object"].default_value = SOILCUT; oi2.transform_space = 'ORIGINAL'
pos = N_.new("GeometryNodeInputPosition"); sub_ = N_.new("ShaderNodeVectorMath"); sub_.operation = 'SUBTRACT'
L_.new(pos.outputs[0], sub_.inputs[0]); L_.new(oi2.outputs["Location"], sub_.inputs[1])
sep = N_.new("ShaderNodeSeparateXYZ"); L_.new(sub_.outputs[0], sep.inputs[0])
def rng_test(sock, lo, hi):
    a = N_.new("ShaderNodeMath"); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = lo; L_.new(sock, a.inputs[0])
    b = N_.new("ShaderNodeMath"); b.operation = 'LESS_THAN'; b.inputs[1].default_value = hi; L_.new(sock, b.inputs[0])
    m = N_.new("ShaderNodeMath"); m.operation = 'MULTIPLY'; L_.new(a.outputs[0], m.inputs[0]); L_.new(b.outputs[0], m.inputs[1]); return m.outputs[0]
mx_ = N_.new("ShaderNodeMath"); mx_.operation = 'MULTIPLY'; L_.new(rng_test(sep.outputs[0], -1.15, 1.15), mx_.inputs[0]); L_.new(rng_test(sep.outputs[1], -1.25, -0.09), mx_.inputs[1])
mz_ = N_.new("ShaderNodeMath"); mz_.operation = 'MULTIPLY'; L_.new(mx_.outputs[0], mz_.inputs[0]); L_.new(rng_test(sep.outputs[2], -0.6, 0.6), mz_.inputs[1])
dg_ = N_.new("GeometryNodeDeleteGeometry"); dg_.domain = 'INSTANCE'; L_.new(last, dg_.inputs["Geometry"]); L_.new(mz_.outputs[0], dg_.inputs["Selection"])
L_.new(dg_.outputs[0], go.inputs[0])
# roots: a fan lying in the cut plane (y ~ -0.09), half embedded in the soil face; hidden behind the face elsewhere
rb_V, rb_F = [], []
def add_root(p0, d, length, r0, depth=0):
    pts = branch_curve(p0, d, length, bend=0.35, droop=0.25, n=10, rng=rng, wobble=0.05)
    pts = [Vector((p.x, max(p.y, -0.088 + 0.0), min(p.z, -0.03))) for p in pts]
    rr = [r0 * (1 - 0.85 * i / 9) for i in range(10)]
    V, Fc = tube(pts, rr, sides=8); o = len(rb_V); rb_V.extend(V); rb_F.extend([tuple(x + o for x in f) for f in Fc])
    if depth < 2:
        for k in range(2):
            i = 3 + 3 * k; dd = (pts[i + 1] - pts[i]).normalized() + Vector((rng.uniform(-0.6, 0.6), 0, -0.4))
            add_root(pts[i], dd, length * 0.5, rr[i] * 0.7, depth + 1)
for ang in (-160, -130, -100, -80, -50, -20):
    a = math.radians(ang); add_root(Vector((0.03 * math.cos(a), -0.06, -0.04)), Vector((math.cos(a), 0, math.sin(a) * 0.9 - 0.2)), 0.75, 0.022)
ROOTS = new_mesh_obj("Roots", rb_V, rb_F, COLL["Roots"]); ROOTS.data.materials.append(M["root"]); ROOTS["glowcol"] = (1.0, 0.8, 0.25)
# trunk continues down to the root crown
Vt, Ft = tube([Vector((0, 0, 0)), Vector((0, -0.01, -0.12)), Vector((0, -0.02, -0.22))], [0.11, 0.09, 0.05], sides=16)
CROWN = new_mesh_obj("RootCrown", Vt, Ft, COLL["Roots"]); CROWN.data.materials.append(M["root"])
for ob in (ROOTS, CROWN): key_vis(ob, 1, False); key_vis(ob, fb("B7", 0.17), True); key_vis(ob, fb("B8", 0.32), False)

# glow pulses: bark/root materials get an emissive band travelling outward from the roots (scene prop 'pulse')
sc["pulse"] = -1.0; sc["glow"] = 0.0
def add_pulse(mat, sign=1.0, col=(1.0, 0.8, 0.25)):
    nt = mat.node_tree; N2, L2 = nt.nodes, nt.links; b = next(n for n in N2 if n.type == 'BSDF_PRINCIPLED')
    tc_ = N2.new("ShaderNodeTexCoord"); ln = N2.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L2.new(tc_.outputs["Object"], ln.inputs[0])
    pd = N2.new("ShaderNodeAttribute"); pd.attribute_type = 'OBJECT'; pd.attribute_name = "pdist"
    gc = N2.new("ShaderNodeAttribute"); gc.attribute_type = 'OBJECT'; gc.attribute_name = "glowcol"
    pu = N2.new("ShaderNodeAttribute"); pu.attribute_type = 'VIEW_LAYER'; pu.attribute_name = "pulse"
    gl = N2.new("ShaderNodeAttribute"); gl.attribute_type = 'VIEW_LAYER'; gl.attribute_name = "glow"
    m1 = N2.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = sign; L2.new(ln.outputs["Value"], m1.inputs[0])
    a1 = N2.new("ShaderNodeMath"); a1.operation = 'ADD'; L2.new(m1.outputs[0], a1.inputs[0]); L2.new(pd.outputs["Fac"], a1.inputs[1])
    s1 = N2.new("ShaderNodeMath"); s1.operation = 'SUBTRACT'; L2.new(pu.outputs["Fac"], s1.inputs[0]); L2.new(a1.outputs[0], s1.inputs[1])
    # repeating pulses every 0.45 m behind the wave front, each 6 cm wide; nothing ahead of the front
    w1 = N2.new("ShaderNodeMath"); w1.operation = 'WRAP'; w1.inputs[1].default_value = 0.0; w1.inputs[2].default_value = 0.45; L2.new(s1.outputs[0], w1.inputs[0])
    bnd = N2.new("ShaderNodeMapRange"); bnd.inputs["From Min"].default_value = 0.0; bnd.inputs["From Max"].default_value = 0.08
    bnd.inputs["To Min"].default_value = 1.0; bnd.inputs["To Max"].default_value = 0.0; L2.new(w1.outputs[0], bnd.inputs["Value"])
    ahead = N2.new("ShaderNodeMath"); ahead.operation = 'GREATER_THAN'; ahead.inputs[1].default_value = 0.0; L2.new(s1.outputs[0], ahead.inputs[0])
    e1_ = N2.new("ShaderNodeMath"); e1_.operation = 'MULTIPLY'; L2.new(bnd.outputs["Result"], e1_.inputs[0]); L2.new(ahead.outputs[0], e1_.inputs[1])
    e2_ = N2.new("ShaderNodeMath"); e2_.operation = 'MULTIPLY'; L2.new(e1_.outputs[0], e2_.inputs[0]); L2.new(gl.outputs["Fac"], e2_.inputs[1])
    e3_ = N2.new("ShaderNodeMath"); e3_.operation = 'MULTIPLY'; e3_.inputs[1].default_value = 3.0; L2.new(e2_.outputs[0], e3_.inputs[0])
    b.inputs["Emission Color"].default_value = (*col, 1); L2.new(e3_.outputs[0], b.inputs["Emission Strength"])
for mn in ("bark", "twig", "bark_s1"): add_pulse(M[mn], 1.0, (1.0, 0.75, 0.2))
add_pulse(M["root"], -1.0, (1.0, 0.75, 0.2))
for ob, fol, kind in GRAFTS:
    mc = M["twig"].copy(); mc.name = "Twig_" + kind + "_" + ob.name; ob.data.materials[0] = mc
    add_pulse(mc, 1.0, tuple(min(1.0, c * 1.4 + 0.1) for c in GLOW_COL[kind]))
TRUNK["pdist"] = 0.0; TRUNK["glowcol"] = (1.0, 0.85, 0.3); CROWN["pdist"] = 0.0; CROWN["glowcol"] = (1.0, 0.85, 0.3)
ROOTS["pdist"] = 0.0
for nm, *rest in SCAF:
    o = SCAF_OBJ[nm]; o["pdist"] = o.matrix_world.translation.z; o["glowcol"] = (0.9, 0.85, 0.3)
for ob, fol, kind in GRAFTS:
    hp = ob.parent; ob["pdist"] = hp["pdist"] + (ob.matrix_world.translation - hp.matrix_world.translation).length
for f, p, gv in ((1, -1.0, 0.0), (fb("B7", 0.35), -1.0, 0.0), (fb("B7", 0.42), -0.9, 1.0), (fb("B8", 0.15), 3.2, 1.0), (fb("B8", 0.3), 3.6, 0.0)):
    sc["pulse"] = p; sc["glow"] = gv; sc.keyframe_insert('["pulse"]', frame=f); sc.keyframe_insert('["glow"]', frame=f)

# ================================================================== crate with the logo (B5, B9)
CR = Vector((0.62, -0.78, 0.0)); CRYAW = math.radians(-12)
crate_parts = []
def slat(x0, x1, y0, y1, z0, z1):
    return box_mesh("CrateSlat", x0, x1, y0, y1, z0, z1, M["wood"], COLL["Props"])
W_, D_, Ht = 0.46, 0.32, 0.26
for z in (0.01, 0.10, 0.18):
    crate_parts += [slat(-W_ / 2, W_ / 2, -D_ / 2, -D_ / 2 + 0.012, z, z + 0.075), slat(-W_ / 2, W_ / 2, D_ / 2 - 0.012, D_ / 2, z, z + 0.075),
                    slat(-W_ / 2, -W_ / 2 + 0.012, -D_ / 2, D_ / 2, z, z + 0.075), slat(W_ / 2 - 0.012, W_ / 2, -D_ / 2, D_ / 2, z, z + 0.075)]
for x in (-W_ / 2, W_ / 2 - 0.03):
    for y in (-D_ / 2, D_ / 2 - 0.03): crate_parts.append(slat(x, x + 0.03, y, y + 0.03, 0.0, Ht))
crate_parts.append(slat(-W_ / 2, W_ / 2, -D_ / 2, D_ / 2, 0.0, 0.012))
CRATE = bpy.data.objects.new("Crate", None); link(CRATE, COLL["Props"])
for o in crate_parts: o.parent = CRATE
# logo plate burned into the front slats (one plane, dark logo)
lim = img(os.path.join(HERE, "..", "..", "assets", "brand", "DaKrasFilms_logo_dark.png"))
asp = lim.size[0] / max(1, lim.size[1]); lw = 0.36; lh = lw / asp
lm, lnt, lb = mat_new("LogoBrand"); LN, LL = lnt.nodes, lnt.links
lt = LN.new("ShaderNodeTexImage"); lt.image = lim; lt.extension = 'CLIP'
LL.new(lt.outputs["Color"], lb.inputs["Base Color"]); setin(lb, "Roughness", 0.6)
mxs = LN.new("ShaderNodeMixShader"); trn = LN.new("ShaderNodeBsdfTransparent")
LL.new(lt.outputs["Alpha"], mxs.inputs[0]); LL.new(trn.outputs[0], mxs.inputs[1]); LL.new(lb.outputs[0], mxs.inputs[2])
LL.new(mxs.outputs[0], LN["Material Output"].inputs["Surface"])
V = [Vector((-lw / 2, -D_ / 2 - 0.0015, 0.17 - lh / 2)), Vector((lw / 2, -D_ / 2 - 0.0015, 0.17 - lh / 2)), Vector((lw / 2, -D_ / 2 - 0.0015, 0.17 + lh / 2)), Vector((-lw / 2, -D_ / 2 - 0.0015, 0.17 + lh / 2))]
LOGO = new_mesh_obj("Logo", V, [(0, 1, 2, 3)], COLL["Props"], smooth=False); LOGO.data.materials.append(lm)
uvl = LOGO.data.uv_layers.new(name="UVMap")
for i, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uvl.data[i].uv = (u, v)
LOGO.parent = CRATE
# crate filled with mixed fruit
fbt = Batch("CrateFruit"); kinds = list(FRUIT_COLS.keys())
for i in range(26):
    kind = kinds[i % len(kinds)]; c = FRUIT_COLS[kind][i % len(FRUIT_COLS[kind])]
    p = Vector((-0.17 + 0.34 * ((i * 7) % 34) / 33, rng.uniform(-0.1, 0.1), 0.17 + 0.03 * (i % 3)))
    Mf = Matrix.Translation(p + Vector((0, 0, 0.04))) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(rng.uniform(1.2, 1.9), 4, 'X')
    fbt.add(FRUIT_T[kind], Mf, tuple(p), 0.0, 99.0, c, FRUIT_MAT[kind])
CF = fbt.build([M["fruit_fuzzy"], M["fruit_gloss"], M["fruit_bloom"]], COLL["Props"]); CF.parent = CRATE
# crate filler (dark straw bed under the fruit)
straw = slat(-W_ / 2 + 0.012, W_ / 2 - 0.012, -D_ / 2 + 0.012, D_ / 2 - 0.012, 0.012, 0.19); straw.data.materials[0] = M["mulch"]; straw.parent = CRATE
CRATE.location = CR; CRATE.rotation_euler = (0, 0, CRYAW)
for o in [CRATE] + list(CRATE.children): pass

exec(open(os.path.join(HERE, "build_c27_cam.py")).read())
