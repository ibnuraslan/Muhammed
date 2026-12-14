"""Props for THE EXECUTIONER'S SON (Film 001), built procedurally at real-world scale (metres).

Every make_*() returns the root object (an empty or mesh whose origin is the prop's grip / base point)
with the parts parented under it. Materials are painted toon materials (lib/look.toon) with extra
painted layers from lib/prop_tools (highlights, grain, weave, colour-attribute wear).

Hero prop: make_axe(). Its blade carries a decal slot: object + material named "makers_mark" with
0..1 UVs (placeholder engraving now; the studio logo image goes into that material later).
"""
import math
import os
import random
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(_ROOT, "lib") not in sys.path:
    sys.path.insert(0, os.path.join(_ROOT, "lib"))

import bmesh
import bpy
from mathutils import Vector, Matrix, Euler, noise

from look import toon, flat
import prop_tools as pt

# ----------------------------------------------------------------------------------------- materials
_M = {}


def _mat(key):
    """Shared painted materials (created once per Blender session/file)."""
    m = _M.get(key)
    if m is not None and m.name in bpy.data.materials:
        return m
    if key == "steel":
        m = toon("Prop_Steel", (0.21, 0.23, 0.26), (0.03, 0.04, 0.065), hi=(0.62, 0.67, 0.73),
                 rim=(0.75, 0.85, 1.0), rim_amt=0.45, paint=0.03, brush=0.05)
        pt.add_attr_tint(m)
        pt.add_scratches(m, scale=45, width=0.03, dark=0.45, light=1.6, stretch=(1, 1, 2.5), stains=0.8,
                         stain_col=(0.42, 0.22, 0.14))
        # wet steel: the glossy lobe is broken into vertical painted rain streaks (bright where water runs)
        pt.add_spec(m, color=(0.92, 0.96, 1.0), rough=0.14, lo=0.18, hi=0.30, amount=0.95, streak=0.92,
                    streak_scale=(55, 2.5), streak_cover=0.35)
    elif key == "steel_wet":
        m = _mat("steel").copy()
        m.name = "Prop_SteelWet"
        pt.add_droplets(m, scale=75.0, keep=0.3, size=0.28)
    elif key == "steel_edge_wet":
        m = _mat("steel_edge").copy()
        m.name = "Prop_SteelEdgeWet"
        pt.add_droplets(m, scale=75.0, keep=0.3, size=0.28)
    elif key == "steel_edge":
        m = toon("Prop_SteelEdge", (0.46, 0.49, 0.54), (0.11, 0.13, 0.17), hi=(0.92, 0.95, 1.0),
                 rim=(0.85, 0.92, 1.0), rim_amt=0.6, paint=0.05, brush=0.05)
        pt.add_scratches(m, scale=70, width=0.04, dark=0.55, light=1.3, stretch=(1, 1, 0.4), seed=3.0)
        pt.add_spec(m, color=(1.0, 1.0, 1.0), rough=0.12, lo=0.12, hi=0.22, amount=1.0)
    elif key == "iron":
        m = toon("Prop_Iron", (0.085, 0.09, 0.105), (0.018, 0.02, 0.032), hi=(0.30, 0.32, 0.36),
                 rim=(0.7, 0.8, 1.0), rim_amt=0.35, paint=0.12)
        pt.add_spec(m, color=(0.7, 0.75, 0.82), rough=0.5, lo=0.3, hi=0.55, amount=0.3)
    elif key == "handle":
        m = toon("Prop_AshHandle", (0.105, 0.07, 0.048), (0.03, 0.017, 0.02), hi=(0.22, 0.15, 0.10),
                 paint=0.10)
        pt.add_grain(m, scale=22, axis="Z", dark=0.4, stretch=14)
        pt.add_spec(m, color=(0.7, 0.62, 0.52), rough=0.35, lo=0.35, hi=0.55, amount=0.18, streak=0.7)
    elif key == "leather":
        m = toon("Prop_Leather", (0.075, 0.038, 0.026), (0.02, 0.009, 0.011), hi=(0.17, 0.09, 0.055), paint=0.14,
                 rim_amt=0.12)
        pt.add_scratches(m, scale=60, width=0.06, dark=0.6, light=2.2, stretch=(1, 1, 1), seed=1.5, stains=0.5,
                         stain_col=(0.5, 0.45, 0.42))
    elif key == "wood":
        m = toon("Prop_Wood", (0.30, 0.19, 0.105), (0.085, 0.045, 0.045), hi=(0.48, 0.33, 0.19), paint=0.12)
        pt.add_attr_tint(m)
        pt.add_grain(m, scale=10, axis="X", dark=0.55, stretch=10)
    elif key == "wood_dark":
        m = toon("Prop_WoodDark", (0.17, 0.10, 0.06), (0.05, 0.025, 0.03), hi=(0.30, 0.19, 0.11), paint=0.12)
        pt.add_attr_tint(m)
        pt.add_grain(m, scale=10, axis="Z", dark=0.55, stretch=10)
    elif key == "block":
        m = toon("Prop_BlockWood", (0.26, 0.16, 0.09), (0.07, 0.035, 0.04), hi=(0.42, 0.29, 0.17), paint=0.14)
        pt.add_attr_tint(m)
        pt.add_grain(m, scale=9, axis="X", dark=0.55, stretch=8)
    elif key == "cloth_black":
        m = toon("Prop_SackBlack", (0.022, 0.021, 0.026), (0.004, 0.004, 0.008), hi=(0.07, 0.066, 0.075),
                 rim=(0.5, 0.55, 0.7), rim_amt=0.45, paint=0.16)
        pt.add_weave(m, scale=420, amount=0.45)
        pt.add_scratches(m, scale=30, width=0.05, dark=0.7, light=1.9, stretch=(1, 1, 1), seed=2.0)
    elif key == "rope":
        m = toon("Prop_Rope", (0.28, 0.23, 0.15), (0.08, 0.06, 0.05), hi=(0.45, 0.39, 0.28), paint=0.14)
        pt.add_grain(m, scale=60, axis="Z", dark=0.75, stretch=3)
    elif key == "cord":
        m = toon("Prop_Cord", (0.10, 0.085, 0.07), (0.025, 0.02, 0.02), hi=(0.22, 0.19, 0.16), paint=0.1)
    elif key == "gold":
        m = toon("Prop_Gold", (0.50, 0.33, 0.11), (0.14, 0.065, 0.03), hi=(0.95, 0.78, 0.42),
                 rim=(1.0, 0.8, 0.5), paint=0.1)
        pt.add_spec(m, color=(1.0, 0.92, 0.7), rough=0.2, lo=0.18, hi=0.32, amount=1.0)
    elif key == "bronze":
        m = toon("Prop_Bronze", (0.30, 0.19, 0.085), (0.07, 0.04, 0.035), hi=(0.62, 0.45, 0.24), paint=0.14)
        pt.add_attr_tint(m)
        pt.add_spec(m, color=(1.0, 0.88, 0.65), rough=0.22, lo=0.2, hi=0.36, amount=0.85)
    elif key == "red":
        m = toon("Prop_RoyalRed", (0.14, 0.03, 0.04), (0.04, 0.008, 0.022), hi=(0.26, 0.07, 0.07), paint=0.14)
        pt.add_weave(m, scale=500, amount=0.12)
    elif key == "gem":
        m = toon("Prop_Gem", (0.30, 0.02, 0.035), (0.06, 0.0, 0.02), hi=(0.8, 0.2, 0.2), paint=0.05)
        pt.add_spec(m, color=(1, 0.9, 0.9), rough=0.08, lo=0.12, hi=0.2, amount=1.0)
    elif key == "sawdust":
        m = toon("Prop_Sawdust", (0.36, 0.25, 0.12), (0.13, 0.08, 0.05), hi=(0.52, 0.40, 0.22), paint=0.3)
        pt.add_weave(m, scale=160, amount=0.35)
    elif key == "water":
        m = toon("Prop_Water", (0.12, 0.15, 0.19), (0.02, 0.03, 0.05), hi=(0.4, 0.5, 0.6), rim=(0.8, 0.9, 1.0),
                 rim_amt=0.8, paint=0.0)
        pt.add_spec(m, color=(1, 1, 1), rough=0.06, lo=0.08, hi=0.14, amount=1.0)
    elif key == "soot":
        m = toon("Prop_Soot", (0.05, 0.035, 0.03), (0.012, 0.008, 0.01), hi=(0.14, 0.08, 0.05), paint=0.2)
    elif key == "flame_core":
        m = flat("Prop_FlameCore", (1.0, 0.82, 0.42), 6.0)
    elif key == "flame_outer":
        m = flat("Prop_FlameOuter", (1.0, 0.36, 0.06), 4.0)
    elif key == "makers_mark":
        m = toon("makers_mark", (0.07, 0.075, 0.09), (0.015, 0.018, 0.03), hi=(0.20, 0.22, 0.26), paint=0.06,
                 rim_amt=0.2)
        pt.add_uv_mark(m, ink=(0.55, 0.58, 0.62), amount=1.0)
        pt.add_spec(m, color=(0.85, 0.9, 1.0), rough=0.2, lo=0.3, hi=0.45, amount=0.25)
    else:
        raise KeyError(key)
    _M[key] = m
    return m


def _root(name, loc=(0, 0, 0)):
    return pt.empty(name, loc, size=0.15)


