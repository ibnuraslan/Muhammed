"""VEYR — Lower City street / market close set (shots 030-120, 490).  Procedural, painted (Arcane-like) look.

Built on the FILM_001 environment library (lib/look.toon painted materials, env_tools.masonry/planks/cobbles,
style.setup_look Kuwahara + bloom) with the same palette as 03_Sets/city_gen.py so the close set cuts with the gorge EWS.
Director refs: 01_Preproduction/concept/ref_quality_panels_*.jpg -> strong practicals, thick chimney smoke, wet reflective
street, deep haze, the Lower City as an URBAN HILL of tall stacked buildings climbing to the cliff.

Layout (street runs +Y, ~115 m, toward the gorge cliff):
  y=-5   rusted foundry gate across the street (030 shoots through its bars)
  y 7    Elias's scrap-tin shelter (040/050), right side
  y 13   BUTCHER stall with hanging carcasses (060), right side
  y 26   BAKERY: open serving counter with coins (080), bread racks + oven inside (070/090/100), left side
  y 50   gilded steam-carriage + puddle (110)
  y 73   SHADOWS PURCHASED teal neon sign at an alley mouth + queue of shadowless people (120), right side
  y 115  cross block with arch; beyond, the tenement hill climbs to the cliff (y~430) crowned by the gold Upper City.

    blender -b -P 03_Sets/lower_market.py -- [render 030,060,080,090,120] [--pct 100] [--nosave]
Output: 03_Sets/lower_market.blend (gitignored), review/sets_final/lower_market_<shot>.png
Cameras CAM_030..CAM_120, CAM_490. Coins on the bakery counter: Coin_01..05 (separate objects, Coin_05 stands on edge for
the roll in 080), empty CoinRoll_path marks the roll lane; counter top at z=COUNTER_Z, flat, no obstacles along +Y.
"""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
LIB = os.path.join(os.path.dirname(FILM), "FILM_001_THE_EXECUTIONERS_SON", "lib")
sys.path.insert(0, LIB)
import bpy, bmesh
from mathutils import Vector, Matrix
from env_tools import collection, masonry, planks, cobbles, srgb
from look import toon, flat
from style import setup_look

R = math.radians
OUT = os.path.join(FILM, "review", "sets_final")
CHARS = os.path.join(FILM, "02_Characters", "final")
rnd = random.Random(7)
SW = 5.0            # facade line |x|
ROAD = 3.4          # carriageway half width
FL = 3.2            # floor height
GF = 3.8            # ground floor height
COUNTER_Z = 1.02


class Batch:
    """linear-time mesh batch (same idea as city_gen.Batch)"""
    _CV = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
    _CF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

    def __init__(self):
        self.v = []; self.f = []

    @staticmethod
    def mat(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        r = Matrix.Rotation(R(rot[2]), 4, "Z") @ Matrix.Rotation(R(rot[1]), 4, "Y") @ Matrix.Rotation(R(rot[0]), 4, "X")
        return Matrix.Translation(loc) @ r @ Matrix.Diagonal((*scale, 1))

    def add(self, verts, faces):
        o = len(self.v); self.v.extend(verts); self.f.extend(tuple(i + o for i in fc) for fc in faces)

    def box(self, loc, size, rot=(0, 0, 0)):
        m = self.mat(loc, rot, size)
        self.add([tuple(m @ Vector(c)) for c in self._CV], self._CF)

    def cyl(self, loc, radius, depth, rot=(0, 0, 0), seg=10, r2=None):
        r2 = radius if r2 is None else r2; m = self.mat(loc, rot); vs = []
        for rr, z in ((radius, -depth / 2), (r2, depth / 2)):
            for k in range(seg):
                a = 2 * math.pi * k / seg
                vs.append(tuple(m @ Vector((rr * math.cos(a), rr * math.sin(a), z))))
        fs = [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))]
        fs += [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
        self.add(vs, fs)

    def sphere(self, loc, radius, scale=(1, 1, 1), seg=10, rings=7, rot=(0, 0, 0)):
        m = self.mat(loc, rot, scale)
        vs = [tuple(m @ Vector((0, 0, -radius))), tuple(m @ Vector((0, 0, radius)))]
        for r in range(1, rings):
            ph = -math.pi / 2 + math.pi * r / rings
            for k in range(seg):
                a = 2 * math.pi * k / seg
                vs.append(tuple(m @ Vector((radius * math.cos(ph) * math.cos(a), radius * math.cos(ph) * math.sin(a), radius * math.sin(ph)))))
        ring = lambda r, k: 2 + (r - 1) * seg + (k % seg)
        fs = []
        for k in range(seg):
            fs.append((0, ring(1, k + 1), ring(1, k))); fs.append((1, ring(rings - 1, k), ring(rings - 1, k + 1)))
        for r in range(1, rings - 1):
            for k in range(seg):
                fs.append((ring(r, k), ring(r, k + 1), ring(r + 1, k + 1), ring(r + 1, k)))
        self.add(vs, fs)

    def quad(self, pts):
        self.add([tuple(p) for p in pts], [(0, 1, 2, 3)])

    def seg(self, a, b, t):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        if L < 1e-6: return
        q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        m = Matrix.Translation((a + b) / 2) @ q @ Matrix.Diagonal((t, t, L, 1))
        self.add([tuple(m @ Vector(c)) for c in self._CV], self._CF)

    def finish(self, name, mat, coll, smooth=False):
        if not self.v: return None
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.validate(); me.update()
        me.materials.append(mat)
        if smooth:
            for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(name, me); coll.objects.link(o)
        return o


class Bank(dict):
    def __missing__(self, k):
        self[k] = Batch(); return self[k]


# ============================================================ materials
def materials():
    M = {}
    cold = (0.55, 0.7, 1.0)
    def T(n, b, s, rim=cold, ra=0.5, paint=0.3): return toon(n, srgb(b), srgb(s), rim=rim, rim_amt=ra, paint=paint)
    M["brick"] = T("TenementBrick", "#5a4a4c", "#262434")
    masonry(M["brick"], brick_w=0.42, row_h=0.2, mortar_col=(0.32, 0.32, 0.38), var=0.35, damp_h=4.0)
    M["brick2"] = T("CharcoalBrick", "#4a4854", "#20222e")
    masonry(M["brick2"], brick_w=0.4, row_h=0.19, mortar_col=(0.36, 0.36, 0.42), var=0.3, damp_h=4.0)
    M["brickred"] = T("SootRedBrick", "#6a4640", "#2a2030")
    masonry(M["brickred"], brick_w=0.42, row_h=0.2, mortar_col=(0.3, 0.28, 0.32), var=0.35, damp_h=4.0)
    M["plaster"] = T("TenementPlaster", "#666c80", "#262a3c")
    masonry(M["plaster"], brick_w=2.2, row_h=1.2, mortar_col=(0.34, 0.34, 0.4), var=0.4, damp_h=3.5)
    M["plaster2"] = T("TenementOchre", "#7a6856", "#2c2430")
    masonry(M["plaster2"], brick_w=2.2, row_h=1.2, mortar_col=(0.32, 0.3, 0.32), var=0.4, damp_h=3.5)
    M["stone"] = T("TrimStone", "#7c7a7c", "#2c2c38")
    M["slate"] = T("SlateRoof", "#3c4254", "#181c28", ra=0.6)
    M["rust"] = T("RustIron", "#7a4a34", "#2a1a1c", ra=0.45)
    M["gateiron"] = T("GateIronDark", "#3a2c28", "#120c0e", rim=(0.6, 0.65, 0.85), ra=0.35)
    M["iron"] = T("Iron", "#383c48", "#14161e", rim=(1.0, 0.7, 0.4), ra=0.45)
    M["wood"] = T("WetWood", "#5e4634", "#241a1c", rim=(1.0, 0.7, 0.45), ra=0.4)
    planks(M["wood"], width=0.16, var=0.25)
    M["wood2"] = T("PaleWood", "#8a6c4c", "#342630", rim=(1.0, 0.7, 0.45), ra=0.4)
    planks(M["wood2"], width=0.14, var=0.2)
    M["shutter_g"] = T("ShutterGreen", "#3e5a50", "#18242a")
    M["shutter_r"] = T("ShutterOxblood", "#6a3430", "#26161c")
    M["tarp_r"] = T("TarpOxblood", "#7c3a30", "#2c1820", rim=(1.0, 0.65, 0.4), ra=0.5, paint=0.4)
    M["tarp_o"] = T("TarpOchre", "#9a7440", "#382a26", rim=(1.0, 0.65, 0.4), ra=0.5, paint=0.4)
    M["tarp_t"] = T("TarpTeal", "#3a5054", "#16262e", rim=(1.0, 0.65, 0.4), ra=0.5, paint=0.4)
    M["tarp_c"] = T("TarpCanvas", "#8a8270", "#302e34", rim=(1.0, 0.65, 0.4), ra=0.5, paint=0.4)
    M["cloth"] = T("Laundry", "#b0a090", "#463c48", rim=(1.0, 0.8, 0.6), ra=0.5)
    M["cloth2"] = T("LaundryBlue", "#56688a", "#20283c", rim=(1.0, 0.8, 0.6), ra=0.5)
    M["cloth3"] = T("LaundryRust", "#8a4c34", "#301c20", rim=(1.0, 0.8, 0.6), ra=0.5)
    M["produce_r"] = T("ProduceRed", "#a03a2c", "#3a1418", rim=(1.0, 0.7, 0.4), ra=0.6)
    M["produce_g"] = T("ProduceGreen", "#4e6236", "#1c2a18", rim=(1.0, 0.7, 0.4), ra=0.6)
    M["produce_o"] = T("ProduceOrange", "#c07a2c", "#40220e", rim=(1.0, 0.7, 0.4), ra=0.6)
    M["sack"] = T("Burlap", "#8a7454", "#342a28", rim=(1.0, 0.7, 0.45), ra=0.4)
    M["bread2"] = T("BreadDark", "#9a5a2a", "#3a1a0e", rim=(1.0, 0.75, 0.45), ra=0.6, paint=0.45)
    M["bread3"] = T("BreadPale", "#d0a060", "#5a3418", rim=(1.0, 0.75, 0.45), ra=0.6, paint=0.45)
    M["crust"] = T("BreadScore", "#e8cc90", "#6a4a2a", rim=(1.0, 0.8, 0.5), ra=0.4, paint=0.3)
    M["bread"] = T("Bread", "#c08440", "#4a2614", rim=(1.0, 0.75, 0.45), ra=0.6, paint=0.2)
    M["meat"] = T("Carcass", "#7e3434", "#301018", rim=(1.0, 0.7, 0.5), ra=0.6, paint=0.25)
    M["skin"] = T("PluckedSkin", "#d8b49a", "#5a3a38", rim=(1.0, 0.8, 0.6), ra=0.5, paint=0.35)
    M["polwood"] = T("PolishedWood", "#6e3220", "#22100c", rim=(1.0, 0.8, 0.5), ra=1.0, paint=0.08)
    M["cream"] = T("CoachCream", "#d8c8a0", "#4a4038", rim=(1.0, 0.85, 0.6), ra=0.6, paint=0.1)
    M["bronze"] = T("Bronze", "#8a5a2a", "#2a1810", rim=(1.0, 0.75, 0.4), ra=0.9, paint=0.12)
    M["velvet"] = flat("VelvetGlow", (0.7, 0.08, 0.06), 1.4)
    M["fat"] = T("CarcassFat", "#d0b8a0", "#4a3a3c", rim=(1.0, 0.7, 0.5), ra=0.5)
    M["brass"] = T("Brass", "#b08a40", "#3a2814", rim=(1.0, 0.8, 0.5), ra=0.8, paint=0.15)
    M["gilt"] = T("Gilt", "#d4a248", "#4a2c12", rim=(1.0, 0.85, 0.5), ra=0.9, paint=0.15)
    M["lacquer"] = T("CarriageLacquer", "#2a2440", "#0e0c18", rim=(1.0, 0.8, 0.5), ra=0.8, paint=0.1)
    M["coin"] = bpy.data.materials.new("CoinMetal"); M["coin"].use_nodes = True
    cb = M["coin"].node_tree.nodes["Principled BSDF"]; cb.inputs["Base Color"].default_value = (0.95, 0.66, 0.3, 1)
    cb.inputs["Metallic"].default_value = 1.0; cb.inputs["Roughness"].default_value = 0.22
    cb.inputs["Emission Color"].default_value = (0.6, 0.38, 0.12, 1); cb.inputs["Emission Strength"].default_value = 0.35
    M["flour"] = T("Flour", "#e0d8c8", "#6a6068", rim=(1.0, 0.85, 0.6), ra=0.3)
    M["poster1"] = T("PosterRed", "#7a4a42", "#2a1a1e", paint=0.8)
    M["poster2"] = T("PosterCream", "#9a9080", "#3a3438", paint=0.8)
    M["poster3"] = T("PosterTeal", "#4a6060", "#1c2a30", paint=0.8)
    M["oven"] = flat("OvenFire", (1.0, 0.42, 0.1), 8.0)
    M["win_warm"] = flat("WinWarm", (1.0, 0.5, 0.2), 1.8)
    M["win_warm2"] = flat("WinWarmDim", (1.0, 0.45, 0.2), 1.2)
    M["win_dark"] = T("WinDark", "#2a3244", "#141824", rim=(0.7, 0.8, 1.0), ra=0.9, paint=0.1)
    M["shopglass"] = flat("ShopGlow", (1.0, 0.55, 0.26), 0.9)
    M["bulb"] = flat("LampBulb", (1.0, 0.7, 0.35), 25.0)
    M["neon"] = flat("NeonTeal", (0.2, 1.0, 0.85), 14.0)
    M["neon_v"] = flat("NeonViolet", (0.6, 0.3, 1.0), 6.0)
    M["furnace"] = flat("FurnaceGlow", (1.0, 0.35, 0.08), 12.0)
    M["upper_lit"] = flat("UpperGold", (1.0, 0.62, 0.25), 22.0)
    M["upper_lantern"] = flat("UpperLantern", (1.0, 0.55, 0.15), 40.0)
    M["lime"] = toon("Limestone", srgb("#c8a470"), srgb("#4a3a48"), rim=(1.0, 0.7, 0.4), rim_amt=0.5, paint=0.3)
    M["copper"] = toon("CopperRoof", srgb("#4a8a74"), srgb("#1c2e36"), rim_amt=0.4, paint=0.3)
    M["rock"] = toon("CliffRock", srgb("#5c5a6a"), srgb("#22222e"), rim=(1.0, 0.62, 0.4), rim_amt=0.5, paint=0.35)
    masonry(M["rock"], brick_w=9.0, row_h=2.2, mortar_col=(0.16, 0.16, 0.2), var=0.35, damp_h=0.0, streaks=True)
    M["far"] = T("FarTenements", "#4a4c5e", "#24263a", ra=0.4)
    M["sidewalk"] = T("Flagstone", "#4e5060", "#20222e", rim=(1.0, 0.7, 0.4), ra=0.3)
    masonry(M["sidewalk"], brick_w=0.9, row_h=0.6, mortar_col=(0.18, 0.18, 0.22), var=0.25, damp_h=0.0, streaks=False)
    M["cobble"] = T("WetCobbles", "#4c4e5c", "#1e2030", rim=(1.0, 0.7, 0.4), ra=0.3)
    try:
        cobbles(M["cobble"], scale=4.2, gap_col=(0.12, 0.13, 0.17), puddle_col=(0.1, 0.12, 0.17), puddle_amt=0.55)
    except Exception as ex:
        print("cobbles skipped", ex)
    p = bpy.data.materials.new("Puddle"); p.use_nodes = True
    b = p.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.004, 0.006, 0.012, 1); b.inputs["Roughness"].default_value = 0.04
    M["puddle"] = p
    r = bpy.data.materials.new("Rain"); r.use_nodes = True; nt = r.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); em.inputs["Color"].default_value = (0.55, 0.68, 1.0, 1); em.inputs["Strength"].default_value = 0.9
    mx.inputs[0].default_value = 0.16
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    try: r.surface_render_method = "BLENDED"
    except Exception: pass
    M["rain"] = r
    return M


