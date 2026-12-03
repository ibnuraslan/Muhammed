"""Trepal film: reusable sets. Every surface uses Poly Haven CC0 PBR textures or scanned models; buildings are built
from real architectural parts (hip roof with overhang + fascia + gutters, framed windows with sills and blinds, panel
doors, carport posts, screen porch frames), never bare boxes."""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import tk, rk
from rk import box, cyl, sphere, empty, mat

TEX = {}


def tex(aid, scale=1.0, tint=None):
    k = (aid, scale, tint)
    if k not in TEX:
        TEX[k] = tk.ph_tex(aid, scale=scale, tint=tint, name=f"{aid}_{scale}")
    return TEX[k]


def fade(mats, center, r0, r1):
    rk.fade_to_void(mats, center=center, r0=r0, r1=r1)


def mesh_from(name, verts, faces, m=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m is not None:
        me.materials.append(m)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def parent_all(objs, g):
    for o in objs:
        if o.parent is None:
            o.parent = g


# ------------------------------------------------------------------------------------------------ ground
def mixed(name, a, b, scale=0.08, lo=0.45, hi=0.62):
    """Blend two textured materials by large noise patches (sandy soil with patches of grass)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    def grp(src):
        gnt = src.node_tree
        # copy the source material's node tree into a group-like shader by appending: use the material's output shader
        return gnt
    sa = N.new("ShaderNodeGroup") if False else None
    # simple path: reuse each material's Principled via 'Mix Shader' of two copies
    ma = a.copy(); mb = b.copy()
    def shader_from(mm):
        nn = mm.node_tree.nodes
        return nn
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N.new("ShaderNodeMapRange"); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    mix = N.new("ShaderNodeMixShader"); L.new(mr.outputs[0], mix.inputs[0])
    # rebuild both PBR stacks inside this material
    for k, src in ((1, a), (2, b)):
        mp = {}
        for n in src.node_tree.nodes:
            if n.type == 'OUTPUT_MATERIAL':
                continue
            c = N.new(n.bl_idname); mp[n.name] = c
            for attr in ("image", "projection", "projection_blend", "operation", "data_type", "blend_type", "interpolation_type"):
                if hasattr(n, attr):
                    try:
                        setattr(c, attr, getattr(n, attr))
                    except Exception:
                        pass
            for i, inp in enumerate(n.inputs):
                if hasattr(inp, "default_value") and not inp.is_linked:
                    try:
                        c.inputs[i].default_value = inp.default_value
                    except Exception:
                        pass
        for l in src.node_tree.links:
            if l.to_node.type == 'OUTPUT_MATERIAL':
                L.new(mp[l.from_node.name].outputs[l.from_socket.name], mix.inputs[k])
                continue
            fi = list(l.from_node.outputs).index(l.from_socket); ti = list(l.to_node.inputs).index(l.to_socket)
            L.new(mp[l.from_node.name].outputs[fi], mp[l.to_node.name].inputs[ti])
    L.new(mix.outputs[0], out.inputs['Surface'])
    return m


def ground(name, center, size, m, z=0.0):
    o = box(name, (center[0], center[1], z - 0.05), (size[0], size[1], 0.1), m)
    return o


# ------------------------------------------------------------------------------------------------ house parts
def hip_roof(name, w, d, h, over, m, fascia_m, z0):
    """Hip roof over a w x d footprint (centred at origin), eaves overhang `over`, ridge height h above z0."""
    W, D = w / 2 + over, d / 2 + over
    r = min(W, D)
    if W >= D:
        ridge = [(-W + r, 0, z0 + h), (W - r, 0, z0 + h)]
    else:
        ridge = [(0, -D + r, z0 + h), (0, D - r, z0 + h)]
    c = [(-W, -D, z0), (W, -D, z0), (W, D, z0), (-W, D, z0)]
    v = c + ridge
    if W >= D:
        f = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]
    else:
        f = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]
    roof = mesh_from(name, v, f, m)
    sol = roof.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.06; sol.offset = 1.0
    # fascia board + gutter all round
    parts = [roof]
    for (a, b) in ((c[0], c[1]), (c[1], c[2]), (c[2], c[3]), (c[3], c[0])):
        a, b = Vector(a), Vector(b); mid = (a + b) / 2; L = (b - a).length
        horiz = abs(b.x - a.x) > abs(b.y - a.y)
        fb = box(name + "_fascia", (mid.x, mid.y, z0 - 0.08), (L + 0.04 if horiz else 0.03, 0.03 if horiz else L + 0.04, 0.2), fascia_m)
        out = Vector((0, 1 if mid.y > 0 else -1, 0)) if horiz else Vector((1 if mid.x > 0 else -1, 0, 0))
        g = cyl(name + "_gutter", mid - (Vector((L / 2, 0, 0)) if horiz else Vector((0, L / 2, 0))) + out * 0.07 + Vector((0, 0, -0.05)),
                mid + (Vector((L / 2, 0, 0)) if horiz else Vector((0, L / 2, 0))) + out * 0.07 + Vector((0, 0, -0.05)), 0.055, fascia_m, verts=12)
        parts += [fb, g]
    # soffit
    so = box(name + "_soffit", (0, 0, z0 - 0.17), (2 * W - 0.05, 2 * D - 0.05, 0.02), fascia_m)
    parts.append(so)
    return parts


def window(name, c, facing, w=1.2, h=1.1, lit=False, blinds=True, P=None):
    """A 1980s aluminium window set on a wall: frame, sill, glass, mullion, blinds; facing = outward normal (x/y)."""
    P = P or rk.M()
    fx = Vector(facing).normalized(); side = Vector((-fx.y, fx.x, 0))
    alu = mat("alu_frame", (0.55, 0.55, 0.52), 0.35, 0.8)
    parts = []
    def B(nm, off_n, off_s, off_z, sn, ss, sz, m):
        p = Vector(c) + fx * off_n + side * off_s + Vector((0, 0, off_z))
        size = (abs(fx.x) * sn + abs(side.x) * ss, abs(fx.y) * sn + abs(side.y) * ss, sz)
        parts.append(box(nm, tuple(p), size, m))
    t = 0.05
    B(name + "_ft", 0.03, 0, h / 2, 0.06, w + 0.1, t, alu); B(name + "_fb", 0.03, 0, -h / 2, 0.06, w + 0.1, t, alu)
    B(name + "_fl", 0.03, -w / 2, 0, 0.06, t, h, alu); B(name + "_fr", 0.03, w / 2, 0, 0.06, t, h, alu)
    B(name + "_mul", 0.03, 0, 0, 0.05, 0.035, h, alu)
    B(name + "_sill", 0.07, 0, -h / 2 - 0.05, 0.14, w + 0.22, 0.05, mat("sill", (0.6, 0.59, 0.56), 0.6))
    gl = mat("win_glass_t", (0.6, 0.62, 0.6), 0.04)
    gl.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 1.0
    B(name + "_glass", 0.018, 0, 0, 0.004, w, h, gl)
    if lit:
        B(name + "_glow", 0.006, 0, 0, 0.004, w, h, P["win"])
    else:
        B(name + "_dark", 0.006, 0, 0, 0.004, w, h, mat("win_interior", (0.015, 0.014, 0.012), 0.6))
    if blinds:
        bl = mat("blinds", (0.5, 0.48, 0.44), 0.6)
        n = int(h / 0.06)
        for i in range(n):
            if lit and i % 2:
                continue
            B(name + f"_sl{i}", 0.012, 0, -h / 2 + 0.03 + i * 0.06, 0.008, w - 0.04, 0.035 if not lit else 0.02, bl)
    return parts


def door(name, c, facing, P=None, w=0.92, h=2.05, color=(0.45, 0.43, 0.38), screen=False):
    fx = Vector(facing).normalized(); side = Vector((-fx.y, fx.x, 0))
    dm = mat(name + "_m", color, 0.45, coat=0.3)
    parts = []
    def B(nm, off_n, off_s, off_z, sn, ss, sz, m):
        p = Vector(c) + fx * off_n + side * off_s + Vector((0, 0, off_z))
        parts.append(box(nm, tuple(p), (abs(fx.x) * sn + abs(side.x) * ss, abs(fx.y) * sn + abs(side.y) * ss, sz), m))
    B(name + "_leaf", 0.01, 0, h / 2, 0.05, w, h, dm)
    for i, (zz, hh) in enumerate(((0.45, 0.6), (1.2, 0.6), (1.75, 0.3))):
        for s_ in (-0.2, 0.2):
            B(name + f"_pan{i}{s_}", 0.04, s_, zz, 0.015, 0.3, hh, dm)
    B(name + "_frame_t", 0.03, 0, h + 0.04, 0.08, w + 0.16, 0.08, mat("trim", (0.62, 0.6, 0.56), 0.5))
    B(name + "_frame_l", 0.03, -w / 2 - 0.04, h / 2, 0.08, 0.08, h, mat("trim", (0.62, 0.6, 0.56), 0.5))
    B(name + "_frame_r", 0.03, w / 2 + 0.04, h / 2, 0.08, 0.08, h, mat("trim", (0.62, 0.6, 0.56), 0.5))
    knob = sphere(name + "_knob", tuple(Vector(c) + fx * 0.08 + side * (w / 2 - 0.1) + Vector((0, 0, 1.0))), 0.03, mat("brass", (0.6, 0.45, 0.2), 0.3, 1.0))
    parts.append(knob)
    B(name + "_step", 0.35, 0, -0.08, 0.7, w + 0.6, 0.16, tex("concrete_floor_02", 1.0))
    return parts


def ranch_house(name, origin=(0, 0, 0), rz=0.0, w=14.0, d=9.0, wall_h=2.75, lit=False, carport=True, porch=True,
                wall_tex="white_stucco", wall_tint=(0.95, 0.9, 0.78), roof_tex="grey_roof_tiles", seed=0):
    """Single-storey 1960s-70s Florida block ranch house. Front faces -Y (local). Returns (group, info dict)."""
    P = rk.M(); rng = random.Random(seed)
    wm = tex(wall_tex, 0.6, wall_tint)
    rm = tex(roof_tex, 0.5, (0.75, 0.72, 0.68))
    trim = mat("fascia", (0.72, 0.7, 0.66), 0.55)
    parts = []
    # walls (slab-on-grade + block walls)
    parts.append(box(name + "_slab", (0, 0, 0.08), (w + 0.2, d + 0.2, 0.16), tex("concrete_floor_02", 1.0)))
    parts.append(box(name + "_walls", (0, 0, 0.16 + wall_h / 2), (w, d, wall_h), wm, bevel=0.01))
    z0 = 0.16 + wall_h
    parts += hip_roof(name + "_roof", w, d, 1.9, 0.6, rm, trim, z0)
    # front: door + windows
    fy = -d / 2
    parts += door(name + "_door", (-w * 0.12, fy, 0.16), (0, -1, 0), P)
    for i, x in enumerate([-w * 0.38, w * 0.08, w * 0.3]):
        parts += window(name + f"_wf{i}", (x, fy, 0.16 + 1.45), (0, -1, 0), w=1.5 if i == 0 else 1.2, lit=lit and i != 2, P=P)
    # sides + back windows
    for i, y in enumerate([-d * 0.2, d * 0.25]):
        parts += window(name + f"_wl{i}", (-w / 2, y, 0.16 + 1.5), (-1, 0, 0), w=1.0, h=1.0, lit=lit and i == 0, P=P)
        parts += window(name + f"_wr{i}", (w / 2, y, 0.16 + 1.5), (1, 0, 0), w=1.0, h=1.0, lit=False, P=P)
    for i, x in enumerate([-w * 0.3, w * 0.2]):
        parts += window(name + f"_wb{i}", (x, d / 2, 0.16 + 1.5), (0, 1, 0), w=1.2, h=1.0, lit=lit and i == 1, P=P)
    # AC unit on the side
    try:
        ac, _ = tk.ph("exterior_aircon_unit", (w / 2 + 0.45, d * 0.05, 0.0), rz=90, height=0.85, only="exterior_aircon_unit")
        parts.append(ac)
    except Exception as e:
        print("ac skipped", e)
    info = dict(front_y=fy, w=w, d=d, z_eave=z0, door=(-w * 0.12, fy - 0.5, 0))
    if carport:   # flat carport on steel posts on the right side
        cx0 = w / 2; cw = 3.6
        steel = mat("post_white", (0.7, 0.69, 0.66), 0.4, 0.3)
        for (px, py) in ((cx0 + cw, -d / 2 + 0.3), (cx0 + cw, d / 2 - 0.3), (cx0 + cw, 0)):
            parts.append(box(name + "_cpost", (px, py, 1.3), (0.1, 0.1, 2.6), steel))
        parts.append(box(name + "_cproof", (cx0 + cw / 2 + 0.05, 0, 2.66), (cw + 0.5, d + 0.4, 0.12), mat("alu_roof", (0.62, 0.61, 0.58), 0.45, 0.4)))
        parts.append(box(name + "_cpfascia", (cx0 + cw + 0.28, 0, 2.62), (0.04, d + 0.4, 0.22), trim))
        parts.append(box(name + "_cpslab", (cx0 + cw / 2, 0, 0.03), (cw + 0.2, d + 0.2, 0.06), tex("concrete_floor_02", 1.0)))
        info["carport"] = (cx0 + cw / 2, 0, 0)
    if porch:     # screened porch on the left front
        px0 = -w / 2; pw = 3.2; pd = 4.0
        frame_m = mat("porch_frame", (0.68, 0.66, 0.6), 0.5)
        scr = mat("screen", (0.05, 0.05, 0.05), 0.8, alpha=0.35)
        scr.surface_render_method = 'BLENDED' if hasattr(scr, "surface_render_method") else None
        x0, x1, y0, y1 = px0 - pw, px0, -d / 2 + 0.5, -d / 2 + 0.5 + pd
        parts.append(box(name + "_pslab", ((x0 + x1) / 2, (y0 + y1) / 2, 0.08), (pw, pd, 0.16), tex("concrete_floor_02", 1.0)))
        for xx in (x0, x0 + pw / 3, x0 + 2 * pw / 3):
            parts.append(box(name + "_ppost", (xx, y0, 1.4), (0.09, 0.09, 2.5), frame_m))
        for yy in (y0, y0 + pd / 2, y1):
            parts.append(box(name + "_ppost", (x0, yy, 1.4), (0.09, 0.09, 2.5), frame_m))
        parts.append(box(name + "_prail", ((x0 + x1) / 2, y0, 0.9), (pw, 0.06, 0.06), frame_m))
        parts.append(box(name + "_prail2", (x0, (y0 + y1) / 2, 0.9), (0.06, pd, 0.06), frame_m))
        parts.append(box(name + "_pscreenF", ((x0 + x1) / 2, y0, 1.45), (pw, 0.01, 2.4), scr))
        parts.append(box(name + "_pscreenS", (x0, (y0 + y1) / 2, 1.45), (0.01, pd, 2.4), scr))
        # shed roof
        rf = box(name + "_proof", ((x0 + x1) / 2 - 0.1, (y0 + y1) / 2, 2.72), (pw + 0.5, pd + 0.5, 0.1), rm)
        rf.rotation_euler.y = math.radians(-6); parts.append(rf)
        info["porch"] = ((x0 + x1) / 2, (y0 + y1) / 2, 0.16)
    g = empty(name, (0, 0, 0))
    parent_all(parts, g)
    g.location = origin; g.rotation_euler.z = math.radians(rz)
    bpy.context.view_layer.update()
    info["group"] = g
    info["world"] = lambda p: g.matrix_world @ Vector(p)
    return g, info


# ------------------------------------------------------------------------------------------------ vegetation
_TREE = {}


def _src(aid, height):
    """Import a Poly Haven plant once (hidden template), return its meshes for linked duplicates."""
    if aid not in _TREE:
        root, ms = tk.ph(aid, (0, 0, -100), height=height)
        _TREE[aid] = (root, ms)
    return _TREE[aid]


def linked(aid, loc, rz=0.0, s=1.0, height=4.0):
    root, ms = _src(aid, height)
    g = empty(aid + "_inst", loc, math.radians(rz)); g.scale = (s, s, s)
    for m_ in ms:
        o = bpy.data.objects.new(m_.name + "_i", m_.data); bpy.context.scene.collection.objects.link(o)
        o.matrix_world = Matrix.Translation(Vector((0, 0, 100))) @ m_.matrix_world   # template sits at z=-100
        o.parent = g; o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_basis = Matrix.Translation(Vector((0, 0, 100))) @ m_.matrix_world
    return g


_ORANGES = {}


def orange_tree(loc, rz=0.0, s=1.0, seed=0, fruit=60, height=3.6):
    """A citrus tree: scanned Poly Haven tree crown (jacaranda_tree, dense rounded crown) + orange fruit on its skin."""
    g = linked("jacaranda_tree", loc, rz, s, height)
    rng = random.Random(seed)
    if "m" not in _ORANGES:
        _ORANGES["m"] = mat("orange_fruit", (0.95, 0.52, 0.05), 0.45, coat=0.3)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, segments=12, ring_count=8, location=(0, 0, -200))
        o = bpy.context.active_object; o.data.materials.append(_ORANGES["m"]); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        _ORANGES["src"] = o
    # fruit on an ellipsoid shell inside the crown
    for i in range(fruit):
        a = rng.uniform(0, 2 * math.pi); e = rng.uniform(-0.6, 0.9)
        r = height * 0.34 * s
        p = Vector((math.cos(a) * math.cos(e) * r, math.sin(a) * math.cos(e) * r, height * s * 0.55 + math.sin(e) * r * 0.75))
        o = bpy.data.objects.new("orange", _ORANGES["src"].data); bpy.context.scene.collection.objects.link(o)
        o.location = p; o.parent = g; o.matrix_parent_inverse = Matrix.Identity(4); o.scale = (1 / s,) * 3
    return g


def grove(origin, rows=6, cols=10, dx=6.5, dy=6.0, seed=1, skip=None, fruit=40):
    rng = random.Random(seed); out = []
    for i in range(rows):
        for j in range(cols):
            p = Vector((origin[0], origin[1], 0)) + Vector((j * dx + rng.uniform(-0.3, 0.3), i * dy + rng.uniform(-0.3, 0.3), 0))
            if skip and skip(p):
                continue
            out.append(orange_tree(tuple(p), rng.uniform(0, 360), rng.uniform(0.85, 1.1), seed=rng.randrange(9999), fruit=fruit))
    return out


def hedge(p0, p1, aid="shrub_02", spacing=0.9, height=1.6, seed=3):
    rng = random.Random(seed); p0, p1 = Vector(p0), Vector(p1); n = max(1, int((p1 - p0).length / spacing))
    return [linked(aid, tuple(p0.lerp(p1, i / n)), rng.uniform(0, 360), rng.uniform(0.85, 1.15), height) for i in range(n + 1)]


# ------------------------------------------------------------------------------------------------ props
def mailbox(loc, rz=0.0, flag_up=True):
    """US rural mailbox: an arched galvanised box (flat bottom, half-round top) on a 4x4 post, front door facing the
    road (-Y), red-orange flag on the side (raised when flag_up). Built in place."""
    x, y, z = loc
    galv = mat("mailbox_galv", (0.62, 0.62, 0.6), 0.35, 0.85)
    wood = mat("post_wood", (0.32, 0.26, 0.19), 0.85)
    L, W, H = 0.48, 0.17, 0.13           # box length (along Y), width, height of the straight sides
    zb = z + 1.05
    post = box("mb_post", (x, y + 0.08, z + 0.52), (0.09, 0.09, 1.04), wood)
    plank = box("mb_plank", (x, y, zb - 0.02), (0.14, 0.52, 0.04), wood)
    sides = box("mb_sides", (x, y, zb + H / 2), (W, L, H), galv)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=W / 2, depth=L, location=(x, y, zb + H), rotation=(math.radians(90), 0, 0))
    arch = bpy.context.active_object; arch.name = "mb_arch"; arch.data.materials.append(galv)
    for p_ in arch.data.polygons:
        p_.use_smooth = True
    door = box("mb_door", (x, y - L / 2 - 0.006, zb + H / 2), (W + 0.012, 0.012, H), galv)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=W / 2 + 0.006, depth=0.012, location=(x, y - L / 2 - 0.006, zb + H), rotation=(math.radians(90), 0, 0))
    darc = bpy.context.active_object; darc.data.materials.append(galv)
    latch = box("mb_latch", (x, y - L / 2 - 0.016, zb + H + 0.05), (0.03, 0.01, 0.02), galv)
    fm = mat("mb_flag", (0.5, 0.16, 0.06), 0.55)
    arm = box("mb_flag_arm", (x + W / 2 + 0.008, y + 0.12, zb + H + (0.1 if flag_up else 0.0)), (0.008, 0.02, 0.24 if flag_up else 0.02), fm)
    flag = box("mb_flag", (x + W / 2 + 0.008, y + 0.07 if flag_up else y + 0.02, zb + H + (0.19 if flag_up else 0.02)), (0.008, 0.1, 0.07), fm)
    return sides, flag


def sun_key(elev=32, azim=-55, energy=2.2, color=(1.0, 0.62, 0.22), angle=2.0):
    """Low warm sun so roofs, walls and trees model (one side lit, one in shadow)."""
    l = bpy.data.lights.new("sun_key", 'SUN'); l.energy = energy; l.color = color; l.angle = math.radians(angle)
    o = bpy.data.objects.new("sun_key", l); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(azim)))
    return o


def hoop(loc, rz=0.0):
    steel = mat("hoop_steel", (0.35, 0.35, 0.34), 0.4, 0.8)
    parts = [cyl("hoop_pole", (0, 0, 0), (0, 0, 3.2), 0.05, steel),
             box("hoop_arm", (0, 0.25, 3.05), (0.06, 0.5, 0.06), steel),
             box("hoop_board", (0, 0.52, 3.15), (1.2, 0.03, 0.8), mat("backboard", (0.72, 0.71, 0.68), 0.4))]
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.01, location=(0, 0.78, 3.05))
    rim = bpy.context.active_object; rim.data.materials.append(steel); parts.append(rim)
    net = rk.cone("hoop_net", (0, 0.78, 2.84), 0.23, 0.15, 0.4, mat("net", (0.8, 0.8, 0.78), 0.9, alpha=0.6), verts=16)
    w = net.modifiers.new("wf", "WIREFRAME"); w.thickness = 0.008
    parts.append(net)
    g = empty("hoop", loc, math.radians(rz)); parent_all(parts, g)
    return g


def basketball(loc):
    b = sphere("basketball", loc, 0.12, mat("ball", (0.48, 0.28, 0.1), 0.6), seg=24)
    return b


def power_line(p0, p1, n=3, height=8.5):
    """Wooden utility poles with cross-arms and sagging wires along a road."""
    wood = tex("bark_brown_02", 1.0) if False else mat("pole_wood", (0.25, 0.2, 0.15), 0.85)
    wire = mat("wire", (0.02, 0.02, 0.02), 0.5)
    p0, p1 = Vector(p0), Vector(p1); pts = [p0.lerp(p1, i / (n - 1)) for i in range(n)]
    out = []
    d = (p1 - p0).normalized(); side = Vector((-d.y, d.x, 0))
    for i, p in enumerate(pts):
        out.append(cyl(f"pole{i}", p, p + Vector((0, 0, height)), 0.13, wood, verts=12))
        out.append(box(f"xarm{i}", tuple(p + Vector((0, 0, height - 0.6))), (abs(side.x) * 1.8 + 0.1, abs(side.y) * 1.8 + 0.1, 0.1), wood))
    for k in (-0.75, 0.0, 0.75):
        for a, b in zip(pts[:-1], pts[1:]):
            A = a + side * k + Vector((0, 0, height - 0.5)); B = b + side * k + Vector((0, 0, height - 0.5))
            seg = 10; prev = A
            for j in range(1, seg + 1):
                t = j / seg; q = A.lerp(B, t) - Vector((0, 0, 0.6 * 4 * t * (1 - t)))
                out.append(cyl("wire", prev, q, 0.012, wire, verts=6, caps=False)); prev = q
    return out


def yard_dressing(info, seed=0, hoop_on=True):
    """Foundation shrubs along the front, a shade tree, bins, hose reel, hoop on the carport."""
    rng = random.Random(seed); g = info["group"]; W = info["world"]
    w, d = info["w"], info["d"]
    out = []
    for i in range(7):
        x = -w / 2 + 0.8 + i * (w - 1.6) / 6
        if abs(x - info["door"][0]) < 1.0:
            continue
        out.append(linked(rng.choice(["shrub_01", "shrub_03", "shrub_04"]), tuple(W((x, -d / 2 - 0.6, 0.0))), rng.uniform(0, 360), rng.uniform(0.8, 1.1), 1.2))
    out.append(linked("island_tree_01", tuple(W((-w / 2 - 4.5, -d / 2 - 5.5, 0))), rng.uniform(0, 360), 1.0, 7.5))
    try:
        tc, _ = tk.ph("metal_trash_can", tuple(W((w / 2 + 0.6, d / 2 - 0.4, 0))), height=0.95)
        out.append(tc)
    except Exception as e:
        print("bin skipped", e)
    if hoop_on and "carport" in info:
        cx, cy, _ = info["carport"]
        out.append(hoop(tuple(W((cx + 2.2, -d / 2 - 1.2, 0))), rz=180 + math.degrees(g.rotation_euler.z)))
    return out


# ------------------------------------------------------------------------------------------------ generic builders
TEXD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex") if False else None


def img_mat(fname, rough=0.8, name=None, emit=0.0):
    import os as _os
    path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "tex", fname)
    m = bpy.data.materials.new(name or fname); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    p = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    L.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    if emit:
        L.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    return m


def plane_uv(name, c, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    return o


def paper(name, c, size, m, rz=0.0, thick=0.002, edge=(0.8, 0.78, 0.72)):
    """Printed sheet/card: a full-UV top plane carrying the image over a thin plain backing (cube UVs would only show
    a patch of the image)."""
    back = box(name + "_back", (c[0], c[1], c[2] - thick / 2), (size[0], size[1], thick), mat("paper_edge", edge, 0.8), rot=(0, 0, rz))
    top = plane_uv(name, (c[0], c[1], c[2] + 0.0003), size, m, rot=(0, 0, rz))
    return top


def lathe(name, prof, m, loc=(0, 0, 0), seg=40, smooth=True):
    """Surface of revolution from a (r, z) profile list (bottom to top)."""
    verts = []; faces = []
    n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for (r, z) in prof:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    o = mesh_from(name, verts, faces, m, smooth=smooth)
    o.location = loc
    return o


BOTTLE = [(0.0, 0.0), (0.028, 0.0), (0.031, 0.004), (0.032, 0.02), (0.032, 0.13), (0.03, 0.15), (0.022, 0.175),
          (0.014, 0.2), (0.0125, 0.225), (0.0135, 0.229), (0.0125, 0.232)]


def crown_cap(name, loc, m, z0=0.2275, flutes=21, seg=126):
    """Crown cork: a flat top with a rolled edge and a skirt crimped into 21 flutes (real bottle-cap geometry)."""
    prof = [(0.0, z0 + 0.0085), (0.011, z0 + 0.0085), (0.0135, z0 + 0.008), (0.0148, z0 + 0.0065), (0.0152, z0 + 0.004),
            (0.0155, z0 + 0.0015), (0.0158, z0)]
    verts = []; faces = []; n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        crimp = 0.5 + 0.5 * math.cos(flutes * a)
        for k, (r, z) in enumerate(prof):
            rr = r + (0.0013 * crimp * (k / (n - 1)) ** 1.5 if k >= 3 else 0.0)
            verts.append((loc[0] + rr * math.cos(a), loc[1] + rr * math.sin(a), loc[2] + z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    return mesh_from(name, verts, faces, m, smooth=True)


def cola_bottle(name, loc, fill=1.0, cap=True, P=None, accent=False):
    """Generic straight-sided glass soda bottle (no logo, not the trademark contour), crown cap, dark cola inside."""
    gl = mat("bottle_glass", (0.82, 0.86, 0.84), 0.03)
    gl.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 1.0
    gl.node_tree.nodes["Principled BSDF"].inputs['IOR'].default_value = 1.5
    parts = [lathe(name, BOTTLE, gl, loc)]
    if fill > 0:
        liq = mat("cola", (0.08, 0.025, 0.005), 0.05)
        pl = liq.node_tree.nodes["Principled BSDF"]; pl.inputs['Transmission Weight'].default_value = 0.6
        top = 0.004 + fill * 0.18
        prof = [(r * 0.94, z) for (r, z) in BOTTLE if z <= top] + [(0.0, top)]
        prof = [(0.0, 0.004)] + [(r, max(z, 0.004)) for r, z in prof[1:]]
        parts.append(lathe(name + "_cola", prof, liq, loc))
    if cap:
        cm = rk.M()["red"] if accent else mat("crown_cap", (0.55, 0.53, 0.5), 0.3, 0.9)
        parts.append(crown_cap(name + "_cap", loc, cm))
    return parts


def skirted_table(name, loc, w, d, h=0.76, cloth=None):
    """Banquet trestle table with a cloth top and a pleated skirt (pleats are real folds, not a box)."""
    cloth = cloth or mat("tablecloth", (0.78, 0.76, 0.72), 0.85)
    x, y, _ = loc; out = [box(name + "_top", (x, y, h - 0.01), (w + 0.04, d + 0.04, 0.03), cloth, bevel=0.008)]
    n = int(w / 0.07)
    for side in (-1, 1):
        for i in range(n):
            px = x - w / 2 + (i + 0.5) * w / n
            out.append(box(name + "_pl", (px, y + side * (d / 2 + 0.02 + 0.008 * (i % 2)), (h - 0.02) / 2), (w / n * 1.05, 0.012, h - 0.03), cloth))
    m = int(d / 0.07)
    for side in (-1, 1):
        for i in range(m):
            py = y - d / 2 + (i + 0.5) * d / m
            out.append(box(name + "_pl", (x + side * (w / 2 + 0.02 + 0.008 * (i % 2)), py, (h - 0.02) / 2), (0.012, d / m * 1.05, h - 0.03), cloth))
    return out


def tablecloth_table(name, loc, r=0.9, h=0.76, cloth=None):
    cloth = cloth or mat("tablecloth", (0.78, 0.76, 0.72), 0.85)
    prof = [(0.0, h + 0.005), (r, h + 0.005), (r + 0.02, h - 0.02)]
    for k in range(1, 12):
        z = h - 0.02 - (h - 0.03) * k / 11
        prof.append((r + 0.02 + 0.015 * k / 11, z))
    o = lathe(name, prof[::-1], cloth, loc, seg=64)
    d = o.modifiers.new("folds", "DISPLACE"); tx = bpy.data.textures.new(name + "_wav", 'WOOD'); tx.wood_type = 'RINGS'
    tx.noise_basis_2 = 'SIN'; tx.turbulence = 0.0
    d.texture = tx; d.strength = 0.0
    return o


def glass_tumbler(name, loc, h=0.12):
    gl = mat("glass_clear", (0.9, 0.9, 0.88), 0.02)
    gl.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 1.0
    return lathe(name, [(0.0, 0.0), (0.03, 0.0), (0.032, 0.005), (0.036, h), (0.034, h)], gl, loc, seg=24)


def plate(name, loc, r=0.13):
    return lathe(name, [(0.0, 0.0), (r * 0.6, 0.0), (r * 0.65, 0.008), (r, 0.018), (r * 0.98, 0.02), (r * 0.62, 0.012), (0.0, 0.012)],
                 mat("china", (0.82, 0.81, 0.78), 0.25, coat=0.6), loc, seg=40)


def candle(name, loc, h=0.2):
    P = rk.M()
    parts = [lathe(name, [(0.0, 0.0), (0.012, 0.0), (0.012, h), (0.0, h)], mat("wax", (0.82, 0.8, 0.74), 0.6), loc, seg=16),
             sphere(name + "_flame", (loc[0], loc[1], loc[2] + h + 0.02), 0.009, rk.emission("candle_soft", (1.0, 0.6, 0.2), 5.0), (0.7, 0.7, 1.8), seg=12)]
    parts.append(rk.point(name + "_light", (loc[0], loc[1], loc[2] + h + 0.12), 0.5, (1.0, 0.6, 0.25), 0.03))
    return parts


# ------------------------------------------------------------------------------------------------ HTL: resort hotel exterior
def hotel_ext(seed=4, night=True):
    """Two-storey 1970s/80s Florida resort hotel wing with walkway balconies, a porte-cochere and tropical planting."""
    P = rk.M(); rng = random.Random(seed)
    wm = tex("white_stucco", 0.5, (0.95, 0.9, 0.8)); trim = mat("hotel_trim", (0.7, 0.68, 0.62), 0.5)
    rail = mat("rail", (0.66, 0.64, 0.6), 0.35, 0.6)
    L, D, Hh = 46.0, 11.0, 7.2
    out = [box("hotel_block", (0, 6, Hh / 2), (L, D, Hh), wm, bevel=0.02)]
    out += hip_roof("hotel_roof", L, D, 2.2, 0.8, tex("clay_roof_tiles_02", 0.4, (0.55, 0.6, 0.62)), trim, Hh)
    for o in out[1:]:
        if o.parent is None and o.name.startswith("hotel_roof"):
            o.location.y += 6
    # walkway balcony (second floor) along the front with railings and room doors/windows
    out.append(box("hotel_walk", (0, 0.1, 3.5), (L, 1.8, 0.18), tex("concrete_floor_02", 1.0)))
    for x in [-L / 2 + 0.3 + i * 2.0 for i in range(int(L / 2.0) + 1)]:
        out.append(cyl("hotel_bal", (x, -0.75, 3.6), (x, -0.75, 4.6), 0.02, rail, verts=8))
        out.append(box("hotel_col", (x, -0.75, 1.75), (0.25, 0.25, 3.5), trim) if abs(x) > 6 and int(x) % 6 == 0 else None) if False else None
    out.append(box("hotel_handrail", (0, -0.75, 4.62), (L, 0.06, 0.06), rail))
    for k in range(int(L / 4.0)):
        x = -L / 2 + 2 + k * 4.0
        for fl, z in ((0, 0.0), (1, 3.6)):
            lit = night and rng.random() < 0.78
            out += window(f"hw{k}{fl}", (x + 0.9, 0.5, z + 1.6), (0, -1, 0), w=1.4, h=1.2, lit=lit, P=P)
            out += door(f"hd{k}{fl}", (x - 0.8, 0.5, z), (0, -1, 0), P, w=0.9, color=(0.5, 0.46, 0.38))
        out.append(box(f"hpost{k}", (x - 2.0, -0.75, 1.75), (0.22, 0.22, 3.5), trim))
        if night:
            for z in (2.4, 6.0):   # walkway sconces by each room door
                out.append(box(f"sconce{k}{z}", (x - 0.15, 0.45, z), (0.12, 0.08, 0.2), rk.emission("sconce", (1.0, 0.7, 0.4), 8.0)))
            if k % 2 == 0:          # warm uplight washing the facade
                rk.spot(f"uplight{k}", (x, -1.6, 0.1), (x, 0.5, 5.0), 700, (1.0, 0.7, 0.4), 50, 0.7, 0.2)
    # porte-cochere: flat canopy on 4 columns over the drive, downlights, glass lobby doors
    out.append(box("pc_canopy", (0, -6.5, 4.2), (10, 8, 0.45), wm))
    out.append(box("pc_fascia", (0, -10.5, 4.15), (10.2, 0.2, 0.7), trim))
    for x in (-4.6, 4.6):
        for y in (-3.2, -10.0):
            out.append(cyl("pc_col", (x, y, 0), (x, y, 4.0), 0.22, trim, verts=24))
    for x in (-3, 0, 3):
        for y in (-5, -8):
            out.append(rk.spot("pc_down", (x, y, 3.95), (x, y, 0), 900, (1.0, 0.72, 0.4), 70, 0.6, 0.15))
            out.append(sphere("pc_lamp", (x, y, 3.96), 0.12, P["lamp"], (1, 1, 0.3), seg=12))
    gl = mat("lobby_glass_t", (0.8, 0.8, 0.78), 0.03)
    gl.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 1.0
    out.append(box("lobby_glass", (0, -2.9, 1.4), (7.0, 0.05, 2.8), gl))
    out.append(box("lobby_glow", (0, 0.6, 1.4), (7.0, 0.05, 2.8), rk.emission("lobby_soft", (1.0, 0.7, 0.4), 1.2)))
    out.append(ground("lobby_inner_floor", (0, -0.9), (7, 3.4), tex("floor_tiles_06", 0.6, (0.85, 0.82, 0.75)), z=0.01))
    rk.area("lobby_inner", (0, -0.9, 2.7), (0, -0.9, 0), 3.0, 260, (1.0, 0.75, 0.45))
    for x in (-2.2, 1.8):   # silhouettes of lobby furniture behind the glass
        out.append(box("lobby_desk_sil", (x, -2.5, 0.55), (1.6, 0.5, 1.1), mat("lobby_sil", (0.08, 0.07, 0.06), 0.7)))
    for x in (-3.5, -1.2, 1.2, 3.5):
        out.append(box("lobby_mull", (x, -2.95, 1.4), (0.08, 0.08, 2.8), rail))
    # drive (wet asphalt) + kerbs + planting
    out.append(ground("drive", (0, -10), (60, 22), P["wet"], z=0.0))
    for x in (-8, 8):
        out.append(box("planter", (x, -4.0, 0.25), (4.5, 1.6, 0.5), tex("concrete_floor_02", 1.0)))
        for k in range(4):
            out.append(linked(rng.choice(["shrub_01", "shrub_03"]), (x - 1.6 + k * 1.05, -4.0, 0.5), rng.uniform(0, 360), 1.0, 1.3))
    for x in (-12.5, -18, -23.5, 12.5, 18, 23.5):
        out.append(royal_palm((x, -2.8, 0), h=rng.uniform(0.85, 1.0), seed=int(abs(x) * 7)))
        if night:
            rk.spot("palm_up", (x + 0.8, -4.2, 0.1), (x, -2.8, 9.5), 700, (1.0, 0.75, 0.45), 22, 0.5, 0.1)
    for x in (-8, 8):
        out.append(royal_palm((x, -4.0, 0.5), h=0.55, seed=int(abs(x) * 3)))
    return dict(center=(0, -4, 0), L=L)


def T_bell(loc):
    br = mat("bell_brass", (0.7, 0.52, 0.25), 0.25, 1.0)
    return [lathe("bell", [(0.0, 0.0), (0.04, 0.0), (0.04, 0.008), (0.033, 0.02), (0.02, 0.045), (0.0, 0.05)], br, loc, seg=32),
            cyl("bell_pin", (loc[0], loc[1], loc[2] + 0.05), (loc[0], loc[1], loc[2] + 0.065), 0.004, br, verts=8)]


# ------------------------------------------------------------------------------------------------ lobby
def lobby():
    P = rk.M()
    fl = tex("floor_tiles_06", 0.6, (0.85, 0.82, 0.75))
    wl = tex("beige_wall_001", 0.6, (0.95, 0.9, 0.8))
    wood = tex("wood_floor", 1.2, (0.7, 0.55, 0.4))
    out = [ground("lobby_floor", (0, 0), (16, 12), fl), box("lobby_backwall", (0, 3.0, 1.75), (16, 0.2, 3.5), wl),
           box("lobby_sidewall", (-6, 0, 1.75), (0.2, 12, 3.5), wl)]
    # front desk: panelled counter with top + kick
    out.append(box("desk_body", (0, 1.2, 0.55), (4.2, 0.7, 1.1), wood, bevel=0.01))
    out.append(box("desk_top", (0, 1.1, 1.12), (4.4, 0.85, 0.05), mat("desk_top", (0.25, 0.18, 0.12), 0.3, coat=0.8)))
    for i in range(7):
        out.append(box("desk_pan", (-1.8 + i * 0.6, 0.83, 0.55), (0.45, 0.02, 0.8), wood))
    # key pigeonholes on the back wall
    pm = mat("pigeon", (0.3, 0.22, 0.15), 0.6)
    for r in range(4):
        for c in range(10):
            out.append(box("pigeon", (-1.6 + c * 0.36, 2.85, 1.3 + r * 0.32), (0.34, 0.25, 0.3), pm))
    reg = plane_uv("register", (0.2, 0.92, 1.147), (0.42, 0.3), img_mat("register.png", 0.7), rot=(0, 0, math.radians(8)))
    out.append(reg)
    for aid, p, h in (("potted_plant_02", (-4.5, 1.5, 0), 1.2), ("potted_plant_01", (4.5, 1.8, 0), 1.4)):
        try:
            out.append(tk.ph(aid, p, height=h)[0])
        except Exception as e:
            print("skip", aid, e)
    try:
        out.append(tk.ph("ceiling_fan", (0, -1.5, 3.3), height=0.45, floor=False)[0])
    except Exception as e:
        print("fan skip", e)
    for x in (-3.2, 3.2):
        try:
            out.append(tk.ph("fancy_picture_frame_01", (x, 2.88, 1.9), rz=0, height=0.7, floor=False)[0])
        except Exception as e:
            print("frame skip", e)
        try:
            out.append(tk.ph("industrial_wall_sconce", (x + 1.0, 2.85, 2.2), height=0.3, floor=False)[0])
        except Exception as e:
            print("sconce skip", e)
    try:
        out.append(tk.ph("brass_candleholders", (1.6, 1.05, 1.145), height=0.001 + 0.25)[0]) if False else None
        out.append(tk.ph("vintage_telephone_wall_clock", (-1.4, 1.05, 1.145), height=0.2)[0]) if False else None
    except Exception:
        pass
    bell = T_bell((1.2, 1.0, 1.145))
    out.append(rk.area("lobby_ceiling", (0, 0, 3.4), (0, 0, 0), 4.0, 350, (1.0, 0.75, 0.45)))
    return dict(desk=(0, 1.1, 1.12), register=reg)


# ------------------------------------------------------------------------------------------------ MMW: banquet room
def banquet(tables=((0, 0), (2.9, 1.5), (-2.9, 1.3), (1.5, -2.4), (-1.8, -2.6), (4.3, -1.5), (-4.4, -0.8)), seed=5):
    P = rk.M(); rng = random.Random(seed)
    carpet = tex("dirty_carpet", 1.2, (0.55, 0.56, 0.58))
    wl = tex("plastered_wall_02", 0.5, (0.9, 0.85, 0.72))
    out = [ground("bq_floor", (0, 0), (22, 18), carpet), box("bq_wall_back", (0, 7.2, 2.0), (22, 0.2, 4.0), wl),
           box("bq_wall_left", (-9, 0, 2.0), (0.2, 18, 4.0), wl)]
    wood = tex("wood_floor", 1.0, (0.65, 0.5, 0.35))
    for x in range(-8, 9, 2):
        out.append(box("bq_wainscot", (x, 7.08, 0.5), (1.9, 0.04, 1.0), wood))
    # stage with lectern and a chaise
    out.append(box("stage", (0, 5.2, 0.25), (7, 3.0, 0.5), wood, bevel=0.01))
    out.append(box("lectern", (2.4, 5.6, 1.05), (0.6, 0.45, 1.1), wood, bevel=0.01))
    try:
        db = tk.ph("vintage_day_bed", (-0.6, 5.3, 0.5), width=1.9)
        clay_override([db[0]], mat("daybed_fabric", (0.45, 0.42, 0.36), 0.8))
        out.append(db[0])
    except Exception as e:
        print("daybed skip", e)
    try:
        for x in (-4, 0, 4):
            out.append(tk.ph("Chandelier_02", (x, 0.5, 3.0), height=0.9, floor=False)[0])
    except Exception as e:
        print("chandelier skip", e)
    seats = []
    for ti, (tx, ty) in enumerate(tables):
        out.append(tablecloth_table(f"bq_table{ti}", (tx, ty, 0)))
        out += candle(f"bq_candle{ti}", (tx, ty, 0.765))
        for k in range(6):
            a = 2 * math.pi * k / 6 + ti
            out.append(plate(f"bq_plate{ti}{k}", (tx + math.cos(a) * 0.62, ty + math.sin(a) * 0.62, 0.765)))
            out.append(glass_tumbler(f"bq_glass{ti}{k}", (tx + math.cos(a + 0.35) * 0.6, ty + math.sin(a + 0.35) * 0.6, 0.765)))
            seats.append(((tx + math.cos(a) * 1.25, ty + math.sin(a) * 1.25), math.degrees(a) + 180, (tx, ty)))
    # side table with booklets
    out += skirted_table("side_table", (-6.5, 4.0, 0), 2.2, 0.8)
    bk = img_mat("booklet_page.png", 0.7, "booklet")
    for i in range(5):
        for j in range(3):
            out.append(paper("booklet", (-7.3 + i * 0.4, 3.85 + (j % 2) * 0.03, 0.78 + j * 0.006), (0.21, 0.28), bk, rz=math.radians(rng.uniform(-6, 6)), thick=0.006))
    out.append(rk.area("bq_fill", (0, 0, 3.8), (0, 0, 0), 9.0, 500, (1.0, 0.7, 0.4)))
    return dict(seats=seats, tables=tables, side=(-6.5, 4.0, 0.77), stage=(0, 5.2, 0.5))


# ------------------------------------------------------------------------------------------------ explainer slab
SLAB_BG = (0.035, 0.045, 0.06)


def exp_slab(size=(10, 6)):
    """ENGAGEMENT_RULES explainer: dark blue-grey ground (never black), pale clay models, key item #E3FF00."""
    slab = mat("exp_slab", (0.06, 0.075, 0.095), 0.75)
    rk.world_color((0.02, 0.025, 0.035), 1.0)
    g = box("exp_ground", (0, 0, -0.05), (60, 60, 0.1), slab)
    rk.area("exp_top", (0, 0, 9), (0, 0, 0), 8, 1800, (0.9, 0.95, 1.0))
    rk.area("exp_side", (-6, -6, 5), (0, 0, 0), 4, 500, (1.0, 0.9, 0.75))
    return g


def clay_override(objs, m=None):
    m = m or mat("exp_clay", (0.72, 0.72, 0.7), 0.6)
    for o in objs:
        for c in [o] + list(o.children_recursive):
            if c.type == 'MESH':
                c.data.materials.clear(); c.data.materials.append(m)
    return m


def hot(objs):
    """Mark objects Seldom yellow (#E3FF00) for explainers."""
    m = mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6)
    clay_override(objs, m)
    return m


