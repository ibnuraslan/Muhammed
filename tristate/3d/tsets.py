"""Tri-State film: reusable sets and props. Real scanned assets (Poly Haven CC0 models + PBR textures) wherever one
exists; vehicles and buildings are modelled to real dimensions with real PBR surfaces (no primitive stand-ins).

Property layout (TSP, metres): crematory building centred at the origin (door on the -y face), office annex on its west
end, steel chimney at the north-east corner, propane tank to the east, gravel yard + drive running south, pine woods all
round, the tree line behind (north) where Gerald Cook found the first remains, storage shed west, burial vaults
north-east, hearse + van parked south-west.
Remains are never modelled: covered shapes are draped sheets / tarps / closed body bags over a hidden form."""
import math, random, os
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
import tk as T

V = Vector
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.environ.get("SCRATCH", "/tmp"), "tri_cache")
os.makedirs(CACHE, exist_ok=True)


# ============================================================================ ground
def ground_mask(path, size, res, rects, lines, blur=10, seed=1):
    """Top-down gravel mask (white = gravel) as a PNG: rects [(x0,y0,x1,y1)], lines [((x,y),(x,y),width)]."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("L", (res, res), 0); d = ImageDraw.Draw(im)
    s = res / size
    px = lambda x, y: ((x + size / 2) * s, (size / 2 - y) * s)
    for (x0, y0, x1, y1) in rects:
        a, b = px(x0, y1), px(x1, y0); d.rectangle([a, b], fill=255)
    for (p0, p1, w) in lines:
        d.line([px(*p0), px(*p1)], fill=255, width=int(w * s))
    rng = np.random.default_rng(seed)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
    n = np.asarray(Image.fromarray((rng.random((res // 8, res // 8)) * 255).astype(np.uint8)).resize((res, res), Image.BICUBIC), np.float32) / 255
    a = np.clip((a - 0.5) * 3 + (n - 0.5) * 0.9 + 0.5, 0, 1)
    Image.fromarray((a * 255).astype(np.uint8)).save(path)
    return path


def ground(size=140, center=(0, 0), mask=None, a="forest_leaves_02", b="gravel_floor_02", sa=0.35, sb=0.45, disp=0.25, sub=7):
    """Big terrain plane: leaf-litter forest floor, gravel where the mask is white, gentle relief."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=2 ** sub, y_subdivisions=2 ** sub, size=size, location=(*center, 0))
    g = bpy.context.active_object; g.name = "ground"
    co = np.array([v.co[:] for v in g.data.vertices])
    rng = np.random.default_rng(3)
    ph = rng.random(6) * 6.28
    z = sum(np.sin(co[:, 0] * f + ph[i]) * np.cos(co[:, 1] * f * 1.3 + ph[i + 3]) * amp
            for i, (f, amp) in enumerate(((0.05, 0.6), (0.13, 0.18), (0.31, 0.05))))
    r = np.hypot(co[:, 0], co[:, 1]); z *= np.clip((r - 14) / 20, 0, 1) * disp / 0.25   # the yard stays flat
    for v, zz in zip(g.data.vertices, z):
        v.co.z = zz
    g.data.update()
    for p in g.data.polygons:
        p.use_smooth = True
    mA = T.tex(a, scale=sa); mB = T.tex(b, scale=sb)
    m = bpy.data.materials.new("ground_mix"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    gA = _as_group(mA, "gA"); gB = _as_group(mB, "gB")
    nA = N.new("ShaderNodeGroup"); nA.node_tree = gA; nB = N.new("ShaderNodeGroup"); nB.node_tree = gB
    mix = N.new("ShaderNodeMixShader")
    if mask:
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
        mp.inputs['Location'].default_value = (0.5 - center[0] / size, 0.5 - center[1] / size, 0)
        mp.inputs['Scale'].default_value = (1 / size, 1 / size, 1)
        mp.vector_type = 'POINT'
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(mask); im.image.colorspace_settings.name = 'Non-Color'
        im.extension = 'EXTEND'
        L.new(mp.outputs[0], im.inputs['Vector']); L.new(im.outputs['Color'], mix.inputs['Fac'])
    else:
        mix.inputs['Fac'].default_value = 0.0
    L.new(nA.outputs[0], mix.inputs[1]); L.new(nB.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs['Surface'])
    g.data.materials.append(m)
    return g


def _as_group(mat_, name):
    """Wrap a material's node tree into a shader node group (so two PBR sets can be mixed)."""
    ng = bpy.data.node_groups.new(name, 'ShaderNodeTree')
    ng.interface.new_socket("Shader", in_out='OUTPUT', socket_type='NodeSocketShader')
    src = mat_.node_tree; mp = {}
    for n in src.nodes:
        if n.bl_idname == "ShaderNodeOutputMaterial":
            continue
        nn = ng.nodes.new(n.bl_idname); mp[n.name] = nn
        for attr in ("image", "projection", "projection_blend", "data_type", "blend_type", "vector_type", "operation", "extension"):
            if hasattr(n, attr):
                try:
                    setattr(nn, attr, getattr(n, attr))
                except Exception:
                    pass
        for i, s in enumerate(n.inputs):
            if hasattr(s, "default_value") and i < len(nn.inputs):
                try:
                    nn.inputs[i].default_value = s.default_value
                except Exception:
                    pass
    go = ng.nodes.new("NodeGroupOutput")
    for l in src.links:
        if l.to_node.bl_idname == "ShaderNodeOutputMaterial":
            ng.links.new(mp[l.from_node.name].outputs[l.from_socket.identifier], go.inputs[0])
            continue
        ng.links.new(mp[l.from_node.name].outputs[l.from_socket.identifier], mp[l.to_node.name].inputs[l.to_socket.identifier])
    return ng


def ground_z(x, y):
    g = bpy.data.objects.get("ground")
    if g is None:
        return 0.0
    if "_bvh" not in T.ST:
        dg = bpy.context.evaluated_depsgraph_get()
        T.ST["_bvh"] = BVHTree.FromObject(g, dg)
    hit = T.ST["_bvh"].ray_cast(V((x, y, 50)), V((0, 0, -1)))
    return hit[0].z if hit[0] else 0.0


# ============================================================================ vegetation
TREES = ("pine_tree_01", "fir_tree_01")


VEG = {}


def veg(prefix):
    """Source objects (decimated variants) from tri_cache/veg.blend whose names start with veg_<prefix>."""
    if not VEG:
        path = os.path.join(CACHE, "veg.blend")
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith("veg_")]
        col = bpy.data.collections.new("veg_src")          # not linked to the scene: sources stay invisible
        for o in dst.objects:
            col.objects.link(o)
            c1 = bpy.data.collections.new("vc_" + o.name); c1.objects.link(o); VEG[o.name] = c1
    return [c for n, c in VEG.items() if n.startswith("veg_" + prefix)]


def inst_c(col, loc, rz=0.0, scale=1.0):
    o = bpy.data.objects.new(col.name + "_i", None); T.link(o)
    o.instance_type = 'COLLECTION'; o.instance_collection = col
    o.location = loc; o.rotation_euler.z = math.radians(rz); o.scale = (scale,) * 3
    return o


def forest(center=(0, 0), r_in=14, r_out=45, n=90, seed=2, clear=(), kinds=TREES, h=(13, 19), under=0.6):
    """Scatter real pine/fir trees (instanced variants) in an annulus, avoiding clear [(x,y,r)], plus undergrowth."""
    rng = random.Random(seed)
    src = [c for k in kinds for c in veg(k)]
    placed = []; tries = 0
    while len(placed) < n and tries < n * 30:
        tries += 1
        a = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.uniform(r_in ** 2, r_out ** 2))
        x, y = center[0] + r * math.cos(a), center[1] + r * math.sin(a)
        if any(math.hypot(x - cx, y - cy) < cr for (cx, cy, cr) in clear) or any(math.hypot(x - px, y - py) < 2.6 for (px, py) in placed):
            continue
        placed.append((x, y))
        c = rng.choice(src); hh = c.objects[0].get("height", 16.0)
        inst_c(c, (x, y, ground_z(x, y) - 0.05), rng.uniform(0, 360), rng.uniform(*h) / hh)
    if under:
        shrubs(center, r_in - 2, r_out, int(n * under), seed + 1, clear)
    return placed