def _finish(root):
    """Give every mesh without hand-painted wear a neutral 'paint' attribute (with slight value noise),
    so attribute-tinted materials never read a missing attribute as black."""
    for o in root.children_recursive:
        if o.type == "MESH" and "paint" not in o.data.color_attributes:
            pt.set_color_attr(o, lambda co, n: (0.92 + 0.1 * noise.noise(co * 7.0),) * 3)
    return root


def _finished(fn):
    import functools

    @functools.wraps(fn)
    def wrap(*a, **k):
        return _finish(fn(*a, **k))
    return wrap


# ------------------------------------------------------------------------------------------------ AXE
HANDLE_LEN = 0.905
HEAD_Z = 0.855          # eye centre height above the butt


def _handle_r(z):
    """Handle half-widths (along X = blade direction, along Y) at height z."""
    t = z / HANDLE_LEN
    rx = 0.0175 + 0.004 * t ** 2.2 + 0.007 * math.exp(-((z - 0.012) / 0.022) ** 2)   # butt knob + swell to head
    ry = rx * 0.76
    return rx, ry


def _handle_x(z):
    return -0.007 * math.sin(math.pi * z / HANDLE_LEN) + 0.003 * math.sin(2 * math.pi * z / HANDLE_LEN)


def _axe_handle(parent):
    bm = bmesh.new()
    seg = 20
    zs = [0.0, 0.002, 0.006] + [0.012 + i * (HANDLE_LEN + 0.008 - 0.012) / 90 for i in range(91)]
    rings = []
    for z in zs:
        rx, ry = _handle_r(z)
        if z < 0.004:
            k = 0.75 + 0.25 * z / 0.004
            rx, ry = rx * k, ry * k
        cx = _handle_x(z)
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            # slightly flattened oval with a sharper front (the "nose" towards the blade)
            sx = math.cos(a) * rx * (1.0 + 0.08 * math.cos(a))
            w = 1 + 0.025 * noise.noise(Vector((math.cos(a), math.sin(a), z * 9)))
            ring.append(bm.verts.new((cx + sx * w, math.sin(a) * ry * w, z)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % seg], rings[j + 1][(i + 1) % seg], rings[j + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    o = pt.mesh_obj("Axe_handle", bm, _mat("handle"), parent)
    # wedge driven into the top of the handle (iron sliver across the eye)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= 0.040
        v.co.y *= 0.005
        v.co.z *= 0.006
        v.co.z += HANDLE_LEN + 0.008
    w = pt.mesh_obj("Axe_wedge", bm, _mat("iron"), parent)
    w.location.x = _handle_x(HANDLE_LEN)
    pt.bevel(w, 0.0012, 1)
    return o


def _axe_wrap(name, parent, z0, z1, width=0.024, pitch=0.019, thick=0.0028):
    """Leather thong wound in an overlapping helix around the handle."""
    turns = (z1 - z0) / pitch
    n = int(turns * 28) + 2
    pts, sides = [], []
    for i in range(n):
        t = i / (n - 1)
        z = z0 + (z1 - z0) * t
        a = 2 * math.pi * turns * t
        rx, ry = _handle_r(z)
        r = Vector((math.cos(a) * (rx + thick * 0.7), math.sin(a) * (ry + thick * 0.7), 0))
        pts.append(Vector((_handle_x(z), 0, z)) + r)
    T, N, B = pt.frames(pts)

    def side(i, p):
        z = p.z
        radial = Vector((p.x - _handle_x(z), p.y, 0)).normalized()
        return T[i].cross(radial).normalized()

    o = pt.strip(name, pts, lambda t: width * (0.75 if t < 0.02 or t > 0.98 else 1.0), thick,
                 _mat("leather"), parent, side_fn=side)
    pt.bevel(o, 0.0008, 1, 50)
    # binding rings that lock the ends
    for k, z in enumerate((z0 - 0.004, z1 + 0.004)):
        rx, ry = _handle_r(z)
        ring = [Vector((_handle_x(z) + math.cos(a) * (rx + 0.0032), math.sin(a) * (ry + 0.0032), z))
                for a in [2 * math.pi * i / 24 for i in range(24)]]
        b = pt.tube(f"{name}_tie{k}", ring, 0.0026, _mat("cord"), parent, seg=8, closed=True)
    return o


def _blade_curves():
    C = Vector
    top = pt.polyline_fn(pt.catmull([C((0.024, 0, 0.034)), C((0.07, 0, 0.029)), C((0.13, 0, 0.034)),
                                     C((0.185, 0, 0.052)), C((0.212, 0, 0.068))], 10))
    bot = pt.polyline_fn(pt.catmull([C((0.024, 0, -0.040)), C((0.052, 0, -0.046)), C((0.085, 0, -0.072)),
                                     C((0.118, 0, -0.122)), C((0.150, 0, -0.178)), C((0.172, 0, -0.208)),
                                     C((0.186, 0, -0.218))], 10))
    left = pt.polyline_fn([C((0.024, 0, 0.034)), C((0.024, 0, -0.040))])
    edge_pts = pt.catmull([C((0.212, 0, 0.068)), C((0.229, 0, 0.030)), C((0.236, 0, -0.030)),
                           C((0.232, 0, -0.095)), C((0.219, 0, -0.160)), C((0.186, 0, -0.218))], 14)
    return top, bot, left, edge_pts


NICKS = ((0.22, 0.0040, 0.008), (0.47, 0.0060, 0.011), (0.53, 0.0022, 0.005), (0.78, 0.0048, 0.009))


def _axe_blade(parent, wet=True):
    top, bot, left, edge_pts = _blade_curves()
    edge_f = pt.polyline_fn(edge_pts)

    def right(v):
        p = edge_f(v)
        # nicks: V-shaped bites into the cutting edge
        d = 0.0
        for c, depth, w in NICKS:
            k = 1 - abs(v - c) / (w / 0.32)
            if k > 0:
                d = max(d, depth * k ** 0.8)
        e0, e1 = edge_f(max(0, v - 0.01)), edge_f(min(1, v + 0.01))
        tng = (e1 - e0).normalized()
        nrm = Vector((tng.z, 0, -tng.x))    # outward (towards +x for a downward edge)
        if nrm.x < 0:
            nrm = -nrm
        return p - nrm * d

    NV = 72
    s_list = [i / 30 * 0.80 for i in range(31)] + [0.80 + 0.2 * i / 8 for i in range(1, 9)]
    BEVEL_LEN = 0.019        # width of the honed cutting bevel (m)
    grid = []                # grid[j][i] -> (pos, half_thickness)
    for j in range(NV + 1):
        v = j / NV
        # length of the u-line at this v (for an even bevel band)
        a, b = pt.coons(top, bot, left, right, 0.0, v), pt.coons(top, bot, left, right, 1.0, v)
        Lv = max((b - a).length, 0.03)
        ub = max(0.45, 1 - BEVEL_LEN / Lv)
        row = []
        for s in s_list:
            u = s / 0.8 * ub if s <= 0.8 else ub + (s - 0.8) / 0.2 * (1 - ub)
            p = pt.coons(top, bot, left, right, u, v)
            # thickness: thick at the eye, hollow-ground cheeks, a crisp honed bevel to the edge
            if s <= 0.8:
                q = s / 0.8
                h = 0.0034 + 0.0150 * (1 - q) ** 2.4
            else:
                q = (s - 0.8) / 0.2
                h = 0.0034 * (1 - q) + 0.00035 * q
            # spine edges (top / beard underside) are rounded down a little
            edge_v = min(v, 1 - v) * NV
            if edge_v < 1.5:
                h *= 0.80 + 0.13 * edge_v
            # hammered unevenness on the cheeks
            h *= 1 + 0.025 * noise.noise(Vector((p.x * 25, p.z * 25, 3.1))) * (1 - max(0, s - 0.75) * 4)
            row.append((p, h))
        grid.append(row)

    bm = bmesh.new()
    NS = len(s_list)
    F = [[bm.verts.new((p.x, -h, p.z)) for (p, h) in row] for row in grid]     # front (-Y)
    Bk = [[bm.verts.new((p.x, h, p.z)) for (p, h) in row] for row in grid]     # back (+Y)
    for j in range(NV):
        for i in range(NS - 1):
            bm.faces.new((F[j][i], F[j + 1][i], F[j + 1][i + 1], F[j][i + 1]))
            bm.faces.new((Bk[j][i], Bk[j][i + 1], Bk[j + 1][i + 1], Bk[j + 1][i]))
    # spines (top + beard underside) and the eye side
    for i in range(NS - 1):
        bm.faces.new((F[0][i], F[0][i + 1], Bk[0][i + 1], Bk[0][i]))
        bm.faces.new((F[NV][i], Bk[NV][i], Bk[NV][i + 1], F[NV][i + 1]))
    for j in range(NV):
        bm.faces.new((F[j][0], Bk[j][0], Bk[j + 1][0], F[j + 1][0]))
        bm.faces.new((F[j][NS - 1], F[j + 1][NS - 1], Bk[j + 1][NS - 1], Bk[j][NS - 1]))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # crisp edges: the bevel line and the outline
    bevel_i = s_list.index(0.8)
    sharp = set()
    for j in range(NV):
        for R in (F, Bk):
            sharp.add(bm.edges.get((R[j][bevel_i], R[j + 1][bevel_i])))
    for e in bm.edges:
        if e in sharp or len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(50):
            e.smooth = False
    col = {}
    for R in (F, Bk):
        for row in R:
            for i, vv in enumerate(row):
                col[vv] = i
    for f in bm.faces:
        if min(col[vv] for vv in f.verts) >= bevel_i:
            f.material_index = 1
    mats = [_mat("steel_wet"), _mat("steel_edge_wet")] if wet else [_mat("steel"), _mat("steel_edge")]
    o = pt.mesh_obj("Axe_blade", bm, mats, parent)
    o["bevel_index"] = bevel_i

    # painted wear: dark forge-scale on the cheeks near the eye, bright honed band, dark nick bites
    def paint(co, nrm):
        x, z = co.x, co.z
        dist_edge = min((Vector((x, 0, z)) - e).length for e in edge_pts[::2])
        n1 = noise.noise(Vector((x * 30, z * 30, 0.7)))
        n2 = noise.noise(Vector((x * 120, z * 90, 4.2)))
        if dist_edge < 0.0205:
            k = 1.45 + 0.15 * n2                               # honed, bright bevel
        else:
            k = 0.62 + 0.30 * min(1, max(0, (x - 0.03) / 0.15)) + 0.14 * n1 + 0.02 * n2
            if abs(nrm.y) < 0.6:                               # spine faces darker
                k *= 0.7
        # a cold, darker wet sheen running down the cheek
        return (k * 0.97, k, k * 1.04)
    pt.set_color_attr(o, paint)
    pt.bevel(o, 0.0007, 1, 30)
    return o


def _axe_eye(parent):
    """The socket around the handle, with lugs that reach down the handle, and a short poll."""
    bm = bmesh.new()
    seg = 28
    zs = [-0.075, -0.068, -0.055, -0.040, -0.020, 0.0, 0.020, 0.034, 0.042, 0.046]
    rings = []
    for z in zs:
        # lugs: the eye flares fore/aft at the top and bottom
        lug = 0.0
        if z < -0.04:
            lug = (-(z + 0.04) / 0.035)
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ca, sa = math.cos(a), math.sin(a)
            waist = 1 - 0.10 * math.exp(-((z + 0.005) / 0.03) ** 2)        # pinched between top and lugs
            rx = (0.030 + 0.003 * (1 if z > 0.03 else 0)) * (1 if ca > 0 else waist)
            ry = 0.0195 * waist
            if z < -0.045:
                # narrow lugs only at front/back
                rx = 0.030 - 0.008 * lug * (0.4 + 0.6 * abs(sa))
                ry = 0.0185 - 0.002 * lug
            poll = 0.010 * max(0, -ca) ** 6 if -0.045 < z < 0.04 else 0.0   # flat-backed poll
            x = ca * (rx + poll)
            if ca < -0.85 and -0.045 < z < 0.04:
                x = min(x, -0.037)
            ring.append(bm.verts.new((x, sa * ry, z)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(seg):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % seg], rings[j + 1][(i + 1) % seg], rings[j + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    o = pt.mesh_obj("Axe_eye", bm, _mat("steel"), parent)
    pt.set_color_attr(o, lambda co, n: (0.55 + 0.1 * noise.noise(co * 80),) * 3)
    pt.bevel(o, 0.0015, 2, 40)
    return o


def _axe_mark(blade, parent, centre=(0.078, -0.004), size=(0.032, 0.027)):
    """Flat decal slot conforming to the blade's front face: a rounded (superellipse) plate with planar
    UVs 0..1 across its bounding box, so a square logo image maps straight on."""
    bm = bmesh.new()
    cx, cz = centre
    NR, NA = 8, 48
    uvl = bm.loops.layers.uv.new("UVMap")

    def vert(x, z):
        hit, loc, nor, idx = blade.ray_cast(Vector((x, -0.05, z)), Vector((0, 1, 0)))
        y = (loc.y if hit else -0.009) - 0.00025
        return bm.verts.new((x, y, z))

    c = vert(cx, cz)
    rings = []
    for r in range(1, NR + 1):
        t = r / NR
        ring = []
        for i in range(NA):
            a = 2 * math.pi * i / NA
            ca, sa = math.cos(a), math.sin(a)
            k = (abs(ca) ** 4 + abs(sa) ** 4) ** -0.25          # superellipse (squircle) boundary
            ring.append(vert(cx + ca * k * t * size[0] / 2, cz + sa * k * t * size[1] / 2))
        rings.append(ring)
    faces = []
    for i in range(NA):
        faces.append(bm.faces.new((c, rings[0][i], rings[0][(i + 1) % NA])))
    for r in range(NR - 1):
        for i in range(NA):
            faces.append(bm.faces.new((rings[r][i], rings[r + 1][i], rings[r + 1][(i + 1) % NA], rings[r][(i + 1) % NA])))
    for f in faces:
        for lp in f.loops:
            lp[uvl].uv = (0.5 + (lp.vert.co.x - cx) / size[0], 0.5 + (lp.vert.co.z - cz) / size[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = pt.mesh_obj("makers_mark", bm, _mat("makers_mark"), parent)
    if o.data.polygons[0].normal.y > 0:
        for p in o.data.polygons:
            p.flip()
    o["decal_slot"] = "studio logo goes into material 'makers_mark' (UVMap 0..1)"
    return o


def _axe_droplets(parent, blade, seed=3):
    rnd = random.Random(seed)
    bm = bmesh.new()
    drops = [(0.15, -0.02, 0.0030, 1.0), (0.12, -0.085, 0.0024, 1.0), (0.172, -0.115, 0.0026, 1.0),
             (0.165, 0.035, 0.0022, 1.0), (0.105, -0.045, 0.0018, 1.0)]
    # a couple of running rivulets: elongated drops with trails
    trails = []
    for x, z, r, _ in drops:
        hit, loc, nor, idx = blade.ray_cast(Vector((x, -0.05, z)), Vector((0, 1, 0)))
        if not hit:
            continue
        m = Matrix.Translation(loc) @ nor.to_track_quat("Z", "X").to_matrix().to_4x4()
        g = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
        for v in g["verts"]:
            c = v.co.copy()
            c.z = max(c.z, -r * 0.05) * 0.32
            c.x *= 0.9 + rnd.random() * 0.2
            v.co = m @ c
            v.co.z -= max(0, -(v.co - loc).z) * 0.4   # sag downward
    for x, z0, length, w in trails:
        pts = []
        for k in range(14):
            t = k / 13
            z = z0 - length * t
            xx = x + 0.004 * math.sin(t * 7 + x * 50)
            hit, loc, nor, idx = blade.ray_cast(Vector((xx, -0.05, z)), Vector((0, 1, 0)))
            if hit:
                pts.append((loc + nor * 0.0004, nor, 1 - 0.6 * t + (0.8 if k == 13 else 0)))
        for k in range(len(pts) - 1):
            pass
        if len(pts) > 2:
            rows = []
            for k, (p, nor, wk) in enumerate(pts):
                side = Vector((1, 0, 0))
                ww = w * wk * 0.5
                rows.append((bm.verts.new(p + side * ww), bm.verts.new(p + nor * 0.0007), bm.verts.new(p - side * ww)))
            for k in range(len(rows) - 1):
                a, b = rows[k], rows[k + 1]
                bm.faces.new((a[0], b[0], b[1], a[1]))
                bm.faces.new((a[1], b[1], b[2], a[2]))
    o = pt.mesh_obj("Axe_droplets", bm, _mat("water"), parent)
    return o


def _axe_collar(parent):
    z0 = HEAD_Z - 0.165
    prof = [(0.0, -0.016), (0.0215, -0.016), (0.0245, -0.013), (0.0245, -0.007), (0.0228, -0.004),
            (0.0228, 0.004), (0.0245, 0.007), (0.0245, 0.013), (0.0215, 0.016), (0.0, 0.016)]
    c = pt.lathe("Axe_collar", prof, _mat("iron"), parent, seg=32)
    c.scale = (1.0, 0.80, 1.0)
    c.location = (_handle_x(z0), 0, z0)
    pt.bevel(c, 0.0008, 1, 30)
    # langets: iron straps from the collar up into the eye, riveted
    for sgn in (-1, 1):
        pts = [Vector((_handle_x(z), sgn * (_handle_r(z)[1] + 0.0012), z)) for z in
               [z0 + 0.012 + i * (HEAD_Z - 0.06 - z0 - 0.012) / 8 for i in range(9)]]
        s = pt.strip(f"Axe_langet{'LR'[sgn > 0]}", pts, 0.014, 0.0024, _mat("iron"), parent,
                     side_fn=lambda i, p: Vector((1, 0, 0)))
        pt.bevel(s, 0.0007, 1, 30)
        for z in (z0 + 0.03, HEAD_Z - 0.095):
            r = pt.lathe("Axe_rivet", [(0.0, 0.0028), (0.0026, 0.0018), (0.0034, 0.0), (0.0, 0.0)],
                         _mat("iron"), parent, seg=12)
            r.location = (_handle_x(z), sgn * (_handle_r(z)[1] + 0.0024), z)
            r.rotation_euler = (math.radians(-90 * sgn), 0, 0)
    return c


@_finished
def make_axe(wet=True):
    """Executioner's axe. Origin at the butt of the handle (+Z up the handle, blade towards +X, the
    maker's-mark face towards -Y). Returns the root empty 'Axe'."""
    root = _root("Axe")
    _axe_handle(root)
    _axe_wrap("Axe_grip", root, 0.045, 0.305)
    _axe_wrap("Axe_grip_upper", root, 0.585, 0.665, pitch=0.02)
    head = pt.empty("Axe_head", (_handle_x(HEAD_Z), 0, HEAD_Z), root, 0.05)
    blade = _axe_blade(head, wet)
    _axe_eye(head)
    _axe_collar(root)
    bpy.context.view_layer.update()
    _axe_mark(blade, head)
    return root


# ------------------------------------------------------------------------------------------------ CLOTH
def _cloth_lathe(name, prof, mat, parent=None, seg=64, folds=None, crumple=0.0, sxy=(1.0, 1.0), seed=0,
                 top_fn=None, thick=0.004, lean=None, subd=1, crumple_freq=1.0):
    """Revolved cloth shell. prof: list of (r, z) from bottom to top. folds(t, a, z) -> radial scale.
    top_fn(a, z) -> extra z offset (e.g. a sack seam). lean(z) -> (dx, dy) offset per height."""
    bm = bmesh.new()
    rings = []
    nz = len(prof)
    for j, (r, z) in enumerate(prof):
        t = j / (nz - 1)
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            k = folds(t, a, z) if folds else 1.0
            p = Vector((math.cos(a), math.sin(a), 0))
            cf = crumple_freq
            cr = crumple * (noise.noise(Vector((math.cos(a) * 3 * cf + seed, math.sin(a) * 3 * cf, z * 14 * cf)))
                            + 0.5 * noise.noise(Vector((math.cos(a) * 7 * cf, math.sin(a) * 7 * cf + seed, z * 30 * cf))))
            rr = max(r * (k + cr), 0.001) if r > 0 else 0.0
            zz = z + (top_fn(a, z) if top_fn else 0.0) + crumple * 0.25 * noise.noise(Vector((a, z * 9, seed + 5.0)))
            dx, dy = lean(z) if lean else (0, 0)
            ring.append(bm.verts.new((p.x * rr * sxy[0] + dx, p.y * rr * sxy[1] + dy, zz)))
        rings.append(ring)
    for j in range(nz - 1):
        for i in range(seg):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % seg], rings[j + 1][(i + 1) % seg], rings[j + 1][i]))
    o = pt.mesh_obj(name, bm, mat, parent)
    s = o.modifiers.new("thick", "SOLIDIFY")
    s.thickness = thick
    s.offset = -1
    if subd:
        pt.subsurf(o, subd)
    return o


def _drawstring(name, parent, centre_z, rx, ry, hang=0.16, seed=1, knot_a=-math.pi / 2, sway=(0.0, 0.0),
                crumple=0.0):
    """Cord through the gathered neck: a ring, a knot at the front and two hanging ends."""
    rnd = random.Random(seed)
    ring = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        wob = 1 + 0.06 * math.sin(a * 13) + crumple * noise.noise(Vector((a, seed, 0)))
        ring.append(Vector((math.cos(a) * rx * wob, math.sin(a) * ry * wob, centre_z + 0.004 * math.sin(a * 7))))
    pt.twisted_rope(name + "_ring", ring + [ring[0]], 0.0035, _mat("cord"), parent, twist_len=0.012, seg=6)
    kp = Vector((math.cos(knot_a) * rx * 1.05, math.sin(knot_a) * ry * 1.05, centre_z))
    knot = pt.ellipsoid_mesh(name + "_knot", kp, (0.011, 0.009, 0.010), _mat("cord"), parent)
    for k, side in enumerate((-1, 1)):
        pts = [kp + Vector((side * 0.004, -0.003, -0.004))]
        for s in range(1, 6):
            t = s / 5
            pts.append(kp + Vector((side * (0.01 + 0.012 * t) + sway[0] * t * t, -0.012 * t + sway[1] * t * t,
                                    -hang * t * (0.8 + 0.2 * k))))
        path = pt.catmull(pts, 6)
        pt.twisted_rope(f"{name}_end{k}", path, 0.0033, _mat("cord"), parent, twist_len=0.012, seg=6)
        tip = path[-1]
        pt.ellipsoid_mesh(f"{name}_tip{k}", tip, (0.0055, 0.0055, 0.008), _mat("cord"), parent)
    return knot


@_finished
def make_hood():
    """Prisoner hood: black sack cloth over an adult head, gathered at the neck by a drawstring.
    Origin at the neck gather (where it sits on the neck); head volume above, skirt below."""
    root = _root("Hood")
    prof = [(0.105, -0.085), (0.095, -0.065), (0.078, -0.040), (0.060, -0.015), (0.053, 0.0), (0.060, 0.016),
            (0.082, 0.040), (0.104, 0.070), (0.118, 0.105), (0.125, 0.145), (0.127, 0.185), (0.124, 0.225),
            (0.116, 0.260), (0.100, 0.290), (0.074, 0.312), (0.042, 0.326), (0.012, 0.332), (0.001, 0.333)]

    def folds(t, a, z):
        g = math.exp(-(z / 0.045) ** 2)                 # strong bunching at the gather
        sk = max(0.0, -z / 0.085)                       # skirt: big loose waves
        hi = max(0.0, (z - 0.05) / 0.28)                # head: a few soft sagging folds
        f = (1 + 0.16 * g * math.sin(a * 15 + 0.7 * math.sin(a * 4)) + 0.14 * sk * math.sin(a * 7 + 1.3)
             + 0.035 * hi * math.sin(a * 5 + 0.5 + z * 8) * (1 - hi))
        if z > 0:
            dr = math.exp(-z / 0.06)                    # drag folds pulled up from the drawstring
            f += 0.09 * dr * (math.sin(a * 9 + 0.6 * math.sin(a * 2)) * 0.7 + 0.3 * math.sin(a * 13 + 1.0))
        # the face underneath: brow/nose push the cloth forward (-Y), the cloth sags into the eye sockets
        da = math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))
        f += 0.07 * math.exp(-(da / 0.35) ** 2) * math.exp(-((z - 0.15) / 0.035) ** 2)
        f -= 0.03 * math.exp(-((abs(da) - 0.45) / 0.18) ** 2) * math.exp(-((z - 0.19) / 0.025) ** 2)
        f += 0.03 * math.exp(-(da / 0.6) ** 2) * math.exp(-((z - 0.23) / 0.03) ** 2)
        # sewn side seams of the sack (a sharp groove = an ink line) running up over the crown
        if z > 0.02:
            ds = min(abs(math.atan2(math.sin(a), math.cos(a))), abs(math.atan2(math.sin(a - math.pi), math.cos(a - math.pi))))
            f -= 0.022 * math.exp(-(ds / 0.05) ** 2) * min(1, (z - 0.02) / 0.05)
        return f

    def seam(a, z):
        # sack seam across the top: the corners poke up a little ("ears")
        k = max(0.0, (z - 0.27) / 0.06)
        return 0.034 * k * (abs(math.cos(a)) ** 6 - 0.35)

    shell = _cloth_lathe("Hood_cloth", prof, _mat("cloth_black"), root, seg=96, folds=folds, crumple=0.05,
                         sxy=(1.0, 1.08), top_fn=seam, seed=2, crumple_freq=1.7)
    _drawstring("Hood_cord", root, 0.0, 0.058, 0.064, hang=0.13)
    return root


@_finished
def make_hood_held():
    """The removed hood crumpled, hanging from a fist. Origin at the grip (the fist closes around z=0..0.06);
    cloth hangs down -Z, the loosened neck and drawstring at the bottom."""
    root = _root("HoodHeld")
    prof = [(0.122, -0.47), (0.121, -0.45), (0.118, -0.42), (0.114, -0.38), (0.110, -0.33), (0.104, -0.27),
            (0.094, -0.21), (0.080, -0.15), (0.062, -0.10), (0.044, -0.055), (0.030, -0.02), (0.024, 0.0),
            (0.024, 0.02), (0.028, 0.045), (0.036, 0.062), (0.040, 0.075), (0.024, 0.088), (0.004, 0.094)]

    def folds(t, a, z):
        d = max(0.0, -z)
        amp = 0.10 + 0.5 * min(1, d / 0.10)             # folds radiate from the pinch
        tw = z * 4.0                                    # folds spiral a little as the cloth hangs
        f = 1 + amp * (0.50 * math.sin(a * 4 + 1.1 + tw) + 0.32 * math.sin(a * 7 + z * 9 + tw)
                       + 0.22 * math.sin(a * 11 - z * 13) + 0.18 * math.sin(a * 2 + 0.3))
        if z > 0.0:
            f = 1 + 0.45 * math.sin(a * 5 + 0.4) + 0.2 * math.sin(a * 3)   # bunched tuft above the fist
        # one corner of the sack drags lower: hem not level
        return max(0.18, f)

    def lean(z):
        return (0.035 * math.sin(-z * 5.0), 0.010 * (-z))

    def hem(a, z):
        if z < -0.30:
            k = (-z - 0.30) / 0.17
            # uneven hem: one corner drags low, a few points where folds end
            return k * (-0.06 * max(0.0, math.cos(a - 0.6)) ** 3 - 0.025 * max(0.0, math.sin(a * 3 + 0.8)) ** 2
                        + 0.02 * math.sin(a * 5))
        return 0.0

    shell = _cloth_lathe("HoodHeld_cloth", prof, _mat("cloth_black"), root, seg=72, folds=folds, crumple=0.10,
                         sxy=(1.0, 0.45), seed=7, lean=lean, top_fn=hem, crumple_freq=2.0)
    _drawstring("HoodHeld_cord", root, -0.40, 0.112, 0.112 * 0.45 + 0.006, hang=0.10, seed=4,
                sway=(0.02, -0.01), crumple=0.15)
    for o in root.children_recursive:
        if o.name.startswith("HoodHeld_cord"):
            o.location.x += 0.035 * math.sin(0.40 * 5.0)
            o.location.y += 0.010 * 0.40
    return root


# ------------------------------------------------------------------------------------------------ ROPE
@_finished
def make_rope_restraints():
    """Two-loop wrist binding (handcuff-knot style): a double loop round each wrist, cinch turns between
    them, a knot and two tails. Origin between the wrists; wrists run along Y, ~0.07 m apart."""
    root = _root("Rope")
    R = 0.0048
    mat = _mat("rope")
    wr = 0.036
    for k, cx in enumerate((-0.043, 0.043)):
        pts = []
        turns = 2.1
        n = 90
        for i in range(n + 1):
            t = i / n
            a = 2 * math.pi * turns * t + (0.0 if k == 0 else math.pi)
            r = wr * (1 + 0.04 * math.sin(a * 3 + k))
            pts.append(Vector((cx + math.cos(a) * r, -0.012 + 0.024 * t, math.sin(a) * r * 0.92)))
        pt.twisted_rope(f"Rope_loop{k}", pts, R, mat, root, twist_len=0.03)
    # cinch: turns around the strands between the wrists (axis Z)
    pts = []
    n = 70
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * 2.5 * t
        pts.append(Vector((math.cos(a) * 0.012, math.sin(a) * 0.026, 0.026 - 0.05 * t)))
    pt.twisted_rope("Rope_cinch", pts, R * 0.95, mat, root, twist_len=0.03)
    # knot on top + two tails
    kc = Vector((0.0, 0.0, wr + 0.012))
    kpts = []
    for i in range(50):
        t = i / 49
        a = 2 * math.pi * 1.6 * t
        kpts.append(kc + Vector((math.cos(a) * 0.012, math.sin(a * 1.5) * 0.01, math.sin(a) * 0.009 + 0.006 * t)))
    pt.twisted_rope("Rope_knot", kpts, R, mat, root, twist_len=0.03)
    for k, (dx, dy) in enumerate(((-1, 0.4), (1, -0.3))):
        tail = pt.catmull([kc + Vector((dx * 0.01, 0, 0.004)), kc + Vector((dx * 0.04, dy * 0.03, 0.01)),
                           kc + Vector((dx * 0.075, dy * 0.06, -0.025)), kc + Vector((dx * 0.10, dy * 0.08, -0.07 - 0.015 * k)),
                           kc + Vector((dx * 0.12, dy * 0.12, -0.085 - 0.01 * k))], 8)
        pt.twisted_rope(f"Rope_tail{k}", tail, R, mat, root, twist_len=0.03)
        # frayed end: a few short splayed fibres
        end = tail[-1]
        d = (tail[-1] - tail[-3]).normalized()
        for f in range(5):
            a = 2 * math.pi * f / 5
            off = Vector((math.cos(a), math.sin(a), 0)) * 0.006
            pt.tube(f"Rope_fray{k}{f}", [end, end + d * 0.012 + off, end + d * 0.022 + off * 1.8], 0.0012, mat,
                    root, seg=5, radius_fn=lambda t: 1 - 0.8 * t)
    return root


# ------------------------------------------------------------------------------------------------ BLOCK
def _heightfield_box(name, sx, sy, h, nx, ny, top_fn, mat, parent=None, wobble=0.01, seed=0, wall_rows=6):
    """Box with a dense heightfield top (scars, hollows) and wobbly hand-hewn walls. Origin at the base."""
    bm = bmesh.new()
    G = [[None] * (nx + 1) for _ in range(ny + 1)]
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -sx / 2 + sx * i / nx
            y = -sy / 2 + sy * j / ny
            G[j][i] = bm.verts.new((x, y, h + top_fn(x, y)))
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
    loop = [G[0][i] for i in range(nx + 1)] + [G[j][nx] for j in range(1, ny + 1)] + \
           [G[ny][i] for i in range(nx - 1, -1, -1)] + [G[j][0] for j in range(ny - 1, 0, -1)]
    prev = loop
    for r in range(1, wall_rows + 1):
        t = r / wall_rows
        row = []
        for v in loop:
            x, y = v.co.x, v.co.y
            z = h * (1 - t) + 0.0 * t
            ztop = v.co.z
            z = ztop * (1 - t)
            w = 1 + wobble * noise.noise(Vector((x * 4 + seed, y * 4, z * 3))) + 0.02 * t * (1 - t)
            row.append(bm.verts.new((x * w, y * w, z)))
        n = len(loop)
        for i in range(n):
            bm.faces.new((prev[i], row[i], row[(i + 1) % n], prev[(i + 1) % n]))
        prev = row
    bm.faces.new(list(reversed(prev)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return pt.mesh_obj(name, bm, mat, parent)


@_finished
def make_block():
    """Execution block: hewn oak block with a worn neck hollow across the top, chin notch and axe scars.
    Origin at the base centre; the neck lies along Y across the hollow."""
    root = _root("Block")
    sx, sy, h = 0.64, 0.38, 0.40
    rnd = random.Random(11)
    scars = []
    for i in range(46):
        cx = rnd.gauss(0.0, 0.09) if i < 34 else rnd.uniform(-0.28, 0.28)
        cy = rnd.uniform(-0.16, 0.16)
        ang = math.radians(rnd.gauss(90, 16))
        L = rnd.uniform(0.05, 0.24)
        scars.append((cx, cy, math.cos(ang), math.sin(ang), L, rnd.uniform(0.005, 0.016)))

    def scar_depth(x, y):
        d = 0.0
        for cx, cy, dx, dy, L, dep in scars:
            px, py = x - cx, y - cy
            along = px * dx + py * dy
            if abs(along) > L / 2:
                continue
            perp = abs(-px * dy + py * dx)
            wdt = 0.0035 + dep * 0.35
            if perp < wdt:
                taper = 1 - (abs(along) / (L / 2)) ** 2
                d = max(d, dep * taper * (1 - perp / wdt))
        return d

    def top(x, y):
        hollow = -0.035 * math.exp(-(x / 0.10) ** 2) * (0.75 + 0.25 * math.cos(y * 4))
        chin = -0.03 * math.exp(-(x / 0.06) ** 2) * max(0, (-y - 0.1) / 0.09) ** 2   # notch on the front edge
        rough = 0.002 * noise.noise(Vector((x * 30, y * 30, 0)))
        # chipped edge where swings bit into the corner
        chip = -0.02 * max(0.0, abs(x) - 0.24) / 0.08 * max(0.0, noise.noise(Vector((y * 18, 0, 3))))
        return hollow + chin + rough + chip - scar_depth(x, y)

    o = _heightfield_box("Block_wood", sx, sy, h, 192, 112, top, _mat("block"), root, wobble=0.035, seed=3)
    pt.bevel(o, 0.012, 2, 32)

    def paint(co, nrm):
        x, y, z = co
        k = 1.0 + 0.12 * noise.noise(Vector((x * 8, y * 8, z * 8)))
        if nrm.z > 0.5 or z > h - 0.06:
            sd = scar_depth(x, y)
            if sd > 0.0005:
                k *= 0.30 if sd > 0.004 else 0.5
            elif sd == 0.0 and scar_depth(x + 0.004, y) > 0.0015:
                k *= 1.35                                    # fresh pale splinters beside the cut
            # dark old stain soaked into the hollow
            st = math.exp(-(x / 0.12) ** 2) * (0.5 + 0.5 * noise.noise(Vector((x * 10, y * 10, 1))))
            k *= 1 - 0.45 * max(0, st)
            return (k * 0.95, k * 0.82, k * 0.8)
        if abs(nrm.x) > 0.7:
            # end grain: growth rings
            rr = math.hypot(y + 0.05, z - 0.18)
            ring = 0.82 + 0.18 * math.sin(rr * 260 + 2 * noise.noise(Vector((y * 9, z * 9, 2))))
            return (k * ring * 1.05, k * ring * 0.98, k * ring * 0.9)
        # walls darker toward the base (damp)
        dk = 0.65 + 0.35 * min(1, z / 0.25)
        return (k * dk, k * dk, k * dk * 1.02)
    pt.set_color_attr(o, paint)
    return root


# ------------------------------------------------------------------------------------------------ PLATFORM
PLATFORM_H = 0.40


def _board(name, size, loc, mat, parent, rot=(0, 0, 0), wobble=0.004, seed=0, bev=0.006, paint=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    for v in bm.verts:
        c = v.co
        n = noise.noise(Vector((c.x * 3 + seed, c.y * 3, c.z * 3)))
        v.co = Vector((c.x * size[0], c.y * size[1], c.z * size[2])) + Vector((0, 0, 1)) * n * wobble
        v.co.x += wobble * 0.5 * noise.noise(Vector((c.x * 2, seed + 1.7, c.z)))
    o = pt.mesh_obj(name, bm, mat, parent, smooth=False)
    o.location = loc
    o.rotation_euler = rot
    pt.bevel(o, bev, 2, 40)
    if paint:
        pt.set_color_attr(o, paint)
    return o


def _blob(name, centre, radius, height, mat, parent, seed=0, n=40):
    """Low irregular heap (sawdust patch)."""
    bm = bmesh.new()
    rings = []
    R = 8
    cv = bm.verts.new((0, 0, height))
    for r in range(1, R + 1):
        t = r / R
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = radius * t * (1 + 0.35 * noise.noise(Vector((math.cos(a) * 1.5 + seed, math.sin(a) * 1.5, 0)))
                               + 0.12 * noise.noise(Vector((math.cos(a) * 6, math.sin(a) * 6, seed))))
            z = height * (1 - t ** 1.6) * (1 + 0.3 * noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, t * 3 + seed))))
            ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, max(0.0005, z))))
        rings.append(ring)
    for i in range(n):
        bm.faces.new((cv, rings[0][i], rings[0][(i + 1) % n]))
    for r in range(R - 1):
        for i in range(n):
            bm.faces.new((rings[r][i], rings[r + 1][i], rings[r + 1][(i + 1) % n], rings[r][(i + 1) % n]))
    o = pt.mesh_obj(name, bm, mat, parent)
    o.location = centre
    return o


