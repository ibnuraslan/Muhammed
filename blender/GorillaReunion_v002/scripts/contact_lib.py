"""Shared contact measurement for C17 (04c_contact_solve.py and contact_scan.py).
signed distance of a set of points to a 'skin' (closed body mesh, inside/outside by ray parity) plus an optional
'cloth' layer (open garment over that body): a point outside the body but under the garment counts as inside
(only for points within 6 cm of the skin: further out the nearest garment normal can face inward and give a false hit)."""
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

HELPERS = ("JointCubes", "helper", "tights", "skirt", "hair")
def _skin_verts(o):
    """MPFB basemeshes carry hidden helper geometry (joint cubes, tights/skirt/hair helpers) that the MASK modifier hides
    in render: keep only real skin vertices so contacts are measured against what is rendered"""
    vg = {g.name: g.index for g in o.vertex_groups}
    if "body" not in vg: return None
    hid = {vg[n] for n in vg if n.startswith(HELPERS)}
    return {v.index for v in o.data.vertices if any(g.group == vg["body"] and g.weight > 0 for g in v.groups) and not any(g.group in hid and g.weight > 0 for g in v.groups)}

def tree(o, dg):
    keep = _skin_verts(o)
    e = o.evaluated_get(dg); m = e.to_mesh()
    polys = [tuple(p.vertices) for p in m.polygons if keep is None or all(i in keep for i in p.vertices)]
    t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], polys); e.to_mesh_clear()
    return t

DIRS = [V(d).normalized() for d in ((1, 0.31, 0.17), (-0.23, 1, 0.41), (0.13, -0.37, 1), (-1, -0.29, -0.53), (0.37, -1, -0.19))]
def is_inside(p, t):
    """majority vote of ray-parity tests in five directions (the sculpt and MPFB meshes have small holes)"""
    votes = 0
    for axis in DIRS:
        n, o = 0, p.copy()
        for _ in range(40):
            loc, nrm, i, d = t.ray_cast(o, axis, 50.0)
            if loc is None: break
            n += 1; o = loc + axis * 1e-4
        votes += n % 2
    return votes >= 3

def measure(pts, skins, cloths=()):
    """(signed distance m, outward normal at the governing surface point); negative = inside (deepest), else closest gap"""
    deep, gap = (0.0, None), (9.0, None)
    for p in pts:
        ins = False; ds = 9.0
        for t in skins:
            loc, n, i, d = t.find_nearest(p, 0.5)
            if loc is None: continue
            ds = min(ds, d)
            if is_inside(p, t):
                ins = True
                if -d < deep[0]: deep = (-d, (loc - p).normalized() if d > 1e-6 else n.copy())
            elif (not cloths or d > 0.06) and d < gap[0]: gap = (d, n.copy())
        if ins: continue
        if skins and ds > 0.06: cloths_ = ()      # clothes sit within ~6 cm of the skin: a point further out cannot be under them
        else: cloths_ = cloths
        for t in cloths_:
            loc, n, i, d = t.find_nearest(p, 0.08)          # the garment must itself be close (it hugs the body)
            if loc is None: continue
            if (p - loc).dot(n) < 0:
                if -d < deep[0]: deep = (-d, n.copy())
            elif d < gap[0]: gap = (d, n.copy())
    return deep if deep[1] is not None else gap

def group_verts(o, dg, groups, side=None, wmin=0.5):
    gi = {vg.index for vg in o.vertex_groups if any(vg.name.startswith(g) for g in groups) and (side is None or vg.name.endswith("." + side))}
    e = o.evaluated_get(dg); mw = e.matrix_world
    return [mw @ e.data.vertices[v.index].co for v in o.data.vertices if any(g.group in gi and g.weight > wmin for g in v.groups)]

def modifiers_off(objs):
    off = []
    for o in objs:
        for m in o.modifiers:
            if m.type in ("SUBSURF", "MASK") and m.show_viewport: off.append(m); m.show_viewport = False
    return off
