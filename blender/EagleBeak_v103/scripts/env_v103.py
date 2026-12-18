# EagleBeak_v103 environments (exec'd by build_v103.py after eagle_setup): Poly Haven assets (CC0) for
#   S1  the opening: a dead snag on a grassy hillside (dead_tree_trunk_02 upright, rooted; a thick limb from it carries the
#       eagle's driftwood perch), shrubs (shrub_01), trees down the slope (island_tree_02), leafy_grass ground
#   S9  the river: water, river bed (brown_mud_rocks_01), near bank (river_small_rocks pebbles -> leafy_grass), far bank with
#       rocks (rock_moss_set_01, boulder_01, namaqualand_boulder_02), shrubs and trees; every rock wet below the waterline;
#       the eagle's driftwood on a boulder standing in the water, the fish on a rock ledge rising out of the water
#   clinic  a padded vinyl perch block on the exam table under the driftwood
# PH_DIR = folder with <asset>/<asset>_1k.blend (pipeline/fetch_polyhaven.py). All textures are packed on save.
import bpy, os, math, random, bmesh
from mathutils import noise
from mathutils import Vector, Matrix

def ph_load(asset, rename, only=None):
    path = os.path.join(PH_DIR, asset, asset + "_1k.blend")
    with bpy.data.libraries.load(path, link=False) as (s, d):
        d.objects = [n for n in s.objects if (n == only if only else n.endswith("LOD0"))]
    objs = []
    for o in d.objects:
        if o is None: continue
        sc.collection.objects.link(o); o.parent = None
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and not n.image.packed_file:
                    fn = os.path.join(PH_DIR, asset, "textures", os.path.basename(n.image.filepath.replace("\\", "/")))
                    if os.path.exists(fn):
                        n.image.filepath = fn; n.image.reload()
                    else:
                        print("PH_TEXTURE_MISSING", asset, n.image.filepath)
        objs.append(o)
    if len(objs) > 1:
        for o in bpy.context.view_layer.objects: o.select_set(False)
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        for o in bpy.context.view_layer.objects: o.select_set(False)
    o = objs[0]; o.name = rename
    # origin -> bounding-box bottom centre
    P = [v.co for v in o.data.vertices]
    c = Vector(((min(p.x for p in P) + max(p.x for p in P)) / 2, (min(p.y for p in P) + max(p.y for p in P)) / 2, min(p.z for p in P)))
    o.data.transform(Matrix.Translation(-c)); o.matrix_world = Matrix.Identity(4)
    return o

def boxmapped(m_src, name, scale=3.0):
    """copy of a Poly Haven material with box projection in object space (for meshes with other UVs)"""
    m = m_src.copy(); m.name = name; nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE':
            n.projection = 'BOX'; n.projection_blend = 0.25
            nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    return m