@_finished
def make_platform(size=2.6, height=PLATFORM_H):
    """Low execution platform of rough planks on a beam frame, two steps at the front (-Y), sawdust
    patches around where the block stands (centre). Origin at the ground centre; top at PLATFORM_H."""
    root = _root("Platform")
    rnd = random.Random(5)
    mat = _mat("wood")
    pw, gap, th = 0.19, 0.01, 0.045
    n = int(size / (pw + gap))
    y0 = -(n * (pw + gap)) / 2 + (pw + gap) / 2

    def grime(co, nrm):
        k = 0.85 + 0.25 * noise.noise(co * 3.0)
        return (k, k * 0.97, k * 0.95)
    for i in range(n):
        y = y0 + i * (pw + gap)
        L = size + rnd.uniform(-0.03, 0.05)
        _board(f"Platform_plank{i:02d}", (L, pw * rnd.uniform(0.92, 1.0), th),
               (rnd.uniform(-0.02, 0.02), y, height - th / 2 + rnd.uniform(-0.004, 0.004)), mat, root,
               rot=(math.radians(rnd.uniform(-0.6, 0.6)), 0, math.radians(rnd.uniform(-0.4, 0.4))),
               seed=i * 3.3, paint=grime)
    # frame: fascia beams round the edge + posts
    fh = height - th
    for k, (sx_, sy_, x, y) in enumerate(((size + 0.06, 0.09, 0, -size / 2), (size + 0.06, 0.09, 0, size / 2),
                                          (0.09, size, -size / 2, 0), (0.09, size, size / 2, 0))):
        _board(f"Platform_beam{k}", (sx_, sy_, fh), (x, y, fh / 2), _mat("wood_dark"), root, seed=k + 20,
               bev=0.01, paint=grime)
    # steps at the front
    for s in range(2):
        hh = height * (s + 1) / 3
        _board(f"Platform_step{s}", (0.9, 0.28, 0.05), (0, -size / 2 - 0.28 * (2 - s) + 0.02, hh - 0.025), mat, root,
               seed=40 + s, paint=grime)
        _board(f"Platform_stepside{s}", (0.06, 0.28, hh), (0.42 * (1 if s else -1) * 0 - 0.42, -size / 2 - 0.28 * (2 - s) + 0.02,
                                                            hh / 2), mat, root, seed=50 + s)
        _board(f"Platform_stepside{s}b", (0.06, 0.28, hh), (0.42, -size / 2 - 0.28 * (2 - s) + 0.02, hh / 2),
               mat, root, seed=60 + s)
    # nails: little dark heads at plank ends
    # sawdust: a patch around the block, a couple of spills
    sd = _mat("sawdust")
    _blob("Platform_sawdust0", (0.15, 0.0, height), 0.62, 0.018, sd, root, seed=1)
    _blob("Platform_sawdust1", (-0.75, 0.55, height), 0.22, 0.010, sd, root, seed=2)
    _blob("Platform_sawdust2", (0.8, -0.65, height), 0.16, 0.008, sd, root, seed=3)
    _blob("Platform_sawdust3", (0.55, 0.62, height), 0.12, 0.007, sd, root, seed=4)
    return root


