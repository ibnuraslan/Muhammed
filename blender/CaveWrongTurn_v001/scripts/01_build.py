"""CaveWrongTurn v001 stage A: set, characters, gear, props, lights, look.
blender -b --factory-startup? NO (needs MPFB) :  blender -b --python 01_build.py -- <polyhaven_dir> <out.blend>

ONE world at real scale. The whole cave lies in the vertical plane y=0 (x right, z up, surface at z=0).
The rock is a carved solid cut at y=0 into ROCK_Back (y>0, always visible: its cut face is the cross-section "map")
and ROCK_Front (y<0, only around the crawl passage; visible while the camera is inside the tunnel, B1-B3).
Passages (centre polylines, ring sections h x w):
  SHAFT  entrance shaft x=0, z 0.3 .. -1.7
  MAIN   shaft -> fork F (2.0,-2.75)
  KNOWN  F -> the big chamber at (4.4,-2.0)   ("it would open up": the route he believed in, glows white)
  WRONG  F -> squeeze -> pocket (6.3,-4.7)    (the uncharted branch he actually took, glows red)
  CRACK  pocket floor -> down to z -7.7        (stuck upside down)"""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
PH, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
BRAND = os.path.join(PKG, "..", "assets", "brand")
random.seed(3)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2874
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_SET, C_CHR, C_PROP, C_FX = col("SET"), col("CHARACTERS"), col("PROPS"), col("FX")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)

# ================================================================== passages (shared with 02_animate via scene props)
PASS = {
    # name: [(x, z, h, w), ...]   h = section size in the X-Z plane (perpendicular to the path), w = size along Y
    "SHAFT": [(0.0, 0.6, 1.25, 1.25), (0.0, -0.4, 1.2, 1.2), (0.05, -1.5, 1.15, 1.2)],
    "MAIN":  [(0.0, -1.25, 1.1, 1.2), (0.65, -2.15, 1.0, 1.2), (1.35, -2.6, 0.95, 1.15), (2.0, -2.75, 0.95, 1.15)],
    "KNOWN": [(2.0, -2.75, 0.9, 1.1), (2.8, -2.45, 0.85, 1.05), (3.6, -2.15, 0.9, 1.1)],
    "WRONG": [(2.0, -2.75, 1.1, 1.2), (2.55, -3.25, 1.1, 1.2), (3.3, -3.62, 1.06, 1.18), (4.15, -3.88, 1.02, 1.16),
              (4.95, -4.22, 0.94, 1.1), (5.55, -4.62, 0.9, 1.06), (6.1, -4.95, 0.95, 1.06)],
    "CRACK": [(6.66, -4.9, 0.66, 0.80), (6.72, -5.6, 0.60, 0.78), (6.76, -6.4, 0.56, 0.74), (6.80, -7.2, 0.50, 0.70), (6.82, -7.75, 0.42, 0.6)],
}
CHAMBERS = {"BIG": ((4.45, 0.0, -2.0), (1.15, 1.05, 0.9)), "POCKET": ((5.9, 0.0, -4.55), (1.25, 0.85, 0.9))}
sc["PASS"] = str(PASS); sc["CHAMBERS"] = str(CHAMBERS)

def catmull_pts(pts, n=10):
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i] * 2 - P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1] * 2 - P[i]
        p1, p2 = P[i], P[i + 1]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1]); return out

