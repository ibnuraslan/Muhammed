"""WaterTubes v007 stage A (rebuild from scratch): the set, the ONE tube ring, the flood, the spray, two people, the cutaway.
blender -b --factory-startup? NO (needs MPFB):  blender -b --python 01_build.py -- <v006.blend> <polyhaven_dir> <out.blend>

MAIN (origin): his house (CC-BY "Suburban House", re-used from v006) faces -Y toward the street (y -19.8..-12.3).
The tube ring is one closed water barrier made of coupled segments, laid flat around the house from frame 1; it fills
from the valve on the front run (x = 6.3). The flood comes down the street from +X (east) and wraps around the ring.
CUT (x = +300): a clean cross-section of the same tube on the same lawn, for the "thousands of gallons / too heavy" beat.
Everything that moves is keyed (empties TubeCtl, FloodCtl, FloodCtl2, ClockCtl); nothing reads the scene clock."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
exec(open(os.path.join(HERE, "lib_wt.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
V6, PH, OUT = a[0], a[1], a[2]
PKG = os.path.dirname(HERE)
BRAND = os.path.join(PKG, "..", "assets", "brand")
random.seed(33)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, END
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
X0 = Vector((300.0, 0.0, 0.0))       # the cutaway set origin

def col(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent or sc.collection
    if c.name not in par.children: par.children.link(c)
    return c
C_MAIN = col("MAIN"); C_CUT = col("CUT")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)

# ================================================================== 1. the neighbourhood (assets re-used from v006)
with bpy.data.libraries.load(V6, link=False) as (src, dst):
    dst.collections = [n for n in src.collections if n in ("Set", "Houses", "Vegetation", "GrassClumps")]
    dst.objects = [n for n in src.objects if n in ("FloatCar", "Bin_0", "Bin_1", "Bin_2", "Bin_3", "Bin_4",
                                                   "Fence_0", "Fence_1", "Fence_2", "WetSofa")]
for c in dst.collections:
    C_MAIN.children.link(c)
C_PROPS = col("Props", C_MAIN)
for o in dst.objects:
    C_PROPS.objects.link(o)
for n in ("Hose", "Nozzle", "Sun"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
for lc in bpy.context.view_layer.layer_collection.children["MAIN"].children:
    if lc.name == "GrassClumps": lc.exclude = True          # instance sources of the lawn grass only
# their old animation goes (the trees keep their wind sway)
for o in list(bpy.data.objects):
    if o.animation_data and not o.name.startswith("Tree_"):
        o.animation_data_clear()
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data: m.node_tree.animation_data_clear()
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith("Lamp_"):
        pass
O = bpy.data.objects

# ================================================================== 2. mud after the flood (outside the ring only, by world position)
def mud_group():
    ng = bpy.data.node_groups.new("MudMask", 'ShaderNodeTree')
    ng.interface.new_socket("Fac", in_out='OUTPUT', socket_type='NodeSocketFloat')
    ng.interface.new_socket("Line", in_out='INPUT', socket_type='NodeSocketFloat').default_value = 0.55
    n = ng.nodes; l = ng.links
    gi = n.new("NodeGroupInput"); go = n.new("NodeGroupOutput")
    geo = n.new("ShaderNodeNewGeometry"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Position"], sp.inputs[0])
    def m(op, a_, b_=None, c_=None):
        x = n.new("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a_, b_, c_)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): l.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    qx = m('SUBTRACT', m('ABSOLUTE', m('SUBTRACT', sp.outputs[0], RC.x)), RH.x - RR)
    qy = m('SUBTRACT', m('ABSOLUTE', m('SUBTRACT', sp.outputs[1], RC.y)), RH.y - RR)
    ln = m('SQRT', m('ADD', m('POWER', m('MAXIMUM', qx, 0.0), 2.0), m('POWER', m('MAXIMUM', qy, 0.0), 2.0)))
    sdf = m('SUBTRACT', m('ADD', ln, m('MINIMUM', m('MAXIMUM', qx, qy), 0.0)), RR + TUBE_HW + 0.05)
    outside = m('GREATER_THAN', sdf, 0.0)
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; l.new(geo.outputs["Position"], nz.inputs["Vector"])
    line = m('ADD', gi.outputs["Line"], m('MULTIPLY', m('SUBTRACT', nz.outputs["Fac"], 0.5), 0.12))
    below = m('LESS_THAN', sp.outputs[2], line)
    amt = n.new("ShaderNodeValue"); amt.name = "MudAmt"; amt.outputs[0].default_value = 0.0
    nz2 = n.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 0.6; l.new(geo.outputs["Position"], nz2.inputs["Vector"])
    patchy = m('MULTIPLY_ADD', nz2.outputs["Fac"], 0.6, 0.55)
    fac = m('MINIMUM', m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', outside, below), amt.outputs[0]), patchy), 1.0)
    l.new(fac, go.inputs["Fac"])
    return ng
MUD = mud_group()
mud_img = bpy.data.images.load(f"{PH}/brown_mud_leaves_01/textures/brown_mud_leaves_01_diff_1k.jpg")
def add_mud(m, line=0.55, wall=False):
    if not m or not m.use_nodes or m.get("mud"): return
    nt = m.node_tree; n = nt.nodes; l = nt.links
    g = n.new("ShaderNodeGroup"); g.node_tree = MUD; g.inputs["Line"].default_value = line
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.4, 0.4, 0.4)
    tx = n.new("ShaderNodeTexImage"); tx.image = mud_img
    l.new(n.new("ShaderNodeNewGeometry").outputs["Position"], mp.inputs[0])
    l.new(mp.outputs[0], tx.inputs[0])
    tint_ = n.new("ShaderNodeMix"); tint_.data_type = 'RGBA'; tint_.blend_type = 'MULTIPLY'; tint_.inputs['Factor'].default_value = 1.0
    l.new(tx.outputs["Color"], tint_.inputs['A']); tint_.inputs['B'].default_value = (0.62, 0.42, 0.26, 1)
    for p in [x for x in n if x.type == 'BSDF_PRINCIPLED']:
        bc = p.inputs["Base Color"]
        mx = n.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        l.new(g.outputs["Fac"], mx.inputs['Factor'])
        if bc.is_linked:
            l.new(bc.links[0].from_socket, mx.inputs['A'])
        else:
            mx.inputs['A'].default_value = bc.default_value[:]
        l.new(tint_.outputs['Result'], mx.inputs['B']); l.new(mx.outputs['Result'], bc)
    for x in [x for x in n if x.type == 'MIX_SHADER' and m.name == "GroundMix"]:
        # GroundMix (v006): grass/mud shader groups; its own mud factor is replaced by this mask
        l.new(g.outputs["Fac"], x.inputs["Fac"])
    m["mud"] = 1
mud_mats = set()
for cn in ("Set", "Houses", "Props"):
    for o in bpy.data.collections[cn].all_objects:
        if o.type != 'MESH' or o.name.startswith(("Tree", "Shrub", "HeroShrub", "LawnPatch", "Lamp")): continue
        for m in o.data.materials: mud_mats.add(m)
for m in mud_mats:
    add_mud(m)

# foundations: the re-used house models have no base under their walls (they read as hovering)
M_FOUND = mat("M_Foundation", (0.34, 0.30, 0.27), rough=0.85)
for o in [o for o in bpy.data.collections["Houses"].objects if o.type == 'MESH' and o.name != "HeroHouse"]:
    W_ = [o.matrix_world @ v.co for v in o.data.vertices]
    up = [p for p in W_ if p.z > 0.35]
    if not up: continue
    top = min(p.z for p in up)
    wall = [p for p in up if p.z < top + 2.0]
    x0, x1 = min(p.x for p in wall), max(p.x for p in wall); y0, y1 = min(p.y for p in wall), max(p.y for p in wall)
    pl = box("Plinth_" + o.name, (x1 - x0 - 0.10, y1 - y0 - 0.10, top + 0.25), ((x0 + x1) / 2, (y0 + y1) / 2, (top + 0.25) / 2 - 0.2), M_FOUND, bevel=0.02)
    to_col(pl, bpy.data.collections["Houses"])
add_mud(M_FOUND)
# the fence between his lot and the east neighbour (it falls in the flood)
for i, n_ in enumerate(()):
    f = O[n_]; f.location = (13.2, -9.4 + i * 3.1, 0.0); f.rotation_euler = (0, 0, 0)
O["WetSofa"].location = (22.3, -7.9, 0.0); O["WetSofa"].rotation_euler = (0, 0, math.radians(-34))
for n_ in ("Fence_0", "Fence_1", "Fence_2"): bpy.data.objects.remove(O[n_], do_unlink=True)   # keep the lens clear on the swings
O["Shrub_22"].location = (12.2, -5.6, 0.0)
O["Lamp_4_-11.3"].location.x = 36.0                                       # out of the B4 line of sight                              # was on the tube line
O["Tree_1"].location = (12.8, 2.2, 0.0)                                 # was in the camera path by the neighbour
O["FloatCar"].location = (31.0, -17.6, -0.11); O["FloatCar"].rotation_euler = (0, 0, math.radians(90))

# ================================================================== 3. ground heights (for the tube and the people)
def bvh_of(objs):
    vs, fs_ = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); base = len(vs)
        vs += [o.matrix_world @ v.co for v in me.vertices]; fs_ += [[base + i for i in p.vertices] for p in me.polygons]
        e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs_)
bpy.context.view_layer.update()
GROUND_OBJS = [o for o in bpy.data.collections["Set"].all_objects if o.type == 'MESH' and
               (o.name.startswith(("Ground", "Street", "Kerb", "Sidewalk", "Drive")))] + [O["LawnPatch"]]
GB = bvh_of(GROUND_OBJS)
def gz(x, y):
    h = GB.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)), 20.0)
    return h[0].z if h[0] is not None else 0.0

# ================================================================== 4. the ONE tube ring (vinyl water barrier, coupled segments)
PTS, PERIM = ring_points(0.1)
M_SEG = 40
JOINTS = [i * PERIM / 6.0 + 2.2 for i in range(6)]      # six coupled segments, couplings (black straps) at these s
def jointness(s):
    return max(0.0, 1.0 - min(abs(((s - j + PERIM / 2) % PERIM) - PERIM / 2) for j in JOINTS) / 0.09)
LOGO_S0, LOGO_LEN, LOGO_H = 1.7, 1.20, 0.54          # the logo print on the street side, just west of the valve
img_logo = bpy.data.images.load(os.path.join(PKG, "assets/tex/logo_print.png"))
def build_tube(name, pts, perim, closed, ground_fn, collection):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    pf_l = bm.verts.layers.float_vector.new("p_flat"); pF_l = bm.verts.layers.float_vector.new("p_full")
    s_l = bm.verts.layers.float.new("s"); j_l = bm.verts.layers.float.new("joint")
    rows = []
    for (p, t, s) in pts:
        nrm = Vector((-t.y, t.x, 0.0))           # left-hand side of travel = outward for this clockwise ring
        zg = max(ground_fn(p.x + nrm.x * k, p.y + nrm.y * k) for k in (-0.5, 0.0, 0.5)) - 0.012
        jn = jointness(s) if closed else 0.0
        row = []
        for k in range(M_SEG):
            th = 2 * math.pi * k / M_SEG
            lf, zf = profile(th, 0.0); lF, zF = profile(th, 1.0)
            lF *= (1 - 0.06 * jn); zF *= (1 - 0.04 * jn)
            P0 = Vector((p.x, p.y, zg)) + nrm * lf + Vector((0, 0, zf))
            P1 = Vector((p.x, p.y, zg)) + nrm * lF + Vector((0, 0, zF))
            v = bm.verts.new(P0); v[pf_l] = P0; v[pF_l] = P1; v[s_l] = s; v[j_l] = jn
            row.append(v)
        rows.append(row)
    n = len(rows)
    for i in range(n if closed else n - 1):
        r0, r1 = rows[i], rows[(i + 1) % n]
        for k in range(M_SEG):
            bm.faces.new((r0[k], r0[(k + 1) % M_SEG], r1[(k + 1) % M_SEG], r1[k]))
    uv = bm.loops.layers.uv.new("UVMap"); lu = bm.loops.layers.uv.new("UVLogo")
    vmap = {}
    for i, row in enumerate(rows):
        for k, v in enumerate(row): vmap[v] = (i, k)
    for f in bm.faces:
        ks = [vmap[x.vert][1] for x in f.loops]; iss = [vmap[x.vert][0] for x in f.loops]
        seam_s = closed and (max(iss) - min(iss) > 1)          # the face that closes the ring (row n-1 -> row 0)
        for lp in f.loops:
            i, k = vmap[lp.vert]; s = rows[i][k][s_l]
            if seam_s and i == 0: s += perim
            th = 2 * math.pi * k / M_SEG
            if k == 0 and max(ks) == M_SEG - 1: th = 2 * math.pi
            lp[uv].uv = (s / 1.5, th / (2 * math.pi) * 2.4)
            u = (LOGO_S0 + LOGO_LEN - s) / LOGO_LEN if closed else -5.0       # reads left-to-right seen from the street (-Y)
            vv = 0.5 + (th - math.pi / 2) * 0.47 / LOGO_H                    # up the outer side from mid height
            lp[lu].uv = (u, vv)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); collection.objects.link(o)
    return o

def tube_material():
    m = bpy.data.materials.new("M_TubeVinyl"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.012, 0.10, 0.62, 1)
    p.inputs["Roughness"].default_value = 0.32; p.inputs["Coat Weight"].default_value = 0.35; p.inputs["Coat Roughness"].default_value = 0.15
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "joint"; at.attribute_type = 'GEOMETRY'
    strap = n.new("ShaderNodeMix"); strap.data_type = 'RGBA'; l.new(at.outputs["Fac"], strap.inputs['Factor'])
    strap.inputs['A'].default_value = (0.012, 0.10, 0.62, 1); strap.inputs['B'].default_value = (0.02, 0.02, 0.025, 1)
    # subtle vinyl seam lines along the tube (sides) so it never reads as a smooth primitive
    uvn = n.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(uvn.outputs["UV"], sep.inputs[0])
    wv = n.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs["Scale"].default_value = 0.8
    wv.wave_profile = 'SAW'
    l.new(uvn.outputs["UV"], wv.inputs["Vector"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.002
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0; nz.inputs["Detail"].default_value = 4
    l.new(nz.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], p.inputs["Normal"])
    lu = n.new("ShaderNodeUVMap"); lu.uv_map = "UVLogo"
    li = n.new("ShaderNodeTexImage"); li.image = img_logo; li.extension = 'CLIP'; li.interpolation = 'Cubic'
    l.new(lu.outputs["UV"], li.inputs["Vector"])
    lm = n.new("ShaderNodeMix"); lm.data_type = 'RGBA'; l.new(li.outputs["Alpha"], lm.inputs['Factor'])
    l.new(strap.outputs['Result'], lm.inputs['A']); lm.inputs['B'].default_value = (0.92, 0.92, 0.88, 1)
    l.new(lm.outputs['Result'], p.inputs["Base Color"])
    rr = n.new("ShaderNodeMix"); rr.data_type = 'FLOAT'; l.new(at.outputs["Fac"], rr.inputs['Factor'])
    rr.inputs[2].default_value = 0.30; rr.inputs[3].default_value = 0.7; l.new(rr.outputs[0], p.inputs["Roughness"])
    return m
M_TUBE = tube_material()
TUBE = build_tube("TubeRing", PTS, PERIM, True, gz, C_MAIN)
TUBE.data.materials.append(M_TUBE)

# ---------------------------------------------------------------- geometry-nodes helpers
def gn_tree(name):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    return ng, ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
class GB_:
    def __init__(self, ng): self.ng = ng; self.n = ng.nodes; self.l = ng.links
    def node(self, typ, ins=None, **kw):
        x = self.n.new(typ)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (ins or {}).items():
            s = x.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): self.l.new(v, s)
            else: s.default_value = v
        return x
    def m(self, op, a_, b_=None, c_=None):
        x = self.n.new("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a_, b_, c_)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): self.l.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def vm(self, op, a_, b_=None, scale=None):
        x = self.n.new("ShaderNodeVectorMath"); x.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): self.l.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        if scale is not None:
            if isinstance(scale, bpy.types.NodeSocket): self.l.new(scale, x.inputs["Scale"])
            else: x.inputs["Scale"].default_value = scale
        return x.outputs[0]
    def attr(self, name, dt='FLOAT'):
        x = self.node("GeometryNodeInputNamedAttribute", {"Name": name}, data_type=dt); return x.outputs["Attribute"]
    def obj_loc(self, obj):
        x = self.node("GeometryNodeObjectInfo", {"Object": obj}); x.transform_space = 'ORIGINAL'; return x.outputs["Location"]
    def sep(self, v):
        x = self.node("ShaderNodeSeparateXYZ"); self.l.new(v, x.inputs[0]); return x.outputs
    def comb(self, a_, b_, c_):
        x = self.node("ShaderNodeCombineXYZ")
        for i, v in enumerate((a_, b_, c_)):
            if isinstance(v, bpy.types.NodeSocket): self.l.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def maprange(self, v, a0, a1, smooth=True):
        x = self.node("ShaderNodeMapRange", interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR')
        x.clamp = True
        for k, val in (("Value", v), ("From Min", a0), ("From Max", a1)):
            if isinstance(val, bpy.types.NodeSocket): self.l.new(val, x.inputs[k])
            else: x.inputs[k].default_value = val
        return x.outputs["Result"]
    def store(self, geo, name, val, dt='FLOAT', domain='POINT'):
        x = self.node("GeometryNodeStoreNamedAttribute", data_type=dt, domain=domain)
        self.l.new(geo, x.inputs["Geometry"]); x.inputs["Name"].default_value = name
        self.l.new(val, x.inputs["Value"]); return x.outputs["Geometry"]

def empty(name, loc=(0, 0, 0), coll=None):
    e = bpy.data.objects.new(name, None); (coll or C_MAIN).objects.link(e); e.location = loc; e.empty_display_size = 0.3
    return e
TUBE_CTL = empty("TubeCtl"); FLOOD_CTL = empty("FloodCtl", (90.0, 0.0, 0.0)); FLOOD_CTL2 = empty("FloodCtl2")
CLOCK = empty("ClockCtl"); HOUSE_CTL = empty("HouseCtl")

# GN_TubeFill: shape = mix(flat, full, fill(s)); fill front A runs west from the valve, B east (keyed on TubeCtl)
ng, gi, go = gn_tree("GN_TubeFill"); G = GB_(ng)
A_, B_, _ = G.sep(G.obj_loc(TUBE_CTL))
s_ = G.attr("s")
fa = G.maprange(s_, A_, G.m('SUBTRACT', A_, FILL_RAMP))
PmB = G.m('SUBTRACT', PERIM, B_)
fb = G.maprange(s_, PmB, G.m('ADD', PmB, FILL_RAMP))
fill = G.m('MAXIMUM', fa, fb)
pf = G.attr("p_flat", 'FLOAT_VECTOR'); pF = G.attr("p_full", 'FLOAT_VECTOR')
pos = G.vm('ADD', pf, G.vm('SCALE', G.vm('SUBTRACT', pF, pf), scale=fill))
spn = G.node("GeometryNodeSetPosition"); G.l.new(gi.outputs[0], spn.inputs["Geometry"]); G.l.new(pos, spn.inputs["Position"])
g2 = G.store(spn.outputs["Geometry"], "fill", fill)
G.l.new(g2, go.inputs[0])
md = TUBE.modifiers.new("GN_TubeFill", 'NODES'); md.node_group = ng

# ================================================================== 5. valve, hose and the wall tap
M_YEL = mat("M_ValveYellow", (0.95, 0.62, 0.02), rough=0.35, coat=0.3)
M_BLK = mat("M_Rubber", (0.02, 0.02, 0.02), rough=0.6)
M_HOSE = mat("M_HoseGreen", (0.05, 0.62, 0.05), rough=0.38, coat=0.4)
M_BRASS = mat("M_Brass", (0.95, 0.62, 0.20), rough=0.25, metal=1.0)
s_valve = 0.35
pv = [p for p in PTS if abs(p[2] - s_valve) < 0.06][0]
VALVE_XY = pv[0]
VALVE = cyl("Valve", 0.045, 0.06, (VALVE_XY.x, VALVE_XY.y, 0.03), M_YEL, verts=24, bevel=0.006)
cap = cyl("ValveCap", 0.05, 0.025, (VALVE_XY.x, VALVE_XY.y, 0.075), M_BLK, verts=24, bevel=0.005); cap.parent = VALVE
cap.matrix_parent_inverse = VALVE.matrix_world.inverted()
for o in (VALVE, cap): to_col(o, C_MAIN)
# the tap on the house front wall (house front at y = -5.5), east end
TAP_P = Vector((5.25, -5.56, 0.55))
tap = cyl("WallTap", 0.03, 0.12, (TAP_P.x, TAP_P.y - 0.05, TAP_P.z), M_BRASS, rot=(math.radians(90), 0, 0), verts=16)
knob = cyl("WallTapKnob", 0.04, 0.02, (TAP_P.x, TAP_P.y - 0.06, TAP_P.z + 0.06), M_BRASS, verts=6); to_col(tap, C_MAIN); to_col(knob, C_MAIN)
# the hose: tap -> down the wall -> across the lawn -> over the inner side of the tube -> valve (last points hooked to the valve)
cu = bpy.data.curves.new("Hose", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.021; cu.bevel_resolution = 3
cu.resolution_u = 10
sp = cu.splines.new('BEZIER')
zl = lambda x, y: gz(x, y) + 0.012
hp = [(TAP_P.x, TAP_P.y - 0.14, TAP_P.z), (TAP_P.x + 0.05, -5.75, zl(5.3, -5.75)), (5.9, -6.4, zl(5.9, -6.4)),
      (6.6, -7.3, zl(6.6, -7.3)), (VALVE_XY.x + 0.02, -7.95, zl(6.4, -7.95)), (VALVE_XY.x, VALVE_XY.y + 0.05, 0.10)]
sp.bezier_points.add(len(hp) - 1)
for bp_, p_ in zip(sp.bezier_points, hp):
    bp_.co = p_; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
HOSE = bpy.data.objects.new("Hose", cu); C_MAIN.objects.link(HOSE); HOSE.data.materials.append(M_HOSE)
# hook the last two points to the valve so the hose end rides up with the filling tube
hk = HOSE.modifiers.new("hook_valve", 'HOOK'); hk.object = VALVE
bpy.context.view_layer.update()
hk.center = VALVE.location
hk.matrix_inverse = VALVE.matrix_world.inverted()
hk.vertex_indices_set([3 * (len(hp) - 1) + i for i in range(3)] + [3 * (len(hp) - 2) + 2])
hk.falloff_type = 'NONE'

# ================================================================== 6. the flood (one surface, geometry nodes, keyed by FloodCtl/FloodCtl2)
def flood_mesh():
    me = bpy.data.meshes.new("Flood"); bm = bmesh.new()
    x0, x1, y0, y1, st = -80.0, 80.0, -52.0, 40.0, 0.45
    nx = int((x1 - x0) / st) + 1; ny = int((y1 - y0) / st) + 1
    grid = [[bm.verts.new((x0 + i * st, y0 + j * st, 0.0)) for j in range(ny)] for i in range(nx)]
    for i in range(nx - 1):
        for j in range(ny - 1):
            c = Vector((x0 + (i + 0.5) * st, y0 + (j + 0.5) * st))
            if ring_sdf(c.x, c.y) < -0.25: continue            # the dry inside of the ring (hole edge hidden inside the tube)
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("Flood", me); C_MAIN.objects.link(o); return o
FLOOD = flood_mesh()
ng, gi, go = gn_tree("GN_Flood"); G = GB_(ng)
P_ = G.node("GeometryNodeInputPosition").outputs[0]; x_, y_, _ = G.sep(P_)
F_, ph_, L_ = G.sep(G.obj_loc(FLOOD_CTL)); crestH, pileA, foamA = G.sep(G.obj_loc(FLOOD_CTL2))
street = G.m('MAXIMUM', G.m('SUBTRACT', 1.0, G.m('DIVIDE', G.m('ABSOLUTE', G.m('ADD', y_, 16.0)), 5.0)), 0.0)
wob = G.m('ADD', G.m('MULTIPLY', G.m('SINE', G.m('MULTIPLY_ADD', y_, 0.21, 0.7)), 1.2), G.m('MULTIPLY', G.m('SINE', G.m('MULTIPLY', y_, 0.53)), 0.8))
nzF = G.node("ShaderNodeTexNoise", {"Vector": G.comb(0.0, G.m('MULTIPLY', y_, 0.35), 0.0), "Scale": 1.0, "Detail": 4.0})
wob = G.m('ADD', wob, G.m('MULTIPLY', G.m('SUBTRACT', nzF.outputs["Fac"], 0.5), 3.5))
Feff = G.m('ADD', G.m('SUBTRACT', F_, G.m('MULTIPLY', street, 3.0)), wob)
d_ = G.m('SUBTRACT', x_, Feff)
aa = G.maprange(d_, 0.0, 3.0)
crest = G.m('MULTIPLY', crestH, G.m('EXPONENT', G.m('MULTIPLY', G.m('POWER', G.m('DIVIDE', G.m('SUBTRACT', d_, 1.6), 0.9), 2.0), -1.0)))
n1v = G.comb(G.m('MULTIPLY', G.m('ADD', x_, ph_), 0.22), G.m('MULTIPLY', y_, 0.22), 0.0)
nz1 = G.node("ShaderNodeTexNoise", {"Vector": n1v, "W": G.m('MULTIPLY', ph_, 0.04), "Scale": 1.0, "Detail": 3.0}, noise_dimensions='4D')
n2v = G.comb(G.m('MULTIPLY', G.m('ADD', x_, G.m('MULTIPLY', ph_, 1.4)), 1.1), G.m('MULTIPLY', y_, 1.1), 0.0)
nz2 = G.node("ShaderNodeTexNoise", {"Vector": n2v, "W": G.m('MULTIPLY', ph_, 0.1), "Scale": 1.0, "Detail": 2.0}, noise_dimensions='4D')
wav = G.m('ADD', G.m('MULTIPLY', G.m('SUBTRACT', nz1.outputs["Fac"], 0.5), 0.30), G.m('MULTIPLY', G.m('SUBTRACT', nz2.outputs["Fac"], 0.5), 0.12))
# distance to the outside of the tube ring (rounded rectangle SDF)
qx = G.m('SUBTRACT', G.m('ABSOLUTE', G.m('SUBTRACT', x_, RC.x)), RH.x - RR)
qy = G.m('SUBTRACT', G.m('ABSOLUTE', G.m('SUBTRACT', y_, RC.y)), RH.y - RR)
lnq = G.m('SQRT', G.m('ADD', G.m('POWER', G.m('MAXIMUM', qx, 0.0), 2.0), G.m('POWER', G.m('MAXIMUM', qy, 0.0), 2.0)))
sdf = G.m('MAXIMUM', G.m('SUBTRACT', G.m('ADD', lnq, G.m('MINIMUM', G.m('MAXIMUM', qx, qy), 0.0)), RR + TUBE_HW), 0.0)
near = G.m('EXPONENT', G.m('MULTIPLY', sdf, -2.6))
pile = G.m('MULTIPLY', G.m('MULTIPLY', pileA, near), aa)
hP, hF, _ = G.sep(G.obj_loc(HOUSE_CTL))
hx = G.m('SUBTRACT', G.m('ABSOLUTE', G.m('SUBTRACT', x_, 22.0)), 7.6); hy = G.m('SUBTRACT', G.m('ABSOLUTE', y_), 3.3)
hd = G.m('MAXIMUM', G.m('ADD', G.m('SQRT', G.m('ADD', G.m('POWER', G.m('MAXIMUM', hx, 0.0), 2.0), G.m('POWER', G.m('MAXIMUM', hy, 0.0), 2.0))),
                              G.m('MINIMUM', G.m('MAXIMUM', hx, hy), 0.0)), 0.0)
hnear = G.m('EXPONENT', G.m('MULTIPLY', hd, -1.4))
pile = G.m('ADD', pile, G.m('MULTIPLY', G.m('MULTIPLY', hP, hnear), aa))
zw = G.m('ADD', G.m('ADD', G.m('ADD', L_, crest), wav), pile)
z_ = G.m('ADD', G.m('MULTIPLY', zw, aa), G.m('MULTIPLY', G.m('SUBTRACT', 1.0, aa), -0.7))
spn = G.node("GeometryNodeSetPosition"); G.l.new(gi.outputs[0], spn.inputs["Geometry"])
G.l.new(G.comb(x_, y_, z_), spn.inputs["Position"])
edge = G.m('MULTIPLY', G.maprange(d_, 0.2, 0.9), G.maprange(d_, 2.4, 1.0))
foam = G.m('MINIMUM', G.m('ADD', G.m('ADD', G.m('DIVIDE', crest, 0.8), G.m('MULTIPLY', edge, 0.25)),
                            G.m('ADD', G.m('MULTIPLY', G.m('MULTIPLY', near, foamA), aa), G.m('MULTIPLY', G.m('MULTIPLY', hnear, hF), aa))), 1.0)
g2 = G.store(spn.outputs["Geometry"], "foam", foam)
g3 = G.store(g2, "flowx", G.m('ADD', x_, ph_))
G.l.new(g3, go.inputs[0])
md = FLOOD.modifiers.new("GN_Flood", 'NODES'); md.node_group = ng

def flood_material():
    m = bpy.data.materials.new("M_Flood"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.12, 0.055, 0.014, 1)
    p.inputs["Roughness"].default_value = 0.03; p.inputs["IOR"].default_value = 1.33
    p.inputs["Specular IOR Level"].default_value = 0.55
    fo = n.new("ShaderNodeAttribute"); fo.attribute_name = "foam"
    fx = n.new("ShaderNodeAttribute"); fx.attribute_name = "flowx"
    geo = n.new("ShaderNodeNewGeometry"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Position"], sp.inputs[0])
    cmb = n.new("ShaderNodeCombineXYZ"); l.new(fx.outputs["Fac"], cmb.inputs[0]); l.new(sp.outputs[1], cmb.inputs[1])
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6
    l.new(cmb.outputs[0], nz.inputs["Vector"])
    vor = n.new("ShaderNodeTexVoronoi"); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs["Scale"].default_value = 1.6
    l.new(cmb.outputs[0], vor.inputs["Vector"])
    # foam = attribute * broken pattern (streaks + cells)
    mul = n.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    pat = n.new("ShaderNodeMapRange"); pat.inputs["From Min"].default_value = 0.50; pat.inputs["From Max"].default_value = 0.66
    l.new(nz.outputs["Fac"], pat.inputs["Value"])
    cell = n.new("ShaderNodeMapRange"); cell.inputs["From Min"].default_value = 0.08; cell.inputs["From Max"].default_value = 0.0
    l.new(vor.outputs["Distance"], cell.inputs["Value"])
    mx_ = n.new("ShaderNodeMath"); mx_.operation = 'MULTIPLY_ADD'; l.new(cell.outputs[0], mx_.inputs[0]); mx_.inputs[1].default_value = 0.25; l.new(pat.outputs[0], mx_.inputs[2])   # mostly streaky foam, faint cells
    l.new(fo.outputs["Fac"], mul.inputs[0]); l.new(mx_.outputs[0], mul.inputs[1])
    pw = n.new("ShaderNodeMath"); pw.operation = 'MINIMUM'; pw.inputs[1].default_value = 1.0
    add = n.new("ShaderNodeMath"); add.operation = 'MULTIPLY_ADD'; l.new(mul.outputs[0], add.inputs[0]); add.inputs[1].default_value = 1.6
    l.new(fo.outputs["Fac"], add.inputs[2])
    add.inputs[2].default_value = 0.0
    l.new(add.outputs[0], pw.inputs[0])
    # brown water colour varies (silt streaks)
    cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.045, 0.020, 0.005, 1); cr.color_ramp.elements[1].color = (0.15, 0.068, 0.018, 1)
    l.new(nz.outputs["Fac"], cr.inputs["Fac"])
    col_ = n.new("ShaderNodeMix"); col_.data_type = 'RGBA'; l.new(pw.outputs[0], col_.inputs['Factor'])
    l.new(cr.outputs["Color"], col_.inputs['A']); col_.inputs['B'].default_value = (0.62, 0.50, 0.36, 1)
    l.new(col_.outputs['Result'], p.inputs["Base Color"])
    rg = n.new("ShaderNodeMapRange"); l.new(pw.outputs[0], rg.inputs["Value"]); rg.inputs["To Min"].default_value = 0.03; rg.inputs["To Max"].default_value = 0.6
    l.new(rg.outputs[0], p.inputs["Roughness"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.05
    nzb = n.new("ShaderNodeTexNoise"); nzb.inputs["Scale"].default_value = 3.0; nzb.inputs["Detail"].default_value = 6
    st = n.new("ShaderNodeMapping"); st.inputs["Scale"].default_value = (0.35, 1.6, 1.0); l.new(cmb.outputs[0], st.inputs[0])
    l.new(st.outputs[0], nzb.inputs["Vector"])
    nzc = n.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 14.0; nzc.inputs["Detail"].default_value = 3; l.new(cmb.outputs[0], nzc.inputs["Vector"])
    hs_ = n.new("ShaderNodeMath"); hs_.operation = 'MULTIPLY_ADD'; l.new(nzc.outputs["Fac"], hs_.inputs[0]); hs_.inputs[1].default_value = 0.35
    l.new(nzb.outputs["Fac"], hs_.inputs[2])
    l.new(hs_.outputs[0], bp.inputs["Height"]); l.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
FLOOD.data.materials.append(flood_material())

# ================================================================== 7. spray (points with impact frames; GN moves them by the keyed clock)
M_SPRAY = mat("M_Spray", (0.78, 0.70, 0.58), rough=0.12)
M_SPRAY.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.35
def spray_object(name, emit, n_pts, seed, size=(0.018, 0.06)):
    """emit: list of (p0, p1, frame0, frame1, out_dir); a point's impact frame interpolates along p0->p1"""
    rnd = random.Random(seed)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    t0l = bm.verts.layers.float.new("t0"); vel = bm.verts.layers.float_vector.new("vel"); szl = bm.verts.layers.float.new("size")
    lfl = bm.verts.layers.float.new("life")
    for (p0, p1, f0, f1, out) in emit:
        for i in range(n_pts):
            u = rnd.random(); p = Vector(p0).lerp(Vector(p1), u)
            v = bm.verts.new(p + Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), rnd.uniform(0.0, 0.25))))
            v[t0l] = f0 + (f1 - f0) * u + rnd.uniform(-4, 18)
            o_ = Vector(out).normalized()
            v[vel] = o_ * rnd.uniform(0.8, 3.6) + Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), rnd.uniform(2.4, 6.0)))
            v[szl] = rnd.uniform(*size); v[lfl] = rnd.uniform(0.5, 1.1)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_MAIN.objects.link(o)
    ng, gi, go = gn_tree("GN_" + name); G = GB_(ng)
    clk, _, _ = G.sep(G.obj_loc(CLOCK))
    age = G.m('DIVIDE', G.m('SUBTRACT', clk, G.attr("t0")), 60.0)
    life = G.attr("life")
    pos0 = G.node("GeometryNodeInputPosition").outputs[0]
    pos = G.vm('ADD', G.vm('ADD', pos0, G.vm('SCALE', G.attr("vel", 'FLOAT_VECTOR'), scale=age)),
               G.comb(0.0, 0.0, G.m('MULTIPLY', G.m('MULTIPLY', age, age), -4.9)))
    spn = G.node("GeometryNodeSetPosition"); G.l.new(gi.outputs[0], spn.inputs["Geometry"]); G.l.new(pos, spn.inputs["Position"])
    dead = G.m('ADD', G.m('LESS_THAN', age, 0.0), G.m('GREATER_THAN', age, life))
    dl = G.node("GeometryNodeDeleteGeometry"); G.l.new(spn.outputs["Geometry"], dl.inputs["Geometry"]); G.l.new(dead, dl.inputs["Selection"])
    ico = G.node("GeometryNodeMeshIcoSphere", {"Radius": 1.0, "Subdivisions": 1})
    fade = G.m('MULTIPLY', G.attr("size"), G.m('SUBTRACT', 1.0, G.m('POWER', G.m('DIVIDE', age, life), 3.0)))
    io = G.node("GeometryNodeInstanceOnPoints"); G.l.new(dl.outputs["Geometry"], io.inputs["Points"]); G.l.new(ico.outputs["Mesh"], io.inputs["Instance"])
    G.l.new(fade, io.inputs["Scale"])
    sm = G.node("GeometryNodeSetMaterial", {"Material": M_SPRAY}); G.l.new(io.outputs["Instances"], sm.inputs["Geometry"])
    G.l.new(sm.outputs["Geometry"], go.inputs[0])
    o.modifiers.new("GN", 'NODES').node_group = ng
    return o
