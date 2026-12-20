"""FILM_004 set kit: linear mesh batches, textured stylised-PBR materials, architecture builders, prop/crowd import.

True-3D stylised look (director 2026-12-20): no painterly post filter. Materials are Principled BSDF fed by CC0
Poly Haven scans (box-projected in world space, so batches need no UVs), pushed toward a hand-crafted feature look:
simplified colour masses (large soft colour breakup), warm/cool hue drift, ground grime and rain streaks.
Ideas reused from FILM_003_THE_SHADOW_MARKET/03_Sets/lower_market.py (Batch/Bank, crowd pose variants, cameras).
"""
import os, math, random
import bpy
from mathutils import Vector, Matrix

R = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
TEX = os.path.join(HERE, "tex")
PROPS = os.path.join(HERE, "props")
PROPS_T = os.path.join(HERE, "props_tracked")
DL = os.path.join(HERE, "assets_dl")
CHARS = os.path.join(FILM, "02_Characters", "final")


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


# ============================================================ mesh batch
class Batch:
    _CV = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
    _CF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

    def __init__(self):
        self.v = []; self.f = []; self.xf = Matrix()

    @staticmethod
    def mat(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        r = Matrix.Rotation(R(rot[2]), 4, "Z") @ Matrix.Rotation(R(rot[1]), 4, "Y") @ Matrix.Rotation(R(rot[0]), 4, "X")
        return Matrix.Translation(loc) @ r @ Matrix.Diagonal((*scale, 1))

    def add(self, verts, faces):
        o = len(self.v)
        self.v.extend(tuple(self.xf @ Vector(p)) for p in verts)
        self.f.extend(tuple(i + o for i in fc) for fc in faces)

    def box(self, loc, size, rot=(0, 0, 0)):
        m = self.mat(loc, rot, size)
        self.add([m @ Vector(c) for c in self._CV], self._CF)

    def box2(self, lo, hi):
        lo, hi = Vector(lo), Vector(hi)
        self.box((lo + hi) / 2, tuple(abs(x) for x in (hi - lo)))

    def taper(self, loc, sx0, sy0, sx1, sy1, h, rot=0):
        """box whose top is scaled (battered walls, pyramidal roofs, plinths)"""
        m = self.mat(loc, (0, 0, rot))
        vs = [(-sx0 / 2, -sy0 / 2, 0), (sx0 / 2, -sy0 / 2, 0), (sx0 / 2, sy0 / 2, 0), (-sx0 / 2, sy0 / 2, 0),
              (-sx1 / 2, -sy1 / 2, h), (sx1 / 2, -sy1 / 2, h), (sx1 / 2, sy1 / 2, h), (-sx1 / 2, sy1 / 2, h)]
        self.add([m @ Vector(p) for p in vs], self._CF)

    def cyl(self, loc, radius, depth, rot=(0, 0, 0), seg=12, r2=None, cap=True):
        r2 = radius if r2 is None else r2; m = self.mat(loc, rot); vs = []
        for rr, z in ((radius, -depth / 2), (r2, depth / 2)):
            for k in range(seg):
                a = 2 * math.pi * k / seg
                vs.append(m @ Vector((rr * math.cos(a), rr * math.sin(a), z)))
        fs = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
        if cap: fs += [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))]
        self.add(vs, fs)

    def sphere(self, loc, radius, scale=(1, 1, 1), seg=12, rings=8, rot=(0, 0, 0), jitter=0.0, rnd=None):
        m = self.mat(loc, rot, scale)
        J = (lambda: rnd.uniform(-jitter, jitter)) if (jitter and rnd) else (lambda: 0.0)
        vs = [m @ Vector((0, 0, -radius)), m @ Vector((0, 0, radius))]
        for r in range(1, rings):
            ph = -math.pi / 2 + math.pi * r / rings
            for k in range(seg):
                a = 2 * math.pi * k / seg; rr = radius * (1 + J())
                vs.append(m @ Vector((rr * math.cos(ph) * math.cos(a), rr * math.cos(ph) * math.sin(a), rr * math.sin(ph))))
        ring = lambda r, k: 2 + (r - 1) * seg + (k % seg)
        fs = []
        for k in range(seg):
            fs.append((0, ring(1, k + 1), ring(1, k))); fs.append((1, ring(rings - 1, k), ring(rings - 1, k + 1)))
        for r in range(1, rings - 1):
            for k in range(seg):
                fs.append((ring(r, k), ring(r, k + 1), ring(r + 1, k + 1), ring(r + 1, k)))
        self.add(vs, fs)

    def seg(self, a, b, t, t2=None):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        if L < 1e-6: return
        q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation((a + b) / 2) @ q @ Matrix.Diagonal((t, t2 or t, L, 1))
        self.add([m @ Vector(c) for c in self._CV], self._CF)

    def poly_prism(self, pts2d, z0, z1, m=None):
        """extrude a 2D polygon (x,y) from z0 to z1 (convex or simple; ngon caps)"""
        m = m or Matrix(); n = len(pts2d)
        vs = [m @ Vector((x, y, z0)) for x, y in pts2d] + [m @ Vector((x, y, z1)) for x, y in pts2d]
        fs = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        fs += [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        self.add(vs, fs)

    def finish(self, name, mat, coll, smooth=False):
        if not self.v: return None
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.validate(); me.update()
        if isinstance(mat, (list, tuple)):
            for mm in mat: me.materials.append(mm)
        else:
            me.materials.append(mat)
        if smooth:
            for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(name, me); coll.objects.link(o)
        return o


class Bank(dict):
    """one Batch per material key; .xf sets a local frame for every batch at once"""
    def __missing__(self, k):
        b = Batch(); b.xf = self.get("__xf__", Matrix()); self[k] = b; return b

    def frame(self, m):
        dict.__setitem__(self, "__xf__", m)
        for k, b in self.items():
            if k != "__xf__": b.xf = m

    def finish(self, M, coll, prefix):
        out = []
        for k, b in list(self.items()):
            if k == "__xf__": continue
            o = b.finish(f"{prefix}_{k}", M[k], coll, smooth=k in SMOOTH)
            if o: out.append(o)
        return out


SMOOTH = {"crumb", "rope", "foliage", "foliage_far", "bark", "mountain", "canopy", "canopy2", "fabric_red", "fabric_cream", "fabric_blue", "sack", "bread", "puddle"}


# ============================================================ materials
def _img(nt, path, scale, colour=True, blend=0.25):
    if not os.path.exists(path): return None
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    if not colour: t.image.colorspace_settings.name = "Non-Color"
    t.projection = "BOX"; t.projection_blend = blend
    nt.links.new(mp.outputs[0], t.inputs["Vector"])
    return t


def _noise(nt, scale, detail=2.0, coord="Object", dist=0.0, stretch=None):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail; n.inputs["Distortion"].default_value = dist
    src = tc.outputs[coord]
    if stretch:
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
        nt.links.new(src, mp.inputs["Vector"]); src = mp.outputs[0]
    nt.links.new(src, n.inputs["Vector"])
    return n


def _mix(nt, fac, a, b, blend="MIX"):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = blend; m.clamp_result = True
    if isinstance(fac, (int, float)): m.inputs["Factor"].default_value = fac
    else: nt.links.new(fac, m.inputs["Factor"])
    for sock, v in (("A", a), ("B", b)):
        if isinstance(v, tuple): m.inputs[sock].default_value = (*v[:3], 1)
        else: nt.links.new(v, m.inputs[sock])
    return m.outputs["Result"]


def _ramp(nt, src, p0, p1, c0=(0, 0, 0), c1=(1, 1, 1)):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = p0; e[0].color = (*c0, 1); e[1].position = p1; e[1].color = (*c1, 1)
    nt.links.new(src, r.inputs[0]); return r.outputs["Color"]


def pbr(name, tex=None, scale=0.5, tint=None, tint_amt=0.0, rough=None, rough_add=0.0, bump=0.6, var=0.18,
        var_col=None, grime=0.35, streaks=0.0, sat=1.0, val=1.0, metal=0.0, spec=0.35, color=None, emit=None):
    """scanned texture (or flat colour) -> stylised PBR: big soft colour breakup + ground grime + rain streaks."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; L = nt.links
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = spec
    bs.inputs["Metallic"].default_value = metal
    base = None
    if tex:
        t = _img(nt, os.path.join(TEX, f"{tex}_diff.jpg"), scale)
        if t:
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
            L.new(t.outputs["Color"], hs.inputs["Color"]); base = hs.outputs["Color"]
        tr = _img(nt, os.path.join(TEX, f"{tex}_rough.jpg"), scale, colour=False)
        if tr and rough is None:
            mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "ADD"; mr.use_clamp = True
            mr.inputs[1].default_value = rough_add
            L.new(tr.outputs["Color"], mr.inputs[0]); L.new(mr.outputs[0], bs.inputs["Roughness"])
        tn = _img(nt, os.path.join(TEX, f"{tex}_nor.jpg"), scale, colour=False)
        if tn and bump > 0:
            nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
            L.new(tn.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs[0], bs.inputs["Normal"])
    if base is None:
        c = color or (0.5, 0.5, 0.5)
        base = _mix(nt, 0.0, c, c)
    if tint:
        base = _mix(nt, tint_amt, base, tint, "MULTIPLY" if tint_amt > 0.99 else "MIX")
    if color and tex:
        base = _mix(nt, 1.0, base, color, "MULTIPLY")
    # big painterly-free colour masses: warm/cool drift across the surface (hand-crafted feel, not a filter)
    if var > 0:
        n = _noise(nt, 0.08, 3.0, dist=0.6)
        vc = var_col or (1.08, 0.97, 0.86)
        warm = _mix(nt, 1.0, base, vc, "MULTIPLY")
        cool = _mix(nt, 1.0, base, (0.86, 0.92, 1.0), "MULTIPLY")
        f = _ramp(nt, n.outputs["Fac"], 0.35, 0.65)
        shifted = _mix(nt, f, cool, warm)
        base = _mix(nt, var * 2.5, base, shifted)
        n2 = _noise(nt, 0.6, 4.0, dist=1.2)
        dark = _ramp(nt, n2.outputs["Fac"], 0.45, 0.75, (0.78, 0.76, 0.74), (1, 1, 1))
        base = _mix(nt, var * 2.0, base, dark, "MULTIPLY")
    if grime > 0:   # darker, warmer near the ground (splash + dirt)
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        L.new(tc.outputs["Object"], sep.inputs[0])
        nz = _noise(nt, 1.5, 3.0)
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 0.8
        L.new(nz.outputs["Fac"], add.inputs[0]); L.new(sep.outputs["Z"], add.inputs[2])
        g = _ramp(nt, add.outputs[0], 0.4, 1.9, (0.45, 0.4, 0.34), (1, 1, 1))
        base = _mix(nt, grime, base, g, "MULTIPLY")
    if streaks > 0:   # rain streaks: noise stretched along Z
        ns = _noise(nt, 0.9, 4.0, stretch=(1.0, 1.0, 0.04))
        s = _ramp(nt, ns.outputs["Fac"], 0.5, 0.72, (1, 1, 1), (0.62, 0.62, 0.6))
        base = _mix(nt, streaks, base, s, "MULTIPLY")
    L.new(base, bs.inputs["Base Color"])
    if rough is not None: bs.inputs["Roughness"].default_value = rough
    if emit:
        bs.inputs["Emission Color"].default_value = (*emit[0], 1); bs.inputs["Emission Strength"].default_value = emit[1]
    m.diffuse_color = (*(color or (0.6, 0.55, 0.5)), 1)
    return m


def fabric(name, color, rough=0.85, stripes=None, sheen=0.4):
    """woven cloth: flat colour, soft fold-dark breakup, optional stripes (awnings, banners)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = rough
    try: bs.inputs["Sheen Weight"].default_value = sheen
    except Exception: pass
    base = _mix(nt, 0.0, color, color)
    if stripes:
        tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"; w.bands_direction = stripes[2]; w.inputs["Scale"].default_value = stripes[1]
        w.wave_profile = "SAW"
        L.new(tc.outputs["Object"], w.inputs["Vector"])
        sq = _ramp(nt, w.outputs["Fac"], 0.5, 0.53)
        base = _mix(nt, sq, base, stripes[0])
    n = _noise(nt, 3.0, 3.0, dist=0.5)
    d = _ramp(nt, n.outputs["Fac"], 0.3, 0.7, (0.75, 0.73, 0.72), (1.05, 1.03, 1.0))
    base = _mix(nt, 1.0, base, d, "MULTIPLY")
    L.new(base, bs.inputs["Base Color"])
    m.diffuse_color = (*color, 1)
    return m


def leaves(name, dark, light):
    """canopy masses: leaf-cluster bump (voronoi), sun-side lightening, dark gaps - reads as foliage, not blobs"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.75
    bs.inputs["Specular IOR Level"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1.6
    L.new(tc.outputs["Object"], vo.inputs["Vector"])
    vo2 = nt.nodes.new("ShaderNodeTexVoronoi"); vo2.inputs["Scale"].default_value = 7.0
    L.new(tc.outputs["Object"], vo2.inputs["Vector"])
    n = _noise(nt, 0.25, 3.0, dist=0.8)
    c = _mix(nt, _ramp(nt, n.outputs["Fac"], 0.35, 0.7), dark, light)
    gaps = _ramp(nt, vo.outputs["Distance"], 0.25, 0.6, (1, 1, 1), (0.45, 0.45, 0.4))
    c = _mix(nt, 1.0, c, gaps, "MULTIPLY")
    L.new(c, bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.6
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.35
    L.new(vo2.outputs["Distance"], ad.inputs[0]); L.new(vo.outputs["Distance"], ad.inputs[2])
    L.new(ad.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], bs.inputs["Normal"])
    try: bs.inputs["Subsurface Weight"].default_value = 0.0
    except Exception: pass
    m.diffuse_color = (*dark, 1)
    return m


def crust(name):
    """baked crust: golden top, darker flanks, floury pale patches, pitted bump"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord"); nrm = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], nrm.inputs[0])
    top = _ramp(nt, nrm.outputs["Z"], 0.0, 0.9, srgb("#6e3c18"), srgb("#c98a42"))
    n = _noise(nt, 140.0, 3.0, dist=0.3)
    flour = _ramp(nt, n.outputs["Fac"], 0.7, 0.8)
    c = _mix(nt, flour, top, srgb("#d9c39a"))
    L.new(c, bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.004
    n2 = _noise(nt, 90.0, 3.0); L.new(n2.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], bs.inputs["Normal"])
    m.diffuse_color = (0.6, 0.35, 0.15, 1)
    return m


