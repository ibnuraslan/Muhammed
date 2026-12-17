"""C27 stage 3: other grafts + blossom bursts, canopy blossom patches, 40 fruit varieties, roots + soil cutaway + pulses,
Leo, sunset, continuous camera, logo.   blender -b macro.blend --python b3_world.py -- <assets_dir> <out.blend>"""
import bpy, sys, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
A, OUT = sys.argv[sys.argv.index("--")+1:][:2]
HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.join(HERE, "../../pipeline")
sc = bpy.context.scene; R_ = math.radians
exec(open(os.path.join(HERE, "lib.py")).read())
S = eval(sc["c27"]); G, Gd, CN, SIDE, UPN, CUT, TC = (Vector(S[k]) for k in ("G", "Gd", "CN", "SIDE", "UPN", "CUT", "TC")); RG = S["RG"]
PEACH_PTS = [Vector(p) for p in S["PEACH_PTS"]]
rnd = random.Random(2727)
tree = bpy.data.objects["Tree"]
TCz0 = Vector((TC.x, TC.y, 0.0))

# ------------------------------------------------------------------ tree geometry samples
me = tree.data; npoly = len(me.polygons)
cen = np.empty(npoly * 3, dtype=np.float32); me.polygons.foreach_get("center", cen); cen = cen.reshape(-1, 3)
nrm = np.empty(npoly * 3, dtype=np.float32); me.polygons.foreach_get("normal", nrm); nrm = nrm.reshape(-1, 3)
mi = np.empty(npoly, dtype=np.int32); me.polygons.foreach_get("material_index", mi)
Mw = np.array(tree.matrix_world); WC = cen @ Mw[:3, :3].T + Mw[:3, 3]
TRUNK = WC[mi == 0]; LEAF = WC[mi == 2]
rel = LEAF - np.array([TC.x, TC.y, 0]); rh = np.hypot(rel[:, 0], rel[:, 1])
print("LEAF faces", len(LEAF), "canopy z", LEAF[:, 2].min(), LEAF[:, 2].max(), "r max", rh.max())

# ------------------------------------------------------------------ materials for pulses on the real tree
for m in tree.data.materials:
    if "leaves" not in m.name: add_pulse(m)
add_pulse(bpy.data.materials["PlumBark"]); add_pulse(bpy.data.materials["PeachBark"])

# ------------------------------------------------------------------ other grafts on real limbs (taped), branches burst f1531-1603
USED = []
def limb_at(ang_deg, z0, z1, r0, r1):
    a = math.radians(ang_deg); want = np.array([math.cos(a), math.sin(a)])
    rr = TRUNK - np.array([TC.x, TC.y, 0]); h = np.hypot(rr[:, 0], rr[:, 1])
    ok = (TRUNK[:, 2] > z0) & (TRUNK[:, 2] < z1) & (h > r0) & (h < r1)
    for q in USED: ok &= np.linalg.norm(TRUNK - q, axis=1) > 0.7
    cand = TRUNK[ok]; rc = rr[ok]; hc = h[ok]
    sc_ = (rc[:, :2] / hc[:, None]) @ want
    P = cand[np.argmax(sc_)]; USED.append(P)
    near = TRUNK[np.linalg.norm(TRUNK - P, axis=1) < 0.22]
    c = near.mean(0); u, s_, vt = np.linalg.svd(near - c); ax = Vector(vt[0]).normalized()
    if ax.z < 0: ax = -ax
    rad = float(np.median(np.linalg.norm(np.cross(near - c, vt[0]), axis=1)))
    return Vector(c), ax, max(0.03, min(0.09, rad))
BURSTS = [  # (name, angle, colour, word frame, fruit kind)
    ("Cherry", -150, (1.0, 1.0, 1.0, 1), 1531, "cherry"),
    ("Almond", -105, (1.0, 0.72, 0.82, 1), 1555, "almond"),
    ("Peach2", -60, (1.0, 0.28, 0.55, 1), 1579, "peach"),
    ("Plum", -15, (0.93, 0.88, 1.0, 1), 1603, "plum"),
]
BURST_PTS = {}
UANG = math.radians(120.0); CNANG = math.atan2(CN.y, CN.x)
def b5_cam_angle(f):          # the B5 orbit (see camera section): from the CN side to the section side
    u = min(1, max(0, (f - 1392) / 366)); return CNANG + (UANG - CNANG) * u
