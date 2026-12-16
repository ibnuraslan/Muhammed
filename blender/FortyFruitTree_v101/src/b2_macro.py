"""C27 stage 2: hero plum branch, knife cut, sap, peach bud chip pressed in by an MPFB hand, tape, x-ray fusion, peach branch growth.
blender -b base.blend --python b2_macro.py -- <assets_dir> <out.blend>"""
import bpy, sys, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
A, OUT = sys.argv[sys.argv.index("--")+1:][:2]
HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.join(HERE, "../../pipeline")
sc = bpy.context.scene
R_ = math.radians
random.seed(27)
exec(open(os.path.join(HERE, "lib.py")).read())

# ------------------------------------------------------------------ hero plum branch from the trunk
tree = bpy.data.objects["Tree"]
n = len(tree.data.vertices); co = np.empty(n * 3, dtype=np.float32); tree.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
M = np.array(tree.matrix_world); W = co @ M[:3, :3].T + M[:3, 3]
band = W[(np.abs(W[:, 2] - 1.05) < 0.04) & (np.abs(W[:, 0]) < 0.6) & (np.abs(W[:, 1]) < 0.6)]
TC = Vector(band.mean(0)); print("TRUNK centre @1.05", TC, len(band))
S0 = TC + Vector((0, 0, 0.0))
D = Vector((-0.57, -0.82, 0.40)).normalized()
LEN = 1.55
# polyline with a gentle upward bend
pts = []
for i in range(21):
    t = i / 20; p = S0 + D * (LEN * t) + Vector((0, 0, 0.10 * math.sin(math.pi * t * 0.9)))
    pts.append(p)
radii = [0.045 * (1 - t) + 0.008 * t for t in [i / 20 for i in range(21)]]
GT = 0.62                                   # graft position along the branch (fraction)
def along(t):
    f = t * 20; i = min(19, int(f)); u = f - i; return pts[i].lerp(pts[i + 1], u)
G = along(GT); Gd = (along(GT + 0.01) - along(GT - 0.01)).normalized()
RG = 0.045 * (1 - GT) + 0.008 * GT
print("GRAFT", G, "radius", RG)
hero = curve_obj("HeroBranch", pts, radii, mat=bark_mat("PlumBark", tint=(0.62, 0.33, 0.30, 1), xray=True))
# convert to mesh (static), keep box-projected bark
SIDE = Gd.cross(Vector((0, 0, 1))).normalized()          # horizontal perpendicular
if SIDE.dot(Vector((0, -1, 0))) < 0: SIDE = -SIDE
UPN = SIDE.cross(Gd).normalized()
if UPN.z < 0: UPN = -UPN
CN = (SIDE * 0.85 + UPN * 0.5).normalized()                # cut surface normal (faces the macro camera)
CUT = G + CN * RG                                            # point on the bark where the cut is made
print("SIDE", SIDE, "UPN", UPN, "CN", CN)

# ------------------------------------------------------------------ clear the tree's own leaves/twigs around the graft and the macro camera corridor
def clear_zone(obj, segs, keep_mat="trunk"):
    me = obj.data; npoly = len(me.polygons)
    cen = np.empty(npoly * 3, dtype=np.float32); me.polygons.foreach_get("center", cen); cen = cen.reshape(-1, 3)
    mi = np.empty(npoly, dtype=np.int32); me.polygons.foreach_get("material_index", mi)
    Mw = np.array(obj.matrix_world); Wc = cen @ Mw[:3, :3].T + Mw[:3, 3]
    kill = np.zeros(npoly, bool)
    for a, b, rad in segs:
        a = np.array(a); b = np.array(b); ab = b - a; t = np.clip(((Wc - a) @ ab) / max(1e-9, ab @ ab), 0, 1)
        d = np.linalg.norm(Wc - (a + t[:, None] * ab), axis=1); kill |= d < rad
    keep_idx = [i for i, m in enumerate(me.materials) if keep_mat in m.name]
    kill &= ~np.isin(mi, keep_idx)
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    _bm.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(kill)[0]], context='FACES'); bm.to_mesh(me); bm.free()
    print("CLEARED faces", int(kill.sum()))
CUT0 = G + CN * RG
CNh0 = Vector((CN.x, CN.y, 0)).normalized()
clear_zone(tree, [(G - Gd * 0.35, G + Gd * 0.45, 0.42), (CUT0, CUT0 + CN * 1.2 + UPN * 0.3, 0.45), (G, G + UPN * 0.9 + CN * 0.3, 0.38),
                  (CUT0, CUT0 + CNh0 * 6.0 + Vector((0, 0, 0.25)), 0.5), (CUT0 + Vector((0, 0, 0.3)), CUT0 + CNh0 * 3.0 + Vector((0, 0, 0.5)), 0.5),
                  (G + UPN * 0.1, G + UPN * 0.8 + CN * 0.4, 0.5)])
