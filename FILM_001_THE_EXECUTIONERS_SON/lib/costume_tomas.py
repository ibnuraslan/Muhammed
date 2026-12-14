"""Costume / grooming helpers used by Tomas (02_Characters/tomas.py).

Everything is measured on the SHAPED body (shape keys + rig at rest):
- shaped(body)            -> evaluated positions, normals, faces and vertex-group weights
- shell(...)              -> a cloth shell cut from the body surface, pushed out, weighted to the rig
- overlay(mat, ...)       -> painted noise patches (dirt, weave) on top of a look.toon material
- paint_marks(...)        -> bruises / grazes / mud painted into the skin via vertex attributes
- lock_mesh(...)          -> flattened, tapered sculpted hair locks
- hood(...)               -> sack-cloth prisoner hood draped over head + hair
- bone_parent(obj, rig, bone) -> keep world transform, follow one bone
"""
import math
import random
import bmesh
import bpy
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


# ------------------------------------------------------------------ measuring
class Shaped:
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
        self.helper = [any((k.startswith("helper") or k.startswith("joint")) and w > 0.5 for k, w in gg.items()) for gg in self.g]
        polys = [p for p in self.polys if not any(self.helper[i] for i in p)]
        self.bvh = BVHTree.FromPolygons(self.co, polys)
        self.kd = KDTree(len(self.co))
        for i, c in enumerate(self.co):
            if not self.helper[i]:
                self.kd.insert(c, i)
        self.kd.balance()

    def gsum(self, i, prefixes):
        return sum(w for k, w in self.g[i].items() if any(k.startswith(p) for p in prefixes))

    def bbox(self, prefixes, thr=0.5, helpers=False):
        pts = [self.co[i] for i in range(len(self.co)) if (helpers or not self.helper[i]) and self.gsum(i, prefixes) > thr]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return lo, hi


def _bone_groups(rig):
    return set(b.name for b in rig.data.bones)


def add_armature(obj, rig):
    m = obj.modifiers.new("Armature", "ARMATURE")
    m.object = rig
    obj.modifiers.move(obj.modifiers.find("Armature"), 0)
    return m


def shell(S, name, keep, offset, mat, rig, thickness=0.005, smooth=3, clear=0.006, subd=1, folds=None):
    """Cut the part of the shaped body where keep(i) is true, push it out by offset(i) (metres) along
    the normal, smooth it (loose cloth bridges hollows), keep >= clear from the skin, copy the body's
    bone weights so it deforms with the rig."""
    bm = bmesh.new()
    dl = bm.verts.layers.deform.verify()
    src = {}
    keepset = set(i for i in range(len(S.co)) if not S.helper[i] and keep(i))
    for i in keepset:
        v = bm.verts.new(S.co[i] + S.n[i] * offset(i))
        src[i] = v
    for p in S.polys:
        if all(i in keepset for i in p):
            try:
                bm.faces.new([src[i] for i in p])
            except ValueError:
                pass
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    # remove tiny islands (fewer than 30 verts)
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
        if len(isl) < 30:
            bmesh.ops.delete(bm, geom=isl, context="VERTS")
    bones = _bone_groups(rig)
    gidx = {nm: k for k, nm in enumerate([n for n in S.names if n in bones])}
    for i, v in src.items():
        if not v.is_valid:
            continue
        for k, w in S.g[i].items():
            if k in gidx and w > 0:
                v[dl][gidx[k]] = w
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
        _clear(bm, S.bvh, clear)
    if folds:
        for v in bm.verts:
            v.co += folds(v.co, v.normal)
        _clear(bm, S.bvh, clear)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for nm in gidx:
        o.vertex_groups.new(name=nm)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    add_armature(o, rig)
    if thickness:
        so = o.modifiers.new("thick", "SOLIDIFY")
        so.thickness = thickness
        so.offset = 1.0
    if subd:
        sd = o.modifiers.new("subd", "SUBSURF")
        sd.levels = sd.render_levels = subd
    return o


def _clear(bm, bvh, clear):
    bm.normal_update()
    for v in bm.verts:
        loc, nrm, idx, d = bvh.find_nearest(v.co)
        if loc is None:
            continue
        dv = v.co - loc
        if dv.dot(nrm) < clear:
            v.co = loc + nrm * clear