# ============================================================ facade frame: u along street (+y), v out toward street, z up
def W(side, u, v, z):
    return Vector((side * (SW - v), u, z))


def S(su, sv, sz):
    return (sv, su, sz)


def wbox(B, side, u, v, z, su, sv, sz):
    B.box(W(side, u, v, z), S(su, sv, sz))


LAUNDRY = []
WALL_LIGHTS = []
CHIMNEYS = []


def window(B, side, u, z, v0, lit, w=1.05, h=1.6, style=0):
    fr = B["iron"] if style else B["wood"]
    wbox(B["stone"], side, u, v0 + 0.06, z - 0.06, w + 0.3, 0.22, 0.12)
    wbox(B["stone"], side, u, v0 + 0.03, z + h + 0.12, w + 0.24, 0.1, 0.24)
    wbox(fr, side, u - w / 2 - 0.04, v0 + 0.03, z + h / 2, 0.08, 0.08, h)
    wbox(fr, side, u + w / 2 + 0.04, v0 + 0.03, z + h / 2, 0.08, 0.08, h)
    wbox(B["win_warm" if lit == 2 else "win_warm2" if lit == 1 else "win_dark"], side, u, v0 + 0.005, z + h / 2, w, 0.02, h)
    wbox(B["wood"], side, u, v0 + 0.03, z + h * 0.55, w, 0.05, 0.05)
    wbox(B["wood"], side, u, v0 + 0.03, z + h / 2, 0.04, 0.05, h)
    if lit and rnd.random() < 0.5:
        wbox(B["cloth" if rnd.random() < 0.5 else "cloth3"], side, u - w * 0.25, v0 + 0.015, z + h * 0.6, w * 0.45, 0.02, h * 0.75)
    if rnd.random() < 0.35:
        sm = "shutter_g" if rnd.random() < 0.5 else "shutter_r"
        if rnd.random() < 0.3:     # broken shutter hanging off one hinge
            B[sm].box(W(side, u - w / 2 - 0.3, v0 + 0.25, z + h / 2 - 0.25), S(0.55, 0.05, h), (0, rnd.choice((-25, 25)), 0))
        else:
            wbox(B[sm], side, u - w / 2 - 0.32, v0 + 0.05, z + h / 2, 0.55, 0.05, h + 0.05)
        if rnd.random() < 0.7:
            wbox(B[sm], side, u + w / 2 + 0.32, v0 + 0.05, z + h / 2 - (0.1 if rnd.random() < 0.3 else 0), 0.55, 0.05, h + 0.05)
    if rnd.random() < 0.12:
        wbox(B["wood"], side, u, v0 + 0.2, z + 0.1, w * 0.8, 0.2, 0.18)


def tenement(B, side, u0, L, z0, floors, v0=0.0, depth=11.0, mat=None, roof=True, gf=True):
    mat = mat or rnd.choice(("brick", "brick2", "brickred", "plaster", "plaster2", "brick2"))
    H = (GF if gf else 0) + floors * FL
    wbox(B[mat], side, u0 + L / 2, v0 - depth / 2, z0 + H / 2, L, depth, H)
    um = u0 + L / 2
    for uu in (u0 + 0.2, u0 + L - 0.2):
        wbox(B["stone" if mat.startswith("plaster") else mat], side, uu, v0 + 0.06, z0 + H / 2, 0.4, 0.14, H)
    nwin = max(1, int((L - 0.8) / 2.3))
    occ = rnd.uniform(0.15, 0.4)
    style = rnd.random() < 0.3
    zf = z0 + (GF if gf else 0)
    if gf:
        wbox(B["stone"], side, um, v0 + 0.1, zf - 0.15, L, 0.24, 0.3)
    for f in range(floors):
        z = zf + f * FL + 0.9
        for i in range(nwin):
            u = u0 + 0.4 + (i + 0.5) * (L - 0.8) / nwin
            r = rnd.random()
            window(B, side, u, z, v0, 2 if r < occ * 0.6 else 1 if r < occ else 0, style=style)
        wbox(B["stone"], side, um, v0 + 0.07, zf + f * FL, L, 0.14, 0.14)
        if f > 0 and rnd.random() < 0.28:
            bw = min(L - 1.0, rnd.uniform(2.0, 4.5)); bu = u0 + rnd.uniform(bw / 2 + 0.5, L - bw / 2 - 0.5)
            zb = zf + f * FL + 0.05
            wbox(B["rust"], side, bu, v0 + 0.55, zb, bw, 1.1, 0.1)
            wbox(B["rust"], side, bu, v0 + 1.08, zb + 0.95, bw, 0.05, 0.05)
            for q in range(int(bw / 0.12) + 1):
                wbox(B["rust"], side, bu - bw / 2 + q * 0.12, v0 + 1.08, zb + 0.5, 0.025, 0.025, 0.95)
            for q in range(3):
                B["rust"].seg(W(side, bu - bw / 2 + q * bw / 2, v0, zb - 0.6), W(side, bu - bw / 2 + q * bw / 2, v0 + 1.0, zb - 0.05), 0.06)
            if rnd.random() < 0.7:
                LAUNDRY.append((W(side, bu - bw / 2, v0 + 1.08, zb + 1.7), W(side, bu + bw / 2, v0 + 1.08, zb + 1.7)))
            if rnd.random() < 0.5:
                wbox(B["wood"], side, bu + bw / 2 - 0.4, v0 + 0.5, zb + 0.3, 0.5, 0.5, 0.5)
    du = u0 + (0.5 if rnd.random() < 0.5 else L - 0.5)
    B["iron"].cyl(W(side, du, v0 + 0.15, z0 + H / 2), 0.07, H, seg=8)
    wbox(B["iron"], side, um, v0 + 0.15, z0 + H - 0.05, L, 0.22, 0.14)
    rh = 0.0
    if roof:
        wbox(B["stone"], side, um, v0 + 0.2, z0 + H + 0.1, L + 0.1, 0.45, 0.25)
        rh = rnd.uniform(1.8, 3.2)
        flip = 1 if side < 0 else -1
        if rnd.random() < 0.65:
            p = [W(side, u0 - 0.1, v0 + 0.4, z0 + H), W(side, u0 + L + 0.1, v0 + 0.4, z0 + H),
                 W(side, u0 + L + 0.1, v0 - depth / 2, z0 + H + rh), W(side, u0 - 0.1, v0 - depth / 2, z0 + H + rh)]
            B["slate" if rnd.random() < 0.75 else "rust"].quad(p[::flip])
            B["slate"].quad([W(side, u0 - 0.1, v0 - depth / 2, z0 + H + rh), W(side, u0 - 0.1, v0 - depth - 0.2, z0 + H),
                             W(side, u0 + L + 0.1, v0 - depth - 0.2, z0 + H), W(side, u0 + L + 0.1, v0 - depth / 2, z0 + H + rh)][::flip])
            for uu in (u0, u0 + L):
                B[mat].add([tuple(W(side, uu, v0 + 0.3, z0 + H)), tuple(W(side, uu, v0 - depth / 2, z0 + H + rh)), tuple(W(side, uu, v0 - depth, z0 + H))], [(0, 1, 2)])
            if rnd.random() < 0.5:
                du = u0 + L * rnd.uniform(0.3, 0.7)
                wbox(B[mat], side, du, v0 - 0.8, z0 + H + 0.9, 1.6, 1.4, 1.8)
                window(B, side, du, z0 + H + 0.35, v0 - 0.1, 2 if rnd.random() < 0.5 else 0, w=0.8, h=1.1)
        else:
            rh = 1.0
            wbox(B[mat], side, um, v0 - 0.1, z0 + H + 0.5, L, 0.25, 1.0)
            if rnd.random() < 0.5:
                wbox(B["wood"], side, um + rnd.uniform(-1, 1), v0 - 4, z0 + H + 1.2, 2.5, 2.5, 2.4)
        for k in range(rnd.randint(1, 3)):
            cu = u0 + rnd.uniform(0.6, L - 0.6); cv = v0 - rnd.uniform(2, depth - 2)
            ch = rnd.uniform(2.5, 4.0)
            wbox(B["brick2"], side, cu, cv, z0 + H + rh * 0.5 + ch / 2, 0.9, 0.9, ch)
            wbox(B["stone"], side, cu, cv, z0 + H + rh * 0.5 + ch, 1.05, 1.05, 0.18)
            for q in range(rnd.randint(1, 3)):
                B["rust"].cyl(W(side, cu - 0.25 + q * 0.25, cv, z0 + H + rh * 0.5 + ch + 0.35), 0.09, 0.7, seg=8)
            CHIMNEYS.append(W(side, cu, cv, z0 + H + rh * 0.5 + ch + 0.8))
    return H


def shopfront(B, side, u0, L, kind):
    um = u0 + L / 2
    wbox(B["stone"], side, u0 + 0.3, 0.05, GF / 2, 0.6, 0.2, GF)
    wbox(B["stone"], side, u0 + L - 0.3, 0.05, GF / 2, 0.6, 0.2, GF)
    if kind == "shutter":
        wbox(B["rust"], side, um, 0.02, GF * 0.45, L - 1.2, 0.06, GF * 0.85)
        for k in range(int((GF * 0.85) / 0.12)):
            wbox(B["iron"], side, um, 0.06, 0.1 + k * 0.12, L - 1.2, 0.03, 0.03)
    else:
        lit = kind == "lit"
        wbox(B["shopglass" if lit else "win_dark"], side, um - 0.7, 0.0, 1.9, L - 2.8, 0.04, 2.2)
        wbox(B["wood"], side, um - 0.7, 0.1, 0.4, L - 2.6, 0.25, 0.8)
        for q in range(4):
            wbox(B["wood"], side, u0 + 1.3 + q * (L - 2.8) / 3, 0.06, 1.9, 0.07, 0.1, 2.3)
        wbox(B["wood"], side, u0 + L - 1.25, 0.03, 1.15, 1.0, 0.08, 2.3)
        wbox(B["brass"], side, u0 + L - 0.9, 0.09, 1.1, 0.05, 0.05, 0.12)
        if lit:
            WALL_LIGHTS.append((W(side, um, 1.0, 1.8), 40, (1.0, 0.6, 0.3)))
    wbox(B[rnd.choice(("shutter_g", "shutter_r", "wood"))], side, um, 0.16, GF - 0.45, L - 1.0, 0.1, 0.55)
    if rnd.random() < 0.6 and kind != "shutter":
        tm = rnd.choice(("tarp_r", "tarp_o", "tarp_t", "tarp_c"))
        fl = 1 if side > 0 else -1
        B[tm].quad([W(side, u0 + 0.6, 0.1, GF - 0.8), W(side, u0 + L - 0.6, 0.1, GF - 0.8),
                    W(side, u0 + L - 0.6, 1.6, GF - 1.4), W(side, u0 + 0.6, 1.6, GF - 1.4)][::fl])
        B[tm].quad([W(side, u0 + 0.6, 1.6, GF - 1.4), W(side, u0 + L - 0.6, 1.6, GF - 1.4),
                    W(side, u0 + L - 0.6, 1.62, GF - 1.75), W(side, u0 + 0.6, 1.62, GF - 1.75)][::fl])


def wall_lamp(B, side, u, z, energy=90):
    B["iron"].seg(W(side, u, 0.0, z), W(side, u, 0.7, z + 0.15), 0.05)
    wbox(B["iron"], side, u, 0.75, z - 0.05, 0.22, 0.22, 0.08)
    B["bulb"].sphere(W(side, u, 0.75, z - 0.2), 0.09, seg=8, rings=5)
    WALL_LIGHTS.append((W(side, u, 0.75, z - 0.35), energy, (1.0, 0.62, 0.3)))


def poster(B, side, u, z, w=0.6, h=0.85):
    """layered, torn bills: older faded sheets under, a peeling corner curling off the wall"""
    m1 = rnd.choice(("poster1", "poster2", "poster3", "poster2"))
    wbox(B[rnd.choice(("poster2", "plaster"))], side, u + 0.1, 0.008, z + 0.05, w * 0.9, 0.008, h * 0.8)
    wbox(B[m1], side, u, 0.012, z - h * 0.1, w, 0.01, h * 0.8)
    pts = [W(side, u + w / 2, 0.016, z + h * 0.3), W(side, u, 0.016, z + h * 0.3), W(side, u + w / 2 - 0.05, 0.12, z + h * 0.55)]
    B[m1].add([tuple(p) for p in pts], [(0, 1, 2)])


# ============================================================ props
def loaf(B, loc, r, scale=(1, 1, 1), seg=12, rings=8, rot=(0, 0, 0)):
    """crusty loaf: colour variant + pale scored cuts across the top"""
    B[rnd.choice(("bread", "bread", "bread2", "bread3"))].sphere(loc, r, (scale[0], scale[1], scale[2] * 0.85), seg=seg, rings=rings, rot=rot)
    m = Batch.mat(loc, rot)
    sx, sy, sz = scale[0] * r, scale[1] * r, scale[2] * r * 0.85
    n = 3 if sx > sy * 1.3 or sy > sx * 1.3 else 2
    long_x = sx >= sy
    for k in range(n):
        t = (k - (n - 1) / 2) / max(n, 2) * 1.2
        if long_x:
            a = Vector((t * sx - 0.25 * sy, -0.55 * sy, 0)); b = Vector((t * sx + 0.25 * sy, 0.55 * sy, 0))
        else:
            a = Vector((-0.55 * sx, t * sy - 0.25 * sx, 0)); b = Vector((0.55 * sx, t * sy + 0.25 * sx, 0))
        for q in (a, b):
            q.z = sz * math.sqrt(max(0.0, 1 - (q.x / sx) ** 2 - (q.y / sy) ** 2)) + 0.002
        B["crust"].seg(m @ a, m @ b, max(0.006, r * 0.09))


def crate(B, loc, s=0.6, rz=0):
    B["wood2"].box(loc, (s, s * 0.8, s * 0.7), (0, 0, rz))
    for dz in (-s * 0.3, s * 0.3):
        B["wood"].box((loc[0], loc[1], loc[2] + dz), (s + 0.02, s * 0.8 + 0.02, 0.05), (0, 0, rz))


def barrel(B, loc, r=0.3, h=0.85):
    B["wood"].cyl((loc[0], loc[1], loc[2] + h / 2), r, h, seg=12)
    for dz in (0.12, h - 0.12):
        B["rust"].cyl((loc[0], loc[1], loc[2] + dz), r + 0.015, 0.05, seg=12)


def sacks(B, loc, n=3):
    for k in range(n):
        B["sack"].sphere((loc[0] + rnd.uniform(-0.3, 0.3), loc[1] + rnd.uniform(-0.3, 0.3), loc[2] + 0.25), 0.3, (0.8, 0.7, 1.0), seg=8, rings=5)


def produce_box(B, loc, mat):
    crate(B, loc, 0.55)
    for k in range(7):
        B[mat].sphere((loc[0] + rnd.uniform(-0.18, 0.18), loc[1] + rnd.uniform(-0.15, 0.15), loc[2] + 0.22), 0.07, seg=8, rings=5)