def place_on(o, xy_world, z_top_world, yaw=0.0, scale=1.0, probe=None):
    """scale/rotate o, then put its highest point under `probe` (world xy, default xy_world) at z_top_world"""
    o.matrix_world = Matrix.Translation((xy_world[0], xy_world[1], 0)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(scale, 4)
    bpy.context.view_layer.update()
    pr = Vector(probe if probe is not None else xy_world)
    best = None
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        if (Vector((w.x, w.y)) - pr.xy).length < 0.03 * max(1.0, scale):
            if best is None or w.z > best: best = w.z
    if best is None: best = max((o.matrix_world @ v.co).z for v in o.data.vertices)
    o.location.z += z_top_world - best
    bpy.context.view_layer.update()

def surface_below(objs, p, max_d=3.0):
    """highest hit (world z) of a downward ray from p among objs"""
    best = None
    for o in objs:
        inv = o.matrix_world.inverted()
        ok, loc, n, i = o.ray_cast(inv @ (p + Vector((0, 0, 0.0))), inv.to_3x3() @ Vector((0, 0, -1)), distance=max_d)
        if ok:
            z = (o.matrix_world @ loc).z
            if best is None or z > best: best = z
    return best

def water_material():
    m = bpy.data.materials.new("River_water"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    # a natural river: dark green-brown, partly clear (the bed shows in the shallows), sky reflections from the HDRI,
    # ripples stretched along the flow
    b.inputs["Base Color"].default_value = lin("4A6B4A"); b.inputs["Roughness"].default_value = 0.015
    b.inputs["Transmission Weight"].default_value = 0.60; b.inputs["IOR"].default_value = 1.33
    b.inputs["Specular IOR Level"].default_value = 1.0; b.inputs["Coat Weight"].default_value = 0.0
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); L.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (1.2, 4.5, 1.0)
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'; nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 5
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    w = nz.inputs["W"]; w.default_value = 0.0; w.keyframe_insert("default_value", frame=1)
    w.default_value = 3.2; w.keyframe_insert("default_value", frame=1735)
    for fc in _fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    # the current: the pattern drifts downstream
    loc = mp.inputs["Location"]; loc.default_value = (0, 0, 0); loc.keyframe_insert("default_value", frame=1)
    loc.default_value = (1.6, 0, 0); loc.keyframe_insert("default_value", frame=1735)
    for fc in _fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.02
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    river_water_detail(nt)
    return m

def foam_ring(o, water_z, width=0.07, name=None):
    """white water where a rock breaks the surface: the rock's real waterline (mesh cut at the water plane), a ribbon
    fading outward"""
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    bm_ = bmesh.new(); bm_.from_mesh(me); e.to_mesh_clear(); bm_.transform(o.matrix_world)
    r = bmesh.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], dist=1e-6, plane_co=(0, 0, water_z), plane_no=(0, 0, 1))
    cut = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
    if not cut: bm_.free(); return None
    P = [v.co.copy() for g in cut for v in g.verts]
    c = sum(P, Vector()) / len(P); c.z = water_z
    out = bmesh.new(); fo = out.verts.layers.float.new("fo")
    for g in cut:
        a_, b_ = g.verts[0].co.copy(), g.verts[1].co.copy()
        vs = []
        for p, t in ((a_, 0.0), (b_, 0.0)):
            q = Vector((p.x, p.y, water_z + 0.004)); vv = out.verts.new(q); vv[fo] = t; vs.append(vv)
        for p in (b_, a_):
            d = Vector((p.x - c.x, p.y - c.y, 0)); d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
            q = Vector((p.x, p.y, water_z + 0.004)) + d * width; vv = out.verts.new(q); vv[fo] = 1.0; vs.append(vv)
        try: out.faces.new(vs)
        except ValueError: pass
    bm_.free()
    m_ = bpy.data.meshes.new(name or (o.name + "_foam")); out.to_mesh(m_); out.free()
    f_ = bpy.data.objects.new(m_.name, m_); sc.collection.objects.link(f_)
    m_.materials.append(foam_material())
    return f_

def foam_material():
    m = bpy.data.materials.get("River_foam")
    if m: return m
    m = bpy.data.materials.new("River_foam"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.9, 0.93, 0.92, 1); b.inputs["Roughness"].default_value = 0.6
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "fo"
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0; nz.inputs["Detail"].default_value = 6
    fl = nz.inputs["W"] if "W" in nz.inputs else None
    mr = N.new("ShaderNodeMath"); mr.operation = 'SUBTRACT'; mr.inputs[0].default_value = 1.0; L.new(at.outputs["Fac"], mr.inputs[1])
    mu = N.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; L.new(mr.outputs[0], mu.inputs[0]); L.new(nz.outputs["Fac"], mu.inputs[1])
    gt = N.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.28; L.new(mu.outputs[0], gt.inputs[0])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(gt.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs[0])
    return m