def bind_nearest(obj, S, rig, only=None):
    """Weight an object (mesh, world-space, rest pose) like the nearest body vertices; add an Armature
    modifier. only: optional list of bone-name prefixes allowed."""
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.data.transform(mw)
    obj.matrix_world.identity()
    bones = _bone_groups(rig)
    groups = {}
    for v in obj.data.vertices:
        acc = {}
        hits = S.kd.find_n(v.co, 4)
        tot = 0
        for co, i, d in hits:
            w0 = 1.0 / (d + 1e-3)
            tot += w0
            for k, w in S.g[i].items():
                if k in bones and (only is None or any(k.startswith(p) for p in only)):
                    acc[k] = acc.get(k, 0) + w * w0
        for k, w in acc.items():
            if k not in groups:
                groups[k] = obj.vertex_groups.new(name=k)
            groups[k].add([v.index], w / tot, "REPLACE")
    add_armature(obj, rig)
    return obj


def bone_parent(obj, rig, bone):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw
    return obj


def to_mesh(obj):
    """Convert a curve object to a mesh in place (keeps world transform). Returns the mesh object."""
    if obj.type != "CURVE":
        return obj
    dg = bpy.context.evaluated_depsgraph_get()
    oe = obj.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(oe)
    mats = list(obj.data.materials)
    o = bpy.data.objects.new(obj.name, me)
    bpy.context.collection.objects.link(o)
    o.matrix_world = obj.matrix_world
    bpy.data.objects.remove(obj)
    return o


# ------------------------------------------------------------------ materials
def _emission(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "EMISSION")


def overlay(mat, color, scale=4.0, lo=0.5, hi=0.62, amount=1.0, coord="Generated", seed=0.0, detail=6.0,
            blend="MIX", distortion=0.0, stretch=None):
    """Painted noise patches over a toon material (dirt, stains, weave). Adds a Mix before the output."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    em = _emission(mat)
    src = em.inputs["Color"].links[0].from_socket if em.inputs["Color"].links else None
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["W"].default_value = seed
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Distortion"].default_value = distortion
    if stretch:
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        l.new(tc.outputs[coord], mp.inputs[0])
        l.new(mp.outputs[0], nz.inputs["Vector"])
    else:
        l.new(tc.outputs[coord], nz.inputs["Vector"])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = lo
    mr.inputs["From Max"].default_value = hi
    mr.inputs["To Max"].default_value = amount
    l.new(nz.outputs["Fac"], mr.inputs["Value"])
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = blend
    l.new(mr.outputs["Result"], mx.inputs["Factor"])
    if src:
        l.new(src, mx.inputs["A"])
    else:
        mx.inputs["A"].default_value = em.inputs["Color"].default_value
    mx.inputs["B"].default_value = (*color, 1)
    l.new(mx.outputs["Result"], em.inputs["Color"])
    return mx


def weave(mat, color, scale=180.0, amount=0.35):
    """Coarse sack-cloth weave: two crossing wave textures multiplied in."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    em = _emission(mat)
    src = em.inputs["Color"].links[0].from_socket
    tc = n.new("ShaderNodeTexCoord")
    w1 = n.new("ShaderNodeTexWave")
    w1.wave_type = "BANDS"
    w1.bands_direction = "X"
    w1.inputs["Scale"].default_value = scale
    w1.inputs["Distortion"].default_value = 2.0
    w2 = n.new("ShaderNodeTexWave")
    w2.wave_type = "BANDS"
    w2.bands_direction = "Z"
    w2.inputs["Scale"].default_value = scale
    w2.inputs["Distortion"].default_value = 2.0
    for w in (w1, w2):
        l.new(tc.outputs["Object"], w.inputs["Vector"])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    l.new(w1.outputs["Fac"], mul.inputs[0])
    l.new(w2.outputs["Fac"], mul.inputs[1])
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MIX"
    fm = n.new("ShaderNodeMath")
    fm.operation = "MULTIPLY"
    fm.inputs[1].default_value = amount
    l.new(mul.outputs[0], fm.inputs[0])
    l.new(fm.outputs[0], mx.inputs["Factor"])
    l.new(src, mx.inputs["A"])
    mx.inputs["B"].default_value = (*color, 1)
    l.new(mx.outputs["Result"], em.inputs["Color"])