def stall(B, side, u, L=3.0, depth=1.8, goods="produce"):
    tm = rnd.choice(("tarp_r", "tarp_o", "tarp_t", "tarp_c"))
    v0, v1 = 0.6, 0.6 + depth
    for du in (-L / 2, L / 2):
        for vv in (v0, v1):
            B["wood"].box(W(side, u + du, vv, 1.25), (0.09, 0.09, 2.5))
    B["wood"].box(W(side, u, v1 - 0.4, 0.85), S(L, 0.8, 0.08))
    B["wood"].box(W(side, u, v1 - 0.05, 0.45), S(L, 0.05, 0.75))
    zt0, zt1 = 2.7, 2.25
    p = [W(side, u - L / 2 - 0.25, v0 - 0.2, zt0), W(side, u + L / 2 + 0.25, v0 - 0.2, zt0),
         W(side, u + L / 2 + 0.25, v1 + 0.45, zt1), W(side, u - L / 2 - 0.25, v1 + 0.45, zt1)]
    n = 6
    fl = 1 if side > 0 else -1
    for k in range(n):
        a, b = k / n, (k + 1) / n
        sag = lambda t: -0.12 * math.sin(math.pi * t)
        q0 = p[0].lerp(p[1], a); q1 = p[0].lerp(p[1], b); q3 = p[3].lerp(p[2], a); q2 = p[3].lerp(p[2], b)
        mid0 = (q0 + q3) / 2 + Vector((0, 0, sag(a) - 0.05)); mid1 = (q1 + q2) / 2 + Vector((0, 0, sag(b) - 0.05))
        for pts in ((q0, q1, mid1, mid0), (mid0, mid1, q2, q3)):
            B[tm].quad(pts[::fl])
    B[tm].quad([p[3], p[2], p[2] + Vector((0, 0, -0.35)), p[3] + Vector((0, 0, -0.35))][::-fl])
    for k in range(int(L / 0.6)):
        x = u - L / 2 + 0.35 + k * 0.6
        if goods == "produce":
            produce_box(B, W(side, x, v1 - 0.4, 0.89 + 0.2), rnd.choice(("produce_r", "produce_g", "produce_o")))
        elif goods == "bread":
            for q in range(3):
                loaf(B, W(side, x + rnd.uniform(-0.1, 0.1), v1 - 0.4 + rnd.uniform(-0.2, 0.2), 0.95), 0.12, (1.6, 0.8, 0.6))
        elif goods == "cloth":
            B[rnd.choice(("cloth", "cloth2", "cloth3", "tarp_r"))].box(W(side, x, v1 - 0.4, 0.98), (0.5, 0.5, 0.22))
        else:
            for q in range(4):
                B[rnd.choice(("brass", "iron", "rust"))].cyl(W(side, x + rnd.uniform(-0.2, 0.2), v1 - 0.4 + rnd.uniform(-0.2, 0.2), 1.0), 0.05, 0.22, seg=8)
    B["wood"].box(W(side, u, v0 + 0.3, 1.25), S(L, 0.5, 0.05))
    for k in range(int(L / 0.35)):
        x = u - L / 2 + 0.2 + k * 0.35
        r = rnd.random()
        if r < 0.4: B[rnd.choice(("produce_r", "produce_g", "produce_o", "bread"))].sphere(W(side, x, v0 + 0.3, 1.36), 0.1, (1, 1, 0.9), seg=8, rings=5)
        elif r < 0.7: B[rnd.choice(("brass", "iron", "rust", "poster3"))].cyl(W(side, x, v0 + 0.3, 1.39), 0.07, 0.24, seg=8)
        else: B["sack"].box(W(side, x, v0 + 0.3, 1.4), (0.25, 0.25, 0.28))
    for k in range(int(L / 0.5)):
        x = u - L / 2 + 0.3 + k * 0.5
        B["iron"].seg(W(side, x, v0 + 0.1, 2.55), W(side, x, v0 + 0.1, 2.2), 0.012)
        B[rnd.choice(("sack", "brass", "wood2", "cloth3"))].cyl(W(side, x, v0 + 0.1, 2.1), 0.12, 0.2, seg=8, r2=0.07)
    crate(B, W(side, u - L / 4, v1 - 0.4, 0.3), 0.5); sacks(B, W(side, u + L / 4, v1 - 0.5, 0.0), 2)
    lp = W(side, u, (v0 + v1) / 2, 2.05)
    B["iron"].seg(lp + Vector((0, 0, 0.5)), lp + Vector((0, 0, 0.12)), 0.02)
    B["bulb"].sphere(lp, 0.08, seg=8, rings=5)
    WALL_LIGHTS.append((lp - Vector((0, 0, 0.15)), 40, (1.0, 0.55, 0.25)))
    for du in (-L / 2 + 0.3, L / 2 - 0.3):                                     # extra string bulbs at the tarp ends
        q = W(side, u + du, v1, 2.15)
        B["bulb"].sphere(q, 0.05, seg=8, rings=5)
        WALL_LIGHTS.append((q - Vector((0, 0, 0.1)), 15, (1.0, 0.6, 0.3)))


def gas_lamp(B, x, y, energy=120):
    B["iron"].cyl((x, y, 0.15), 0.16, 0.3, seg=10)
    B["iron"].cyl((x, y, 2.0), 0.06, 3.8, seg=8, r2=0.045)
    B["iron"].box((x, y, 3.95), (0.42, 0.42, 0.06))
    B["bulb"].box((x, y, 4.2), (0.3, 0.3, 0.45))
    B["iron"].cyl((x, y, 4.55), 0.25, 0.2, seg=4, r2=0.02)
    WALL_LIGHTS.append((Vector((x, y, 4.2)), energy, (1.0, 0.66, 0.34)))


def cart(B, x, y, rz=0):
    m = Batch.mat((x, y, 0), (0, 0, rz))
    P = lambda a, b, c: m @ Vector((a, b, c))
    B["wood"].box(P(0, 0, 0.75), (1.0, 1.8, 0.1), (0, 0, rz))
    for sx in (-0.5, 0.5):
        B["wood"].box(P(sx, 0, 0.95), (0.05, 1.8, 0.35), (0, 0, rz))
        B["wood"].cyl(P(sx * 1.15, -0.2, 0.45), 0.45, 0.06, (0, 90, rz), seg=14)
        B["rust"].cyl(P(sx * 1.15, -0.2, 0.45), 0.08, 0.1, (0, 90, rz), seg=8)
    B["wood"].seg(P(-0.3, 0.9, 0.75), P(-0.3, 2.0, 0.55), 0.05); B["wood"].seg(P(0.3, 0.9, 0.75), P(0.3, 2.0, 0.55), 0.05)
    for k in range(3):
        crate(B, P(rnd.uniform(-0.2, 0.2), -0.5 + k * 0.5, 1.05), 0.45, rz + rnd.uniform(-10, 10))


def walkway(B, y, z, w=1.4):
    B["rust"].box((0, y, z), (2 * SW, w, 0.12))
    for sy in (-w / 2, w / 2):
        B["rust"].box((0, y + sy, z + 1.0), (2 * SW, 0.06, 0.06))
        B["rust"].box((0, y + sy, z - 0.35), (2 * SW, 0.08, 0.1))
        n = 12
        for k in range(n + 1):
            x = -SW + k * 2 * SW / n
            B["rust"].box((x, y + sy, z + 0.5), (0.05, 0.05, 1.0))
            if k < n:
                B["rust"].seg((x, y + sy, z - 0.35), (x + 2 * SW / n, y + sy, z), 0.04)
    B["iron"].cyl((0, y + w / 2 + 0.3, z - 0.6), 0.12, 2 * SW, (0, 90, 0), seg=8)


def stair(B, side, u, zt, flights=3):
    for f in range(flights):
        z0 = f * zt / flights; z1 = (f + 1) * zt / flights
        a = u + (0 if f % 2 == 0 else 3.0); b = u + (3.0 if f % 2 == 0 else 0)
        B["rust"].seg(W(side, a, 0.9, z0 + 0.05), W(side, b, 0.9, z1), 0.12)
        B["rust"].seg(W(side, a, 1.5, z0 + 0.9), W(side, b, 1.5, z1 + 0.9), 0.04)
        for k in range(8):
            t = (k + 0.5) / 8
            B["rust"].box(W(side, a + (b - a) * t, 0.9, z0 + (z1 - z0) * t), S(0.25, 1.2, 0.05))
        B["rust"].box(W(side, b, 0.9, z1), S(1.2, 1.3, 0.08))
        B["rust"].box(W(side, b, 1.55, z1 + 0.5), S(1.2, 0.05, 1.0))
        B["rust"].seg(W(side, b, 1.5, z1), W(side, b, 0.0, z1 - 1.0), 0.06)


def pipes_along(B, side, u0, u1, z, r=0.14):
    B["rust"].cyl(W(side, (u0 + u1) / 2, 0.35, z), r, u1 - u0, (90, 0, 0), seg=10)
    for u in range(int(u0) + 2, int(u1), 4):
        B["iron"].box(W(side, u, 0.15, z), S(0.08, 0.35, 0.4))
        B["rust"].cyl(W(side, u, 0.35, z), r + 0.03, 0.12, (90, 0, 0), seg=10)


def text(Cp, name, body, size, loc, rot, mat, extrude=0.015):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = extrude
    o = bpy.data.objects.new(name, cu); Cp.objects.link(o); cu.materials.append(mat)
    o.location = loc; o.rotation_euler = rot
    return o


# ============================================================ set pieces
def bakery(B, M, Cp, u0, L):
    side = -1; D = 6.0
    wbox(B["wood"], side, u0 + L / 2, -D / 2, 0.02, L, D, 0.04)
    wbox(B["plaster2"], side, u0 + L / 2, -D - 0.1, GF / 2, L, 0.2, GF)
    for uu in (u0, u0 + L):
        wbox(B["brickred"], side, uu, -D / 2, GF / 2, 0.3, D, GF)
    wbox(B["wood"], side, u0 + L / 2, -D / 2, GF - 0.1, L, D, 0.2)
    for k in range(4):
        wbox(B["wood2"], side, u0 + 1 + k * 2, -D / 2, GF - 0.3, 0.2, D, 0.25)
    uw0, uw1 = u0 + 0.3, u0 + 4.2
    uh0, uh1 = u0 + 4.5, u0 + L - 0.3
    wbox(B["shutter_r"], side, (uw0 + uw1) / 2, 0.0, 0.45, uw1 - uw0, 0.3, 0.9)
    wbox(B["shutter_r"], side, (uw0 + uw1) / 2, 0.0, GF - 0.45, uw1 - uw0, 0.3, 0.9)
    for uu in (uw0, uw0 + (uw1 - uw0) / 3, uw0 + 2 * (uw1 - uw0) / 3, uw1):
        wbox(B["shutter_r"], side, uu, 0.0, GF / 2, 0.12, 0.3, GF)
    wbox(B["shutter_r"], side, (uw0 + uw1) / 2, 0.0, 1.55 + 0.0, uw1 - uw0, 0.32, 0.08)
    g = Batch(); g.box(W(side, (uw0 + uw1) / 2, -0.02, 2.0), S(uw1 - uw0, 0.02, 2.1))
    gm = flat("ShopWindowGlass", (0.9, 0.75, 0.6), 0.25, alpha=0.1)
    try: gm.surface_render_method = "BLENDED"
    except Exception: pass
    o = g.finish("Bakery_window_glass", gm, Cp); o.visible_shadow = False
    wbox(B["wood2"], side, (uw0 + uw1) / 2, -0.4, 0.95, uw1 - uw0 - 0.2, 0.6, 0.06)
    for k in range(9):
        loaf(B, W(side, uw0 + 0.4 + k * 0.4, -0.4 + rnd.uniform(-0.12, 0.12), 1.06), 0.11, (1.7, 0.85, 0.65), rot=(0, 0, rnd.uniform(-20, 20)))
    wbox(B["wood2"], side, (uw0 + uw1) / 2, -0.4, 1.45, uw1 - uw0 - 0.2, 0.5, 0.05)
    for k in range(7):
        loaf(B, W(side, uw0 + 0.5 + k * 0.5, -0.4, 1.58), 0.1, (1.0, 1.0, 0.7))
    wbox(B["shutter_r"], side, uh1 + 0.15, 0.0, GF / 2, 0.3, 0.3, GF)
    wbox(B["shutter_r"], side, (uh0 + uh1) / 2, 0.0, GF - 0.35, uh1 - uh0 + 0.3, 0.3, 0.7)
    cl = uh1 - uh0
    wbox(B["wood"], side, (uh0 + uh1) / 2, -0.25, COUNTER_Z / 2 - 0.03, cl, 0.6, COUNTER_Z - 0.06)
    top = Batch(); top.box(W(side, (uh0 + uh1) / 2, -0.15, COUNTER_Z - 0.03), S(cl + 0.1, 0.9, 0.06))
    cm = toon("CounterOak", srgb("#8a6440"), srgb("#3a2828"), rim=(1.0, 0.75, 0.45), rim_amt=0.5, paint=0.2)
    planks(cm, width=0.3, axis="Y", var=0.15)
    top.finish("Bakery_counter_top", cm, Cp)
    wbox(B["wood2"], side, (uh0 + uh1) / 2, -0.58, COUNTER_Z + 0.03, cl, 0.06, 0.06)
    fl = Batch()
    for k in range(380):
        s_ = rnd.uniform(0.001, 0.0028)
        fl.box(W(side, uh0 + rnd.uniform(0.2, cl * 0.6), rnd.uniform(-0.5, 0.2), COUNTER_Z + 0.0004), (s_, s_ * 0.8, 0.0004))
    fl.finish("Bakery_flour_dust", M["flour"], Cp)
    ru = uh1 - 0.35
    for k in range(4):
        wbox(B["wood2"], side, ru, -0.3, COUNTER_Z + 0.08 + k * 0.28, 0.5, 0.5, 0.03)
        for q in range(2):
            loaf(B, W(side, ru - 0.1 + q * 0.2, -0.3, COUNTER_Z + 0.16 + k * 0.28), 0.08, (1.0, 1.5, 0.7))
    for sx in (-0.24, 0.24):
        for sv in (-0.06, -0.54):
            wbox(B["wood2"], side, ru + sx, sv, COUNTER_Z + 0.55, 0.03, 0.03, 1.1)
    hl = Batch(); hl.sphere(W(side, uh0 + 1.6, -0.35, COUNTER_Z + 0.08), 0.13, (1.8, 0.85, 0.65), seg=14, rings=9)
    hl.sphere(W(side, uh0 + 0.85, -0.42, COUNTER_Z + 0.07), 0.11, (1.7, 0.8, 0.6), seg=14, rings=9, rot=(0, 0, 30))
    hl.sphere(W(side, uh0 + 1.2, -0.25, COUNTER_Z + 0.06), 0.09, (1.0, 1.0, 0.7), seg=14, rings=9)
    hl.finish("Bakery_loaf_hero", M["bread"], Cp, smooth=True)
    for (uu, vv, rr, sc3, zz, rz_) in ((uh0 + 1.6, -0.35, 0.13, (1.8, 0.85, 0.65), 0.08, 0), (uh0 + 0.85, -0.42, 0.11, (1.7, 0.8, 0.6), 0.07, 30)):
        mm = Batch.mat(W(side, uu, vv, COUNTER_Z + zz), (0, 0, rz_))          # diagonal scores hugging the crust
        ax, ay, az = rr * sc3[0], rr * sc3[1], rr * sc3[2]
        for k in range(4):
            t = (k - 1.5) * 0.42 * ax
            pts = []
            for q in range(7):
                f = (q / 6 - 0.5) * 1.3
                x, y = t + f * 0.35 * ay, f * ay
                pts.append(mm @ Vector((x, y, az * math.sqrt(max(0.0, 1 - (x / ax) ** 2 - (y / ay) ** 2)) + 0.003)))
            for p0, p1 in zip(pts, pts[1:]):
                B["crust"].seg(p0, p1, 0.011)
    sc_ = Batch(); sx_ = uh0 + 0.25; sv_ = -0.4                                           # brass pan scale
    sc_.box(W(side, sx_, sv_, COUNTER_Z + 0.02), (0.14, 0.24, 0.04))
    sc_.cyl(W(side, sx_, sv_, COUNTER_Z + 0.17), 0.012, 0.28, seg=10)
    sc_.box(W(side, sx_, sv_, COUNTER_Z + 0.31), S(0.36, 0.02, 0.015))
    for d_ in (-0.17, 0.17):
        sc_.cyl(W(side, sx_ + d_, sv_, COUNTER_Z + 0.12), 0.08, 0.02, seg=18, r2=0.09)
        for q in range(3):
            a_ = q * 2.094
            sc_.seg(W(side, sx_ + d_, sv_, COUNTER_Z + 0.31), W(side, sx_ + d_ + 0.08 * math.cos(a_), sv_ + 0.08 * math.sin(a_), COUNTER_Z + 0.13), 0.003)
    sc_.finish("Bakery_scale", M["brass"], Cp, smooth=True)
    st = Batch()
    for k in range(40):                                                                  # knife scores / worn grain
        a0 = W(side, uh0 + rnd.uniform(0.1, cl - 0.6), rnd.uniform(-0.55, 0.25), COUNTER_Z + 0.0008)
        st.seg(a0, a0 + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.12, 0.12), 0)), 0.0009)
    sm = toon("CounterWear", srgb("#74502f"), srgb("#3a2620"), rim_amt=0.1, paint=0.4)
    st.finish("Bakery_counter_wear", sm, Cp)
    bk = Batch(); bc = W(side, uh0 + 0.2, -0.05, COUNTER_Z)                               # basket of rolls
    bk.cyl(bc + Vector((0, 0, 0.05)), 0.13, 0.1, seg=16, r2=0.16)
    bk.finish("Bakery_basket", M["wood2"], Cp)
    for k in range(6):
        loaf(B, bc + Vector((rnd.uniform(-0.07, 0.07), rnd.uniform(-0.07, 0.07), 0.12)), 0.045, (1.2, 1.0, 0.8))
    B["iron"].box(W(side, uh0 + 1.35, -0.15, COUNTER_Z + 0.006), S(0.22, 0.025, 0.006))     # bread knife
    B["wood"].box(W(side, uh0 + 1.2, -0.15, COUNTER_Z + 0.01), S(0.1, 0.03, 0.02))
    Cc = collection("Coins", Cp)
    base = W(side, uh0 + 0.55, 0.0, COUNTER_Z + 0.002)
    for k in range(5):
        me = bpy.data.meshes.new(f"Coin_{k + 1:02d}")
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.026, radius2=0.026, depth=0.004)
        for f in [f for f in bm.faces if abs(f.normal.z) > 0.9]:            # raised rim, recessed field, embossed head
            sgn = 1 if f.normal.z > 0 else -1
            r1 = bmesh.ops.inset_region(bm, faces=[f], thickness=0.0032)
            bmesh.ops.translate(bm, vec=(0, 0, -0.0006 * sgn), verts=list(f.verts))
            r2 = bmesh.ops.inset_region(bm, faces=[f], thickness=0.007)
            bmesh.ops.translate(bm, vec=(0, 0, 0.0006 * sgn), verts=list(f.verts))
            bmesh.ops.translate(bm, vec=(0.0025, 0, 0), verts=list(f.verts))
        bm.to_mesh(me); bm.free()
        for pl in me.polygons: pl.use_smooth = abs(pl.normal.z) < 0.5
        c = bpy.data.objects.new(me.name, me); Cc.objects.link(c); me.materials.append(M["coin"])
        c.location = base + Vector((0, 0.03 + k * 0.062, 0)); c.rotation_euler = (0, 0, R(rnd.uniform(0, 360)))
    c.location = base + Vector((0.03, 4 * 0.062 + 0.07, 0.026 - 0.002)); c.rotation_euler = (R(80), R(12), R(20))   # rolling, leaning
    WALL_LIGHTS.append((base + Vector((-0.5, 0.25, 0.45)), 6, (1.0, 0.8, 0.55)))      # rim kick on the coin edges from inside
    COIN_HAND[:] = [base]
    e = bpy.data.objects.new("CoinRoll_path", None); Cc.objects.link(e)
    e.location = base + Vector((0, 0.2, 0)); e.empty_display_type = "SINGLE_ARROW"; e.empty_display_size = 0.15
    e.rotation_euler = (R(-90), 0, 0)
    e["note"] = "080: coins counted along +Y; Coin_05 rolls along +Y on the flat oak top, wobbles, falls on the baker's side"
    for k in range(3):
        rx = u0 + 1.2 + k * 1.3
        for s in range(5):
            wbox(B["wood2"], side, rx, -D + 0.45, 0.35 + s * 0.45, 1.1, 0.6, 0.04)
            for q in range(4):
                loaf(B, W(side, rx - 0.38 + q * 0.25, -D + 0.45 + rnd.uniform(-0.1, 0.1), 0.45 + s * 0.45), 0.1, (1.3, 0.9, 0.7))
        for sx in (-0.55, 0.55):
            wbox(B["wood"], side, rx + sx, -D + 0.45, 1.15, 0.05, 0.6, 2.3)
    ou = u0 + L - 1.8
    wbox(B["brickred"], side, ou, -D + 1.0, 1.0, 2.4, 1.8, 2.0)
    wbox(B["brickred"], side, ou, -D + 1.0, 2.5, 1.4, 1.2, 1.2)
    wbox(B["oven"], side, ou, -D + 1.92, 0.85, 0.8, 0.04, 0.5)
    wbox(B["iron"], side, ou, -D + 1.95, 0.85, 1.0, 0.04, 0.08)
    sacks(B, W(side, u0 + 5.0, -D + 2.5, 0.0), 3)
    wbox(B["iron"], side, u0 + 2.2, -D + 0.08, 3.0, 1.2, 0.04, 0.6)
    for k in range(2):
        lp = W(side, u0 + 2 + k * 3.5, -1.5, GF - 0.9)
        B["iron"].seg(lp + Vector((0, 0, 0.7)), lp + Vector((0, 0, 0.1)), 0.02)
        B["brass"].cyl(lp + Vector((0, 0, 0.08)), 0.2, 0.12, seg=12, r2=0.05)
        B["bulb"].sphere(lp, 0.07, seg=8, rings=5)
    text(Cp, "shop_BAKERY", "BAKERY", 0.42, W(side, (uh0 + uh1) / 2 - 2, 0.17, GF - 0.35), (R(90), 0, R(90)), M["gilt"])
    return [(W(side, (uh0 + uh1) / 2, -0.6, GF - 0.55), 160, (1.0, 0.62, 0.3), 0.3),
            (W(side, ou, -D + 2.4, 0.9), 120, (1.0, 0.42, 0.12), 0.2),
            (W(side, u0 + 2.2, -2.5, GF - 0.6), 140, (1.0, 0.6, 0.3), 0.3)]