SCREEN = ((0.36, 0.66), (0.64, 0.72), (0.40, 0.78), (0.62, 0.62))   # where each burst blooms in the frame (x, y from bottom-left)
def b5_cam(f):
    a = b5_cam_angle(f); u = min(1, max(0, (f - 1392) / 366))
    eye = TCz0 + Vector((math.cos(a), math.sin(a), 0)) * (7.2 - 0.4 * math.sin(math.pi * u)) + Vector((0, 0, 2.1 + 0.5 * u))
    return eye, TCz0 + Vector((0, 0, 2.6))
for i, (nm, ang, col, fw, kind) in enumerate(BURSTS):
    eye, tgt = b5_cam(fw + 14); fwd = (tgt - eye).normalized(); right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
    th = 18.0 / 22.0; tw = th * 9 / 16; sx, sy = SCREEN[i]
    ray = (fwd + right * ((sx - 0.5) * 2 * tw) + up * ((sy - 0.5) * 2 * th)).normalized()
    rel_ = LEAF - np.array(eye); t_ = rel_ @ np.array(ray); perp = np.linalg.norm(rel_ - t_[:, None] * np.array(ray), axis=1)
    okr = (perp < 0.25) & (t_ > 1.0)
    if okr.any():
        j = np.argmin(np.where(okr, t_, 1e9)); P = Vector(LEAF[j]) + (Vector(eye) - Vector(LEAF[j])).normalized() * 0.15
    else:
        P = Vector(eye) + ray * 4.5
    ca = math.atan2(P.y - TC.y, P.x - TC.x)
    want = np.array([math.cos(ca), math.sin(ca)])
    P0, ax, rad = limb_at(math.degrees(ca), 1.7, 3.2, 0.5, 2.0)
    out = Vector((want[0], want[1], 0))
    t = tape_mesh("Tape_" + nm, P0, ax, rad + 0.002, 0.06, 5.0, out)
    side = right * (1 if sx > 0.5 else -1)
    d = (side * 0.3 + Vector((0, 0, 0.9)) - fwd * 0.15).normalized()
    pts = [P + d * (1.0 * j / 14) + Vector((0, 0, -0.12 * math.sin(math.pi * j / 14))) for j in range(15)]
    br = grow_branch("Branch_" + nm, pts, 0.03, 0.008, bpy.data.materials["PeachBark"], fw - 30, fw + 4)
    add_leaves(br, pts, fw - 30, fw + 4, n=12, size=0.13, seed=10 + i)
    add_blossoms("Bl_" + nm, pts, fw - 8, fw + 12, n=18, colour=col, size=0.14, seed=20 + i, tag=kind, cluster=4, spread=0.08)
    BURST_PTS[nm] = (pts, kind, col)
    print("BURST", nm, tuple(round(x, 2) for x in P), "graft", tuple(round(x, 2) for x in P0), "eye", tuple(round(x, 2) for x in eye))

# ------------------------------------------------------------------ canopy blossom patches (dozens of varieties), cascade f1640-1745
COLS = [(0.95, 0.15, 0.32, 1), (1.0, 0.55, 0.42, 1), (0.95, 0.32, 0.85, 1), (0.72, 0.55, 1.0, 1), (1.0, 0.95, 0.72, 1), (1.0, 0.62, 0.70, 1),
        (1.0, 1.0, 1.0, 1), (1.0, 0.42, 0.62, 1), (0.85, 0.75, 1.0, 1), (1.0, 0.80, 0.55, 1), (0.98, 0.25, 0.55, 1), (1.0, 0.88, 0.92, 1)]
outer = (rh > 1.2) & (LEAF[:, 2] > 2.2)
pool = LEAF[outer]
centres = [pool[rnd.randrange(len(pool))]]
for _ in range(11):
    d = np.min(np.stack([np.linalg.norm(pool - c, axis=1) for c in centres]), axis=0); centres.append(pool[int(np.argmax(d))])