# ------------------------------------------------------------------------------------------------ 3D Florida map
def florida_map(center=(0, 0), scale=0.9, pins=(), hi=None):
    """Extruded Florida (us-atlas 3.0.1 / Natural Earth-derived US Census outlines, public domain) on the explainer
    slab; neighbouring states darker; yellow pins with a light."""
    import json, os as _os
    data = json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "graphics", "data", "states-10m.json")))
    tr = data["transform"]; sc_, tl = tr["scale"], tr["translate"]
    arcs = []
    for arc in data["arcs"]:
        x = y = 0; pts = []
        for dx, dy in arc:
            x += dx; y += dy; pts.append((x * sc_[0] + tl[0], y * sc_[1] + tl[1]))
        arcs.append(pts)
    def ring(idx):
        pts = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts += a[1:] if pts else a
        return pts
    lon0, lat0 = -81.6, 27.9; k = math.cos(math.radians(lat0))
    def P(lon, lat):
        return (center[0] + (lon - lon0) * k * scale, center[1] + (lat - lat0) * scale)
    out = []
    land = mat("map_land", (0.5, 0.5, 0.48), 0.6); fl_m = mat("map_fl", (0.78, 0.76, 0.72), 0.5)
    for geo in data["objects"]["states"]["geometries"]:
        nm = geo["properties"]["name"]
        if nm not in ("Florida", "Georgia", "Alabama", "South Carolina"):
            continue
        polys = geo["arcs"] if geo["type"] == "MultiPolygon" else [geo["arcs"]]
        for poly in polys:
            r = ring(poly[0])
            if len(r) < 8:
                continue
            v = [(*P(lo, la), 0.0) for lo, la in r]
            area2 = sum(v[i][0] * v[(i + 1) % len(v)][1] - v[(i + 1) % len(v)][0] * v[i][1] for i in range(len(v)))
            if area2 < 0:
                v = v[::-1]
            o = mesh_from(f"map_{nm}", v, [list(range(len(v)))], fl_m if nm == "Florida" else land)
            s = o.modifiers.new("ex", "SOLIDIFY"); s.thickness = 0.12 if nm == "Florida" else 0.05; s.offset = 1.0
            out.append(o)
    pin_objs = []
    for (lo, la, nm) in pins:
        x, y = P(lo, la)
        pm = rk.mat("pin_yellow", (0.78, 1.0, 0.0), 0.3, emit=(0.78, 1.0, 0.0), estr=3.0)
        pin_objs += [cyl("pin_stem", (x, y, 0.12), (x, y, 0.75), 0.02, pm, verts=12), sphere("pin_head", (x, y, 0.82), 0.11, pm, seg=24)]
        rk.point("pin_light", (x, y, 0.8), 25, (0.8, 1.0, 0.1), 0.05)
    return out, pin_objs, P