MEAT_DIR = os.path.join(HERE, "props_tracked")
MEAT_SIZE = {"ham": 0.55, "fowl": 0.62, "ribs": 0.62, "sausage": 0.85}   # longest extent in metres
_MEAT_TPL = {}
MEAT_LIE = {"ham": 90, "fowl": 90, "ribs": -90, "sausage": 90}   # X tilt when laid on the slab


def _meat_template(kind):
    """import props_tracked/meat_<kind>.glb once (Tripo text-to-model), join to one mesh, normalise to MEAT_SIZE with the
    origin at the top-centre of its vertical (hanging) extent; returns the template object (unlinked) or None."""
    if kind in _MEAT_TPL: return _MEAT_TPL[kind]
    path = os.path.join(MEAT_DIR, f"meat_{kind}.glb")
    if not os.path.exists(path):
        print(f"meat_{kind}.glb missing"); _MEAT_TPL[kind] = None; return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    bpy.context.view_layer.update()
    for o in meshes:                                     # bake transforms into mesh data, then join
        o.data = o.data.copy() if o.data.users > 1 else o.data
        o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4)
    tpl = meshes[0]
    if len(meshes) > 1:
        bm = bmesh.new()
        for o in meshes: bm.from_mesh(o.data)
        bm.to_mesh(tpl.data); bm.free()
    for o in new:
        if o is not tpl: bpy.data.objects.remove(o, do_unlink=True)
    me = tpl.data
    if kind == "ribs":                                   # Tripo delivers the rack lying flat: stand it on end to hang
        me.transform(Matrix.Rotation(R(90), 4, "X"))
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    dim = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    f = MEAT_SIZE[kind] / dim
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -max(zs))))
    me.transform(Matrix.Diagonal((f, f, f, 1)))
    for p in me.polygons: p.use_smooth = True
    for c in tpl.users_collection: c.objects.unlink(tpl)
    tpl.name = f"meat_{kind}_tpl"
    for sl in tpl.material_slots:                         # wet glisten on raw meat
        m = sl.material
        if not m or not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                r = n.inputs["Roughness"]
                if not r.is_linked: r.default_value = 0.4
                n.inputs["Specular IOR Level"].default_value = 0.55
                try: n.inputs["Subsurface Weight"].default_value = 0.08
                except KeyError: pass
    _MEAT_TPL[kind] = tpl
    return tpl


def meat_prop(Cp, kind, loc, rz=0.0, hang=True, lie=False):
    """place a linked copy of a butcher meat prop: hang=True -> top of the piece at loc (on a hook);
    lie=True -> laid flat on a surface at height loc.z."""
    tpl = _meat_template(kind)
    if tpl is None: return None
    o = tpl.copy(); o.name = f"Meat_{kind}"; Cp.objects.link(o)
    o.rotation_mode = "XYZ"                               # glTF import leaves quaternion mode; Euler tilt needs XYZ
    o.visible_shadow = True
    if lie:
        o.rotation_euler = (R(MEAT_LIE.get(kind, 90)), 0, R(rz))   # vertical (hanging) extent -> lying along the slab
        o.location = loc
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(p.x for p in pts) / 8; cy = sum(p.y for p in pts) / 8; mz = min(p.z for p in pts)
        o.location += Vector((loc[0] - cx, loc[1] - cy, loc[2] - mz))
    else:
        o.location = loc; o.rotation_euler = (0, 0, R(rz))
    return o



def butcher(B, M, Cp, u0, L):
    side = 1; D = 4.5
    wbox(B["stone"], side, u0 + L / 2, -D / 2, 0.02, L, D, 0.04)
    wbox(B["plaster"], side, u0 + L / 2, -D, GF / 2, L, 0.2, GF)
    for uu in (u0, u0 + L):
        wbox(B["brick2"], side, uu, -D / 2, GF / 2, 0.3, D, GF)
    wbox(B["wood"], side, u0 + L / 2, -D / 2, GF - 0.1, L, D, 0.2)
    wbox(B["shutter_g"], side, u0 + L / 2, 0.0, GF - 0.35, L, 0.3, 0.7)
    for r in range(8):
        for q in range(int(L / 0.3)):
            if rnd.random() < 0.85:
                wbox(B["fat"], side, u0 + 0.15 + q * 0.3, -D + 0.12, 0.2 + r * 0.3, 0.28, 0.02, 0.28)
    wbox(B["stone"], side, u0 + L / 2, -0.4, 0.5, L - 1.0, 0.8, 1.0)
    wbox(B["fat"], side, u0 + L / 2, -0.4, 1.02, L - 0.9, 0.9, 0.05)
    B["iron"].seg(W(side, u0 + 0.5, 1.1, 2.85), W(side, u0 + L - 0.5, 1.1, 2.85), 0.06)
    for k in range(9):
        hu = u0 + 0.8 + k * 0.68
        B["iron"].seg(W(side, hu, 1.1, 2.85), W(side, hu, 1.1, 2.62), 0.012)                         # S-hook
        B["iron"].seg(W(side, hu, 1.1, 2.62), W(side, hu + 0.04, 1.1, 2.58), 0.012)
        kind = ("ham", "fowl", "ribs", "sausage", "ham", "fowl", "ribs", "fowl", "ham")[k]
        meat_prop(Cp, kind, W(side, hu, 1.1, 2.60), rz=rnd.uniform(-25, 25) + 90, hang=True)
    for k in range(3):                                            # sausage strings on the back wall
        hu = u0 + 1.0 + k * 0.55
        B["iron"].seg(W(side, hu, -D + 0.45, 2.75), W(side, hu, -D + 0.12, 2.75), 0.012)
        meat_prop(Cp, "sausage", W(side, hu, -D + 0.45, 2.75), rz=90 + rnd.uniform(-15, 15), hang=True)
    for k in range(2):                                            # hams on the back wall hooks
        hu = u0 + L - 1.2 - k * 0.7
        B["iron"].seg(W(side, hu, -D + 0.4, 2.85), W(side, hu, -D + 0.12, 2.85), 0.012)
        meat_prop(Cp, "ham", W(side, hu, -D + 0.4, 2.85), rz=90 + rnd.uniform(-20, 20), hang=True)
    cz = COUNTER_Z + 0.025                                        # on the marble slab: rib racks, a ham, a fowl, sausage
    meat_prop(Cp, "ribs", W(side, u0 + 1.2, -0.4, cz), rz=80, lie=True)
    meat_prop(Cp, "ribs", W(side, u0 + 2.1, -0.35, cz), rz=100, lie=True)
    meat_prop(Cp, "ham", W(side, u0 + 3.2, -0.45, cz), rz=15, lie=True)
    meat_prop(Cp, "fowl", W(side, u0 + 4.3, -0.4, cz), rz=-70, lie=True)
    meat_prop(Cp, "sausage", W(side, u0 + 5.3, -0.4, cz), rz=10, lie=True)
    meat_prop(Cp, "ribs", W(side, u0 + 6.0, -0.45, cz), rz=95, lie=True)
    lp = W(side, u0 + L / 2, -1.0, GF - 0.5)
    B["bulb"].sphere(lp, 0.09, seg=8, rings=5)
    text(Cp, "shop_BUTCHER", "BUTCHER", 0.42, W(side, u0 + L / 2, 0.17, GF - 0.35), (R(90), 0, R(-90)), M["gilt"])
    return [(lp - Vector((0, 0, 0.2)), 150, (1.0, 0.7, 0.4), 0.3)]


def shadow_sign(B, Cp, M, side=1, u=73.0):
    z = 3.6
    B["iron"].seg(W(side, u, 0.0, z + 1.4), W(side, u, 2.6, z + 1.4), 0.07)
    B["iron"].seg(W(side, u, 0.0, z - 0.4), W(side, u, 1.6, z + 1.4), 0.05)
    wbox(B["iron"], side, u, 1.45, z + 0.55, 0.1, 2.3, 1.45)
    for face in (-1, 1):
        for txt, zz, sz, mat in (("SHADOWS", z + 0.85, 0.36, M["neon"]), ("PURCHASED", z + 0.45, 0.3, M["neon"]),
                                 ("IMMEDIATE PAYMENT", z + 0.07, 0.15, M["neon_v"])):
            text(Cp, f"sign_{txt}_{face}", txt, sz, W(side, u - face * 0.06, 1.45, zz), (R(90), 0, R(0 if face > 0 else 180)), mat, 0.008)
        for (a, b) in (((0.35, z - 0.12), (2.55, z - 0.12)), ((0.35, z + 1.22), (2.55, z + 1.22)), ((0.35, z - 0.12), (0.35, z + 1.22)), ((2.55, z - 0.12), (2.55, z + 1.22))):
            B["neon"].seg(W(side, u - face * 0.06, a[0], a[1]), W(side, u - face * 0.06, b[0], b[1]), 0.025)
    wbox(B["neon_v"], side, u + 1.2, 0.05, 2.6, 0.7, 0.03, 0.05)
    return [(W(side, u, 1.45, z + 0.6), 220, (0.25, 1.0, 0.85), 0.6), (W(side, u + 0.0, -3.0, 2.5), 250, (0.55, 0.3, 1.0), 1.5)]