PATCHES = []
for k, c in enumerate(centres):
    near = pool[np.linalg.norm(pool - c, axis=1) < 0.65]
    sel = near[np.random.default_rng(k).choice(len(near), size=min(len(near), 100), replace=False)]
    f0 = 1640 + int(105 * k / 11)
    for j, p in enumerate(sel):
        up = (Vector((p[0] - TC.x, p[1] - TC.y, 0)).normalized() * 0.9 + Vector((0, 0, 0.3)) + Vector((rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(-.2, .2)))).normalized()
        fl = flower_copy("Patch%d_%d" % (k, j), 0.11 * rnd.uniform(0.85, 1.2), COLS[k])
        s = fl.scale.copy(); fl.matrix_world = Matrix.Translation(Vector(p) + up * 0.03) @ basis(up.orthogonal(), up).to_4x4() @ Matrix.Diagonal(tuple(s) + (1,))
        fa = f0 + rnd.randrange(0, 25)
        key_scale(fl, 1, (0, 0, 0)); key_scale(fl, fa, (0, 0, 0)); key_scale(fl, fa + 16, s); BLOSSOMS.append(fl)
    PATCHES.append((Vector(c), near, COLS[k]))
BLOSSOMS += [o for o in bpy.data.objects if o.name.startswith("PeachBlossom")]

# ------------------------------------------------------------------ fruit sources (real scanned / modelled fruit) with per-object recolour
def fruit_src(name, path, size, rough=0.35):
    o = import_glb(os.path.join(A, path), name)
    me = o.data; vs = [v.co for v in me.vertices]; c = sum(vs, Vector()) / len(vs)
    ext = max(max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3))
    top = max(v.z for v in vs)
    for v in me.vertices: v.co = (v.co - Vector((c.x, c.y, top))) * (size / ext)   # stem/top at origin, hangs down
    for mat in me.materials:
        nt = mat.node_tree; bs = nt.nodes.get("Principled BSDF")
        if not bs: continue
        src = bs.inputs["Base Color"].links[0].from_socket if bs.inputs["Base Color"].links else None
        oi = nt.nodes.new("ShaderNodeObjectInfo"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'COLOR'
        if src: nt.links.new(src, mx.inputs[6])
        else: mx.inputs[6].default_value = bs.inputs["Base Color"].default_value[:]
        nt.links.new(oi.outputs["Color"], mx.inputs[7]); nt.links.new(oi.outputs["Alpha"], mx.inputs[0]); nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough; bs.inputs["Coat Weight"].default_value = 0.35
    o.hide_render = o.hide_viewport = True; o.location = (0, 0, -60)
    return o
FR = {"peach": fruit_src("SrcPeach", "sf/peach.glb", 0.13), "nectarine": fruit_src("SrcNectarine", "sf/nectarine.glb", 0.12),
      "cherry": fruit_src("SrcCherries", "sf/cherries.glb", 0.17, 0.2), "almond": fruit_src("SrcAlmond", "sf/almond.glb", 0.09, 0.5)}
# 40 varieties: (source mesh, colour rgb, tint amount)
VARS = []
for c in ((1, 0.55, 0.25), (1, 0.42, 0.3), (0.95, 0.65, 0.2), (1, 0.75, 0.35), (0.98, 0.35, 0.2), (1, 0.85, 0.55), (0.9, 0.3, 0.25), (1, 0.6, 0.15)):
    VARS.append(("peach", c, 0.35))                                     # peaches + apricots
for c in ((0.95, 0.4, 0.2), (0.9, 0.25, 0.2), (1, 0.7, 0.2), (0.85, 0.5, 0.15), (1, 0.5, 0.35), (0.98, 0.8, 0.3)):
    VARS.append(("nectarine", c, 0.3))                                  # nectarines
for c in ((0.45, 0.1, 0.45), (0.3, 0.08, 0.35), (0.6, 0.1, 0.25), (0.85, 0.75, 0.15), (0.25, 0.15, 0.5), (0.7, 0.15, 0.4), (0.95, 0.55, 0.15),
          (0.5, 0.7, 0.2), (0.4, 0.05, 0.2), (0.8, 0.3, 0.5)):
    VARS.append(("nectarine", c, 0.85))                                 # plums, gages, damsons
for c in ((0.75, 0.02, 0.06), (0.45, 0.0, 0.05), (1, 0.75, 0.25), (0.9, 0.15, 0.1), (0.6, 0.0, 0.12), (1, 0.85, 0.5), (0.95, 0.35, 0.3), (0.3, 0.0, 0.05)):
    VARS.append(("cherry", c, 0.6))                                     # cherries
for c in ((0.55, 0.75, 0.3), (0.5, 0.65, 0.35), (0.65, 0.8, 0.4), (0.6, 0.7, 0.25)):
    VARS.append(("almond", c, 0.75))                                    # almonds in green hull
for c in ((0.95, 0.6, 0.3), (1, 0.5, 0.45), (0.85, 0.65, 0.25), (1, 0.7, 0.4)):
    VARS.append(("peach", c, 0.5))                                      # more apricots
assert len(VARS) == 40, len(VARS)
FRUITS = []
def place_fruit(name, P, var, f_set, f_ripe, scale=1.0):
    kind, col, amt = VARS[var]
    o = bpy.data.objects.new(name, FR[kind].data); link(o)
    o.location = P; o.rotation_euler = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(0, 6.28))
    s = scale * rnd.uniform(0.9, 1.15)
    key_scale(o, 1, (0, 0, 0)); key_scale(o, f_set, (0, 0, 0)); key_scale(o, f_set + 40, (s * 0.35,) * 3); key_scale(o, f_ripe, (s * 0.35,) * 3); key_scale(o, f_ripe + 45, (s,) * 3)
    o.color = (0.35, 0.62, 0.12, 0.9); o.keyframe_insert("color", frame=f_ripe)
    o.color = (col[0], col[1], col[2], amt); o.keyframe_insert("color", frame=f_ripe + 45)
    o["variety"] = var; FRUITS.append(o); return o