# impact frames are set in 02_animate (it knows the flood keys); placeholders here, rewritten there
SPRAY_HOUSE = spray_object("SprayHouse", [((29.7, -3.3, 0.3), (29.7, 3.3, 0.3), 9000, 9000, (1, 0, 0)),
                                          ((29.7, -3.3, 0.3), (14.3, -3.3, 0.3), 9000, 9000, (0.3, -1, 0))], 700, 1, size=(0.010, 0.032))
SPRAY_RING = spray_object("SprayRing", [((RC.x + RH.x + TUBE_HW, RC.y - RH.y + RR, 0.6), (RC.x + RH.x + TUBE_HW, RC.y + RH.y - RR, 0.6), 9000, 9000, (1, 0, 0)),
                                        ((RC.x + RH.x - RR, RC.y - RH.y - TUBE_HW, 0.6), (RC.x - RH.x + RR, RC.y - RH.y - TUBE_HW, 0.6), 9000, 9000, (0, -1, 0))], 1600, 2)

# ================================================================== 8. debris that floats (planks) + bins already appended
M_PLANK = wood("M_Plank", (0.42, 0.22, 0.09), (0.55, 0.32, 0.14), scale=4.0) if 'wood' in globals() else mat("M_Plank", (0.45, 0.25, 0.10), rough=0.7)
PLANKS = []
for i in range(12):
    b = box("Plank_%d" % i, (random.uniform(1.2, 2.2), 0.16, 0.03), (40 + i * 4.0, -15.0 + random.uniform(-2.5, 2.5), -0.08), M_PLANK, bevel=0.005)
    to_col(b, C_PROPS); PLANKS.append(b)