def factory_gate(B, Cp, M, y=-5.0):
    for sx in (-1, 1):
        B["gateiron"].box((sx * 4.2, y, 3.5), (1.1, 1.1, 7.0))
        B["stone"].box((sx * 4.2, y, 7.15), (1.9, 1.9, 0.3))
        B["iron"].sphere((sx * 4.2, y, 7.6), 0.45, seg=10, rings=6)
        B["brickred"].box((sx * 9.0, y, 3.2), (8.0, 1.0, 6.4))
    B["gateiron"].box((0, y, 6.6), (6.8, 0.25, 0.6))
    B["gateiron"].box((0, y, 5.9), (6.8, 0.12, 0.12))
    for sx in (-1, 1):                         # two leaves swung open toward the camera side
        hinge = Vector((sx * 3.4, y, 0)); ang = R(40 if sx < 0 else 55)
        dirv = Vector((-sx * math.cos(ang), -math.sin(ang), 0))
        for k in range(15):
            p = hinge + dirv * (k * 0.22 + 0.05)
            B["gateiron"].box((p.x, p.y, 2.6), (0.05, 0.05, 5.2))
        for zz in (0.3, 2.6, 4.9):
            b = hinge + dirv * 3.2
            B["gateiron"].seg((hinge.x, hinge.y, zz), (b.x, b.y, zz), 0.09)
    text(Cp, "Gate_sign", "VEYR FOUNDRY No 4", 0.36, (0, y - 0.15, 6.6), (R(90), 0, 0), M["gilt"], 0.02)
    # foundry yard behind the camera: furnace glow spilling through
    B["furnace"].box((0, y - 14, 3), (8, 0.3, 5))
    return [(Vector((0, y - 10, 3.5)), 110, (1.0, 0.5, 0.25), 2.0)]


def carriage(B, x=-0.6, y=50.0, rz=180):
    """Upper City steam carriage (director-locked design, 110): egg/teardrop polished-wood coach body with gilt bands,
    glass windows onto red velvet, numbered plate; bronze mechanical chassis with ONE huge spoked rear drive wheel
    (gear ring + chain), small front wheels on long curved iron arms, exposed gears, pistons, pipes, low steam. No horses.
    Local frame: +Y = forward."""
    m = Batch.mat((x, y, 0), (0, 0, rz))
    P = lambda a, b, c: m @ Vector((a, b, c))
    # --- coach body: teardrop = big egg + tapering tail, gilt hoops, cream belly band
    B["polwood"].sphere(P(0, 0.2, 1.75), 1.0, (0.82, 1.55, 0.82), seg=28, rings=16)
    B["polwood"].sphere(P(0, -1.0, 1.85), 1.0, (0.55, 0.9, 0.6), seg=24, rings=12)
    for k, yy in enumerate((-0.9, -0.2, 0.55, 1.2)):
        rr = 0.82 * math.sqrt(max(0.05, 1 - ((yy - 0.2) / 1.6) ** 2))
        B["gilt"].cyl(P(0, yy, 1.75), rr + 0.02, 0.05, (90, 0, rz), seg=28)
    B["cream"].cyl(P(0, 0.2, 1.75), 0.835, 0.05, (0, 0, rz), seg=28)   # cream waist line
    B["gilt"].sphere(P(0, 0.2, 2.58), 0.07, (1, 1, 1.6))                                            # crown finial
    # windows: glass panes glowing onto red velvet interior
    for sx in (-1, 1):
        for wy in (-0.15, 0.65):
            B["velvet"].sphere(P(sx * 0.77, wy, 1.95), 0.3, (0.12, 1.0, 0.85), seg=16, rings=8)
            B["gilt"].sphere(P(sx * 0.775, wy, 1.95), 0.33, (0.08, 1.05, 0.9), seg=16, rings=8)
        B["gilt"].sphere(P(sx * 0.8, -0.65, 1.55), 0.1, (0.3, 1, 1))                                   # door crest
        B["brass"].seg(P(sx * 0.7, 1.4, 2.0), P(sx * 0.85, 1.6, 2.15), 0.03)                          # lamps
        B["brass"].cyl(P(sx * 0.85, 1.62, 2.2), 0.08, 0.22, (0, 0, rz), seg=10, r2=0.1)
        B["bulb"].cyl(P(sx * 0.85, 1.62, 2.2), 0.065, 0.15, (0, 0, rz), seg=10)
    B["velvet"].sphere(P(0, 1.55, 1.95), 0.32, (1.0, 0.12, 0.6), seg=16, rings=8)                    # front glass
    # --- bronze chassis spine + rear drive wheel (huge, single, centred), gear ring + chain
    B["bronze"].seg(P(0, 2.4, 0.55), P(0, -1.6, 0.95), 0.14)
    B["bronze"].box(P(0, -0.2, 0.9), (0.9, 2.2, 0.16), (0, 0, rz))
    wc = P(0, -1.75, 1.05); R0 = 1.05
    for k in range(36):
        a0 = 2 * math.pi * k / 36; a1 = 2 * math.pi * (k + 1) / 36
        B["bronze"].seg(P(0, -1.75 + R0 * math.cos(a0), 1.05 + R0 * math.sin(a0)), P(0, -1.75 + R0 * math.cos(a1), 1.05 + R0 * math.sin(a1)), 0.09)
        B["iron"].seg(P(0.0, -1.75 + (R0 + 0.06) * math.cos(a0), 1.05 + (R0 + 0.06) * math.sin(a0)),
                      P(0.0, -1.75 + (R0 + 0.06) * math.cos(a1), 1.05 + (R0 + 0.06) * math.sin(a1)), 0.07)    # tyre
    for k in range(16):
        a0 = 2 * math.pi * k / 16
        B["gilt"].seg(wc, P(0, -1.75 + R0 * math.cos(a0), 1.05 + R0 * math.sin(a0)), 0.03)
    for k in range(30):                                                                              # gear ring
        a0 = 2 * math.pi * k / 30
        B["brass"].box(P(0.1, -1.75 + 0.55 * math.cos(a0), 1.05 + 0.55 * math.sin(a0)), (0.06, 0.07, 0.07), (math.degrees(a0), 0, rz))
    B["brass"].cyl(P(0.1, -1.75, 1.05), 0.5, 0.05, (0, 90, rz), seg=30)
    B["gilt"].cyl(wc, 0.14, 0.4, (0, 90, rz), seg=14)
    sp = (-0.35, 0.75)                                                                               # drive sprocket + chain
    B["brass"].cyl(P(0.12, sp[0], sp[1]), 0.16, 0.06, (0, 90, rz), seg=14)
    for t in (0.52, -0.52):
        a_ = P(0.14, sp[0], sp[1] + t * 0.3); b_ = P(0.14, -1.75, 1.05 + t)
        n = 14
        for q in range(n):
            B["iron"].box(a_.lerp(b_, (q + 0.5) / n), (0.03, 0.06, 0.03), (0, 0, rz))
    # --- front wheels on long curved iron arms
    for sx in (-1, 1):
        pts = [P(sx * 0.35, 0.8, 0.95), P(sx * 0.6, 1.6, 0.95), P(sx * 0.75, 2.2, 0.75), P(sx * 0.8, 2.55, 0.45)]
        for a_, b_ in zip(pts, pts[1:]):
            B["iron"].seg(a_, b_, 0.07)
        fc = P(sx * 0.85, 2.55, 0.42)
        for k in range(20):
            a0 = 2 * math.pi * k / 20; a1 = 2 * math.pi * (k + 1) / 20
            B["iron"].seg(P(sx * 0.85, 2.55 + 0.42 * math.cos(a0), 0.42 + 0.42 * math.sin(a0)), P(sx * 0.85, 2.55 + 0.42 * math.cos(a1), 0.42 + 0.42 * math.sin(a1)), 0.06)
        for k in range(10):
            a0 = 2 * math.pi * k / 10
            B["gilt"].seg(fc, P(sx * 0.85, 2.55 + 0.4 * math.cos(a0), 0.42 + 0.4 * math.sin(a0)), 0.02)
        B["gilt"].cyl(fc, 0.07, 0.12, (0, 90, rz), seg=10)
        # pistons + pipes along the chassis
        B["bronze"].cyl(P(sx * 0.42, -0.2, 0.95), 0.1, 0.9, (90, 0, rz), seg=12)
        B["iron"].seg(P(sx * 0.42, -0.65, 0.95), P(sx * 0.3, -1.75, 1.05), 0.035)
        B["brass"].seg(P(sx * 0.3, 0.6, 1.25), P(sx * 0.45, -0.4, 1.0), 0.045)
        B["brass"].seg(P(sx * 0.45, -0.4, 1.0), P(sx * 0.45, -0.9, 0.7), 0.045)
        for gy, gr in ((0.3, 0.2), (-0.9, 0.14)):                                                    # exposed gears
            B["brass"].cyl(P(sx * 0.5, gy, 0.75), gr, 0.05, (0, 90, rz), seg=16)
            for k in range(12):
                a0 = 2 * math.pi * k / 12
                B["brass"].box(P(sx * 0.5, gy + (gr + 0.02) * math.cos(a0), 0.75 + (gr + 0.02) * math.sin(a0)), (0.05, 0.04, 0.04), (math.degrees(a0), 0, rz))
    # boiler drum under the tail, firebox glow, exhaust stack
    B["brass"].cyl(P(0, -0.9, 0.62), 0.28, 0.9, (90, 0, rz), seg=16)
    B["furnace"].box(P(0, -1.36, 0.6), (0.2, 0.03, 0.12), (0, 0, rz))
    B["brass"].cyl(P(0.4, -1.2, 2.3), 0.06, 1.0, (0, 0, rz), seg=10, r2=0.1)
    # numbered plate on the tail
    B["cream"].box(P(0, -1.88, 1.75), (0.36, 0.03, 0.16), (0, 0, rz))
    WALL_LIGHTS.extend([(P(-0.85, 1.85, 2.2), 70, (1.0, 0.72, 0.4)), (P(0.85, 1.85, 2.2), 70, (1.0, 0.72, 0.4)),
                        (P(0, -1.5, 0.6), 20, (1.0, 0.4, 0.12)), (P(0, 0.2, 1.9), 15, (1.0, 0.35, 0.25))])
    PLATES.append((P(0, -1.91, 1.75), rz))
    STEAM.append(P(0, -1.6, 0.35))
    return P(0, 1.3, 1.3), rz


PLATES = []
STEAM = []
COIN_HAND = []
BIRD = []
COACH_SEAT = []


def hero_carriage(Cp, M, xy, rz, length=4.5):
    """shot 110 hero: 03_Sets/props/carriage_tripo.glb (Tripo image-to-model from the director's reference), scaled to
    ~4.5 m, pivot bottom-centre; wet sheen + gold tint on its materials, lit lamps, rear steam. Returns (front, top, rear)."""
    path = os.path.join(HERE, "props", "carriage_tripo.glb")
    if not os.path.exists(path):
        print("carriage_tripo.glb missing"); return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    dim = hi - lo
    root = bpy.data.objects.new("Carriage_110", None); Cp.objects.link(root)
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        Cp.objects.link(o)
        if o.parent is None:
            o.parent = root
    s_ = length / max(dim.x, dim.y)
    long_axis_x = dim.x >= dim.y
    off = -Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in new:
        if o.parent is root:
            o.location = o.location + off
    root.scale = (s_, s_, s_)
    root.location = (xy[0], xy[1], 0.0)
    root.rotation_euler = (0, 0, R(rz + (90 if long_axis_x else 0)))
    for o in meshes:
        o.visible_shadow = True
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    r = n.inputs["Roughness"]
                    if not r.is_linked: r.default_value = 0.28
                    else:
                        mm = m.node_tree.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.55
                        src = r.links[0].from_socket; m.node_tree.links.new(src, mm.inputs[0]); m.node_tree.links.new(mm.outputs[0], r)
                    n.inputs["Coat Weight"].default_value = 0.6; n.inputs["Coat Roughness"].default_value = 0.08   # rain-wet lacquer
    bpy.context.view_layer.update()
    L = dim.y * s_ if not long_axis_x else dim.x * s_
    H = dim.z * s_
    fwd = Matrix.Rotation(R(rz), 3, "Z") @ Vector((0, 1, 0)); side_ = Matrix.Rotation(R(rz), 3, "Z") @ Vector((1, 0, 0))
    c0 = Vector((xy[0], xy[1], 0))
    front = c0 + fwd * L * 0.45; rear = c0 - fwd * L * 0.48
    lb = Batch()
    for sx in (-1, 1):
        lp = front + side_ * sx * 0.55 + Vector((0, 0, H * 0.55))
        lb.sphere(lp, 0.07, seg=10, rings=6)
        WALL_LIGHTS.append((lp + fwd * 0.15, 80, (1.0, 0.72, 0.4)))
    lb.finish("Carriage_lamps", M["bulb"], Cp)
    WALL_LIGHTS.append((c0 + Vector((0, 0, H * 0.6)), 20, (1.0, 0.35, 0.25)))      # warm velvet interior glow
    STEAM.append(rear + Vector((0, 0, 0.2)))
    # coachman's box seat: bounding box of the carriage verts in the front band (0.15..0.42 L along fwd) -> its top
    band = []
    for o in meshes:
        mw = o.matrix_world
        for v in list(o.data.vertices)[::3]:
            w = mw @ v.co; t = (w - c0).dot(fwd)
            if 0.15 * L < t < 0.42 * L and abs((w - c0).dot(side_)) < 0.5: band.append((t, w.z))
    if band:
        zs = sorted(z for _, z in band); ztop = zs[int(len(zs) * 0.9)]
        ts = [t for t, z in band if z > ztop - 0.15]; tm = sum(ts) / len(ts)
        COACH_SEAT[:] = [c0 + fwd * tm + Vector((0, 0, ztop)), fwd]
        print("COACH SEAT", COACH_SEAT, "L", L, "H", H)
    return front, c0 + Vector((0, 0, H)), rear, fwd




def scrap_bird(B, p):
    """040 hero toy: scrap-tin bird ~17 cm, body along +Y (head +Y), riveted tin wings raised in a V, cone beak, wire legs, wind-up key"""
    BIRD[:] = [Vector(p)]
    P = lambda x, y, z: Vector(p) + Vector((x, y, z))
    B["brass"].sphere(P(0, 0, 0), 0.05, (0.85, 1.45, 0.8), seg=16, rings=10)                     # tin-can body
    for k in range(5): B["rust"].cyl(P(0, -0.05 + k * 0.025, 0), 0.0435 - abs(k - 2) * 0.006, 0.004, (90, 0, 0), seg=16)   # seam bands
    B["brass"].sphere(P(0, 0.078, 0.035), 0.032, seg=14, rings=9)                                  # head
    B["iron"].cyl(P(0, 0.122, 0.032), 0.012, 0.035, (-90, 0, 0), seg=10, r2=0.0)                  # beak
    for sx in (-1, 1):
        B["iron"].sphere(P(sx * 0.024, 0.093, 0.045), 0.006, seg=8, rings=5)                     # rivet eyes
        for k in range(3):                                                                           # wing: 3 overlapping tin feathers
            B["rust" if k == 1 else "brass"].box(P(sx * (0.06 + k * 0.012), -0.005 - k * 0.018, 0.045 + k * 0.012),
                                                  (0.085, 0.05 - k * 0.006, 0.004), (0, sx * -35, sx * (8 + k * 6)))
        for k in range(3):
            B["iron"].sphere(P(sx * 0.045, 0.01 - k * 0.02, 0.035), 0.004, seg=6, rings=4)
        B["iron"].seg(P(sx * 0.015, 0.0, -0.035), P(sx * 0.018, 0.005, -0.075), 0.0025)        # wire legs
        B["iron"].seg(P(sx * 0.018, 0.005, -0.075), P(sx * 0.018, 0.03, -0.077), 0.0025)
    for k in range(3):                                                                               # tail fan
        B["rust"].box(P((k - 1) * 0.018, -0.09, 0.02), (0.016, 0.06, 0.003), (25, 0, (k - 1) * 18))
    B["iron"].cyl(P(0, -0.02, 0.05), 0.003, 0.03, seg=6)                                          # wind-up key
    B["brass"].box(P(0, -0.02, 0.068), (0.004, 0.03, 0.016))