def tube_mesh(name, pts, ring=28, step=0.06, seed=0.0, rough=0.07, cap_ext=0.3):
    """noisy elliptical sweep around a polyline in the X-Z plane, closed at both ends (a boolean cutter)"""
    raw = catmull_pts([(x, h, z, w) for x, z, h, w in pts], 8)       # (x, h, z, w) lerp in 4D
    path = [(Vector((r[0], 0, r[2])), r[1], r[3]) for r in raw]
    # resample by arc length
    L = [0.0]
    for (p, _, _), (q, _, _) in zip(path, path[1:]): L.append(L[-1] + (q - p).length)
    total = L[-1]; n = max(4, int(total / step)); samp = []
    for k in range(n + 1):
        s = total * k / n; i = max(j for j in range(len(L) - 1) if L[j] <= s) if s < total else len(L) - 2
        u = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = path[i][0].lerp(path[i + 1][0], u); h = path[i][1] + (path[i + 1][1] - path[i][1]) * u; w = path[i][2] + (path[i + 1][2] - path[i][2]) * u
        samp.append((p, h, w))
    # extend the ends a little so caps sit inside neighbouring passages / chambers
    d0 = (samp[1][0] - samp[0][0]).normalized(); d1 = (samp[-1][0] - samp[-2][0]).normalized()
    samp.insert(0, (samp[0][0] - d0 * cap_ext, samp[0][1], samp[0][2])); samp.append((samp[-1][0] + d1 * cap_ext, samp[-1][1], samp[-1][2]))
    bm = bmesh.new(); rings = []
    for k, (p, h, w) in enumerate(samp):
        a_ = max(0, k - 1); b_ = min(len(samp) - 1, k + 1)
        t = (samp[b_][0] - samp[a_][0]).normalized()
        u = Vector((-t.z, 0, t.x))                                     # in-plane normal (up-ish)
        if u.z < 0 or (abs(u.z) < 1e-3 and u.x < 0): u = -u
        v = Vector((0, 1, 0)); rr = []
        for j in range(ring):
            ang = 2 * math.pi * (j + 0.5) / ring
            c_, s_ = math.cos(ang), math.sin(ang)
            # flatter floor: squash the lower half a bit
            hu = h / 2 * (0.82 if s_ < 0 else 1.0)
            base = p + u * (s_ * hu) + v * (c_ * w / 2)
            nz = noise.noise(base * 2.3 + Vector((seed, seed * 0.7, 0))) * rough + noise.noise(base * 6.1 + Vector((0, seed, 3))) * rough * 0.35
            dirn = (u * s_ * hu + v * c_ * w / 2).normalized()
            rr.append(bm.verts.new(base + dirn * nz))
        rings.append(rr)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(ring):
            bm.faces.new((r0[j], r0[(j + 1) % ring], r1[(j + 1) % ring], r1[j]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_SET.objects.link(o); return o

def blob(name, c, r, seed=1.0, rough=0.12):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0, location=c)
    o = bpy.context.active_object; o.name = name
    for v in o.data.vertices:
        d = v.co.normalized(); base = Vector((d.x * r[0], d.y * r[1], d.z * r[2]))
        if d.z < -0.3: base.z *= 0.75                                  # flatter floor
        nz = noise.noise(base * 2.0 + Vector((seed, 0, 0))) * rough
        v.co = base + d * nz
    to_col(o, C_SET); return o

def par(child, parent):
    mw = child.matrix_world.copy(); child.parent = parent; child.matrix_parent_inverse = parent.matrix_world.inverted(); child.matrix_world = mw
def box_obj(name, x0, x1, y0, y1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode='OBJECT')
    to_col(o, C_SET); return o

def boolean(target, cutter):
    m = target.modifiers.new("b_" + cutter.name, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)

# ================================================================== materials
def img(path, noncolor=False):
    im = bpy.data.images.load(path, check_existing=True)
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    return im
def phfile(asset, key):
    d = os.path.join(PH, asset, "textures"); fs_ = [f for f in os.listdir(d) if key in f]
    return os.path.join(d, fs_[0])

def tex_node(nt, image, coords, scale, proj='BOX'):
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs[coords], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = image; t.projection = proj; t.projection_blend = 0.3
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t

def cave_wall_mat():
    """the tunnel walls: warm clay-brown rock (Poly Haven Brown Mud Rocks), saturated, low bump"""
    m = bpy.data.materials.new("M_CaveWall"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    d = tex_node(nt, img(phfile("brown_mud_rocks_01", "diff")), "Object", 1.6)
    r = tex_node(nt, img(phfile("brown_mud_rocks_01", "rough"), True), "Object", 1.6)
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.5; hs.inputs["Value"].default_value = 0.75
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.65
    mx.inputs["B"].default_value = (0.95, 0.55, 0.32, 1)
    nt.links.new(d.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], mx.inputs["A"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.55; mr.inputs["To Max"].default_value = 0.9
    nt.links.new(r.outputs["Color"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(d.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def strata_mat():
    """the cut face: saturated strata bands (terracotta / ochre / sand / plum) warped by noise, with real rock detail (Cliff Side)"""
    m = bpy.data.materials.new("M_Strata"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    wz = nt.nodes.new("ShaderNodeMath"); wz.operation = 'MULTIPLY_ADD'; wz.inputs[1].default_value = 1.4
    nt.links.new(nz.outputs["Fac"], wz.inputs[0]); nt.links.new(sp.outputs["Z"], wz.inputs[2])
    tl = nt.nodes.new("ShaderNodeMath"); tl.operation = 'MULTIPLY_ADD'; tl.inputs[1].default_value = 0.08     # gentle dip along x
    nt.links.new(sp.outputs["X"], tl.inputs[0]); nt.links.new(wz.outputs[0], tl.inputs[2])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'
    sc_ = nt.nodes.new("ShaderNodeMath"); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = 0.36
    nt.links.new(tl.outputs[0], sc_.inputs[0]); nt.links.new(sc_.outputs[0], fr.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
    bands = [(0.0, (0.62, 0.20, 0.07)), (0.17, (0.80, 0.42, 0.12)), (0.30, (0.88, 0.66, 0.36)), (0.45, (0.55, 0.16, 0.10)),
             (0.58, (0.74, 0.32, 0.10)), (0.72, (0.42, 0.13, 0.12)), (0.86, (0.86, 0.55, 0.22))]
    E[0].position, E[0].color = bands[0][0], (*bands[0][1], 1); E[1].position, E[1].color = bands[1][0], (*bands[1][1], 1)
    for pos, c in bands[2:]:
        e = E.new(pos); e.color = (*c, 1)
    nt.links.new(fr.outputs[0], cr.inputs["Fac"])
    rd = tex_node(nt, img(phfile("cliff_side", "diff")), "Object", 0.45)
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0; hs.inputs["Value"].default_value = 1.6
    nt.links.new(rd.outputs["Color"], hs.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.75
    nt.links.new(cr.outputs["Color"], mx.inputs["A"]); nt.links.new(hs.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.8
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.03
    nt.links.new(rd.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

M_WALL = cave_wall_mat(); M_STRATA = strata_mat()

# ================================================================== rock: carve, then split by construction (two boxes)
cutters = []
for i, (nm, pts) in enumerate(PASS.items()):
    t = tube_mesh("CUT_" + nm, pts, seed=i * 3.1, rough=0.03 if nm == "WRONG" else (0.06 if nm == "CRACK" else 0.08))
    t.data.materials.append(M_WALL); cutters.append(t)
for i, (nm, (c, r)) in enumerate(CHAMBERS.items()):
    b = blob("CUT_" + nm, c, r, seed=7 + i); b.data.materials.append(M_WALL); cutters.append(b)
BACK = box_obj("ROCK_Back", -5.0, 12.0, 0.0, 4.5, -16.0, 0.0); BACK.data.materials.append(M_STRATA)
FRONT = box_obj("ROCK_Front", -1.2, 7.6, -2.5, 0.0, -6.2, -0.7); FRONT.data.materials.append(M_STRATA)
CUTALL = cutters[0].copy(); CUTALL.data = cutters[0].data.copy(); CUTALL.name = "CUT_ALL"; C_SET.objects.link(CUTALL)
for c in cutters[1:]:
    m = CUTALL.modifiers.new("u_" + c.name, 'BOOLEAN'); m.operation = 'UNION'; m.object = c; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = CUTALL; bpy.ops.object.modifier_apply(modifier=m.name)
for tgt in (BACK, FRONT):
    n0 = len(tgt.data.polygons); boolean(tgt, CUTALL); print("BOOL", tgt.name, n0, len(tgt.data.polygons))
    bm = bmesh.new(); bm.from_mesh(tgt.data)
    # drop any loose inner shell (only the biggest connected piece is the rock)
    seen = set(); comps = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; comp = []; seen.add(f)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen: seen.add(y); st.append(y)
        comps.append(comp)
    comps.sort(key=len, reverse=True); print("COMPONENTS", tgt.name, [len(c) for c in comps][:6])
    for c in comps[1:]: bmesh.ops.delete(bm, geom=c, context='FACES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(tgt.data); bm.free()
cutters.append(CUTALL)
if os.environ.get("ROCK_ONLY"):
    bpy.ops.wm.save_as_mainfile(filepath=OUT); raise SystemExit
for c in cutters:
    c.hide_render = True; c.hide_viewport = True; c["cutter"] = 1
for o in (BACK, FRONT):
    for p in o.data.polygons: p.use_smooth = True
    o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
print("ROCK", len(BACK.data.polygons), len(FRONT.data.polygons))

# the surface above (back side only) : soil plane + boulders
M_SOIL = bpy.data.materials.new("M_Soil"); M_SOIL.use_nodes = True
_nt = M_SOIL.node_tree; _p = _nt.nodes["Principled BSDF"]
_d = tex_node(_nt, img(phfile("rock_face", "diff")), "Object", 0.5)
_hs = _nt.nodes.new("ShaderNodeHueSaturation"); _hs.inputs["Saturation"].default_value = 1.3; _hs.inputs["Value"].default_value = 2.6
_mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = 'RGBA'; _mx.blend_type = 'MULTIPLY'; _mx.inputs["Factor"].default_value = 0.5; _mx.inputs["B"].default_value = (1.0, 0.72, 0.5, 1)
_nt.links.new(_d.outputs["Color"], _hs.inputs["Color"]); _nt.links.new(_hs.outputs["Color"], _mx.inputs["A"]); _nt.links.new(_mx.outputs["Result"], _p.inputs["Base Color"])
_p.inputs["Roughness"].default_value = 0.85

# ================================================================== entrance: concrete plug (grows in 02), chute, plaque on a boulder
M_CONC = mat("M_Concrete", (0.24, 0.23, 0.22), rough=0.18, coat=0.7)
_nt = M_CONC.node_tree; _p = _nt.nodes["Principled BSDF"]
_nz = _nt.nodes.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 18.0; _nz.inputs["Detail"].default_value = 6.0
_bp = _nt.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.6
_cv = _nt.nodes.new("ShaderNodeValToRGB"); _cv.color_ramp.elements[0].color = (0.16, 0.155, 0.15, 1); _cv.color_ramp.elements[1].color = (0.34, 0.33, 0.31, 1)
_nt.links.new(_nz.outputs["Fac"], _cv.inputs["Fac"])
_vo = _nt.nodes.new("ShaderNodeTexVoronoi"); _vo.inputs["Scale"].default_value = 90.0
_vr = _nt.nodes.new("ShaderNodeValToRGB"); _vr.color_ramp.elements[0].position = 0.0; _vr.color_ramp.elements[0].color = (0.62, 0.58, 0.52, 1)
_vr.color_ramp.elements[1].position = 0.12; _vr.color_ramp.elements[1].color = (0, 0, 0, 1)
_nt.links.new(_vo.outputs["Distance"], _vr.inputs["Fac"])
_ag = _nt.nodes.new("ShaderNodeMix"); _ag.data_type = 'RGBA'; _ag.blend_type = 'ADD'; _ag.inputs["Factor"].default_value = 1.0
_nt.links.new(_cv.outputs["Color"], _ag.inputs["A"]); _nt.links.new(_vr.outputs["Color"], _ag.inputs["B"])
_nt.links.new(_ag.outputs["Result"], _p.inputs["Base Color"])
_nt.links.new(_nz.outputs["Fac"], _bp.inputs["Height"]); _nt.links.new(_bp.outputs["Normal"], _p.inputs["Normal"])
# plug: the shaft cutter re-used as a positive solid, trimmed to y>=0 (the open cross-section) and z in [-1.7, 0]
plug = bpy.data.objects["CUT_SHAFT"].copy(); plug.data = plug.data.copy(); plug.name = "CONCRETE_Plug"; C_SET.objects.link(plug)
plug.hide_render = False; plug.hide_viewport = False
bm = bmesh.new(); bm.from_mesh(plug.data)
for co, no in (((0, 0, 0), (0, 1, 0)), ((0, 0, 0.02), (0, 0, -1)), ((0, 0, -1.25), (0, 0, 1))):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(co), plane_no=Vector(no), clear_inner=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
bm.to_mesh(plug.data); bm.free()
for v in plug.data.vertices: v.co.x *= 0.97; v.co.y *= 0.97          # 1.5% inside the walls (no z-fighting)
plug.data.materials.clear(); plug.data.materials.append(M_CONC)
# origin at the shaft bottom so a z-scale 0..1 fills from the bottom
bot = min(v.co.z for v in plug.data.vertices)
plug.data.transform(Matrix.Translation((0, 0, -bot))); plug.location = (0, 0, bot)
plug.scale = (1, 1, 0.001)
_pt = bpy.data.textures.new("conc_lumps", 'CLOUDS'); _pt.noise_scale = 0.12
_pm = plug.modifiers.new("sub", 'SUBSURF'); _pm.levels = 2; _pm.render_levels = 2
_pd = plug.modifiers.new("lumps", 'DISPLACE'); _pd.texture = _pt; _pd.strength = 0.012; _pd.mid_level = 0.5
# concrete stream (a slightly wobbly column) and the chute it comes from
bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=1.0, location=(0, 0.25, 0.5), vertices=24)
STREAM = bpy.context.active_object; STREAM.name = "CONCRETE_Stream"; STREAM.data.materials.append(M_CONC); to_col(STREAM, C_FX)
for v in STREAM.data.vertices: v.co.x += 0.015 * math.sin(v.co.z * 9); v.co.y += 0.012 * math.cos(v.co.z * 7)
STREAM.data.transform(Matrix.Translation((0, 0, -0.5)))              # origin at the top
M_CHUTE = mat("M_Chute", (0.95, 0.55, 0.02), rough=0.35, metal=0.3)
CH_A, CH_B = Vector((-0.62, 0.5, 0.86)), Vector((-0.06, 0.26, 0.40))
_L = (CH_B - CH_A).length
bm = bmesh.new()
prof = [(-0.16, 0.12), (-0.16, 0.0), (-0.10, -0.05), (0.10, -0.05), (0.16, 0.0), (0.16, 0.12)]     # U section (y, z)
rings_ = []
for xx in (0.0, _L):
    rings_.append([bm.verts.new((xx, py, pz)) for py, pz in prof])
for i in range(len(prof) - 1):
    bm.faces.new((rings_[0][i], rings_[0][i + 1], rings_[1][i + 1], rings_[1][i]))
me = bpy.data.meshes.new("CHUTE"); bm.to_mesh(me); bm.free()
CHUTE = bpy.data.objects.new("CHUTE", me); C_SET.objects.link(CHUTE); CHUTE.data.materials.append(M_CHUTE)
CHUTE.location = CH_A; CHUTE.rotation_mode = 'QUATERNION'; CHUTE.rotation_quaternion = (CH_B - CH_A).to_track_quat('X', 'Z')
so = CHUTE.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.012
bv = CHUTE.modifiers.new("bev", 'BEVEL'); bv.width = 0.004; bv.segments = 2
sc["CHUTE_END"] = list(CH_B)
# the concrete mixer (CC-BY "Cement Mixer" by Victor Hernandez), drum mouth tipped toward the chute
MIX = imp(os.path.join(PH, "..", "models", "mixer.glb"), "MIXER", target_dim=1.35, axis=2, keep=lambda o: o.name != "Cube")
MIX.location = (-1.02, 0.72, 0.0); MIX.rotation_euler = (0, 0, math.radians(sc.get("MIX_YAW", 90.0)))
soften(MIX, rough_min=0.35); to_col(MIX, C_SET)
# ground: a plane on top of the back half (z=0) with a half-disc hole around the shaft
bm = bmesh.new()
res = 0.25; X0, X1, Y0, Y1 = -5.0, 12.0, 0.0, 14.0
nx, ny = int((X1 - X0) / res), int((Y1 - Y0) / res)
grid = [[bm.verts.new((X0 + i * res, Y0 + j * res, 0.008)) for j in range(ny + 1)] for i in range(nx + 1)]
for i in range(nx):
    for j in range(ny):
        q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
        cx = sum(v.co.x for v in q) / 4; cy = sum(v.co.y for v in q) / 4
        if math.hypot(cx, cy) < 0.66: continue
        bm.faces.new(q)
for v in bm.verts:
    rr = math.hypot(v.co.x, v.co.y)
    if rr > 0.75: v.co.z = 0.008 + (0.05 * (1 + noise.noise(Vector((v.co.x * 0.5, v.co.y * 0.5, 1)))) + 0.015 * max(0, v.co.y - 4)) * min(1.0, max(0.0, (v.co.y - 0.15) / 1.0))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
me = bpy.data.meshes.new("GROUND"); bm.to_mesh(me); bm.free()
GROUND = bpy.data.objects.new("GROUND", me); C_SET.objects.link(GROUND); GROUND.data.materials.append(M_SOIL)
for p in GROUND.data.polygons: p.use_smooth = True

# boulders (Poly Haven boulder_01) on the surface + the memorial stone
def append_ph(asset, name, loc, rot_z=0.0, scale=1.0):
    path = [os.path.join(PH, asset, f) for f in os.listdir(os.path.join(PH, asset)) if f.endswith(".blend")][0]
    with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = [n for n in src.objects]
    objs = [o for o in dst.objects if o and o.type == 'MESH']
    root = None
    for o in objs:
        o2 = o if root is None else o.copy()
        C_SET.objects.link(o2); o2.name = name; o2.location = loc; o2.rotation_euler = (0, 0, rot_z); o2.scale = (scale,) * 3
        soften(o2, rough_min=0.5); root = o2; break
    return root
BOULDERS = []
for k, (x, y, rz, s) in enumerate(((2.4, 1.3, 0.4, 1.1), (-2.2, 2.6, 1.3, 1.6), (5.6, 3.5, 2.2, 1.9), (-1.5, 0.9, 2.7, 0.7), (8.5, 2.0, 0.9, 1.3))):
    b = append_ph("boulder_01", "BOULDER_%d" % k, (x, y, -0.05), rz, s); BOULDERS.append(b)
MEM = BOULDERS[0]
# the plaque: a bronze plate with a raised border and illegible engraved lines (no readable text), on the stone's front
M_BRONZE = mat("M_Bronze", (0.62, 0.36, 0.12), rough=0.35, metal=0.9)
M_BRONZE_D = mat("M_BronzeDark", (0.12, 0.07, 0.03), rough=0.5, metal=0.6)
PLQ = box("PLAQUE", (0.46, 0.025, 0.34), (0, 0, 0), M_BRONZE, bevel=0.006)
for k in range(3):
    ln = box("PLAQUE_Line%d" % k, (0.30 - 0.06 * k, 0.006, 0.014), (0, -0.014, -0.04 - k * 0.04), M_BRONZE_D, bevel=0.002)
    ln.parent = PLQ
em_ = cyl("PLAQUE_Emblem", 0.055, 0.008, (0, -0.016, 0.075), M_BRONZE, rot=(math.radians(90), 0, 0), verts=40, bevel=0.003); em_.parent = PLQ
rg_ = bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.006, location=(0, -0.018, 0.075), rotation=(math.radians(90), 0, 0))
rg_ = bpy.context.active_object; rg_.name = "PLAQUE_Ring"; rg_.data.materials.append(M_BRONZE_D); rg_.parent = PLQ
fr_ = box("PLAQUE_Frame", (0.42, 0.006, 0.30), (0, -0.0135, 0), M_BRONZE_D, bevel=0.0)
bm = bmesh.new(); bm.from_mesh(fr_.data)
bmesh.ops.inset_region(bm, faces=[f for f in bm.faces if f.normal.y < -0.9], thickness=0.012)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y < -0.9 and f.calc_area() > 0.05], context='FACES')
bm.to_mesh(fr_.data); bm.free(); fr_.parent = PLQ
for o in [PLQ] + list(PLQ.children): to_col(o, C_SET)
# the memorial stone: an upright rough-cut block beside the shaft; the plaque sits flush on its front face (y = 0.675)
STONE = box("MEM_Stone", (0.78, 0.45, 0.85), (1.55, 0.9, 0.36), mat("M_Stone", (0.55, 0.40, 0.30), rough=0.7), bevel=0.05, segs=3)
STONE.modifiers["bev"].limit_method = 'NONE'
_ss = STONE.modifiers.new("sub", 'SUBSURF'); _ss.levels = 2; _ss.render_levels = 2
_tx = bpy.data.textures.new("stone_n", 'CLOUDS'); _tx.noise_scale = 0.25
_dd = STONE.modifiers.new("disp", 'DISPLACE'); _dd.texture = _tx; _dd.strength = 0.03; _dd.mid_level = 0.5
_sm = mat("M_Stone", (0.55, 0.40, 0.30))
STONE.data.materials.clear(); STONE.data.materials.append(mat("M_Granite", (0.20, 0.21, 0.24), rough=0.55))
PLQ.location = (1.55, 0.9 - 0.225 - 0.045, 0.42)

# ================================================================== characters
def suit_split(cloth, rig, top_mat, bottom_mat):
    names = {b.name for b in rig.data.bones}; i2n = {g.index: g.name for g in cloth.vertex_groups if g.name in names}
    top = ("spine", "clavicle", "upperarm", "lowerarm", "neck", "breast", "pectoral", "shoulder", "wrist")
    vtop = []
    for v in cloth.data.vertices:
        best = (0, None)
        for g in v.groups:
            n = i2n.get(g.group)
            if n and g.weight > best[0]: best = (g.weight, n)
        vtop.append(best[1] is not None and best[1].startswith(top))
    me = cloth.data; me.materials.clear(); me.materials.append(bottom_mat); me.materials.append(top_mat)
    for p in me.polygons:
        p.material_index = 1 if sum(vtop[i] for i in p.vertices) >= len(p.vertices) / 2 else 0
def solid_clothes(rig):
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name for k in ("suit", "shoes")):
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
def hair_tint(rig, mult):
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
            for m in c.data.materials: tint(m, mult)
def finish_char(rig, skin_mult=(0.95, 0.72, 0.55)):
    eye_fix(rig)
    body = [c for c in rig.children if c.type == 'MESH' and c.name.endswith(".body")][0]
    for m in body.data.materials: tint(m, skin_mult)
    for c in rig.children:
        if c.type == 'MESH' and "teeth" in c.name:
            for m in c.data.materials: tint(m, (1.4, 1.35, 1.3))
    solid_clothes(rig)
    for c in rig.children: to_col(c, C_CHR)
    to_col(rig, C_CHR)
    return body
def cordura(name, col):
    """caving oversuit fabric: saturated, satin cordura with a fine weave bump and seam-ish large folds"""
    m = fabric(name, col, scale=650, bump=0.3); p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.6; p.inputs["Sheen Weight"].default_value = 0.25
    return m
CHARS = {}
SPEC = [("Caver", {"caucasian": 0.9, "asian": 0.05, "african": 0.05}, "short02", "young_caucasian_male", "eyebrow001", 0.28, 0.6,
         (0.85, 0.10, 0.02), (0.85, 0.10, 0.02), (0.30, 0.20, 0.13)),
        ("Rescuer1", {"caucasian": 0.7, "asian": 0.1, "african": 0.2}, "short04", "middleage_caucasian_male", "eyebrow003", 0.45, 0.62,
         (1.0, 0.62, 0.0), (0.03, 0.08, 0.32), (0.15, 0.12, 0.10)),
        ("Rescuer2", {"caucasian": 0.3, "asian": 0.1, "african": 0.6}, "short01", "young_african_male", "eyebrow002", 0.38, 0.55,
         (0.0, 0.42, 0.78), (0.05, 0.05, 0.07), (0.08, 0.06, 0.05))]
for nm, race, hair, skin, brow, age, hgt, ctop, cbot, htint in SPEC:
    r, b = human(nm, 1.0, age, race, hair + "/" + hair + ".mhclo", skin + "/" + skin + ".mhmat", brow + "/" + brow + ".mhclo",
                 height=hgt, weight=0.45, muscle=0.6, clothes=["male_casualsuit02/male_casualsuit02.mhclo", "shoes06/shoes06.mhclo"])
    cl = [c for c in r.children if c.type == 'MESH' and "casualsuit" in c.name][0]
    suit_split(cl, r, cordura("M_Top_" + nm, ctop), cordura("M_Bot_" + nm, cbot))
    hair_tint(r, htint)
    sh = [c for c in r.children if c.type == 'MESH' and "shoes" in c.name][0]
    sh.data.materials.clear(); sh.data.materials.append(mat("M_Boot_" + nm, (0.10, 0.07, 0.05), rough=0.55))
    CHARS[nm] = (r, finish_char(r, (0.95, 0.75, 0.60) if nm != "Rescuer2" else (1.0, 0.9, 0.85)))
eye_group_fix()

# ================================================================== helmets, lamps (bone-parented, fitted with clearance)
def parent_bone(o, rig, bone):
    mw = o.matrix_world.copy(); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
    bpy.context.view_layer.update(); o.matrix_world = mw
def verts_world(objs, filt=None):
    out = []
    for o in objs:
        dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me_ = e.to_mesh()
        out += [o.matrix_world @ v.co for v in me_.vertices if filt is None or filt(o.matrix_world @ v.co)]
        e.to_mesh_clear()
    return out
def bbox(pts):
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
M_BLACK = mat("M_BlackRubber", (0.015, 0.015, 0.018), rough=0.55)
M_LENS = mat("M_LampLens", (1, 1, 0.95), emit=((1.0, 0.93, 0.78), 0.8))
M_HELM = {"Caver": mat("M_HelmCaver", (1.0, 0.72, 0.0), rough=0.28, coat=0.6),
          "Rescuer1": mat("M_HelmR1", (0.95, 0.95, 0.93), rough=0.28, coat=0.6),
          "Rescuer2": mat("M_HelmR2", (0.95, 0.30, 0.02), rough=0.28, coat=0.6)}
GEAR = {}
for nm, (rig, body) in CHARS.items():
    B = rig.data.bones; parts = []
    hair = [c for c in rig.children if c.type == 'MESH' and "short" in c.name]
    eye_z = B["eye.L"].head_local.z; hy = B["head"].head_local.y
    pts = verts_world([body] + hair, lambda p: p.z > eye_z + 0.02 and abs(p.x) < 0.13 and abs(p.y - hy) < 0.16)
    mn, mx = bbox(pts); hc = (mn + mx) / 2
    rx, ry = (mx.x - mn.x) / 2 + 0.022, (mx.y - mn.y) / 2 + 0.024
    base_z = eye_z + 0.045; rz = (mx.z - base_z) + 0.024
    # shell: a caving helmet = squashed dome, slightly longer at the back, 7 mm shell + rolled rim
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0)
    sh = bpy.context.active_object; sh.name = nm + "_Helmet"
    bm = bmesh.new(); bm.from_mesh(sh.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context='VERTS')
    for v in bm.verts:
        bulge = 1.0 + 0.04 * max(0.0, v.co.y)                              # rear is a touch fuller (+Y = back)
        v.co = Vector((v.co.x * rx, v.co.y * ry * bulge, max(0.0, v.co.z) * rz))
    bm.to_mesh(sh.data); bm.free(); sh.location = (hc.x, hc.y + 0.004, base_z)
    so = sh.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.007; so.offset = 1.0
    sd = sh.modifiers.new("sub", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    sh.data.materials.append(M_HELM[nm]); bpy.ops.object.shade_smooth(); to_col(sh, C_PROP)
    # a centre ridge rib over the top
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.05, major_segments=48, minor_segments=8, location=(0, 0, 0), rotation=(0, math.radians(90), 0))
    rb = bpy.context.active_object; rb.name = nm + "_HelmRib"
    bm = bmesh.new(); bm.from_mesh(rb.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.05], context='VERTS')
    for v in bm.verts: v.co = Vector((v.co.x * 0.14, v.co.y * (ry + 0.006), v.co.z * (rz + 0.006)))
    bm.to_mesh(rb.data); bm.free(); rb.location = sh.location; rb.data.materials.append(M_HELM[nm]); bpy.ops.object.shade_smooth(); to_col(rb, C_PROP)
    # rim: a black rubber edge band
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.011, major_segments=64, minor_segments=8, location=(hc.x, hc.y + 0.004, base_z + 0.004))
    rim = bpy.context.active_object; rim.name = nm + "_HelmRim"; rim.scale = (rx + 0.005, ry + 0.005, 1); bpy.ops.object.transform_apply(scale=True)
    rim.data.materials.append(M_BLACK); to_col(rim, C_PROP)
    # chin strap: two black bands from the rim down past the ears to the jaw corners (2 cm off the skin), joined under the chin
    jaw = B["jaw"].tail_local if "jaw" in B else Vector((0, hy - 0.06, eye_z - 0.1))
    side_pts = []
    for sx in (1, -1):
        ear = Vector((hc.x + sx * (rx - 0.004), hc.y + 0.01, base_z + 0.002))
        cheek = Vector((sx * 0.065, jaw.y + 0.045, eye_z - 0.085))
        chin = Vector((0.0, jaw.y - 0.005, jaw.z - 0.035))
        side_pts.append((ear, cheek, chin))
    cd = bpy.data.curves.new(nm + "_Strap", 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.006; cd.bevel_resolution = 1
    spl = cd.splines.new('POLY')
    chain_ = [side_pts[0][0], side_pts[0][1], side_pts[0][2], side_pts[1][1], side_pts[1][0]]
    spl.points.add(len(chain_) - 1)
    for i, p in enumerate(chain_): spl.points[i].co = (*p, 1)
    st = bpy.data.objects.new(nm + "_Strap", cd); C_PROP.objects.link(st); cd.materials.append(M_BLACK)
    # lamp: a housing on the brow + emissive lens + the spot light, and a battery box at the back
    fy = hc.y - ry
    bpy.ops.mesh.primitive_cylinder_add(radius=0.026, depth=0.045, location=(0, fy - 0.012, base_z + 0.035), rotation=(math.radians(90), 0, 0), vertices=24)
    lp = bpy.context.active_object; lp.name = nm + "_Lamp"; lp.data.materials.append(M_BLACK); to_col(lp, C_PROP)
    bv = lp.modifiers.new("bev", 'BEVEL'); bv.width = 0.006; bv.segments = 2
    bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.021, fill_type='NGON', location=(0, fy - 0.0355, base_z + 0.035), rotation=(math.radians(90), 0, 0))
    ln = bpy.context.active_object; ln.name = nm + "_LampLens"; ln.data.materials.append(M_LENS); to_col(ln, C_PROP)
    bx = box(nm + "_Battery", (0.07, 0.03, 0.045), (0, hc.y + ry + 0.012, base_z + 0.05), M_BLACK, bevel=0.006); to_col(bx, C_PROP)
    L = bpy.data.lights.new(nm + "_Beam", 'SPOT'); L.energy = 45.0; L.spot_size = math.radians(55); L.spot_blend = 0.7
    L.color = (1.0, 0.92, 0.78); L.shadow_soft_size = 0.015
    lo = bpy.data.objects.new(nm + "_Beam", L); C_PROP.objects.link(lo)
    lo.location = (0, fy - 0.045, base_z + 0.035); lo.rotation_euler = (math.radians(92), 0, 0)
    # warm bounce on the face (the lamp light coming back off the rock); 02 keys its energy
    Lf = bpy.data.lights.new(nm + "_Face", 'POINT'); Lf.energy = 3.0; Lf.color = (1.0, 0.82, 0.62); Lf.shadow_soft_size = 0.15
    lf = bpy.data.objects.new(nm + "_Face", Lf); C_PROP.objects.link(lf); lf.location = (0, fy - 0.38, eye_z - 0.04)
    if nm == "Caver":
        # visible beam: a thin cone of low-density volume in front of the lamp (dust in the lamp light)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.004, radius2=0.42, depth=1.1, location=(0, fy - 0.045 - 0.55, base_z + 0.035), rotation=(math.radians(90), 0, 0))
        cone = bpy.context.active_object; cone.name = "Caver_BeamVol"
        mv = bpy.data.materials.new("M_BeamVol"); mv.use_nodes = True; nt_ = mv.node_tree
        for n_ in list(nt_.nodes):
            if n_.type == 'BSDF_PRINCIPLED': nt_.nodes.remove(n_)
        pv = nt_.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.35; pv.inputs["Color"].default_value = (1.0, 0.95, 0.85, 1)
        gr_ = nt_.nodes.new("ShaderNodeTexGradient"); gr_.gradient_type = 'SPHERICAL'; tc_ = nt_.nodes.new("ShaderNodeTexCoord")
        mp_ = nt_.nodes.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (0.9, 0.9, 0.9)
        nt_.links.new(tc_.outputs["Object"], mp_.inputs["Vector"]); nt_.links.new(mp_.outputs["Vector"], gr_.inputs["Vector"])
        mm_ = nt_.nodes.new("ShaderNodeMath"); mm_.operation = 'MULTIPLY'; mm_.inputs[1].default_value = 0.35
        nt_.links.new(gr_.outputs["Fac"], mm_.inputs[0]); nt_.links.new(mm_.outputs[0], pv.inputs["Density"])
        nt_.links.new(pv.outputs[0], nt_.nodes["Material Output"].inputs["Volume"])
        cone.data.materials.append(mv); to_col(cone, C_PROP); cone.visible_shadow = False
        parts.append((cone, "head"))
    parts += [(sh, "head"), (rb, "head"), (rim, "head"), (st, "head"), (lp, "head"), (ln, "head"), (bx, "head"), (lo, "head"), (lf, "head")]
    for o, bn in parts: parent_bone(o, rig, bn)
    GEAR[nm] = [o.name for o, _ in parts]
    rig["gear"] = ",".join(GEAR[nm])
    # knee pads on the caver (cavers wear them): black rubber pads over the knees
    if nm == "Caver":
        for s_ in "LR":
            kn = B["lowerleg01." + s_].head_local
            pts_k = verts_world([o for o in rig.children if "casualsuit" in o.name], lambda p: (p - kn).length < 0.09 and p.y < kn.y)
            fy_k = min(p.y for p in pts_k)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0)
            pd = bpy.context.active_object; pd.name = "Caver_KneePad." + s_
            bm = bmesh.new(); bm.from_mesh(pd.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.05], context='VERTS')
            for v in bm.verts: v.co = Vector((v.co.x * 0.065, v.co.y * 0.03, v.co.z * 0.085))
            bm.to_mesh(pd.data); bm.free(); pd.location = (kn.x, fy_k + 0.022, kn.z)
            so = pd.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.01
            pd.data.materials.append(M_BLACK); bpy.ops.object.shade_smooth(); to_col(pd, C_PROP)
            parent_bone(pd, rig, "lowerleg01." + s_); GEAR[nm].append(pd.name)
        rig["gear"] = ",".join(GEAR[nm])

# ================================================================== rescue props: pulley + anchor, rope, case with logo, coil
M_ROPE = mat("M_Rope", (0.05, 0.55, 0.95), rough=0.6)
_nt = M_ROPE.node_tree; _p = _nt.nodes["Principled BSDF"]
_tc = _nt.nodes.new("ShaderNodeTexCoord"); _wv = _nt.nodes.new("ShaderNodeTexWave"); _wv.wave_type = 'BANDS'; _wv.bands_direction = 'DIAGONAL'
_wv.inputs["Scale"].default_value = 60.0; _nt.links.new(_tc.outputs["UV"], _wv.inputs["Vector"])
_cr = _nt.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color = (0.03, 0.35, 0.9, 1); _cr.color_ramp.elements[1].color = (0.95, 0.95, 0.98, 1)
_cr.color_ramp.elements[0].position = 0.6
_nt.links.new(_wv.outputs["Fac"], _cr.inputs["Fac"]); _nt.links.new(_cr.outputs["Color"], _p.inputs["Base Color"])
M_STEEL = mat("M_Steel", (0.75, 0.76, 0.78), rough=0.25, metal=1.0)
M_ALU_RED = mat("M_AluRed", (0.85, 0.05, 0.03), rough=0.3, metal=0.6)
# pulley at the pocket ceiling above the crack: a red side plate pair + steel wheel + carabiner + bolt hanger
PUL = bpy.data.objects.new("PULLEY", None); C_PROP.objects.link(PUL); PUL.location = (6.62, 0.12, -4.02)
wheel = cyl("PULLEY_Wheel", 0.045, 0.022, (0, 0, 0), M_STEEL, rot=(math.radians(90), 0, 0), verts=32, bevel=0.004); wheel.parent = PUL
for s_ in (-1, 1):
    pl = box("PULLEY_Plate%d" % (s_ + 1), (0.11, 0.006, 0.13), (0, s_ * 0.018, 0.02), M_ALU_RED, bevel=0.01); pl.parent = PUL
bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.005, location=(0, 0, 0.11), rotation=(math.radians(90), 0, 0))
cb = bpy.context.active_object; cb.name = "PULLEY_Carabiner"; cb.scale = (0.8, 1.0, 1.4); cb.data.materials.append(M_STEEL); cb.parent = PUL
HANG = box("ANCHOR_Hanger", (0.05, 0.01, 0.06), (6.62, 0.12, -4.02 + 0.17), M_STEEL, bevel=0.004)
for o in [PUL, wheel, cb, HANG] + [c for c in PUL.children]: to_col(o, C_PROP)
# the rope: a poly curve whose points are hooked to empties (02 keys the empties onto the ankle, pulley, both hands, tail)
cd = bpy.data.curves.new("ROPE", 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.0075; cd.bevel_resolution = 2; cd.resolution_u = 6
spl = cd.splines.new('BEZIER'); NR = 10; spl.bezier_points.add(NR - 1)
ROPE = bpy.data.objects.new("ROPE", cd); C_PROP.objects.link(ROPE); cd.materials.append(M_ROPE)
for i in range(NR):
    bp_ = spl.bezier_points[i]; bp_.co = (6.0 + i * 0.1, 0.1, -5.0); bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
ROPE["npts"] = NR
bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.009, location=(0, 0, 0))
LOOP = bpy.context.active_object; LOOP.name = "ROPE_AnkleLoop"; LOOP.data.materials.append(M_ROPE); to_col(LOOP, C_PROP)
_rg = CHARS["Caver"][0]; _an = _rg.data.bones["foot.L"].head_local
LOOP.location = _an + Vector((0, 0.01, 0.05)); LOOP.scale = (1.0, 0.9, 1.0); parent_bone(LOOP, _rg, "lowerleg02.L")
# equipment case with the logo (on the pocket floor, logo face toward the open cut, -Y)
M_CASE = mat("M_Case", (0.03, 0.10, 0.30), rough=0.35, coat=0.3)
CASE = box("CASE", (0.56, 0.26, 0.34), (5.42, 0.42, -5.08 + 0.17), M_CASE, bevel=0.025)
CASE.data.transform(Matrix.Translation(-Vector((5.42, 0.42, -4.91)))); CASE.location = (5.42, 0.42, -4.91)
for k_, dx in enumerate((-0.2, 0.2)):
    lt = box("CASE_Latch%d" % k_, (0.05, 0.02, 0.04), (5.42 + dx, 0.42 - 0.135, -5.08 + 0.30), M_STEEL, bevel=0.004); par(lt, CASE)
hd = box("CASE_Handle", (0.18, 0.03, 0.025), (5.42, 0.42, -5.08 + 0.355), M_BLACK, bevel=0.008); par(hd, CASE)
def logo_plane(name, w, path, loc, rot):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, w * 414 / 967, 1); bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new("M_" + name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(path); t.interpolation = 'Cubic'
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.4; p.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    nt.links.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 0.35
    o.data.materials.append(m); return o
LOGO = logo_plane("LOGO_Case", 0.44, os.path.join(BRAND, "DaKrasFilms_logo_white.png"), (5.42, 0.42 - 0.1315, -5.08 + 0.16), (math.radians(90), 0, 0))
par(LOGO, CASE)
for o in [CASE, LOGO] + list(CASE.children): to_col(o, C_PROP)
# rope coil and a gear bag near the rescuers
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.035, location=(5.0, 0.55, -5.10 + 0.035))
COIL = bpy.context.active_object; COIL.name = "ROPE_Coil"; COIL.data.materials.append(M_ROPE); to_col(COIL, C_PROP)