def materials():
    M = {}
    # --- masonry: weathered pale limestone (warm), ashlar trim slightly lighter, dark plinth stone
    M["wall"] = pbr("Limestone_Wall", "large_sandstone_blocks", 0.09, tint=srgb("#d9ccb0"), tint_amt=0.35, sat=0.55, val=1.05,
                    grime=0.45, streaks=0.55, var=0.22, bump=0.9)
    M["ashlar"] = pbr("Limestone_Ashlar", "white_sandstone_blocks_02", 0.35, tint=srgb("#e2d6bd"), tint_amt=0.3, sat=0.5,
                      grime=0.35, streaks=0.4, var=0.18, bump=0.8)
    M["trim"] = pbr("Limestone_Trim", "castle_wall_slates", 0.5, tint=srgb("#e8dcc2"), tint_amt=0.55, sat=0.4, val=1.1,
                    grime=0.25, streaks=0.25, var=0.12, bump=0.5)
    M["stone_dark"] = pbr("Stone_Plinth", "stone_wall_04", 0.45, tint=srgb("#8f8576"), tint_amt=0.35, sat=0.5, val=0.85,
                          grime=0.5, var=0.15, bump=0.9)
    M["plaster"] = pbr("Plaster_Cream", "white_plaster_rough_01", 0.35, tint=srgb("#e3cfa6"), tint_amt=0.7, sat=0.8,
                       grime=0.5, streaks=0.35, var=0.25, bump=0.5)
    M["plaster2"] = pbr("Plaster_Ochre", "worn_plaster_wall", 0.3, tint=srgb("#c99a5e"), tint_amt=0.75, sat=0.9,
                        grime=0.5, streaks=0.35, var=0.25, bump=0.6)
    M["plaster3"] = pbr("Plaster_Rose", "worn_mossy_plasterwall", 0.3, tint=srgb("#c48e78"), tint_amt=0.75, sat=0.7,
                        grime=0.5, streaks=0.3, var=0.22, bump=0.5)
    M["roof"] = pbr("Roof_DarkTile", "grey_roof_tiles_02", 0.3, tint=srgb("#2f2c2b"), tint_amt=0.78, sat=0.5, val=0.6,
                    grime=0.0, var=0.25, var_col=(1.1, 0.95, 0.85), bump=1.4, rough_add=0.3, spec=0.2)
    M["roof2"] = pbr("Roof_Slate", "roof_slates_02", 0.35, tint=srgb("#3a3532"), tint_amt=0.55, sat=0.5, val=0.58,
                     grime=0.0, var=0.25, bump=1.4, rough_add=0.3, spec=0.2)
    M["timber"] = pbr("Timber_Dark", "weathered_planks", 0.6, tint=srgb("#4a3424"), tint_amt=0.55, sat=0.8, val=0.8,
                      grime=0.2, var=0.15, bump=0.6)
    M["wood"] = pbr("Wood_Planks", "oak_wood_planks", 0.7, tint=srgb("#8a6a4a"), tint_amt=0.35, sat=0.8, grime=0.25,
                    var=0.15, bump=0.5)
    M["wood_red"] = pbr("Wood_MutedRed", "brown_planks_05", 0.7, tint=srgb("#7c3a2c"), tint_amt=0.65, sat=0.8,
                        grime=0.25, var=0.18, bump=0.5)
    M["iron"] = pbr("Iron_Rust", "rusty_metal_02", 0.8, tint=srgb("#3a3430"), tint_amt=0.55, sat=0.6, metal=0.6,
                    rough_add=0.15, grime=0.0, var=0.1, bump=0.5)
    M["bronze"] = pbr("Bronze", None, color=srgb("#8a6a3a"), rough=0.38, metal=0.9, var=0.25, var_col=(0.8, 1.1, 0.95),
                      grime=0.0)
    M["paving"] = None  # built by ground_material()
    M["glass"] = pbr("Window_Glass", None, color=srgb("#2a2f33"), rough=0.12, spec=0.6, var=0.3, grime=0.0)
    M["interior"] = pbr("Interior_Dark", None, color=srgb("#2a211b"), rough=0.9, var=0.3, grime=0.0)
    M["interior_warm"] = pbr("Interior_Warm", None, color=srgb("#5a3a22"), rough=0.9, var=0.3, grime=0.0,
                             emit=(srgb("#ffb066"), 0.35))
    M["shutter_teal"] = pbr("Shutter_Teal", "weathered_planks", 0.9, color=srgb("#5d7f7c"), sat=0.3, grime=0.2, var=0.2, bump=0.5)
    M["shutter_ochre"] = pbr("Shutter_Ochre", "weathered_planks", 0.9, color=srgb("#b88a46"), sat=0.3, grime=0.2, var=0.2, bump=0.5)
    M["shutter_red"] = pbr("Shutter_Oxblood", "weathered_planks", 0.9, color=srgb("#7a3328"), sat=0.3, grime=0.2, var=0.2, bump=0.5)
    M["shutter_blue"] = pbr("Shutter_SlateBlue", "weathered_planks", 0.9, color=srgb("#4f6278"), sat=0.3, grime=0.2, var=0.2, bump=0.5)
    M["fabric_red"] = fabric("Cloth_Burgundy", srgb("#6e1f22"))
    M["fabric_cream"] = fabric("Cloth_Cream", srgb("#d8c9a6"), stripes=(srgb("#9c3a2a"), 1.6, "X"))
    M["fabric_blue"] = fabric("Cloth_Indigo", srgb("#3c4a66"), stripes=(srgb("#d8c9a6"), 1.4, "Y"))
    M["fabric_ochre"] = fabric("Cloth_Ochre", srgb("#b8863a"))
    M["canvas"] = fabric("Canvas", srgb("#cfc3a2"), rough=0.9)
    M["sack"] = fabric("Burlap", srgb("#a48a62"), rough=0.95)
    M["bread"] = crust("Bread_Crust")
    M["crumb"] = pbr("Bread_Crumb", None, color=srgb("#e6cf9c"), rough=0.85, var=0.2, grime=0.0)
    M["rope"] = fabric("Rope", srgb("#8b7451"), rough=0.9)
    M["hay"] = leaves("Hay", srgb("#a8873e"), srgb("#d8bd6a"))
    M["foliage"] = leaves("Foliage", srgb("#3d5530"), srgb("#6f7f3a"))
    M["foliage_far"] = leaves("Foliage_Far", srgb("#2c4031"), srgb("#4c6440"))
    M["bark"] = pbr("Bark", "brown_mud_leaves_01", 0.4, tint=srgb("#3c3128"), tint_amt=0.6, var=0.2, grime=0.0)
    M["ground_forest"] = pbr("Forest_Ground", "forest_ground_04", 0.12, tint=srgb("#5a5a46"), tint_amt=0.3, sat=0.6,
                             val=0.8, grime=0.0, var=0.3)
    M["mountain"] = pbr("Mountain", "mossy_rock", 0.01, tint=srgb("#6f7a88"), tint_amt=0.6, sat=0.4, grime=0.0, var=0.3)
    M["black"] = pbr("Void", None, color=(0.01, 0.01, 0.01), rough=1.0, var=0.0, grime=0.0)
    M["lamp"] = pbr("LampGlow", None, color=srgb("#ffcf8a"), rough=0.5, var=0.0, grime=0.0, emit=(srgb("#ffb35a"), 6.0))
    M["puddle"] = pbr("Puddle", None, color=srgb("#3a3a3a"), rough=0.03, spec=0.7, var=0.0, grime=0.0)
    return M