# ------------------------------------------------------------------------------------------------ interiors: shared
def room(name, size=(8, 6), h=2.6, floor="old_linoleum_flooring_01", wall="beige_wall_001", wall_tint=(0.92, 0.88, 0.78),
         floor_scale=0.8, walls=("back", "left")):
    """Open-cut room (two walls so the camera sees in), PBR floor and walls, skirting board."""
    W_, D_ = size
    fm = tex(floor, floor_scale); wm = tex(wall, 0.6, wall_tint)
    out = [ground(name + "_floor", (0, 0), (W_, D_), fm)]
    sk = mat("skirting", (0.6, 0.58, 0.54), 0.5)
    if "back" in walls:
        out += [box(name + "_wb", (0, D_ / 2, h / 2), (W_, 0.12, h), wm), box(name + "_skb", (0, D_ / 2 - 0.07, 0.05), (W_, 0.02, 0.1), sk)]
    if "left" in walls:
        out += [box(name + "_wl", (-W_ / 2, 0, h / 2), (0.12, D_, h), wm), box(name + "_skl", (-W_ / 2 + 0.07, 0, 0.05), (0.02, D_, 0.1), sk)]
    if "right" in walls:
        out += [box(name + "_wr", (W_ / 2, 0, h / 2), (0.12, D_, h), wm)]
    return out