def toy_bench(B, side, u):
    """040 insert: plank on a crate under the tin shelter; scrap tin bird toy, wire coil, cut tin, pliers"""
    c = W(side, u, 1.15, 0.62)
    B["wood2"].box(c, (0.55, 0.85, 0.04), (0, 0, 3))
    top = c.z + 0.02
    scrap_bird(B, W(side, u, 1.5, 0.74))
    for k in range(10):                                                                          # wire coil
        a0 = k * 0.6
        B["iron"].seg(Vector((c.x - 0.12 + 0.03 * math.cos(a0), c.y - 0.18 + 0.03 * math.sin(a0), top + 0.003)),
                      Vector((c.x - 0.12 + 0.03 * math.cos(a0 + 0.6), c.y - 0.18 + 0.03 * math.sin(a0 + 0.6), top + 0.003)), 0.003)
    for k in range(4):                                                                           # tin offcuts
        B[rnd.choice(("brass", "rust", "poster3"))].box(Vector((c.x + rnd.uniform(-0.15, 0.15), c.y + rnd.uniform(0.1, 0.3), top + 0.002)), (0.05, 0.03, 0.002), (0, 0, rnd.uniform(0, 90)))
    B["iron"].seg(Vector((c.x + 0.12, c.y - 0.2, top + 0.008)), Vector((c.x + 0.2, c.y - 0.12, top + 0.008)), 0.012)   # pliers
    B["iron"].seg(Vector((c.x + 0.12, c.y - 0.2, top + 0.008)), Vector((c.x + 0.21, c.y - 0.16, top + 0.008)), 0.012)
    WALL_LIGHTS.append((W(side, u - 0.6, 0.0, 1.6), 25, (1.0, 0.6, 0.3)))     # warm window spill on his fingers
    WALL_LIGHTS.append((W(side, u - 0.35, 0.9, 1.05), 12, (1.0, 0.7, 0.45)))   # warm key on hands + bird (040)


def scrap_shelter(B, side=1, u=7.0):
    fl = 1 if side > 0 else -1
    B["rust"].quad([W(side, u - 1.2, 0.0, 2.2), W(side, u + 1.2, 0.0, 2.2), W(side, u + 1.2, 1.5, 1.4), W(side, u - 1.2, 1.5, 1.4)][::fl])
    for k in (0, 2):                                   # no centre post: it would stand in front of the 040 bird
        wbox(B["rust"], side, u - 1.15 + k * 1.15, 1.5, 0.7, 0.05, 0.05, 1.4)
    crate(B, W(side, u - 0.9, 0.5, 0.3), 0.6); crate(B, W(side, u, 1.15, 0.3), 0.6)
    toy_bench(B, side, u)
    wbox(B["sack"], side, u, 0.5, 0.2, 1.6, 0.9, 0.1)
    for k in range(6):
        B[rnd.choice(("rust", "iron", "brass"))].cyl(W(side, u + rnd.uniform(-1, 1), rnd.uniform(0.2, 1.2), 0.22), 0.05, 0.14, seg=8)


# ============================================================ far: tenement hill (urban hill), cliff, Upper City
def far_city(B, Ccl, M):
    for row in range(16):
        y = 128 + row * 11.5; zb = row * 4.2
        x = -110
        while x < 110:
            w = rnd.uniform(6, 14); h = rnd.uniform(12, 28) * (1.8 if rnd.random() < 0.12 else 1.0) + zb
            d = rnd.uniform(8, 16)
            yy = y + rnd.uniform(-3, 3)
            B["far"].box((x + w / 2, yy, h / 2), (w, d, h))
            for f in range(int(h / 3.2)):
                if 1.5 + f * 3.2 < zb - 6: continue
                for k in range(int(w / 2.2)):
                    r = rnd.random()
                    if r < 0.14:
                        B["win_warm"].box((x + 1 + k * 2.2, yy - d / 2 - 0.05, 1.5 + f * 3.2), (0.9, 0.1, 1.3))
                    elif r < 0.45:
                        B["win_dark"].box((x + 1 + k * 2.2, yy - d / 2 - 0.05, 1.5 + f * 3.2), (0.9, 0.1, 1.3))
            B["slate"].box((x + w / 2, yy, h + 1.0), (w + 0.6, d * 0.7, 2.0))
            if rnd.random() < 0.35:
                B["brick2"].box((x + w / 2 + rnd.uniform(-2, 2), yy, h + 3.5), (1.2, 1.2, 6))
                if rnd.random() < 0.4: CHIMNEYS.append(Vector((x + w / 2, yy, h + 7)))
            if rnd.random() < 0.15:                         # iron walkway / stair link up the hill
                B["rust"].seg((x + w / 2, yy - d / 2, h * 0.6), (x + w / 2 + rnd.uniform(-6, 6), yy + 18 - 8, h * 0.6 + 4.5), 0.4)
            x += w + rnd.uniform(0, 2.5)
    for (x, y, h) in ((-30, 170, 60), (22, 210, 75), (-55, 260, 70), (45, 300, 90), (-12, 280, 95), (70, 190, 55)):
        B["brickred"].cyl((x, y, h / 2), 2.6, h, seg=14, r2=1.7)
        B["iron"].cyl((x, y, h), 2.0, 1.2, seg=14)
        B["furnace"].box((x, y - 2.0, 6), (2.5, 0.3, 3))
        CHIMNEYS.append(Vector((x, y, h + 3)))
    TOP = 140.0
    cl = Batch()
    for k in range(34):
        x0 = -300 + k * 18
        yy = 345 + 15 * math.sin(k * 0.7) + rnd.uniform(-6, 6)
        cl.box((x0 + 9, yy, TOP / 2 - 2), (19, 30 + rnd.uniform(0, 20), TOP + 4))
        for s in range(5):
            cl.box((x0 + 9, yy - 16 - rnd.uniform(0, 4), rnd.uniform(15, TOP - 15)), (rnd.uniform(6, 18), 6, rnd.uniform(4, 14)))
    cl.finish("Cliff", M["rock"], Ccl)
    U = Bank()
    U["lime"].box((0, 333, TOP + 4), (620, 6, 8))
    x = -300
    while x < 300:
        w = rnd.uniform(14, 30); h = rnd.uniform(14, 34); yy = 355 + rnd.uniform(0, 40)
        U["lime"].box((x + w / 2, yy, TOP + h / 2), (w, 18, h))
        U["copper"].box((x + w / 2, yy, TOP + h + 1.5), (w - 1, 14, 3))
        for f in range(int(h / 4.2)):
            for k in range(int(w / 3)):
                if rnd.random() < 0.7:
                    U["upper_lit"].box((x + 1.5 + k * 3, yy - 9.1, TOP + 3 + f * 4.2), (1.3, 0.2, 2.2))
        if rnd.random() < 0.2:
            U["copper"].sphere((x + w / 2, yy, TOP + h + 3), 7, (1, 1, 0.8), seg=14, rings=8)
        if rnd.random() < 0.25:
            U["lime"].box((x + w / 2, yy - 4, TOP + h + 12), (6, 6, 24))
            U["upper_lantern"].box((x + w / 2, yy - 4, TOP + h + 26), (3.5, 3.5, 4))
        x += w + rnd.uniform(1, 6)
    for k in range(-30, 31):
        U["upper_lantern"].box((k * 10, 330, TOP + 10), (1.8, 1.8, 2.6))
    for nm, b in U.items():
        b.finish(f"Upper_{nm}", M[nm], Ccl)
    lb = Batch()
    for sx in (-1, 1):
        lb.seg((60 + sx * 2, 317, 0), (60 + sx * 2, 330, TOP + 8), 0.6)
    for k in range(18):
        z = k * TOP / 18
        lb.seg((58, 317 + 13 * z / TOP, z), (62, 317 + 13 * (z + 9) / TOP, z + 9), 0.3)
    lb.box((60, 323, 70), (5, 5, 6))
    lb.finish("FreightLift", M["rust"], Ccl)
    return TOP


# ============================================================ atmosphere
def fog_volume(coll, name, loc, size, dens, color, aniso=0.2, noise=True, height=True, nscale=4.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc; o.scale = size
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    n.remove(n["Principled BSDF"])
    v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*color, 1); v.inputs["Anisotropy"].default_value = aniso
    tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 4
    l.new(tc.outputs["Generated"], nz.inputs["Vector"])
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs[0])
    hf = n.new("ShaderNodeMapRange"); hf.inputs["To Min"].default_value = 1.0; hf.inputs["To Max"].default_value = 0.15 if height else 1.0
    l.new(sep.outputs[2], hf.inputs["Value"])
    # soft ellipsoid edge so boxes never show
    sub = n.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    l.new(tc.outputs["Generated"], sub.inputs[0])
    ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; l.new(sub.outputs[0], ln.inputs[0])
    ed = n.new("ShaderNodeMapRange"); ed.inputs["From Min"].default_value = 0.5; ed.inputs["From Max"].default_value = 0.12
    l.new(ln.outputs["Value"], ed.inputs["Value"])
    nm = n.new("ShaderNodeMapRange"); nm.inputs["From Min"].default_value = 0.3; nm.inputs["From Max"].default_value = 0.7
    nm.inputs["To Min"].default_value = 0.45 if noise else 1.0; nm.inputs["To Max"].default_value = 1.3 if noise else 1.0
    l.new(nz.outputs["Fac"], nm.inputs["Value"])
    a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY"; l.new(hf.outputs[0], a.inputs[0]); l.new(nm.outputs[0], a.inputs[1])
    a2 = n.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; l.new(a.outputs[0], a2.inputs[0]); l.new(ed.outputs[0], a2.inputs[1])
    b = n.new("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = dens; l.new(a2.outputs[0], b.inputs[0])
    l.new(b.outputs[0], v.inputs["Density"])
    l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
    o.data.materials.append(m); o.display_type = "BOUNDS"
    return o


def smoke(coll, chim):
    """thick dark plumes leaning with the wind (ref: smoky skyline)"""
    for k, p in enumerate(chim):
        big = p.z > 40
        s = 7.0 if big else 1.4
        h = s * (9 if big else 6)
        o = fog_volume(coll, f"Smoke{k}", p + Vector((h * 0.25, h * 0.1, h * 0.45)), (s * 2.5, s * 2.5, h), 0.25 if big else 0.6,
                       (0.2, 0.19, 0.22), 0.2, height=True, nscale=3.0)
        o.rotation_euler = (R(rnd.uniform(-8, 8)), R(28 if big else 22), 0)


def rain(coll, M, boxes):
    b = Batch()
    for (x0, x1, y0, y1, z0, z1, n) in boxes:
        for k in range(n):
            p = Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1)))
            if any((p.xy - Vector(c)).length < 2.2 for c in CAM_POS): continue
            L = rnd.uniform(0.22, 0.45); t = 0.0025
            d = Vector((0.08, 0.02, -1)).normalized() * L
            for ax in (Vector((1, 0, 0)), Vector((0, 1, 0))):
                b.quad([p - ax * t, p + ax * t, p + ax * t + d, p - ax * t + d])
    o = b.finish("Rain", M["rain"], coll)
    o.visible_shadow = False


def laundry_lines(B, coll, M):
    lines = list(LAUNDRY)
    for y in (6, 21, 37, 44, 58, 66, 83, 95, 104):
        z = rnd.uniform(7.5, 11.0)                      # kept low: the sky gap above the street shows the Upper City (030)
        lines.append((Vector((-SW, y, z)), Vector((SW, y + rnd.uniform(-2.5, 2.5), z + rnd.uniform(-1.5, 1.5)))))
    cu = bpy.data.curves.new("LaundryLines", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.01
    for a, b in lines:
        sp = cu.splines.new("POLY"); n = 8; sp.points.add(n - 1)
        L = (b - a).length
        sag = lambda t: Vector((0, 0, -0.06 * L * math.sin(math.pi * t)))
        for k in range(n):
            t = k / (n - 1); sp.points[k].co = (*(a.lerp(b, t) + sag(t)), 1)
        d = (b - a).normalized(); nrm = d.cross(Vector((0, 0, 1))).normalized()
        q = 0.4
        while q < L - 0.4:
            p = a.lerp(b, q / L) + sag(q / L)
            w = rnd.uniform(0.35, 0.9); h = rnd.uniform(0.4, 1.2); sw = nrm * rnd.uniform(-0.1, 0.1)
            B[rnd.choice(("cloth", "cloth", "cloth2", "cloth3", "tarp_c"))].quad([p, p + d * w, p + d * w + Vector((0, 0, -h)) + sw, p + Vector((0, 0, -h)) + sw])
            q += w + rnd.uniform(0.05, 0.5)
    cu.materials.append(M["iron"])
    o = bpy.data.objects.new("LaundryLines", cu); coll.objects.link(o)


# ============================================================ crowd placeholders (02_Characters/final), arms lowered
POSES = {
    # bone: (axis, degrees) applied in order, world space, character faces +X, left = +Y
    "walk":   [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 80), ("thigh.L", "Y", -18), ("thigh.R", "Y", 14), ("shin.R", "Y", 12),
               ("upper_arm.L", "Y", 12), ("upper_arm.R", "Y", -12), ("chest", "Y", 10), ("neck", "Y", 14), ("head", "Y", 12)],
    "carry":  [("upper_arm.L", "X", -78), ("upper_arm.R", "X", 78), ("upper_arm.L", "Y", -35), ("upper_arm.R", "Y", -35),
               ("forearm.L", "Y", -70), ("forearm.R", "Y", -70), ("chest", "Y", 18), ("neck", "Y", 10), ("thigh.L", "Y", -12), ("thigh.R", "Y", 8)],
    "huddle": [("upper_arm.L", "X", -70), ("upper_arm.R", "X", 70), ("upper_arm.L", "Y", -25), ("upper_arm.R", "Y", -25),
               ("forearm.L", "Y", -65), ("forearm.R", "Y", -65), ("chest", "Y", 22), ("neck", "Y", 18), ("head", "Y", 18)],
    "sit":    [("upper_arm.L", "X", -75), ("upper_arm.R", "X", 75), ("upper_arm.L", "Y", -30), ("upper_arm.R", "Y", -30),
               ("forearm.L", "Y", -50), ("forearm.R", "Y", -50), ("thigh.L", "Y", -88), ("thigh.R", "Y", -82), ("shin.L", "Y", 88),
               ("shin.R", "Y", 82), ("chest", "Y", 25), ("neck", "Y", 20), ("head", "Y", 15)],
    "haggle": [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 55), ("upper_arm.R", "Y", -50), ("forearm.R", "Y", -60),
               ("chest", "Y", 8), ("neck", "Y", 6), ("thigh.R", "Y", -8)],
    "stand":  [("upper_arm.L", "X", -80), ("upper_arm.R", "X", 80), ("chest", "Y", 12), ("neck", "Y", 16), ("head", "Y", 14)],
    "beg":    [("upper_arm.L", "X", -75), ("upper_arm.R", "X", 60), ("upper_arm.R", "Y", -60), ("forearm.R", "Y", -30),
               ("thigh.L", "Y", -88), ("thigh.R", "Y", -88), ("shin.L", "Y", 88), ("shin.R", "Y", 88), ("chest", "Y", 30), ("neck", "Y", 25), ("head", "Y", 20)],
}
POSES["reach"] = [("upper_arm.L", "X", -80), ("upper_arm.R", "Z", 80), ("upper_arm.R", "Y", -15), ("hand.R", "Y", 25),
                  ("neck", "Y", 18), ("head", "Y", 20)]
POSES["hold"] = [("upper_arm.L", "Z", -88), ("upper_arm.R", "Z", 88), ("upper_arm.L", "Y", 5), ("upper_arm.R", "Y", 5),
                 ("forearm.L", "Z", -34), ("forearm.R", "Z", 34), ("hand.L", "Z", -14), ("hand.R", "Z", 14),
                 ("neck", "Y", 20), ("head", "Y", 25)]