def ground_material(name="Paving_Square", tex="cobblestone_large_01", scale=0.28, ruts=(), tint="#9a8a74", val=0.64):
    """worn paving with procedural puddles (low roughness, darker) and cart-rut grime lanes (world X = ruts)"""
    m = pbr(name, tex, scale, tint=srgb(tint), tint_amt=0.5, sat=0.6, val=val, grime=0.0, var=0.45, bump=1.0)
    nt = m.node_tree; L = nt.links; bs = nt.nodes["Principled BSDF"]
    base_link = bs.inputs["Base Color"].links[0].from_socket
    rough_link = bs.inputs["Roughness"].links[0].from_socket if bs.inputs["Roughness"].links else None
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    # ruts: dark lanes at |x - c| ~ 0.8 m around each rut centre line (lanes run along Y)
    lane = None
    for c in ruts:
        d = nt.nodes.new("ShaderNodeMath"); d.operation = "SUBTRACT"; d.inputs[1].default_value = c; L.new(sep.outputs["X"], d.inputs[0])
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "ABSOLUTE"; L.new(d.outputs[0], a.inputs[0])
        for off in (-0.85, 0.85):
            d2 = nt.nodes.new("ShaderNodeMath"); d2.operation = "SUBTRACT"; d2.inputs[1].default_value = abs(off)
            L.new(a.outputs[0], d2.inputs[0])
            a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "ABSOLUTE"; L.new(d2.outputs[0], a2.inputs[0])
            r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = 0.0; r.inputs[2].default_value = 0.25
            r.inputs[3].default_value = 1.0; r.inputs[4].default_value = 0.0; L.new(a2.outputs[0], r.inputs[0])
            if lane is None: lane = r.outputs[0]
            else:
                mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(lane, mx.inputs[0]); L.new(r.outputs[0], mx.inputs[1]); lane = mx.outputs[0]
    # puddles
    n = _noise(nt, 0.32, 3.0, dist=0.6)
    pud = nt.nodes.new("ShaderNodeMapRange"); pud.inputs[1].default_value = 0.66; pud.inputs[2].default_value = 0.68
    L.new(n.outputs["Fac"], pud.inputs[0])
    col = base_link
    if lane is not None:
        nl = _noise(nt, 2.0, 3.0)
        lm = nt.nodes.new("ShaderNodeMath"); lm.operation = "MULTIPLY"; L.new(lane, lm.inputs[0]); L.new(nl.outputs["Fac"], lm.inputs[1])
        col = _mix(nt, lm.outputs[0], col, srgb("#5e5446"), "MULTIPLY")
    col = _mix(nt, pud.outputs[0], col, srgb("#8a8e94"), "MULTIPLY")
    L.new(col, bs.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.75; rr.inputs[4].default_value = 0.04
    L.new(pud.outputs[0], rr.inputs[0])
    if rough_link:
        mn = nt.nodes.new("ShaderNodeMath"); mn.operation = "MINIMUM"; L.new(rough_link, mn.inputs[0]); L.new(rr.outputs[0], mn.inputs[1])
        L.new(mn.outputs[0], bs.inputs["Roughness"])
    else:
        L.new(rr.outputs[0], bs.inputs["Roughness"])
    # flatten the normal map inside puddles (water surface)
    if bs.inputs["Normal"].links:
        nm = bs.inputs["Normal"].links[0].from_node
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        L.new(pud.outputs[0], inv.inputs[1]); L.new(inv.outputs[0], nm.inputs["Strength"])
    return m


# ============================================================ architecture
def arch_pts(cx, w, spring, seg=14, pointed=0.0):
    """points along an arch intrados from left springing to right (x,z); pointed>0 -> two-centred gothic arch"""
    r = w / 2; pts = []
    for k in range(seg + 1):
        a = math.pi - math.pi * k / seg
        x = cx + r * math.cos(a); z = spring + r * math.sin(a) * (1 + pointed * math.sin(a) ** 4)
        pts.append((x, z))
    return pts


def quad_prism(B, q, y0, y1):
    """4 points (x,z) in the XZ plane extruded from y0 to y1 (closed)"""
    vs = [(x, y0, z) for x, z in q] + [(x, y1, z) for x, z in q]
    B.add(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def arch_frame(B, cx, y0, depth, ow, oh, aw, spring, seg=18):
    """solid block (ow wide, z 0..oh, y y0..y0+depth) pierced by a round arch (aw wide, springing at `spring`).
    piers + vertical columns standing on the arch curve + top band; no booleans."""
    r = aw / 2; crown = spring + r; y1 = y0 + depth
    B.box2((cx - ow / 2, y0, 0), (cx - r, y1, crown))
    B.box2((cx + r, y0, 0), (cx + ow / 2, y1, crown))
    pts = arch_pts(cx, aw, spring, seg)
    for (xa, za), (xb, zb) in zip(pts[:-1], pts[1:]):
        quad_prism(B, [(xa, za), (xb, zb), (xb, crown), (xa, crown)], y0, y1)
    if oh > crown:
        B.box2((cx - ow / 2, y0, crown), (cx + ow / 2, y1, oh))


def voussoirs(B, cx, y, aw, spring, n=21, depth=0.6, size=1.1, proud=0.25):
    """ring of protruding wedge stones around an arch on the face plane y (facing -y)"""
    r = aw / 2
    for k in range(n):
        a0 = math.pi - math.pi * k / n; a1 = math.pi - math.pi * (k + 1) / n
        pts = []
        for a, rr in ((a0, r), (a1, r), (a1, r + size), (a0, r + size)):
            pts.append((cx + rr * math.cos(a), spring + rr * math.sin(a)))
        ins = 0.03
        vs = [(x, y - proud, z) for x, z in pts] + [(x, y + depth, z) for x, z in pts]
        B.add(vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    # keystone
    B.box((cx, y - proud - 0.15, spring + r + size * 0.55), (size * 0.9, depth, size * 1.5))


def crest(B, cx, y, cz, r, depth=0.25, facing=-1):
    """IMPERIAL CREST (design_briefs): closed two-leaf fortress gate beneath a half sun with seven straight rays,
    in a plain circle. Built on the plane y, raised toward `facing` (-1 = -Y)."""
    f = facing
    def P(x, z, d): return (cx + x, y + f * d, cz + z)
    # outer ring
    seg = 40
    for k in range(seg):
        a0 = 2 * math.pi * k / seg; a1 = 2 * math.pi * (k + 1) / seg
        ri, ro = r * 0.86, r
        q = [(ri * math.cos(a0), ri * math.sin(a0)), (ro * math.cos(a0), ro * math.sin(a0)),
             (ro * math.cos(a1), ro * math.sin(a1)), (ri * math.cos(a1), ri * math.sin(a1))]
        vs = [P(x, z, 0) for x, z in q] + [P(x, z, depth) for x, z in q]
        B.add(vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    # backing disc (slightly recessed)
    B.add([P(0.86 * r * math.cos(2 * math.pi * k / seg), 0.86 * r * math.sin(2 * math.pi * k / seg), depth * 0.3) for k in range(seg)],
          [tuple(range(seg - 1, -1, -1)) if f < 0 else tuple(range(seg))])
    # half sun: semicircle centred at z = 0.05 r, radius 0.28 r
    sz = 0.08 * r; sr = 0.27 * r; hs = 16
    pts = [(sr * math.cos(math.pi * k / hs), sz + sr * math.sin(math.pi * k / hs)) for k in range(hs + 1)]
    vs = [P(x, z, depth * 0.3) for x, z in pts] + [P(x, z, depth * 1.2) for x, z in pts]
    n = len(pts)
    B.add(vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)] + [(n - 1, 0, n, 2 * n - 1)])
    # seven straight rays
    for k in range(7):
        a = math.pi * (k + 0.5) / 7 * 0.94 + math.pi * 0.03
        a0 = Vector((math.cos(a), math.sin(a)))
        p0 = a0 * (sr + 0.06 * r); p1 = a0 * (0.78 * r)
        B.seg(P(p0.x, sz + p0.y, depth * 0.75), P(p1.x, sz + p1.y * 0.98, depth * 0.75), 0.06 * r, depth * 0.9)
    # closed two-leaf gate below the sun: arched portal (two leaves + centre seam + iron bands)
    gw, gh = 0.5 * r, 0.62 * r; gz0 = -0.72 * r
    for side in (-1, 1):
        x0 = 0 if side > 0 else -gw / 2; x1 = gw / 2 if side > 0 else 0
        B.box2(P(x0 + 0.012 * r * side, gz0, depth * 0.3), P(x1, gz0 + gh, depth * 1.1))
    # arch head of the gate
    ap = arch_pts(0, gw, gz0 + gh, 10)
    vs = [P(x, z, depth * 0.3) for x, z in ap] + [P(x, z, depth * 1.1) for x, z in ap]
    n = len(ap)
    B.add(vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)])
    for zz in (0.25, 0.6):
        B.box2(P(-gw / 2, gz0 + gh * zz - 0.025 * r, depth * 1.1), P(gw / 2, gz0 + gh * zz + 0.025 * r, depth * 1.3))
    # flanking tower stubs
    for side in (-1, 1):
        B.box2(P(side * gw / 2, gz0, depth * 0.3), P(side * (gw / 2 + 0.1 * r), gz0 + gh * 1.25, depth * 1.15))