vi = 0
def next_var(kind=None):
    global vi
    if kind:
        cands = [i for i, v in enumerate(VARS) if v[0] == kind or (kind == "plum" and v[0] == "nectarine" and v[2] > 0.8)]
        return cands[rnd.randrange(len(cands))]
    vi = (vi + 1) % 40; return vi
# fruit on the patches (3 varieties per patch -> 36) and on the named branches (4 more + the first peach)
BURST_VAR = {"cherry": 28, "almond": 32, "peach": 2, "plum": 15}
var_cycle = [i for i in range(40) if i not in BURST_VAR.values()]; rnd.shuffle(var_cycle); vc = 0
for k, (c, near, col) in enumerate(PATCHES):
    vs3 = [var_cycle[(vc + j) % 36] for j in range(3)]; vc += 3
    sel = near[np.random.default_rng(100 + k).choice(len(near), size=min(len(near), 40), replace=False)]
    for j, p in enumerate(sel):
        fs = 2330 + rnd.randrange(0, 110); fr = 2690 + int(210 * ((k * 40 + j) % 97) / 97)
        place_fruit("Fruit%d_%d" % (k, j), Vector(p) - Vector((0, 0, 0.04)) + Vector((p[0] - TC.x, p[1] - TC.y, 0)).normalized() * 0.08, vs3[j % 3], fs, fr)
for nm, (pts, kind, col) in BURST_PTS.items():
    for j in range(12):
        t = 0.3 + 0.7 * j / 12; P, d = (lambda pp, tt: (pp[min(len(pp) - 1, int(tt * (len(pp) - 1)))], None))(pts, t)
        place_fruit("Fruit_%s_%d" % (nm, j), P + Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), -0.06)), BURST_VAR[kind], 2330 + j * 8, 2720 + j * 14)
for j in range(7):   # the first peach branch (the graft from frame 1)
    t = 0.35 + 0.6 * j / 7; P = PEACH_PTS[min(16, int(t * 16))]
    place_fruit("Fruit_FirstPeach_%d" % j, P + Vector((rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04), -0.06)), j % 8, 2330 + j * 6, 2700 + j * 10, 1.05)
print("FRUITS", len(FRUITS), "varieties", len(set(o["variety"] for o in FRUITS)), "BLOSSOMS", len(BLOSSOMS))
# blossoms shrink away as fruit sets
for fl in BLOSSOMS:
    sc.frame_set(1800); s = tuple(fl.scale)
    fd = 2290 + rnd.randrange(0, 120)
    key_scale(fl, fd, s); key_scale(fl, fd + 30, (0, 0, 0))