# ================================================================== 9. the people (one model each, whole film)
HERO, HB = human("Hero", 1.0, 0.55, {"asian": 0.10, "caucasian": 0.55, "african": 0.35}, "short02/short02.mhclo",
                 "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo",
                 height=0.55, weight=0.55, muscle=0.55,
                 clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes02/shoes02.mhclo"])
NB, NBB = human("Neighbour", 0.0, 0.45, {"asian": 0.25, "caucasian": 0.55, "african": 0.20}, "bob02/bob02.mhclo",
                "young_caucasian_female/young_caucasian_female.mhmat", "eyebrow010/eyebrow010.mhclo",
                height=0.45, weight=0.55, muscle=0.45,
                clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes01/shoes01.mhclo"])
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for nn in (EG.nodes if EG else []):
    if nn.type == 'MATH' and abs(nn.inputs[1].default_value - 0.92) < 1e-4: nn.inputs[1].default_value = 0.96
for rig, body, tex, hair_col, skin_mul in ((HERO, HB, "hero_jacket_diffuse.png", (0.12, 0.07, 0.04), (0.95, 0.72, 0.58)),
                                           (NB, NBB, "neighbour_tee_diffuse.png", (0.22, 0.10, 0.05), (1.0, 0.80, 0.68))):
    eye_fix(rig)
    for m in [m for c in rig.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for nn in m.node_tree.nodes:
            if nn.type == 'GROUP' and "IrisMajorColor" in nn.inputs:
                nn.inputs["IrisMajorColor"].default_value = (0.13, 0.06, 0.02, 1); nn.inputs["IrisMinorColor"].default_value = (0.05, 0.025, 0.01, 1)
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "bob", "eyebrow")):
            for m in c.data.materials: tint(m, hair_col)
        if c.type == 'MESH' and "teeth" in c.name:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
    for m in body.data.materials: tint(m, skin_mul)
    suit = [c for c in rig.children if c.type == 'MESH' and "casualsuit" in c.name][0]
    suit.name = rig.name + ".clothes"
    im_ = bpy.data.images.load(os.path.join(PKG, "assets/tex", tex)); im_.name = tex[:-4]
    for m in suit.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = im_
            if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.5
    for c in rig.children:          # solid garments: thickness, no paper edges
        if c.type == 'MESH' and ("clothes" in c.name or "shoes" in c.name):
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
    for c in rig.children: to_col(c, C_MAIN)
    to_col(rig, C_MAIN)
# flatten chest / crotch shape keys before animating (brief)
for body in (HB, NBB): bake_keys(body)

# ================================================================== 10. CUT: a clean cross-section of the same tube on the same lawn
M_SOIL = bpy.data.materials.new("M_SoilSection"); M_SOIL.use_nodes = True
nt = M_SOIL.node_tree; n = nt.nodes; l = nt.links; p = n["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.85
tc = n.new("ShaderNodeTexCoord"); sp_ = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sp_.inputs[0])
nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8; l.new(tc.outputs["Object"], nz.inputs["Vector"])
mz = n.new("ShaderNodeMath"); mz.operation = 'MULTIPLY_ADD'; l.new(nz.outputs["Fac"], mz.inputs[0]); mz.inputs[1].default_value = 0.10
l.new(sp_.outputs[2], mz.inputs[2])
cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'EASE'
el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = (0.30, 0.13, 0.04, 1); el[1].position = 1.0; el[1].color = (0.13, 0.055, 0.02, 1)
e2 = el.new(0.55); e2.color = (0.55, 0.27, 0.08, 1); e3 = el.new(0.80); e3.color = (0.20, 0.085, 0.03, 1)
mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.4; mr.inputs["From Max"].default_value = 0.0
l.new(mz.outputs[0], mr.inputs["Value"]); l.new(mr.outputs[0], cr.inputs["Fac"])
vo_ = n.new("ShaderNodeTexVoronoi"); vo_.inputs["Scale"].default_value = 14.0; l.new(tc.outputs["Object"], vo_.inputs["Vector"])
pb_ = n.new("ShaderNodeMapRange"); pb_.inputs["From Min"].default_value = 0.16; pb_.inputs["From Max"].default_value = 0.10
l.new(vo_.outputs["Distance"], pb_.inputs["Value"])
pm = n.new("ShaderNodeMix"); pm.data_type = 'RGBA'; l.new(pb_.outputs[0], pm.inputs['Factor'])
l.new(cr.outputs["Color"], pm.inputs['A']); pm.inputs['B'].default_value = (0.20, 0.15, 0.11, 1)
l.new(pm.outputs['Result'], p.inputs["Base Color"])
bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4; l.new(nz.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], p.inputs["Normal"])
soil = box("CUT_Soil", (18.0, 60.0, 1.4), (X0.x, X0.y + 30.0, -0.7), M_SOIL, bevel=0.0)
to_col(soil, C_CUT)
lawn_m = O["LawnPatch"].data.materials[0]
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(X0.x, 30.0, 0.0)); cl = bpy.context.object; cl.name = "CUT_Lawn"
cl.scale = (18.0, 60.0, 1.0); bpy.ops.object.transform_apply(scale=True); cl.data.materials.append(lawn_m); to_col(cl, C_CUT)
# grass on the CUT lawn with the same scatter as his lawn (same modifier node group)
gm = cl.modifiers.new("Grass", 'NODES'); gm.node_group = O["LawnPatch"].modifiers[0].node_group
for it in gm.node_group.interface.items_tree:
    if getattr(it, "in_out", None) == 'INPUT' and it.socket_type != 'NodeSocketGeometry':
        try: gm[it.identifier] = O["LawnPatch"].modifiers[0][it.identifier]
        except Exception: pass