def try_ph(aid, loc, rz=0.0, **kw):
    try:
        return tk.ph(aid, loc, rz=rz, **kw)[0]
    except Exception as e:
        print("skip", aid, e)
        return None


# ------------------------------------------------------------------------------------------------ HOS: hospital
def hospital_bed(name, loc, rz=0.0, occupied=None):
    """Late-80s hospital bed: steel frame, side rails, mattress, folded blanket, pillow, wheels."""
    steel = mat("bed_steel", (0.62, 0.62, 0.6), 0.35, 0.8)
    sheet = mat("sheet", (0.82, 0.82, 0.8), 0.85); blanket = mat("blanket", (0.55, 0.6, 0.64), 0.9)
    p = []
    p.append(box(name + "_frame", (0, 0, 0.5), (0.95, 2.05, 0.08), steel))
    p.append(box(name + "_matt", (0, 0, 0.62), (0.9, 1.95, 0.16), sheet, bevel=0.04))
    p.append(box(name + "_blanket", (0, -0.25, 0.71), (0.94, 1.3, 0.04), blanket, bevel=0.015))
    p.append(box(name + "_pillow", (0, 0.75, 0.74), (0.6, 0.38, 0.12), sheet, bevel=0.05))
    p.append(box(name + "_head", (0, 1.03, 0.85), (0.95, 0.05, 0.75), steel))
    p.append(box(name + "_foot", (0, -1.03, 0.75), (0.95, 0.05, 0.5), steel))
    for sx in (-0.5, 0.5):
        p.append(box(name + "_rail", (sx, 0.25, 0.85), (0.03, 1.1, 0.03), steel))
        p.append(box(name + "_rail2", (sx, 0.25, 0.73), (0.03, 1.1, 0.03), steel))
        for sy in (-0.9, 0.9):
            p.append(cyl(name + "_leg", (sx * 0.9, sy, 0.1), (sx * 0.9, sy, 0.5), 0.02, steel, verts=8))
            p.append(sphere(name + "_wheel", (sx * 0.9, sy, 0.06), 0.06, mat("castor", (0.05, 0.05, 0.05), 0.5), seg=12))
    if occupied:   # a covered shape under the blanket (no face shown)
        p.append(box(name + "_body", (0, -0.05, 0.76), (0.42, 1.5, 0.12), blanket, bevel=0.06))
        p.append(sphere(name + "_headshape", (0, 0.72, 0.84), 0.1, tk.clay_skin("patient_clay"), (0.85, 1.0, 1.1), seg=24))
    g = empty(name, loc, math.radians(rz)); parent_all(p, g)
    return g


def iv_stand(name, loc):
    steel = mat("iv_steel", (0.65, 0.65, 0.63), 0.3, 0.9)
    bag = mat("iv_bag", (0.85, 0.88, 0.86), 0.2, alpha=0.7)
    p = [cyl(name, (0, 0, 0.05), (0, 0, 1.9), 0.015, steel, verts=8), box(name + "_hook", (0, 0, 1.9), (0.35, 0.02, 0.02), steel),
         box(name + "_bag", (0.15, 0, 1.75), (0.1, 0.03, 0.2), bag, bevel=0.01)]
    for a in range(5):
        aa = 2 * math.pi * a / 5
        p.append(box(name + "_foot", (0.15 * math.cos(aa), 0.15 * math.sin(aa), 0.04), (0.3, 0.03, 0.02), steel, rot=(0, 0, aa)))
    g = empty(name + "_g", loc); parent_all(p, g)
    return g


def monitor_cart(name, loc, rz=0.0):
    P = rk.M()
    p = [box(name + "_cart", (0, 0, 0.5), (0.5, 0.45, 1.0), mat("cart_beige", (0.7, 0.68, 0.62), 0.5)),
         box(name + "_mon", (0, 0, 1.2), (0.45, 0.4, 0.38), mat("mon_body", (0.6, 0.58, 0.54), 0.45), bevel=0.02),
         box(name + "_scr", (0, -0.205, 1.22), (0.34, 0.01, 0.26), rk.emission("mon_screen", (0.4, 1.0, 0.6), 2.0))]
    g = empty(name, loc, math.radians(rz)); parent_all(p, g)
    return g


def ward(name="ward", beds=1, occupied=True):
    out = room(name, (7, 6), floor="linoleum_brown", wall="painted_plaster_wall", wall_tint=(0.85, 0.88, 0.86), floor_scale=0.5)
    bl = []
    for i in range(beds):
        x = -1.2 + i * 2.4
        bl.append(hospital_bed(f"{name}_bed{i}", (x, 1.4, 0), 0, occupied=occupied))
        iv_stand(f"{name}_iv{i}", (x + 0.75, 2.0, 0)); monitor_cart(f"{name}_mon{i}", (x - 0.85, 2.2, 0), 10)
    # window with blinds on the left wall and daylight bars
    window(name + "_win", (-3.43, 0.2, 1.5), (1, 0, 0), w=1.8, h=1.3, lit=True, blinds=True)
    # daylight: a sun spot through the blinds throws slatted light bars across floor and bed
    rk.spot(name + "_sun", (-3.34, 0.2, 2.25), (-0.4, 1.2, 0.2), 4500, (1.0, 0.8, 0.55), 60, 0.2, 0.01)
    for i in range(10):     # blind slat shadows (gobo) in front of the spot
        g_ = box(name + "_gobo", (-3.18, 0.2, 1.0 + i * 0.11), (0.02, 1.9, 0.05), mat("gobo", (0.02, 0.02, 0.02), 0.9))
        g_.visible_camera = False
    chair = None
    rk.area(name + "_ceiling", (0, 0.5, 2.55), (0, 0.5, 0), 2.0, 250, (0.95, 0.95, 1.0))
    return bl


def hospital_ext():
    """1980s hospital block: three storeys of ribbon windows, entrance canopy, ambulance bay kerb."""
    P = rk.M(); rng = random.Random(11)
    wm = tex("concrete_tile_facade", 0.4, (0.85, 0.83, 0.78)) if True else None
    out = [box("hosp_block", (0, 8, 6), (40, 14, 12), wm)]
    for fl in range(3):
        for k in range(14):
            out += window(f"hosw{fl}{k}", (-18 + k * 2.75, 0.98, 2.0 + fl * 3.6), (0, -1, 0), w=2.2, h=1.4, lit=rng.random() < 0.6, P=P)
    out.append(box("hosp_canopy", (0, -3, 3.4), (12, 6, 0.35), mat("canopy", (0.7, 0.69, 0.65), 0.5)))
    for x in (-5.5, 5.5):
        out.append(cyl("hosp_col", (x, -5.6, 0), (x, -5.6, 3.25), 0.18, mat("col", (0.7, 0.69, 0.65), 0.5), verts=20))
    out.append(box("hosp_doorglow", (0, 0.92, 1.3), (5, 0.1, 2.6), rk.emission("hosp_door_soft", (1.0, 0.85, 0.65), 1.5)))
    alu = mat("alu_frame", (0.55, 0.55, 0.52), 0.35, 0.8)
    for x in (-2.5, -1.25, 0, 1.25, 2.5):
        out.append(box("hosp_door_mull", (x, 0.86, 1.3), (0.07, 0.07, 2.6), alu))
    out.append(ground("hosp_drive", (0, -10), (70, 26), P["wet"]))
    for x in (-3, 0, 3):
        rk.spot("hosp_down", (x, -3, 3.2), (x, -3, 0), 700, (1.0, 0.75, 0.45), 70, 0.6, 0.15)
    for x in range(-18, 20, 6):     # facade uplights so the block reads, not just its windows
        rk.spot("hosp_up", (x, -0.6, 0.1), (x, 1.0, 9.0), 3500, (1.0, 0.75, 0.5), 55, 0.7, 0.2)
    for x in (-14, 14, -22, 22):
        linked("island_tree_02", (x, -2.5, 0), rng.uniform(0, 360), 1.0, 6.0)
    return dict(door=(0, -1, 0))