# ------------------------------------------------------------------------------------------------ BANNER
_EMBLEMS = {}


def _emblem_polys(kind):
    """2D emblem outlines in a unit box (-0.5..0.5), list of polygons."""
    if kind == "cross":
        a, b = 0.09, 0.5
        return [[(-a, -b), (a, -b), (a, 0.12), (0.30, 0.12), (0.30, 0.28), (a, 0.28), (a, 0.48), (-a, 0.48),
                 (-a, 0.28), (-0.30, 0.28), (-0.30, 0.12), (-a, 0.12)]]
    if kind == "crown":
        pts = [(-0.42, -0.25), (0.42, -0.25), (0.42, 0.05), (0.46, 0.32), (0.26, 0.10), (0.15, 0.40), (0.0, 0.12),
               (-0.15, 0.40), (-0.26, 0.10), (-0.46, 0.32), (-0.42, 0.05)]
        return [pts, [(-0.42, -0.36), (0.42, -0.36), (0.42, -0.30), (-0.42, -0.30)]]
    if kind == "sun":
        pts = []
        for i in range(32):
            a = 2 * math.pi * i / 32
            r = 0.48 if i % 2 == 0 else 0.30
            pts.append((math.cos(a) * r, math.sin(a) * r))
        return [pts]
    if kind == "tower":
        return [[(-0.25, -0.5), (0.25, -0.5), (0.25, 0.25), (0.33, 0.25), (0.33, 0.48), (0.19, 0.48), (0.19, 0.36),
                 (0.07, 0.36), (0.07, 0.48), (-0.07, 0.48), (-0.07, 0.36), (-0.19, 0.36), (-0.19, 0.48), (-0.33, 0.48),
                 (-0.33, 0.25), (-0.25, 0.25)]]
    raise KeyError(kind)