# ============================================================ props
_PROP_CACHE = {}


def load_glb(path, name):
    """import a GLB once into a hidden source collection; returns a collection to instance"""
    if name in _PROP_CACHE: return _PROP_CACHE[name]
    src = collection("PropSrc")
    c = bpy.data.collections.new(f"P_{name}"); src.children.link(c)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        c.objects.link(o)
    ms = [o for o in new if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(cr) for o in ms for cr in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c["dims"] = tuple(hi - lo); c["lo"] = tuple(lo); c["hi"] = tuple(hi)
    c.instance_offset = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
    for o in ms:   # matte down the Tripo/scan specular a touch: stylised, not plasticky
        for sl in o.material_slots:
            mt = sl.material
            if mt and mt.use_nodes and not mt.get("_tuned"):
                b = mt.node_tree.nodes.get("Principled BSDF")
                if b:
                    b.inputs["Specular IOR Level"].default_value = 0.3
                    if not b.inputs["Roughness"].links: b.inputs["Roughness"].default_value = max(0.6, b.inputs["Roughness"].default_value)
                mt["_tuned"] = 1
    _PROP_CACHE[name] = c
    return c


def prop_path(name):
    for d in (PROPS_T, PROPS):
        p = os.path.join(d, f"{name}.glb")
        if os.path.exists(p): return p
    p = os.path.join(DL, name, f"{name}.gltf")
    return p if os.path.exists(p) else None


def place_prop(coll, name, loc, rz=0.0, size=None, axis="z", s=None, tag=None):
    """instance prop `name`; size = target metres along `axis` (z height, x length...), or uniform scale s"""
    p = prop_path(name)
    if not p: print("MISSING PROP", name); return None
    c = load_glb(p, name)
    d = c["dims"]
    if s is None:
        s = size / d["xyz".index(axis)] if size else 1.0
    e = bpy.data.objects.new(f"I_{name}_{len(coll.objects):03d}", None); coll.objects.link(e)
    e.instance_type = "COLLECTION"; e.instance_collection = c
    e.location = loc; e.rotation_euler = (0, 0, R(rz))
    e.scale = (s, s, s) if not isinstance(s, tuple) else s
    if tag: e["shots"] = tag
    return e


def hide_sources():
    for nm in ("PropSrc", "CrowdSrc"):
        lc = bpy.context.view_layer.layer_collection.children.get(nm)
        if lc: lc.exclude = True


# ============================================================ crowd (FILM_003 method: pose variants as collections)
POSES = {
    # bone: (axis, degrees) applied in order, world space, character faces +X, left = +Y
    "stand":  [("upper_arm.L", "X", -78), ("upper_arm.R", "X", 78), ("chest", "Y", 3), ("neck", "Y", -2)],
    "watch":  [("upper_arm.L", "X", -76), ("upper_arm.R", "X", 76), ("upper_arm.L", "Y", -12), ("upper_arm.R", "Y", -8),
               ("forearm.L", "Y", -25), ("forearm.R", "Y", -20), ("chest", "Y", -2), ("neck", "Y", -8), ("head", "Y", -6)],
    "walk":   [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 80), ("thigh.L", "Y", -18), ("thigh.R", "Y", 14), ("shin.R", "Y", 12),
               ("upper_arm.L", "Y", 12), ("upper_arm.R", "Y", -12), ("chest", "Y", 6), ("neck", "Y", 2)],
    "carry":  [("upper_arm.L", "X", -78), ("upper_arm.R", "X", 78), ("upper_arm.L", "Y", -35), ("upper_arm.R", "Y", -35),
               ("forearm.L", "Y", -70), ("forearm.R", "Y", -70), ("chest", "Y", 10), ("thigh.L", "Y", -12), ("thigh.R", "Y", 8)],
    "haggle": [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 55), ("upper_arm.R", "Y", -50), ("forearm.R", "Y", -60),
               ("chest", "Y", 4), ("thigh.R", "Y", -8)],
    "point":  [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 30), ("upper_arm.R", "Y", -70), ("forearm.R", "Y", -10),
               ("neck", "Y", -6)],
    "run":    [("upper_arm.L", "X", -70), ("upper_arm.R", "X", 70), ("upper_arm.L", "Y", 40), ("upper_arm.R", "Y", -45),
               ("forearm.L", "Y", -70), ("forearm.R", "Y", -60), ("thigh.L", "Y", -45), ("shin.L", "Y", 50),
               ("thigh.R", "Y", 25), ("shin.R", "Y", 40), ("chest", "Y", 14), ("neck", "Y", -10)],
    "crouch": [("upper_arm.L", "X", -60), ("upper_arm.R", "X", 60), ("upper_arm.L", "Y", -40), ("upper_arm.R", "Y", -40),
               ("thigh.L", "Y", -75), ("thigh.R", "Y", -60), ("shin.L", "Y", 110), ("shin.R", "Y", 95), ("chest", "Y", 30), ("neck", "Y", -20)],
    "kneel":  [("upper_arm.L", "X", -70), ("upper_arm.R", "X", 70), ("upper_arm.L", "Y", -50), ("upper_arm.R", "Y", -50),
               ("forearm.L", "Y", -40), ("forearm.R", "Y", -40), ("thigh.L", "Y", -90), ("shin.L", "Y", 90),
               ("thigh.R", "Y", 5), ("shin.R", "Y", 95), ("chest", "Y", 8)],
}
SEAT = {"crouch": -0.42, "kneel": -0.5}