def paint_marks(body, mat, S, marks, breakup=0.5):
    """marks: list of dicts {c: Vector, r: Vector (ellipsoid radii), col: rgb, a: strength, front: bool}.
    Writes vertex attributes mark_col / mark_amt on the body and mixes them into the skin material with
    a brush-like noise edge, so they read as painted shapes (bruise, graze, mud)."""
    me = body.data
    ca = me.attributes.get("mark_col") or me.attributes.new("mark_col", "FLOAT_COLOR", "POINT")
    aa = me.attributes.get("mark_amt") or me.attributes.new("mark_amt", "FLOAT", "POINT")
    nv = len(me.vertices)
    cols = [(0.0, 0.0, 0.0)] * nv
    amts = [0.0] * nv
    for i in range(min(nv, len(S.co))):
        p = S.co[i]
        tot_a, acc = 0.0, Vector((0, 0, 0))
        for mk in marks:
            if mk.get("front") and S.n[i].y > -0.15:
                continue
            if mk.get("test") and not mk["test"](i):
                continue
            d = p - mk["c"]
            r = mk["r"]
            q = math.sqrt((d.x / r.x) ** 2 + (d.y / r.y) ** 2 + (d.z / r.z) ** 2)
            if q >= 1:
                continue
            a = mk["a"] * (1 - q * q) ** 0.6
            acc += Vector(mk["col"]) * a
            tot_a += a
        if tot_a > 0:
            cols[i] = tuple(acc / tot_a)
            amts[i] = min(1.0, tot_a)
    flat = []
    for c in cols:
        flat += [c[0], c[1], c[2], 1.0]
    ca.data.foreach_set("color", flat)
    aa.data.foreach_set("value", amts)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    em = _emission(mat)
    src = em.inputs["Color"].links[0].from_socket
    at_c = n.new("ShaderNodeAttribute")
    at_c.attribute_name = "mark_col"
    at_a = n.new("ShaderNodeAttribute")
    at_a.attribute_name = "mark_amt"
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 90.0
    nz.inputs["Detail"].default_value = 4.0
    l.new(tc.outputs["Generated"], nz.inputs["Vector"])
    # brush edge: amount - noise*breakup, then sharpen
    sub = n.new("ShaderNodeMath")
    sub.operation = "MULTIPLY_ADD"
    sub.inputs[1].default_value = -breakup
    l.new(nz.outputs["Fac"], sub.inputs[0])
    l.new(at_a.outputs["Fac"], sub.inputs[2])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.02
    mr.inputs["From Max"].default_value = 0.35
    l.new(sub.outputs[0], mr.inputs["Value"])
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MIX"
    l.new(mr.outputs["Result"], mx.inputs["Factor"])
    l.new(src, mx.inputs["A"])
    # keep the light/shadow of the base: multiply mark colour by base luminance-ish
    mul = n.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.55
    l.new(at_c.outputs["Color"], mul.inputs["A"])
    l.new(src, mul.inputs["B"])
    l.new(mul.outputs["Result"], mx.inputs["B"])
    l.new(mx.outputs["Result"], em.inputs["Color"])


# ------------------------------------------------------------------ hair
def lock_mesh(bm, pts, ups, widths, thick=0.45, sides=8):
    """Append one flattened tapered tube (a sculpted hair lock) to bm.
    pts: path points, ups: surface normal at each point, widths: half-widths."""
    rings = []
    n = len(pts)
    for i in range(n):
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        side = t.cross(ups[i]).normalized()
        up = side.cross(t).normalized()
        w = widths[i]
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            # slightly lens-shaped cross-section: flat underside, ridged top
            s = math.sin(a)
            hgt = s * w * thick * (1.25 if s > 0 else 0.6)
            ring.append(bm.verts.new(pts[i] + side * math.cos(a) * w + up * hgt))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * widths[-1] * 1.5)
    for k in range(sides):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % sides], tip))


def cast_in(bvh, origin, target, maxd=1.0):
    """Ray from origin toward target; returns (hit, normal) or (None, None)."""
    d = (target - origin)
    dist = d.length
    hit, nrm, idx, dd = bvh.ray_cast(origin, d.normalized(), maxd if maxd else dist)
    return hit, nrm


def alpha_card_material(name, color, image_path, cutoff=0.35):
    """Flat painted colour, but shaped by the alpha of an MPFB card texture (lashes, brows), so the card
    does not render as a solid strip."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    tex = n.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(image_path, check_existing=True)
    gt = n.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = cutoff
    l.new(tex.outputs["Alpha"], gt.inputs[0])
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    tr = n.new("ShaderNodeBsdfTransparent")
    mx = n.new("ShaderNodeMixShader")
    l.new(gt.outputs[0], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs[0])
    for attr, v in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED")):
        if hasattr(m, attr):
            try:
                setattr(m, attr, v)
            except Exception:
                pass
    return m
