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
    paint([o for o in objs if o.name in bpy.data.objects], hot)
    objs = [o for o in objs if o.name in bpy.data.objects]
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