@_finished
def make_banner(color=(0.14, 0.03, 0.04), emblem="cross", width=0.9, length=2.4):
    """Hanging cloth banner on an iron rod with gold trim, swallow-tailed hem and a gold emblem.
    color: linear RGB of the cloth. emblem: 'cross' | 'crown' | 'sun' | 'tower'.
    Origin at the rod centre (hang it from a wall bracket); cloth hangs down -Z, front faces -Y."""
    root = _root("Banner")
    cm = toon(f"Prop_Banner_{emblem}", color, tuple(c * 0.28 for c in color), hi=tuple(min(1, c * 1.7 + 0.03) for c in color),
              paint=0.14)
    pt.add_weave(cm, scale=500, amount=0.12)
    gold = _mat("gold")
    NX, NZ = 26, 54
    tail = 0.28

    def fy(x, z):
        d = -z / length
        return (0.022 * math.sin(x / width * math.pi * 5 + 0.4) * (0.4 + d) + 0.01 * math.sin(x * 9 + z * 2.0)
                + 0.006 * noise.noise(Vector((x * 4, z * 2, 0))))

    def hem(x):
        return -length + tail * (1 - abs(2 * x / width)) ** 1.0

    bm = bmesh.new()
    G = []
    for j in range(NZ + 1):
        row = []
        for i in range(NX + 1):
            x = -width / 2 + width * i / NX
            t = j / NZ
            z = -0.02 + (hem(x) + 0.02) * t
            x2 = x * (1 - 0.03 * t)
            row.append(bm.verts.new((x2, fy(x, z), z)))
        G.append(row)
    trim = 0.055
    for j in range(NZ):
        for i in range(NX):
            f = bm.faces.new((G[j][i], G[j + 1][i], G[j + 1][i + 1], G[j][i + 1]))
            c = f.calc_center_median()
            edge = min(c.x + width / 2, width / 2 - c.x, c.z - hem(c.x) if True else 1)
            if edge < trim or (-0.16 < c.z < -0.10):
                f.material_index = 1
    o = pt.mesh_obj("Banner_cloth", bm, [cm, gold], root)
    s = o.modifiers.new("thick", "SOLIDIFY")
    s.thickness = 0.006
    pt.subsurf(o, 1)
    # emblem
    sz = width * 0.55
    cz = -length * 0.42
    bm = bmesh.new()
    for poly in _emblem_polys(emblem):
        vs = []
        for (u, v) in poly:
            x, z = u * sz, cz + v * sz
            vs.append(bm.verts.new((x, fy(x, z) - 0.006, z)))
        f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2)
    for v in bm.verts:
        v.co.y = fy(v.co.x, v.co.z) - 0.007
    e = pt.mesh_obj("Banner_emblem", bm, gold, root, smooth=False)
    so = e.modifiers.new("thick", "SOLIDIFY")
    so.thickness = 0.003
    # rod, finials and hanging cord
    pt.tube("Banner_rod", [Vector((-width / 2 - 0.08, 0, 0)), Vector((width / 2 + 0.08, 0, 0))], 0.014, _mat("iron"),
            root, seg=12)
    for sx in (-1, 1):
        f = pt.lathe("Banner_finial", [(0.0, -0.03), (0.016, -0.025), (0.026, 0.0), (0.016, 0.025), (0.004, 0.04), (0.0, 0.045)],
                     gold, root, seg=16)
        f.location = (sx * (width / 2 + 0.11), 0, 0)
        f.rotation_euler = (0, math.radians(90 * sx), 0)
    pt.tube("Banner_cord", pt.catmull([Vector((-width / 2 - 0.05, 0, 0)), Vector((-0.2, 0, 0.22)), Vector((0, 0, 0.30)),
                                       Vector((0.2, 0, 0.22)), Vector((width / 2 + 0.05, 0, 0))], 8), 0.005, gold, root,
            seg=6)
    # tassels at the tail tips
    for sx in (-1, 1):
        x = sx * width / 2 * 0.97
        z = hem(x)
        t = pt.lathe("Banner_tassel", [(0.0, 0.0), (0.012, -0.01), (0.010, -0.03), (0.022, -0.09), (0.0, -0.095)], gold,
                     root, seg=12)
        t.location = (x, fy(x, z), z + 0.01)
    return root