# ================================================================== map lines: the believed route (white) and the real route (red)
def route_curve(name, pts, color, strength, depth=0.035):
    cd = bpy.data.curves.new(name, 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = depth; cd.bevel_resolution = 3
    spl = cd.splines.new('POLY'); P = catmull_pts(pts, 10); spl.points.add(len(P) - 1)
    for i, p in enumerate(P): spl.points[i].co = (p.x, -0.5, p.z, 1)
    o = bpy.data.objects.new(name, cd); C_FX.objects.link(o)
    m = bpy.data.materials.new("M_" + name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'BSDF_PRINCIPLED': nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    cd.materials.append(m); cd.bevel_factor_mapping_end = 'SPLINE'; cd.bevel_factor_end = 0.0
    return o
def cl(name): return [(x, z) for x, z, h, w in PASS[name]]
def lowered(name, dz):
    """route line along the passage floor (where a crawling body is), not the centre"""
    return [(x, 0, z - h * 0.25) for x, z, h, w in PASS[name]]
BELIEF = route_curve("MAP_Belief", [(0.0, 0, 0.3), (0.0, 0, -1.25)] + [(x, 0, z) for x, z, h, w in PASS["MAIN"][1:]] +
                     [(x, 0, z) for x, z, h, w in PASS["KNOWN"][1:]] + [(4.45, 0, -2.0)], (0.75, 0.95, 1.0), 9.0)
REAL = route_curve("MAP_Real", [(x, 0, z) for x, z, h, w in PASS["WRONG"]] + [(6.62, 0, -4.95), (6.72, 0, -5.9), (6.78, 0, -6.6)], (1.0, 0.06, 0.02), 14.0)
# the "opens up" glow in the big chamber: a soft disc on the cut face
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.035, major_segments=64, location=(4.45, -0.48, -2.0), rotation=(math.radians(90), 0, 0))
GLOW = bpy.context.active_object; GLOW.name = "MAP_ChamberGlow"; GLOW.scale = (1.2, 1.0, 0.95)
m = bpy.data.materials.new("M_ChamberGlow"); m.use_nodes = True; nt = m.node_tree
for n in list(nt.nodes):
    if n.type == 'BSDF_PRINCIPLED': nt.nodes.remove(n)
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.6, 0.9, 1.0, 1); em.inputs["Strength"].default_value = 0.0
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
GLOW.data.materials.append(m); to_col(GLOW, C_FX)
# the fork marker: a ring that pulses on "wrong turn"
bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.03, location=(2.0, -0.5, -2.75), rotation=(math.radians(90), 0, 0))
FORK = bpy.context.active_object; FORK.name = "MAP_ForkRing"; FORK.data.materials.append(REAL.data.materials[0]); to_col(FORK, C_FX)
# his position on the map: a small red beacon that rides on his head in 02
M_BEAC = mat("M_Beacon", (1.0, 0.1, 0.05), emit=((1.0, 0.15, 0.05), 10.0))