# ------------------------------------------------------------------------------------------------ CRK: Carr kitchen 1988
def kitchen():
    out = room("kit", (7, 5.5), floor="old_linoleum_flooring_01", wall="beige_wall_002", wall_tint=(0.95, 0.9, 0.78))
    wood = tex("wood_floor", 1.4, (0.62, 0.45, 0.3)); lam = mat("laminate_top", (0.75, 0.72, 0.62), 0.35, coat=0.4)
    knob = mat("cab_knob", (0.65, 0.5, 0.25), 0.3, 1.0)
    y = 2.75 - 0.32
    for i in range(7):   # base cabinets + uppers with panel doors along the back wall
        x = -3.0 + 0.6 + i * 0.62
        out.append(box("kit_base", (x, y, 0.45), (0.6, 0.6, 0.9), wood))
        out.append(box("kit_basepan", (x, y - 0.305, 0.48), (0.46, 0.015, 0.62), wood))
        out.append(sphere("kit_knob", (x + 0.2, y - 0.32, 0.72), 0.015, knob, seg=10))
        if i not in (3, 4):
            out.append(box("kit_upper", (x, 2.75 - 0.2, 1.85), (0.6, 0.35, 0.75), wood))
            out.append(box("kit_upan", (x, 2.75 - 0.38, 1.85), (0.46, 0.015, 0.6), wood))
    out.append(box("kit_counter", (-0.85, y - 0.02, 0.92), (4.4, 0.66, 0.04), lam))
    out.append(box("kit_sink", (0.05, y - 0.05, 0.9), (0.75, 0.45, 0.04), mat("sink_steel", (0.7, 0.7, 0.68), 0.25, 1.0)))
    window("kit_win", (0.05, 2.7, 1.55), (0, -1, 0), w=1.1, h=0.9, lit=False, blinds=True)
    st = try_ph("electric_stove", (-2.6, y, 0), rz=0, height=0.92) if False else None
    try_ph("vintage_microwave", (-1.6, y, 0.94), height=0.3)
    # fridge (almond 1980s) with handle
    fr = mat("fridge_almond", (0.78, 0.74, 0.62), 0.35, coat=0.6)
    out.append(box("kit_fridge", (2.75, y, 0.88), (0.8, 0.72, 1.76), fr, bevel=0.03))
    out.append(box("kit_fridge_gap", (2.75, y - 0.365, 1.22), (0.78, 0.01, 0.01), mat("gap", (0.1, 0.1, 0.1), 0.8)))
    out.append(box("kit_fridge_h1", (2.42, y - 0.39, 1.45), (0.03, 0.04, 0.35), fr))
    out.append(box("kit_fridge_h2", (2.42, y - 0.39, 0.9), (0.03, 0.04, 0.35), fr))
    # table + chairs
    out.append(try_ph("WoodenTable_02", (0.2, -0.6, 0), height=0.76) if False else box("kit_table", (0.2, -0.6, 0.74), (1.4, 0.9, 0.04), wood))
    for sx in (-0.6, 0.6):
        for sy in (-0.42, 0.42):
            out.append(cyl("kit_tleg", (0.2 + sx, -0.6 + sy, 0), (0.2 + sx, -0.6 + sy, 0.72), 0.03, wood, verts=10))
    for (cx, cy, f) in ((-0.65, -0.6, 0), (1.05, -0.6, 180), (0.2, -1.25, 90)):
        tk.chair((cx, cy), f)
    out.append(rk.area("kit_ceiling", (0, 0, 2.5), (0, 0, 0), 2.5, 260, (1.0, 0.85, 0.65)))
    return dict(counter=(-0.85, y - 0.1, 0.94), table=(0.2, -0.6, 0.76), fridge=(2.75, y, 0))


def carrier8(loc, rz=0.0, empties=4, full=3, broken=1, accent_full=False, handle=True):
    """Cardboard 8-bottle carrier with dividers; bottles in slots: empty / full (cap) / broken (base + shards)."""
    card = mat("carrier_card", (0.55, 0.46, 0.34), 0.85)
    p = [box("car_base", (0, 0, 0.004), (0.29, 0.15, 0.008), card)]
    for sx in (-0.146, 0.146):
        p.append(box("car_end", (sx, 0, 0.09), (0.006, 0.15, 0.18), card))
    for sy in (-0.076, 0.076):
        p.append(box("car_side", (0, sy, 0.06), (0.29, 0.006, 0.12), card))
    if handle:
        p.append(box("car_mid", (0, 0, 0.14), (0.29, 0.006, 0.28), card))
        p.append(box("car_handle", (0, 0, 0.29), (0.12, 0.008, 0.03), card))
    else:
        p.append(box("car_mid", (0, 0, 0.06), (0.29, 0.006, 0.12), card))
    for k in range(1, 4):
        p.append(box("car_div", (-0.146 + k * 0.073, 0, 0.06), (0.004, 0.15, 0.12), card))
    slots = [(-0.11 + i * 0.073, s * 0.037) for s in (-1, 1) for i in range(4)]
    kinds = ["full"] * full + ["broken"] * broken + ["empty"] * empties     # front row (-Y): full + broken
    bottles = []
    for (x, y), k in zip(slots, kinds):
        if k == "broken":
            gl = mat("bottle_glass", (0.82, 0.86, 0.84), 0.03)
            b = lathe("broken_base", [(0.0, 0.0), (0.028, 0.0), (0.031, 0.004), (0.032, 0.02), (0.032, 0.045)], gl, (x, y, 0.008))
            p.append(b)
            for j in range(5):
                p.append(box("shard", (x + 0.02 * math.cos(j * 1.3), y + 0.02 * math.sin(j * 1.3), 0.012), (0.02, 0.012, 0.002), gl, rot=(0.3, 0.2, j)))
        else:
            bb = cola_bottle(f"bottle_{k}", (x, y, 0.008), fill=0.92 if k == "full" else 0.0, cap=(k == "full"), accent=(accent_full and k == "full"))
            p += bb; bottles.append((k, bb))
    g = empty("carrier8", loc, math.radians(rz)); parent_all(p, g)
    return g, bottles


# ------------------------------------------------------------------------------------------------ CRH: living room
def living_room():
    out = room("liv", (7, 6), floor="dirty_carpet", wall="beige_wall_001", wall_tint=(0.9, 0.84, 0.72), floor_scale=1.0)
    sofa = try_ph("Sofa_01", (0, 1.9, 0), rz=0, width=2.1)
    arm = try_ph("ArmChair_01", (-2.2, 0.4, 0), rz=110, width=0.9)
    try_ph("CoffeeTable_01", (0, 0.6, 0), width=1.1)
    tv = try_ph("Television_01", (0.2, -1.8, 0), rz=0, height=0.95)
    try_ph("side_table_01", (1.35, 2.0, 0), height=0.55)
    try_ph("ceiling_fan", (0, 0.5, 2.4), height=0.4, floor=False)
    window("liv_win", (-3.43, 1.0, 1.4), (1, 0, 0), w=1.6, h=1.2, lit=False, blinds=True)
    rk.area("liv_lamp", (1.4, 2.0, 1.4), (0, 1, 0.5), 0.5, 120, (1.0, 0.7, 0.4))
    rk.area("liv_ceiling", (0, 0.5, 2.5), (0, 0.5, 0), 2.5, 200, (1.0, 0.82, 0.6))
    return dict(sofa=(0, 1.9, 0), tv=(0.2, -1.8, 0))


# ------------------------------------------------------------------------------------------------ LAB
def instrument(name, loc, rz=0.0):
    """Benchtop atomic-absorption style spectrometer + strip-chart recorder (generic, no brand)."""
    beige = mat("inst_beige", (0.74, 0.72, 0.66), 0.45); dark = mat("inst_dark", (0.12, 0.12, 0.12), 0.5)
    p = [box(name + "_body", (0, 0, 0.18), (1.1, 0.5, 0.36), beige, bevel=0.01),
         box(name + "_hood", (0.25, 0, 0.5), (0.3, 0.3, 0.28), mat("inst_steel", (0.6, 0.6, 0.6), 0.3, 0.8)),
         box(name + "_panel", (-0.25, -0.252, 0.2), (0.5, 0.01, 0.2), dark),
         box(name + "_rec", (-0.75, 0.0, 0.12), (0.4, 0.42, 0.24), beige, bevel=0.01),
         plane_uv(name + "_paper", (-0.75, -0.06, 0.247), (0.32, 0.25), img_mat("notepad.png", 0.7, "chartpaper"))]
    for i in range(6):
        p.append(cyl(name + "_knob", (-0.4 + i * 0.07, -0.26, 0.15), (-0.4 + i * 0.07, -0.28, 0.15), 0.014, dark, verts=12))
    # readout window, sample port with a funnel, side vents, nameplate strip, lamp housing
    p.append(box(name + "_readout", (-0.25, -0.257, 0.27), (0.22, 0.006, 0.06), rk.emission("readout", (1.0, 0.45, 0.1), 2.0)))
    p.append(box(name + "_port", (0.25, -0.2, 0.37), (0.12, 0.12, 0.02), dark))
    p.append(lathe(name + "_funnel", [(0.0, 0.0), (0.012, 0.0), (0.035, 0.05), (0.036, 0.052)], mat("inst_steel", (0.6, 0.6, 0.6), 0.3, 0.8), (0.25, -0.2, 0.38), seg=24))
    for i in range(7):
        p.append(box(name + "_vent", (0.552, -0.1 + i * 0.035, 0.18), (0.004, 0.02, 0.18), dark))
    p.append(box(name + "_strip", (0.0, -0.252, 0.33), (1.08, 0.004, 0.02), mat("inst_strip", (0.25, 0.28, 0.32), 0.4)))
    p.append(cyl(name + "_lamp", (0.4, 0.15, 0.36), (0.4, 0.15, 0.48), 0.06, mat("inst_steel", (0.6, 0.6, 0.6), 0.3, 0.8), verts=24))
    g = empty(name, loc, math.radians(rz)); parent_all(p, g)
    return g


def lab(name="lab"):
    out = room(name, (8, 6), floor="floor_tiles_08", wall="painted_plaster_wall", wall_tint=(0.86, 0.88, 0.88))
    steel = mat("bench_steel", (0.55, 0.56, 0.56), 0.3, 0.7); top = mat("bench_top", (0.12, 0.12, 0.12), 0.35, coat=0.5)
    out.append(box(name + "_bench", (0, 2.2, 0.45), (6, 0.8, 0.9), steel))
    out.append(box(name + "_benchtop", (0, 2.2, 0.92), (6.1, 0.85, 0.04), top))
    out.append(box(name + "_island", (0.5, -0.2, 0.45), (3.0, 1.2, 0.9), steel))
    out.append(box(name + "_islandtop", (0.5, -0.2, 0.92), (3.1, 1.25, 0.04), top))
    instrument(name + "_aa", (-1.5, 2.2, 0.94))
    try_ph("chemistry_set", (1.3, 2.25, 0.94), width=0.6)
    try_ph("vintage_microscope", (2.4, 2.2, 0.94), height=0.35)
    try_ph("bunsen_burner", (0.6, 2.1, 0.94), height=0.2)
    try_ph("steel_frame_shelves_01", (-3.0, 2.6, 0), height=2.0) if False else None
    rk.area(name + "_ceiling", (0, 0.8, 2.6), (0, 0.8, 0), 3.0, 320, (0.95, 0.97, 1.0))
    return dict(bench=(0, 2.2, 0.94), island=(0.5, -0.2, 0.94))