# ------------------------------------------------------------------ ground: lawn split along the section plane, soil block, pit, roots
U = Vector((math.cos(math.radians(120)), math.sin(math.radians(120)), 0))   # section normal: the removed half faces the B6 camera (Leo + first graft stay on solid ground)
V = Vector((0, 0, 1)).cross(U)                       # along the section face
lawn = bpy.data.objects["Lawn"]; lawn_mat = lawn.data.materials[0]
def half_plane(name, sign, mat):
    me = bpy.data.meshes.new(name); W_ = 80
    a = TCz0 + V * W_; b = TCz0 - V * W_; c = b + U * W_ * sign; d = a + U * W_ * sign
    me.from_pydata([tuple(a), tuple(b), tuple(c), tuple(d)], [], [(0, 1, 2, 3) if sign < 0 else (3, 2, 1, 0)])
    me.uv_layers.new();
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co; me.uv_layers[0].data[loop.index].uv = (co.x / 160 + 0.5, co.y / 160 + 0.5)
    me.materials.append(mat); o = bpy.data.objects.new(name, me); link(o); return o
lawn_back = half_plane("LawnBack", -1, lawn_mat)
fm = lawn_mat.copy(); fm.name = "LawnFrontMat"
nt = fm.node_tree; outn = nt.nodes["Material Output"]; src = outn.inputs[0].links[0].from_socket
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mxs = nt.nodes.new("ShaderNodeMixShader"); fade = nt.nodes.new("ShaderNodeValue"); fade.name = "Fade"
nt.links.new(fade.outputs[0], mxs.inputs[0]); nt.links.new(src, mxs.inputs[1]); nt.links.new(tr.outputs[0], mxs.inputs[2]); nt.links.new(mxs.outputs[0], outn.inputs[0])
for f, v in ((1, 0), (1862, 0), (1890, 1), (2232, 1), (2262, 0)):
    fade.outputs[0].default_value = v; fade.outputs[0].keyframe_insert("default_value", frame=f)
lawn_front = half_plane("LawnFront", 1, fm)
bpy.data.objects.remove(lawn)
soil = bpy.data.materials.new("Soil"); soil.use_nodes = True; snt = soil.node_tree; bs = snt.nodes["Principled BSDF"]
d = os.path.join(A, "ph/brown_mud_02/textures"); fs = os.listdir(d)
tcn = snt.nodes.new("ShaderNodeTexCoord"); mpn = snt.nodes.new("ShaderNodeMapping"); mpn.inputs["Scale"].default_value = (0.7, 0.7, 0.7); snt.links.new(tcn.outputs["Object"], mpn.inputs[0])
dt = _box_tex(snt, os.path.join(d, [f for f in fs if "diff" in f][0])); snt.links.new(mpn.outputs[0], dt.inputs[0])
hsn = snt.nodes.new("ShaderNodeHueSaturation"); hsn.inputs["Saturation"].default_value = 1.25; hsn.inputs["Value"].default_value = 1.35
snt.links.new(dt.outputs[0], hsn.inputs["Color"]); snt.links.new(hsn.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.8
def box(name, c, size, rotz, mat):
    me = bpy.data.meshes.new(name); import bmesh as _b; bm = _b.new(); _b.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o); o.scale = size; o.rotation_euler = (0, 0, rotz); o.location = c; me.materials.append(mat); return o
rz = math.atan2(U.y, U.x)
DEPTH = 2.6
soil_back = box("SoilSection", TCz0 - U * 3.0 + Vector((0, 0, -DEPTH / 2 - 0.004)), (6.0, 12.0, DEPTH), rz, soil)      # front face = section plane
pit_floor = box("PitFloor", TCz0 + U * 6.0 + Vector((0, 0, -DEPTH - 0.25)), (12.0, 12.0, 0.5), rz, soil)
for sgn in (-1, 1):
    box("PitWall%d" % sgn, TCz0 + U * 6.0 + V * (6.25 * sgn) + Vector((0, 0, -DEPTH / 2)), (12.0, 0.5, DEPTH), rz, soil)