# breath puffs for B1 (soft transparent-emissive spheres, keyed in 02)
M_FOG = bpy.data.materials.new("M_Breath"); M_FOG.use_nodes = True; nt = M_FOG.node_tree
for n in list(nt.nodes):
    if n.type == 'BSDF_PRINCIPLED': nt.nodes.remove(n)
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.85, 0.9, 1.0, 1)
em.inputs["Strength"].default_value = 0.6; lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.6
mx = nt.nodes.new("ShaderNodeMixShader"); vm = nt.nodes.new("ShaderNodeMath"); vm.operation = "MULTIPLY"; vm.inputs[1].default_value = 0.16
nt.links.new(lw.outputs["Facing"], vm.inputs[0])
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 0.16; nt.links.new(vm.outputs[0], inv.inputs[1])
nt.links.new(inv.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
for k in range(4):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.05, location=(0, 0, -20 - k))
    o = bpy.context.active_object; o.name = "FX_Breath%d" % k; o.data.materials.append(M_FOG); to_col(o, C_FX)
    for v in o.data.vertices: v.co += v.co.normalized() * 0.012 * noise.noise(v.co * 40)

# a dark backdrop far out on the open side: when the front rock opens the camera sees night, not sky
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, -30, 0), rotation=(math.radians(90), 0, 0))
BD = bpy.context.active_object; BD.name = "BACKDROP_Void"
_mv = bpy.data.materials.new("M_Void"); _mv.use_nodes = True; _nt = _mv.node_tree
for _n in list(_nt.nodes):
    if _n.type == 'BSDF_PRINCIPLED': _nt.nodes.remove(_n)