# ------------------------------------------------------------------ cut face (pale green cambium) grows as the blade slides
cut = sliver("CutFace", 0.034, 0.012, 0.0015, mat=cambium_mat())
orient(cut, CUT - CN * 0.0012, Gd, CN)
cut.scale = (0.001, 1, 1); key_scale(cut, 25, (0.001, 1, 1)); key_scale(cut, 145, (1, 1, 1))
# bark chip that peels off with the blade and drops
chip_off = sliver("BarkChipOff", 0.034, 0.012, 0.003, mat=bpy.data.materials["PlumBark"])
orient(chip_off, CUT + CN * 0.0005, Gd, CN)
chip_off.hide_render = True; key_vis(chip_off, 1, False); key_vis(chip_off, 140, True); key_vis(chip_off, 205, False)
chip_off.keyframe_insert("location", frame=145); chip_off.keyframe_insert("rotation_euler", frame=145)
chip_off.location = CUT + CN * 0.02 - Vector((0, 0, 0.09)) + Gd * 0.02; chip_off.rotation_euler.x += 1.2
chip_off.keyframe_insert("location", frame=200); chip_off.keyframe_insert("rotation_euler", frame=200)
# sap beads glisten on the fresh cut
for i, (u, v, f0) in enumerate(((-0.010, 0.002, 150), (0.004, -0.003, 162), (0.012, 0.003, 175), (-0.002, 0.004, 190))):
    b = bead("Sap%d" % i, 0.0018 + 0.0006 * (i % 2))
    b.location = CUT + Gd * u + UPN * v + CN * 0.0006
    key_scale(b, 1, (0, 0, 0)); key_scale(b, f0, (0, 0, 0)); key_scale(b, f0 + 25, (1, 1, 0.65))
    key_vis(b, 1, True); key_vis(b, 312, False)          # the bud chip covers them from f300

# ------------------------------------------------------------------ knife (blade straightened), slicing f25-145
T2 = CN.cross(Gd).normalized()
SHOULDER = CUT + Gd * 0.38 + CN * 0.22 - UPN * 0.28
if T2.dot(SHOULDER - CUT) < 0: T2 = -T2          # the handle side of the blade points toward the shoulder
kn = import_glb(os.path.join(A, "sf/knife.glb"), "Knife")
straighten_knife(kn)
# knife local: blade along +Y from the pivot (origin), flat normal = X, handle along -Y.  World: blade points across the
# branch (-T2), flat parallel to the bark (X = CN), drawn along -Gd for a shallow slice
rig, body = make_hand_actor()
RH = RigidHand(rig, "R")
EDES = (Gd * 0.80 - UPN * 0.45 + CN * 0.30).normalized()     # forearm leaves the frame toward the camera, low, hand side
KG, e_k = RH.frame_for("wrap_grip", 1)                      # knife handle frame in rig space
KS = 0.85                                                    # knife scaled to a 16 cm pocket knife (handle fits the grip)
for v in kn.data.vertices: v.co *= KS
HANDLE = Matrix.Translation(Vector((0, -0.065 * KS, 0)))          # knife local handle centre
def knife_mat(s_along, lift, roll, tilt=-30.0):     # negative pitch lifts the handle (and the fist) off the bark
    yk = (-Gd).normalized(); zk = CN.copy(); xk = yk.cross(zk).normalized()
    R = Matrix((xk, yk, zk)).transposed() @ Matrix.Rotation(R_(roll), 3, 'Y') @ Matrix.Rotation(R_(tilt), 3, 'X')
    contact = CUT + Gd * s_along + CN * lift
    return Matrix.Translation(contact - R @ (Vector((0, 0.07, -0.012)) * KS)) @ R.to_4x4()
def rig_from_knife(Mk, phi=0.0): return Mk @ HANDLE @ Matrix.Rotation(R_(phi), 4, 'Y') @ KG.inverted()
EK = (Gd * 0.85 - UPN * 0.5).normalized()            # knife forearm: off to the hand side and down, never at the lens
PB_ = rig.pose.bones
TIPS_R = [PB_["finger%d-3.R" % k].tail.copy() for k in range(1, 6)] + [PB_["finger%d-2.R" % k].head.copy() for k in range(1, 6)] + [PB_["wrist.R"].head.copy()]
def dist_axis(p):
    v = p - G; return (v - Gd * v.dot(Gd)).length