def tree(loc, height=16, rz=0.0, kind="pine_tree_01", var=0):
    c = veg(kind)[var % len(veg(kind))]
    return inst_c(c, (loc[0], loc[1], ground_z(loc[0], loc[1]) - 0.05), rz, height / c.objects[0].get("height", 16.0))


def shrubs(center, r_in, r_out, n, seed, clear=()):
    rng = random.Random(seed)
    src = [c for k in ("shrub_01", "shrub_03", "fern_02", "dry_branches", "pine_sapling") for c in veg(k)]
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(r_in, r_out)
        x, y = center[0] + r * math.cos(a), center[1] + r * math.sin(a)
        if any(math.hypot(x - cx, y - cy) < cr for (cx, cy, cr) in clear):
            continue
        inst_c(rng.choice(src), (x, y, ground_z(x, y)), rng.uniform(0, 360), rng.uniform(0.7, 1.3))


# ============================================================================ buildings
def _uv_box(o):
    bpy.context.view_layer.objects.active = o
    for s in bpy.context.selected_objects:
        s.select_set(False)
    o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=2.0); bpy.ops.object.mode_set(mode='OBJECT')


def wall_block(name, c, size, m, holes=()):
    """A solid wall slab with rectangular openings: holes [(cx, cz, w, h)] in the wall's local x/z (wall runs along its
    longest horizontal axis)."""
    o = T.box(name, c, size, m)
    along_x = size[0] >= size[1]
    for i, (hx, hz, hw, hh) in enumerate(holes):
        cut = T.box(f"{name}_cut{i}", (c[0] + (hx if along_x else 0), c[1] + (0 if along_x else hx), hz),
                    (hw if along_x else size[0] * 3, size[1] * 3 if along_x else hw, hh), None)
        md = o.modifiers.new(f"cut{i}", "BOOLEAN"); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.data.objects.remove(cut)
    return o


def crematory(origin=(0, 0, 0), rz=0.0, door_open=0.0, lit=False):
    """The crematory: cinder-block building 11 x 7 m with a low-pitch corrugated roof, a steel door + window on the
    -y face, an office annex (west) with its own door/window, and the steel chimney stack at the NE corner."""
    ox, oy, oz = origin
    blk = T.tex("concrete_block_wall", scale=0.7, tint=(0.85, 0.83, 0.78), name="cinder")
    roofm = T.tex("rusty_corrugated_iron", scale=0.35, name="roof")
    steel = T.tex("rusty_painted_metal", scale=0.8, name="door_steel")
    pipe = T.tex("rusty_metal_02", scale=0.6, name="chimney")
    trim = T.mat("trim", (0.12, 0.11, 0.1), 0.6)
    W, Dp, Hh, t = 11.0, 7.0, 3.3, 0.22
    parts = []
    # main block (door 1.2 m + window on the front face)
    parts.append(wall_block("cr_front", (ox, oy - Dp / 2, oz + Hh / 2), (W, t, Hh), blk,
                            holes=[(1.5, oz + 1.05, 1.2, 2.1), (-1.6, oz + 1.7, 1.4, 0.9), (4.0, oz + 1.25, 2.6, 2.5)]))
    parts.append(wall_block("cr_back", (ox, oy + Dp / 2, oz + Hh / 2), (W, t, Hh), blk, holes=[(3.5, oz + 1.05, 1.0, 2.1)]))
    parts.append(T.box("cr_east", (ox + W / 2, oy, oz + Hh / 2), (t, Dp, Hh), blk))
    parts.append(T.box("cr_west", (ox - W / 2, oy, oz + Hh / 2), (t, Dp, Hh), blk))
    # roof: two shallow slopes with overhang
    for s in (-1, 1):
        r = T.box(f"cr_roof{s}", (ox, oy + s * Dp / 4, oz + Hh + 0.22), (W + 0.6, Dp / 2 + 0.45, 0.05), roofm,
                  rot=(math.radians(-7 * s), 0, 0))
        parts.append(r)
    parts.append(T.box("cr_fascia", (ox, oy - Dp / 2 - 0.36, oz + Hh + 0.02), (W + 0.6, 0.04, 0.22), trim))
    # office annex (lower, west)
    aw, ad, ah = 5.0, 5.5, 2.9; ax = ox - W / 2 - aw / 2
    parts.append(wall_block("of_front", (ax, oy - ad / 2, oz + ah / 2), (aw, t, ah), blk,
                            holes=[(0.9, oz + 1.05, 1.0, 2.1), (-1.2, oz + 1.6, 1.2, 0.9)]))
    parts.append(T.box("of_back", (ax, oy + ad / 2, oz + ah / 2), (aw, t, ah), blk))
    parts.append(T.box("of_west", (ax - aw / 2, oy, oz + ah / 2), (t, ad, ah), blk))
    parts.append(T.box("of_roof", (ax, oy, oz + ah + 0.08), (aw + 0.5, ad + 0.5, 0.08), roofm))
    # doors (steel, hinged) + window frames with dark glass
    dmat = steel
    doors = {}
    for nm, (dx, dy, w_) in {"cr_door": (ox + 1.5, oy - Dp / 2, 1.2), "of_door": (ax + 0.9, oy - ad / 2, 1.0)}.items():
        hinge = T.empty(nm + "_hinge", (dx - w_ / 2, dy - 0.02, oz))
        d = T.box(nm, (dx, dy - 0.02, oz + 1.05), (w_ - 0.04, 0.05, 2.08), dmat); d.parent = hinge
        d.location = V((w_ / 2, 0, 1.05))
        kb = T.cyl(nm + "_knob", (0, 0, 0), 0.03, 0.08, T.mat("chrome", (0.6, 0.58, 0.55), 0.25, 1.0), rot=(math.pi / 2, 0, 0))
        kb.parent = d; kb.location = V((w_ / 2 - 0.12, -0.06, 0))
        hinge.rotation_euler.z = math.radians(-100 * door_open if nm == "cr_door" else 0)
        doors[nm] = hinge; parts += [hinge, d, kb]
    # large roller door on the furnace room (east of the front)
    shut = T.tex("rusty_metal_shutter", scale=0.8, tint=(0.55, 0.57, 0.6), name="shutter")
    parts.append(T.box("roller_door", (ox + 4.0, oy - Dp / 2 + 0.02, oz + 1.25), (2.6, 0.04, 2.5), shut))
    parts.append(T.box("roller_box", (ox + 4.0, oy - Dp / 2 - 0.16, oz + 2.68), (2.8, 0.3, 0.3), steel, bevel=0.02))
    gl = T.mat("dark_glass", (0.02, 0.02, 0.02), 0.08, coat=1.0)
    for (wx, wy, wz, ww, wh) in ((ox - 1.6, oy - Dp / 2, oz + 1.7, 1.4, 0.9), (ax - 1.2, oy - ad / 2, oz + 1.6, 1.2, 0.9)):
        parts.append(T.box("win_glass", (wx, wy, wz), (ww, 0.03, wh), gl))
        for (fx, fz, fw, fh) in ((0, wh / 2, ww + 0.08, 0.06), (0, -wh / 2, ww + 0.12, 0.08), (ww / 2, 0, 0.06, wh), (-ww / 2, 0, 0.06, wh), (0, 0, 0.04, wh)):
            parts.append(T.box("win_frame", (wx + fx, wy - 0.06, wz + fz), (fw, 0.08, fh), trim))
        if lit:
            parts.append(T.box("win_lit", (wx, wy + 0.05, wz), (ww, 0.01, wh), T.emission("winlit", (1.0, 0.6, 0.25), 3.0)))
    # chimney: a plain steel flue (0.36 m), 6.5 m above grade, rust streaks, a 'china hat' rain cap on three legs, a
    # flashing collar at the roof, and three guy wires down to roof anchors
    cx, cy = ox + W / 2 - 1.2, oy + Dp / 2 - 1.2
    flue = T.tex("rusty_metal_03", scale=1.6, tint=(0.75, 0.72, 0.68), name="flue_steel")
    top = oz + Hh + 6.0
    parts.append(T.cyl("chimney", (cx, cy, (oz + Hh + top) / 2), 0.18, top - oz - Hh, flue, verts=32))
    parts.append(T.cyl("chimney_collar", (cx, cy, oz + Hh + 0.32), 0.3, 0.12, steel, verts=32))
    for k in range(3):
        a_ = k * 2.094
        parts.append(T.cyl(f"chim_leg{k}", (cx + 0.16 * math.cos(a_), cy + 0.16 * math.sin(a_), top + 0.12), 0.008, 0.24, steel, verts=6))
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.42, radius2=0.02, depth=0.18, location=(cx, cy, top + 0.32))
    cap = bpy.context.active_object; cap.name = "chimney_cap"; cap.data.materials.append(flue); parts.append(cap)
    wire = T.mat("guy_wire", (0.25, 0.25, 0.25), 0.4, 0.8)
    for k in range(3):
        a_ = 0.5 + k * 2.094; ax_, ay_ = cx + 1.6 * math.cos(a_), cy + 1.6 * math.sin(a_)
        p0 = V((cx, cy, top - 1.2)); p1 = V((ax_, ay_, oz + Hh + 0.3)); d_ = p1 - p0
        g = T.cyl(f"guy{k}", tuple((p0 + p1) / 2), 0.004, d_.length, wire, verts=6); g.rotation_euler = d_.to_track_quat('Z', 'Y').to_euler()
        parts.append(g)
    # concrete pad / step + gutters
    conc = T.tex("concrete_floor_worn_001", scale=0.6, name="pad")
    parts.append(T.box("cr_step", (ox + 1.5, oy - Dp / 2 - 0.45, oz + 0.07), (1.8, 0.8, 0.14), conc))
    parts.append(T.box("cr_apron", (ox + 4.0, oy - Dp / 2 - 1.5, oz + 0.04), (3.4, 3.0, 0.08), conc))
    for o in parts:
        if o.type == 'MESH' and o.data.uv_layers.__len__() == 0:
            pass
    root = T.empty("crematory", (0, 0, 0))
    for o in parts:
        if o.parent is None:
            o.parent = root
    root.rotation_euler.z = math.radians(rz)
    return dict(root=root, doors=doors, chimney=(cx, cy), door_pos=V((ox + 1.5, oy - Dp / 2, oz)),
                office_door=V((ax + 0.9, oy - ad / 2, oz)), W=W, D=Dp)