# the section of tube: same profile, full, straight along +Y from the cut plane; vinyl shell + water core
def straight_tube(name, length, shrink=0.0, cap0=False):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rows = []
    ns = int(length / 0.1) + 1
    for i in range(ns):
        y = i * length / (ns - 1); row = []
        jn = max(0.0, 1.0 - min(abs(y - j) for j in (12.0, 24.0, 36.0)) / 0.09)
        for k in range(M_SEG):
            th = 2 * math.pi * k / M_SEG
            lF, zF = profile(th, 1.0); lF *= (1 - 0.06 * jn); zF *= (1 - 0.04 * jn)
            c_ = Vector((0, 0, TUBE_H * 0.5)); pt = Vector((lF, 0, zF - 0.012))
            if shrink: pt = c_ + (pt - c_) * (1 - shrink / 0.45); pt.z = min(max(pt.z, 0.0 + shrink * 0.6 - 0.012), 0.76)
            row.append(bm.verts.new((X0.x + pt.x, X0.y + y, pt.z)))
        rows.append(row)
    for i in range(ns - 1):
        for k in range(M_SEG):
            bm.faces.new((rows[i][k], rows[i][(k + 1) % M_SEG], rows[i + 1][(k + 1) % M_SEG], rows[i + 1][k]))
    bm.faces.new(list(reversed(rows[-1])))
    if cap0: bm.faces.new(rows[0])
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C_CUT.objects.link(o); return o
CUT_TUBE = straight_tube("CUT_Tube", 40.0)
CUT_TUBE.data.materials.append(M_TUBE)
so = CUT_TUBE.modifiers.new("shell", 'SOLIDIFY'); so.thickness = 0.016; so.offset = -1.0; so.use_rim = True; so.use_even_offset = True
CUT_WATER = straight_tube("CUT_Water", 39.9, shrink=0.02, cap0=True)
M_WIN = bpy.data.materials.new("M_TubeWater"); M_WIN.use_nodes = True
nt = M_WIN.node_tree; n = nt.nodes; l = nt.links; p = n["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.02, 0.30, 0.80, 1); p.inputs["Roughness"].default_value = 0.05; p.inputs["Coat Weight"].default_value = 0.6
tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.name = "WaterFlow"; l.new(tc.outputs["Object"], mp.inputs[0])
vor = n.new("ShaderNodeTexVoronoi"); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs["Scale"].default_value = 16.0
l.new(mp.outputs[0], vor.inputs["Vector"])
crm = n.new("ShaderNodeMapRange"); crm.inputs["From Min"].default_value = 0.06; crm.inputs["From Max"].default_value = 0.0
crm.inputs["To Max"].default_value = 0.05; l.new(vor.outputs["Distance"], crm.inputs["Value"])
geo = n.new("ShaderNodeNewGeometry"); sp2 = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Position"], sp2.inputs[0])
dep = n.new("ShaderNodeMapRange"); dep.inputs["From Min"].default_value = 0.0; dep.inputs["From Max"].default_value = 0.86
dep.inputs["To Min"].default_value = 0.55; dep.inputs["To Max"].default_value = 1.0; l.new(sp2.outputs[2], dep.inputs["Value"])
cmix = n.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.blend_type = 'MULTIPLY'; l.new(dep.outputs[0], cmix.inputs['Factor'])
cmix.inputs['A'].default_value = (0.03, 0.42, 0.92, 1); cmix.inputs['B'].default_value = (0.25, 0.45, 0.8, 1)
cmix.inputs['Factor'].default_value = 1.0
grd = n.new("ShaderNodeMix"); grd.data_type = 'RGBA'; l.new(dep.outputs[0], grd.inputs['Factor'])
grd.inputs['A'].default_value = (0.005, 0.10, 0.38, 1); grd.inputs['B'].default_value = (0.04, 0.50, 0.95, 1)
l.new(grd.outputs['Result'], p.inputs["Base Color"])
p.inputs["Emission Color"].default_value = (0.5, 0.85, 1.0, 1); l.new(crm.outputs[0], p.inputs["Emission Strength"])
CUT_WATER.data.materials.append(M_WIN)
# arrows: the flood's push (orange, from the street side) and the water's weight (white, down)
M_AR_F = mat("M_ArrowPush", (0.95, 0.30, 0.02), rough=0.3, coat=0.5, emit=((1.0, 0.35, 0.05), 0.6))
M_AR_W = mat("M_ArrowWeight", (0.95, 0.95, 0.98), rough=0.3, coat=0.5, emit=((1.0, 1.0, 1.0), 0.4))
def arrow(name, length, r, mat_):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=r, radius2=r, depth=length - r * 2.6,
                          matrix=Matrix.Translation((0, 0, (length - r * 2.6) / 2)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=24, radius1=r * 2.3, radius2=0.0, depth=r * 2.6,
                          matrix=Matrix.Translation((0, 0, length - r * 1.3)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C_CUT.objects.link(o); o.data.materials.append(mat_)
    bv = o.modifiers.new("bevel", 'BEVEL'); bv.width = 0.006; bv.segments = 2
    return o
for i, z in enumerate((0.16, 0.40, 0.64)):
    ar = arrow("CUT_ArrowPush_%d" % i, 0.62, 0.032, M_AR_F)
    ar.rotation_euler = (0, math.radians(90), 0); ar.location = (X0.x - 2.2, X0.y + 0.10, z)   # tip toward +X
for i, x in enumerate((-0.26, 0.0, 0.26)):
    ar = arrow("CUT_ArrowWeight_%d" % i, 0.50, 0.028, M_AR_W)
    ar.rotation_euler = (math.radians(180), 0, 0); ar.location = (X0.x + x, X0.y + 0.15, 1.65)    # tip down
bm_ = bmesh.new(); bmesh.ops.create_cube(bm_, size=1.0)
mef = bpy.data.meshes.new("CUT_Flood"); bm_.to_mesh(mef); bm_.free()
cf = bpy.data.objects.new("CUT_Flood", mef); C_CUT.objects.link(cf)
cf.scale = (7.0, 40.0, 1.0); cf.location = (X0.x - 3.5 - 0.30, X0.y + 20.006, -0.5)     # top face = water level (keyed), front face just behind the cut plane
M_CF = mat("M_CutFlood", (0.16, 0.075, 0.02), rough=0.06)
M_CF.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.5
cf.data.materials.append(M_CF)
# backdrop: his house and trees behind the section (linked duplicates, same assets)
hh = O["HeroHouse"].copy(); hh.name = "CUT_House"; C_CUT.objects.link(hh); hh.location = (X0.x + 9.5, X0.y + 14.0, 0.0)
hh.rotation_euler = (0, 0, math.radians(90))
for i, tn in enumerate([t for t in O if t.name.startswith("Tree_")][:6]):
    t = tn.copy(); t.animation_data_clear(); C_CUT.objects.link(t); t.location = (X0.x - 7.0 + i * 3.0, X0.y + 28.0 + (i % 2) * 6, 0.0)
for i in range(4):
    s_ = O["Shrub_%d" % i].copy(); C_CUT.objects.link(s_); s_.location = (X0.x + 3.0 + i * 1.6, X0.y + 6.0 + i * 0.8, 0.0)
CUT_CAM_T = Vector((X0.x, X0.y + 0.4, 0.42))

# ================================================================== 11. world, sun, camera
w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; wl = w.node_tree.links
env = wn.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr")
wtc = wn.new("ShaderNodeTexCoord"); wmp = wn.new("ShaderNodeMapping"); wmp.inputs["Rotation"].default_value = (0, 0, math.radians(140))
wl.new(wtc.outputs["Generated"], wmp.inputs[0]); wl.new(wmp.outputs[0], env.inputs[0])
hs = wn.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.45; hs.inputs["Value"].default_value = 1.0
wl.new(env.outputs["Color"], hs.inputs["Color"])
bg = wn["Background"]; bg.inputs["Strength"].default_value = 0.9; wl.new(hs.outputs["Color"], bg.inputs["Color"])
sun_d = bpy.data.lights.new("Sun", 'SUN'); sun_d.energy = 4.2; sun_d.color = (1.0, 0.90, 0.76); sun_d.angle = math.radians(2.5)
sun = bpy.data.objects.new("Sun", sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(-38))
cam_d = bpy.data.cameras.new("CAM_Film"); cam_d.lens = 28; cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36
cam_d.clip_start = 0.05; cam_d.clip_end = 600
cam = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(cam); sc.camera = cam

sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.2
sc.render.engine = 'CYCLES'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD OK", OUT, "perimeter", round(PERIM, 2), "valve", VALVE_XY[:], "tube verts", len(TUBE.data.vertices), "flood verts", len(FLOOD.data.vertices))
