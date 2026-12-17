# EagleBeak_v103 environments (exec'd by build_v103.py after eagle_setup): Poly Haven assets (CC0) for
#   S1  the opening: the eagle's driftwood perch grows out of a real dead limb (dead_tree_trunk_02), tree behind (island_tree_02)
#   S9  the river: the eagle's driftwood lies on a boulder (namaqualand_boulder_02), the fish on a rock ledge (boulder_01),
#       water plane, far bank boulders + a tree.
# PH_DIR = folder with <asset>/<asset>_1k.blend (pipeline/fetch_polyhaven.py). All textures are packed on save.
import bpy, os, math, random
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
    b.inputs["Base Color"].default_value = lin("1E6E8C"); b.inputs["Roughness"].default_value = 0.06
    b.inputs["Transmission Weight"].default_value = 0.0; b.inputs["Specular IOR Level"].default_value = 0.6
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.03
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); L.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (1.0, 2.6, 1.0)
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
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.02
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"]); L.new(bp.outputs["Normal"], b.inputs["Coat Normal"])
    return m

ENV = {}
def build_env(sky_rig_loc, out_rig_loc, clinic_rig_loc):
    """sky_rig_loc / out_rig_loc: RIG locations of S1 / S9 (clinic = rest). Objects are placed relative to the eagle there."""
    d1 = Vector(sky_rig_loc) - Vector(clinic_rig_loc); d9 = Vector(out_rig_loc) - Vector(clinic_rig_loc)
    # eagle reference points (clinic placement, world)
    PB = [PERCH_BRANCH.matrix_world @ v.co for v in PERCH_BRANCH.data.vertices]
    PR = [PERCH_ROCK.matrix_world @ v.co for v in PERCH_ROCK.data.vertices]
    rock_c = Vector((sum(p.x for p in PR) / len(PR), sum(p.y for p in PR) / len(PR), min(p.z for p in PR)))
    P_lo = min(PB, key=lambda p: p.z); br_lo = P_lo.z
    # perch branch: real bark (Poly Haven dead_tree_trunk_02, box-mapped) in every shot
    limb = ph_load("dead_tree_trunk_02", "S1_limb")
    bark = boxmapped(limb.data.materials[0], "Bark_perch", 4.0)
    PERCH_BRANCH.data.materials.clear(); PERCH_BRANCH.data.materials.append(bark)
    # ---- S1: a big dead limb under the driftwood fork, running out of frame; the tree behind
    fwd = (E.matrix_world.to_3x3() @ BF.f); fwd.z = 0; fwd.normalize(); side = Vector((0, 0, 1)).cross(fwd).normalized()
    cam_dir = (fwd * math.cos(math.radians(58)) + side * math.sin(math.radians(58))).normalized()   # S1 wide camera bearing
    across = Vector((0, 0, 1)).cross(cam_dir).normalized()
    yaw_l = math.atan2(across.y, across.x) + math.radians(8)
    lc = Vector((P_lo.x, P_lo.y, rock_c.z)) + d1 - cam_dir * 0.06 + across * 0.25
    limb.matrix_world = Matrix.Translation(lc) @ Matrix.Rotation(yaw_l, 4, 'Z') @ Matrix.Rotation(math.radians(-6), 4, 'Y') @ Matrix.Scale(0.30, 4)
    bpy.context.view_layer.update()
    # its top under the driftwood's lowest point (the driftwood's root ends sink 1.5 cm into the limb: a fork, not a contact)
    top = surface_below([limb], Vector((P_lo.x, P_lo.y, 0)) + d1 + Vector((0, 0, 3.0)), 6.0)
    if top is not None: limb.location.z += (br_lo + d1.z + 0.015) - top
    tree = ph_load("island_tree_02", "S1_tree", only="island_tree_02_LOD0")
    tree.matrix_world = Matrix.Translation(rock_c + d1 - cam_dir * 5.0 + across * 1.6 + Vector((0, 0, -6.0))) @ Matrix.Rotation(yaw_l + 0.6, 4, 'Z') @ Matrix.Scale(2.2, 4)
    ENV["s1"] = [limb, tree]
    # ---- S9: river
    rk = ph_load("namaqualand_boulder_02", "S9_rock_perch")
    place_on(rk, (P_lo + d9).xy, br_lo + d9.z + 0.010, yaw=0.4, scale=0.55)
    ledge = ph_load("boulder_01", "S9_rock_ledge")
    ENV["s9"] = [rk, ledge]
    wat = bpy.data.meshes.new("River_water"); bm_ = bmesh.new()
    bmesh.ops.create_grid(bm_, x_segments=1, y_segments=1, size=40.0); bm_.to_mesh(wat); bm_.free()
    water = bpy.data.objects.new("River_water", wat); sc.collection.objects.link(water)
    water.location = rock_c + d9 + Vector((0, 0, -0.22)); wat.materials.append(water_material())
    ENV["water"] = water; ENV["s9"].append(water)
    random.seed(11)
    for i, (dx, dy, s_) in enumerate(((-1.8, 3.2, 0.9), (2.4, 4.0, 1.2), (0.6, 6.5, 1.6), (-3.5, 7.0, 1.4))):
        b = ph_load("boulder_01" if i % 2 else "namaqualand_boulder_02", "S9_rock_far%d" % i)
        p = rock_c + d9 - fwd * dy + side * dx
        b.matrix_world = Matrix.Translation((p.x, p.y, water.location.z - 0.25 * s_)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(s_, 4)
        ENV["s9"].append(b)
    t9 = ph_load("island_tree_02", "S9_tree", only="island_tree_02_LOD0")
    p = rock_c + d9 - fwd * 7.5 + side * 1.5
    t9.matrix_world = Matrix.Translation((p.x, p.y, water.location.z + 0.1)) @ Matrix.Rotation(1.2, 4, 'Z') @ Matrix.Scale(1.6, 4)
    ENV["s9"].append(t9)
    ENV["rock_c"] = rock_c; ENV["fwd"] = fwd; ENV["side"] = side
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
    return ledge