def shed(origin, rz=0.0, w=7.0, d=5.0, h=2.8, door_open=1.0, interior=True):
    """Storage building: weathered plank siding on a frame, corrugated roof, a big double door on the front (-y)."""
    ox, oy, oz = origin
    sid = T.tex("weathered_plank_siding", scale=0.6, name="siding")
    roofm = T.tex("rusty_corrugated_iron", scale=0.35, name="roof")
    flo = T.tex("concrete_floor_damaged_01", scale=0.5, name="shed_floor")
    t = 0.12; parts = []
    parts.append(wall_block("sh_front", (ox, oy - d / 2, oz + h / 2), (w, t, h), sid, holes=[(0, oz + 1.1, 2.6, 2.3)]))
    parts.append(T.box("sh_back", (ox, oy + d / 2, oz + h / 2), (w, t, h), sid))
    parts.append(T.box("sh_east", (ox + w / 2, oy, oz + h / 2), (t, d, h), sid))
    parts.append(wall_block("sh_west", (ox - w / 2, oy, oz + h / 2), (t, d, h), sid, holes=[(0.8, oz + 1.8, 1.0, 0.6)]))
    parts.append(T.box("sh_roof", (ox, oy, oz + h + 0.25), (w + 0.5, d + 0.6, 0.05), roofm, rot=(math.radians(5), 0, 0)))
    parts.append(T.box("sh_floor", (ox, oy, oz + 0.03), (w - 0.1, d - 0.1, 0.06), flo))
    for s in (-1, 1):
        hinge = T.empty(f"sh_door_h{s}", (ox + s * 1.3, oy - d / 2 - 0.07, oz))
        dd = T.box(f"sh_door{s}", (0, 0, 0), (1.28, 0.05, 2.25), sid); dd.parent = hinge; dd.location = V((-s * 0.64, 0, 1.13))
        hinge.rotation_euler.z = math.radians(s * 105 * door_open)
        parts += [hinge, dd]
    if interior:
        T.point("sh_bulb", (ox, oy, oz + h - 0.3), 40, (1.0, 0.7, 0.4), soft=0.05)
    root = T.empty("shed", (0, 0, 0))
    for o in parts:
        if o.parent is None:
            o.parent = root
    return dict(root=root, inner=((ox - w / 2 + 0.2, oy - d / 2 + 0.2), (ox + w / 2 - 0.2, oy + d / 2 - 0.2)), door=V((ox, oy - d / 2, oz)))


def vault(loc, rz=0.0, lid_off=0.0, name="vault"):
    """Concrete burial vault (outer box + lid), 2.4 x 0.95 x 0.8 m; lid_off slides the lid along its length."""
    con = T.tex("concrete_wall_008", scale=0.8, name="vault_con")
    x, y, z = loc
    piv = T.empty(name, loc)
    body = T.box(name + "_box", (0, 0, 0.36), (2.4, 0.95, 0.72), con, bevel=0.02); body.parent = piv
    inner = T.box(name + "_in", (0, 0, 0.45), (2.25, 0.8, 0.6), None)
    md = body.modifiers.new("hollow", "BOOLEAN"); md.object = inner; md.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier="hollow"); bpy.data.objects.remove(inner)
    lid = T.box(name + "_lid", (lid_off, 0, 0.78), (2.5, 1.03, 0.12), con, bevel=0.03); lid.parent = piv
    piv.rotation_euler.z = math.radians(rz)
    return piv


# ============================================================================ covered remains (never modelled)
def _form(kind="person", L=1.75):
    """Hidden support form (a human-sized mound: feet, shins, hips, chest, head) used only to drape cloth over."""
    def h(u, v):     # u along the length 0..1 (head at 1), v across in metres -> height (m)
        if kind == "person":
            prof = 0.07 + 0.10 * np.exp(-((u - 0.07) / 0.05) ** 2) + 0.06 * np.exp(-((u - 0.3) / 0.12) ** 2) \
                + 0.13 * np.exp(-((u - 0.55) / 0.1) ** 2) + 0.17 * np.exp(-((u - 0.72) / 0.09) ** 2) \
                + 0.12 * np.exp(-((u - 0.92) / 0.05) ** 2)
            wid = 0.17 + 0.07 * np.exp(-((u - 0.68) / 0.14) ** 2) + 0.04 * np.exp(-((u - 0.5) / 0.1) ** 2) \
                - 0.06 * np.exp(-((u - 0.85) / 0.025) ** 2)
        else:
            prof = 0.18 + 0 * u; wid = 0.3 + 0 * u
        return prof * np.clip(1 - (v / wid) ** 2, 0, 1) ** 0.45
    return h