# ------------------------------------------------------------------------------------------------ explainer: body silhouette
def body_zones(fig, zones=(), m_hot=None):
    """Explainer body: chosen zones (bone groups) glow #E3FF00 with soft edges: a per-vertex weight attribute
    drives a clay/yellow shader mix (no stair-stepped face boundaries)."""
    h = fig.h; b = h.body
    groups = {"chest": ["spine01", "spine02", "spine03", "breast.L", "breast.R", "clavicle.L", "clavicle.R"],
              "stomach": ["spine04", "spine05", "pelvis.L", "pelvis.R", "root"],
              "arms": [f"{a}.{s}" for a in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02") for s in "LR"],
              "legs": [f"{a}.{s}" for a in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02") for s in "LR"] + ["pelvis.L", "pelvis.R"]}
    import numpy as np
    w = np.zeros(len(b.data.vertices))
    gi = {vg.name: vg.index for vg in b.vertex_groups}
    for z in zones:
        want = {gi[n] for n in groups[z] if n in gi}
        for v in b.data.vertices:            # skin weights straight from this mesh's own vertex groups
            t = sum(g.weight for g in v.groups if g.group in want)
            if t > w[v.index]:
                w[v.index] = t
    neck_z = h.bone_head("neck01").z - 0.09 if "neck01" in h.arm.pose.bones else 1.36
    zs = np.array([(b.matrix_world @ v.co).z for v in b.data.vertices])
    w[zs > neck_z] = 0.0          # never glow at the neck: under the egg head it reads like a mouth
    at = b.data.attributes.get("zone") or b.data.attributes.new("zone", 'FLOAT', 'POINT')
    at.data.foreach_set("value", w.astype(np.float32))
    # stylised anatomical figure: one smooth matte milky-glass shell; zones glow from inside it
    m = bpy.data.materials.new(fig.name + "_zones"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    shell = N["Principled BSDF"]; shell.inputs['Base Color'].default_value = (0.62, 0.66, 0.7, 1)
    shell.inputs['Roughness'].default_value = 0.35; shell.inputs['Transmission Weight'].default_value = 0.55
    shell.inputs['Subsurface Weight'].default_value = 0.3; shell.inputs['Coat Weight'].default_value = 0.5
    hot = N.new("ShaderNodeEmission"); hot.inputs['Color'].default_value = (0.78, 1.0, 0.0, 1); hot.inputs['Strength'].default_value = 1.4
    atn = N.new("ShaderNodeAttribute"); atn.attribute_name = "zone"
    mr = N.new("ShaderNodeMapRange"); mr.inputs['From Min'].default_value = 0.25; mr.inputs['From Max'].default_value = 0.65
    mr.interpolation_type = 'SMOOTHSTEP'; L.new(atn.outputs['Fac'], mr.inputs['Value'])
    geo = N.new("ShaderNodeNewGeometry")
    front = N.new("ShaderNodeMath"); front.operation = 'SUBTRACT'; front.inputs[0].default_value = 1.0
    L.new(geo.outputs['Backfacing'], front.inputs[1])
    fac = N.new("ShaderNodeMath"); fac.operation = 'MULTIPLY'; L.new(mr.outputs[0], fac.inputs[0]); L.new(front.outputs[0], fac.inputs[1])
    k = N.new("ShaderNodeMath"); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 0.8; L.new(fac.outputs[0], k.inputs[0])
    mix = N.new("ShaderNodeMixShader"); L.new(k.outputs[0], mix.inputs[0]); L.new(shell.outputs[0], mix.inputs[1]); L.new(hot.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N["Material Output"].inputs['Surface'])
    b.data.materials.clear(); b.data.materials.append(m)
    for p_ in b.data.polygons:
        p_.material_index = 0
    return m


# ------------------------------------------------------------------------------------------------ explainer pieces
PAWN = [(0.0, 0.0), (0.09, 0.0), (0.09, 0.02), (0.06, 0.04), (0.045, 0.12), (0.06, 0.135), (0.035, 0.15), (0.05, 0.19), (0.04, 0.23), (0.0, 0.24)]


_MINI = {}
MINI_KINDS = (("man", "shirt"), ("woman", "w_blouse_cream"), ("teen", "teen"), ("heavy", "polo"))


def _mini_data(kind, outfit):
    """Bake a standing cast figure (faceless, clothed) into one static mesh for miniatures (made once)."""
    key = (kind, outfit)
    if key in _MINI:
        return _MINI[key]
    import bmesh
    f = tk.Fig("minitpl_" + kind, kind, outfit).place((0, 0, -500), 0).stand(weight="L")
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in f.all_meshes():
        oe = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(oe, preserve_all_data_layers=False, depsgraph=dg)
        me.transform(Matrix.Translation((0, 0, 500)) @ o.matrix_world)
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    data = bpy.data.meshes.new("mini_" + kind); bm.to_mesh(data); bm.free()
    data.materials.clear()
    for p_ in data.polygons:
        p_.use_smooth = True
    zs = [v.co.z for v in data.vertices]; data["h"] = max(zs) - min(zs)
    names = {o.name for o in [f.root] + list(f.root.children_recursive) + [f.h.arm] + list(f.h.arm.children_recursive)}
    for nm in names:
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            bpy.data.objects.remove(ob)
    if f.root in rk.STATE["figs"]:
        rk.STATE["figs"].remove(f.root)
    _MINI[key] = data
    return data


def set_obj_mat(o, m):
    """Per-object material (miniatures share mesh data)."""
    if not o.material_slots:
        o.data.materials.append(None)
    for sl in o.material_slots:
        sl.link = 'OBJECT'; sl.material = m


def pawn(name, loc, hot_=False, s=1.0, kind=None, heading=None):
    """Explainer person marker: a small faceless clay figure miniature in the cast style (no chess pawns).
    Height = 0.28 * s (same footprint as the old pawn)."""
    import zlib
    k = kind or MINI_KINDS[zlib.crc32(name.encode()) % len(MINI_KINDS)]
    data = _mini_data(*k)
    o = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(o)
    sc = 0.28 * s / data["h"]; o.scale = (sc, sc, sc); o.location = loc
    o.rotation_euler.z = math.radians(heading if heading is not None else (zlib.crc32(name.encode()) % 40) - 20)
    m = mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6) if hot_ else mat("exp_clay", (0.72, 0.72, 0.7), 0.6)
    set_obj_mat(o, m)
    return o


TILE_TEXT = False      # hub: no words in 3D; tile labels go in as post overlays (graphics list)
# hub: bare slabs don't read; a tile whose label is one of these carries a small clay icon instead of the word
TILE_ICON = {"THREAT": "letter", "THREATS": "letter", "HOSTILITY": "letter", "ARGUMENTS": "letter", "LETTER": "letter",
             "NEIGHBOUR": "house", "NEIGHBOURS": "house", "POISON": "flask", "THALLIUM": "flask", "CHEMISTRY": "flask",
             "OPPORTUNITY": "key", "WITNESS": "eye", "BOOKLET": "book", "BOTTLES": "bottle", "NOTEBOOK": "notebook", "TL": "flask",
             "BROWN BOTTLE": "brown", "FILES": "book", "CAPPER": "capper", "CAPS": "cap",
             "KNOWLEDGE": "book", "DISCOVERIES": "brown"}


def tile(name, loc, text="", size=(0.6, 0.6, 0.08), hot_=False, dim=False, font_size=0.22, icon_scale=None):
    """A clay tile. Its label is NOT engraved (TILE_TEXT False): the text goes into the overlay list for post."""
    m = mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6) if hot_ else \
        (mat("exp_dim", (0.22, 0.23, 0.24), 0.7) if dim else mat("exp_clay", (0.72, 0.72, 0.7), 0.6))
    t = box(name, (loc[0], loc[1], loc[2] + size[2] / 2), size, m, bevel=0.01)
    ic = TILE_ICON.get(str(text).strip().upper())
    if ic and not TILE_TEXT:
        tile_icon(ic, (loc[0], loc[1], loc[2] + size[2]), s=icon_scale or min(1.2, min(size[0], size[1]) / 0.36), hot_tile=hot_)
    if text and TILE_TEXT:
        cu = bpy.data.curves.new(name + "_txt", 'FONT'); cu.body = text; cu.size = font_size; cu.extrude = 0.006
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        f = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
        if os.path.exists(f):
            cu.font = bpy.data.fonts.load(f, check_existing=True)
        o = bpy.data.objects.new(name + "_txt", cu); bpy.context.scene.collection.objects.link(o)
        o.location = (loc[0], loc[1], loc[2] + size[2] + 0.001)
        o.data.materials.append(mat("tile_ink", (0.05, 0.06, 0.07), 0.5))
    return t


def link_line(a, b, hot_=True, dashed=False, z=0.02, r=0.018):
    m = mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6) if hot_ else mat("exp_dim", (0.22, 0.23, 0.24), 0.7)
    a, b = Vector((a[0], a[1], z)), Vector((b[0], b[1], z))
    if not dashed:
        return [cyl("link", a, b, r, m, verts=10)]
    n = int((b - a).length / 0.12); out = []
    for i in range(0, n, 2):
        out.append(cyl("link_d", a.lerp(b, i / n), a.lerp(b, (i + 1) / n), r, m, verts=10))
    return out


# ------------------------------------------------------------------------------------------------ TRH: Trepal house interiors
SHELF_LEVELS = (0.37, 0.63, 0.89, 1.19)      # wooden_bookshelf_worn at height 1.9: board tops (bounds probe)


def home_office():
    out = room("hof", (5, 4), floor="dirty_carpet", wall="beige_wall_002", wall_tint=(0.88, 0.86, 0.8))
    wood = tex("wood_floor", 1.2, (0.5, 0.38, 0.26)); beige = mat("pc_beige", (0.78, 0.75, 0.66), 0.45)
    out.append(box("hof_desk", (0, 1.4, 0.74), (1.6, 0.75, 0.04), wood))
    for sx in (-0.75, 0.75):
        out.append(box("hof_ped", (sx, 1.4, 0.37), (0.08, 0.7, 0.74), wood))
    # 1980s PC: system unit, CRT monitor, keyboard; dot-matrix printer with fanfold paper
    out.append(box("pc_unit", (-0.15, 1.55, 0.83), (0.5, 0.42, 0.14), beige, bevel=0.01))
    out.append(box("crt", (-0.15, 1.58, 1.08), (0.36, 0.36, 0.34), beige, bevel=0.03))
    out.append(box("crt_scr", (-0.15, 1.395, 1.09), (0.27, 0.01, 0.2), rk.emission("crt_glow", (0.5, 1.0, 0.55), 1.2)))
    out.append(box("kbd", (-0.15, 1.2, 0.775), (0.46, 0.17, 0.03), beige, rot=(math.radians(4), 0, 0)))
    # dot-matrix printer: body, dark platen slot, smoked dust cover, platen knob, front panel, tractor-feed paper
    out.append(box("printer", (0.5, 1.5, 0.82), (0.44, 0.32, 0.12), beige, bevel=0.012))
    out.append(box("printer_top", (0.5, 1.56, 0.885), (0.42, 0.2, 0.012), beige, bevel=0.004))
    out.append(box("printer_slot", (0.5, 1.45, 0.882), (0.36, 0.035, 0.01), mat("slot", (0.06, 0.06, 0.06), 0.6)))
    out.append(box("printer_cover", (0.5, 1.53, 0.9), (0.38, 0.12, 0.004), mat("smoke", (0.15, 0.13, 0.1), 0.1, alpha=0.6),
                   rot=(math.radians(18), 0, 0)))
    out.append(cyl("printer_knob", (0.725, 1.47, 0.86), (0.745, 1.47, 0.86), 0.02, mat("knob", (0.2, 0.2, 0.2), 0.4)))
    out.append(box("printer_panel", (0.36, 1.338, 0.81), (0.1, 0.004, 0.03), mat("panel_dark", (0.12, 0.12, 0.12), 0.4)))
    for i in range(3):
        out.append(box("printer_led", (0.33 + i * 0.025, 1.335, 0.81), (0.006, 0.003, 0.006), rk.emission("led_g", (0.3, 1.0, 0.3), 2.0)))
    out.append(plane_uv("fanfold", (0.5, 1.44, 0.965), (0.32, 0.16), img_mat("booklet_page.png", 0.7, "fanfold"), rot=(math.radians(78), 0, 0)))
    for x in (0.325, 0.675):     # tractor-feed strips with sprocket holes either side of the page
        out.append(plane_uv("fanfold_strip", (x, 1.44, 0.965), (0.025, 0.16), img_mat("sprocket.png", 0.7, "sprocket"), rot=(math.radians(78), 0, 0)))
    out.append(box("fanfold_stack", (0.5, 1.8, 0.79), (0.38, 0.28, 0.06), mat("paper_stack", (0.85, 0.84, 0.8), 0.8)))
    out.append(box("fanstack", (0.5, 1.12, 0.36), (0.38, 0.27, 0.06), mat("paper_stack", (0.8, 0.78, 0.72), 0.8)))
    try_ph("wooden_bookshelf_worn", (1.9, 1.75, 0), height=1.9)
    # manuals and reference books on the shelves (encyclopedia set model; the decorative set has no gltf)
    for z in SHELF_LEVELS:
        try_ph("book_encyclopedia_set_01", (1.9, 1.7, z), width=0.62)
    lamp_ = try_ph("desk_lamp_arm_01", (-0.65, 1.55, 0.76), height=0.45); clay_override([lamp_], mat("lamp_metal", (0.32, 0.33, 0.33), 0.35, 0.8)) if lamp_ else None
    rk.area("hof_ceiling", (0, 0.5, 2.5), (0, 0.5, 0), 2.0, 160, (1.0, 0.8, 0.55))
    return dict(chair=(-0.15, 0.75), desk=(0, 1.4, 0.76))


def dining_room(game=False, meal=False):
    out = room("dr", (6, 5), floor="wood_floor", wall="beige_wall_001", wall_tint=(0.9, 0.86, 0.76), floor_scale=1.0)
    wood = tex("wood_floor", 1.0, (0.5, 0.36, 0.24))
    out.append(box("dr_table", (0, 0.4, 0.74), (1.8, 1.0, 0.05), wood, bevel=0.01))
    for sx in (-0.8, 0.8):
        for sy in (-0.4, 0.4):
            out.append(cyl("dr_leg", (sx, 0.4 + sy, 0), (sx, 0.4 + sy, 0.72), 0.035, wood, verts=12))
    try_ph("Chandelier_01", (0, 0.4, 2.0), height=0.6, floor=False)
    try_ph("vintage_cabinet_01", (0, 2.3, 0), height=1.6)
    window("dr_win", (-2.94, 0.4, 1.4), (1, 0, 0), w=1.6, h=1.3, lit=False, blinds=True)
    seats = [((-1.25, 0.4), 0), ((1.25, 0.4), 180), ((0, -0.4), 90), ((0, 1.2), -90)]
    if game:
        cards = [img_mat(f"clue{i}.png", 0.7, f"gclue{i}") for i in range(4)]
        for i in range(10):
            paper(f"gcard{i}", (-0.6 + (i % 5) * 0.28, 0.25 + (i // 5) * 0.3, 0.771 + i * 0.0005), (0.1, 0.15), cards[i % 4], rz=math.radians(-20 + i * 7))
        plane_uv("floorplan", (0.35, 0.55, 0.768), (0.5, 0.36), img_mat("register.png", 0.7, "floorplan"))
        for i in range(3):
            box(f"folder{i}", (-0.55 + i * 0.25, 0.75, 0.775 + i * 0.01), (0.22, 0.3, 0.012), mat("folder", (0.6, 0.55, 0.42), 0.7), rot=(0, 0, math.radians(i * 8)))
    if meal:
        for (x, y), f in seats[:3]:
            a = math.radians(f)
            plate("dplate", (x + math.cos(a) * 0.45, y + math.sin(a) * 0.45, 0.765))
            glass_tumbler("dglass", (x + math.cos(a) * 0.45 + 0.15, y + math.sin(a) * 0.45 + 0.1, 0.765))
        lathe("salad", [(0, 0), (0.06, 0), (0.13, 0.08), (0.135, 0.085)], mat("bowl", (0.7, 0.68, 0.6), 0.3, coat=0.5), (0, 0.45, 0.765))
    rk.area("dr_ceiling", (0, 0.4, 2.4), (0, 0.4, 0), 2.0, 200, (1.0, 0.78, 0.5))
    return dict(seats=seats, table=(0, 0.4, 0.765))


# ------------------------------------------------------------------------------------------------ TGA: Trepal's detached garage
def garage(search=False):
    out = room("gar", (6, 6.5), floor="concrete_floor_worn_001", wall="concrete_block_wall", wall_tint=(0.85, 0.84, 0.8), floor_scale=0.6)
    wood = mat("bench_paint", (0.26, 0.3, 0.27), 0.55)          # painted grey-green garage bench (the wood texture read red)
    # workbench along the back wall with drawers
    out.append(box("wb_top", (0, 2.85, 0.9), (3.2, 0.7, 0.06), wood))
    out.append(box("wb_body", (0, 2.9, 0.45), (3.1, 0.6, 0.86), wood))
    for i in range(4):
        out.append(box("wb_drawer", (-1.15 + i * 0.75, 2.59, 0.75), (0.68, 0.02, 0.18), wood))
        out.append(box("wb_pull", (-1.15 + i * 0.75, 2.57, 0.75), (0.12, 0.02, 0.02), mat("pull", (0.4, 0.4, 0.38), 0.3, 0.9)))
    # pegboard + tools
    out.append(box("pegboard_back", (0, 3.19, 1.7), (2.6, 0.02, 1.0), mat("pegboard_edge", (0.45, 0.37, 0.27), 0.8)))
    out.append(plane_uv("pegboard", (0, 3.175, 1.7), (2.6, 1.0), img_mat("pegboard.png", 0.8, "pegboard"), rot=(math.radians(90), 0, 0)))
    tools = ("adjustable_wrench", "cross_pein_hammer", "screwdriver", "pliers", "rusted_hacksaw", "screwdriver", "adjustable_wrench",
             "pliers", "cross_pein_hammer", "screwdriver")
    for i, aid in enumerate(tools):     # two rows of hanging tools
        x = -1.05 + (i % 5) * 0.5 + (0.12 if i >= 5 else 0); z = 1.95 if i < 5 else 1.5
        o = try_ph(aid, (x, 3.15, z), height=(0.25 if aid != "rusted_hacksaw" else 0.2) * (0.85 if i >= 5 else 1.0), floor=False)
        if o and aid in ("screwdriver", "pliers"):     # their red handles: neutral (red is for evidence only)
            clay_override([o], mat("tool_grip", (0.15, 0.2, 0.28), 0.5))
    # jars, cans and paint tins on the steel shelves (boards at about 0.12 / 0.57 / 1.46 m)
    jar = mat("shelf_jar", (0.8, 0.82, 0.78), 0.05); lid = mat("jar_lid", (0.35, 0.36, 0.35), 0.3, 0.8)
    can = mat("paint_can", (0.55, 0.56, 0.55), 0.3, 0.9)
    rng_ = random.Random(11)
    for z, kind in ((0.12, "can"), (0.57, "jar"), (1.46, "jar")):
        for k in range(4):
            y = 1.0 + k * 0.13; x = -2.6 + rng_.uniform(-0.08, 0.08)
            if kind == "can":
                out.append(lathe("pcan", [(0, 0), (0.06, 0), (0.06, 0.12), (0, 0.12)], can, (x, y, z), seg=24))
            else:
                h_ = rng_.uniform(0.1, 0.16)
                out.append(lathe("sjar", [(0, 0), (0.035, 0), (0.035, h_), (0.025, h_ + 0.01), (0, h_ + 0.01)], jar, (x, y, z), seg=24))
                out.append(lathe("sjar_lid", [(0, h_ + 0.01), (0.027, h_ + 0.01), (0.027, h_ + 0.025), (0, h_ + 0.025)], lid, (x, y, z), seg=24))
    try_ph("bench_vice_01", (1.35, 2.85, 0.93), height=0.2)
    # shelves with glassware / chemistry set and a bench capper
    out.append(box("shelf_unit", (-2.6, 1.2, 1.0), (0.45, 1.6, 2.0), mat("shelf_steel", (0.45, 0.45, 0.43), 0.4, 0.6)) if False else None)
    sh_ = try_ph("steel_frame_shelves_02", (-2.6, 1.2, 0), rz=90, height=1.9)
    if sh_:     # its boards read red-orange under the grade: neutral grey steel
        clay_override([sh_], mat("shelf_grey", (0.4, 0.4, 0.39), 0.5, 0.4))
    try_ph("chemistry_set", (-2.6, 1.0, 1.05), rz=90, width=0.5)
    try_ph("bunsen_burner", (-2.55, 1.6, 1.05), height=0.18)
    try_ph("metal_toolbox", (0.9, 2.85, 0.93), width=0.45)
    try_ph("old_drill_press", (2.4, 2.7, 0), height=1.6)
    try_ph("cardboard_box_01", (2.3, 0.4, 0), height=0.45)
    # bare bulb
    out.append(sphere("bulb", (0, 1.5, 2.35), 0.05, rk.emission("bulb", (1.0, 0.75, 0.4), 30.0)))
    rk.point("bulb_light", (0, 1.5, 2.3), 140, (1.0, 0.72, 0.4), 0.05)
    return dict(drawer=(0.35, 2.59, 0.75), bench=(0, 2.85, 0.93), shelf=(-2.6, 1.2, 1.05))


def bench_capper(loc, accent=False):
    steel = mat("capper_steel", (0.45, 0.46, 0.46), 0.3, 0.9) if not accent else rk.M()["red"]
    p = [box("cap_base", (0, 0, 0.02), (0.22, 0.16, 0.04), steel), cyl("cap_col", (0, 0.05, 0.04), (0, 0.05, 0.42), 0.015, steel),
         box("cap_head", (0, 0.0, 0.36), (0.07, 0.12, 0.06), steel), cyl("cap_lever", (0, 0.0, 0.38), (0.0, -0.3, 0.46), 0.008, steel),
         cyl("cap_press", (0, -0.03, 0.33), (0, -0.03, 0.27), 0.016, steel)]
    g = empty("capper", loc); parent_all(p, g)
    return g


def brown_bottle(loc, accent=True):
    amber = mat("amber_glass", (0.35, 0.15, 0.04), 0.05)
    amber.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 0.8
    b = lathe("brown_bottle", [(0, 0), (0.022, 0), (0.024, 0.004), (0.024, 0.06), (0.012, 0.075), (0.01, 0.085), (0.0105, 0.095), (0, 0.095)], amber, loc, seg=32)
    res = lathe("residue", [(0, 0.004), (0.02, 0.004), (0.02, 0.012), (0, 0.012)], mat("residue", (0.85, 0.82, 0.72), 0.8), loc, seg=24)
    cap = lathe("bb_cap", [(0, 0.093), (0.012, 0.093), (0.012, 0.11), (0, 0.11)], mat("bb_cap", (0.08, 0.08, 0.08), 0.5), loc, seg=24)
    return [b, res, cap]


# ------------------------------------------------------------------------------------------------ SHF: sheriff's office
def sheriff_office():
    out = room("shf", (9, 7), floor="laminate_floor_03", wall="painted_plaster_wall", wall_tint=(0.82, 0.84, 0.8))
    for i, (x, y) in enumerate(((-1.6, 0.6), (1.6, 0.6))):
        try_ph("metal_office_desk", (x, y, 0), height=0.76)
        try_ph("office_notepads", (x + 0.2, y - 0.05, 0.77), width=0.25)
    # evidence board on the back wall: cork + pinned papers + strings
    out.append(box("board", (0, 3.42, 1.6), (2.6, 0.04, 1.3), mat("cork", (0.55, 0.42, 0.28), 0.9)))
    for i in range(7):
        plane_uv(f"pin{i}", (-1.0 + (i % 4) * 0.62, 3.395, 1.95 - (i // 4) * 0.6), (0.3, 0.38), img_mat("letter.png" if i == 0 else "notepad.png", 0.7, f"bp{i}"), rot=(math.radians(90), 0, 0))
    try_ph("vintage_cabinet_01", (3.6, 3.0, 0), height=1.4)
    try_ph("hanging_industrial_lamp", (0, 1.0, 2.6), height=0.4, floor=False)
    rk.area("shf_ceiling", (0, 1, 2.8), (0, 1, 0), 3.0, 300, (0.95, 0.95, 0.9))
    return dict(board=(0, 3.4, 1.6), desks=((-1.6, 0.6), (1.6, 0.6)))


# ------------------------------------------------------------------------------------------------ CRT: courtroom
def courtroom():
    out = room("crt", (14, 12), floor="wood_floor", wall="plastered_wall_02", wall_tint=(0.88, 0.84, 0.74), floor_scale=1.0)
    wood = tex("wood_floor", 1.0, (0.45, 0.32, 0.2))
    out.append(box("bench", (0, 4.6, 0.7), (4.0, 1.0, 1.4), wood, bevel=0.01))
    out.append(box("bench_top", (0, 4.6, 1.42), (4.2, 1.1, 0.05), wood))
    out.append(box("bench_dais", (0, 5.2, 0.25), (4.6, 2.0, 0.5), wood))
    out.append(box("witness", (2.9, 4.0, 0.55), (1.2, 1.0, 1.1), wood))
    out.append(box("jury_box", (-4.3, 1.2, 0.5), (0.08, 4.4, 1.0), wood))
    for i in range(6):
        out.append(box("jury_row", (-5.2, -0.5 + i * 0.65, 0.22), (0.5, 0.5, 0.44), mat("jury_seat", (0.35, 0.3, 0.25), 0.7)))
    for x in (-1.6, 1.6):
        out.append(box("counsel", (x, 1.4, 0.74), (2.0, 0.85, 0.05), wood))
        for sx in (-0.9, 0.9):
            out.append(box("counsel_leg", (x + sx, 1.4, 0.37), (0.06, 0.75, 0.72), wood))
    out.append(box("bar_rail", (0, 0.3, 0.5), (9, 0.08, 1.0), wood))
    for r in range(4):
        out.append(box("gallery", (0, -0.8 - r * 1.0, 0.22), (8.0, 0.45, 0.44), wood))
        out.append(box("gallery_back", (0, -0.8 - r * 1.0 - 0.22, 0.65), (8.0, 0.06, 0.5), wood))
    # bench detail: raised panels and a moulded cap on the front, a tall leather chair behind; witness-box rail
    pan = tex("wood_floor", 1.0, (0.38, 0.26, 0.16))
    for k in range(5):
        out.append(box("bench_panel", (-1.6 + k * 0.8, 4.085, 0.72), (0.62, 0.03, 0.9), pan, bevel=0.01))
    out.append(box("bench_cap", (0, 4.04, 1.36), (4.3, 0.08, 0.06), wood, bevel=0.01))
    out.append(box("judge_chair_back", (0, 5.35, 1.55), (0.7, 0.12, 1.1), mat("chair_leather", (0.12, 0.08, 0.06), 0.45), bevel=0.04))
    out.append(box("witness_rail", (2.9, 3.52, 1.13), (1.25, 0.06, 0.05), wood, bevel=0.01))
    for k in range(3):
        out.append(box("witness_panel", (2.5 + k * 0.4, 3.495, 0.55), (0.3, 0.02, 0.8), pan, bevel=0.008))
    # ceiling: drum pendant lights in two rows (no floating discs on the wall)
    shade = mat("pendant_shade", (0.75, 0.72, 0.66), 0.5)
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 2.5):
            out.append(cyl("pendant_rod", (x, y, 4.0), (x, y, 3.3), 0.012, mat("rod", (0.3, 0.3, 0.3), 0.4, 0.8)))
            out.append(lathe("pendant", [(0.0, 3.3), (0.22, 3.3), (0.26, 3.12), (0.0, 3.12)], shade, (x, y, 0)))
            out.append(cyl("pendant_glow", (x, y, 3.125), (x, y, 3.115), 0.24, rk.emission("pendant_soft", (1.0, 0.88, 0.7), 3.0)))
    out.append(box("exhibit_table", (2.6, 2.6, 0.74), (1.4, 0.7, 0.05), wood))
    rk.area("crt_ceiling", (0, 1, 4.5), (0, 1, 0), 6.0, 900, (1.0, 0.85, 0.65))
    return dict(bench=(0, 4.6, 1.45), witness=(2.9, 4.0, 0), jury=(-5.0, 1.2, 0), exhibit=(2.6, 2.6, 0.765))


# ------------------------------------------------------------------------------------------------ PRS / DOJ
def prison_ext():
    out = []
    P = rk.M(); rng = random.Random(9)
    wm = tex("concrete_block_wall_02", 0.4, (0.8, 0.8, 0.76))
    out.append(box("prs_block", (0, 14, 5), (50, 14, 10), wm))
    for k in range(18):
        out.append(box("prs_slit", (-23 + k * 2.7, 6.95, 6), (0.25, 0.1, 1.6), P["win"] if rng.random() < 0.5 else mat("slit_dark", (0.03, 0.03, 0.03), 0.5)))
    out.append(ground("prs_ground", (0, 0), (90, 60), tex("sparse_grass", 0.3)))
    fence = mat("fence_wire", (0.55, 0.55, 0.53), 0.4, 0.8)
    for row, y in enumerate((-2.0, -5.0)):
        for i in range(31):
            x = -30 + i * 2
            out.append(cyl("fpost", (x, y, 0), (x, y, 4.2), 0.05, fence, verts=8))
        out.append(box("fmesh", (0, y, 2.0), (60, 0.01, 4.0), mat("chainlink", (0.5, 0.5, 0.48), 0.5, alpha=0.25)))
        for i in range(120):
            a = i * 0.5
            out.append(cyl("razor", (-30 + a, y, 4.25), (-29.5 + a, y, 4.25), 0.18, fence, verts=8, caps=False))
    for x in (-24, 0, 24):
        out.append(cyl("flood_pole", (x, -8, 0), (x, -8, 12), 0.12, fence, verts=10))
        rk.spot("flood", (x, -8, 12), (x, 2, 0), 4000, (1.0, 0.85, 0.6), 60, 0.5, 0.3)
    return out


def doj_office():
    out = room("doj", (6, 5), floor="dirty_carpet", wall="beige_wall_002", wall_tint=(0.85, 0.85, 0.82))
    wood = tex("wood_floor", 1.2, (0.45, 0.32, 0.22))
    out.append(box("doj_desk", (0, 1.0, 0.74), (1.8, 0.85, 0.05), wood))
    for sx in (-0.82, 0.82):
        out.append(box("doj_ped", (sx, 1.0, 0.37), (0.12, 0.8, 0.74), wood))
    rep = mat("report_cover", (0.72, 0.7, 0.62), 0.7)
    out.append(box("report", (0.1, 0.9, 0.79), (0.24, 0.31, 0.045), rep, bevel=0.003))
    plane_uv("report_page", (-0.25, 0.85, 0.768), (0.21, 0.28), img_mat("booklet_page.png", 0.7, "rp"), rot=(0, 0, 0.1))
    lamp_ = try_ph("desk_lamp_arm_01", (0.7, 1.2, 0.765), height=0.45); clay_override([lamp_], mat("lamp_metal", (0.32, 0.33, 0.33), 0.35, 0.8)) if lamp_ else None
    try_ph("wooden_bookshelf_worn", (-2.4, 2.2, 0), height=2.0)
    window("doj_win", (0, 2.44, 1.5), (0, -1, 0), w=1.6, h=1.3, lit=False, blinds=True)
    rk.area("doj_lamp", (0.6, 0.9, 1.4), (0.1, 0.9, 0.77), 0.3, 40, (1.0, 0.8, 0.5))
    rk.area("doj_ceiling", (0, 0.5, 2.6), (0, 0.5, 0), 2.0, 160, (1.0, 0.85, 0.65))
    return dict(desk=(0, 1.0, 0.77))


# ------------------------------------------------------------------------------------------------ hand-modelled royal palm
_PALM = {}


def _palm_parts():
    """Template meshes: a smooth grey royal-palm trunk (swollen base, crownshaft) and one arching frond with
    ~70 leaflet pairs. Built once; palms are linked duplicates."""
    if _PALM:
        return _PALM
    bark = mat("palm_trunk", (0.55, 0.53, 0.48), 0.8)
    shaft = mat("palm_crownshaft", (0.32, 0.38, 0.22), 0.6)
    leaf = mat("palm_leaf", (0.2, 0.3, 0.1), 0.65)
    prof = [(0.0, 0.0), (0.32, 0.0), (0.3, 0.6), (0.22, 2.0), (0.2, 4.0), (0.23, 6.5), (0.2, 8.5), (0.19, 9.0)]
    tr = lathe("palm_trunk_t", prof, bark, (0, 0, -300), seg=20)
    for i in range(1, 18):   # leaf-scar rings
        z = 0.4 + i * 0.48
        r = 0.2 + 0.05 * math.exp(-z) + (0.03 if z > 6 else 0.0)
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.005, minor_radius=0.012, location=(0, 0, -300 + z))
        t = bpy.context.active_object; t.data.materials.append(bark)
    cs = lathe("palm_shaft_t", [(0.0, 9.0), (0.21, 9.0), (0.25, 9.6), (0.22, 10.6), (0.12, 11.0), (0.0, 11.05)], shaft, (0, 0, -300), seg=20)
    # frond: rachis arc + leaflets (quads) along it
    verts, faces = [], []
    n = 36; L = 4.2
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(Vector((t * L, 0, 0.9 * math.sin(t * math.pi * 0.55) - 1.4 * t * t)))
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        d = (b - a).normalized()
        side = Vector((0, 1, 0))
        ll = 0.95 * math.sin(math.pi * (i + 0.5) / n) + 0.15
        droop = Vector((0, 0, -0.35 * ll))
        for sg in (-1, 1):
            base = a
            tip = a + side * sg * ll + droop + d * 0.15
            k = len(verts)
            verts += [tuple(base), tuple(base + d * 0.06), tuple(tip + d * 0.03), tuple(tip)]
            faces.append((k, k + 1, k + 2, k + 3))
        k = len(verts)
        w = 0.025
        verts += [tuple(a + Vector((0, -w, 0))), tuple(b + Vector((0, -w, 0))), tuple(b + Vector((0, w, 0))), tuple(a + Vector((0, w, 0)))]
        faces.append((k, k + 1, k + 2, k + 3))
    fr = mesh_from("palm_frond_t", verts, faces, leaf)
    fr.location = (0, 0, -300)
    sol = fr.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.01
    _PALM.update(trunk=[o for o in bpy.data.objects if o.name.startswith(("palm_trunk_t", "Torus")) and o.location.z < -250], shaft=cs, frond=fr)
    return _PALM


def royal_palm(loc, h=1.0, seed=0, rz=0.0):
    """A royal palm (Roystonea, common at 1980s Florida resorts): trunk + crownshaft + 14 arching fronds."""
    P_ = _palm_parts(); rng = random.Random(seed)
    g = empty("royal_palm", loc, math.radians(rz)); g.scale = (h, h, h)
    def dup(src, mw):
        o = bpy.data.objects.new(src.name + "_i", src.data); bpy.context.scene.collection.objects.link(o)
        for m_ in src.modifiers:
            if m_.type == 'SOLIDIFY':
                s_ = o.modifiers.new("sol", "SOLIDIFY"); s_.thickness = m_.thickness
        o.parent = g; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = mw
        return o
    for src in P_["trunk"] + [P_["shaft"]]:
        dup(src, Matrix.Translation((0, 0, 300)) @ src.matrix_basis)
    for i in range(18):
        a = 2 * math.pi * i / 18 + rng.uniform(-0.12, 0.12)
        tilt = rng.uniform(-25, 30)
        mw = Matrix.Translation((0, 0, 10.7)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(-tilt), 4, 'Y') @ Matrix.Translation((0, 0, 300)) @ P_["frond"].matrix_basis
        dup(P_["frond"], mw)
    return g


def sky_backdrop(center=(0, 0), dist=45.0, warm=(1.0, 0.62, 0.3), cool=(0.32, 0.36, 0.46), strength=1.4, height=120.0):
    """A far gradient wall (warm horizon to cool sky) behind the set, for morning/dusk shots."""
    m = bpy.data.materials.new("sky_glow_" + str(len(bpy.data.materials))); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); em.inputs['Strength'].default_value = strength
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); L.new(sep.outputs['Z'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].color = (*warm, 1); ramp.color_ramp.elements[1].color = (*cool, 1)
    L.new(ramp.outputs['Color'], em.inputs['Color']); L.new(em.outputs[0], N["Material Output"].inputs['Surface'])
    cx, cy = center
    ramp.color_ramp.elements[1].position = 0.25          # warm band low on the horizon, cool above
    out = [box("sky_n", (cx, cy + dist, height / 2 - 2), (dist * 6, 0.5, height), m),
           box("sky_w", (cx - dist, cy, height / 2 - 2), (0.5, dist * 6, height), m),
           box("sky_e", (cx + dist, cy, height / 2 - 2), (0.5, dist * 6, height), m)]
    for o in out:
        o.visible_shadow = False
    return out


def anatomical(fig, zones=()):
    """Stylised anatomical explainer: the whole figure is one smooth milky semi-transparent shell (no skin detail,
    no colour blocks); symptoms glow INSIDE it as #E3FF00 shapes: nerve lines along the limbs, soft glows in the
    chest and stomach."""
    h = fig.h
    shell = bpy.data.materials.new(fig.name + "_shell"); shell.use_nodes = True
    pb = shell.node_tree.nodes["Principled BSDF"]
    pb.inputs['Base Color'].default_value = (0.75, 0.8, 0.85, 1); pb.inputs['Roughness'].default_value = 0.4
    pb.inputs['Transmission Weight'].default_value = 0.88; pb.inputs['IOR'].default_value = 1.05
    pb.inputs['Coat Weight'].default_value = 0.4
    for o in fig.all_meshes():
        o.data.materials.clear(); o.data.materials.append(shell)
        o.visible_shadow = False
    glow = rk.emission("anat_glow", (0.78, 1.0, 0.0), 6.0)
    soft = rk.emission("anat_glow_soft", (0.78, 1.0, 0.0), 2.5)
    bpy.context.view_layer.update()
    out = []
    def chain(bones, r):
        pts = [h.bone_head(bones[0])] + [h.bone_tail(b) for b in bones]
        for a, b in zip(pts[:-1], pts[1:]):
            out.append(cyl("nerve", a, b, r, glow, verts=10))
            out.append(sphere("nerve_j", b, r * 1.1, glow, seg=10))
    if "arms" in zones:
        for sd in "LR":
            chain([f"clavicle.{sd}", f"upperarm01.{sd}", f"upperarm02.{sd}", f"lowerarm01.{sd}", f"lowerarm02.{sd}"], 0.012)
    if "legs" in zones:
        for sd in "LR":
            chain([f"upperleg01.{sd}", f"upperleg02.{sd}", f"lowerleg01.{sd}", f"lowerleg02.{sd}", f"foot.{sd}"], 0.014)
    if ("arms" in zones) or ("legs" in zones):
        chain(["spine05", "spine04", "spine03", "spine02", "spine01", "neck01"], 0.014)
    if "chest" in zones:
        c = (h.bone_head("spine02") + h.bone_head("spine01")) / 2 + Vector((0, -0.02, 0))
        out.append(sphere("chest_glow", c, 0.12, soft, (1.15, 0.7, 0.9), seg=24))
    if "stomach" in zones:
        c = (h.bone_head("spine04") + h.bone_head("spine03")) / 2 + Vector((0, -0.03, 0))
        out.append(sphere("stomach_glow", c, 0.1, soft, (1.1, 0.75, 0.85), seg=24))
    return shell, out


def open_doorway(prefix, glow=(0.55, 0.42, 0.28), strength=0.25):
    """Show a door as open: the leaf becomes the dim hallway seen through the opening, the panel mouldings go."""
    for o in list(bpy.data.objects):
        if o.name.startswith(prefix + "_pan"):
            bpy.data.objects.remove(o, do_unlink=True)
    leaf = bpy.data.objects.get(prefix + "_leaf")
    if leaf:
        leaf.data.materials.clear()
        leaf.data.materials.append(mat("hall_dim", (0.05, 0.04, 0.03), 0.9, emit=glow, estr=strength))
    return leaf


def tile_icon(kind, loc, s=1.0, hot_tile=True):
    """Small clay icon standing on a tile so it reads without words: letter (envelope), notebook, flask, key, eye,
    house, book, bottle. On a lit tile the icon is dark charcoal clay; on a dim tile it is pale clay."""
    m = mat("icon_dark", (0.12, 0.12, 0.13), 0.5) if hot_tile else mat("icon_pale", (0.78, 0.78, 0.76), 0.55)
    x, y, z = loc
    parts = []
    if kind == "letter":
        parts.append(box("ic_env", (x, y, z + 0.006 * s), (0.22 * s, 0.14 * s, 0.012 * s), m, bevel=0.002))
        for sx in (-1, 1):   # flap folds as two ridges meeting at the centre
            parts.append(box("ic_flap", (x + sx * 0.055 * s, y + 0.03 * s, z + 0.014 * s), (0.12 * s, 0.008 * s, 0.006 * s), m,
                             rot=(0, 0, sx * math.radians(-32))))
    elif kind == "notebook":
        parts.append(box("ic_nb", (x, y, z + 0.012 * s), (0.15 * s, 0.2 * s, 0.024 * s), m, bevel=0.003))
        for k in range(6):
            yy = y - 0.08 * s + k * 0.032 * s
            bpy.ops.mesh.primitive_torus_add(major_radius=0.012 * s, minor_radius=0.003 * s, location=(x - 0.075 * s, yy, z + 0.02 * s),
                                             rotation=(math.radians(90), 0, 0))
            o = bpy.context.active_object; o.data.materials.append(m); parts.append(o)
    elif kind == "flask":
        parts.append(lathe("ic_flask", [(0, 0), (0.07 * s, 0), (0.075 * s, 0.01 * s), (0.02 * s, 0.11 * s), (0.02 * s, 0.16 * s),
                                        (0.026 * s, 0.17 * s), (0, 0.17 * s)], m, (x, y, z), seg=32))
    elif kind == "key":
        bpy.ops.mesh.primitive_torus_add(major_radius=0.04 * s, minor_radius=0.012 * s, location=(x - 0.08 * s, y, z + 0.012 * s))
        o = bpy.context.active_object; o.data.materials.append(m); parts.append(o)
        parts.append(cyl("ic_shaft", (x - 0.04 * s, y, z + 0.012 * s), (x + 0.1 * s, y, z + 0.012 * s), 0.01 * s, m))
        for k in range(2):
            parts.append(box("ic_tooth", (x + 0.06 * s + k * 0.03 * s, y - 0.02 * s, z + 0.012 * s), (0.014 * s, 0.03 * s, 0.018 * s), m))
    elif kind == "eye":
        parts.append(sphere("ic_eye", (x, y, z + 0.02 * s), 0.1 * s, m, (1.0, 0.55, 0.22), seg=32))
        iris = mat("icon_iris", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.8) if not hot_tile else mat("icon_pale", (0.78, 0.78, 0.76), 0.55)
        parts.append(cyl("ic_iris", (x, y, z + 0.04 * s), (x, y, z + 0.043 * s), 0.035 * s, iris))
    elif kind == "house":
        parts.append(box("ic_house", (x, y, z + 0.05 * s), (0.16 * s, 0.12 * s, 0.1 * s), m))
        parts += hip_roof("ic_roof", 0.16 * s, 0.12 * s, 0.05 * s, 0.01 * s, m, m, z + 0.1 * s) if False else []
        parts.append(box("ic_roof", (x, y, z + 0.115 * s), (0.18 * s, 0.14 * s, 0.03 * s), m, bevel=0.01))
    elif kind == "book":
        parts.append(box("ic_book", (x, y, z + 0.015 * s), (0.16 * s, 0.21 * s, 0.03 * s), m, bevel=0.004))
        parts.append(box("ic_pages", (x + 0.004 * s, y, z + 0.015 * s), (0.155 * s, 0.2 * s, 0.024 * s), mat("icon_pale", (0.78, 0.78, 0.76), 0.55)))
    elif kind == "brown":
        parts.append(lathe("ic_brown", [(0, 0), (0.04 * s, 0), (0.04 * s, 0.09 * s), (0.018 * s, 0.11 * s), (0.016 * s, 0.13 * s), (0, 0.13 * s)], m, (x, y, z), seg=32))
    elif kind == "capper":
        parts.append(box("ic_cap_base", (x, y, z + 0.008 * s), (0.14 * s, 0.1 * s, 0.016 * s), m))
        parts.append(cyl("ic_cap_col", (x, y + 0.03 * s, z), (x, y + 0.03 * s, z + 0.2 * s), 0.008 * s, m))
        parts.append(box("ic_cap_head", (x, y, z + 0.17 * s), (0.04 * s, 0.07 * s, 0.035 * s), m))
        parts.append(cyl("ic_cap_lever", (x, y, z + 0.18 * s), (x, y - 0.15 * s, z + 0.22 * s), 0.005 * s, m))
    elif kind == "cap":
        for k, (dx, dy) in enumerate(((-0.04, 0), (0.04, 0.02), (0, -0.04))):
            parts.append(crown_cap(f"ic_crown{k}", (x + dx * s, y + dy * s, z - 0.2275 * s * 0), m, z0=0.0) if False else
                         cyl(f"ic_crown{k}", (x + dx * s, y + dy * s, z), (x + dx * s, y + dy * s, z + 0.012 * s), 0.028 * s, m, verts=21))
    elif kind == "bottle":
        parts.append(lathe("ic_bottle", [(p_[0] * 0.75 * s, p_[1] * 0.75 * s) for p_ in BOTTLE] + [(0, BOTTLE[-1][1] * 0.75 * s)], m, (x, y, z), seg=32))
    return parts


def model_house(name, loc, hot_=False, carport=True, w=14.0, d=9.0):
    """A real ranch house built at 1:1 and shrunk to a 1:100 clay model for the explainer slab."""
    g, _ = ranch_house(name, (0, 0, 0), 0, w=w, d=d, carport=carport, porch=False)
    g.scale = (0.1, 0.1, 0.1); g.location = loc
    if hot_:
        hot([g])
    else:
        clay_override([g])
    return g