# ------------------------------------------------------------------------------------------------ TORCH
@_finished
def make_torch(light=True):
    """Wall torch: iron wall plate + bracket arm holding a pitch-wrapped torch, emissive flame and a warm
    point light. Origin at the back of the wall plate (wall is the XZ plane, torch sticks out to -Y)."""
    root = _root("Torch")
    iron = _mat("iron")
    _board("Torch_plate", (0.085, 0.012, 0.20), (0, -0.006, 0), iron, root, wobble=0.001, bev=0.003)
    for z in (-0.075, 0.075):
        r = pt.lathe("Torch_rivet", [(0.0, 0.006), (0.006, 0.004), (0.008, 0.0), (0.0, 0.0)], iron, root, seg=12)
        r.location = (0, -0.012, z)
        r.rotation_euler = (math.radians(90), 0, 0)
    # arm: flat bar curving out and up to the holder ring
    arm = pt.catmull([Vector((0, -0.012, -0.05)), Vector((0, -0.07, -0.06)), Vector((0, -0.14, -0.02)),
                      Vector((0, -0.17, 0.03))], 8)
    pt.strip("Torch_arm", arm, 0.022, 0.007, iron, root, side_fn=lambda i, p: Vector((1, 0, 0)))
    # scroll under the arm
    scroll = [Vector((0, -0.012 - 0.03 * (1 - math.cos(a)) - 0.01 * a, -0.09 + 0.035 * math.sin(a) - 0.004 * a))
              for a in [i / 20 * 4.0 for i in range(21)]]
    pt.strip("Torch_scroll", scroll, 0.016, 0.005, iron, root, side_fn=lambda i, p: Vector((1, 0, 0)))
    tilt = math.radians(18)
    axis = Vector((0, -math.sin(tilt), math.cos(tilt)))
    base = Vector((0, -0.17, 0.03)) - axis * 0.25
    for k, d in enumerate((0.25, 0.10)):
        c = base + axis * d
        ring = [c + Vector((math.cos(a) * 0.024, math.sin(a) * 0.024 * math.cos(tilt), math.sin(a) * 0.024 * math.sin(tilt)))
                for a in [2 * math.pi * i / 20 for i in range(20)]]
        pt.tube(f"Torch_ring{k}", ring, 0.0045, iron, root, seg=6, closed=True)
    # torch stick
    stick = [base + axis * t for t in (0.0, 0.2, 0.42, 0.52)]
    pt.tube("Torch_stick", stick, 0.017, _mat("wood_dark"), root, seg=12, radius_fn=lambda t: 0.85 + 0.25 * t)
    # head: pitch-soaked rag wraps
    hb = base + axis * 0.46
    for k in range(6):
        c = hb + axis * (0.022 * k)
        r = 0.028 + 0.006 * math.sin(k * 1.7) + 0.004 * (k < 4)
        ring = [c + Vector((math.cos(a) * r, math.sin(a) * r * math.cos(tilt), math.sin(a) * r * math.sin(tilt)))
                + axis * 0.006 * math.sin(a * 2 + k) for a in [2 * math.pi * i / 18 for i in range(18)]]
        pt.tube(f"Torch_wrap{k}", ring, 0.010, _mat("soot"), root, seg=8, closed=True)
    pt.tube("Torch_head", [hb - axis * 0.01, hb + axis * 0.13], 0.026, _mat("soot"), root, seg=14,
            radius_fn=lambda t: 1.0 - 0.3 * t ** 2)
    # flame: layered teardrops with a twist (emissive)
    ftop = hb + axis * 0.10
    for name, mat, h, r, ph in (("Torch_flame_outer", _mat("flame_outer"), 0.26, 0.050, 0.0),
                                ("Torch_flame_core", _mat("flame_core"), 0.15, 0.030, 1.3)):
        prof = []
        for i in range(13):
            t = i / 12
            rr = r * math.sin(math.pi * min(1, t * 1.25 + 0.05)) ** 0.8 * (1 - t) ** 0.6 if t < 1 else 0
            prof.append((max(rr, 0.0) if i < 12 else 0.0, h * t))
        prof[0] = (0.0, 0.0)
        f = pt.lathe(name, prof, mat, root, seg=16, wobble=0.25, seed=ph)
        for v in f.data.vertices:
            t = v.co.z / h
            a = t * 2.5 + ph
            v.co.x += 0.03 * t * t * math.sin(a * 2)
            v.co.y += -0.02 * t * t
            # licks: pull some verts up into tongues
            ang = math.atan2(v.co.y, v.co.x)
            v.co.z += h * 0.25 * t ** 2 * max(0, math.sin(ang * 3 + ph))
        f.location = ftop
        f.visible_shadow = False if hasattr(f, "visible_shadow") else None
    if light:
        ld = bpy.data.lights.new("Torch_light", "POINT")
        ld.energy = 45.0
        ld.color = (1.0, 0.55, 0.22)
        ld.shadow_soft_size = 0.06
        lo = bpy.data.objects.new("Torch_light", ld)
        pt.link(lo, root)
        lo.location = ftop + Vector((0, -0.02, 0.08))
    return root


