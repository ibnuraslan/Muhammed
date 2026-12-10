"""FloodedRestaurant v004 stage A (from scratch): sets, the owner (one model), props, water, look.
blender -b --factory-startup? NO: needs MPFB ->  blender -b --python 01_build.py -- <asset_dir> <out.blend>

Layout (metres, Z up; the owner's rig stays at the world origin and moves by its root bone):
  RESTAURANT A (now)   interior x -5..5, y 0..7, floor z 0, ceiling 3.4; walls 0.3 thick. Front wall (y=0) on the street
                       with a 2.4 m door and two big windows; the EAST wall faces the river: one wide window stands OPEN
                       (y 3.0..5.2, z 1.3..2.9) for the camera to fly out. Bar counter on the back wall, kitchen door
                       back-right (the hose comes from there). Six tables with chairs that float.
  OUTSIDE              street z -0.2 in front; patio east x 5.3..6.6, then the river (bank at x 6.6, flowing -Y).
                       Present flood: one brown surface around the building (hole = the footprint) at z ~1.0.
  RESTAURANT B (memory) the same room, dry and laid for dinner, at x +100 (same y). Brown surge comes from the street.
  SECTION              the front wall + the street in front + the front part of the flood are hidden for the cross-section
                       (02_animate keys it), section caps on the side-wall ends, a soil block under the cut."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
exec(open(os.path.join(HERE, "lib_water.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
AS, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
random.seed(16)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2700
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
BX = 100.0              # restaurant B (the memory) offset in x

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_A, C_B, C_OUT, C_PROP, C_SEC = col("CHAR"), col("REST_A"), col("REST_B"), col("OUTSIDE"), col("PROPS"), col("SECTION")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o

# ================================================================== owner (ONE model)
OW, OB_ = human("Owner", 1.0, 0.55, {"asian": 0.05, "caucasian": 0.80, "african": 0.15}, "short02/short02.mhclo",
                "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.55, weight=0.55,
                muscle=0.45, clothes=["%s/%s.mhclo" % ((os.environ.get("SUIT", "male_casualsuit03"),) * 2), "shoes03/shoes03.mhclo"])
bake_keys(OB_); eye_fix(OW)
def flatten_chest(rig, body, keep=0.0):
    me = body.data
    gi = {body.vertex_groups[n].index for n in ("breast.L", "breast.R") if n in body.vertex_groups}
    mids = [v for v in me.vertices if abs(v.co.x) < 0.012 and 1.0 < v.co.z < 1.45 and v.co.y < 0.0 and v.normal.y < -0.5]
    if not mids: return
    def ster(z):
        near = sorted(mids, key=lambda v: abs(v.co.z - z))[:4]
        return sum(v.co.y for v in near) / max(1, len(near))
    for v in me.vertices:
        w = max([g.weight for g in v.groups if g.group in gi] or [0.0])
        if w <= 0.02 or v.co.y > 0.02: continue
        lim = ster(v.co.z) + 0.10 * v.co.x * v.co.x / 0.04 * 0.25
        if v.co.y < lim:
            u = min(1.0, w * 2.5); v.co.y = v.co.y + (lim + (v.co.y - lim) * keep - v.co.y) * u
    me.update()
flatten_chest(OW, OB_)
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
for c in OW.children:
    if c.type != 'MESH': continue
    nl = c.name.lower()
    if any(k in nl for k in ("short", "eyebrow")):
        for m in c.data.materials: tint(m, (0.10, 0.06, 0.04))
    if "teeth" in nl:
        for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
    if c.name.endswith(".body"):
        for m in c.data.materials: tint(m, (1.0, 0.86, 0.74))
    if "suit" in nl:
        c.name = "Owner.clothes"
        pass                                                            # striped red/black long-sleeve shirt, jeans (untinted)
    if "suit" in nl or "shoes" in nl or "clothes" in nl:
        so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
        i = c.modifiers.find("solid")
        while i > c.modifiers.find("Armature") + 1:
            c.modifiers.move(i, i - 1); i -= 1
        if "shoes" not in nl and os.environ.get("CSMOOTH", "0") == "1":   # evens out the A-pose sleeve/shoulder bulge when the arms hang
            cs = c.modifiers.new("posefix", 'CORRECTIVE_SMOOTH'); cs.factor = 1.0; cs.iterations = 20; cs.rest_source = 'ORCO'; cs.smooth_type = 'LENGTH_WEIGHTED'
            i = c.modifiers.find("posefix")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
    if "high-poly" in nl:
        for m in c.data.materials:
            for n in m.node_tree.nodes:
                if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                    n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
    to_col(c, C_CHAR)
to_col(OW, C_CHAR)

# ================================================================== materials
def brick(name, c1, c2, mortar, scale=4.0):
    m = mat(name, c1, rough=0.75); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.inputs["Color1"].default_value = (*c1, 1); bk.inputs["Color2"].default_value = (*c2, 1); bk.inputs["Mortar"].default_value = (*mortar, 1)
    bk.inputs["Scale"].default_value = scale; bk.inputs["Mortar Size"].default_value = 0.018; bk.inputs["Brick Width"].default_value = 0.5; bk.inputs["Row Height"].default_value = 0.22
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.radians(90), 0, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], bk.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3
    nt.links.new(bk.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
def checker(name, c1, c2, scale=1.0, rough=0.35):
    m = mat(name, c1, rough=rough); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value = (*c1, 1); ck.inputs["Color2"].default_value = (*c2, 1); ck.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], p.inputs["Base Color"])
    return m
def woodm(name, c1, c2, scale=3.0, rough=0.45):
    m = mat(name, c1, rough=rough); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    return m
def glassm(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.85, 0.95, 1.0, 1)
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.05
    fr = N.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.45
    mx = N.new("ShaderNodeMixShader"); nt.links.new(fr.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return m
def emis(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Emission Color"].default_value = (*c, 1); p.inputs["Emission Strength"].default_value = s
    return m

M_WALL_IN = mat("M_WallIn", (0.62, 0.20, 0.08), rough=0.75)          # warm terracotta plaster
M_WAINS = woodm("M_Wainscot", (0.02, 0.26, 0.30), (0.03, 0.36, 0.40), scale=1.5, rough=0.4)  # deep teal panelling
M_BRICK = brick("M_Brick", (0.50, 0.13, 0.06), (0.40, 0.10, 0.05), (0.80, 0.74, 0.66))
M_TRIM = mat("M_Trim", (0.92, 0.90, 0.85), rough=0.4)
M_FRAME = mat("M_Frame", (0.02, 0.025, 0.03), rough=0.35, metal=0.3)
M_GLASS = glassm("M_Glass")
M_FLOOR = checker("M_Floor", (0.86, 0.76, 0.55), (0.03, 0.30, 0.32), scale=1.0, rough=0.35)
def add_caustics(m):
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; src = p.inputs["Base Color"].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = '4D'; vo.feature = 'DISTANCE_TO_EDGE'
    vo.name = "CAUSTIC_VOR"; vo.inputs["Scale"].default_value = 4.5
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.035
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.name = "CAUSTIC_MIX"
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.0; mm.name = "CAUSTIC_AMT"
    nt.links.new(mr.outputs["Result"], mm.inputs[0]); nt.links.new(mm.outputs[0], mx.inputs["Factor"])
    mx.inputs["B"].default_value = (0.55, 0.85, 0.9, 1)
    nt.links.new(src, mx.inputs["A"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
add_caustics(M_FLOOR)
M_CEIL = mat("M_Ceiling", (0.90, 0.84, 0.72), rough=0.8)
M_BEAM = woodm("M_Beam", (0.25, 0.11, 0.04), (0.36, 0.17, 0.06), scale=2.0)
M_COUNTER = woodm("M_Counter", (0.30, 0.10, 0.03), (0.45, 0.17, 0.05), scale=2.5, rough=0.35)
M_TOP = mat("M_CounterTop", (0.06, 0.06, 0.07), rough=0.25)
M_AWN = stripes("M_Awning", (0.02, 0.38, 0.12), (0.92, 0.92, 0.86), scale=14.0)
M_SIGN = mat("M_SignBoard", (0.015, 0.03, 0.20), rough=0.4)
M_STREET = mat("M_Street", (0.10, 0.11, 0.13), rough=0.6)
def puddles(m):
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.52; cr.color_ramp.elements[1].position = 0.56
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    r_ = nt.nodes.new("ShaderNodeMapRange"); r_.inputs["To Min"].default_value = 0.03; r_.inputs["To Max"].default_value = 0.55
    nt.links.new(cr.outputs["Color"], r_.inputs["Value"]); nt.links.new(r_.outputs["Result"], p.inputs["Roughness"])
    c_ = nt.nodes.new("ShaderNodeMix"); c_.data_type = 'RGBA'; c_.inputs["A"].default_value = (0.04, 0.05, 0.07, 1); c_.inputs["B"].default_value = (0.13, 0.14, 0.17, 1)
    nt.links.new(cr.outputs["Color"], c_.inputs["Factor"]); nt.links.new(c_.outputs["Result"], p.inputs["Base Color"])
puddles(M_STREET)
M_PAVE = checker("M_Pave", (0.55, 0.50, 0.44), (0.48, 0.44, 0.38), scale=2.0, rough=0.7)
M_GRASS = mat("M_Grass", (0.10, 0.42, 0.06), rough=0.8)
M_SOIL = mat("M_Soil", (0.34, 0.17, 0.07), rough=0.9)
M_STRATA = mat("M_Strata", (0.34, 0.17, 0.07), rough=0.85)
_nt = M_STRATA.node_tree; _p = _nt.nodes["Principled BSDF"]; _tc = _nt.nodes.new("ShaderNodeTexCoord"); _sp = _nt.nodes.new("ShaderNodeSeparateXYZ")
_nt.links.new(_tc.outputs["Object"], _sp.inputs[0]); _nz = _nt.nodes.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 1.5
_nt.links.new(_tc.outputs["Object"], _nz.inputs["Vector"]); _ad = _nt.nodes.new("ShaderNodeMath"); _ad.operation = 'MULTIPLY_ADD'
_nt.links.new(_nz.outputs["Fac"], _ad.inputs[0]); _ad.inputs[1].default_value = 0.35; _nt.links.new(_sp.outputs["Z"], _ad.inputs[2])
_cr = _nt.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.interpolation = 'CONSTANT'; _el = _cr.color_ramp.elements
_el[0].position = 0.0; _el[0].color = (0.30, 0.30, 0.32, 1); _el[1].position = 0.3; _el[1].color = (0.55, 0.38, 0.18, 1)
for pos_, c_ in ((0.55, (0.62, 0.28, 0.08, 1)), (0.75, (0.36, 0.18, 0.06, 1)), (0.9, (0.16, 0.09, 0.04, 1)), (0.97, (0.12, 0.38, 0.06, 1))):
    e_ = _el.new(pos_); e_.color = c_
_mr = _nt.nodes.new("ShaderNodeMapRange"); _mr.inputs["From Min"].default_value = -8.2; _mr.inputs["From Max"].default_value = 0.0
_nt.links.new(_ad.outputs[0], _mr.inputs["Value"]); _nt.links.new(_mr.outputs["Result"], _cr.inputs["Fac"]); _nt.links.new(_cr.outputs["Color"], _p.inputs["Base Color"])
M_CAP = mat("M_SectionCap", (0.95, 0.88, 0.70), rough=0.6)
M_BULB = emis("M_Bulb", (1.0, 0.75, 0.40), 0.0)                      # keyed: on / off / back on
M_WATER_A = water_mat("M_WaterClear", (0.40, 0.84, 0.95), clear=True, rough=0.04)
M_MUD = water_mat("M_FloodBrown", (0.36, 0.17, 0.06), rough=0.18, foam_col=(0.80, 0.66, 0.48))
M_MUD_B = water_mat("M_SurgeBrown", (0.20, 0.085, 0.025), rough=0.06, foam_col=(0.62, 0.48, 0.32), spec=0.5)
M_SECW = mat("M_SectionWaterBlue", (0.05, 0.45, 0.95), rough=0.1)   # section faces of the clean water (diagram)
M_SECW.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.0
for _m, _a in ((M_SECW, 0.42), (M_SECM := mat("M_SectionWaterBrown", (0.30, 0.14, 0.05), rough=0.2), 0.94)):
    _m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = _a
M_ARR_B = emis("M_ArrowBlue", (0.05, 0.45, 1.0), 2.2)
M_ARR_O = emis("M_ArrowOrange", (1.0, 0.30, 0.03), 2.2)
M_HOSE = mat("M_Hose", (0.95, 0.75, 0.02), rough=0.35)                # bright yellow hose
M_NOZ = mat("M_Nozzle", (0.85, 0.05, 0.03), rough=0.3)                # red pistol nozzle
M_STEEL = mat("M_Steel", (0.7, 0.72, 0.75), rough=0.25, metal=1.0)
M_SPRAY = mat("M_Spray", (0.85, 0.96, 1.0), rough=0.05)
M_SPRAY.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.85
M_BARK = mat("M_Branch", (0.22, 0.12, 0.05), rough=0.8)
M_LEAF = mat("M_Leaf", (0.15, 0.45, 0.05), rough=0.6)
M_SHADE = mat("M_LampShade", (0.02, 0.30, 0.16), rough=0.3, metal=0.2)
M_DOOR = mat("M_DoorPaint", (0.02, 0.25, 0.14), rough=0.35)

# ================================================================== helpers
def lathe(name, prof, m, seg=24, axis='Z'):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; return o

def wall(name, x0, x1, y0, y1, z0, z1, holes, along, mats, coll, inner=None):
    """wall box with rectangular openings. holes: (u0,u1,v0,v1) in the along-axis coordinate and z.
    mats: (inside, outside, cap); `inner` = a point inside the room: faces whose normal points at it get the inside material."""
    bounds = [x0, x1] if along == 'x' else [y0, y1]
    cuts = sorted(set(bounds + [h[0] for h in holes] + [h[1] for h in holes]))
    parts = []
    for u0, u1 in zip(cuts, cuts[1:]):
        if u1 - u0 < 1e-4: continue
        um = (u0 + u1) / 2
        zs = [(h[2], h[3]) for h in holes if h[0] <= um <= h[1]]
        zc = sorted(set([z0, z1] + [z for h in zs for z in h]))
        for za, zb in zip(zc, zc[1:]):
            zm = (za + zb) / 2
            if any(h[0] <= zm <= h[1] for h in zs) or zb - za < 1e-4: continue
            if along == 'x':
                c = ((u0 + u1) / 2, (y0 + y1) / 2, (za + zb) / 2); s = (u1 - u0, y1 - y0, zb - za)
            else:
                c = ((x0 + x1) / 2, (u0 + u1) / 2, (za + zb) / 2); s = (x1 - x0, u1 - u0, zb - za)
            parts.append(box(name + "_p", s, c, mats[0], bevel=0))
    o = join(parts, name)
    for m in mats[1:]: o.data.materials.append(m)
    nrm_axis = 1 if along == 'x' else 0
    for p in o.data.polygons:
        n = p.normal; cen = p.center
        if abs(n[nrm_axis]) > 0.9:
            if inner is not None and (Vector(inner) - cen).dot(n) > 0: p.material_index = 0
            else: p.material_index = 1
        elif abs(n.z) > 0.9: p.material_index = 1 if inner is None else 0
        else: p.material_index = 2 if len(mats) > 2 else 1   # ends / reveals
    # window reveals inside openings take the trim
    bpy.ops.object.select_all(action='DESELECT')
    return to_col(o, coll)

def window(name, u0, u1, z0, z1, along, fixed, coll, glass=True, mull=1):
    """frame bars + mullions + glass pane, in the wall plane at `fixed`"""
    t = 0.07; parts = []
    def bar(uc, zc, lu, lz):
        if along == 'x': parts.append(box(name + "_b", (lu, 0.12, lz), (uc, fixed, zc), M_FRAME, bevel=0.008))
        else: parts.append(box(name + "_b", (0.12, lu, lz), (fixed, uc, zc), M_FRAME, bevel=0.008))
    bar((u0 + u1) / 2, z0 + t / 2, u1 - u0, t); bar((u0 + u1) / 2, z1 - t / 2, u1 - u0, t)
    bar(u0 + t / 2, (z0 + z1) / 2, t, z1 - z0); bar(u1 - t / 2, (z0 + z1) / 2, t, z1 - z0)
    for k in range(1, mull + 1):
        bar(u0 + (u1 - u0) * k / (mull + 1), (z0 + z1) / 2, 0.045, z1 - z0)
    bar((u0 + u1) / 2, z0 + (z1 - z0) * 0.72, u1 - u0, 0.04)
    fr = join(parts, name + "_Frame"); to_col(fr, coll)
    out = [fr]
    if glass:
        if along == 'x': g = box(name + "_Glass", (u1 - u0 - 0.1, 0.012, z1 - z0 - 0.1), ((u0 + u1) / 2, fixed, (z0 + z1) / 2), M_GLASS, bevel=0)
        else: g = box(name + "_Glass", (0.012, u1 - u0 - 0.1, z1 - z0 - 0.1), (fixed, (u0 + u1) / 2, (z0 + z1) / 2), M_GLASS, bevel=0)
        to_col(g, coll); out.append(g)
    return out

def load_ph(fname, objname):
    p = os.path.join(AS, "ph", fname)
    with bpy.data.libraries.load(p) as (src, dst): dst.objects = [n for n in src.objects if (n == objname or objname is None)][:1]
    o = dst.objects[0]
    return o

def place_copy(src, name, loc, rot_z, scale, coll, linked=True):
    o = src.copy()
    if not linked: o.data = src.data.copy()
    o.name = name; o.location = loc; o.rotation_euler = (0, 0, rot_z); o.scale = scale
    coll.objects.link(o); return o

# ---------------- source assets (kept out of the scene; copies are linked duplicates)
CHAIR = load_ph("dining_chair_02/dining_chair_02_1k.blend", "dining_chair_02")
TABLE = load_ph("dining_table/dining_table_1k.blend", "dining_table")
CLOTH = load_ph("dining_table/dining_table_1k.blend", "dining_table_cloth")
TRUNK = load_ph("dead_tree_trunk_02/dead_tree_trunk_02_1k.blend", "dead_tree_trunk_02_LOD2")
POT = load_ph("potted_plant_02/potted_plant_02_1k.blend", "potted_plant_02_pot")
LEAVES = load_ph("potted_plant_02/potted_plant_02_1k.blend", "potted_plant_02_leaves")
for o in (CHAIR, TABLE, CLOTH, TRUNK, POT, LEAVES):
    for p in o.data.polygons: p.use_smooth = True
    soften(o, rough_min=0.4)
# origin of each source at its bottom centre
for o in (CHAIR, TABLE, CLOTH, TRUNK, POT, LEAVES):
    vs = [v.co for v in o.data.vertices]
    mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
    o["bb_min"] = mn; o["bb_max"] = mx
def bottom_shift(o):
    mn = Vector(o["bb_min"]); mx = Vector(o["bb_max"]); return Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
for o in (CHAIR, TABLE, TRUNK):
    s = bottom_shift(o); o.data.transform(Matrix.Translation(-s))
# cloth keeps the table's frame
CLOTH.data.transform(Matrix.Translation(-Vector((0, 0, 0)) - bottom_shift(TABLE) + Vector((0, 0, 0))))
s = bottom_shift(POT); POT.data.transform(Matrix.Translation(-s)); LEAVES.data.transform(Matrix.Translation(-s))
TABLE_S = (0.66, 0.66, 0.95)        # 1.35 x 0.76 m, 0.75 m tall
print("TABLE top z", round(TABLE["bb_max"][2] - TABLE["bb_min"][2], 3), "* 0.95")

# ================================================================== the restaurant (built twice: A now, B memory)
TABLES = [(-3.2, 1.7), (-3.2, 4.6), (3.0, 1.7), (3.0, 4.6), (-0.6, 5.6)]
OWNER_XY = (0.3, 2.9)
def restaurant(ox, tag, coll, dry):
    o_ = Vector((ox, 0, 0)); R = {}
    inner = o_ + Vector((0, 3.5, 1.5))
    mats = (M_WALL_IN, M_BRICK, M_CAP)
    # front wall (street): door x -1.2..1.2 (0..2.6), windows x -4.4..-2.0 and 2.0..4.4 (0.9..2.8)
    R["front"] = wall(tag + "_WallFront", ox - 5.3, ox + 5.3, -0.3, 0.0, 0.0, 3.9,
                      [(ox - 1.2, ox + 1.2, 0.0, 2.6), (ox - 4.4, ox - 2.0, 0.9, 2.8), (ox + 2.0, ox + 4.4, 0.9, 2.8)], 'x', mats, coll, inner)
    R["back"] = wall(tag + "_WallBack", ox - 5.3, ox + 5.3, 7.0, 7.3, 0.0, 3.9, [(ox + 2.5, ox + 3.6, 0.0, 2.3)], 'x', mats, coll, inner)
    R["west"] = wall(tag + "_WallWest", ox - 5.3, ox - 5.0, -0.3, 7.3, 0.0, 3.9, [(1.0, 3.0, 0.9, 2.8), (4.2, 6.2, 0.9, 2.8)], 'y', mats, coll, inner)
    R["east"] = wall(tag + "_WallEast", ox + 5.0, ox + 5.3, -0.3, 7.3, 0.0, 3.9, [(3.0, 5.2, 1.3, 2.9), (5.6, 6.7, 1.3, 2.9), (0.6, 2.4, 1.3, 2.9)], 'y', mats, coll, inner)
    R["floor"] = to_col(box(tag + "_Floor", (10.0, 7.0, 0.1), (ox, 3.5, -0.05), M_FLOOR, bevel=0), coll)
    R["ceil"] = to_col(box(tag + "_Ceiling", (10.6, 7.6, 0.25), (ox, 3.5, 3.52), M_CEIL, bevel=0), coll)
    R["roof"] = to_col(box(tag + "_Roof", (10.8, 7.8, 0.2), (ox, 3.5, 3.95), M_TRIM, bevel=0.02), coll)
    beams = [box(tag + "_Beam", (10.0, 0.22, 0.26), (ox, y, 3.27), M_BEAM, bevel=0.01) for y in (1.0, 2.75, 4.5, 6.25)]
    R["beams"] = to_col(join(beams, tag + "_Beams"), coll)
    # teal wainscot panelling (inside, 0..1.0 m) along the side and back walls
    wp = [box(tag + "_W", (10.0, 0.04, 1.0), (ox, 6.98, 0.5), M_WAINS, bevel=0.005),
          box(tag + "_W", (0.04, 7.0, 1.0), (ox - 4.98, 3.5, 0.5), M_WAINS, bevel=0.005),
          box(tag + "_W", (0.04, 7.0, 1.0), (ox + 4.98, 3.5, 0.5), M_WAINS, bevel=0.005)]
    R["wains"] = to_col(join(wp, tag + "_Wainscot"), coll)
    R["wainsf"] = to_col(join([box(tag + "_Wf", (3.4, 0.04, 0.85), (ox + sx * 3.1, 0.02, 0.425), M_WAINS, bevel=0.005) for sx in (-1, 1)], tag + "_WainscotFront"), coll)
    # windows
    wins = []
    wins += window(tag + "_WinF1", ox - 4.4, ox - 2.0, 0.9, 2.8, 'x', -0.15, coll)
    wins += window(tag + "_WinF2", ox + 2.0, ox + 4.4, 0.9, 2.8, 'x', -0.15, coll)
    wins += window(tag + "_WinW1", 1.0, 3.0, 0.9, 2.8, 'y', ox - 5.15, coll)
    wins += window(tag + "_WinW2", 4.2, 6.2, 0.9, 2.8, 'y', ox - 5.15, coll)
    wins += window(tag + "_WinE0", 0.6, 2.4, 1.3, 2.9, 'y', ox + 5.15, coll)
    wins += window(tag + "_WinE2", 5.6, 6.7, 1.3, 2.9, 'y', ox + 5.15, coll)
    # the open east window: frame only, two casements swung OUT (hinged at the jambs), no glass in the opening
    wins += window(tag + "_WinEOpen", 3.0, 5.2, 1.3, 2.9, 'y', ox + 5.15, coll, glass=False, mull=0)
    R["wins"] = wins
    # front double door (two leaves, glass + frame), hinged at the jambs; 02_animate opens them
    doors = []
    for k, (xh, sgn) in enumerate(((-1.2, 1), (1.2, -1))):
        fr = box(tag + "_DoorFrame%d" % k, (1.2, 0.06, 2.55), (0, 0, 0), M_DOOR, bevel=0.01)
        gp = box(tag + "_DoorPanel%d" % k, (0.8, 0.075, 1.4), (0, 0, 0), M_COUNTER, bevel=0.01)
        hd = cyl(tag + "_DoorHandle%d" % k, 0.015, 0.35, (0, 0, 0), M_STEEL)
        for ob, off in ((fr, Vector((sgn * 0.6, 0, 1.28))), (gp, Vector((sgn * 0.6, 0, 1.55))), (hd, Vector((sgn * 1.05, -0.06, 1.1)))):
            ob.data.transform(Matrix.Translation(off))
        # glass hole: a cut in the leaf, faked by the glass pane being slightly thicker than the leaf
        d = join([fr, gp, hd], tag + "_Door%d" % k); d.location = (ox + xh, -0.1, 0.0); to_col(d, coll); doors.append(d)
    R["doors"] = doors
    # kitchen door (back right), slightly open, dark kitchen beyond
    kd = box(tag + "_KitchenDoor", (1.05, 0.05, 2.25), (0, 0, 0), M_COUNTER, bevel=0.01)
    kd.data.transform(Matrix.Translation(Vector((0.525, 0, 1.125)))); kd.location = (ox + 2.52, 7.1, 0.0)
    kd.rotation_euler = (0, 0, math.radians(-25 if tag == "A" else 100)); to_col(kd, coll)
    if tag == "B":   # the kitchen behind the door: floor, side walls, ceiling (he watches from this doorway in the memory)
        km = mat("M_Kitchen", (0.75, 0.70, 0.62), rough=0.5)
        for nm_, sz_, loc_ in (("KFloor", (2.2, 1.3, 0.1), (ox + 3.05, 7.85, -0.05)), ("KWallL", (0.1, 1.3, 2.6), (ox + 2.0, 7.85, 1.3)),
                               ("KWallR", (0.1, 1.3, 2.6), (ox + 4.1, 7.85, 1.3)), ("KCeil", (2.2, 1.3, 0.1), (ox + 3.05, 7.85, 2.6))):
            to_col(box(tag + "_" + nm_, sz_, loc_, km if nm_ != "KFloor" else M_FLOOR, bevel=0), coll)
    kback = to_col(box(tag + "_KitchenBeyond", (2.0, 0.1, 2.6), (ox + 3.0, 8.4, 1.3), mat("M_Kitchen", (0.75, 0.70, 0.62), rough=0.5), bevel=0), coll)
    # bar counter (back wall, left of the kitchen door)
    ctr = [box(tag + "_Ctr", (5.0, 0.7, 1.05), (ox - 1.3, 6.45, 0.525), M_COUNTER, bevel=0.02),
           box(tag + "_CtrTop", (5.2, 0.85, 0.06), (ox - 1.3, 6.42, 1.08), M_TOP, bevel=0.01)]
    for k in range(8):
        ctr.append(box(tag + "_CtrPanel", (0.5, 0.03, 0.75), (ox - 3.5 + k * 0.63, 6.09, 0.52), M_BEAM, bevel=0.01))
    R["counter"] = to_col(join(ctr, tag + "_Counter"), coll)
    # back shelves with jars and bottles (lathe profiles)
    sh = [box(tag + "_Shelf", (4.6, 0.3, 0.04), (ox - 1.3, 6.85, z), M_BEAM, bevel=0.005) for z in (1.75, 2.25)]
    R["shelf"] = to_col(join(sh, tag + "_Shelves"), coll)
    bottles = []
    cols_ = [(0.05, 0.4, 0.1), (0.6, 0.05, 0.03), (0.9, 0.6, 0.05), (0.05, 0.15, 0.6), (0.4, 0.05, 0.4)]
    for z in (1.77, 2.27):
        for k in range(11):
            x = ox - 3.4 + k * 0.42 + random.uniform(-0.05, 0.05)
            bt = bottle(tag + "_Bottle", (x, 6.85, z), mat("M_Bottle%d" % (k % 5), cols_[k % 5], rough=0.15)) if 'bottle' in globals() else None
            if bt: bottles.append(bt)
    R["bottles"] = bottles
    # tables + chairs
    R["tables"] = []; R["chairs"] = []; R["cloths"] = []
    for i, (tx, ty) in enumerate(TABLES):
        t = place_copy(TABLE, "%s_Table%d" % (tag, i), (ox + tx, ty, 0.0), math.radians(90 if i == 4 else 0), TABLE_S, coll)
        R["tables"].append(t)
        if dry:
            cl = place_copy(CLOTH, "%s_Cloth%d" % (tag, i), (ox + tx, ty, 0.0), math.radians(90 if i == 4 else 0), TABLE_S, coll)
            R["cloths"].append(cl)
        rz = math.radians(90 if i == 4 else 0)
        for k, (dx, dy, yaw) in enumerate(((-0.35, -0.62, 0), (0.35, -0.62, 0), (-0.35, 0.62, 180), (0.35, 0.62, 180))):
            v = Matrix.Rotation(rz, 3, 'Z') @ Vector((dx, dy, 0))
            c = place_copy(CHAIR, "%s_Chair%d_%d" % (tag, i, k), (ox + tx + v.x, ty + v.y, 0.0), rz + math.radians(yaw + random.uniform(-6, 6)), (1, 1, 1), coll)
            R["chairs"].append(c)
    # lamps + bulbs
    R["lamps"] = []; R["bulbs"] = []
    for i, (lx, ly) in enumerate([(-3.2, 1.7), (-3.2, 4.6), (3.0, 1.7), (3.0, 4.6), (-0.6, 5.6), (0.3, 2.2)]):
        l = lathe("%s_Lamp%d" % (tag, i), [(0.0, 0.25), (0.03, 0.25), (0.045, 0.2), (0.07, 0.12), (0.19, 0.0), (0.2, -0.015), (0.185, -0.012), (0.06, 0.11), (0.0, 0.13)], M_SHADE)
        l.location = (ox + lx, ly, 2.45); to_col(l, coll); R["lamps"].append(l)
        cord = cyl("%s_Cord%d" % (tag, i), 0.006, 0.75, (ox + lx, ly, 3.07), M_FRAME, verts=8); to_col(cord, coll)
        b = bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, location=(ox + lx, ly, 2.5)); bo = bpy.context.active_object
        bo.name = "%s_Bulb%d" % (tag, i); bo.data.materials.append(M_BULB); bpy.ops.object.shade_smooth(); to_col(bo, coll); R["bulbs"].append(bo)
    # plants in the corners
    R["plants"] = []
    for i, (px, py) in enumerate([(-4.5, 0.5), (4.5, 0.5), (-4.5, 6.4)]):
        p1 = place_copy(POT, "%s_Pot%d" % (tag, i), (ox + px, py, 0.0), random.uniform(0, 6), (1.4, 1.4, 1.4), coll)
        p2 = place_copy(LEAVES, "%s_Leaves%d" % (tag, i), (ox + px, py, 0.0), p1.rotation_euler.z, (1.4, 1.4, 1.4), coll)
        R["plants"] += [p1, p2]
    # facade: awnings over the front windows, sign board above the right window, wall lamps
    for sx in (-1, 1):
        aw = box(tag + "_Awning", (2.7, 1.1, 0.04), (ox + sx * 3.2, -0.75, 3.05), M_AWN, bevel=0.01, rot=(math.radians(-22), 0, 0))
        to_col(aw, coll)
    R["sign"] = to_col(box(tag + "_SignBoard", (3.8, 0.14, 1.75), (ox + 2.6, -0.42, 4.75), M_SIGN, bevel=0.03), coll)
    R["signpost"] = to_col(join([box(tag + "_SP", (0.08, 0.08, 1.0), (ox + 2.6 + dx, -0.36, 3.95), M_FRAME, bevel=0.005) for dx in (-1.4, 1.4)], tag + "_SignPosts"), coll)
    return R

def bottle(name, loc, m):
    prof = [(0.0, 0.0), (0.035, 0.0), (0.037, 0.01), (0.037, 0.17), (0.028, 0.21), (0.013, 0.24), (0.012, 0.30), (0.0, 0.30)]
    bm = bmesh.new(); seg = 14; rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc
    me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o

RA = restaurant(0.0, "A", C_A, dry=False)
RB = restaurant(BX, "B", C_B, dry=True)
for R_ in (RA, RB):
    for b in R_["bottles"]: to_col(b, C_A if R_ is RA else C_B)
# the logo on both sign boards (white logo, flat on the board's street face)
def logo_plane(name, board, coll, w=3.0):
    img = bpy.data.images.load(LOGO_W); img.name = "DaKrasFilms_logo_white"
    m = bpy.data.materials.new("M_Logo"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
    nt.links.new(tx.outputs["Color"], p.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Emission Color"].default_value = (1, 1, 1, 1); nt.links.new(tx.outputs["Alpha"], p.inputs["Emission Strength"])
    p.inputs["Roughness"].default_value = 0.5
    h = w * 414 / 967
    vs = [board.matrix_world @ v.co for v in board.data.vertices]
    cen = Vector([(min(v[i] for v in vs) + max(v[i] for v in vs)) / 2 for i in range(3)]); front = min(v.y for v in vs)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(cen.x, front - 0.006, cen.z), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m); return to_col(o, coll)
LOGO_A = logo_plane("A_Logo", RA["sign"], C_A, w=3.4)
LOGO_B = logo_plane("B_Logo", RB["sign"], C_B, w=3.4)

# ================================================================== outside A: street, patio, river banks, far bank
def ground(name, x0, x1, y0, y1, z, m, coll, sub=0):
    o = box(name, (x1 - x0, y1 - y0, 0.2), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.1), m, bevel=0); return to_col(o, coll)
STREET_F = ground("OUT_StreetFront", -40, 6.6, -40, -0.3, -0.2, M_STREET, C_OUT)       # hidden for the section
STREET_W = ground("OUT_StreetWest", -40, -5.3, -0.3, 40, -0.2, M_PAVE, C_OUT)
STREET_N = ground("OUT_StreetBack", -5.3, 6.6, 7.3, 40, -0.2, M_PAVE, C_OUT)
PATIO = ground("OUT_Patio", 5.3, 6.6, -0.3, 7.3, -0.2, M_PAVE, C_OUT)
BED = ground("OUT_RiverBed", 6.6, 60, -60, 60, -2.0, M_SOIL, C_OUT)
# patio wall along the river bank
pw = to_col(box("OUT_BankWall", (0.3, 40.3, 0.45), (6.75, 19.85, 0.025), M_TRIM, bevel=0.02), C_OUT)
pwf = to_col(box("OUT_BankWallFront", (0.3, 39.7, 0.45), (6.75, -20.15, 0.025), M_TRIM, bevel=0.02), C_OUT)
# far bank: a green slope with trees as cones-of-foliage replaced by trunk copies + leaf clusters (kept far)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=120, size=1, location=(50, 0, 0))
fb = bpy.context.active_object; fb.name = "OUT_FarBank"; fb.scale = (60, 160, 1); bpy.ops.object.transform_apply(scale=True)
for v in fb.data.vertices:
    x = v.co.x + 50
    v.co.z = -2.0 + min(3.2, max(0.0, (x - 20.5)) * 0.9) + min(2.5, max(0.0, x - 32) * 0.25) + 0.6 * math.sin(v.co.y * 0.09 + x * 0.05) * min(1, max(0, (x - 30) / 8))
fb.data.materials.append(M_GRASS); bpy.ops.object.shade_smooth(); to_col(fb, C_OUT)
# neighbouring buildings across the street (simple brick blocks with windows, far, for depth)
for i, (x, w_, h_, c_) in enumerate([(-14, 7, 6, (0.75, 0.55, 0.12)), (-22, 6, 8, (0.15, 0.35, 0.55)), (-30, 7, 5, (0.55, 0.20, 0.35))]):
    nb = to_col(box("OUT_House%d" % i, (w_, 8, h_), (x, 3.5, h_ / 2 - 0.2), mat("M_House%d" % i, c_, rough=0.7), bevel=0.05), C_OUT)
    for k in range(int(w_ // 2)):
        for zz in range(1, int(h_ // 2.5) + 1):
            to_col(box("OUT_HouseWin", (1.0, 0.1, 1.2), (x - w_ / 2 + 1.2 + k * 2.0, -0.55, zz * 2.4 - 0.6), M_FRAME, bevel=0.01), C_OUT)

BG_COLS = [(0.75, 0.55, 0.12), (0.15, 0.35, 0.55), (0.55, 0.20, 0.35), (0.85, 0.85, 0.80), (0.20, 0.45, 0.30), (0.70, 0.35, 0.15)]
for i, x in enumerate(range(-36, 8, 8)):
    for y0, face in ((14.0, -1), (-16.0, 1)):
        h_ = 5 + (i * 7 % 5); c_ = BG_COLS[(i + (0 if y0 > 0 else 3)) % len(BG_COLS)]
        nb = to_col(box("OUT_Block", (7.0, 7.0, h_), (x, y0 + 3.5 * (-face), h_ / 2 - 0.2), mat("M_Blk%d_%d" % (i, y0 > 0), c_, rough=0.7), bevel=0.05), C_OUT)
        for k in range(3):
            for zz in range(1, int(h_ // 2.5) + 1):
                to_col(box("OUT_BlockWin", (1.1, 0.12, 1.3), (x - 2.3 + k * 2.3, y0 + 0.02 * face, zz * 2.4 - 0.6), M_FRAME, bevel=0.01), C_OUT)
# trees on the far bank (Poly Haven fir trees, linked copies)
FIR = None
for i, y in enumerate(range(-50, 56, 9)):
    h_ = 4.5 + (i * 5 % 4); c_ = BG_COLS[(i + 1) % len(BG_COLS)]
    to_col(box("OUT_FarHouse%d" % i, (6.0, 6.5, h_), (29.5, y, 1.2 + h_ / 2), mat("M_FarH%d" % i, c_, rough=0.7), bevel=0.05), C_OUT)
    to_col(box("OUT_FarRoof%d" % i, (6.4, 6.9, 0.3), (29.5, y, 1.2 + h_ + 0.15), M_TRIM, bevel=0.03), C_OUT)
    for k in range(3):
        for zz in range(1, int(h_ // 2.2) + 1):
            to_col(box("OUT_FarWin", (0.12, 1.0, 1.2), (26.47, y - 2.0 + k * 2.0, 1.2 + zz * 2.1 - 0.5), M_FRAME, bevel=0.01), C_OUT)
if FIR:
    vs = [v.co for v in FIR.data.vertices]; mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
    FIR.data.transform(Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)))); sh = 9.0 / (mx.z - mn.z)
    for i in range(26):
        x = random.uniform(25, 42); y = random.uniform(-60, 60)
        z = -2.0 + min(3.2, max(0.0, (x - 20.5)) * 0.9) + max(0.0, x - 32) * 0.45 - 0.3
        place_copy(FIR, "OUT_Tree%d" % i, (x, y, z), random.uniform(0, 6), (sh * random.uniform(0.8, 1.2),) * 3, C_OUT)
    FIR_SRC = FIR

# ================================================================== water
# A inside (clean, rising) : grid exactly the room
W_IN = water_obj("A_WaterIn", (0.0, 3.5, 0.0), (10.0, 7.0), 0.06, M_WATER_A, C_A, Level=0.50, Amp=0.07, Scale=1.3, Flow=(0.4, 0.2, 0.0))
M_VOL = bpy.data.materials.new("M_WaterVolume"); M_VOL.use_nodes = True; nt_ = M_VOL.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
tr_ = nt_.nodes.new("ShaderNodeBsdfTransparent"); va_ = nt_.nodes.new("ShaderNodeVolumeAbsorption")
va_.inputs["Color"].default_value = (0.25, 0.78, 0.85, 1); va_.inputs["Density"].default_value = 0.9
nt_.links.new(tr_.outputs[0], nt_.nodes["Material Output"].inputs["Surface"]); nt_.links.new(va_.outputs[0], nt_.nodes["Material Output"].inputs["Volume"])
VOL = to_col(box("A_WaterVolume", (9.96, 6.96, 1.0), (0, 3.5, 0.5), M_VOL, bevel=0), C_A)
VOL.data.transform(Matrix.Translation(Vector((0, 0, 0.5)))); VOL.location.z = 0.0
# A outside flood + river (brown): big grid around the building, hole = footprint
W_OUT = water_obj("OUT_Flood", (-3.0, 0.0, -0.2), (52.0, 120.0), 0.2, M_MUD, C_OUT, Level=1.2, Amp=0.10, Scale=0.3,
                  Flow=(0.0, -4.0, 0.0), AmpRiver=0.9, RiverX=10.5, HoleMin=(-2.31, -0.31, -9), HoleMax=(8.31, 7.31, 9))
# B surge: from the street into the room
W_B = water_obj("B_Surge", (BX, 0.0, 0.0), (10.0, 31.5), 0.08, M_MUD_B, C_B, Level=0.0, Front=-12.0, FrontWidth=1.4, Amp=0.30, Scale=0.9,
                Flow=(0.0, 2.5, 0.0), Lip=0.0)
W_B.location.y = -7.25         # grid spans y -23..8.5 (world): the room and the kitchen doorway
# B street in front
STREET_B = ground("B_Street", BX - 12, BX + 12, -25, -0.3, -0.2, M_STREET, C_B)
# section faces (shown only for the cross-section): clean water box front face, brown water faces, soil block
def quad(name, x0, x1, y, z0, z1, m, coll):
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = name; o.scale = (x1 - x0, z1 - z0, 1); bpy.ops.object.transform_apply(scale=True)
    # origin at the bottom so scale_z keys the height
    o.data.transform(Matrix.Translation(Vector((0, 0, (z1 - z0) / 2)))); o.location.z = z0
    o.data.materials.append(m); return to_col(o, coll)
SEC_IN = quad("SEC_WaterInFace", -5.0, 5.0, 0.0, 0.0, 1.0, M_SECW, C_SEC)
SEC_E = quad("SEC_FloodFaceEast", 5.3, 23.0, -0.3, -0.2, 1.0, M_SECM, C_SEC)
SEC_W = quad("SEC_FloodFaceWest", -29.0, -5.3, -0.3, -0.2, 1.0, M_SECM, C_SEC)
for q_ in (SEC_E, SEC_W): q_.location.z = -0.2
SOIL = to_col(box("SEC_Soil", (80.0, 1.0, 8.0), (0, -0.8, -4.2), M_STRATA, bevel=0), C_SEC)
RIVERCUT = to_col(box("SEC_RiverBedCut", (53.4, 0.3, 1.8), (33.3, -0.45, -1.1), M_STRATA, bevel=0), C_SEC)
# pressure arrows (diagram): blue inside pushing OUT at both side walls, orange outside pushing IN
def arrow(name, L_, r, m):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r, radius2=r, depth=L_ * 0.68,
                          matrix=Matrix.Translation((0, 0, L_ * 0.34)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r * 2.4, radius2=0.0, depth=L_ * 0.32,
                          matrix=Matrix.Translation((0, 0, L_ * 0.68 + L_ * 0.16)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_SEC.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
ARROWS = []
for side in (1, -1):
    for k, z in enumerate((0.22, 0.62)):
        a_in = arrow("SEC_ArrIn_%s%d" % ("E" if side > 0 else "W", k), 1.8, 0.085, M_ARR_B)
        a_in.location = (side * 3.25, -0.45, z); a_in.rotation_euler = (0, math.radians(90 * side), 0); ARROWS.append(("in", side, a_in))
        a_out = arrow("SEC_ArrOut_%s%d" % ("E" if side > 0 else "W", k), 1.8, 0.085, M_ARR_O)
        a_out.location = (side * 7.25, -0.55, z); a_out.rotation_euler = (0, math.radians(-90 * side), 0); ARROWS.append(("out", side, a_out))

# ================================================================== props: pistol nozzle + hose, pump, logs, debris
def lathe(name, prof, m, seg=24, axis='Z'):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
# pistol nozzle: barrel along +Y (local), grip handle down (-Z) and slightly back; origin = grip centre
barrel = lathe("NZ_Barrel", [(0.0, 0.0), (0.022, 0.0), (0.024, 0.02), (0.021, 0.12), (0.016, 0.17), (0.019, 0.18), (0.019, 0.20), (0.012, 0.205), (0.0, 0.205)], M_NOZ)
barrel.rotation_euler = (math.radians(-90), 0, 0); barrel.location = (0, -0.04, 0.075)
bpy.ops.object.select_all(action='DESELECT'); barrel.select_set(True); bpy.context.view_layer.objects.active = barrel
bpy.ops.object.transform_apply(location=True, rotation=True)
tip = lathe("NZ_Tip", [(0.0, 0.0), (0.0195, 0.0), (0.0195, 0.03), (0.010, 0.04), (0.0, 0.04)], M_STEEL)
tip.rotation_euler = (math.radians(-90), 0, 0); tip.location = (0, 0.165, 0.075)
bpy.ops.object.select_all(action='DESELECT'); tip.select_set(True); bpy.context.view_layer.objects.active = tip
bpy.ops.object.transform_apply(location=True, rotation=True)
grip = lathe("NZ_Grip", [(0.0, -0.075), (0.017, -0.075), (0.019, -0.065), (0.018, 0.0), (0.019, 0.06), (0.0, 0.065)], M_HOSE)
grip.scale = (1.0, 1.35, 1.0); grip.rotation_euler = (math.radians(-12), 0, 0)
bpy.ops.object.select_all(action='DESELECT'); grip.select_set(True); bpy.context.view_layer.objects.active = grip
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
trig = box("NZ_Trigger", (0.014, 0.012, 0.085), (0, 0.035, 0.005), M_STEEL, bevel=0.003, rot=(math.radians(-20), 0, 0))
coup = lathe("NZ_Coupling", [(0.0, -0.11), (0.021, -0.11), (0.021, -0.072), (0.0, -0.072)], M_STEEL)
NOZZLE = join([barrel, tip, grip, trig, coup], "PR_Nozzle"); to_col(NOZZLE, C_PROP)
# grip proxy (a straight cylinder on the handle axis, used only to solve the wrap grip; deleted at packaging)
GP = cyl("GP_NozzleGrip", 0.021, 0.12, (0, 0, 0), M_STEEL, rot=(math.radians(-12), 0, 0), verts=16); GP.parent = NOZZLE; to_col(GP, C_PROP)
GP.hide_render = True
# hose: a bezier curve; point 0 hooked to the nozzle coupling (02_animate adds the hook)
cu = bpy.data.curves.new("PR_Hose", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.021; cu.bevel_resolution = 4; cu.resolution_u = 16
sp = cu.splines.new('BEZIER'); sp.bezier_points.add(5)
HOSE = bpy.data.objects.new("PR_Hose", cu); C_PROP.objects.link(HOSE); cu.materials.append(M_HOSE)
# pump (CC-BY), on the east patio for the drain beat; dims 0.79 x 0.42 x 0.56 m like a real 3" motor pump
PUMP = imp(os.path.join(AS, "glb/pump.glb"), "PR_Pump", target_dim=0.80, axis=0); to_col(PUMP, C_OUT); soften(PUMP, rough_min=0.35)
PUMP.location = (6.0, 1.2, -0.2); PUMP.rotation_euler = (0, 0, math.radians(90))
# logs (Poly Haven trunk) riding the river, branches
LOGS = []
for i in range(5):
    lg = place_copy(TRUNK, "OUT_Log%d" % i, (14 + i * 3.0, 30 - i * 14, 0.8), random.uniform(0, 6), (0.75, 0.55, 0.55), C_OUT); LOGS.append(lg)
LOGS_B = []
for i in range(3):
    lg = place_copy(TRUNK, "B_Log%d" % i, (BX - 2 + i * 2.0, -8 - i * 1.5, 0.2), random.uniform(0, 6), (0.45, 0.32, 0.32), C_B); LOGS_B.append(lg)
def branch(name, loc, coll, s=1.0):
    parts = [cyl(name + "_s", 0.03 * s, 1.4 * s, (0, 0, 0), M_BARK, rot=(0, math.radians(90), 0), verts=8)]
    for k in range(3):
        b = cyl(name + "_t", 0.015 * s, 0.5 * s, (0, 0, 0), M_BARK, rot=(0, math.radians(90), math.radians(35 * (1 if k % 2 else -1))), verts=6)
        b.location = (-0.4 * s + k * 0.35 * s, 0.12 * s * (1 if k % 2 else -1), 0); parts.append(b)
    o = join(parts, name); o.location = loc; return to_col(o, coll)
DEBRIS_B = [branch("B_Branch%d" % i, (BX - 3 + i * 1.7, -10 - i, 0.3), C_B, s=0.8 + 0.2 * (i % 2)) for i in range(4)]
DEBRIS_A = [branch("OUT_Branch%d" % i, (12 + i * 2.5, 20 - i * 9, 1.0), C_OUT, s=1.2) for i in range(5)]
# spray: a jet tube (curve, keyed in 02) and splash crown droplets (particles off: hand-keyed droplet objects)
M_JET = mat("M_Jet", (0.88, 0.97, 1.0), rough=0.15, emit=((0.75, 0.92, 1.0), 0.6))
M_JET.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.35
for k in range(3):
    jcu = bpy.data.curves.new("FX_Jet%d" % k, 'CURVE'); jcu.dimensions = '3D'; jcu.bevel_depth = 0.011 - 0.003 * k; jcu.bevel_resolution = 3
    jsp = jcu.splines.new('BEZIER'); jsp.bezier_points.add(2)
    JET = bpy.data.objects.new("FX_Jet%d" % k, jcu); C_PROP.objects.link(JET); jcu.materials.append(M_JET)
M_FOAM = mat("M_Foam", (0.95, 0.98, 1.0), rough=0.3, emit=((0.8, 0.9, 1.0), 0.15))
M_FOAM.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.7
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.17, fill_type='TRIFAN', location=(0, 0, -5))
FOAM = bpy.context.active_object; FOAM.name = "FX_Foam"; FOAM.data.materials.append(M_FOAM)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode='OBJECT')
for v in FOAM.data.vertices:
    r_ = v.co.length; v.co.z = 0.06 * max(0, 1 - r_ / 0.17) * (0.6 + 0.4 * math.sin(v.co.x * 60) * math.cos(v.co.y * 57))
tx_ = bpy.data.textures.new("FoamEdge", 'CLOUDS'); tx_.noise_scale = 0.08
dm_ = FOAM.modifiers.new("ragged", 'DISPLACE'); dm_.texture = tx_; dm_.strength = 0.06; dm_.direction = 'Z'
bpy.ops.object.shade_smooth(); to_col(FOAM, C_PROP)
DROPS = []
for i in range(40):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.006, 0.014), location=(0, 0, -5))
    d = bpy.context.active_object; d.name = "FX_Drop%d" % i; d.data.materials.append(M_SPRAY); bpy.ops.object.shade_smooth()
    to_col(d, C_PROP); DROPS.append(d)

# ================================================================== look + fast render settings
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception:
    try: sc.view_settings.look = 'Punchy'
    except Exception: pass
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8; cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1; cy.texture_limit_render = '2048'
# world: bright sky gradient (cyan top -> near white horizon) + soft cloud noise
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes
bg = N["Background"]; bg.inputs["Strength"].default_value = 1.0
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.62, 0.85, 1.0, 1)
cr.color_ramp.elements[1].position = 0.45; cr.color_ramp.elements[1].color = (0.05, 0.36, 0.92, 1)
nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 4.0
nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
cl = N.new("ShaderNodeMapRange"); cl.inputs["From Min"].default_value = 0.56; cl.inputs["From Max"].default_value = 0.78
nt.links.new(nz.outputs["Fac"], cl.inputs["Value"])
mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["B"].default_value = (1.0, 1.0, 1.0, 1)
zr = N.new("ShaderNodeMapRange"); zr.inputs["From Min"].default_value = 0.02; zr.inputs["From Max"].default_value = 0.3
nt.links.new(sep.outputs["Z"], zr.inputs["Value"]); mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'
nt.links.new(cl.outputs["Result"], mm.inputs[0]); nt.links.new(zr.outputs["Result"], mm.inputs[1])
nt.links.new(mm.outputs[0], mx.inputs["Factor"]); nt.links.new(cr.outputs["Color"], mx.inputs["A"])
nt.links.new(mx.outputs["Result"], bg.inputs["Color"])
# lights: sun (outside + through windows), interior area fills, ceiling bulbs as point lights (keyed in 02)
sun = bpy.data.lights.new("SUN", 'SUN'); sun.energy = 3.2; sun.color = (1.0, 0.95, 0.85); sun.angle = math.radians(3)
so_ = bpy.data.objects.new("SUN", sun); sc.collection.objects.link(so_); so_.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
def area(name, loc, power, size, col_, target, coll, shape='RECTANGLE', sy=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col_; ld.shape = shape
    if sy: ld.size_y = sy
    o = bpy.data.objects.new(name, ld); coll.objects.link(o); o.location = loc
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
for ox, coll in ((0.0, C_A), (BX, C_B)):
    area("%s_Fill" % ("A" if ox == 0 else "B"), (ox, 3.5, 3.05), 750, 8.0, (1.0, 0.90, 0.78), (ox, 3.5, 0.0), coll, sy=5.0)
    area("%s_FrontFill" % ("A" if ox == 0 else "B"), (ox - 2.0, -1.5, 2.2), 380, 4.0, (0.55, 0.80, 1.0), (ox, 3.0, 1.2), coll)
area("A_Rim", (0.3, 4.9, 2.7), 320, 1.2, (0.75, 0.88, 1.0), (0.3, 2.9, 1.55), C_A)
area("A_Key", (-1.6, 0.9, 2.6), 160, 1.0, (1.0, 0.85, 0.65), (0.3, 2.9, 1.5), C_A)
area("B_OwnerKey", (BX + 1.6, 4.6, 2.7), 170, 1.0, (1.0, 0.85, 0.65), (BX + 3.05, 7.45, 1.55), C_B)
area("B_KitchenRim", (BX + 3.05, 8.3, 2.4), 120, 0.8, (0.75, 0.88, 1.0), (BX + 3.05, 7.45, 1.5), C_B)
area("OUT_PatioFill", (7.6, 3.0, 2.6), 350, 2.0, (1.0, 0.95, 0.85), (6.0, 4.1, 0.0), C_OUT)
for R_, coll in ((RA, C_A), (RB, C_B)):
    for b in R_["bulbs"]:
        pl = bpy.data.lights.new(b.name + "L", 'POINT'); pl.energy = 0.0; pl.color = (1.0, 0.78, 0.5); pl.shadow_soft_size = 0.1
        ol = bpy.data.objects.new(b.name + "L", pl); coll.objects.link(ol); ol.location = b.location + Vector((0, 0, -0.12))
# keep the source assets out of the scene (they have no users except copies' data)
for o in (CHAIR, TABLE, CLOTH, TRUNK, POT, LEAVES):
    if o.users == 0: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_OK", OUT)
print("BONES", {n: tuple(round(x, 3) for x in OW.data.bones[n].head_local) for n in ("root", "head", "eye.L", "foot.L", "wrist.L", "wrist.R", "pelvis.L", "upperarm01.L")})