for o in [soil_back, pit_floor] + [bpy.data.objects["PitWall-1"], bpy.data.objects["PitWall1"]]:
    key_vis(o, 1, False); key_vis(o, 1850, True); key_vis(o, 2275, False)
# roots: the real root model under the trunk + a procedural network, all glowing with the pulses
rmat = bark_mat("RootBark", tint=(0.55, 0.38, 0.25, 1), scale=12, pulse=True)
def root_curve(name, P, d, L, r, depth):
    pts = [P]; dd = d.copy()
    for j in range(12):
        dd = (dd + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(-0.15, 0.05)))).normalized()
        pts.append(pts[-1] + dd * (L / 12))
    o = curve_obj(name, pts, [r * (1 - 0.85 * j / 12) for j in range(13)], mat=rmat); key_vis(o, 1, False); key_vis(o, 1840, True); key_vis(o, 2290, False)
    if depth > 0:
        for k in range(2):
            j = 4 + 3 * k; nd = (dd + Vector((rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), -0.3))).normalized()
            root_curve(name + "_%d" % k, pts[j], nd, L * 0.55, r * 0.45, depth - 1)
for k in range(16):
    a = 2 * math.pi * k / 16 + rnd.uniform(-0.2, 0.2); d0 = Vector((math.cos(a), math.sin(a), -0.75)).normalized()
    root_curve("Root%d" % k, TCz0 + Vector((math.cos(a) * 0.2, math.sin(a) * 0.2, -0.05)), d0, rnd.uniform(1.9, 2.6), 0.11, 2)
# pulses: scene properties read by the shaders (View Layer attributes)
sc["PulseT"] = -3.0; sc["PulseOn"] = 0.0
for f, t in ((1, -3.0), (1950, -3.0), (2450, 6.5)):
    sc["PulseT"] = t; sc.keyframe_insert('["PulseT"]', frame=f)
for f, v in ((1, 0.0), (1935, 0.0), (1965, 1.0), (2440, 1.0), (2500, 0.0)):
    sc["PulseOn"] = v; sc.keyframe_insert('["PulseOn"]', frame=f)
# fill light for the cutaway
ad = bpy.data.lights.new("CutawayFill", 'AREA'); ad.energy = 0.0; ad.size = 4.0; ad.color = (1.0, 0.92, 0.82)
af = bpy.data.objects.new("CutawayFill", ad); link(af); af.location = TCz0 + U * 3.0 + Vector((0, 0, -0.6)); af.rotation_euler = (U.to_track_quat('Z', 'Y')).to_euler()
for f, e in ((1, 0), (1850, 0), (1900, 900), (2230, 900), (2280, 0)):
    ad.energy = e; ad.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ Leo: stands by his first graft, looking at it
leo = bpy.data.objects["Leo"]
_la = math.radians(15)
LEO_POS = TCz0 + Vector((math.cos(_la), math.sin(_la), 0)) * 1.3
look = (Vector((G.x, G.y, 0)) - LEO_POS); look.z = 0; look.normalize()
FWD_LOCAL = Vector((0, 1, 0))       # this Tripo glb faces +Y after import (checked in render)
leo.location = LEO_POS; leo.rotation_euler = (0, 0, math.atan2(look.y, look.x) - math.atan2(FWD_LOCAL.y, FWD_LOCAL.x))
for mat in leo.data.materials:
    bs = mat.node_tree.nodes.get("Principled BSDF")
    if bs: bs.inputs["Metallic"].default_value = 0.0; bs.inputs["Roughness"].default_value = 0.55; bs.inputs["Specular IOR Level"].default_value = 0.4
print("LEO at", LEO_POS, "facing", look)

# ------------------------------------------------------------------ sunset in B8: sun lowers and warms (sky gradient unchanged)
sun = bpy.data.objects["Sun"]; sd = sun.data
for f, rx, rz_, col, e in ((1, 50, -40, (1.0, 0.86, 0.68), 6.0), (2540, 50, -40, (1.0, 0.86, 0.68), 6.0), (2760, 72, -60, (1.0, 0.74, 0.48), 6.5), (3090, 74, -62, (1.0, 0.72, 0.46), 6.5)):
    sun.rotation_euler = (R_(rx), 0, R_(rz_)); sun.keyframe_insert("rotation_euler", frame=f)
    sd.color = col; sd.keyframe_insert("color", frame=f); sd.energy = e; sd.keyframe_insert("energy", frame=f)