POSES["lookdown"] = [("upper_arm.L", "X", -70), ("upper_arm.R", "X", 70), ("forearm.L", "Y", -40), ("forearm.R", "Y", -40),
                     ("chest", "Y", 14), ("neck", "Y", 24), ("head", "Y", 26)]
HERO_POSES = ("reach", "hold", "lookdown")
SEAT = {"sit": 0.46, "beg": 0.0}


def hand_world(e, crowd, nm, pose, bone):
    """world position of a bone tail of a placed collection instance"""
    bpy.context.view_layer.update()
    c = crowd[(nm, pose)]; rig = next(o for o in c.objects if o.type == "ARMATURE")
    return e.matrix_world @ rig.matrix_world @ rig.pose.bones[bone].tail


def _pose_rig(rig, pose):
    bpy.context.view_layer.update()
    for bn, ax, deg in POSES[pose]:
        pb = rig.pose.bones.get(bn)
        if not pb: continue
        head = rig.matrix_world @ pb.head
        Mx = Matrix.Translation(head) @ Matrix.Rotation(R(deg + (0 if pose in HERO_POSES else rnd.uniform(-4, 4))), 4, ax) @ Matrix.Translation(-head)
        pb.matrix = rig.matrix_world.inverted() @ Mx @ rig.matrix_world @ pb.matrix
        bpy.context.view_layer.update()