def _pose_rig(rig, pose, rnd):
    bpy.context.view_layer.update()
    for bn, ax, deg in POSES[pose]:
        pb = rig.pose.bones.get(bn)
        if not pb: continue
        head = rig.matrix_world @ pb.head
        Mx = Matrix.Translation(head) @ Matrix.Rotation(R(deg + rnd.uniform(-4, 4)), 4, ax) @ Matrix.Translation(-head)
        pb.matrix = rig.matrix_world.inverted() @ Mx @ rig.matrix_world @ pb.matrix
        bpy.context.view_layer.update()


def _shrink_images(imgs, size):
    """characters ship 4K maps; Blender keeps the originals in RAM next to Cycles' copy -> downscale in place"""
    for im in imgs:
        try:
            if im.size[0] > size:
                h = int(im.size[1] * size / im.size[0]); im.scale(size, h)
        except Exception as ex:
            print("shrink", im.name, ex)


def load_chars(names, hi_res=()):
    src = collection("CrowdSrc"); out = {}
    for nm in names:
        path = os.path.join(CHARS, f"{nm}.blend")
        if not os.path.exists(path): print("MISSING CHAR", nm); continue
        imgs0 = set(bpy.data.images)
        _load_one(nm, path, src, out)
        _shrink_images([i for i in bpy.data.images if i not in imgs0], 2048 if nm in hi_res else 1024)
    bpy.context.view_layer.update()
    return out