wl = sc.world.node_tree.nodes["LightBG"]
for f, c in ((1, (0.204, 0.578, 0.846, 1)), (2540, (0.204, 0.578, 0.846, 1)), (2760, (0.42, 0.50, 0.62, 1))):
    wl.inputs[0].default_value = c; wl.inputs[0].keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------------ camera: one continuous move, baked every frame
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); link(cam); sc.camera = cam
cam.data.sensor_fit = 'AUTO'; cam.data.clip_start = 0.004; cam.data.clip_end = 400
cam.data.dof.use_dof = True
K = []   # (frame, eye, target, lens, fstop)
def k(f, eye, tgt, lens, fs=8.0): K.append((f, Vector(eye), Vector(tgt), lens, fs))
L = lambda a, b, c: CUT + CN * a + Gd * b + UPN * c
# B1 macro: the cut, the bud pressed in (f1-330)
k(1, L(0.36, 0.13, -0.10), L(0, 0.05, 0), 40, 5.6)
k(150, L(0.32, 0.08, -0.09), L(0, 0.025, 0), 40, 5.6)
k(300, L(0.27, 0.04, -0.08), L(0, 0.0, 0), 42, 5.6)
k(338, L(0.26, 0.02, -0.07), L(0, 0.0, 0), 42, 5.6)
# horizontal 360 orbit around the graft (f340-640): the tape is wound while the branch hides the cut (f420-505)
e0 = L(0.26, 0.02, -0.07); v0 = Vector((e0.x - G.x, e0.y - G.y, 0)); r0 = v0.length; a0 = math.atan2(v0.y, v0.x)
for i, f in enumerate(range(350, 641, 15)):
    u = (f - 340) / 300; uu = u * u * (3 - 2 * u); a = a0 - 2 * math.pi * uu; r = r0 * (1 + 0.15 * math.sin(math.pi * u))
    w = max(0.0, min(1.0, (f - 430) / 35, (565 - f) / 40))
    k(f, Vector((G.x + r * math.cos(a), G.y + r * math.sin(a), G.z - 0.02 + 0.03 * math.sin(math.pi * u))), G + Vector((-0.28 * w, 0.95 * w, 0.005 + 0.40 * w)), 35, 8)
# B2: push in on the living bud (f640-828)
k(720, L(0.20, 0.01, -0.03), L(0, 0.0, 0.004), 40, 5.6)
k(828, L(0.17, 0.0, 0.0), L(0, 0.0, 0.006), 40, 8)
# B3: x-ray fusion close (f830-1000), then follow the peach branch growing (f1000-1242)
k(960, L(0.19, -0.01, 0.03), L(0, 0.0, 0.004), 38, 11)
PM = PEACH_PTS[8]; PT = PEACH_PTS[16]
CNh = Vector((CN.x, CN.y, 0)).normalized()
k(1100, CUT + CNh * 0.95 + Vector((0, 0, 0.35)) + Gd * 0.05, PM, 32, 8)
k(1242, CUT + CNh * 1.5 + Vector((0, 0, 0.3)) - Gd * 0.05, PEACH_PTS[10], 30, 11)
# B4: pull straight out along the cleared corridor under the canopy, then rise: Leo + the whole tree (f1243-1392)
k(1320, LEO_POS + CNh * 2.8 + Vector((0, 0, 1.45)), (LEO_POS + TCz0) * 0.5 + Vector((0, 0, 1.45)), 26, 16)   # director: closer on Leo
k(1392, TCz0 + CNh * 5.4 + Vector((0, 0, 1.8)), TCz0 + Vector((0, 0, 2.1)), 24, 16)
# B5: orbit from the CN side toward the section side while the named branches burst (f1393-1758)
for f in range(1430, 1759, 30):
    a = b5_cam_angle(f); u = (f - 1392) / 366
    k(f, TCz0 + Vector((math.cos(a), math.sin(a), 0)) * (7.2 - 0.4 * math.sin(math.pi * u)) + Vector((0, 0, 2.1 + 0.5 * u)), TCz0 + Vector((0, 0, 2.6)), 22, 16)
