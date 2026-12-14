"""Costume / grooming helpers for Aldric (02_Characters/aldric.py).

Everything is measured on the SHAPED body (shape keys + rig at rest pose), in world space.
- Shaped(body)        evaluated positions, normals, faces, vertex-group weights, BVH / KD lookups
- shell(...)          a layer cut from the body surface, pushed out, smoothed, weighted like the body
- drape(...)          hanging cloth (cape, tunic skirt) built from the body's radial profile
- lock_mesh(...)      flattened, tapered sculpted hair lock along a smooth path
- blob(...)           noisy ellipsoid (topknot, bunched hood), bound to bones
- paint_skin(...)     painted marks (under-eyes, scar, lines) multiplied into a look.toon material
- bind_nearest(...)   weight any world-space mesh like the nearest body vertices + Armature modifier
"""
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def lin(h):
    """'#632E35' -> linear RGB tuple."""
    h = h.lstrip("#")
    out = []
    for k in range(3):
        c = int(h[2 * k:2 * k + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def scale_col(c, k):
    return tuple(min(1.0, x * k) for x in c)


# ------------------------------------------------------------------ measuring
class Shaped:
    ARM = ("upperarm", "lowerarm", "wrist", "finger", "metacarpal")

    def __init__(self, body):
        masks = [m for m in body.modifiers if m.type == "MASK"]
        for m in masks:
            m.show_viewport = False
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        be = body.evaluated_get(dg)
        me = be.to_mesh()
        mw = be.matrix_world
        r = mw.to_3x3()
        self.co = [mw @ v.co for v in me.vertices]
        self.n = [(r @ v.normal).normalized() for v in me.vertices]
        self.polys = [tuple(p.vertices) for p in me.polygons]
        be.to_mesh_clear()
        for m in masks:
            m.show_viewport = True
        bpy.context.view_layer.update()
        names = {g.index: g.name for g in body.vertex_groups}
        self.names = [g.name for g in body.vertex_groups]
        self.g = [{names[x.group]: x.weight for x in v.groups} for v in body.data.vertices]
        self.helper = [any((k.startswith("helper") or k.startswith("joint") or k in ("HelperGeometry", "JointCubes")) and w > 0.5
                           for k, w in gg.items()) for gg in self.g]
        polys = [p for p in self.polys if not any(self.helper[i] for i in p)]
        self.skin_polys = polys
        self.bvh = BVHTree.FromPolygons(self.co, polys)
        # torso+legs+head only (no arms) for radial profiles of hanging cloth
        self.noarm = [self.gsum(i, self.ARM) < 0.3 for i in range(len(self.co))]
        self.bvh_noarm = BVHTree.FromPolygons(self.co, [p for p in polys if all(self.noarm[i] for i in p)])
        self.kd = KDTree(len(self.co))
        for i, c in enumerate(self.co):
            if not self.helper[i]:
                self.kd.insert(c, i)
        self.kd.balance()

    def gsum(self, i, prefixes):
        return sum(w for k, w in self.g[i].items() if any(k.startswith(p) for p in prefixes))

    def bbox(self, prefixes, thr=0.5):
        pts = [self.co[i] for i in range(len(self.co)) if not self.helper[i] and self.gsum(i, prefixes) > thr]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return lo, hi

    def surf(self, p, off=0.0):
        """Closest point on the skin to p, pushed out along the surface normal by off."""
        loc, nrm, idx, d = self.bvh.find_nearest(Vector(p))
        return loc + nrm * off, nrm

    def radius(self, c, ang, z, arms=False, far=1.2):
        """Radial distance of the body surface from axis point c (x,y) at height z, angle ang
        (0 = +Y (back), +pi/2 = +X (character's left)). Ray from outside inward."""
        d = Vector((math.sin(ang), math.cos(ang), 0.0))
        o = Vector((c[0], c[1], z)) + d * far
        bvh = self.bvh if arms else self.bvh_noarm
        loc, nrm, idx, dist = bvh.ray_cast(o, -d, far)
        if loc is None:
            return 0.0
        return far - dist


def _bones(rig):
    return set(b.name for b in rig.data.bones)


def add_armature(obj, rig):
    m = obj.modifiers.new("Armature", "ARMATURE")
    m.object = rig
    obj.modifiers.move(obj.modifiers.find("Armature"), 0)
    return m


def _set_weights(obj, bm_or_none, weights):
    """weights: list (per vertex) of {group: w}."""
    groups = {}
    for vi, wd in enumerate(weights):
        for k, w in wd.items():
            if w <= 0:
                continue
            if k not in groups:
                groups[k] = obj.vertex_groups.new(name=k)
            groups[k].add([vi], w, "REPLACE")


def _filter(wd, bones, only):
    out = {k: w for k, w in wd.items() if k in bones and (only is None or any(k.startswith(p) for p in only))}
    t = sum(out.values())
    if t <= 1e-6:
        return None
    return {k: w / t for k, w in out.items()}


def near_weights(S, rig, co, only=None, n=6):
    bones = _bones(rig)
    acc = {}
    tot = 0
    for c, i, d in S.kd.find_n(co, n):
        w0 = 1.0 / (d + 2e-3)
        tot += w0
        for k, w in S.g[i].items():
            if k in bones:
                acc[k] = acc.get(k, 0) + w * w0
    acc = {k: w / tot for k, w in acc.items()}
    f = _filter(acc, bones, only)
    if f is None and only:
        f = {only[0] if only[0] in bones else "spine01": 1.0}
    return f or {"spine01": 1.0}


def bind_nearest(obj, S, rig, only=None):
    """Weight a world-space mesh like the nearest body vertices; add an Armature modifier."""
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.data.transform(mw)
    obj.matrix_world.identity()
    W = [near_weights(S, rig, v.co, only) for v in obj.data.vertices]
    _set_weights(obj, None, W)
    add_armature(obj, rig)
    return obj


def bind_bone(obj, rig, bone):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.data.transform(mw)
    obj.matrix_world.identity()
    vg = obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    add_armature(obj, rig)
    return obj


def finish(o, mats, thickness=0.0, subd=1, offset=1.0, smooth_shade=True):
    for m in mats:
        o.data.materials.append(m)
    if smooth_shade:
        for p in o.data.polygons:
            p.use_smooth = True
    if thickness:
        so = o.modifiers.new("thick", "SOLIDIFY")
        so.thickness = thickness
        so.offset = offset
        so.use_rim = True
    if subd:
        sd = o.modifiers.new("subd", "SUBSURF")
        sd.levels = sd.render_levels = subd
    return o


def _clear(bm, bvh, clear, only=None):
    for v in (only if only is not None else bm.verts):
        loc, nrm, idx, d = bvh.find_nearest(v.co)
        if loc is None:
            continue
        dv = v.co - loc
        if dv.dot(nrm) < clear:
            v.co = loc + nrm * clear


def _islands(bm, minsize):
    bm.verts.ensure_lookup_table()
    seen = set()
    for v in list(bm.verts):
        if v in seen or not v.is_valid:
            continue
        isl, stack = [], [v]
        seen.add(v)
        while stack:
            a = stack.pop()
            isl.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        if len(isl) < minsize:
            bmesh.ops.delete(bm, geom=isl, context="VERTS")


def shell(S, name, keep, mats, rig, offset=0.005, thickness=0.004, smooth=2, clear=None, subd=1,
          only=None, deform=None, matidx=None, post=None, minisland=30, solid_offset=1.0, smooth_edge=0):
    """Cut the part of the shaped body where keep(i) is true, push out by offset (float or f(i)),
    smooth (cloth bridges hollows), keep >= clear from the skin, optional deform(co, n, i) -> new co,
    copy the body's bone weights (restricted to bone-name prefixes in `only`)."""
    off = offset if callable(offset) else (lambda i, o=offset: o)
    clear = clear if clear is not None else (offset * 0.8 if not callable(offset) else 0.003)
    bm = bmesh.new()
    keepset = set(i for i in range(len(S.co)) if not S.helper[i] and keep(i))
    src = {}
    for i in keepset:
        src[i] = bm.verts.new(S.co[i] + S.n[i] * off(i))
    for p in S.polys:
        if all(i in src for i in p):
            try:
                bm.faces.new([src[i] for i in p])
            except ValueError:
                pass
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    _islands(bm, minisland)
    rev = {v: i for i, v in src.items() if v.is_valid}
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update()
        if clear:
            _clear(bm, S.bvh, clear)
    for _ in range(smooth_edge):
        bnd = [v for v in bm.verts if v.is_boundary]
        new = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = v.co * 0.4 + (nb[0].co + nb[1].co) * 0.3
        for v, c in new.items():
            v.co = c
    if deform:
        bm.normal_update()
        for v in bm.verts:
            v.co = deform(v.co.copy(), v.normal.copy(), rev.get(v))
    if post:
        post(bm, rev)
    bm.normal_update()
    bm.verts.ensure_lookup_table()
    verts = list(bm.verts)
    bones = _bones(rig)
    W = []
    for v in verts:
        i = rev.get(v)
        wd = _filter(S.g[i], bones, only) if i is not None else None
        if wd is None:
            wd = near_weights(S, rig, v.co, only)
        W.append(wd)
    if matidx:
        for f in bm.faces:
            f.material_index = matidx(f.calc_center_median(), f)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    _set_weights(o, None, W)
    add_armature(o, rig)
    return finish(o, mats, thickness, subd, offset=solid_offset)


def grid_object(name, rows, mats, rig, S, only=None, closed=False, thickness=0.006, subd=1, matidx=None):
    """rows: list of rows of world points (same count per row). Builds a quad grid, binds it."""
    bm = bmesh.new()
    R = [[bm.verts.new(p) for p in row] for row in rows]
    nc = len(rows[0])
    for r in range(len(R) - 1):
        for c in range(nc - (0 if closed else 1)):
            c2 = (c + 1) % nc
            bm.faces.new([R[r][c], R[r][c2], R[r + 1][c2], R[r + 1][c]])
    bm.normal_update()
    if matidx:
        for f in bm.faces:
            f.material_index = matidx(f.calc_center_median(), f)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    W = [near_weights(S, rig, v.co, only) for v in me.vertices]
    _set_weights(o, None, W)
    add_armature(o, rig)
    return finish(o, mats, thickness, subd)


# ------------------------------------------------------------------ hair
def _catmull(pts, n):
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    segs = len(P) - 3
    for k in range(n):
        t = k / (n - 1) * segs
        s = min(int(t), segs - 1)
        u = t - s
        p0, p1, p2, p3 = P[s], P[s + 1], P[s + 2], P[s + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u +
                          (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u))
    return out


def lock_mesh(name, pts, width, thick, mats, up=(0, 0, 1), n=24, ring=8, taper=0.9, root_taper=0.0,
              twist=0.0, matidx=None):
    """Flattened tapered lock along a smooth path. width/thick are full sizes at the root.
    `up` (vector or per-point callable) is the direction of the flat side normal."""
    C = _catmull(pts, n)
    bm = bmesh.new()
    rings = []
    for k, c in enumerate(C):
        t = k / (n - 1)
        tan = (C[min(k + 1, n - 1)] - C[max(k - 1, 0)]).normalized()
        u = Vector(up(t, c) if callable(up) else up)
        side = tan.cross(u)
        if side.length < 1e-4:
            side = tan.orthogonal()
        side.normalize()
        nrm = side.cross(tan).normalized()
        a = twist * t
        side, nrm = side * math.cos(a) + nrm * math.sin(a), nrm * math.cos(a) - side * math.sin(a)
        s = (1 - taper * t ** 1.3)
        if root_taper:
            s *= min(1.0, 0.35 + t / root_taper)
        w, h = width * 0.5 * s, thick * 0.5 * s
        rr = []
        for j in range(ring):
            ang = 2 * math.pi * j / ring
            rr.append(bm.verts.new(c + side * math.cos(ang) * w + nrm * math.sin(ang) * h))
        rings.append(rr)
    for k in range(n - 1):
        for j in range(ring):
            j2 = (j + 1) % ring
            bm.faces.new([rings[k][j], rings[k][j2], rings[k + 1][j2], rings[k + 1][j]])
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new(C[-1] + (C[-1] - C[-2]) * 0.6)
    for j in range(ring):
        bm.faces.new([rings[-1][j], rings[-1][(j + 1) % ring], tip])
    bm.normal_update()
    if matidx:
        for f in bm.faces:
            f.material_index = matidx(f.calc_center_median(), f)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return finish(o, mats, 0, 1)


def blob(name, center, size, mats, seg=24, rings=14, rot=(0, 0, 0), bump=0.12, bump_scale=3.0, grooves=0, groove_amt=0.0,
         flat_bottom=None, matidx=None, seed=0.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    R = Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[0], 3, "X")
    for v in bm.verts:
        p = v.co.copy()
        k = 1 + bump * noise.noise(p * bump_scale + Vector((seed, seed * 2, 0)))
        if grooves:
            ang = math.atan2(p.y, p.x) + p.z * 1.5
            k += groove_amt * (abs(math.sin(ang * grooves / 2)) - 0.5)
        p = p * k
        if flat_bottom is not None and p.z < flat_bottom:
            p.z = flat_bottom + (p.z - flat_bottom) * 0.25
        v.co = Vector(center) + R @ Vector((p.x * size[0], p.y * size[1], p.z * size[2]))
    bm.normal_update()
    if matidx:
        for f in bm.faces:
            f.material_index = matidx(f.calc_center_median(), f)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return finish(o, mats, 0, 1)


def box(name, center, size, mats, rot=None, bevel=0.002):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if rot is not None:
            v.co = rot @ v.co
        v.co += Vector(center)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for m in mats:
        me.materials.append(m)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = 2
    return o


# ------------------------------------------------------------------ painted skin
def paint_skin(body, mat, values, name="paint"):
    """values: per-vertex RGB multipliers (1,1,1 = no change). Adds a point colour attribute and
    multiplies it into the toon material right before its emission (works with look.toon)."""
    me = body.data
    if name in me.color_attributes:
        me.color_attributes.remove(me.color_attributes[name])
    ca = me.color_attributes.new(name, "FLOAT_COLOR", "POINT")
    for i, c in enumerate(values):
        ca.data[i].color = (c[0], c[1], c[2], 1.0)
    nt = mat.node_tree
    em = [n for n in nt.nodes if n.type == "EMISSION"][0]
    link = em.inputs["Color"].links[0]
    src = link.from_socket
    nt.links.remove(link)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = name
    at.attribute_type = "GEOMETRY"
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(src, mul.inputs["A"])
    nt.links.new(at.outputs["Color"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], em.inputs["Color"])
    return ca


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length


def poly_dist(p, pts):
    return min(seg_dist(p, Vector(pts[k]), Vector(pts[k + 1])) for k in range(len(pts) - 1))


# ------------------------------------------------------------------ hanging cloth
def drape(S, name, mats, rig, c, z_top, z_bot, theta, rows=40, cols=48, margin=0.03, flare=0.0, flare_from=None,
          folds=None, arms_above=None, only=None, hem=None, closed=False, thickness=0.006, subd=1, weight_z=None,
          matidx=None, smooth_cols=3, z_power=1.0, base=None):
    """Cloth hanging around a vertical axis through c=(x,y).
    theta(s, z) -> angle (0 = back/+Y, pi/2 = +X) for column parameter s in [0,1].
    Each column's radius follows the body's radial profile (+margin) and never shrinks going down,
    so the cloth rests on the widest part above and then hangs; flare widens it toward the hem;
    folds(ang, z, t) -> radial offset; hem(s) -> extra z for the bottom (frayed / uneven hems)."""
    flare_from = z_top if flare_from is None else flare_from
    S_cols = [(k / cols) if closed else (k / (cols - 1)) for k in range(cols)]
    zrow = []
    R = [[0.0] * cols for _ in range(rows)]
    A = [[0.0] * cols for _ in range(rows)]
    Z = [[0.0] * cols for _ in range(rows)]
    for ci, s in enumerate(S_cols):
        zb = z_bot + (hem(s) if hem else 0.0)
        prev = 0.0
        for ri in range(rows):
            t = ri / (rows - 1)
            z = z_top + (zb - z_top) * (t ** z_power)
            ang = theta(s, z)
            if base:
                r = base(ang, z)
            else:
                r = S.radius(c, ang, z, arms=(arms_above is not None and z > arms_above))
            r = max(r, prev)
            prev = r
            R[ri][ci] = r
            A[ri][ci] = ang
            Z[ri][ci] = z
    # smooth radii along each row (never move inward)
    for _ in range(smooth_cols):
        for ri in range(rows):
            row = R[ri][:]
            for ci in range(cols):
                if not closed and (ci == 0 or ci == cols - 1):
                    continue
                a, b = row[(ci - 1) % cols], row[(ci + 1) % cols]
                R[ri][ci] = max(row[ci], (a + row[ci] * 2 + b) / 4)
    pts = []
    for ri in range(rows):
        row = []
        for ci in range(cols):
            z, ang, r = Z[ri][ci], A[ri][ci], R[ri][ci]
            t = ri / (rows - 1)
            rr = r + margin + max(0.0, flare_from - z) * flare
            if folds:
                rr += folds(ang, z, t)
            d = Vector((math.sin(ang), math.cos(ang), 0.0))
            row.append(Vector((c[0], c[1], z)) + d * rr)
        pts.append(row)
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in row] for row in pts]
    for ri in range(rows - 1):
        for ci in range(cols - (0 if closed else 1)):
            c2 = (ci + 1) % cols
            bm.faces.new([V[ri][ci], V[ri][c2], V[ri + 1][c2], V[ri + 1][ci]])
    bm.normal_update()
    if matidx:
        for f in bm.faces:
            f.material_index = matidx(f.calc_center_median(), f)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    # weights: hanging parts take the weights of the attachment height
    W = []
    for ri in range(rows):
        for ci in range(cols):
            q = pts[ri][ci]
            if weight_z is not None and q.z < weight_z:
                # walk up the column to the first row above weight_z
                rr = ri
                while rr > 0 and pts[rr][ci].z < weight_z:
                    rr -= 1
                q = pts[rr][ci]
            W.append(near_weights(S, rig, q, only))
    _set_weights(o, None, W)
    add_armature(o, rig)
    return finish(o, mats, thickness, subd, offset=0.0), pts