def _load_one(nm, path, src, out):
    if True:
        with bpy.data.libraries.load(path, link=False) as (a, b):
            b.collections = [c for c in a.collections if c.upper() == nm.upper()]
        if b.collections:
            base = b.collections[0]; src.children.link(base)
            rig = next((o for o in base.objects if o.type == "ARMATURE"), None)
            meshes = [o for o in base.objects if o.type == "MESH"]
            out[nm] = dict(rig=rig, meshes=meshes, base=base, kind="biped")
            for m in meshes: base.objects.unlink(m)      # keep data, stop evaluating it while rigs are posed
        else:   # horses: loose objects (root empty + armature + mesh)
            with bpy.data.libraries.load(path, link=False) as (a, b):
                b.objects = list(a.objects)
            base = bpy.data.collections.new(nm.upper()); src.children.link(base)
            for o in b.objects:
                if o: base.objects.link(o)
            out[nm] = dict(rig=None, meshes=[o for o in base.objects if o.type == "MESH"], base=base, kind="horse")


def variant(chars, nm, pose, rnd, lod=0.3):
    key = (nm, pose)
    if key in chars: return chars[key]
    if nm not in chars: return None
    d = chars[nm]
    if d["kind"] == "horse" or pose is None:
        c = d["base"]
        if lod < 1:
            for m in d["meshes"]:
                if not any(md.type == "DECIMATE" for md in m.modifiers):
                    dm = m.modifiers.new("lod", "DECIMATE"); dm.ratio = max(lod, 0.35)
        chars[key] = c; return c
    c = bpy.data.collections.new(f"{nm.upper()}_{pose}"); collection("CrowdSrc").children.link(c)
    r2 = d["rig"].copy(); r2.data = d["rig"].data.copy(); c.objects.link(r2)   # own armature: no cross-variant re-eval
    _pose_rig(r2, pose, rnd)          # pose first: meshes are linked afterwards so bone edits don't re-evaluate them
    for m in d["meshes"]:
        m2 = m.copy(); c.objects.link(m2)
        if m.parent == d["rig"]:
            m2.parent = r2
        for md in m2.modifiers:
            if md.type == "ARMATURE": md.object = r2
        if lod < 1 and not any(md.type == "DECIMATE" for md in m2.modifiers):
            dm = m2.modifiers.new("lod", "DECIMATE"); dm.ratio = lod
        if m2.parent is None and m.parent is not None and m.parent_type == "BONE":
            m2.parent = r2; m2.parent_type = "BONE"; m2.parent_bone = m.parent_bone
    chars[key] = c
    return c


def finish_chars(chars):
    for k, v in list(chars.items()):
        if isinstance(v, dict) and v["kind"] == "biped":
            for o in list(v["base"].objects): v["base"].objects.unlink(o)


def place_char(coll, chars, nm, loc, rz, pose="stand", rnd=None, s=1.0, lod=0.3, tag=None):
    c = variant(chars, nm, pose, rnd or random.Random(1), lod)
    if c is None: return None
    e = bpy.data.objects.new(f"X_{nm}_{pose}_{len(coll.objects):03d}", None); coll.objects.link(e)
    e.instance_type = "COLLECTION"; e.instance_collection = c
    e.location = Vector(loc) + Vector((0, 0, SEAT.get(pose, 0.0)))
    e.rotation_euler = (0, 0, R(rz)); e.scale = (s, s, s)
    if tag: e["shots"] = tag
    return e


def camera(name, lens, loc, look, fstop=None, focus=None, roll=0.0):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 6000; cd.sensor_width = 36
    o = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    q = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y")
    o.rotation_euler = (q @ __import__("mathutils").Quaternion((0, 0, 1), R(roll))).to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus or (Vector(look) - Vector(loc)).length
    return o