# ------------------------------------------------------------------------------------------------ BELL
@_finished
def make_bell():
    """Bronze courtyard bell hanging from a timber yoke with iron straps; clapper inside.
    Origin at the top of the yoke (hang point)."""
    root = _root("Bell")
    bronze = _mat("bronze")
    outer = [(0.30, 0.0), (0.305, 0.02), (0.29, 0.05), (0.255, 0.10), (0.215, 0.17), (0.195, 0.26), (0.188, 0.36),
             (0.180, 0.44), (0.160, 0.49), (0.110, 0.52), (0.0, 0.53)]
    inner = [(0.0, 0.50), (0.10, 0.495), (0.150, 0.465), (0.165, 0.42), (0.170, 0.34), (0.178, 0.25), (0.20, 0.16),
             (0.235, 0.09), (0.265, 0.04), (0.28, 0.01)]
    prof = list(reversed(inner)) + outer[:-1] + [outer[-1]]
    # build closed shell: inner (top->lip) then outer (lip->top)
    prof = [(0.0, 0.50), (0.10, 0.495), (0.150, 0.465), (0.165, 0.42), (0.170, 0.34), (0.178, 0.25), (0.20, 0.16),
            (0.235, 0.09), (0.265, 0.04), (0.28, 0.008), (0.292, 0.0), (0.305, 0.015), (0.298, 0.045),
            (0.262, 0.10), (0.22, 0.17), (0.198, 0.26), (0.19, 0.36), (0.182, 0.44), (0.162, 0.49), (0.11, 0.522),
            (0.0, 0.532)]
    b = pt.lathe("Bell_body", prof, bronze, root, seg=56)
    # inscription band ridges
    for z, r in ((0.43, 0.185), (0.40, 0.188), (0.075, 0.28)):
        ring = [Vector((math.cos(a) * r, math.sin(a) * r, z)) for a in [2 * math.pi * i / 48 for i in range(48)]]
        pt.tube("Bell_ridge", ring, 0.005, bronze, b, seg=6, closed=True)

    def patina(co, n):
        k = 1.0 + 0.1 * noise.noise(co * 12)
        g = max(0, noise.noise(Vector((co.x * 6, co.y * 6, co.z * 3)))) * (1 if n.z < 0.6 else 0.3)
        return (k * (1 - 0.5 * g), k * (1 + 0.15 * g), k * (1 + 0.2 * g))
    pt.set_color_attr(b, patina)
    pt.subsurf(b, 1)
    # crown loops
    for k in range(2):
        a = math.pi / 2 * k
        loop = [Vector((math.cos(a) * 0.035 * math.cos(t), math.sin(a) * 0.035 * math.cos(t), 0.53 + 0.05 * math.sin(t)))
                for t in [math.pi * i / 12 for i in range(13)]]
        pt.tube(f"Bell_canon{k}", loop, 0.011, bronze, b, seg=10)
    # clapper
    pt.tube("Bell_clapper_rod", [Vector((0, 0, 0.49)), Vector((0, 0, 0.14))], 0.012, _mat("iron"), b, seg=10)
    c = pt.ellipsoid_mesh("Bell_clapper", Vector((0, 0, 0.11)), (0.035, 0.035, 0.05), _mat("iron"), b)
    b.location = (0, 0, -0.80)
    # yoke beam
    _board("Bell_yoke", (0.75, 0.16, 0.18), (0, 0, -0.09), _mat("wood"), root, wobble=0.006, bev=0.012)
    for sx in (-1, 1):
        _board("Bell_strap", (0.035, 0.17, 0.30), (sx * 0.05, 0, -0.17), _mat("iron"), root, wobble=0.001, bev=0.004)
    return root