def sheet(name, loc, rz=0.0, L=1.8, Wd=0.9, mat=None, kind="person", drape=0.35, wrinkle=0.016, seed=0, gz=None, hem=True):
    """A sheet / tarp draped over a hidden human-sized form: the form height is dilated and smoothed, then the cloth
    falls to the ground at its edges with soft folds. Nothing of the form is ever visible."""
    rng = np.random.default_rng(seed)
    n_u, n_v = 72, 48
    LL, WW = L + drape * 2, Wd + drape * 2
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=n_u, y_subdivisions=n_v, size=1)
    o = bpy.context.active_object; o.name = name; o.scale = (LL, WW, 1); bpy.ops.object.transform_apply(scale=True)
    f = _form(kind, L)
    co = np.array([v.co[:] for v in o.data.vertices])
    u = co[:, 0] / L + 0.5; v = co[:, 1]
    hgt = np.where((u >= 0) & (u <= 1), f(np.clip(u, 0, 1), v), 0.0)
    # distance outside the form -> droop
    du = np.maximum(np.maximum(-u, u - 1) * L, 0); dv = np.maximum(np.abs(co[:, 1]) - Wd * 0.38, 0)
    dout = np.hypot(du, dv)
    top = hgt.copy()
    top = np.maximum(top, 0.12 * np.exp(-(dout / 0.12) ** 2) * (hgt.max() > 0))
    # folds
    k = rng.random(4) * 6.28
    # folds: a few long creases running off the high points + a soft hem ripple (no regular bumps)
    fold = np.zeros(len(co))
    for q in range(5):
        a = rng.uniform(0, np.pi); c0 = rng.uniform(-0.6, 0.6, 2) * [L / 2, Wd / 2]
        dd = (co[:, 0] - c0[0]) * np.cos(a) + (co[:, 1] - c0[1]) * np.sin(a)
        fold += wrinkle * np.exp(-(dd / rng.uniform(0.03, 0.07)) ** 2) * rng.choice([-1, 1])
    fold += 0.025 * np.exp(-(dout / 0.25) ** 2) * np.sin(np.arctan2(co[:, 1], co[:, 0]) * 7 + k[3]) * (dout > 0.08)
    z = np.maximum(top + fold, 0.004)
    for vv, zz in zip(o.data.vertices, z):
        vv.co.z = zz
    o.data.update()
    # ragged hem: drop the corners so the outline is a cloth, not a rectangle
    keep = np.ones(len(co), bool) if not hem else (np.abs(co[:, 0]) / (LL / 2)) ** 4 + (np.abs(co[:, 1]) / (WW / 2)) ** 4 + rng.random(len(co)) * 0.15 < 1.05
    import bmesh as _bm
    bmm = _bm.new(); bmm.from_mesh(o.data); bmm.verts.ensure_lookup_table()
    _bm.ops.delete(bmm, geom=[bmm.verts[i] for i in np.nonzero(~keep)[0]], context='VERTS'); bmm.to_mesh(o.data); bmm.free()
    sm = o.modifiers.new("smooth", "SMOOTH"); sm.factor = 0.8; sm.iterations = 4
    tx = bpy.data.textures.new(name + "_n", 'CLOUDS'); tx.noise_scale = 0.35
    dp = o.modifiers.new("cloth_noise", "DISPLACE"); dp.texture = tx; dp.strength = wrinkle * 0.8; dp.texture_coords = 'OBJECT'
    sm2 = o.modifiers.new("smooth2", "SMOOTH"); sm2.factor = 0.6; sm2.iterations = 2
    so = o.modifiers.new("solid", "SOLIDIFY"); so.thickness = 0.004
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat or cloth_white())
    gz = ground_z(loc[0], loc[1]) if gz is None else gz
    o.location = (loc[0], loc[1], gz + (loc[2] if len(loc) > 2 else 0)); o.rotation_euler.z = math.radians(rz)
    return o


def leaves(center, radius, n, z_fn=None, seed=0, name="leaf"):
    """Scatter fallen leaves (small curled blades, browns) on top of whatever is below (ray-cast onto sheets/ground)."""
    rng = random.Random(seed)
    cols = [(0.28, 0.14, 0.05), (0.35, 0.2, 0.07), (0.2, 0.1, 0.04), (0.42, 0.28, 0.1)]
    mats = [T.mat(f"leaf{i}", c, 0.7) for i, c in enumerate(cols)]
    dg = bpy.context.evaluated_depsgraph_get()
    for i in range(n):
        a = rng.uniform(0, 6.283); r = radius * math.sqrt(rng.random())
        x, y = center[0] + r * math.cos(a), center[1] + r * math.sin(a)
        hit = bpy.context.scene.ray_cast(dg, V((x, y, 5.0)), V((0, 0, -1)))
        z = hit[1].z if hit[0] else ground_z(x, y)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z + 0.006))
        o = bpy.context.active_object; o.name = name; o.scale = (rng.uniform(0.08, 0.13), rng.uniform(0.04, 0.065), 1)
        o.rotation_euler = (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 6.283))
        sd = o.modifiers.new("curl", "SIMPLE_DEFORM"); sd.deform_method = 'BEND'; sd.angle = rng.uniform(0.3, 1.2); sd.deform_axis = 'X'
        o.data.materials.append(rng.choice(mats))


def weigh_down(sheet_obj, n=3, seed=0):
    """Rocks and a branch holding a tarp's edges down (what you see on tarps left outside)."""
    rng = random.Random(seed)
    bpy.context.view_layer.update()
    m = sheet_obj.matrix_world
    for k in range(n):
        ang = rng.uniform(0, 6.283)
        p = m @ V((0.95 * math.cos(ang) * 1.0, 0.55 * math.sin(ang), 0.0))
        T.model("stone_01", (p.x, p.y, ground_z(p.x, p.y)), rng.uniform(0, 360), height=rng.uniform(0.1, 0.16))
    p = m @ V((rng.uniform(-0.6, 0.6), 0.5, 0))
    piv, _ = T.model("dry_branches_medium_01", (p.x, p.y, ground_z(p.x, p.y)), rng.uniform(0, 360), height=0.12)