best = None
for tilt_ in (-30, -24, -18, -12):
    Mk0 = knife_mat(0.0, -0.0025, 0, tilt_)
    for phi in range(-180, 180, 5):
        Mr = rig_from_knife(Mk0, phi); ed = (Mr.to_3x3() @ e_k).normalized()
        if ed.dot(CN) > 0.3: continue
        if min(dist_axis(Mr @ t) for t in TIPS_R) < RG + 0.018: continue
        sc_ = ed.dot(EK) - 0.25 * abs(phi) / 180
        if best is None or sc_ > best[0]: best = (sc_, phi, tilt_)
PHI = best[1]; TILT = best[2]; ROLL = 0
print("KNIFE hand phi", PHI, "tilt", TILT, "score", round(best[0], 3))
KF = ((1, 0.034, 0.006), (25, 0.022, 0.0), (85, 0.0, -0.0025), (145, -0.022, 0.0), (172, 0.02, 0.04), (200, 0.16, 0.10))
def interp(keys, f):
    for (f0, *a0), (f1, *a1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            u = (f - f0) / (f1 - f0); u = u * u * (3 - 2 * u); return [x + (y - x) * u for x, y in zip(a0, a1)]
    return list(keys[-1][1:])
for f in range(1, 201, 2):
    s_, l_ = interp(KF, f); Mk = knife_mat(s_, l_, ROLL, TILT)
    kn.matrix_world = Mk; kn.keyframe_insert("location", frame=f); kn.keyframe_insert("rotation_euler", frame=f)
    RH.key_rig(f, rig_from_knife(Mk, PHI))
key_vis(kn, 1, True); key_vis(kn, 201, False)
apply_pose(rig, "R", "wrap_grip", 200)

# ------------------------------------------------------------------ peach bud chip (bark shield + bud + leaf-stalk handle), carried in a pinch
bud_chip = sliver("BudChip", 0.030, 0.011, 0.0028, mat=bark_mat("PeachBark", tint=(0.55, 0.42, 0.25, 1)))
bud = bud_obj("PeachBud"); bud.parent = bud_chip; bud.location = (0, 0, 0.0016)
stalk = stalk_obj("BudStalk"); stalk.parent = bud_chip; stalk.location = (0.004, 0, 0.0035); stalk.rotation_euler = (0, 0, 0)
SEAT = Matrix.Translation(CUT + CN * 0.0005) @ basis(Gd, CN).to_4x4()
KP, e_p = RH.frame_for("pinch", 204)
STALK_GRIP = Matrix.Translation(Vector((0.004, 0, 0.0035 + 0.015)))    # chip-local point on the stalk held in the pinch
# chip frame relative to the pinch: stalk (chip local Z) along the pinch's Z, chip X along pinch Y; free roll about the stalk
def rig_from_chip(Mc, roll):
    Rz = Matrix.Rotation(R_(roll), 4, 'Z')
    return Mc @ STALK_GRIP @ Rz @ Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))).inverted() @ KP.inverted()
best = None
for roll in range(0, 360, 6):
    Mr = rig_from_chip(SEAT, roll); ed = (Mr.to_3x3() @ e_p).normalized(); sc_ = ed.dot(EDES)
    if best is None or sc_ > best[0]: best = (sc_, roll)
PROLL = best[1]; print("PINCH roll", PROLL, "elbow match", round(best[0], 3))
APP = [(204, 0.22), (262, 0.06), (292, 0.012), (310, 0.0), (322, 0.0)]
for f in range(204, 323, 2):
    d = interp(APP, f)[0]
    Mc = Matrix.Translation(EDES * d + CN * d * 0.4) @ SEAT
    bud_chip.matrix_world = Mc; bud_chip.keyframe_insert("location", frame=f); bud_chip.keyframe_insert("rotation_euler", frame=f)
    RH.key_rig(f, rig_from_chip(Mc, PROLL))
bud_chip.matrix_world = SEAT; bud_chip.keyframe_insert("location", frame=3000); bud_chip.keyframe_insert("rotation_euler", frame=3000)
key_vis(bud_chip, 1, False); key_vis(bud_chip, 204, True)
key_vis(stalk, 1, False); key_vis(stalk, 204, True); key_vis(stalk, 560, False)
# release: fingers relax, the hand pulls back out of frame
M0 = rig_from_chip(SEAT, PROLL)
apply_pose(rig, "R", "pinch", 330); apply_pose(rig, "R", "pinch", 372)
for f, d in ((324, 0.0), (332, 0.015), (342, 0.05), (372, 0.32)):
    RH.key_rig(f, Matrix.Translation(EDES * d) @ M0)
hide_actor_outside(rig, body, [(1, 201), (204, 372)])