# ------------------------------------------------------------------------------------------------ CROWN
@_finished
def make_crown():
    """King Varran's crown: gold band with five tall points ending in balls, red cabochons and a velvet cap.
    Origin at the bottom centre (sits on the head)."""
    root = _root("Crown")
    gold = _mat("gold")
    R, bh = 0.092, 0.042
    seg, rows = 180, 10
    bm = bmesh.new()
    G = []
    for j in range(rows + 1):
        t = j / rows
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            pk = max(0.0, math.cos(5 * a)) ** 6
            small = max(0.0, math.cos(5 * a + math.pi)) ** 10
            top = bh + 0.068 * pk + 0.018 * small
            z = top * t
            w = (1 - pk * 0.72 * t ** 2.2) if t > 0.6 else 1.0
            rr = R * (1 + 0.10 * t) * (1 + 0.006 * math.sin(a * 3))
            row.append((a, rr, z, w))
        G.append(row)
    # keep the band face only where the point is wide enough: shape the points by narrowing them via alpha cut
    V = [[bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, z)) for (a, rr, z, w) in row] for row in G]
    for j in range(rows):
        for i in range(seg):
            bm.faces.new((V[j][i], V[j][(i + 1) % seg], V[j + 1][(i + 1) % seg], V[j + 1][i]))
    o = pt.mesh_obj("Crown_band", bm, gold, root)
    s = o.modifiers.new("thick", "SOLIDIFY")
    s.thickness = 0.004
    s.offset = 1
    pt.bevel(o, 0.0012, 1, 40)
    # cut the points to triangular spikes (delete band faces between spikes above the band height)
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    dead = []
    for f in bm.faces:
        c = f.calc_center_median()
        a = math.atan2(c.y, c.x)
        if c.z > bh + 0.001:
            # point profile: half-width shrinks linearly with height
            pk_h = 0.068 * max(0.0, math.cos(5 * a)) ** 6 + 0.018 * max(0.0, math.cos(5 * a + math.pi)) ** 10
            da = abs(((a * 5 / (2 * math.pi)) % 1) - 0.0)
            da = min(da, 1 - da) * 2 * math.pi / 5        # angular distance to nearest big point
            db = abs(da - math.pi / 5)                     # distance to nearest small point
            tz = (c.z - bh)
            okA = da < 0.16 * (1 - tz / 0.068)
            okB = db < 0.09 * (1 - tz / 0.018)
            if not (okA or okB):
                dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(me)
    bm.free()
    # rims
    for z, r in ((0.002, R * 1.0 + 0.003), (bh - 0.002, R * 1.042 + 0.003)):
        ring = [Vector((math.cos(a) * r, math.sin(a) * r, z)) for a in [2 * math.pi * i / 72 for i in range(72)]]
        pt.tube("Crown_rim", ring, 0.0042, gold, root, seg=8, closed=True)
    for k in range(5):
        a = 2 * math.pi * k / 5
        r = R * 1.1 + 0.003
        pt.ellipsoid_mesh("Crown_ball", Vector((math.cos(a) * r, math.sin(a) * r, bh + 0.072)), (0.009,) * 3, gold, root)
        a2 = a + math.pi / 5
        r2 = R * 1.04 + 0.006
        g = pt.ellipsoid_mesh("Crown_gem", Vector((math.cos(a2) * r2, math.sin(a2) * r2, bh * 0.5)), (0.006, 0.006, 0.009),
                              _mat("gem"), root)
        pt.ellipsoid_mesh("Crown_gem_big", Vector((math.cos(a) * (R * 1.04 + 0.006), math.sin(a) * (R * 1.04 + 0.006), bh * 0.5)),
                          (0.008, 0.008, 0.011), _mat("gem"), root)
    # velvet cap
    cap = _cloth_lathe("Crown_cap", [(R * 0.98, 0.005), (R * 1.02, 0.04), (R * 0.95, 0.075), (R * 0.75, 0.1), (R * 0.4, 0.118),
                                     (0.0, 0.122)], _mat("red"), root, seg=40,
                       folds=lambda t, a, z: 1 + 0.06 * math.sin(a * 5 + math.pi / 5 * 5) * (t > 0.2), thick=0.003)
    pt.ellipsoid_mesh("Crown_cap_ball", Vector((0, 0, 0.125)), (0.012,) * 3, gold, root)
    return root


# ------------------------------------------------------------------------------------------------ SPEAR
@_finished
def make_spear(length=2.2):
    """Guard spear: ash shaft, iron butt ferrule, leather grip binding, socketed leaf blade with a midrib.
    Origin at the butt (ground contact), +Z up."""
    root = _root("Spear")
    shaft_top = length - 0.30
    pt.tube("Spear_shaft", [Vector((0, 0, 0.03)), Vector((0, 0, shaft_top))], 0.016, _mat("handle"), root, seg=12,
            radius_fn=lambda t: 1.0 - 0.15 * t)
    pt.lathe("Spear_ferrule", [(0.0, 0.0), (0.008, 0.004), (0.017, 0.05), (0.018, 0.075), (0.0, 0.075)], _mat("iron"),
             root, seg=14)
    # socket
    s = pt.lathe("Spear_socket", [(0.0, -0.005), (0.0165, -0.005), (0.0175, 0.0), (0.0135, 0.06), (0.010, 0.11),
                                  (0.0, 0.112)], _mat("iron"), root, seg=16)
    s.location = (0, 0, shaft_top - 0.06)
    ring = [Vector((math.cos(a) * 0.0185, math.sin(a) * 0.0185, shaft_top - 0.055)) for a in [2 * math.pi * i / 16 for i in range(16)]]
    pt.tube("Spear_ring", ring, 0.003, _mat("iron"), root, seg=6, closed=True)
    # blade: leaf shape with diamond section (edge-ridge-edge)
    L = 0.30
    z0 = shaft_top + 0.045
    bm = bmesh.new()
    rings = []
    N = 40
    for i in range(N + 1):
        t = i / N
        w = 0.040 * math.sin(math.pi * min(1, t ** 0.85)) ** 0.9 * (1 - t) ** 0.25 + 0.006 * (1 - t)
        th = 0.008 * (1 - t) + 0.001
        z = z0 + L * t
        ring = [bm.verts.new((w, 0, z)), bm.verts.new((w * 0.6, -th * 0.45, z)), bm.verts.new((0, -th, z)),
                bm.verts.new((-w * 0.6, -th * 0.45, z)), bm.verts.new((-w, 0, z)), bm.verts.new((-w * 0.6, th * 0.45, z)),
                bm.verts.new((0, th, z)), bm.verts.new((w * 0.6, th * 0.45, z))]
        rings.append(ring)
    for i in range(N):
        for k in range(8):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % 8], rings[i + 1][(k + 1) % 8], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new((0, 0, z0 + L + 0.008))
    for k in range(8):
        bm.faces.new((rings[N][k], rings[N][(k + 1) % 8], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(30):
            e.smooth = False
    blade = pt.mesh_obj("Spear_blade", bm, [_mat("steel"), _mat("steel_edge")], root)
    pt.set_color_attr(blade, lambda co, n: (0.85 + 0.15 * noise.noise(co * 60),) * 3)
    # leather grip binding at hand height
    rr = [Vector((math.cos(a) * 0.0165, math.sin(a) * 0.0165, 1.05 + 0.10 * a / (2 * math.pi * 7))) for a in
          [2 * math.pi * 7 * i / 180 for i in range(181)]]
    pt.tube("Spear_binding", rr, 0.0028, _mat("leather"), root, seg=6)
    return root


# ------------------------------------------------------------------------------------------------ BARRIER
@_finished
def make_barrier(length=2.2, height=1.0):
    """Crowd barrier: two rough rails on X-legged trestles, rain-darkened and muddy near the ground.
    Origin at the ground centre; runs along X."""
    root = _root("Barrier")
    mat = _mat("wood")
    rnd = random.Random(8)

    def mud(co, nrm):
        z = co.z
        return (1.0,) * 3

    for k, (z, hh) in enumerate(((height - 0.06, 0.11), (height * 0.5, 0.09))):
        _board(f"Barrier_rail{k}", (length, 0.05, hh), (0, -0.06, z), mat, root,
               rot=(0, math.radians(rnd.uniform(-1.2, 1.2)), 0), wobble=0.008, seed=k * 5)
    for sx in (-1, 1):
        x = sx * (length / 2 - 0.18)
        for d in (-1, 1):
            leg = _board(f"Barrier_leg", (0.07, 0.06, height * 1.18), (x, 0.0, height * 0.5), _mat("wood_dark"), root,
                         rot=(math.radians(22 * d), 0, 0), wobble=0.006, seed=sx * 3 + d)
        _board("Barrier_cross", (0.06, 0.62, 0.06), (x, 0.0, 0.22), _mat("wood_dark"), root, wobble=0.004, seed=sx)

    # mud/rain darkening by height on every part
    for o in root.children:
        if o.type == "MESH":
            mw = o.matrix_basis

            def paint(co, nrm, mw=mw):
                wz = (mw @ co).z
                k = 0.55 + 0.45 * min(1, max(0, (wz - 0.05) / 0.5)) + 0.1 * noise.noise(co * 6)
                return (k, k * 0.96, k * 0.93)
            pt.set_color_attr(o, paint)
    return root