def cloth_white(name="sheet_white", c=(0.62, 0.6, 0.56), dirt=0.35):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*[x * (1 - dirt) * k for x, k in zip(c, (1.0, 0.85, 0.65))], 1)
    ramp.color_ramp.elements[1].color = (*c, 1); ramp.color_ramp.elements[0].position = 0.35
    L.new(nz.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.85; p.inputs['Sheen Weight'].default_value = 0.4
    return m


def tarp_mat(c=(0.07, 0.085, 0.1)):
    """Woven polyethylene tarp: blue, slightly glossy, with a fine weave bump."""
    m = bpy.data.materials.get("tarp_poly2")
    if m:
        return m
    m = bpy.data.materials.new("tarp_poly2"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = 0.42; p.inputs['Coat Weight'].default_value = 0.3
    w = N.new("ShaderNodeTexWave"); w.inputs['Scale'].default_value = 400; bm_ = N.new("ShaderNodeBump"); bm_.inputs['Strength'].default_value = 0.15
    L.new(w.outputs['Fac'], bm_.inputs['Height']); L.new(bm_.outputs['Normal'], p.inputs['Normal'])
    return m


def body_bag(name, loc, rz=0.0, L=2.0, z0=None, color=(0.05, 0.05, 0.055), tag=True):
    """A closed vinyl body bag: smooth capsule over the hidden form, a zip seam along the top."""
    o = sheet(name, (loc[0], loc[1], 0), rz, L=L - 0.2, Wd=0.8, drape=0.1, wrinkle=0.004,
              mat=T.mat("bag_vinyl", color, 0.32, coat=0.7), seed=hash(name) % 99, gz=z0, hem=False)
    o.modifiers["smooth"].iterations = 20
    bpy.context.view_layer.update()
    # zip seam: a thin dark bead along the top ridge, following the evaluated surface
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg)
    bvh = BVHTree.FromObject(o, dg)
    pts = []
    for t in np.linspace(-0.45, 0.45, 40):
        p_local = V((t * (L - 0.2), 0.0, 1.0))
        hit = bvh.ray_cast(o.matrix_world @ p_local, V((0, 0, -1)))
        if hit[0]:
            pts.append(hit[0] + V((0, 0, 0.004)))
    if len(pts) > 2:
        cu = bpy.data.curves.new(name + "_zip", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
        z = bpy.data.objects.new(name + "_zip", cu); T.link(z); cu.materials.append(T.mat("zip", (0.01, 0.01, 0.01), 0.4))
        z.parent = o; z.matrix_parent_inverse = o.matrix_world.inverted()
    return o


def tag(name, loc, rz=0.0, accent=False, text_mat=None):
    """Manila ID tag on a string (blank face: numbers are added in post if ever needed)."""
    mm = T.mat("tag_manila", (0.62, 0.52, 0.3), 0.8) if not accent else T.mat("seldom_yellow", T.YEL, 0.4, emit=T.YEL, estr=1.2)
    t = T.box(name, loc, (0.06, 0.003, 0.11), mm, rot=(0, 0, math.radians(rz)))
    T.cyl(name + "_string", (loc[0], loc[1], loc[2] + 0.1), 0.0012, 0.12, T.mat("string", (0.5, 0.48, 0.42), 0.9), verts=6)
    return t


def gurney(loc, rz=0.0, bag=True, name="gurney"):
    """Folding steel morgue gurney with a closed body bag on it."""
    x, y, z = loc
    st = T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.35, 1.0)
    piv = T.empty(name, loc)
    top = T.box(name + "_top", (0, 0, 0.82), (2.0, 0.62, 0.04), st, bevel=0.01); top.parent = piv
    for sx in (-0.9, 0.9):
        for sy in (-0.27, 0.27):
            l = T.cyl(name + "_leg", (sx, sy, 0.45), 0.016, 0.76, st, verts=10); l.parent = piv
            w = T.cyl(name + "_wheel", (sx, sy, 0.06), 0.06, 0.03, T.mat("rubber", (0.02, 0.02, 0.02), 0.8), verts=16,
                      rot=(math.pi / 2, 0, 0)); w.parent = piv
    for sy in (-0.27, 0.27):
        r = T.cyl(name + "_rail", (0, sy, 0.3), 0.014, 1.8, st, verts=10, rot=(0, math.pi / 2, 0)); r.parent = piv
    piv.rotation_euler.z = math.radians(rz)
    bpy.context.view_layer.update()
    if bag:
        b = body_bag(name + "_bag", (0, 0, 0), 0, L=1.95, z0=0.84); b.parent = piv; b.location = (0, 0, 0.84)
        t = tag(name + "_tag", (1.02, 0.18, 0.78)); t.parent = piv
    return piv


# ============================================================================ vehicles (modelled to scale, real PBR)
def _car_paint(c, name):
    return T.mat(name, c, 0.28, 0.0, coat=1.0)


def _wheel(name, c, r=0.36, w=0.24, rot=0.0):
    """Tyre (bevelled, rounded shoulders, tread rings) + steel rim + chrome hub cap. Axle along y (rot=0) or x (rot=pi/2)."""
    ax = V((0, 1, 0)) if abs(rot) < 0.1 else V((1, 0, 0))
    sg = 1 if (c[1] if abs(rot) < 0.1 else c[0]) > 0 else -1
    tm = T.mat("tyre", (0.025, 0.025, 0.025), 0.75)
    tyre = T.cyl(name + "_tyre", c, r, w, tm, verts=48, rot=(math.pi / 2, 0, rot))
    bv = tyre.modifiers.new("bev", "BEVEL"); bv.width = r * 0.18; bv.segments = 5
    out = []
    for k in (-0.25, 0.0, 0.25):            # tread grooves
        g = T.cyl(name + "_tread", tuple(V(c) + ax * k * w), r + 0.002, 0.012, T.mat("tread", (0.01, 0.01, 0.01), 0.9), verts=48, rot=(math.pi / 2, 0, rot))
        out.append(g)
    rim = T.cyl(name + "_rim", tuple(V(c) + ax * sg * (w / 2 - 0.01)), r * 0.62, 0.03, T.mat("rim_steel", (0.5, 0.5, 0.48), 0.3, 1.0), verts=40, rot=(math.pi / 2, 0, rot))
    dish = T.cyl(name + "_dish", tuple(V(c) + ax * sg * (w / 2 - 0.025)), r * 0.5, 0.02, T.mat("rim_dark", (0.08, 0.08, 0.08), 0.5, 0.5), verts=40, rot=(math.pi / 2, 0, rot))
    hub = T.cyl(name + "_hub", tuple(V(c) + ax * sg * (w / 2 + 0.005)), r * 0.2, 0.03, T.mat("chrome", (0.6, 0.58, 0.55), 0.25, 1.0), verts=24, rot=(math.pi / 2, 0, rot))
    return [tyre, rim, dish, hub] + out


def _rounded(name, verts_xz, width, mat, bevel=0.06, segs=4):
    """Extrude a side profile (x, z polygon) across the width (y) and bevel all edges: car bodies from real profiles."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x, -width / 2, z)) for (x, z) in verts_xz]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += width
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); T.link(o)
    b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = segs; b.limit_method = 'ANGLE'
    o.modifiers.new("wn", "WEIGHTED_NORMAL")
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return o


def van(loc, rz=0.0, color=(0.75, 0.74, 0.7), side_open=0.0, name="van"):
    import vehicles as VH
    return VH.cargo_van(loc, rz, color=color, side_open=side_open, name=name)


def _van_old(loc, rz=0.0, color=(0.75, 0.74, 0.7), side_open=0.0, name="van"):
    """1990s full-size cargo van (Ford Econoline class): 5.4 x 2.0 x 2.1 m, short hood, sliding side door."""
    paint = _car_paint(color, name + "_paint")
    gl = T.mat("auto_glass", (0.03, 0.035, 0.04), 0.03, coat=1.0)
    blk = T.mat("trim_black", (0.03, 0.03, 0.03), 0.5)
    chrome = T.mat("chrome", (0.6, 0.58, 0.55), 0.25, 1.0)
    piv = T.empty(name, (0, 0, 0)); P = []
    prof = [(-2.7, 0.35), (-2.7, 2.05), (1.25, 2.08), (1.75, 1.55), (2.65, 1.15), (2.7, 0.35)]
    body = _rounded(name + "_body", prof, 2.0, paint, 0.08); P.append(body)
    # windshield + side windows (cab), rear doors seam, sliding door seam, bumpers, lights, mirrors
    P.append(T.box(name + "_ws", (1.52, 0, 1.83), (0.02, 1.7, 0.62), gl, rot=(0, math.radians(-42), 0)))
    for s in (-1, 1):
        P.append(T.box(name + "_cabwin", (0.85, s * 1.005, 1.62), (0.75, 0.02, 0.5), gl))
        P.append(T.box(name + "_mirror", (1.25, s * 1.16, 1.55), (0.12, 0.2, 0.26), blk))
        P.append(T.box(name + "_seam", (0.4, s * 1.002, 1.1), (0.015, 0.01, 1.6), blk))
    P.append(T.box(name + "_rearwin", (-2.705, 0, 1.6), (0.02, 1.6, 0.45), gl))
    P.append(T.box(name + "_rearseam", (-2.705, 0, 1.15), (0.012, 0.012, 1.6), blk))
    P.append(T.box(name + "_fbump", (2.72, 0, 0.45), (0.14, 2.02, 0.2), chrome, bevel=0.03))
    P.append(T.box(name + "_rbump", (-2.75, 0, 0.45), (0.14, 2.02, 0.2), chrome, bevel=0.03))
    P.append(T.box(name + "_grille", (2.71, 0, 0.82), (0.04, 1.2, 0.32), blk))
    for s in (-1, 1):
        P.append(T.box(name + "_head", (2.7, s * 0.78, 0.82), (0.05, 0.3, 0.2), T.mat("headlens", (0.7, 0.68, 0.6), 0.1)))
        P.append(T.box(name + "_tail", (-2.71, s * 0.9, 1.0), (0.04, 0.12, 0.35), T.mat("tail_lens", (0.4, 0.05, 0.03), 0.2)))
    for (x, s) in ((1.75, 1), (1.75, -1), (-1.6, 1), (-1.6, -1)):
        P += _wheel(f"{name}_w{x}{s}", (x, s * 0.88, 0.37))
    # sliding side door (passenger side, +y): opened slides back 1.1 m and steps out 0.1 m, showing the dark interior
    if side_open:
        P.append(T.box(name + "_sdoor", (-0.3 - 1.1 * side_open, -1.06, 1.1), (1.3, 0.04, 1.6), paint, bevel=0.02))
        hole = T.box(name + "_hole", (-0.3, -1.0, 1.1), (1.2, 0.2, 1.55), None)
        md = body.modifiers.new("door", "BOOLEAN"); md.object = hole; md.operation = 'DIFFERENCE'
        bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier="door"); bpy.data.objects.remove(hole)
        P.append(T.box(name + "_inside", (-0.6, 0, 0.36), (3.6, 1.9, 0.02), T.mat("van_floor", (0.05, 0.05, 0.05), 0.7)))
    for o in P:
        o.parent = piv
    piv.location = loc; piv.rotation_euler.z = math.radians(rz)
    return piv


def hearse(loc, rz=0.0, color=(0.03, 0.03, 0.035), rear_open=0.0, name="hearse"):
    import vehicles as VH
    p = VH.funeral_coach(loc, rz, color=color, rear_open=rear_open, name=name)
    return dict(piv=p, deck=(-1.6, 0, 0.63))


def _hearse_old(loc, rz=0.0, color=(0.03, 0.03, 0.035), rear_open=0.0, name="hearse"):
    """Older Cadillac-style funeral coach: long 6.1 m body, landau panel with S-bar, rear door hinged at the top-left
    side (opens sideways), curtained side glass."""
    paint = _car_paint(color, name + "_paint")
    gl = T.mat("auto_glass", (0.03, 0.035, 0.04), 0.03, coat=1.0)
    chrome = T.mat("chrome", (0.6, 0.58, 0.55), 0.25, 1.0)
    curtain = T.mat("curtain", (0.25, 0.24, 0.2), 0.9)
    piv = T.empty(name, (0, 0, 0)); P = []
    prof = [(-3.05, 0.42), (-3.08, 0.95), (-2.95, 1.55), (1.0, 1.58), (1.45, 1.05), (3.05, 0.92), (3.1, 0.42)]
    body = _rounded(name + "_body", prof, 1.95, paint, 0.07); P.append(body)
    P.append(T.box(name + "_ws", (1.2, 0, 1.33), (0.02, 1.62, 0.55), gl, rot=(0, math.radians(-50), 0)))
    for s in (-1, 1):
        P.append(T.box(name + "_frontwin", (0.55, s * 0.978, 1.3), (0.8, 0.02, 0.4), gl))
        P.append(T.box(name + "_sidewin", (-1.1, s * 0.978, 1.3), (1.7, 0.02, 0.4), gl))
        P.append(T.box(name + "_curt", (-1.1, s * 0.96, 1.3), (1.65, 0.01, 0.38), curtain))
        P.append(T.box(name + "_landau", (-2.4, s * 0.98, 1.3), (0.9, 0.02, 0.42), T.mat("landau_vinyl", (0.02, 0.02, 0.02), 0.6)))
        sb = T.cyl(name + "_sbar", (-2.4, s * 0.995, 1.3), 0.018, 0.75, chrome, verts=10, rot=(0, math.radians(70), 0)); P.append(sb)
        P.append(T.box(name + "_trim", (0, s * 0.985, 0.8), (6.0, 0.015, 0.03), chrome))
    P.append(T.box(name + "_fbump", (3.12, 0, 0.5), (0.14, 1.98, 0.18), chrome, bevel=0.03))
    P.append(T.box(name + "_rbump", (-3.12, 0, 0.5), (0.14, 1.98, 0.18), chrome, bevel=0.03))
    P.append(T.box(name + "_grille", (3.11, 0, 0.72), (0.04, 1.3, 0.24), chrome))
    for s in (-1, 1):
        P.append(T.box(name + "_tail", (-3.09, s * 0.85, 0.85), (0.04, 0.1, 0.45), T.mat("tail_lens", (0.4, 0.05, 0.03), 0.2)))
    for (x, s) in ((2.0, 1), (2.0, -1), (-1.9, 1), (-1.9, -1)):
        P += _wheel(f"{name}_w{x}{s}", (x, s * 0.86, 0.38), r=0.37)
    # rear door: cut the rear opening, door hinged on the -y side
    hole = T.box(name + "_hole", (-3.05, 0, 1.0), (0.3, 1.55, 1.0), None)
    md = body.modifiers.new("rear", "BOOLEAN"); md.object = hole; md.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier="rear"); bpy.data.objects.remove(hole)
    hinge = T.empty(name + "_rearhinge", (-3.07, -0.8, 0)); hinge.parent = piv
    door = T.box(name + "_reardoor", (0, 0.78, 1.0), (0.05, 1.55, 1.0), paint, bevel=0.02); door.parent = hinge
    dgl = T.box(name + "_reargl", (-0.03, 0.78, 1.25), (0.02, 1.3, 0.38), gl); dgl.parent = hinge
    hinge.rotation_euler.z = math.radians(100 * rear_open)
    P.append(T.box(name + "_deck", (-1.6, 0, 0.62), (2.9, 1.6, 0.02), T.mat("deck_carpet", (0.06, 0.05, 0.04), 0.9)))
    P.append(T.box(name + "_inner_dark", (-1.6, 0, 1.0), (2.9, 1.7, 0.85), T.mat("void_dark", (0.008, 0.008, 0.008), 0.9)))
    for o in P:
        o.parent = piv
    piv.location = loc; piv.rotation_euler.z = math.radians(rz)
    return dict(piv=piv, deck=(-1.6, 0, 0.63))


def propane_truck(loc, rz=0.0, name="bobtail", lights=True):
    """Propane bobtail: conventional cab, a 3,000-gallon steel tank on the frame, rear hose reel + meter cabinet."""
    cab_paint = _car_paint((0.55, 0.53, 0.5), name + "_cab")
    tankm = T.mat("tank_white", (0.7, 0.7, 0.68), 0.3, 0.0, coat=0.6)
    blk = T.mat("trim_black", (0.03, 0.03, 0.03), 0.5)
    chrome = T.mat("chrome", (0.6, 0.58, 0.55), 0.25, 1.0)
    gl = T.mat("auto_glass", (0.03, 0.035, 0.04), 0.03, coat=1.0)
    piv = T.empty(name, (0, 0, 0)); P = []
    import vehicles as VH
    P += VH.bobtail_cab(name, cab_paint, VH.M())
    if lights:
        for sd in (-1, 1):
            P.append(T.spot(name + "_beam", (4.3, sd * 0.85, 1.25), (14, sd * 0.85, 0.0), 2500, (1.0, 0.88, 0.65), 45, 0.5))
    P.append(T.box(name + "_frame", (-0.2, 0, 0.7), (7.4, 1.0, 0.25), blk))
    tank = T.cyl(name + "_tank", (-0.9, 0, 1.68), 0.92, 4.6, tankm, verts=48, rot=(0, math.pi / 2, 0)); P.append(tank)
    for s in (-1, 1):
        cap = T.sphere(name + "_head" + str(s), (-0.9 + s * 2.3, 0, 1.68), 0.92, tankm, scale=(0.35, 1, 1), seg=40); P.append(cap)
    for x in (-2.4, -0.9, 0.6):
        P.append(T.box(name + "_saddle", (x, 0, 0.95), (0.2, 1.7, 0.3), blk))
    P.append(T.box(name + "_dome", (-0.9, 0, 2.66), (0.7, 0.5, 0.12), chrome))
    # rear compartment (open at the back) with a real-looking hose reel: two spoked flanges, a drum wound with
    # coils of black delivery hose, the hose end dropping to a brass nozzle hung on a hook, and a round meter dial
    grey = T.mat("cab_grey", (0.35, 0.35, 0.33), 0.5, 0.3)
    for sy_ in (-1, 1):
        P.append(T.box(name + "_cmp_side", (-3.65, sy_ * 1.08, 1.3), (0.8, 0.04, 1.3), grey))
    P.append(T.box(name + "_cmp_top", (-3.65, 0, 1.97), (0.8, 2.2, 0.04), grey))
    P.append(T.box(name + "_cmp_floor", (-3.65, 0, 0.67), (0.8, 2.2, 0.04), grey))
    P.append(T.box(name + "_cmp_back", (-3.27, 0, 1.3), (0.04, 2.2, 1.3), grey))
    reelm = T.mat("reel_red", (0.35, 0.06, 0.03), 0.45, 0.3)
    hosem = T.mat("hose", (0.025, 0.025, 0.025), 0.55)
    rx, rz_ = -3.7, 1.3
    for sy_ in (-0.42, 0.42):
        P.append(T.cyl(name + "_flange", (rx, sy_, rz_), 0.5, 0.025, reelm, verts=48, rot=(math.pi / 2, 0, 0)))
        for k in range(6):
            a_ = k * math.pi / 3
            sp = T.box(name + "_spoke", (rx + 0.25 * math.cos(a_), sy_ * 1.04, rz_ + 0.25 * math.sin(a_)), (0.5, 0.02, 0.035), reelm)
            sp.rotation_euler = (0, -a_, 0)
            P.append(sp)
    P.append(T.cyl(name + "_drum", (rx, 0, rz_), 0.17, 0.82, reelm, verts=32, rot=(math.pi / 2, 0, 0)))
    for i in range(7):
        for j in range(3):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.2 + j * 0.055, minor_radius=0.026, major_segments=48, minor_segments=10,
                                             location=(rx, -0.36 + i * 0.12, rz_), rotation=(math.pi / 2, 0, 0))
            t_ = bpy.context.active_object; t_.name = name + "_coil"; t_.data.materials.append(hosem); bpy.ops.object.shade_smooth(); P.append(t_)
    hz = T.cyl(name + "_hose_drop", (rx - 0.38, -0.2, 0.95), 0.026, 0.7, hosem, verts=12); P.append(hz)
    P.append(T.cyl(name + "_nozzle", (rx - 0.38, -0.2, 0.56), 0.035, 0.14, T.mat("brass", (0.6, 0.45, 0.25), 0.3, 1.0), verts=16))
    P.append(T.box(name + "_lever", (rx - 0.42, -0.2, 0.6), (0.04, 0.02, 0.1), T.mat("lever_red", (0.4, 0.05, 0.03), 0.4)))
    P.append(T.cyl(name + "_meter", (-4.02, 0.78, 1.65), 0.13, 0.05, T.mat("meter_rim", (0.08, 0.08, 0.08), 0.4, 0.5), verts=32, rot=(0, math.pi / 2, 0)))
    P.append(T.cyl(name + "_meter_face", (-4.05, 0.78, 1.65), 0.11, 0.01, T.mat("meter_face", (0.8, 0.78, 0.7), 0.4), verts=32, rot=(0, math.pi / 2, 0)))
    P.append(T.box(name + "_meter_needle", (-4.06, 0.78, 1.68), (0.004, 0.006, 0.08), T.mat("needle", (0.3, 0.02, 0.02), 0.4)))
    P.append(T.box(name + "_rbump", (-4.0, 0, 0.6), (0.15, 2.3, 0.2), chrome))
    for (x, s) in ((3.4, 1), (3.4, -1), (-1.8, 1), (-1.8, -1)):
        P += _wheel(f"{name}_w{x}{s}", (x, s * 1.0, 0.5), r=0.5, w=0.3)
    for o in P:
        o.parent = piv
    piv.location = loc; piv.rotation_euler.z = math.radians(rz)
    return piv


def patrol_car(loc, rz=0.0, lights_on=True, name="patrol"):
    import vehicles as VH
    return VH.police_sedan(loc, rz, lights_on=lights_on, name=name)


def _patrol_old(loc, rz=0.0, lights_on=True, name="patrol"):
    """2000-era sheriff's sedan (Crown Victoria class), two-tone, roof light bar (blue/amber emissive)."""
    paint = _car_paint((0.7, 0.7, 0.68), name + "_paint")
    dark = _car_paint((0.06, 0.06, 0.07), name + "_dark")
    gl = T.mat("auto_glass", (0.03, 0.035, 0.04), 0.03, coat=1.0)
    chrome = T.mat("chrome", (0.6, 0.58, 0.55), 0.25, 1.0)
    piv = T.empty(name, (0, 0, 0)); P = []
    low = _rounded(name + "_low", [(-2.65, 0.35), (-2.7, 0.95), (2.65, 0.92), (2.7, 0.35)], 1.95, paint, 0.08)
    cabin = _rounded(name + "_cabin", [(-1.55, 0.92), (-1.0, 1.42), (0.55, 1.42), (1.25, 0.92)], 1.62, dark, 0.07)
    P += [low, cabin]
    P.append(T.box(name + "_ws", (0.9, 0, 1.17), (0.02, 1.4, 0.55), gl, rot=(0, math.radians(-55), 0)))
    P.append(T.box(name + "_bw", (-1.28, 0, 1.17), (0.02, 1.4, 0.5), gl, rot=(0, math.radians(50), 0)))
    for s in (-1, 1):
        P.append(T.box(name + "_sw", (-0.2, s * 0.8, 1.17), (1.6, 0.02, 0.38), gl))
    P.append(T.box(name + "_bar", (-0.2, 0, 1.5), (0.3, 1.3, 0.1), T.mat("bar_base", (0.05, 0.05, 0.05), 0.5)))
    for s, col in ((-1, (0.05, 0.25, 1.0)), (1, (1.0, 0.45, 0.05))):
        e = T.emission(f"bar_{s}", col, 25.0 if lights_on else 0.3)
        P.append(T.box(name + f"_lamp{s}", (-0.2, s * 0.35, 1.58), (0.26, 0.55, 0.1), e))
        if lights_on:
            pl = T.point(name + f"_glow{s}", (-0.2, s * 0.6, 1.7), 120, col, soft=0.3); P.append(pl)
    P.append(T.box(name + "_fb", (2.75, 0, 0.45), (0.12, 1.95, 0.18), chrome))
    P.append(T.box(name + "_rb", (-2.75, 0, 0.45), (0.12, 1.95, 0.18), chrome))
    for (x, s) in ((1.6, 1), (1.6, -1), (-1.5, 1), (-1.5, -1)):
        P += _wheel(f"{name}_w{x}{s}", (x, s * 0.85, 0.35), r=0.34)
    for o in P:
        o.parent = piv
    piv.location = loc; piv.rotation_euler.z = math.radians(rz)
    return piv


def propane_pig(loc, rz=0.0, name="pig"):
    """1,000-gallon horizontal propane storage tank ('pig'): white steel capsule 3.0 m x 1.0 m on two concrete
    blocks, valve dome with a hinged cover, gauge, and the fill valve on the end."""
    x, y, z = loc
    white = T.mat("pig_white", (0.62, 0.62, 0.6), 0.35, coat=0.5)
    con = T.tex("concrete_wall_008", scale=0.8, name="vault_con")
    piv = T.empty(name, loc); P = []
    P.append(T.cyl(name + "_shell", (0, 0, 0.95), 0.5, 2.1, white, verts=48, rot=(0, math.pi / 2, 0)))
    for s_ in (-1, 1):
        P.append(T.sphere(name + "_end", (s_ * 1.05, 0, 0.95), 0.5, white, scale=(0.45, 1, 1), seg=40))
        P.append(T.box(name + "_block", (s_ * 0.8, 0, 0.22), (0.35, 0.8, 0.44), con, bevel=0.01))
        P.append(T.box(name + "_saddle", (s_ * 0.8, 0, 0.5), (0.12, 0.7, 0.12), T.mat("rust_steel", (0.15, 0.08, 0.04), 0.7, 0.4)))
    P.append(T.cyl(name + "_dome", (0, 0, 1.48), 0.22, 0.12, T.mat("dome_grey", (0.45, 0.45, 0.43), 0.4, 0.5), verts=32))
    P.append(T.box(name + "_domecap", (0.05, 0, 1.56), (0.46, 0.46, 0.03), T.mat("dome_grey", (0.45, 0.45, 0.43), 0.4, 0.5), bevel=0.01))
    P.append(T.cyl(name + "_valve", (1.52, 0, 1.05), 0.04, 0.12, T.mat("brass", (0.6, 0.45, 0.25), 0.3, 1.0), verts=12, rot=(0, math.pi / 2, 0)))
    for o in P:
        o.parent = piv
    piv.rotation_euler.z = math.radians(rz)
    return piv


# ============================================================================ the property (TSP)
def property_tsp(trees=110, covered=True, vehicles=True, police=0, morgue=False, flags=0, door_open=0.0, dusk=True, seed=4):
    """Build the whole Tri-State property; returns anchor points for shots."""
    mask = ground_mask(os.path.join(CACHE, "tsp_mask.png"), 140, 1024,
                       rects=[(-16, -9, 10, -3.5), (-12, -3.5, -8, 4), (7, -6, 12, 3)],
                       lines=[((-2, -6), (-6, -40), 4.2), ((-6, -40), (-14, -70), 4.2)])
    g = ground(140, (0, 0), mask, a="forest_leaves_02", b="gravel_floor_02")
    cr = crematory((0, 0, 0), 0, door_open=door_open)
    sh = shed((-17, 5, 0), 0)
    A = dict(cr=cr, shed=sh)
    propane_pig((9.0, 1.5, 0), 90); A["tank"] = V((9.0, 1.5, 0))
    for k, (x, y, r) in enumerate([(-6.8, 4.2, 20), (-5.9, 4.4, 0)]):
        T.model("barrel_03", (x, y, 0), r, height=0.9)
    T.model("hand_truck", (-4.5, 4.3, 0), 160, height=1.2)
    T.model("metal_jerrycan", (7.2, -3.9, 0), 30, height=0.45)
    T.model("old_tyre", (-9.5, 6.2, 0), 0, height=0.25)
    T.model("trashbag", (6.2, 4.5, 0), 0)
    # vaults by the woods (north-east)
    A["vaults"] = []
    for i in range(4):
        x, y = 13.5 + i * 1.4, 11.5 + i * 0.15
        A["vaults"].append(vault((x, y, ground_z(x, y)), 90 + random.Random(i).uniform(-4, 4), lid_off=0.7 if i == 1 else 0.0, name=f"vault{i}"))
    # covered shapes along the tree line behind the building
    A["covered"] = []
    if covered:
        rng = random.Random(seed)
        for i, (x, y) in enumerate([(-3, 9.5), (-1.2, 10.4), (1.5, 9.8), (3.2, 11.2), (-4.8, 11.6), (5.4, 10.0), (0.2, 12.4)]):
            mat_ = cloth_white() if i % 3 else tarp_mat()
            sh_ = cloth_tarp(f"cover{i}", (x, y), rng.uniform(0, 180), mat=tarp_mat() if i % 3 else cloth_white(), seed=i, size=(2.15, 1.15))
            A["covered"].append(sh_)
            weigh_down(sh_, 3, seed=i)
        for i, o in enumerate(A["covered"]):
            leaves((o.location.x, o.location.y), 1.1, 26, seed=i)
    if vehicles:
        A["hearse"] = hearse((-12.0, -9.5, 0), 200, rear_open=0.9)
        A["van"] = van((-14.5, -3.5, 0), 250, color=(0.86, 0.86, 0.85), side_open=1.0)
    A["police"] = []
    for i in range(police):
        x, y = -4.5 - i * 1.0, -12 - i * 7.0
        A["police"].append(patrol_car((x, y, ground_z(x, y)), 75 + i * 5, name=f"patrol{i}"))
    A["trees"] = forest((0, 0), 13, 60, trees, seed, clear=[(-2, -10, 6), (-5, -30, 4.5), (-8, -50, 4.5), (-17, 5, 6), (15, 11, 4)])
    # tree line close behind the building (where the covered shapes lie)
    rng = random.Random(seed + 7)
    for i, x in enumerate(np.linspace(-12, 12, 9)):
        y = 13.5 + rng.uniform(0, 3)
        tree((x + rng.uniform(-1, 1), y), rng.uniform(14, 18), rng.uniform(0, 360), var=i)
    return A


def _hidden_form(name, z0, L=1.78):
    """Collider only (deleted after the sim): a lying human-length form - head, shoulders/chest, hips, legs, feet -
    so the cloth drapes with real head/shoulder/feet bumps. Built along +x (head at +x), centred at the origin."""
    parts = []
    def add(o):
        o.name = name + "_col"; parts.append(o); return o
    m = None
    add(T.sphere("c", (0.78, 0, z0 + 0.11), 0.11, m, scale=(1.05, 0.9, 0.95)))                 # head
    add(T.box("c", (0.42, 0, z0 + 0.12), (0.5, 0.44, 0.22), m, bevel=0.08))                       # chest/shoulders
    add(T.box("c", (0.02, 0, z0 + 0.1), (0.36, 0.38, 0.19), m, bevel=0.07))                       # hips
    for s in (-1, 1):
        add(T.cyl("c", (-0.42, s * 0.1, z0 + 0.07), 0.07, 0.5, m, verts=16, rot=(0, math.pi / 2, 0)))   # thighs
        add(T.cyl("c", (-0.78, s * 0.1, z0 + 0.055), 0.055, 0.3, m, verts=16, rot=(0, math.pi / 2, 0)))  # shins
        add(T.box("c", (-0.9, s * 0.11, z0 + 0.1), (0.08, 0.09, 0.2), m, bevel=0.03))              # feet up
    for o in parts:
        bpy.context.view_layer.objects.active = o
        o.modifiers.new("col", "COLLISION")
        o.collision.thickness_outer = 0.01
    return parts


def cloth_tarp(name, loc, rz=0.0, mat=None, size=(2.5, 1.7), res=(56, 38), gz=None, seed=0, frames=70):
    """A real cloth simulation: a tarp/sheet dropped over a hidden human-length form onto the ground, then frozen.
    Head/shoulder/feet bumps and folds to the ground; the form is deleted afterwards (nothing beneath is ever shown)."""
    sc = bpy.context.scene
    gz = ground_z(loc[0], loc[1]) if gz is None else gz
    col = _hidden_form(name, 0.0)
    gr = T.plane(name + "_gcol", (0, 0, 0), (4, 3), None); gr.modifiers.new("col", "COLLISION"); gr.collision.thickness_outer = 0.005
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res[0], y_subdivisions=res[1], size=1, location=(0, 0, 0.55))
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True)
    rng = random.Random(seed)
    for v in o.data.vertices:        # slight initial wrinkle so folds don't come out symmetric
        v.co.z += rng.uniform(-0.01, 0.01)
    cl = o.modifiers.new("cloth", "CLOTH"); cs = cl.settings
    cs.quality = 6; cs.mass = 0.4; cs.tension_stiffness = 15; cs.compression_stiffness = 15; cs.bending_stiffness = 0.6
    cs.air_damping = 1.5
    cl.collision_settings.distance_min = 0.008; cl.collision_settings.use_self_collision = False
    cl.point_cache.frame_start = 1; cl.point_cache.frame_end = frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    bpy.context.view_layer.objects.active = o
    for s_ in bpy.context.selected_objects:
        s_.select_set(False)
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="cloth")
    sc.frame_set(1)
    for c in col + [gr]:
        bpy.data.objects.remove(c, do_unlink=True)
    so = o.modifiers.new("solid", "SOLIDIFY"); so.thickness = 0.003
    o.modifiers.new("sub", "SUBSURF").levels = 1
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat or tarp_mat())
    o.location = (loc[0], loc[1], gz + 0.005); o.rotation_euler.z = math.radians(rz)
    return o