# B6: dive down the trunk into the soil section (f1759-2172)
uu = U
k(1830, TCz0 + uu * 3.6 + Vector((0, 0, 1.2)), TCz0 + Vector((0, 0, 0.3)), 24, 11)
k(1905, TCz0 + uu * 3.8 + Vector((0, 0, -0.6)), TCz0 + Vector((0, 0, -0.9)), 22, 11)
k(2060, TCz0 + uu * 4.0 + V * 0.4 + Vector((0, 0, -0.9)), TCz0 + Vector((0, 0, -0.8)), 22, 11)
k(2172, TCz0 + uu * 3.7 + V * 0.2 + Vector((0, 0, -0.3)), TCz0 + Vector((0, 0, 0.2)), 22, 11)
# B7: ride the pulses up the trunk, then out to the crown in full blossom (f2173-2538)
k(2262, TCz0 + uu * 3.6 + Vector((0, 0, 1.1)), TCz0 + Vector((0, 0, 2.1)), 22, 11)
k(2380, TCz0 + uu * 5.2 + V * 0.6 + Vector((0, 0, 2.6)), TCz0 + Vector((0, 0, 3.0)), 22, 16)
a7 = CNANG + math.radians(40)
k(2538, TCz0 + Vector((math.cos(a7), math.sin(a7), 0)) * 6.2 + Vector((0, 0, 2.2)), TCz0 + Vector((0, 0, 2.5)), 22, 16)
# B8: 360 orbit at golden hour, Leo under the tree; then the push into the first graft (f2539-3090)
e = K[-1][1]; vv = Vector((e.x - TC.x, e.y - TC.y, 0)); ra = math.atan2(vv.y, vv.x); rr = vv.length
for f in range(2580, 2961, 30):
    u = (f - 2538) / 430; uu2 = u * u * (3 - 2 * u); a = ra + math.radians(320) * uu2
    sm = u * u * (3 - 2 * u)
    k(f, TCz0 + Vector((math.cos(a), math.sin(a), 0)) * (rr - 1.8 * sm) + Vector((0, 0, 2.2 - 0.6 * sm)), TCz0 + (LEO_POS - TCz0) * (0.35 * sm) + Vector((0, 0, 2.4 - 0.6 * sm)), 22 + 3 * sm, 16)   # director: closer on Leo for the payoff
k(3030, CUT + CNh * 3.6 + Vector((0, 0, 0.45)), G + UPN * 0.25, 28, 11)
k(3090, CUT + CNh * 2.7 + Vector((0, 0, 0.40)), G + UPN * 0.25, 30, 11)
K.sort(key=lambda x: x[0])
def cr(p0, p1, p2, p3, t):
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t)
def sample(f):
    for i in range(len(K) - 1):
        if K[i][0] <= f <= K[i + 1][0]:
            i0 = max(0, i - 1); i3 = min(len(K) - 1, i + 2); t = (f - K[i][0]) / (K[i + 1][0] - K[i][0])
            out = []
            for j in (1, 2):
                out.append(cr(K[i0][j], K[i][j], K[i + 1][j], K[i3][j], t))
            ts = t * t * (3 - 2 * t)
            lens = K[i][3] + (K[i + 1][3] - K[i][3]) * ts; fs = K[i][4] + (K[i + 1][4] - K[i][4]) * ts
            return out[0], out[1], lens, fs
    return K[-1][1], K[-1][2], K[-1][3], K[-1][4]
foc = bpy.data.objects.new("CamFocus", None); link(foc); cam.data.dof.focus_object = foc
prev_e = None
for f in range(1, 3091):
    eye, tgt, lens, fs = sample(f)
    cam.location = eye
    e_ = (tgt - eye).to_track_quat('-Z', 'Y').to_euler('XYZ', prev_e) if prev_e else (tgt - eye).to_track_quat('-Z', 'Y').to_euler()
    cam.rotation_euler = e_; prev_e = e_.copy()   # continuous eulers: no 360-degree wrap (motion blur would smear a full spin)
    cam.data.lens = lens; cam.data.dof.aperture_fstop = fs; foc.location = tgt
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.keyframe_insert("lens", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f); foc.keyframe_insert("location", frame=f)
# euler continuity
fc_eul = None
print("CAMERA keys", len(K))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
