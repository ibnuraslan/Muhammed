"""Environment helpers: batched mesh building, painted surface overlays on top of look.toon
(masonry, cobbles, wet gloss, trims), fog / rain planes, flickering lights, cameras.

Nothing here edits look.py / style.py; materials from look.toon are post-processed by
inserting nodes in front of their final Emission node.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from look import toon


def srgb(hexstr):
    """'#596673' -> linear RGB tuple."""
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in par.children]:
        par.children.link(c)
    return c


# --------------------------------------------------------------------------- mesh batching
class Batch:
    """Accumulates primitives into one bmesh; finish() makes a single object (fast for Freestyle/EEVEE)."""

    def __init__(self):
        self.bm = bmesh.new()

    def _xf(self, geom_verts, m):
        bmesh.ops.transform(self.bm, matrix=m, verts=geom_verts)

    @staticmethod
    def mat(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        r = Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ \
            Matrix.Rotation(math.radians(rot[0]), 4, "X")
        s = Matrix.Diagonal((*scale, 1))
        return Matrix.Translation(loc) @ r @ s

    def box(self, loc, size, rot=(0, 0, 0), bevel=0.0):
        """Box with full size `size` centred at loc. Optional bevel (absolute metres)."""
        if bevel <= 0:
            res = bmesh.ops.create_cube(self.bm, size=1.0)
            self._xf(res["verts"], self.mat(loc, rot, size))
            return
        tmp = bmesh.new()
        res = bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.transform(tmp, matrix=Matrix.Diagonal((*size, 1)), verts=res["verts"])
        bev = min(bevel, min(size) * 0.45)
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bev, segments=1, affect="EDGES", profile=0.5)
        m = self.mat(loc, rot)
        vmap = {}
        for v in tmp.verts:
            vmap[v] = self.bm.verts.new(m @ v.co)
        for f in tmp.faces:
            self.bm.faces.new([vmap[v] for v in f.verts])
        tmp.free()

    def cyl(self, loc, radius, depth, rot=(0, 0, 0), seg=10, r2=None):
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=radius,
                                    radius2=radius if r2 is None else r2, depth=depth)
        self._xf(res["verts"], self.mat(loc, rot))

    def sphere(self, loc, radius, scale=(1, 1, 1), seg=8, rings=6):
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=radius)
        self._xf(res["verts"], self.mat(loc, (0, 0, 0), scale))

    def poly(self, pts, z0, z1):
        """Extrude a 2D polygon (xy points) between heights z0..z1."""
        vb = [self.bm.verts.new((x, y, z0)) for x, y in pts]
        vt = [self.bm.verts.new((x, y, z1)) for x, y in pts]
        self.bm.faces.new(list(reversed(vb)))
        self.bm.faces.new(vt)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))

    def quad(self, a, b, c, d):
        vs = [self.bm.verts.new(p) for p in (a, b, c, d)]
        self.bm.faces.new(vs)

    def finish(self, name, mat, coll, smooth=False):
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        if mat:
            me.materials.append(mat)
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        o = bpy.data.objects.new(name, me)
        coll.objects.link(o)
        return o


def arch_profile(width, spring, rise=None, seg=12):
    """Outline (in local x/z) of a round-headed opening: list of (x, z)."""
    r = width / 2
    rise = r if rise is None else rise
    pts = [(-r, 0)]
    for i in range(seg + 1):
        a = math.pi - math.pi * i / seg
        pts.append((r * math.cos(a), spring + rise * math.sin(a)))
    pts.append((r, 0))
    return pts


def add_arch(b_stone, b_dark, center, width, spring, axis="y", facing=1, depth=0.5, vous=0.55, n_vous=11,
             jamb=0.45, recess=True):
    """Arch on a wall face. Wall face plane is at `center`; axis = wall normal axis ('y' or 'x');
    facing = +1/-1 direction the face looks. Voussoir blocks + jamb blocks (b_stone), dark opening (b_dark)."""
    cx, cy, cz = center
    r = width / 2

    def P(u, z, d=0.0):  # local (u along wall, z up, d out of wall) -> world
        if axis == "y":
            return (cx + u, cy + facing * d, cz + z)
        return (cx + facing * d, cy + u, cz + z)

    rot_axis = (0, 0, 0) if axis == "y" else (0, 0, 90)
    # dark opening (flat shape, slightly in front of the wall face)
    if recess:
        prof = arch_profile(width, spring)
        bm = b_dark.bm
        vs = [bm.verts.new(P(u, z, 0.03)) for u, z in prof]
        f = bm.faces.new(vs if facing * (1 if axis == "y" else -1) < 0 else list(reversed(vs)))
    # voussoirs
    for i in range(n_vous):
        a = math.pi * (i + 0.5) / n_vous
        rm = r + vous / 2
        u = -rm * math.cos(a)
        z = spring + rm * math.sin(a)
        ang = math.degrees(a) - 90
        L = math.pi * rm / n_vous * 0.94
        size = (L, depth, vous) if axis == "y" else (depth, L, vous)
        rot = (0, ang, 0) if axis == "y" else (-ang, 0, 0)
        b_stone.box(P(u, z, depth * 0.25), size, rot=rot, bevel=0.03)
    # jambs (alternating long/short blocks)
    h = 0.0
    k = 0
    while h < spring - 0.05:
        bh = min(0.55, spring - h)
        w = jamb * (1.25 if k % 2 == 0 else 0.9)
        for s in (-1, 1):
            u = s * (r + w / 2)
            size = (w, depth, bh * 0.96) if axis == "y" else (depth, w, bh * 0.96)
            b_stone.box(P(u, h + bh / 2, depth * 0.25), size, bevel=0.03)
        h += bh
        k += 1


# --------------------------------------------------------------------------- material overlays
def _emission_input(m):
    nt = m.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    link = em.inputs["Color"].links[0]
    return nt, em, link.from_socket


def _diffuse(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_DIFFUSE")


def _mix(nt, blend, a, b, fac=1.0):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = blend
    if isinstance(fac, (int, float)):
        mx.inputs["Factor"].default_value = fac
    else:
        nt.links.new(fac, mx.inputs["Factor"])
    for sock, v in (("A", a), ("B", b)):
        if isinstance(v, tuple):
            mx.inputs[sock].default_value = (*v, 1) if len(v) == 3 else v
        else:
            nt.links.new(v, mx.inputs[sock])
    return mx.outputs["Result"]


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _maprange(nt, v, f0, f1, t0=0.0, t1=1.0):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.inputs["From Min"].default_value = f0
    n.inputs["From Max"].default_value = f1
    n.inputs["To Min"].default_value = t0
    n.inputs["To Max"].default_value = t1
    nt.links.new(v, n.inputs["Value"])
    return n.outputs["Result"]


def _wall_uv(nt):
    """Box-projected world coordinates: (along-wall, up) for vertical faces, (x, y) for horizontal ones."""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    sn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sp.inputs[0])
    nt.links.new(geo.outputs["Normal"], sn.inputs[0])
    ax = _math(nt, "ABSOLUTE", sn.outputs["X"])
    ay = _math(nt, "ABSOLUTE", sn.outputs["Y"])
    az = _math(nt, "ABSOLUTE", sn.outputs["Z"])
    wx = _math(nt, "GREATER_THAN", ay, ax)          # 1 when face looks along y (wall runs along x)
    wz = _math(nt, "GREATER_THAN", az, 0.7)
    u_v = _mix_val(nt, wx, sp.outputs["Y"], sp.outputs["X"])
    u = _mix_val(nt, wz, u_v, sp.outputs["X"])
    v = _mix_val(nt, wz, sp.outputs["Z"], sp.outputs["Y"])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u, cmb.inputs[0])
    nt.links.new(v, cmb.inputs[1])
    return cmb.outputs[0], sp.outputs["Z"]


def _mix_val(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "FLOAT"
    nt.links.new(fac, n.inputs["Factor"])
    nt.links.new(a, n.inputs["A"])
    nt.links.new(b, n.inputs["B"])
    return n.outputs["Result"]


def masonry(m, brick_w=0.62, row_h=0.32, mortar=0.022, mortar_col=(0.30, 0.33, 0.40), var=0.22,
            damp_h=1.6, bump=0.35, streaks=True):
    """Painted ashlar masonry over a toon material: per-block tone variation, dark mortar lines
    (wobbly, hand-drawn), mortar bump into the lighting, damp darkening near the ground and rain streaks."""
    nt, em, col = _emission_input(m)
    uv, z = _wall_uv(nt)
    # wobble the joints a little so they look hand drawn
    wn = nt.nodes.new("ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 1.6
    wn.inputs["Detail"].default_value = 2.0
    nt.links.new(uv, wn.inputs["Vector"])
    off = nt.nodes.new("ShaderNodeVectorMath")
    off.operation = "MULTIPLY_ADD"
    nt.links.new(wn.outputs["Color"], off.inputs[0])
    off.inputs[1].default_value = (0.05, 0.03, 0.0)
    nt.links.new(uv, off.inputs[2])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = mortar
    br.inputs["Mortar Smooth"].default_value = 0.25
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = brick_w
    br.inputs["Row Height"].default_value = row_h
    br.inputs["Color1"].default_value = (0.86, 0.87, 0.9, 1)
    br.inputs["Color2"].default_value = (0.86 * (1 - var), 0.87 * (1 - var * 0.9), 0.9 * (1 - var * 0.7), 1)
    br.inputs["Mortar"].default_value = (*mortar_col, 1)
    nt.links.new(off.outputs[0], br.inputs["Vector"])
    out = _mix(nt, "MULTIPLY", col, br.outputs["Color"], 1.0)
    # damp band at the foot of the walls
    damp = _maprange(nt, z, damp_h, 0.0, 0.0, 0.45)
    out = _mix(nt, "MULTIPLY", out, (0.55, 0.6, 0.68), damp)
    if streaks:
        # vertical rain streaks (noise stretched in z)
        tc = nt.nodes.new("ShaderNodeNewGeometry")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (3.0, 3.0, 0.12)
        nt.links.new(tc.outputs["Position"], mp.inputs["Vector"])
        sn = nt.nodes.new("ShaderNodeTexNoise")
        sn.inputs["Scale"].default_value = 2.5
        sn.inputs["Detail"].default_value = 3.0
        nt.links.new(mp.outputs[0], sn.inputs["Vector"])
        sm = _maprange(nt, sn.outputs["Fac"], 0.55, 0.75, 0.0, 0.28)
        out = _mix(nt, "MULTIPLY", out, (0.6, 0.64, 0.72), sm)
    nt.links.new(out, em.inputs["Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.05
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], _diffuse(m).inputs["Normal"])
    return m


def planks(m, width=0.22, axis="X", var=0.18, gap_col=(0.35, 0.3, 0.3), bump=0.25):
    """Painted wood planks + grain over a toon material (object space)."""
    nt, em, col = _emission_input(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # brick texture used as planks: long bricks, rows = plank width
    if axis == "X":
        mp.inputs["Rotation"].default_value = (0, 0, 0)
    else:
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(90))
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.37
    br.inputs["Brick Width"].default_value = 2.4
    br.inputs["Row Height"].default_value = width
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Mortar Smooth"].default_value = 0.1
    br.inputs["Color1"].default_value = (1, 1, 1, 1)
    br.inputs["Color2"].default_value = (1 - var, 1 - var * 1.1, 1 - var * 1.3, 1)
    br.inputs["Mortar"].default_value = (*gap_col, 1)
    nt.links.new(mp.outputs[0], br.inputs["Vector"])
    # grain
    gm = nt.nodes.new("ShaderNodeMapping")
    gm.inputs["Scale"].default_value = (0.25, 12.0, 1.0) if axis == "X" else (12.0, 0.25, 1.0)
    nt.links.new(tc.outputs["Object"], gm.inputs["Vector"])
    gn = nt.nodes.new("ShaderNodeTexNoise")
    gn.inputs["Scale"].default_value = 3.0
    gn.inputs["Detail"].default_value = 4.0
    nt.links.new(gm.outputs[0], gn.inputs["Vector"])
    g = _maprange(nt, gn.outputs["Fac"], 0.35, 0.7, 0.0, 0.25)
    out = _mix(nt, "MULTIPLY", col, br.outputs["Color"], 1.0)
    out = _mix(nt, "MULTIPLY", out, (0.7, 0.62, 0.55), g)
    nt.links.new(out, em.inputs["Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], _diffuse(m).inputs["Normal"])
    return m


def cobbles(m, scale=3.6, gap_col=(0.22, 0.24, 0.3), puddle_col=(0.10, 0.12, 0.16), puddle_amt=0.75,
            gloss=0.1, sky_col=(0.11, 0.13, 0.17)):
    """Wet cobblestones: voronoi stones with dark wet joints, per-stone tone, painted puddles that
    reflect the sky (screen-space glossy added to the painted emission)."""
    nt, em, col = _emission_input(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.35, 1.0)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = scale
    vo.inputs["Randomness"].default_value = 0.85
    nt.links.new(mp.outputs[0], vo.inputs["Vector"])
    vc = nt.nodes.new("ShaderNodeTexVoronoi")
    vc.inputs["Scale"].default_value = scale
    vc.inputs["Randomness"].default_value = 0.85
    nt.links.new(mp.outputs[0], vc.inputs["Vector"])
    edge = _maprange(nt, vo.outputs["Distance"], 0.02, 0.09, 1.0, 0.0)       # 1 in the joints
    # per-stone tone
    tone = nt.nodes.new("ShaderNodeValToRGB")
    tone.color_ramp.elements[0].color = (0.72, 0.74, 0.8, 1)
    tone.color_ramp.elements[1].color = (1.12, 1.1, 1.08, 1)
    nt.links.new(vc.outputs["Color"], tone.inputs[0])
    out = _mix(nt, "MULTIPLY", col, tone.outputs["Color"], 1.0)
    out = _mix(nt, "MULTIPLY", out, gap_col, edge)
    # puddles: low-frequency noise threshold
    pn = nt.nodes.new("ShaderNodeTexNoise")
    pn.inputs["Scale"].default_value = 0.09
    pn.inputs["Detail"].default_value = 4.0
    pn.inputs["Roughness"].default_value = 0.6
    nt.links.new(geo.outputs["Position"], pn.inputs["Vector"])
    pud = _maprange(nt, pn.outputs["Fac"], 0.56, 0.6, 0.0, puddle_amt)
    out = _mix(nt, "MIX", out, puddle_col, pud)
    nt.links.new(out, em.inputs["Color"])
    # bump stones into the painted lighting
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.3
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], _diffuse(m).inputs["Normal"])
    # wet gloss: glossy shader added on top (strong in puddles, weak on stones)
    if gloss:
        out_node = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Roughness"].default_value = 0.08
        gl.inputs["Color"].default_value = (*sky_col, 1)
        g_amt = _math(nt, "ADD", _math(nt, "MULTIPLY", pud, 0.7 / max(puddle_amt, 0.01)),
                      _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, edge), gloss))
        g_amt = _math(nt, "MINIMUM", g_amt, 1.0)
        gb = nt.nodes.new("ShaderNodeBump")
        gb.inputs["Strength"].default_value = 0.25
        nt.links.new(vo.outputs["Distance"], gb.inputs["Height"])
        nt.links.new(gb.outputs["Normal"], gl.inputs["Normal"])
        mixs = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(g_amt, mixs.inputs[0])
        nt.links.new(em.outputs[0], mixs.inputs[1])
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(em.outputs[0], add.inputs[0])
        nt.links.new(gl.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], mixs.inputs[2])
        nt.links.new(mixs.outputs[0], out_node.inputs[0])
    return m


def trim(m, mask_fn, tint):
    """Multiply a toon material by `tint` where mask_fn(nt) -> float socket is 1 (gold trims etc.)."""
    nt, em, col = _emission_input(m)
    mask = mask_fn(nt)
    out = _mix(nt, "MULTIPLY", col, tint, mask)
    nt.links.new(out, em.inputs["Color"])
    return m


def banner_mask(nt, border=0.08, emblem=True):
    """Gold border + simple original emblem (a ring over a vertical bar) on Generated/UV coordinates."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    u, v = sp.outputs["X"], sp.outputs["Y"]
    du = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, 0.5))
    bord = _math(nt, "GREATER_THAN", du, 0.5 - border)
    inner = _math(nt, "LESS_THAN", du, 0.5 - border * 1.6)
    bord2 = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", du, 0.5 - border * 2.2), inner)
    mask = _math(nt, "MAXIMUM", bord, bord2)
    if emblem:
        # original device: a three-pointed crown chevron over a lozenge
        cu = _math(nt, "SUBTRACT", u, 0.5)
        acu = _math(nt, "ABSOLUTE", cu)
        # lozenge |u-0.5|*1.6 + |v-0.48| < 0.11, hollow
        lz = _math(nt, "ADD", _math(nt, "MULTIPLY", acu, 1.6), _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", v, 0.48)))
        loz = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", lz, 0.13), _math(nt, "GREATER_THAN", lz, 0.08))
        # crown: band v in [0.62,0.66], |u-.5|<0.22, plus three teeth up to 0.74
        band = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", acu, 0.22),
                     _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", v, 0.62), _math(nt, "LESS_THAN", v, 0.66)))
        tooth_u = _math(nt, "MINIMUM", acu, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", acu, 0.19)))
        th = _math(nt, "SUBTRACT", 0.76, _math(nt, "MULTIPLY", tooth_u, 2.2))
        teeth = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", acu, 0.22),
                      _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", v, 0.65), _math(nt, "LESS_THAN", v, th)))
        mask = _math(nt, "MAXIMUM", mask, _math(nt, "MAXIMUM", loz, _math(nt, "MAXIMUM", band, teeth)))
    # bottom fringe band
    bottom = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", v, 0.11), _math(nt, "GREATER_THAN", v, 0.07))
    return _math(nt, "MAXIMUM", mask, bottom)


def fog_mat(name, color, alpha, height_fade=True, noise=True, strength=1.0):
    """Soft fog card: alpha thick at the bottom, thin at the top, broken by slow noise."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    a = alpha
    if height_fade:
        g = _maprange(nt, sp.outputs["Y"], 0.0, 1.0, 1.0, 0.0)
        g = _math(nt, "POWER", g, 1.6)
        # soft side edges
        du = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", sp.outputs["X"], 0.5))
        side = _maprange(nt, du, 0.5, 0.38, 0.0, 1.0)
        g = _math(nt, "MULTIPLY", g, side)
        a = _math(nt, "MULTIPLY", g, alpha)
    if noise:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 3.0
        nz.inputs["Detail"].default_value = 3.0
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 3.0, 1.0)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        nm = _maprange(nt, nz.outputs["Fac"], 0.3, 0.7, 0.45, 1.25)
        a = _math(nt, "MULTIPLY", a, nm) if not isinstance(a, float) else _math(nt, "MULTIPLY", nm, a)
    if isinstance(a, float):
        mix.inputs[0].default_value = a
    else:
        nt.links.new(_math(nt, "MINIMUM", a, 1.0), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _blended(m)
    return m


def _blended(m):
    for attr, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        if hasattr(m, attr):
            try:
                setattr(m, attr, v)
            except Exception:
                pass
    for attr in ("use_transparency_overlap",):
        if hasattr(m, attr):
            setattr(m, attr, True)
    if hasattr(m, "use_backface_culling"):
        m.use_backface_culling = False
    if hasattr(m, "shadow_method"):
        m.shadow_method = "NONE"


def alpha_flat(name, color, alpha, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    # fade towards both ends of the streak (v)
    dv = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", sp.outputs["Y"], 0.5))
    a = _maprange(nt, dv, 0.5, 0.1, 0.0, alpha)
    nt.links.new(a, mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _blended(m)
    return m


def uv_plane(name, coll, mat, loc, size, rot=(90, 0, 0)):
    """Plane with 0..1 UVs, size=(w, h) in its local x/y, rotated (default: standing up, facing -Y)."""
    me = bpy.data.meshes.new(name)
    w, h = size
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def cloth_banner(name, coll, mat, top_center, width, length, facing="-y", sway=0.06, seed=0, subdiv=(6, 14)):
    """Hanging cloth: subdivided strip with gentle folds and a pointed/swallow tail, UVs 0..1."""
    rnd = random.Random(seed)
    nu, nv = subdiv
    verts, faces, uvs = [], [], []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            x = (u - 0.5) * width
            z = -v * length
            # swallow tail at the bottom
            if j == nv:
                z += length * 0.08 * (1 - abs(u - 0.5) * 2)
            fold = math.sin(u * math.pi * max(3, round(width / 0.7)) + seed) * 0.05 * min(width, 1.8) + math.sin(v * 3.0 + seed) * sway * v
            verts.append((x, fold, z))
            uvs.append((u, 1 - v))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.location = top_center
    rz = {"-y": 0, "y": 180, "x": 90, "-x": -90}[facing]
    o.rotation_euler = (0, 0, math.radians(rz))
    return o


# --------------------------------------------------------------------------- lights / animation
def fcurves_of(idblock):
    ad = idblock.animation_data
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        pass
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def flicker_light(name, coll, loc, energy, color=(1.0, 0.55, 0.22), radius=0.12, seed=0, amount=0.3, shadow=True):
    ld = bpy.data.lights.new(name, "POINT")
    ld.use_shadow = shadow
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    for attr, v in (("use_soft_falloff", True),):
        if hasattr(ld, attr):
            setattr(ld, attr, v)
    o = bpy.data.objects.new(name, ld)
    coll.objects.link(o)
    o.location = loc
    # flicker: one key + noise modifier (works without python drivers / auto-exec)
    ld.keyframe_insert("energy", frame=1)
    for fc in fcurves_of(ld):
        if fc.data_path == "energy":
            mod = fc.modifiers.new("NOISE")
            mod.scale = 2.5
            mod.strength = energy * amount
            mod.phase = seed * 7.31
            mod.depth = 1
    return o


def camera(name, coll, lens, loc, look, fstop=None, focus_dist=None, sensor=36.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.clip_start = 0.1
    cd.clip_end = 400
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus_dist or (Vector(look) - Vector(loc)).length
    c = bpy.data.objects.new(name, cd)
    coll.objects.link(c)
    c.location = loc
    d = Vector(look) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return c


def stone_mat(name, base_hex="#596673", shadow_hex="#202932", **kw):
    base = srgb(base_hex)
    sh = srgb(shadow_hex)
    m = toon(name, base, sh, rim=(0.75, 0.82, 0.95), rim_amt=0.12, paint=0.22)
    return masonry(m, **kw)


def ink_exclude_setup(sc, exclude_coll):
    """Pre-create the Freestyle lineset so setup_look() reuses it but skips fog/rain/ground cards."""
    vl = sc.view_layers[0]
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Ink")
    ls.select_by_collection = True
    ls.collection = exclude_coll
    ls.collection_negation = "EXCLUSIVE"
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("InkStyle")
    st = ls.linestyle
    # depth-aware ink: setup_look() only sets the base colour, these modifiers override it by distance:
    # warm studio ink up close (characters), cool blue-black on mid-ground stone, fading into the fog far away.
    if not any(m.name == "EnvInkDepth" for m in st.color_modifiers):
        cm = st.color_modifiers.new("EnvInkDepth", "DISTANCE_FROM_CAMERA")
        cm.blend = "MIX"
        cm.influence = 1.0
        cm.range_min, cm.range_max = 0.0, 70.0
        cr = cm.color_ramp
        cr.elements[0].position = 0.0
        cr.elements[0].color = (0.10, 0.04, 0.03, 1)
        cr.elements[1].position = 1.0
        cr.elements[1].color = (0.16, 0.18, 0.22, 1)
        e = cr.elements.new(0.08)
        e.color = (0.05, 0.055, 0.075, 1)
        e = cr.elements.new(0.35)
        e.color = (0.07, 0.08, 0.11, 1)
    if not any(m.name == "EnvInkThin" for m in st.thickness_modifiers):
        tm = st.thickness_modifiers.new("EnvInkThin", "DISTANCE_FROM_CAMERA")
        tm.blend = "MULTIPLY"
        tm.range_min, tm.range_max = 5.0, 60.0
        tm.value_min, tm.value_max = 1.0, 0.45
        tm.mapping = "LINEAR"
    return ls
