"""Explainer dioramas (ENGAGEMENT_RULES 3): clean top-down miniatures on a dark blue-grey slab, key object #E3FF00.
Miniatures are real set builders scaled down (crematory, vehicles, gurneys) and real clay mannequins scaled down;
no pawns or symbolic stand-ins for people."""
import math
import bpy
from mathutils import Vector as V, Matrix
import tk as T
import tsets as TS
import sb_sets as SS

CLAY = None
HOT = None


def mats():
    global CLAY, HOT
    CLAY = T.mat("exp_clay", (0.3, 0.33, 0.38), 0.7)
    HOT = T.mat("exp_hot", T.YEL, 0.4, emit=T.YEL, estr=2.5)
    return CLAY, HOT


def slab(size=(10, 6)):
    T.setup(); SS.exp_slab(size); mats()


def _new_since(before):
    return [o for o in bpy.data.objects if o not in before]


def group(objs, loc, scale, rz=0.0, name="mini"):
    root = T.empty(name, (0, 0, 0))
    for o in objs:
        if o.parent is None and o != root:
            o.parent = root
    root.scale = (scale,) * 3; root.location = loc; root.rotation_euler.z = math.radians(rz)
    bpy.context.view_layer.update()
    return root


def paint(objs, hot=False):
    m = HOT if hot else CLAY
    for o in objs:
        if o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(m)
        if o.type == 'LIGHT':
            bpy.data.objects.remove(o)


def mini(builder, loc, scale, rz=0.0, hot=False, name="mini"):
    before = set(bpy.data.objects)
    builder()
    objs = _new_since(before)
    lights = [o for o in objs if o.type == 'LIGHT']
    objs = [o for o in objs if o.type != 'LIGHT']
    for l in lights:
        bpy.data.objects.remove(l, do_unlink=True)
    paint(objs, hot)
    return group(objs, V(loc), scale, rz, name)


def crematory(loc, scale=0.08, hot=False, rz=0.0):
    return mini(lambda: TS.crematory((0, 0, 0)), loc, scale, rz, hot, "mini_crem")


def house(loc, scale=0.08, hot=False, rz=0.0):
    """Family house: a gable house (brick walls, pitched roof, porch)."""
    def b():
        brick = T.mat("x", (0.3, 0.3, 0.3), 0.7)
        T.box("h_body", (0, 0, 1.5), (9, 7, 3), brick)
        for s in (-1, 1):
            T.box("h_roof", (0, s * 1.9, 3.9), (9.6, 4.4, 0.2), brick, rot=(math.radians(-33 * s), 0, 0))
        T.box("h_porch", (0, -4.2, 0.15), (4, 1.6, 0.3), brick)
        T.box("h_chim", (2.8, 1, 4.5), (0.8, 0.8, 2), brick)
        for x in (-2.6, 2.6):
            T.box("h_win", (x, -3.52, 1.6), (1.2, 0.05, 1.1), brick)
    return mini(b, loc, scale, rz, hot, "mini_house")


def funeral_home(loc, scale=0.08, hot=False, rz=0.0):
    def b():
        m = T.mat("x", (0.3, 0.3, 0.3), 0.7)
        T.box("f_body", (0, 0, 2.2), (14, 9, 4.4), m)
        T.box("f_roof", (0, 0, 4.6), (14.6, 9.6, 0.4), m)
        T.box("f_porch", (0, -5.2, 4.0), (6, 1.8, 0.3), m)
        for x in (-2.4, -0.8, 0.8, 2.4):
            T.cyl("f_col", (x, -5.8, 2.0), 0.25, 4.0, m, verts=16)
        T.box("f_steps", (0, -5.6, 0.2), (5, 1.4, 0.4), m)
    return mini(b, loc, scale, rz, hot, "mini_fh")


def hearse(loc, scale=0.08, hot=False, rz=0.0):
    return mini(lambda: TS.hearse((0, 0, 0)), loc, scale, rz, hot, "mini_hearse")


