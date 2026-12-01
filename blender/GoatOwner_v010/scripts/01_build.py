"""GoatOwner v010 stage A (from scratch): the farmyard, the porch, the sanctuary gate and pasture, the goat, two people.
blender -b --python 01_build.py -- <GoatOwner_v009.blend> <out.blend>
Real assets: the CC-BY goat, house, shed, truck, fence, crate, tyre pile, wood stick and the CC0 Poly Haven trees,
grass, rocks and HDRI come from the GoatOwner_v009 package (appended, then re-staged). Characters are new MPFB2 builds
with real CC0 MakeHuman garments (shirt + jeans, T-shirt + jeans), given thickness."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
exec(open(os.path.join(HERE, "layout.py")).read())
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = a[0], a[1]
random.seed(32)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, END
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_SET, C_CHR, C_FX = col("SET"), col("CHARACTERS"), col("FX")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)

# ================================================================== appended real assets from v009
NAMES = ["Goat_rig", "Goat_body", "house", "Shed", "truck", "fence", "tires_shed", "Tree_0", "Stick", "crate", "Rock_0", "Rock_6",
         "Rock_3", "Rock_11"]
GRASS = []
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    GRASS = [n for n in src.objects if n.startswith("grass_medium_01_") and "geonodes" not in n]
    dst.objects = NAMES + GRASS
    dst.worlds = list(src.worlds)
    dst.images = [n for n in src.images if "brown_mud" in n or "aerial_grass" in n]
A = {}
for o in dst.objects:
    if o is None: continue
    A[o.name] = o
    for cc in list(o.users_collection): cc.objects.unlink(o)
    C_SET.objects.link(o)
for lib in list(bpy.data.libraries): bpy.data.libraries.remove(lib)
sc.world = dst.worlds[0]
for o in list(bpy.data.objects):            # dependencies the append dragged in (old v009 rigs, empties): not used
    if o.name not in A and o.name not in GRASS:
        print("DROP", o.name); bpy.data.objects.remove(o, do_unlink=True)
print("APPENDED", sorted(A))

def clear_anim(o):
    o.animation_data_clear()
    if o.type == 'ARMATURE':
        for pb in o.pose.bones:
            pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    for c in list(o.constraints): o.constraints.remove(c)

def place(o, loc=None, rot_z=None, ground=True):
    """move an appended object (world bbox) so its bbox bottom-centre sits at loc"""
    bpy.context.view_layer.update()
    if rot_z is not None:
        o.rotation_euler = (0, 0, rot_z); bpy.context.view_layer.update()
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2; cy = (min(v.y for v in bb) + max(v.y for v in bb)) / 2
    mz = min(v.z for v in bb)
    if loc is not None:
        o.location += Vector((loc[0] - cx, loc[1] - cy, (loc[2] if len(loc) > 2 else 0.0) - (mz if ground else 0.0)))
    bpy.context.view_layer.update()

def bbox(o):
    bpy.context.view_layer.update()
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(v[i] for v in bb) for i in range(3)]), Vector([max(v[i] for v in bb) for i in range(3)])

# ---- the goat (one goat for the whole film): rest pose, scaled up 1.2x to an adult goat (shoulder about 0.6 m)
GR, GB = A["Goat_rig"], A["Goat_body"]
clear_anim(GR); clear_anim(GB)
GB.parent = GR
bpy.context.view_layer.update()
for o in (GR, GB):
    o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
GR.scale = (1.2, 1.2, 1.2)
bpy.ops.object.select_all(action='DESELECT')
GR.select_set(True); bpy.context.view_layer.objects.active = GR
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
GB.select_set(True); GR.select_set(False); bpy.context.view_layer.objects.active = GB
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
GB.select_set(False)
GB.matrix_parent_inverse = Matrix.Identity(4)
for m in GB.modifiers:
    if m.type == 'ARMATURE': m.object = GR
sd = GB.modifiers.get("subd") or GB.modifiers.new("subd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
for o in (GR, GB): to_col(o, C_CHR)
# goat look: a warm tan-and-white coat, saturated (bright animation look)
for m in GB.data.materials:
    tint(m, (1.15, 0.92, 0.70))
    soften_list = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    for p in soften_list:
        if not p.inputs["Roughness"].is_linked: p.inputs["Roughness"].default_value = 0.65
        p.inputs["Sheen Weight"].default_value = 0.4
# collar: a red leather band around the neck, a child of the neck bone (for the rescue rope)
from mathutils.bvhtree import BVHTree
_gbm = bmesh.new(); _gbm.from_mesh(GB.data); _gbvh = BVHTree.FromBMesh(_gbm)
def ring_fit(bone, frac=0.45, extra=0.008, n=48):
    """collar loop: rays from the neck bone axis outwards in its cross-section plane; the loop sits 8 mm outside the fur"""
    b = GR.data.bones[bone]; h, t = b.head_local, b.tail_local; c = h.lerp(t, frac); ax = (t - h).normalized()
    ex = Vector((1, 0, 0)); ey = ax.cross(ex).normalized()
    rs, ds = [], []
    for i in range(n):
        th = 2 * math.pi * i / n; d = ex * math.cos(th) + ey * math.sin(th)
        hit = _gbvh.ray_cast(c, d, 0.5)
        rs.append((hit[0] - c).length if hit[0] is not None else 0.0); ds.append(d)
    med = sorted(rs)[len(rs) // 2]
    rs = [r if 0.4 * med < r < 1.35 * med else None for r in rs]
    for k in range(n):                                   # fill rejected rays from their neighbours
        if rs[k] is None:
            a_ = next(rs[(k - j) % n] for j in range(1, n) if rs[(k - j) % n] is not None)
            b_ = next(rs[(k + j) % n] for j in range(1, n) if rs[(k + j) % n] is not None)
            rs[k] = (a_ + b_) / 2
    rs = [(rs[(k - 1) % n] + 2 * rs[k] + rs[(k + 1) % n]) / 4 for k in range(n)]
    return c, [c + d * (r + extra) for r, d in zip(rs, ds)]
cc_, cpts_ = ring_fit("neck1", 0.55)
cu_ = bpy.data.curves.new("Goat_collar", 'CURVE'); cu_.dimensions = '3D'; cu_.bevel_depth = 0.011; cu_.bevel_resolution = 2
sp_ = cu_.splines.new('POLY'); sp_.points.add(len(cpts_) - 1); sp_.use_cyclic_u = True
for pt, q_ in zip(sp_.points, cpts_): pt.co = (q_.x, q_.y, q_.z, 1)
COL = bpy.data.objects.new("Goat_collar", cu_); sc.collection.objects.link(COL)
cu_.materials.append(mat("M_Collar", (0.75, 0.05, 0.03), rough=0.45))
bpy.ops.object.select_all(action='DESELECT'); COL.select_set(True); bpy.context.view_layer.objects.active = COL
bpy.ops.object.convert(target='MESH')
COL = bpy.context.active_object; COL.name = "Goat_collar"
bm_ = COL.data
bm_.transform(Matrix.Translation(-cc_)); COL.location = cc_
COL.parent = GR; COL.parent_type = 'BONE'; COL.parent_bone = "neck1"
bpy.context.view_layer.update()
COL.matrix_world = Matrix.Translation(cc_)
bpy.context.view_layer.update()
to_col(COL, C_CHR)
ra_ = [max((p - cc_).length for p in cpts_), min((p - cc_).length for p in cpts_)]
print("COLLAR radii", [round(x,3) for x in ra_], "at", tuple(round(x, 3) for x in cc_))

# ================================================================== ground: one plane, dirt yard blended into green grass
bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, 0))
G = bpy.context.active_object; G.name = "Ground"
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=40); bpy.ops.object.mode_set(mode='OBJECT')
def ground_mat():
    m = bpy.data.materials.new("M_Ground"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.9
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 0.35, 0.35)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(name, nonc=False):
        im = bpy.data.images.get(name)
        t = N.new("ShaderNodeTexImage"); t.image = im
        if nonc and im: im.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    dirt = img([i.name for i in bpy.data.images if "brown_mud" in i.name and "diff" in i.name][0] if any("brown_mud" in i.name for i in bpy.data.images) else "")
    # yard dirt: saturated warm terracotta; pasture: rich green
    hs1 = N.new("ShaderNodeHueSaturation"); hs1.inputs["Saturation"].default_value = 1.5; hs1.inputs["Value"].default_value = 1.15
    L.new(dirt.outputs["Color"], hs1.inputs["Color"])
    mul = N.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs["Factor"].default_value = 1.0
    mul.inputs["B"].default_value = (1.25, 0.78, 0.50, 1); L.new(hs1.outputs["Color"], mul.inputs["A"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    grass_c = N.new("ShaderNodeMix"); grass_c.data_type = 'RGBA'; grass_c.inputs["Factor"].default_value = 0.5
    grass_c.inputs["A"].default_value = (0.06, 0.30, 0.03, 1); grass_c.inputs["B"].default_value = (0.20, 0.48, 0.05, 1)
    L.new(nz.outputs["Fac"], grass_c.inputs["Factor"])
    gim = [i.name for i in bpy.data.images if "aerial_grass" in i.name and "diff" in i.name]
    if gim:
        gt = img(gim[0]); gm = N.new("ShaderNodeMix"); gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'; gm.inputs["Factor"].default_value = 0.85
        L.new(grass_c.outputs["Result"], gm.inputs["A"]); L.new(gt.outputs["Color"], gm.inputs["B"])
        gb = N.new("ShaderNodeMath"); gb.operation = 'MULTIPLY'
        gs = N.new("ShaderNodeHueSaturation"); gs.inputs["Saturation"].default_value = 1.3; gs.inputs["Value"].default_value = 2.2
        L.new(gm.outputs["Result"], gs.inputs["Color"]); grass_out = gs.outputs["Color"]
    else:
        grass_out = grass_c.outputs["Result"]
    # mask: 1 inside the yard rectangle (x -9..8, y FENCE_Y..12), with a noisy edge; pasture side (y < FENCE_Y) is grass
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs["Vector"])
    def mth(op, a_, b_=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    edge = mth('MULTIPLY', nz.outputs["Fac"], 1.2)
    my = mth('SUBTRACT', sep.outputs["Y"], FENCE_Y + 0.4)                 # >0 inside
    mx1 = mth('SUBTRACT', sep.outputs["X"], -10.0); mx2 = mth('SUBTRACT', 9.5, sep.outputs["X"])
    my2 = mth('SUBTRACT', 13.0, sep.outputs["Y"])
    mm = mth('MINIMUM', mth('MINIMUM', my, my2), mth('MINIMUM', mx1, mx2))
    mm = mth('ADD', mm, mth('SUBTRACT', edge, 0.6))
    mask = mth('SMOOTHSTEP' if False else 'GREATER_THAN', mm, 0.0)
    mask = N.new("ShaderNodeMapRange"); mask.inputs["From Min"].default_value = -0.4; mask.inputs["From Max"].default_value = 0.4
    L.new(mm, mask.inputs["Value"])
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    L.new(mask.outputs["Result"], mix.inputs["Factor"]); L.new(grass_out, mix.inputs["A"]); L.new(mul.outputs["Result"], mix.inputs["B"])
    L.new(mix.outputs["Result"], p.inputs["Base Color"])
    nm = [i.name for i in bpy.data.images if "brown_mud" in i.name and "nor" in i.name]
    if nm:
        t = img(nm[0], True); nmap = N.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.6
        L.new(t.outputs["Color"], nmap.inputs["Color"]); L.new(nmap.outputs["Normal"], p.inputs["Normal"])
    return m
G.data.materials.append(ground_mat())
to_col(G, C_SET)

# ================================================================== the house, porch and steps
H_ = A["house"]
mn, mx = bbox(H_)
place(H_, (HOUSE_X0 + (mx.x - mn.x) / 2, 6.2, 0.0))
for m in H_.data.materials: tint(m, (1.05, 1.1, 1.3))
def wood(name, c1, c2, scale=6.0, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = rough
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 4.0; wv.bands_direction = 'X'
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    L.new(wv.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], p.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; L.new(wv.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
M_DECK = wood("M_Deck", (0.36, 0.17, 0.07), (0.55, 0.30, 0.13))
M_POST = mat("M_PorchWhite", (0.92, 0.90, 0.84), rough=0.5)
M_STEP = wood("M_Step", (0.40, 0.19, 0.08), (0.60, 0.33, 0.15))
D = DECK
n_pl = int((D["y1"] - D["y0"]) / 0.15)
for i in range(n_pl):
    y = D["y0"] + (i + 0.5) * (D["y1"] - D["y0"]) / n_pl
    o = box("Deck_%02d" % i, (D["x1"] - D["x0"], 0.142, 0.05), ((D["x0"] + D["x1"]) / 2, y, D["top"] - 0.025), M_DECK, bevel=0.006)
    to_col(o, C_SET)
o = box("DeckBody", (D["x1"] - D["x0"] - 0.04, D["y1"] - D["y0"] - 0.04, D["top"] - 0.05), ((D["x0"] + D["x1"]) / 2, (D["y0"] + D["y1"]) / 2, (D["top"] - 0.05) / 2),
        mat("M_Lattice", (0.85, 0.83, 0.76), rough=0.6), bevel=0.0)
to_col(o, C_SET)
o = box("DeckFascia_S", (D["x1"] - D["x0"], 0.03, 0.14), ((D["x0"] + D["x1"]) / 2, D["y0"] - 0.005, D["top"] - 0.08), M_POST, bevel=0.005); to_col(o, C_SET)
o = box("DeckFascia_W", (0.03, D["y1"] - D["y0"], 0.14), (D["x0"] - 0.005, (D["y0"] + D["y1"]) / 2, D["top"] - 0.08), M_POST, bevel=0.005); to_col(o, C_SET)
for i, t in enumerate(TREADS):
    o = box("Tread_%d" % i, (t["x1"] - t["x0"] + 0.03, t["y1"] - t["y0"], 0.05), ((t["x0"] + t["x1"]) / 2 - 0.015, (t["y0"] + t["y1"]) / 2, t["top"] - 0.025), M_STEP, bevel=0.006)
    to_col(o, C_SET)
    o = box("Riser_%d" % i, (0.02, t["y1"] - t["y0"] - 0.04, t["top"] - 0.05), (t["x0"] + 0.01, (t["y0"] + t["y1"]) / 2, (t["top"] - 0.05) / 2), M_POST, bevel=0.0)
    to_col(o, C_SET)
for i, t in enumerate(TREADS):     # solid stringers under the treads
    o = box("StepBody_%d" % i, (t["x1"] - t["x0"], t["y1"] - t["y0"] - 0.06, t["top"] - 0.05), ((t["x0"] + t["x1"]) / 2 + 0.01, (t["y0"] + t["y1"]) / 2, (t["top"] - 0.05) / 2), M_POST, bevel=0.0)
    to_col(o, C_SET)
# porch posts only at the back corners (against the house) and the north-west corner: the south edge and the
# front stay open (the fall, the camera)
for i, (x, y) in enumerate(((D["x1"] - 0.12, D["y0"] + 0.12), (D["x0"] + 0.10, D["y1"] - 0.10), (D["x1"] - 0.12, D["y1"] - 0.12))):
    o = box("PorchPost_%d" % i, (0.13, 0.13, 2.4), (x, y, D["top"] + 1.2), M_POST, bevel=0.01); to_col(o, C_SET)
o = box("PorchRoof", (D["x1"] - D["x0"] + 0.5, D["y1"] - D["y0"] + 0.4, 0.10), ((D["x0"] + D["x1"]) / 2 - 0.1, (D["y0"] + D["y1"]) / 2 + 0.1, D["top"] + 2.45),
        mat("M_Roof", (0.55, 0.08, 0.06), rough=0.55), bevel=0.01)
to_col(o, C_SET)
# a rocking chair-free porch: a red bucket and a hay bale for colour (props rest ON the deck)
o = cyl("Bucket", 0.14, 0.30, (D["x1"] - 0.45, D["y1"] - 0.6, D["top"] + 0.15), mat("M_Bucket", (0.85, 0.08, 0.04), rough=0.35, metal=0.3)); to_col(o, C_SET)

# ================================================================== yard props: shed, truck, crate, tyres, rocks, trees
place(A["Shed"], (-4.6, 6.2, 0.0))
for m in A["Shed"].data.materials: tint(m, (2.6, 1.0, 0.75) if "Wood" in m.name else (1.8, 1.6, 1.5))
place(A["truck"], (-1.2, 11.6, 0.0), rot_z=math.radians(-12))
place(A["crate"], (-2.6, 4.0, 0.0))
c2 = A["crate"].copy(); c2.data = A["crate"].data; C_SET.objects.link(c2); c2.name = "crate.2"; place(c2, (-2.0, 9.0, 0.0), rot_z=0.5)
place(A["tires_shed"], (-12.5, 9.5, 0.0), rot_z=math.radians(90))
for n, loc in (("Rock_3", (9.0, -9.5)), ("Rock_11", (-5.5, -10.5)), ("Rock_6", (12.0, -13.0))):
    place(A[n], (loc[0], loc[1], -0.05))
bpy.data.objects.remove(A["Rock_0"], do_unlink=True)
TR = A["Tree_0"]
mn, mx = bbox(TR)
tree_spots = [(-11.0, 15.0, 0.9), (-14.5, 3.0, 1.0), (13.5, 16.0, 1.1), (-9.0, -14.0, 1.0), (7.0, -16.0, 0.95), (-1.0, -21.0, 1.2),
              (15.0, -9.0, 1.0), (-16.0, -6.0, 1.1), (3.0, 22.0, 1.0), (-6.0, 24.0, 1.15), (18.0, 4.0, 1.0)]
for i, (x, y, s) in enumerate(tree_spots):
    t = TR if i == 0 else TR.copy()
    if i: t.data = TR.data; C_SET.objects.link(t); t.name = "Tree_%02d" % i
    t.scale = (s, s, s); t.rotation_euler = (0, 0, random.uniform(0, 6.28))
    place(t, (x, y, 0.0))
for m in TR.data.materials: tint(m, (0.85, 1.15, 0.6) if "leaves" in m.name else (1.0, 1.0, 1.0))

# ---- fences: the woodfence section, tiled along the front (with the gateway) and the west side
F = A["fence"]
fmn, fmx = bbox(F); FL = fmx.x - fmn.x
for m in F.data.materials: tint(m, (1.25, 0.9, 0.7))
def fence_run(x0, y0, x1, y1, tag, skip=None):
    L_ = math.hypot(x1 - x0, y1 - y0); n = max(1, int(round(L_ / FL))); ang = math.atan2(y1 - y0, x1 - x0)
    for i in range(n):
        u = (i + 0.5) / n; cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        if skip and skip(cx, cy): continue
        f = F.copy(); f.data = F.data; C_SET.objects.link(f); f.name = "Fence_%s_%02d" % (tag, i)
        f.scale = (L_ / n / FL, 1.0, 1.25); f.rotation_euler = (0, 0, ang)
        place(f, (cx, cy, 0.0))
fence_run(-10.2, FENCE_Y, GATE_X[0] - 0.05, FENCE_Y, "S1")
fence_run(GATE_X[1] + 0.05, FENCE_Y, 9.6, FENCE_Y, "S2")
fence_run(-10.2, FENCE_Y, -10.2, 12.0, "W")
F.hide_render = True; F.hide_viewport = True
# ---- the sanctuary gateway: two tall posts, a crossbeam and a hanging board with the DA KRAS FILMS logo (faces the yard)
M_GP = wood("M_GatePost", (0.30, 0.14, 0.06), (0.46, 0.24, 0.10), scale=3.0)
for i, x in enumerate(GATE_X):
    o = box("GatePost_%d" % i, (0.16, 0.16, 2.7), (x, FENCE_Y, 1.35), M_GP, bevel=0.01); to_col(o, C_SET)
o = box("GateBeam", (GATE_X[1] - GATE_X[0] + 0.6, 0.16, 0.16), ((GATE_X[0] + GATE_X[1]) / 2, FENCE_Y, 2.62), M_GP, bevel=0.01); to_col(o, C_SET)
# the open gate leaf, swung into the pasture against the fence (no lens blocker in the gateway)
for j, z in enumerate((0.25, 0.62, 0.98)):
    o = box("GateLeaf_rail%d" % j, (0.05, 1.9, 0.11), (GATE_X[0] - 0.08, FENCE_Y - 1.0, z), M_GP, bevel=0.005); to_col(o, C_SET)
for j, y in enumerate((0.0, 1.9)):
    o = box("GateLeaf_stile%d" % j, (0.07, 0.07, 1.1), (GATE_X[0] - 0.08, FENCE_Y - 0.05 - y, 0.58), M_GP, bevel=0.005); to_col(o, C_SET)
# the sign board: logo printed on a cream painted board, hung under the beam on two short chains (rods)
SIGN_W, SIGN_H = 1.70, 0.62
bpy.ops.mesh.primitive_plane_add(size=1, location=((GATE_X[0] + GATE_X[1]) / 2, FENCE_Y - 0.045, 2.12))
S_ = bpy.context.active_object; S_.name = "Sign_face"; S_.scale = (SIGN_W, SIGN_H, 1); S_.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.transform_apply(scale=True, rotation=True)
def sign_mat():
    m = bpy.data.materials.new("M_SignLogo"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.55
    im = bpy.data.images.load("/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"); im.name = "DaKrasFilms_logo_dark"
    t = N.new("ShaderNodeTexImage"); t.image = im; t.extension = 'CLIP'
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    aspect = im.size[0] / max(1, im.size[1]); bw = SIGN_W * 0.86; bh = bw / aspect
    if bh > SIGN_H * 0.8: bh = SIGN_H * 0.8; bw = bh * aspect
    mp.inputs["Scale"].default_value = (SIGN_W / bw, SIGN_H / bh, 1); mp.inputs["Location"].default_value = (-(SIGN_W / bw - 1) / 2, -(SIGN_H / bh - 1) / 2, 0)
    L.new(tc.outputs["UV"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], t.inputs["Vector"])
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.inputs["A"].default_value = (0.93, 0.82, 0.55, 1)
    L.new(t.outputs["Alpha"], mix.inputs["Factor"]); L.new(t.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], p.inputs["Base Color"])
    return m
S_.data.materials.append(sign_mat()); to_col(S_, C_SET)
o = box("Sign_board", (SIGN_W + 0.06, 0.06, SIGN_H + 0.06), ((GATE_X[0] + GATE_X[1]) / 2, FENCE_Y + 0.01, 2.12), wood("M_SignWood", (0.25, 0.12, 0.05), (0.38, 0.19, 0.08)), bevel=0.01)
to_col(o, C_SET)
for i, dx in enumerate((-0.6, 0.6)):
    o = cyl("Sign_rod_%d" % i, 0.008, 0.16, ((GATE_X[0] + GATE_X[1]) / 2 + dx, FENCE_Y + 0.01, 2.50), mat("M_Iron", (0.08, 0.08, 0.09), rough=0.4, metal=0.8))
    to_col(o, C_SET)

# ---- grass blades: Poly Haven grass instanced on two patches (the pasture where the film ends, the fence line)
GC = bpy.data.collections.new("GrassInst")
for n in GRASS:
    o = bpy.data.objects.get(n)
    if o:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        GC.objects.link(o)
        for m in o.data.materials: tint(m, (0.75, 1.15, 0.45))
def grass_patch(name, x0, x1, y0, y1, count, size=(0.7, 1.1)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0.0))
    p = bpy.context.active_object; p.name = name; p.scale = (x1 - x0, y1 - y0, 1)
    bpy.ops.object.transform_apply(scale=True)
    ps = p.modifiers.new("grass", 'PARTICLE_SYSTEM').particle_system; st = ps.settings
    st.type = 'HAIR'; st.use_advanced_hair = True; st.count = count; st.hair_length = 1.0
    st.render_type = 'COLLECTION'; st.instance_collection = GC; st.use_collection_pick_random = True
    st.particle_size = size[0]; st.size_random = 0.4; st.use_rotations = True; st.rotation_mode = 'OB_Z'; st.phase_factor_random = 2.0
    st.use_rotation_instance = True
    ps.seed = random.randint(0, 999)
    p.show_instancer_for_render = False
    to_col(p, C_SET)
    return p
grass_patch("GrassPatch_Pasture", -3.0, 8.0, -13.0, FENCE_Y - 0.4, 2600)
grass_patch("GrassPatch_FenceW", -10.8, -9.6, -3.6, 11.0, 300)
GC_par = bpy.data.collections.new("_hidden"); sc.collection.children.link(GC_par); GC_par.children.link(GC)
GC_par.hide_render = True; GC_par.hide_viewport = True
bpy.context.view_layer.layer_collection.children["_hidden"].exclude = True

# ================================================================== the stick (one stick, the Wood Stick 04 scan)
ST = A["Stick"]; clear_anim(ST)
bpy.context.view_layer.update()
ST.parent = None; ST.location = (0, 0, 0); ST.rotation_euler = (0, 0, 0); ST.scale = (1, 1, 1)
# normalise: long axis -> +Z, grip end at the origin, length 0.95 m
me = ST.data; vs = [v.co.copy() for v in me.vertices]
c = sum(vs, Vector()) / len(vs)
import numpy as np
P_ = np.array([list(v - c) for v in vs]); u, s_, vt = np.linalg.svd(P_, full_matrices=False); ax = Vector(vt[0])
me.transform(Matrix.Translation(-c)); me.transform(ax.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4())
zs = [v.co.z for v in me.vertices]; Ls = max(zs) - min(zs)
me.transform(Matrix.Scale(0.95 / Ls, 4)); zs = [v.co.z for v in me.vertices]
me.transform(Matrix.Translation(Vector((0, 0, -min(zs) - 0.06))))       # 6 cm of handle below the grip point (the fist)
for m in ST.data.materials: tint(m, (1.2, 0.95, 0.7))
to_col(ST, C_CHR)

# ================================================================== the two people (one model each, all film)
OW, OWB = human("Owner", 1.0, 0.68, {"asian": 0.05, "caucasian": 0.85, "african": 0.10}, "short02/short02.mhclo",
                "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo",
                height=0.55, weight=0.72, muscle=0.6, clothes=["male_casualsuit03/male_casualsuit03.mhclo", "shoes02/shoes02.mhclo"])
RS, RSB = human("Rescuer", 0.0, 0.42, {"asian": 0.05, "caucasian": 0.25, "african": 0.70}, "ponytail01/ponytail01.mhclo",
                "young_african_female/young_african_female.mhmat", "eyebrow010/eyebrow010.mhclo",
                height=0.48, weight=0.55, muscle=0.5, clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes01/shoes01.mhclo"])
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
for R_obj in (OW, RS):
    eye_fix(R_obj)
    for c_ in R_obj.children:
        if c_.type == 'MESH' and "high-poly" in c_.name:
            for m in c_.data.materials:
                for n in m.node_tree.nodes:
                    if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                        n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
        if c_.type == 'MESH' and "teeth" in c_.name:
            for m in c_.data.materials: tint(m, (1.4, 1.35, 1.3))
for c_ in OW.children:
    if c_.type == 'MESH' and any(k in c_.name.lower() for k in ("short02", "eyebrow")):
        for m in c_.data.materials: tint(m, (0.55, 0.45, 0.38))
for m in OWB.data.materials: tint(m, (1.05, 0.80, 0.66))
for c_ in RS.children:
    if c_.type == 'MESH' and any(k in c_.name.lower() for k in ("ponytail01", "eyebrow")):
        for m in c_.data.materials: tint(m, (0.25, 0.14, 0.09))
for m in RSB.data.materials: tint(m, (1.0, 0.82, 0.70))
def retex(rig, key, path, name):
    cl = [c_ for c_ in rig.children if c_.type == 'MESH' and key in c_.name][0]
    im = bpy.data.images.load(path); im.name = name
    for m in cl.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = im
            if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.5
    return cl
OWC = retex(OW, "casualsuit03", os.path.join(PKG, "assets/owner_shirt_diffuse.png"), "owner_shirt_diffuse"); OWC.name = "Owner.clothes"
RSC = retex(RS, "casualsuit01", os.path.join(PKG, "assets/rescuer_tee_diffuse.png"), "rescuer_tee_diffuse"); RSC.name = "Rescuer.clothes"
# solid garments (no open paper edges); the body under the clothes is already removed by MPFB's delete groups
for R_obj in (OW, RS):
    for c_ in R_obj.children:
        if c_.type == 'MESH' and ("clothes" in c_.name or "shoes" in c_.name):
            so = c_.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c_.modifiers.find("solid")
            while i > c_.modifiers.find("Armature") + 1:
                c_.modifiers.move(i, i - 1); i -= 1
    for c_ in R_obj.children: to_col(c_, C_CHR)
    to_col(R_obj, C_CHR)
# a carrot for the rescuer (the goat eats from her hand at the end): a tapered orange root with green tops
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.016, radius2=0.002, depth=0.17, location=(0, 0, 0))
CA = bpy.context.active_object; CA.name = "Carrot"
CA.data.transform(Matrix.Rotation(math.radians(180), 4, 'X') @ Matrix.Translation(Vector((0, 0, -0.085))))  # base at z=0, tip -z
bm = bmesh.new(); bm.from_mesh(CA.data)
for v in bm.verts: v.co.x *= 1.0 + 0.05 * math.sin(v.co.z * 140); v.co.y *= 1.0 + 0.05 * math.cos(v.co.z * 120)
bm.to_mesh(CA.data); bm.free()
CA.data.materials.append(mat("M_Carrot", (1.0, 0.30, 0.01), rough=0.45))
sd = CA.modifiers.new("subd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
bpy.ops.object.shade_smooth()
for k in range(3):
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.004, radius2=0.0005, depth=0.07, location=(0, 0, 0.035))
    t = bpy.context.active_object; t.rotation_euler = (math.radians(12 * (k - 1)), math.radians(10 * (k - 1)), 0)
    t.data.materials.append(mat("M_CarrotTop", (0.10, 0.55, 0.05), rough=0.6))
    bpy.ops.object.transform_apply(rotation=True)
    t.select_set(True); CA.select_set(True); bpy.context.view_layer.objects.active = CA; bpy.ops.object.join()
to_col(CA, C_CHR)

# ================================================================== rope (the rescue lead): a bevelled bezier, 3 points keyed in 02
cu = bpy.data.curves.new("Rope", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.007; cu.bevel_resolution = 3; cu.resolution_u = 16
sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
for bp_ in sp.bezier_points: bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
RO = bpy.data.objects.new("Rope", cu); C_CHR.objects.link(RO)
cu.materials.append(mat("M_Rope", (0.75, 0.55, 0.25), rough=0.8))

# ================================================================== dust: soft billboard puffs (no volumes); alpha from object colour
def dust_mat():
    m = bpy.data.materials.new("M_Dust"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); ob = N.new("ShaderNodeObjectInfo"); tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
    mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0, 0, 0)
    L.new(tc.outputs["Object"], gr.inputs["Vector"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    inv = N.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(lw.outputs["Facing"], inv.inputs[1])
    pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5; L.new(inv.outputs[0], pw.inputs[0])
    m1 = N.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; L.new(pw.outputs[0], m1.inputs[0]); L.new(nz.outputs["Fac"], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; L.new(m1.outputs[0], m2.inputs[0]); L.new(ob.outputs["Alpha"], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 2.2; L.new(m2.outputs[0], m3.inputs[0])
    m3.use_clamp = True
    df = N.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.78, 0.52, 0.32, 1)
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(m3.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs["BSDF"], mx.inputs[1]); L.new(df.outputs["BSDF"], mx.inputs[2])
    L.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m
M_DUST = dust_mat()
for i in range(16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=16, ring_count=8, location=(0, 0, -20))
    d = bpy.context.active_object; d.name = "Dust_%02d" % i; d.data.materials.append(M_DUST); d.color = (1, 1, 1, 0)
    d.visible_shadow = False
    to_col(d, C_FX)

# ================================================================== lights, world, look, render settings (fast, zero-error)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20))
SUN = bpy.context.active_object; SUN.name = "Key_Sun"; SUN.data.energy = 4.2; SUN.data.angle = math.radians(2.5)
SUN.data.color = (1.0, 0.88, 0.72); SUN.rotation_euler = (math.radians(48), 0, math.radians(-38))
to_col(SUN, C_SET)
W_ = sc.world
if W_.use_nodes:
    for n in W_.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs["Strength"].default_value = 1.0
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.device = 'CPU'; cy.samples = 24; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8; cy.use_adaptive_sampling = True
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.cycles.texture_limit_render = '2048'
sc.render.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = "//render/GoatOwner_v010_####.png"
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_OK", OUT)