def _desaturate(mat, sat=0.8, val=0.95):
    """grim Lower City: desaturate CLOTHING only (skin-hue mask keeps natural skin tones) and multiply clothing by a
    per-instance tint read from the instancing empty's custom property "tint" (Attribute node, INSTANCER)"""
    if not mat or not mat.use_nodes or mat.get("_desat"): return
    nt = mat.node_tree
    for n in list(nt.nodes):
        if n.type != "TEX_IMAGE" or not n.outputs["Color"].links: continue
        def N(t, **kw):
            x = nt.nodes.new(t)
            for k, v in kw.items(): setattr(x, k, v)
            return x
        sep = N("ShaderNodeSeparateColor", mode="HSV"); nt.links.new(n.outputs["Color"], sep.inputs[0])
        def mr(src, a, b, inv=False):
            m = N("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); nt.links.new(src, m.inputs[0])
            m.inputs[1].default_value = a; m.inputs[2].default_value = b
            m.inputs[3].default_value = 1.0 if inv else 0.0; m.inputs[4].default_value = 0.0 if inv else 1.0
            return m.outputs[0]
        def mul(x, y):
            m = N("ShaderNodeMath", operation="MULTIPLY"); nt.links.new(x, m.inputs[0]); nt.links.new(y, m.inputs[1]); return m.outputs[0]
        hue = mul(mr(sep.outputs[0], 0.1, 0.15, True), mr(sep.outputs[0], -0.02, 0.0))   # orange/peach hues
        sk = mul(mul(hue, mr(sep.outputs[1], 0.05, 0.12)), mul(mr(sep.outputs[1], 0.7, 0.85, True), mr(sep.outputs[2], 0.18, 0.3)))
        hs = N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
        nt.links.new(n.outputs["Color"], hs.inputs["Color"])
        at = N("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="tint")
        tm = N("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); tm.inputs[0].default_value = 1.0
        nt.links.new(hs.outputs[0], tm.inputs[6]); nt.links.new(at.outputs["Color"], tm.inputs[7])
        mx = N("ShaderNodeMix", data_type="RGBA"); nt.links.new(sk, mx.inputs[0])
        nt.links.new(tm.outputs[2], mx.inputs[6]); nt.links.new(n.outputs["Color"], mx.inputs[7])
        for lk in list(n.outputs["Color"].links):
            if lk.to_node in (sep, hs, mx): continue
            ts = lk.to_socket; nt.links.new(mx.outputs[2], ts)
    mat["_desat"] = 1


def _sad_face(mesh):
    kb = mesh.data.shape_keys.key_blocks if mesh and mesh.data.shape_keys else {}
    for k, v in (("sad", 0.75), ("brows_down", 0.55), ("smile", 0.0), ("mouth_wide", 0.0), ("jaw_open", 0.0)):
        if k in kb: kb[k].value = v


MARA_COATS = [(0.55, 0.62, 0.78), (0.72, 0.55, 0.45), (0.5, 0.6, 0.5)]
TINTS = [(1, 1, 1), (0.88, 0.9, 0.95), (1.0, 0.9, 0.78), (0.8, 0.85, 0.78), (0.9, 0.85, 0.8), (0.78, 0.8, 0.84), (1.0, 0.95, 0.9),
         (0.7, 0.72, 0.7), (0.92, 0.85, 0.75), (0.85, 0.78, 0.7)]


def load_crowd(names, poses=("walk", "carry", "huddle", "stand", "haggle", "sit", "beg")):
    """appends each character once and makes pose variants (own rig, shared mesh data) -> crowd[(name, pose)] collections"""
    src = collection("CrowdSrc")
    out = {}
    for nm in names:
        path = os.path.join(CHARS, f"{nm}.blend")
        if not os.path.exists(path): continue
        with bpy.data.libraries.load(path, link=False) as (a, b):
            b.collections = [c for c in a.collections if c.upper() == nm.upper()]
        if not b.collections: continue
        base = b.collections[0]; src.children.link(base)
        rig = next((o for o in base.objects if o.type == "ARMATURE"), None)
        mesh = next((o for o in base.objects if o.type == "MESH"), None)
        for o in base.objects:
            for sl in getattr(o, "material_slots", []):
                _desaturate(sl.material, 0.72 if nm not in ("baker", "butcher", "officer") else 0.85, 0.92)
        _sad_face(mesh)
        out[nm] = (rig, mesh, base, src)
    bpy.context.view_layer.update()
    return out


def variant(crowd, nm, pose):
    """pose variant on demand (own rig object, shared armature + mesh data)"""
    key = (nm, pose)
    if key in crowd: return crowd[key]
    if nm not in crowd: return None
    rig, mesh, base, src = crowd[nm]
    c = bpy.data.collections.new(f"{nm.upper()}_{pose}"); src.children.link(c)
    r2 = rig.copy(); c.objects.link(r2)
    m2 = mesh.copy(); c.objects.link(m2); m2.parent = r2
    for md in m2.modifiers:
        if md.type == "ARMATURE": md.object = r2
    if pose not in HERO_POSES and not any(md.type == "DECIMATE" for md in m2.modifiers):     # background extras: 25% tris keeps the set under ~4 GB
        dm = m2.modifiers.new("lod", "DECIMATE"); dm.ratio = 0.25
    _pose_rig(r2, pose)
    crowd[key] = c
    return c


def finish_crowd(crowd):
    for v in list(crowd.values()):
        if isinstance(v, tuple):
            base = v[2]
            for o in list(base.objects): base.objects.unlink(o)
    lc = bpy.context.view_layer.layer_collection.children.get("CrowdSrc")
    if lc: lc.exclude = True


def place(coll, crowd, nm, loc, rz, s=1.0, pose="walk", tint=None):
    c = variant(crowd, nm, pose)
    if c is None: return None
    e = bpy.data.objects.new(f"X_{nm}_{pose}_{len(coll.objects):03d}", None); coll.objects.link(e)
    e.instance_type = "COLLECTION"; e.instance_collection = c
    e.location = Vector(loc) + Vector((0, 0, SEAT.get(pose, 0.0) * 0)); e.rotation_euler = (0, 0, R(rz)); e.scale = (s, s, s)
    e["tint"] = tint if tint else (TINTS[0] if nm == "officer" else rnd.choice(MARA_COATS) if nm == "mara" else rnd.choice(TINTS[1:]))
    return e


CAM_POS = [(2.2, 10.6), (0.8, -10.5), (0.6, 61.0), (2.0, 41.0), (-2.8, 30.0)]


def camera(name, lens, loc, look, fstop=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.02; cd.clip_end = 3000
    o = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = (Vector(look) - Vector(loc)).length
    return o


# ============================================================ build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    setup_look(sc, ink=False)
    tree = getattr(sc, "compositing_node_group", None) or getattr(sc, "node_tree", None)
    if tree and not os.environ.get("PAINTERLY"):       # director: true 3D render look -> bypass the Kuwahara paint filter
        kw = next((n for n in tree.nodes if n.bl_idname == "CompositorNodeKuwahara"), None)
        if kw:
            src = kw.inputs[0].links[0].from_socket
            for lk in list(kw.outputs[0].links):
                tree.links.new(src, lk.to_socket)
            tree.nodes.remove(kw)
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    e = sc.eevee
    for k, v in (("taa_render_samples", int(os.environ.get("SAMPLES", "16"))), ("use_gtao", True), ("volumetric_tile_size", "16"),
                 ("volumetric_samples", 32), ("volumetric_end", 500.0), ("volumetric_start", 0.3), ("use_volumetric_shadows", False),
                 ("use_shadows", True), ("use_raytracing", True), ("ray_tracing_method", "SCREEN"), ("light_threshold", 0.03)):
        try: setattr(e, k, v)
        except Exception as ex: print("eevee", k, ex)
    try:
        o_ = e.ray_tracing_options; o_.resolution_scale = "1"; o_.screen_trace_quality = 1.0; o_.screen_trace_thickness = 2.0; o_.trace_max_roughness = 0.3
    except Exception as ex: print("rt", ex)
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    M = materials()
    Cs = collection("Street"); Cp = collection("HeroProps"); Ca = collection("Atmos"); Cf = collection("FarCity")
    Cx = collection("Crowd"); Cl = collection("Lights")
    B = Bank()
    hero = []

    g = Batch(); g.box((0, 55, -0.1), (2 * ROAD, 135, 0.2)); g.finish("Street_cobbles", M["cobble"], Cs)
    sw_ = Batch()
    for sx in (-1, 1):
        sw_.box((sx * (ROAD + SW) / 2, 55, 0.0), (SW - ROAD, 135, 0.3))
        B["stone"].box((sx * (ROAD + 0.08), 55, 0.04), (0.18, 135, 0.3))
    sw_.finish("Street_sidewalks", M["sidewalk"], Cs)
    pb = Batch()
    pud = [(rnd.uniform(-ROAD + 0.4, ROAD - 0.4), rnd.uniform(-3, 110), rnd.uniform(0.5, 1.5)) for _ in range(16)]
    pud += [(0.6, 44.0, 1.6), (-1.6, 31.0, 0.9), (1.0, 66.5, 1.4), (2.3, 76.0, 1.1), (-0.5, 9.0, 1.2), (0.6, 56.0, 1.3), (1.2, 43.0, 1.0)]
    for (x, y, r) in pud:
        n = 16; vs = [(x, y, 0.005)]
        for i in range(n):
            a = 2 * math.pi * i / n; rr = r * rnd.uniform(0.7, 1.0)
            vs.append((x + rr * math.cos(a) * 1.4, y + rr * math.sin(a), 0.005))
        pb.add(vs, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
    pb.finish("Puddles", M["puddle"], Cs)

    # street walls
    plan = {-1: [(-3, 6.5), (3.5, 7.0), (10.5, 7.5), (18.0, 8.0), (26.0, 8.0, "bakery"), (34.0, 7.0), (41.0, 9.5), (50.5, 8.5), (59.0, 7.5),
                 (66.5, 9.0), (75.5, 8.0), (83.5, 9.5), (93.0, 7.5), (100.5, 11.5)],
            1: [(-3, 10.0), (7.0, 6.0), (13.0, 7.0, "butcher"), (20.0, 8.5), (28.5, 9.5), (38.0, 7.5), (45.5, 8.0), (53.5, 9.0), (62.5, 7.5),
                (76.0, 8.0), (84.0, 9.0), (93.0, 8.0), (101.0, 11.0)]}
    for side in (-1, 1):
        for ent in plan[side]:
            u, L = ent[0], ent[1]; kind = ent[2] if len(ent) > 2 else None
            floors = rnd.randint(4, 7)
            if kind == "bakery":
                hero += bakery(B, M, Cp, u, L)
                H = GF + tenement(B, side, u, L, GF, floors, gf=False, mat="plaster2")
            elif kind == "butcher":
                hero += butcher(B, M, Cp, u, L)
                H = GF + tenement(B, side, u, L, GF, floors, gf=False, mat="brick2")
            else:
                H = tenement(B, side, u, L, 0.0, floors)
                if not (side == 1 and u == 7.0):
                    shopfront(B, side, u, L, rnd.choice(("lit", "dark", "shutter", "shutter")))
            zt = H + 1.5; vb = -rnd.uniform(3, 6)
            for k in range(rnd.randint(1, 3)):             # stacked set-back tenements: the city climbs
                du = rnd.uniform(-1.5, 1.5); LL = L * rnd.uniform(0.7, 1.15)
                h2 = tenement(B, side, u + du, LL, zt, rnd.randint(2, 4), v0=vb, depth=9, gf=False)
                if rnd.random() < 0.5:                      # stilt/brace under overhangs
                    B["rust"].seg(W(side, u + du, vb, zt), W(side, u + du, vb - 3, zt - 4), 0.2)
                zt += h2 + 1.0; vb -= rnd.uniform(3, 6)
            for k in range(rnd.randint(1, 3) if kind is None else 0):
                poster(B, side, u + rnd.uniform(1, L - 1), rnd.uniform(1.3, 2.6))
            if rnd.random() < 0.55:
                wall_lamp(B, side, u + L - 0.8, 3.1, 70)

    # alley at the sign (right side, u 70.5..76)
    B["brick2"].box((SW + 7.5, 73.2, 12), (5, 5.5, 24)); B["brick"].box((SW + 3, 70.4 - 0.1, 9), (6, 0.2, 18))
    for k in range(6):
        B["stone"].box((SW + 2.5 + k * 0.6, 73.2, 0.15 + k * 0.17), (0.6, 4.6, 0.3 + k * 0.34))
    B["sidewalk"].box((SW + 1.5, 73.2, 0.0), (3, 5.4, 0.3))
    for k in range(3):
        WALL_LIGHTS.append((Vector((SW + 3 + k * 1.5, 73.2, 3.0 + k)), 30, (0.6, 0.35, 1.0)))
    for (y, z) in ((19.5, 9.5), (47.0, 12.5), (63.0, 7.6)):
        walkway(B, y, z)
    stair(B, -1, 40.0, 12.5); stair(B, 1, 54.5, 7.6, 2); pass
    for side in (-1, 1):
        pipes_along(B, side, -3, 110, 5.2 + (0.6 if side > 0 else 0), 0.12)
    for y in (33.5, 80.0):
        B["rust"].cyl((0, y, 6.4), 0.22, 2 * SW, (0, 90, 0), seg=12)
    # cross block at the end, with an arch
    tenement(B, -1, 112, 8, 0, 6); tenement(B, 1, 112, 8, 0, 7)
    B["brick2"].box((0, 118, 9.5), (10, 6, 3))       # low lintel only: the gap above shows the cliff + Upper City (030)
    for k in range(9):
        a = math.pi * k / 8
        B["stone"].box((-3.2 * math.cos(a), 114.9, 6 + 2.4 * math.sin(a)), (0.7, 0.4, 0.6), (0, math.degrees(a) - 90, 0))

    hero += factory_gate(B, Cp, M)
    scrap_shelter(B, 1, 9.5)
    hero += shadow_sign(B, Cp, M, 1, 73.0)
    coach = hero_carriage(Cp, M, (-0.8, 50.0), 145)
    for (side, u, goods) in ((-1, 8.0, "cloth"), (-1, 13.5, "produce"), (1, 23.5, "produce"), (-1, 19.5, "junk"), (1, 31.0, "bread"),
                             (1, 37.0, "junk"), (-1, 39.0, "produce"), (1, 43.5, "produce"), (-1, 58.0, "produce"), (1, 60.0, "cloth"),
                             (-1, 66.0, "junk"), (1, 84.0, "produce"), (-1, 80.0, "cloth"), (-1, 92.0, "produce"), (1, 98.0, "junk")):
        stall(B, side, u, rnd.uniform(2.6, 3.4), goods=goods)
    for (x, y) in ((-3.7, 3.0), (3.7, 27.0), (-3.7, 47.0), (3.7, 64.0), (-3.7, 86.0), (3.7, 104.0)):
        gas_lamp(B, x, y)
    cart(B, 2.3, 34.5, 10); cart(B, -2.6, 62.0, -170); cart(B, 2.6, 92.0, 5)
    for k in range(80):
        side = rnd.choice((-1, 1)); y = rnd.uniform(-2, 110)
        if side < 0 and 25 < y < 35: continue
        if side > 0 and 69 < y < 77: continue
        x = side * rnd.uniform(SW - 1.0, SW - 0.35)
        r = rnd.random()
        if r < 0.45:
            crate(B, (x, y, 0.15 + 0.25), rnd.uniform(0.45, 0.7), rnd.uniform(-20, 20))
            if rnd.random() < 0.4: crate(B, (x, y, 0.15 + 0.72), 0.45, rnd.uniform(-30, 30))
        elif r < 0.8:
            barrel(B, (x, y, 0.15))
        else:
            sacks(B, (x, y, 0.15), 2)
    for (txt, side, u, s) in (("PAWN", 1, 49.5, 0.35), ("TEA ROOM", -1, 54.7, 0.35), ("LODGINGS", 1, 97.0, 0.35), ("TINSMITH", -1, 79.5, 0.35)):
        text(Cp, f"shop_{txt}", txt, s, W(side, u, 0.23, GF - 0.45), (R(90), 0, R(-90 if side > 0 else 90)), M["poster2"])

    for loc_, rz_ in PLATES:
        text(Cp, "Carriage_plate", "No 7", 0.1, loc_, (R(90), 0, R(rz_ + 180)), M["gilt"], 0.005)
    TOP = far_city(B, Cf, M)
    laundry_lines(B, Cs, M)
    for nm, b in list(B.items()):
        b.finish(f"Set_{nm}", M[nm], Cs)

    crowd = load_crowd(["baker", "butcher", "crowd_a", "crowd_b", "crowd_c", "crowd_d", "pedestrian", "waiter", "officer", "mara", "elias"])
    place(Cx, crowd, "baker", W(-1, 31.6, -1.1, 0.0), 0, pose="lookdown", tint=(1, 1, 1))
    if COIN_HAND:                                         # 080: Mara's hand placing the coin row (body behind CAM_080)
        tgt = COIN_HAND[0] + Vector((0, 0, 0.035))
        e_ = place(Cx, crowd, "mara", (0, 0, 0), 180, 1.06, "reach", tint=(0.55, 0.62, 0.78))
        if e_: e_.location = tgt - hand_world(e_, crowd, "mara", "reach", "hand.R")
    if BIRD:                                              # 040: Elias's hands holding the scrap bird over the bench edge
        e_ = place(Cx, crowd, "elias", (0, 0, 0), 0, 1.0, "hold", tint=(1, 1, 1))
        if e_:
            mid = (hand_world(e_, crowd, "elias", "hold", "hand.L") + hand_world(e_, crowd, "elias", "hold", "hand.R")) / 2
            e_.location = BIRD[0] - mid + Vector((0.07, 0, -0.045))    # hands cradle the belly, under the wings
    place(Cx, crowd, "butcher", W(1, 16.5, -1.0, 0.0), 180, pose="haggle", tint=(1, 1, 1))
    ex = ["crowd_a", "crowd_b", "crowd_c", "crowd_d", "pedestrian", "waiter", "baker", "butcher", "mara"]
    def pick(y):                                          # no clone of the hero baker/butcher near their own stalls
        nm_ = rnd.choice(ex)
        if (nm_ == "butcher" and abs(y - 16.5) < 14) or (nm_ == "baker" and abs(y - 31.6) < 14): nm_ = "crowd_b"
        return nm_
    def free(x, y): return not any((Vector((x, y)) - Vector(c[:2])).length < 4.5 for c in CAM_POS)
    for k in range(34):                                   # tired workers trudging (mostly away from the gate), some hauling sacks
        y = rnd.uniform(-1, 70); x = rnd.uniform(-ROAD + 0.4, ROAD - 0.4)
        if (abs(y - 50) < 3.5 and x < 1.0) or not free(x, y): continue
        pose = rnd.choice(("carry", "carry", "walk", "walk", "walk", "huddle"))
        e_ = place(Cx, crowd, pick(y), (x, y, 0.0), rnd.choice((90, 90, 90, -90)) + rnd.uniform(-25, 25), rnd.uniform(0.92, 1.06), pose)
        if pose == "carry" and e_:
            sk = Batch(); sk.sphere(Vector((x, y, 1.15)) + Matrix.Rotation(e_.rotation_euler.z, 3, "Z") @ Vector((0.32, 0, 0)), 0.22, (1.0, 0.8, 0.7), seg=8, rings=5)
            sk.finish(f"CarrySack{k}", bpy.data.materials["Burlap"], Cx)
    for k in range(16):                                   # huddled under awnings / haggling at stalls
        side = rnd.choice((-1, 1)); y = rnd.uniform(4, 100)
        if side < 0 and 25 < y < 35: continue
        p = W(side, y, rnd.choice((1.0, 2.9)), 0.15)
        if not free(p.x, p.y): continue
        pose = rnd.choice(("huddle", "huddle", "haggle", "stand"))
        place(Cx, crowd, pick(y), p, (180 if side < 0 else 0) + rnd.uniform(-40, 40), rnd.uniform(0.92, 1.06), pose)
    for k in range(7):                                    # beggars / sitters against the walls and on steps
        side = rnd.choice((-1, 1)); y = rnd.uniform(2, 100)
        if side < 0 and 25 < y < 35: continue
        p = W(side, y, 0.45, 0.15)
        if not free(p.x, p.y): continue
        place(Cx, crowd, pick(y), p, (0 if side < 0 else 180) + rnd.uniform(-20, 20), 0.97, rnd.choice(("beg", "sit")))
    for k in range(7):                                    # the queue under the sign: heads down, no shadows
        e_ = place(Cx, crowd, ex[k % len(ex)], W(1, 71.8 - k * 0.85, 0.9 + rnd.uniform(-0.15, 0.15), 0.15), 90 + rnd.uniform(-10, 10), 0.97, "stand")
        if e_: e_.visible_shadow = False; e_["shadowless"] = True
    place(Cx, crowd, "officer", W(1, 68.8, 2.9, 0.0), 300, 1.0, "stand")       # guard watching the queue
    place(Cx, crowd, "officer", (-2.0, -2.5, 0.0), 60, 1.0, "stand")            # guard at the foundry gate
    if COACH_SEAT:                                        # 110: coachman hunched on the box seat, reins in hand
        sp, fw = COACH_SEAT
        e_ = place(Cx, crowd, "pedestrian", (0, 0, 0), math.degrees(math.atan2(fw.y, fw.x)), 1.0, "sit", tint=(0.62, 0.6, 0.56))
        if e_:
            kn = (hand_world(e_, crowd, "pedestrian", "sit", "thigh.L") + hand_world(e_, crowd, "pedestrian", "sit", "thigh.R")) / 2
            hip = Vector((0, 0, 0)) + (kn - fw * 0.0)
            e_.location = Vector((sp.x, sp.y, sp.z)) - Vector((0, 0, kn.z + 0.16)) - fw * 0.3
    finish_crowd(crowd)

    world = bpy.data.worlds.new("LowerNight"); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.06, 0.075, 0.13, 1); bg.inputs["Strength"].default_value = 1.0
    def sun(name, en, col, rot, shadow=False):
        d = bpy.data.lights.new(name, "SUN"); d.energy = en; d.color = col; d.angle = R(3); d.use_shadow = shadow
        o = bpy.data.objects.new(name, d); Cl.objects.link(o); o.rotation_euler = rot
    sun("MoonKey", 1.3, (0.5, 0.64, 1.0), (R(35), R(10), R(160)), True)
    sun("SkyFill", 0.4, (0.5, 0.55, 0.85), (R(-30), 0, R(20)))
    d = bpy.data.lights.new("UpperCityGlow", "AREA"); d.specular_factor = 0.0; d.energy = 8.0e5; d.color = (1.0, 0.55, 0.22); d.size = 500; d.use_shadow = False
    o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = (0, 300, TOP + 80); o.rotation_euler = (R(-70), 0, 0)
    for k, (loc, en, col) in enumerate(WALL_LIGHTS):
        d = bpy.data.lights.new(f"Lamp{k:03d}", "POINT"); d.energy = en; d.color = col; d.shadow_soft_size = 0.15; d.use_shadow = False
        o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = loc
    for k, (loc, en, col, r) in enumerate(hero):
        d = bpy.data.lights.new(f"HeroLight{k:02d}", "POINT"); d.energy = en; d.color = col; d.shadow_soft_size = r; d.use_shadow = True
        o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = loc

    fog_volume(Ca, "StreetMist", (0, 55, 7), (2 * SW + 4, 140, 14), 0.03, (0.55, 0.62, 0.85), 0.35, nscale=6.0)
    fog_volume(Ca, "MidMist", (0, 80, 2.5), (2 * SW + 2, 50, 5), 0.06, (0.55, 0.6, 0.8), 0.35, nscale=5.0)
    fog_volume(Ca, "FarMist", (0, 112, 6), (16, 20, 12), 0.08, (0.55, 0.58, 0.78), 0.4, nscale=3.0)
    fog_volume(Ca, "AlleyHaze", (SW + 3.5, 73.2, 3.5), (7, 6, 7), 0.12, (0.6, 0.45, 1.0), 0.3)
    fog_volume(Ca, "GorgeHaze", (0, 230, 50), (320, 200, 110), 0.0009, (0.45, 0.48, 0.7), 0.4, noise=True, nscale=2.0)
    fog_volume(Ca, "CliffMist", (0, 318, 70), (600, 40, 120), 0.003, (0.6, 0.55, 0.7), 0.5)
    fog_volume(Ca, "UpperGlowHaze", (0, 350, TOP + 35), (700, 90, 90), 0.006, (1.0, 0.65, 0.35), 0.6, nscale=2.0)
    gc = Batch(); gc.quad([(-700, 470, TOP - 20), (700, 470, TOP - 20), (700, 470, TOP + 260), (-700, 470, TOP + 260)])
    gm = bpy.data.materials.new("UpperSkyGlow"); gm.use_nodes = True; nt = gm.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em_ = nt.nodes.new("ShaderNodeEmission"); tc_ = nt.nodes.new("ShaderNodeTexCoord")
    sp_ = nt.nodes.new("ShaderNodeSeparateXYZ"); rp_ = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc_.outputs["Generated"], sp_.inputs[0]); nt.links.new(sp_.outputs[1], rp_.inputs[0])
    rp_.color_ramp.elements[0].color = (1.0, 0.45, 0.15, 1); rp_.color_ramp.elements[1].position = 0.6
    rp_.color_ramp.elements[1].color = (0.06, 0.075, 0.13, 1)
    nt.links.new(rp_.outputs[0], em_.inputs[0]); em_.inputs["Strength"].default_value = 1.0; nt.links.new(em_.outputs[0], o_.inputs[0])
    gc.finish("UpperSkyGlow", gm, Ca)
    for k in range(-3, 4):
        d = bpy.data.lights.new(f"UpperRimGlow{k}", "POINT"); d.energy = 2.5e5; d.color = (1.0, 0.55, 0.2); d.use_shadow = False; d.shadow_soft_size = 20; d.specular_factor = 0.0
        o = bpy.data.objects.new(d.name, d); Cl.objects.link(o); o.location = (k * 70, 345, TOP + 25)
    smoke(Ca, CHIMNEYS[:70])
    for k, p_ in enumerate(STEAM):
        fog_volume(Ca, f"CarriageSteam{k}", p_ + Vector((0, 0.6, 0.3)), (2.4, 2.6, 0.9), 0.5, (0.8, 0.8, 0.88), 0.4, nscale=3.0)
    for k, (x, y) in enumerate(((-1.2, 6.0), (0.8, 22.0), (-0.9, 57.0), (1.5, 81.0), (2.0, 37.0), (-0.3, 96.0))):
        B2 = Batch(); B2.cyl((x, y, 0.01), 0.35, 0.03, seg=14); B2.finish(f"Manhole{k}", M["iron"], Cs)
        o = fog_volume(Ca, f"Steam{k}", (x + 0.3, y, 1.8), (1.4, 1.4, 3.6), 0.5, (0.75, 0.75, 0.85), 0.4, nscale=3.0)
        o.rotation_euler = (0, R(12), 0)
    rain(Ca, M, [(-SW, SW, -8, 112, 0, 18, 6000), (-1.8, 4.5, 64, 80, 0, 6, 400), (-4.6, -2.4, 27, 30, 0, 3.5, 200)])

    cams = {
        "030": camera("CAM_030", 24, (0.8, -10.5, 2.4), (-0.3, 22, 7.6)),
        "040": camera("CAM_040", 70, W(1, 9.15, 0.45, 0.78), W(1, 9.5, 1.5, 0.69), 4.0),
        "050": camera("CAM_050", 85, W(1, 9.0, 1.6, 1.9), (0.0, 19, 1.4), 2.0),
        "060": camera("CAM_060", 24, (2.2, 10.6, 1.6), (-0.6, 40, 8.5)),
        "butcher": camera("CAM_BUTCHER", 32, (0.9, 12.4, 1.75), (5.6, 16.6, 1.75), 5.6),
        "070": camera("CAM_070", 85, W(-1, 28.3, -2.2, 1.35), W(-1, 28.0, 1.4, 1.15), 11.0),
        "080": camera("CAM_080", 32, (-4.3, 31.78, 1.34), (-5.38, 31.2, 1.12), 5.6),
        "090": camera("CAM_090", 35, W(-1, 33.55, 0.95, 1.1), W(-1, 31.5, -1.1, 1.45), 4.0),
        "100": camera("CAM_100", 85, W(-1, 33.2, -0.4, 1.5), (-1.0, 28.5, 1.55), 8.0),
        "110": camera("CAM_110", 35, (2.0, 41.0, 0.45), (-0.4, 49, 1.4)),
        "120": camera("CAM_120", 35, (0.6, 61.0, 1.6), (4.6, 73.0, 3.4)),
        "490": camera("CAM_490", 28, W(-1, 52.0, 0.2, 5.0), (0.5, 30, 1.0)),
    }
    sc.camera = cams["060"]
    mx = int(os.environ.get("TEXMAX", "1024"))       # shared render box: cap texture size (characters + carriage) to stay < ~4 GB
    for img in bpy.data.images:
        try:
            if img.size[0] > mx or img.size[1] > mx:
                f = mx / max(img.size); img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))
        except Exception as ex:
            print("img", img.name, ex)
    return sc, cams


def render(sc, cams, shots, pct):
    os.makedirs(OUT, exist_ok=True)
    sc.render.resolution_percentage = pct
    sc.render.image_settings.file_format = "PNG"
    for s in shots:
        sc.camera = cams[s]
        sc.render.filepath = os.path.join(OUT, "butcher_meat_v2.png" if s == "butcher" else f"lower_market_{s}.png")
        t = time.time(); bpy.ops.render.render(write_still=True)
        print(f"RENDERED {s} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    t = time.time()
    sc, cams = build()
    print(f"BUILD {time.time() - t:.1f}s", flush=True)
    if "--nosave" not in a:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "lower_market.blend"), compress=True)
    if a and a[0] == "render":
        shots = a[1].split(",") if len(a) > 1 and not a[1].startswith("--") else ["030", "060", "080", "090", "120"]
        render(sc, cams, shots, pct)