def box(loc, size=0.12, hot=True, name="mini_box"):
    o = T.box(name, (loc[0], loc[1], loc[2] + size * 0.4), (size, size * 0.8, size * 0.8), HOT if hot else CLAY, bevel=size * 0.05)
    return o


def figure(role, loc, heading, scale=0.08, hot=False, act=None, name=None):
    """A real clay mannequin, scaled to the miniature."""
    f = T.person(role, (0, 0), heading, act=act, name=name)
    paint(f["objs"], hot)
    g = group(f["objs"], V(loc), scale, 0.0, (name or "fig") + "_mini")
    T.ST["figs"].remove(f)
    return g


def line(a, b, z=0.03, r=0.025, hot=True, name="link"):
    a, b = V((*a[:2], z)), V((*b[:2], z)); d = b - a
    c = T.cyl(name, tuple((a + b) / 2), r, d.length, HOT if hot else CLAY, verts=10)
    c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return c


def road(a, b, w=0.35, name="road"):
    a, b = V((*a[:2], 0.005)), V((*b[:2], 0.005)); d = b - a
    o = T.box(name, tuple((a + b) / 2), (w, d.length, 0.01), T.mat("exp_road", (0.12, 0.13, 0.15), 0.6))
    o.rotation_euler.z = math.atan2(d.y, d.x) - math.pi / 2
    return o


def trees(points, scale=0.06):
    for (x, y) in points:
        TS.tree((x, y), 15 * scale, (x * 37) % 360, var=int(abs(x * 10)) % 6)
    for o in bpy.data.objects:
        if o.instance_type == 'COLLECTION':
            pass


def restyle_instances():
    """Collection-instanced trees keep their own textures: repaint the source objects blue-grey."""
    for c in bpy.data.collections:
        if c.name.startswith("vc_"):
            for o in c.objects:
                if o.type == 'MESH':
                    o.data.materials.clear(); o.data.materials.append(CLAY)


def office_building(loc, scale=0.05, hot=False, rz=0.0, floors=4):
    """A detailed federal-style office block miniature: recessed window bays with mullions and sills on every floor,
    stepped parapet, entrance portico with canopy and columns, steps, rooftop HVAC units and a flag pole."""
    def b():
        m = T.mat("x", (0.3, 0.3, 0.3), 0.7)
        W, D, fh = 24.0, 14.0, 3.6; H = floors * fh
        T.box("ob_core", (0, 0, H / 2), (W, D, H), m, bevel=0.05)
        T.box("ob_parapet", (0, 0, H + 0.4), (W + 0.4, D + 0.4, 0.8), m, bevel=0.05)
        T.box("ob_base", (0, 0, 0.5), (W + 0.6, D + 0.6, 1.0), m, bevel=0.05)
        for f in range(floors):
            z = f * fh + fh * 0.55
            for side, (cx, cy, nx) in {"S": (0, -D / 2, True), "N": (0, D / 2, True), "E": (W / 2, 0, False), "W": (-W / 2, 0, False)}.items():
                n = 10 if nx else 6
                span = W if nx else D
                for k in range(n):
                    o = -span / 2 + (k + 0.5) * span / n
                    if nx:
                        T.box("ob_win", (o, cy * 1.004, z), (span / n * 0.6, 0.3, fh * 0.5), m)
                        T.box("ob_sill", (o, cy * 1.02, z - fh * 0.27), (span / n * 0.7, 0.4, 0.12), m)
                    else:
                        T.box("ob_win", (cx * 1.004, o, z), (0.3, span / n * 0.6, fh * 0.5), m)
        T.box("ob_canopy", (0, -D / 2 - 2.2, 4.2), (8, 4.4, 0.4), m, bevel=0.05)
        for x in (-3.4, -1.1, 1.1, 3.4):
            T.cyl("ob_col", (x, -D / 2 - 4.0, 2.1), 0.3, 4.2, m, verts=16)
        for k in range(4):
            T.box("ob_step", (0, -D / 2 - 4.6 - k * 0.4, 0.15 + (3 - k) * 0.15), (9, 0.4, 0.3), m)
        for (x, y) in ((-6, 2), (5, -2), (8, 3)):
            T.box("ob_hvac", (x, y, H + 1.3), (2.4, 1.6, 1.2), m, bevel=0.05)
        T.cyl("ob_flagpole", (W / 2 - 1, -D / 2 - 6, 4.5), 0.08, 9.0, m, verts=8)
        T.box("ob_flag", (W / 2 - 1 + 0.8, -D / 2 - 6, 8.3), (1.6, 0.05, 1.0), m)
    return mini(b, loc, scale, rz, hot, "mini_office")