_em = _nt.nodes.new("ShaderNodeEmission"); _em.inputs["Color"].default_value = (0.0012, 0.0015, 0.003, 1); _em.inputs["Strength"].default_value = 1.0
_nt.links.new(_em.outputs[0], _nt.nodes["Material Output"].inputs["Surface"])
BD.data.materials.append(_mv); to_col(BD, C_SET)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -101.5, 6.0))
LID = bpy.context.active_object; LID.name = "BACKDROP_Lid"; LID.scale = (200, 197, 1); LID.data.materials.append(bpy.data.materials["M_Void"]); to_col(LID, C_SET)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -49.5, -18.0))
BOT = bpy.context.active_object; BOT.name = "BACKDROP_Floor"; BOT.scale = (200, 100, 1); BOT.data.materials.append(bpy.data.materials["M_Void"]); to_col(BOT, C_SET)
# ================================================================== lights + world + render settings
def light(name, kind, energy, loc, rot=(0, 0, 0), size=1.0, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = color
    if kind == 'AREA': L.size = size
    o = bpy.data.objects.new(name, L); C_FX.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
# the cross-section key: a big soft warm-white area light in front of the cut face (blocked by ROCK_Front while it's there)
light("L_MapKey", 'AREA', 0.0, (3.5, -9.0, -1.0), (math.radians(90), 0, 0), size=12.0, color=(1.0, 0.93, 0.85))
light("L_MapRim", 'AREA', 0.0, (3.5, -6.0, 4.0), (math.radians(30), 0, 0), size=8.0, color=(0.55, 0.7, 1.0))
light("L_Rim", 'AREA', 0.0, (0, 0, -20), (0, 0, 0), size=0.6, color=(0.45, 0.8, 1.0))
O_RIM = bpy.data.objects["L_Rim"]; O_RIM.data.shadow_soft_size = 0.3
light("L_Surface", 'SUN', 0.0, (0, 0, 10), (math.radians(55), 0, math.radians(-30)), color=(0.55, 0.65, 1.0))
w = bpy.data.worlds.new("W_Night"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]; bg.inputs["Strength"].default_value = 1.0
lp = nt.nodes.new("ShaderNodeLightPath"); grd = nt.nodes.new("ShaderNodeTexGradient"); tc = nt.nodes.new("ShaderNodeTexCoord")
sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
E[0].position = 0.45; E[0].color = (0.10, 0.18, 0.50, 1); E[1].position = 0.75; E[1].color = (0.015, 0.03, 0.12, 1)
nt.links.new(sx.outputs["Z"], cr.inputs["Fac"])
mixw = nt.nodes.new("ShaderNodeMix"); mixw.data_type = 'RGBA'; mixw.inputs["B"].default_value = (0.02, 0.025, 0.05, 1)
nt.links.new(lp.outputs["Is Camera Ray"], mixw.inputs["Factor"])
# camera sees the sky gradient; everything else gets a dim blue ambient
mixw.inputs["A"].default_value = (0.02, 0.025, 0.05, 1)
nt.links.new(cr.outputs["Color"], mixw.inputs["B"])
nt.links.new(mixw.outputs["Result"], bg.inputs["Color"])

sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.samples = 20; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.3
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
try:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
except Exception as ex:
    print("look", ex)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