# ------------------------------------------------------------------ grafting tape (wraps while the camera passes behind the branch)
tape = tape_mesh("Tape", G, Gd, RG + 0.0012, 0.045, 5.2, CN, build=(472, 512))
tx = tape.data.materials[0].node_tree.nodes["TapeXray"].outputs[0]
for f, v in ((850, 0.0), (880, 0.85), (1000, 0.85), (1040, 0.0)):
    tx.default_value = v; tx.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ B2: bud swells and first leaves unfurl (f640-800)
key_scale(bud, 600, (1, 1, 1)); key_scale(bud, 760, (1.35, 1.35, 1.6))
for i, (ang, f0) in enumerate(((35, 700), (-40, 740))):
    lf = leaf_copy("BudLeaf%d" % i, 0.022)
    lf.parent = bud_chip; lf.location = (0, 0, 0.007); lf.rotation_euler = (R_(ang), 0, R_(90 * i))
    key_scale(lf, 1, (0, 0, 0)); key_scale(lf, f0, (0, 0, 0)); key_scale(lf, f0 + 70, (0.022, 0.022, 0.022))

# ------------------------------------------------------------------ B3: x-ray, glowing veins fuse (f860-960), peach branch grows (f1000-1200)
xr = bpy.data.materials["PlumBark"].node_tree.nodes["XrayAmt"].outputs[0]
for f, v in ((850, 0.0), (880, 1.0), (1000, 1.0), (1040, 0.0)):
    xr.default_value = v; xr.keyframe_insert("default_value", frame=f)
bpy.data.materials["PlumBark"].node_tree.nodes["XrayCentre"].inputs[0].default_value = G[0]
bpy.data.materials["PlumBark"].node_tree.nodes["XrayCentre"].inputs[1].default_value = G[1]
bpy.data.materials["PlumBark"].node_tree.nodes["XrayCentre"].inputs[2].default_value = G[2]
veins_plum = []
for k in range(5):
    a = k / 5 * 2 * math.pi; off = (SIDE * math.cos(a) + UPN * math.sin(a)) * RG * 0.55
    vp = [G - Gd * 0.16 + off + Gd * (0.16 * j / 8) + (CN * 0.004 * math.sin(j)) for j in range(9)]
    v = curve_obj("VeinPlum%d" % k, vp, [0.0016] * 9, mat=glow_mat("GlowTeal", (0.1, 1.0, 0.85, 1), 18))
    v.data.bevel_factor_end = 0; v.data.keyframe_insert("bevel_factor_end", frame=860)
    v.data.bevel_factor_end = 1; v.data.keyframe_insert("bevel_factor_end", frame=925)
    key_vis(v, 1, False); key_vis(v, 855, True); key_vis(v, 1045, False); veins_plum.append(v)
for k in range(3):
    vp = [CUT + CN * 0.003 + Gd * (0.012 - 0.024 * j / 6) + UPN * (0.004 * (k - 1)) - CN * 0.004 * j / 6 for j in range(7)]
    v = curve_obj("VeinPeach%d" % k, vp, [0.0014] * 7, mat=glow_mat("GlowPeach", (1.0, 0.45, 0.15, 1), 18))
    v.data.bevel_factor_end = 0; v.data.keyframe_insert("bevel_factor_end", frame=880)
    v.data.bevel_factor_end = 1; v.data.keyframe_insert("bevel_factor_end", frame=930)
    key_vis(v, 1, False); key_vis(v, 875, True); key_vis(v, 1045, False)
# peach branch grows from the bud
PB0 = CUT + CN * 0.004
pdir = (UPN * 0.8 + CN * 0.35 + Gd * 0.45).normalized()
ppts = [PB0 + pdir * (0.75 * j / 16) + Vector((0, 0, 0.06 * (j / 16) ** 2)) for j in range(17)]
peach_branch = grow_branch("PeachBranch", ppts, 0.018, 0.005, bpy.data.materials["PeachBark"], 1000, 1180)
add_leaves(peach_branch, ppts, 1000, 1180, n=14, size=0.085, seed=1)
add_blossoms("PeachBlossom", ppts, 1150, 1215, n=10, colour=(1.0, 0.35, 0.62, 1), size=0.05, seed=2, tag="peach", cluster=3, spread=0.035)
STORE = {"G": tuple(G), "Gd": tuple(Gd), "CN": tuple(CN), "SIDE": tuple(SIDE), "UPN": tuple(UPN), "CUT": tuple(CUT), "RG": RG,
         "PEACH_PTS": [tuple(p) for p in ppts], "TC": tuple(TC)}
sc["c27"] = str(STORE)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