def reed_clump(name="Reed_clump"):
    """a clump of reeds/rushes (procedural: 28 thin tapered bent blades), shared by every instance"""
    if name in bpy.data.objects: return bpy.data.objects[name]
    random.seed(77); bm_ = bmesh.new()
    for k in range(28):
        a0 = random.uniform(0, 6.283); r0 = random.uniform(0, 0.08)
        base = Vector((r0 * math.cos(a0), r0 * math.sin(a0), 0)); h = random.uniform(0.55, 1.15); w = random.uniform(0.008, 0.014)
        lean = Vector((math.cos(a0), math.sin(a0), 0)) * random.uniform(0.05, 0.25); side_ = Vector((-math.sin(a0), math.cos(a0), 0))
        prev = None
        for j in range(5):
            t = j / 4.0; p = base + Vector((0, 0, h * t)) + lean * t * t; ww = w * (1 - t * 0.9)
            pair = (bm_.verts.new(p - side_ * ww), bm_.verts.new(p + side_ * ww))
            if prev: bm_.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    m = bpy.data.materials.new("Reed"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin("5E6B2E"); b.inputs["Roughness"].default_value = 0.6
    b.inputs["Subsurface Weight"].default_value = 0.0
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.hide_render = True; o.hide_viewport = True
    return o

def instances(src, name, pts, srng=(0.8, 1.3), seed=8):
    random.seed(seed); out = []
    for k, p in enumerate(pts):
        o = src.copy(); o.name = "%s_%d" % (name, k); sc.collection.objects.link(o); o.hide_render = False; o.hide_viewport = False
        o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(random.uniform(0, 6.283), 4, 'Z') @ Matrix.Scale(random.uniform(*srng), 4)
        out.append(o)
    return out

def ph_texmat(asset, name, scale=1.0, tint=None):
    """a Poly Haven texture set as a material (from its 1k .blend), box-mapped in object space"""
    path = os.path.join(PH_DIR, asset, asset + "_1k.blend")
    with bpy.data.libraries.load(path, link=False) as (s_, d_):
        d_.materials = list(s_.materials)[:1]
    m = d_.materials[0]
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and not n.image.packed_file:
            fn = os.path.join(PH_DIR, asset, "textures", os.path.basename(n.image.filepath.replace("\\", "/")))
            if os.path.exists(fn): n.image.filepath = fn; n.image.reload()
    mb = boxmapped(m, name, scale)
    if tint is not None:                                  # e.g. greener grass
        b_ = [n for n in mb.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; bc = b_.inputs["Base Color"]
        if bc.links:
            src = bc.links[0].from_socket; mx = mb.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs["Factor"].default_value = 1.0; mb.node_tree.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = tint
            mb.node_tree.links.new(mx.outputs[2], bc)
    for n in mb.node_tree.nodes:                      # no real displacement (preview), bump only
        if n.type == 'DISPLACEMENT':
            for l in list(n.outputs[0].links): mb.node_tree.links.remove(l)
    return mb

def terrain(name, origin, ax_u, ax_v, U, V, nu, nv, hfn, mat):
    """height-field patch: origin + u*ax_u + v*ax_v (u in U, v in V) + z = hfn(u, v)"""
    bm_ = bmesh.new(); rows = []
    for j in range(nv + 1):
        v = V[0] + (V[1] - V[0]) * j / nv; row = []
        for i in range(nu + 1):
            u = U[0] + (U[1] - U[0]) * i / nu
            p = origin + ax_u * u + ax_v * v; p = Vector((p.x, p.y, origin.z + hfn(u, v)))
            row.append(bm_.verts.new(p))
        rows.append(row)
    for j in range(nv):
        for i in range(nu):
            bm_.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    for f in bm_.faces: f.smooth = True
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:])
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat)
    if me.polygons[len(me.polygons) // 2].normal.z < 0: me.flip_normals()
    return o

def wet_band(mat_src, name, water_z):
    """rocks in the river: darker and glossier below the waterline + 4 cm (they read as standing IN the water)"""
    m = mat_src.copy(); m.name = name; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = water_z + 0.045; mr.inputs[2].default_value = water_z - 0.005
    L.new(sep.outputs[2], mr.inputs[0])
    bc = b.inputs["Base Color"]
    if bc.links:
        src = bc.links[0].from_socket
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        L.new(mr.outputs[0], mx.inputs["Factor"]); L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (0.42, 0.40, 0.38, 1)
        L.new(mx.outputs[2], bc)
    rr = b.inputs["Roughness"]
    rm = N.new("ShaderNodeMath"); rm.operation = 'MULTIPLY_ADD'; L.new(mr.outputs[0], rm.inputs[0]); rm.inputs[1].default_value = -0.5
    if rr.links: L.new(rr.links[0].from_socket, rm.inputs[2])
    else: rm.inputs[2].default_value = rr.default_value
    L.new(rm.outputs[0], rr)
    return m

def wet(o, water_z):
    for i, m in enumerate(o.data.materials):
        if m: o.data.materials[i] = wet_band(m, m.name + "_wet", water_z)

def scatter(asset, rename, pts, scale_rng=(0.8, 1.2), only=None, seed=5):
    random.seed(seed); out = []
    base = ph_load(asset, rename + "_src", only=only)
    for k, p in enumerate(pts):
        o = base.copy(); o.name = "%s_%d" % (rename, k); sc.collection.objects.link(o)
        s_ = random.uniform(*scale_rng)
        o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(random.uniform(0, 6.283), 4, 'Z') @ Matrix.Scale(s_, 4)
        out.append(o)
    bpy.data.objects.remove(base)
    return out

def forest(tag, origin, axU, axV, hfn, regions, seed=21, z0=None):
    """instanced trees (linked duplicates of a few Poly Haven trees) on a height field: regions = [(n, (u0, u1), (v0, v1), (s0, s1))]"""
    random.seed(seed)
    bases = [ph_load("island_tree_02", tag + "_baseA", only="island_tree_02_LOD0")]
    for b in bases: b.hide_render = True; b.hide_viewport = True
    out = []
    oz = origin.z if z0 is None else z0
    for n, U, V, S in regions:
        for k in range(n):
            u = random.uniform(*U); v = random.uniform(*V)
            b = bases[0]
            o = b.copy(); o.name = "%s_tree_%d" % (tag, len(out)); sc.collection.objects.link(o)
            o.hide_render = False; o.hide_viewport = False
            p = origin + axU * u + axV * v; p = Vector((p.x, p.y, oz + hfn(u, v) - 0.3))
            s_ = random.uniform(*S)
            o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(random.uniform(0, 6.283), 4, 'Z') @ Matrix.Scale(s_, 4)
            out.append(o)
    return out, bases

def hills(near=30.0, ramp=260.0, amp=22.0):
    def h(u, v):
        d = math.hypot(u, v)
        a = min(1.0, max(0.0, (d - near) / ramp))
        return (a * (amp * noise.noise(Vector((u * 0.005, v * 0.005, 0.7))) + 0.4 * amp * noise.noise(Vector((u * 0.017, v * 0.017, 2.1))) + amp * 0.35)
                + 0.25 * noise.noise(Vector((u * 0.08, v * 0.08, 3.3))))
    return h

def hdri_world(name="meadow_2", strength=0.8):
    """a Poly Haven HDRI lights the scene (the camera sees the composited gradient sky, film is transparent)"""
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes
    bg = [n for n in N if n.type == 'BACKGROUND'][0]
    et = N.new("ShaderNodeTexEnvironment"); et.image = bpy.data.images.load(os.path.join(PH_DIR, "hdri", name + "_1k.hdr"))
    nt.links.new(et.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    return w

ENV = {}
def build_env(sky_rig_loc, out_rig_loc, clinic_rig_loc):
    """sky_rig_loc / out_rig_loc: RIG locations of S1 / S9 (clinic = rest). Objects are placed relative to the eagle there."""
    d1 = Vector(sky_rig_loc) - Vector(clinic_rig_loc); d9 = Vector(out_rig_loc) - Vector(clinic_rig_loc)
    PB = [PERCH_BRANCH.matrix_world @ v.co for v in PERCH_BRANCH.data.vertices]
    PR = [PERCH_ROCK.matrix_world @ v.co for v in PERCH_ROCK.data.vertices]
    rock_c = Vector((sum(p.x for p in PR) / len(PR), sum(p.y for p in PR) / len(PR), min(p.z for p in PR)))
    P_lo = min(PB, key=lambda p: p.z); br_lo = P_lo.z
    limb = ph_load("dead_tree_trunk_02", "S1_limb")
    bark = boxmapped(limb.data.materials[0], "Bark_perch", 4.0)
    PERCH_BRANCH.data.materials.clear(); PERCH_BRANCH.data.materials.append(bark)
    fwd = (E.matrix_world.to_3x3() @ BF.f); fwd.z = 0; fwd.normalize()
    side = (E.matrix_world.to_3x3() @ BF.s); side.z = 0; side.normalize()             # the side the shot cameras use (SIDE)
    UPV_ = Vector((0, 0, 1))
    # ================= S1: a dead snag on a grassy hillside: trunk rooted in the ground, a thick limb from it, the
    # eagle's perch on that limb; live trees further down the slope and in the distance
    cam_dir = (fwd * math.cos(math.radians(35)) + side * math.sin(math.radians(35))).normalized()
    across = UPV_.cross(cam_dir).normalized()
    limb_ax = (-cam_dir * 0.85 + across * 0.55).normalized()            # the limb runs back from the eagle to the trunk
    yaw_l = math.atan2(limb_ax.y, limb_ax.x)
    lc = Vector((P_lo.x, P_lo.y, rock_c.z)) + d1 + limb_ax * 0.40
    limb.matrix_world = Matrix.Translation(lc) @ Matrix.Rotation(yaw_l, 4, 'Z') @ Matrix.Rotation(math.radians(-10), 4, 'Y') @ Matrix.Scale(0.34, 4)
    bpy.context.view_layer.update()
    top = surface_below([limb], Vector((P_lo.x, P_lo.y, 0)) + d1 + Vector((0, 0, 3.0)), 6.0)
    if top is not None: limb.location.z += (br_lo + d1.z + 0.015) - top
    bpy.context.view_layer.update()
    LP = [limb.matrix_world @ v.co for v in limb.data.vertices]
    lend = max(LP, key=lambda p: (p - lc).dot(limb_ax))                 # the limb's far end -> the trunk
    G1 = br_lo + d1.z - 6.5                                              # the eagle perches ~6.5 m up, at the canopy edge
    GREEN = (0.55, 1.0, 0.45, 1.0)
    grass = ph_texmat("leafy_grass", "Hill_grass", 0.25, tint=GREEN)
    g0 = Vector((lc.x, lc.y, G1))
    h1 = hills()
    hill = terrain("S1_land", g0, across, -cam_dir, (-900, 900), (-80, 1100), 150, 150, h1, grass)
    # the host tree: full canopy, trunk where the thick limb ends; the limb (and the eagle's perch on it) sits at the
    # front edge of the canopy
    trunk = ph_load("island_tree_02", "S1_host_tree", only="island_tree_02_LOD0")
    TB = [v.co for v in trunk.data.vertices]; th = max(p.z for p in TB)
    k_t = 9.0 / th
    trunk.matrix_world = Matrix.Translation((lend.x + limb_ax.x * 0.5, lend.y + limb_ax.y * 0.5, G1 - 0.2)) @ Matrix.Rotation(yaw_l + 2.2, 4, 'Z') @ Matrix.Scale(k_t, 4)
    # a window through the canopy from the camera side to the eagle (leaves around and behind her, none in front)
    bpy.context.view_layer.update()
    eye_pt = Vector((P_lo.x, P_lo.y, br_lo)) + d1 + Vector((0, 0, 0.45))
    cam_dir = (fwd * math.cos(math.radians(38)) + side * math.sin(math.radians(38))).normalized()
    cdir = (cam_dir * 3.0 - UPV_ * 0.30).normalized()                   # toward the S1 wide camera (3/4 front, eye level)
    bm_ = bmesh.new(); bm_.from_mesh(trunk.data); Mw = trunk.matrix_world
    kill = []
    for f in bm_.faces:
        c = Mw @ f.calc_center_median(); q = c - eye_pt
        if q.length < 1.0: kill.append(f); continue                     # clear sphere for the close-up arcs
        t = q.dot(cdir)
        if t < -0.35: continue
        rad = (q - cdir * t).length
        if rad < 0.9 + 0.22 * max(0.0, t): kill.append(f)
    bmesh.ops.delete(bm_, geom=kill, context='FACES'); bm_.to_mesh(trunk.data); bm_.free()
    print("S1 canopy window faces removed", len(kill))
    trees, tbase = forest("S1", g0, across, -cam_dir, h1, [(14, (-40, 40), (14, 60), (2.6, 3.8)), (160, (-500, 500), (60, 450), (3.0, 4.5)),
                                                          (260, (-900, 900), (450, 1100), (3.5, 5.0))], seed=31)
    bush = scatter("shrub_01", "S1_shrub", [g0 + across * x + (-cam_dir) * y + UPV_ * (h1(x, y) - 0.03) for x, y in
                   [(random.uniform(-9, 9), random.uniform(-3, 12)) for _ in range(14)]], (1.3, 2.2), seed=3)
    tufts = scatter("grass_bermuda_01", "S1_grass", [g0 + across * x + (-cam_dir) * y + UPV_ * (h1(x, y) - 0.02) for x, y in
                    [(random.uniform(-8, 8), random.uniform(-3, 10)) for _ in range(60)]], (2.0, 3.0), only="grass_bermuda_01_small_a", seed=12)
    ENV["s1"] = [limb, trunk, hill] + bush + trees + tufts
    # ================= S9: a river. The eagle on its driftwood on a boulder standing in the water; a near bank (pebbles,
    # then grass) under the camera, the far bank with rocks, shrubs and trees across the water
    Wz = br_lo + d9.z - 0.24
    cam9 = (side * 1.5 + fwd * 0.85).normalized()                       # where the S9 cameras stand
    across9 = UPV_.cross(cam9).normalized()
    rk = ph_load("namaqualand_boulder_02", "S9_rock_perch")
    place_on(rk, (P_lo + d9).xy, br_lo + d9.z + 0.010, yaw=0.4, scale=0.55)
    ledge = ph_load("boulder_01", "S9_rock_ledge")
    lbase = ph_load("boulder_01", "S9_rock_ledge_base")                 # a rounded boulder (not a post)
    wat = bpy.data.meshes.new("River_water"); bm_ = bmesh.new()
    bmesh.ops.create_grid(bm_, x_segments=1, y_segments=1, size=60.0); bm_.to_mesh(wat); bm_.free()
    water = bpy.data.objects.new("River_water", wat); sc.collection.objects.link(water)
    water.location = Vector((rock_c.x + d9.x, rock_c.y + d9.y, Wz)); wat.materials.append(water_material())
    c9 = Vector((P_lo.x + d9.x, P_lo.y + d9.y, Wz))
    # river bed under the water (seen through the shallows near the banks)
    bed = terrain("S9_bed", c9, across9, cam9, (-30, 30), (-12, 6), 30, 18, lambda u, v: -0.45 + 0.08 * noise.noise(Vector((u * 0.3, v * 0.3, 2.0))), ph_texmat("brown_mud_rocks_01", "River_bed", 0.8))
    # near bank (towards the camera): pebbles at the waterline, rising to grass
    def hn(u, v):
        t = max(0.0, v - 1.15)
        return min(1.2, -0.12 + 0.30 * t + 0.06 * t * t) + 0.05 * noise.noise(Vector((u * 0.5, v * 0.5, 4.0)))
    peb = ph_texmat("river_small_rocks", "Bank_pebbles", 1.2)
    near = terrain("S9_bank_near", c9, across9, cam9, (-20, 20), (0.9, 9), 60, 24, hn, peb)
    def hg(u, v):
        return hn(u, v) + 0.012
    gr2 = ph_texmat("leafy_grass", "Bank_grass", 0.35, tint=(0.55, 1.0, 0.45, 1.0))
    neargrass = terrain("S9_bank_near_grass", c9, across9, cam9, (-20, 20), (2.0, 9), 50, 14, hg, gr2)
    # far bank
    def hf(u, v):
        t = max(0.0, -v - 5.6)
        return min(2.2, -0.12 + 0.38 * t + 0.02 * t * t) + 0.14 * noise.noise(Vector((u * 0.12, v * 0.12, 6.0)))
    hfar = hills(near=150.0, ramp=450.0, amp=16.0)
    def hf2(u, v): return min(hf(u, v), 2.2) + hfar(u, v)
    far = terrain("S9_bank_far", c9, across9, cam9, (-900, 900), (-1100, -5.2), 150, 150, hf2, ph_texmat("leafy_grass", "Far_grass", 0.25, tint=(0.55, 1.0, 0.45, 1.0)))
    ftrees, fbase = forest("S9", c9, across9, cam9, hf2, [(40, (-60, 60), (-40, -9), (2.4, 3.6)), (200, (-500, 500), (-450, -40), (3.0, 4.5)),
                                                         (260, (-900, 900), (-1100, -450), (3.5, 5.0))], seed=41, z0=Wz)
    farpeb = terrain("S9_bank_far_pebbles", c9, across9, cam9, (-30, 30), (-7.6, -6.2), 60, 6, lambda u, v: hf(u, v) + 0.012, ph_texmat("river_small_rocks", "Far_pebbles", 1.0))
    farmud = terrain("S9_bank_far_mud", c9, across9, cam9, (-30, 30), (-6.4, -5.0), 60, 6, lambda u, v: hf(u, v) + 0.008, ph_texmat("brown_mud_rocks_01", "Far_mud", 0.9))
    rocks = []
    for k, (u, v, s_, a_) in enumerate(((-1.6, -1.8, 0.8, "rock_moss_set_01"), (2.2, -2.6, 1.0, "namaqualand_boulder_02"), (-3.8, -5.4, 1.3, "rock_moss_set_01"),
                                        (3.5, -5.6, 1.1, "boulder_01"), (2.9, 1.5, 0.35, "boulder_01"), (-3.1, 1.6, 0.45, "namaqualand_boulder_02"))):
        b = ph_load(a_, "S9_rock_%d" % k, only=("rock_moss_set_01_rock0%d" % (k % 6 + 1)) if a_ == "rock_moss_set_01" else None)
        p = c9 + across9 * u + cam9 * v
        b.matrix_world = Matrix.Translation((p.x, p.y, 0)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(s_, 4)
        bpy.context.view_layer.update()
        zz = [(b.matrix_world @ v.co).z for v in b.data.vertices]; hgt = max(zz) - min(zz)
        b.location.z += (Wz - 0.35 * hgt) - min(zz)                   # a third of it under the water: it sits IN the river
        rocks.append(b)
    for o in [rk, ledge, lbase] + rocks: wet(o, Wz)
    bpy.context.view_layer.update()
    foams = [f for f in (foam_ring(o, Wz) for o in [rk] + rocks) if f]
    # the far waterline: stones, rocks and reeds
    random.seed(19)
    wl = [(random.uniform(-14, 14), random.uniform(-6.3, -5.4)) for _ in range(22)]
    stones2 = scatter("namaqualand_stones_01", "S9_stones_far", [c9 + across9 * u + cam9 * v + UPV_ * (hf(u, v) - 0.02) for u, v in wl], (2.0, 4.0), only="namaqualand_stones_01_b_LOD0", seed=10)
    rc = reed_clump()
    reeds = instances(rc, "S9_reeds", [c9 + across9 * u + cam9 * v + UPV_ * (hf(u, v) - 0.05) for u, v in
                      [(random.uniform(-16, 16), random.uniform(-6.6, -5.5)) for _ in range(34)]], (0.8, 1.4), seed=11)
    reeds += instances(rc, "S9_reeds_n", [c9 + across9 * u + cam9 * v + UPV_ * (hn(u, v) - 0.05) for u, v in ((-2.2, 1.05), (-1.6, 1.1), (2.4, 1.0), (3.1, 1.15), (-4.0, 1.2))], (0.7, 1.0), seed=12)
    stones = scatter("namaqualand_stones_01", "S9_stones", [c9 + across9 * u + cam9 * v + UPV_ * (hn(u, v) - 0.01) for u, v in
                     ((-0.8, 1.3), (0.4, 1.4), (1.6, 1.6), (-1.9, 1.5), (2.6, 1.3), (-0.2, 1.9))], (0.8, 1.4), only="namaqualand_stones_01_a_LOD0", seed=9)
    shrubs = scatter("shrub_01", "S9_shrub", [c9 + across9 * u + cam9 * v + UPV_ * (hf(u, v) - 0.03) for u, v in
                     ((-4, -7.5), (-1, -8.0), (3, -7.6), (6, -8.2), (-7, -8.4), (-10, -7.8), (9, -7.9), (-13, -8.6), (12, -8.8), (0.5, -9.4), (-5.5, -9.8), (4.5, -10.2))], (1.4, 2.4), seed=4)
    shrubs += scatter("shrub_01", "S9_shrub_n", [c9 + across9 * u + cam9 * v + UPV_ * (hg(u, v) - 0.03) for u, v in ((-3.0, 2.6), (3.2, 2.8))], (1.0, 1.4), seed=6)
    trees9 = []
    for k, (u, v, sc_) in enumerate(((-5.0, -10.0, 0.75), (1.5, -11.5, 0.9), (7.0, -10.5, 0.7), (-11.0, -12.5, 0.85), (12.0, -13.0, 0.8),
                                     (-8.0, -15.0, 0.9), (4.0, -16.0, 1.0), (10.0, -18.0, 0.9), (-15.0, -17.0, 0.95), (-2.0, -20.0, 1.0), (16.0, -15.5, 0.85))):
        t = ph_load("island_tree_02", "S9_tree%d" % k, only="island_tree_02_LOD0")
        p = c9 + across9 * u + cam9 * v; p.z = Wz + hf(u, v) - 0.1
        t.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(0.9 * k, 4, 'Z') @ Matrix.Scale(sc_ * 2.2, 4)
        trees9.append(t)
    ENV["s9"] = [rk, ledge, lbase, water, bed, near, neargrass, far, farpeb, farmud] + rocks + stones + shrubs + trees9 + ftrees + foams + stones2 + reeds
    ENV["water"] = water; ENV["Wz"] = Wz
    ENV["rock_c"] = rock_c; ENV["fwd"] = fwd; ENV["side"] = side
    # ================= clinic: a padded perch block under the driftwood (instead of the model's rock disc)
    PBc = [p for p in PB]
    xs = [p.x for p in PBc]; ys = [p.y for p in PBc]
    lowp = [p for p in PBc if p.z < br_lo + 0.03]
    cx = sum(p.x for p in lowp) / len(lowp); cy = sum(p.y for p in lowp) / len(lowp)
    hx = max(abs(p.x - cx) for p in lowp) + 0.05; hy = max(abs(p.y - cy) for p in lowp) + 0.05
    t0 = TABLE_TOP; t1 = br_lo + 0.002
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    pad = bpy.context.active_object; pad.name = "Clinic_perch_pad"
    pad.scale = (2 * hx, 2 * hy, t1 - t0); pad.location = (cx, cy, (t0 + t1) / 2)
    bv = pad.modifiers.new("round", 'BEVEL'); bv.width = min(0.02, (t1 - t0) * 0.35); bv.segments = 5
    pm_ = bpy.data.materials.new("Vinyl_pad"); pm_.use_nodes = True; pb_ = pm_.node_tree.nodes["Principled BSDF"]
    pb_.inputs["Base Color"].default_value = lin("1F4E79"); pb_.inputs["Roughness"].default_value = 0.38
    pb_.inputs["Coat Weight"].default_value = 0.3; pad.data.materials.append(pm_)
    for f in pad.data.polygons: f.use_smooth = True
    ENV["pad"] = pad
    print("ENV pad", round(2 * hx, 3), round(2 * hy, 3), "h", round(t1 - t0, 3), "Wz", round(Wz, 3))
    return ENV

def seat_ledge(fish_bottom_pts, d9, scale=0.42, yaw=0.9, shift=None):
    """boulder_01 under the fish: its top meets the fish belly line, 1 mm below the lowest fish point"""
    ledge = bpy.data.objects["S9_rock_ledge"]
    c = sum(fish_bottom_pts, Vector()) / len(fish_bottom_pts)
    if shift is not None: c = c + shift
    zmin = min(p.z for p in fish_bottom_pts)
    place_on(ledge, c.xy, zmin - 0.001, yaw=yaw, scale=scale)
    # no belly point may sink in: lower the rock until every point is >= 1 mm above the surface under it
    for _ in range(3):
        gaps = []
        for p in fish_bottom_pts:
            z = surface_below([ledge], p + Vector((0, 0, 0.5)), 2.0)
            if z is not None: gaps.append(p.z - z)
        if not gaps: break
        g = min(gaps)
        ledge.location.z += g - 0.001; bpy.context.view_layer.update()
        print("LEDGE seat min gap mm", round(g * 1000, 2), "max gap mm", round(max(gaps) * 1000, 1))
    # it rests on a mossy base rock standing in the river (rock on rock, nothing hovers)
    base = bpy.data.objects.get("S9_rock_ledge_base")
    if base is not None and "Wz" in ENV:
        bpy.context.view_layer.update()
        P_ = [ledge.matrix_world @ v.co for v in ledge.data.vertices]; zb = min(p.z for p in P_)
        cx = sum(p.x for p in P_) / len(P_); cy = sum(p.y for p in P_) / len(P_)
        base.matrix_world = Matrix.Identity(4); bpy.context.view_layer.update()
        Bz = [v.co.z for v in base.data.vertices]; hb = max(Bz) - min(Bz)
        want = (zb + 0.035) - (ENV["Wz"] - 0.25)
        k_ = want / hb
        Bx = [v.co.x for v in base.data.vertices]; By = [v.co.y for v in base.data.vertices]
        kxy = min(k_, 0.42 / max(max(Bx) - min(Bx), max(By) - min(By)))   # rounded, clear of the eagle
        base.matrix_world = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(yaw + 1.3, 4, 'Z') @ Matrix.Diagonal((kxy, kxy, k_, 1.0))
        bpy.context.view_layer.update()
        top = surface_below([base], Vector((cx, cy, zb + 1.0)), 3.0) or max((base.matrix_world @ v.co).z for v in base.data.vertices)
        base.location.z += (zb + 0.035) - top; bpy.context.view_layer.update()
    return ledge