# ------------------------------------------------------------------ two-tone painted materials
def set_attr(obj, fn, name="tone"):
    """Store fn(world_co) (0..1) per vertex as a point colour attribute (for two_tone materials)."""
    me = obj.data
    mw = obj.matrix_world
    ca = me.color_attributes.new(name, "FLOAT_COLOR", "POINT")
    for i, v in enumerate(me.vertices):
        f = max(0.0, min(1.0, fn(mw @ v.co)))
        ca.data[i].color = (f, f, f, 1.0)
    return ca


def two_tone(mat, shadow, base, hi, name="tone"):
    """Second colour scheme for a look.toon material, blended by a point attribute (painted streaks
    such as grey in hair and beard) - smooth across faces, deforms with the mesh."""
    nt = mat.node_tree
    ramp = [n for n in nt.nodes if n.type == "VALTORGB"][0]
    r2 = nt.nodes.new("ShaderNodeValToRGB")
    r2.color_ramp.interpolation = ramp.color_ramp.interpolation
    els = ramp.color_ramp.elements
    while len(r2.color_ramp.elements) < len(els):
        r2.color_ramp.elements.new(0.5)
    colsB = [shadow, base, base, hi]
    for k, e in enumerate(els):
        r2.color_ramp.elements[k].position = e.position
        r2.color_ramp.elements[k].color = (*colsB[min(k, 3)], 1)
    nt.links.new(ramp.inputs[0].links[0].from_socket, r2.inputs[0])
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = name
    at.attribute_type = "GEOMETRY"
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(at.outputs["Color"], bw.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MIX"
    nt.links.new(bw.outputs[0], mix.inputs["Factor"])
    outs = [l.to_socket for l in ramp.outputs[0].links]
    nt.links.new(ramp.outputs[0], mix.inputs["A"])
    nt.links.new(r2.outputs[0], mix.inputs["B"])
    for s in outs:
        nt.links.new(mix.outputs["Result"], s)
    return mat


def only_shots(names):
    """Debug speed-up for tools/char_sheet.py: shots whose output path doesn't contain one of `names`
    render at 1% size."""
    def pre(sc, *a):
        fp = sc.render.filepath
        on = any(n in fp for n in names)
        sc.render.resolution_percentage = 100 if on else 1
        sc.render.use_freestyle = on
    bpy.app.handlers.render_init.append(pre)