def desk_phone(loc, scale=4.0, hot=False, rz=0.0):
    """A 1990s desk telephone: wedge base, 12-key pad, handset in the cradle, coiled cord."""
    def b():
        m = T.mat("x", (0.3, 0.3, 0.3), 0.7)
        base = T.box("ph_base", (0, 0, 0.035), (0.2, 0.22, 0.07), m, bevel=0.012)
        T.box("ph_slope", (0, -0.03, 0.075), (0.19, 0.14, 0.02), m, rot=(math.radians(14), 0, 0), bevel=0.006)
        for r in range(4):
            for c in range(3):
                T.box("ph_key", (-0.03 + c * 0.03, -0.075 + r * 0.022, 0.088 + r * 0.005), (0.022, 0.016, 0.008), m, bevel=0.002)
        T.box("ph_cradle", (0, 0.07, 0.09), (0.21, 0.07, 0.03), m, bevel=0.01)
        T.cyl("ph_handle", (0, 0.07, 0.125), 0.017, 0.2, m, verts=16, rot=(0, math.pi / 2, 0))
        for s in (-1, 1):
            T.cyl("ph_cup", (s * 0.095, 0.07, 0.115), 0.032, 0.04, m, verts=20)
        for k in range(18):
            a = k * 0.9
            T.sphere("ph_coil", (-0.13 - k * 0.008, 0.02 + 0.012 * math.cos(a), 0.02 + 0.012 * math.sin(a)), 0.006, m)
    return mini(b, loc, scale, rz, hot, "mini_phone")


def sheriff_badge(loc, scale=6.0, hot=False, rz=0.0):
    """Six-point sheriff's star with ball tips, raised rim and a central seal disc (no text, no real insignia)."""
    def b():
        import bmesh
        m = T.mat("x", (0.3, 0.3, 0.3), 0.7)
        R, r = 0.035, 0.019
        me = bpy.data.meshes.new("badge"); bm = bmesh.new()
        pts = [bm.verts.new((R * math.cos(math.pi / 2 + i * math.pi / 6) if i % 2 == 0 else r * math.cos(math.pi / 2 + i * math.pi / 6),
                             R * math.sin(math.pi / 2 + i * math.pi / 6) if i % 2 == 0 else r * math.sin(math.pi / 2 + i * math.pi / 6), 0)) for i in range(12)]
        f = bm.faces.new(pts); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)]:
            v.co.z += 0.004
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("badge_star", me); T.link(o); me.materials.append(m)
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.0012; bv.segments = 3
        for i in range(6):
            a = math.pi / 2 + i * math.pi / 3
            T.sphere("badge_ball", (R * 1.08 * math.cos(a), R * 1.08 * math.sin(a), 0.002), 0.0045, m)
        T.cyl("badge_seal", (0, 0, 0.005), 0.012, 0.003, m, verts=40)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0125, minor_radius=0.0012, location=(0, 0, 0.0065))
        t = bpy.context.active_object; t.name = "badge_ring"; t.data.materials.append(m)
        for i in range(12):
            a = i * math.pi / 6
            T.sphere("badge_dot", (0.0095 * math.cos(a), 0.0095 * math.sin(a), 0.0068), 0.0008, m)
    return mini(b, loc, scale, rz, hot, "mini_badge")
