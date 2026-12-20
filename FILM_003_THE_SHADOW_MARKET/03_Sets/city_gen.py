"""VEYR — procedural city generator for the wide gorge shots (020 / 470 / 480).
Built on the studio's FILM_001 environment library (lib/env_tools.Batch, look.toon painted materials,
masonry overlays, style.setup_look painterly post) like the FILM_001 courtyard and FILM_002 palace corridors.

Layout (01_Preproduction/CITY_DESIGN.txt LOCKED LAYOUT, comp ref 03_Sets/matte/city_night_v1.png):
deep river gorge; Upper City = full imperial city on top of BOTH cliffs (neoclassical blocks generated from a building
grammar along a street grid, terraces rising inland, domes, towers, palaces as crowns, shadow lanterns along the rims);
high iron bridge with a gold train; Lower City = urban hill of stacked tenements climbing the cliff bases, walkways,
stairs, factories, chimneys, river. Dusk -> night.

Motion (6 s @ 12 fps): slow camera push, train crossing, airships drifting, cable-lift cabins, rising smoke,
drifting mist, river flow, flickering lantern glass and windows.

    blender -b -P 03_Sets/city_gen.py -- [still|anim] [--pct 50] [--ver v2]
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
LIB = os.path.join(os.path.dirname(FILM), "FILM_001_THE_EXECUTIONERS_SON", "lib")
sys.path.insert(0, LIB)
import bpy, bmesh
from mathutils import Vector, Matrix
from env_tools import collection, masonry, srgb, fcurves_of
from env_tools import Batch as _SlowBatch


class Batch:
    """Linear-time mesh batch (lists + from_pydata). env_tools.Batch is O(n^2) on 100k+ primitives."""
    _CUBE_V = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
    _CUBE_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mat = staticmethod(_SlowBatch.mat)

    def __init__(self):
        self.v = []; self.f = []

    def add(self, verts, faces):
        o = len(self.v); self.v.extend(verts); self.f.extend(tuple(i + o for i in fc) for fc in faces)

    def box(self, loc, size, rot=(0, 0, 0), bevel=0.0):
        m = self.mat(loc, rot, size)
        self.add([tuple(m @ Vector(c)) for c in self._CUBE_V], self._CUBE_F)

    def cyl(self, loc, radius, depth, rot=(0, 0, 0), seg=10, r2=None):
        r2 = radius if r2 is None else r2; m = self.mat(loc, rot)
        vs = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append(tuple(m @ Vector((radius * math.cos(a), radius * math.sin(a), -depth / 2))))
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append(tuple(m @ Vector((r2 * math.cos(a), r2 * math.sin(a), depth / 2))))
        fs = [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))]
        fs += [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
        self.add(vs, fs)

    def sphere(self, loc, radius, scale=(1, 1, 1), seg=8, rings=6):
        m = self.mat(loc, (0, 0, 0), scale)
        vs = [tuple(m @ Vector((0, 0, -radius))), tuple(m @ Vector((0, 0, radius)))]
        for r in range(1, rings):
            ph = -math.pi / 2 + math.pi * r / rings
            for k in range(seg):
                a = 2 * math.pi * k / seg
                vs.append(tuple(m @ Vector((radius * math.cos(ph) * math.cos(a), radius * math.cos(ph) * math.sin(a), radius * math.sin(ph)))))
        fs = []
        ring = lambda r, k: 2 + (r - 1) * seg + (k % seg)
        for k in range(seg):
            fs.append((0, ring(1, k + 1), ring(1, k)))
            fs.append((1, ring(rings - 1, k), ring(rings - 1, k + 1)))
        for r in range(1, rings - 1):
            for k in range(seg):
                fs.append((ring(r, k), ring(r, k + 1), ring(r + 1, k + 1), ring(r + 1, k)))
        self.add(vs, fs)

    def finish(self, name, mat, coll, smooth=False):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.validate(); me.update()
        if mat: me.materials.append(mat)
        if smooth:
            for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(name, me); coll.objects.link(o)
        return o
from look import toon, flat
from style import setup_look

R = math.radians
OUT = os.path.join(FILM, "review", "sets_final")
rnd = random.Random(20)

TOP = 150.0        # cliff height
GX = 95.0          # gorge half width at floor
LEAN = 25.0        # extra half width at the rim
RIM = GX + LEAN
Y0, Y1 = -200.0, 1700.0
BY = 300.0          # railway bridge / viaduct axis
CAM = (-20.0, -170.0, 60.0)
PALACE_SITES = []   # (x, y, r) footprints the street grid keeps clear
FPS = int(os.environ.get("FPS", "12")); NF = FPS * 6


def river_x(y):
    return 16 * math.sin(y / 140.0) + 5 * math.sin(y / 47.0)


# ============================================================ materials (painted toon + overlays)
def materials():
    M = {}
    M["lime"] = toon("Limestone", srgb("#c8a470"), srgb("#3e3040"), rim=(1.0, 0.7, 0.4), rim_amt=0.45, paint=0.3)
    masonry(M["lime"], brick_w=1.4, row_h=0.6, mortar_col=(0.55, 0.5, 0.45), var=0.12, damp_h=0.0, streaks=False)
    M["banner"] = toon("Banner", srgb("#8a1e1a"), srgb("#2a0a10"), rim=(1.0, 0.6, 0.3), rim_amt=0.6)
    M["relief"] = toon("Relief", srgb("#b8a88c"), srgb("#2e2838"), rim=(1.0, 0.7, 0.4), rim_amt=0.7, paint=0.4)
    M["wall"] = toon("RimWall", srgb("#8c7c6c"), srgb("#22202c"), rim=(1.0, 0.65, 0.4), rim_amt=0.55, paint=0.35)
    masonry(M["wall"], brick_w=1.6, row_h=0.7, mortar_col=(0.3, 0.28, 0.3), var=0.3, damp_h=6.0, streaks=True)
    M["win_dim"] = flat("FactoryGlass", (1.0, 0.42, 0.12), 3.0)
    M["lime_trim"] = toon("LimeTrim", srgb("#e2c898"), srgb("#4a3c50"), rim_amt=0.6, paint=0.2)
    M["bronze"] = toon("Bronze", srgb("#8a5a22"), srgb("#2a1a14"), rim=(1.0, 0.7, 0.35), rim_amt=0.6)
    M["copper"] = toon("CopperRoof", srgb("#4a8a74"), srgb("#14262e"), rim_amt=0.4, paint=0.3)
    M["gold"] = toon("Gold", srgb("#d9a040"), srgb("#4a2a10"), rim=(1, 0.85, 0.5), rim_amt=0.8)
    M["win_lit"] = flat("WinGold", (1.0, 0.6, 0.24), 6.0)
    M["win_dark"] = toon("WinDark", srgb("#1c1e2a"), srgb("#0a0b12"), rim_amt=0.0)
    M["lantern"] = flat("ShadowLanternGlass", (1.0, 0.5, 0.12), 45.0)
    M["shadow"] = flat("TrappedShadow", (0.0, 0.0, 0.0), 1.0)
    M["brick"] = toon("TenementBrick", srgb("#6a4a44"), srgb("#1a1420"), rim=(0.6, 0.72, 1.0), rim_amt=0.55, paint=0.25)
    masonry(M["brick"], brick_w=0.5, row_h=0.25, mortar_col=(0.2, 0.2, 0.25), var=0.3, damp_h=6.0)
    M["plaster"] = toon("TenementPlaster", srgb("#6c7084"), srgb("#181c2c"), rim=(0.6, 0.72, 1.0), rim_amt=0.55, paint=0.3)
    masonry(M["plaster"], brick_w=2.5, row_h=1.5, mortar_col=(0.3, 0.3, 0.36), var=0.35, damp_h=5.0)
    M["plaster2"] = toon("TenementOchre", srgb("#7c6a58"), srgb("#1e1822"), rim=(0.6, 0.72, 1.0), rim_amt=0.55, paint=0.3)
    masonry(M["plaster2"], brick_w=2.5, row_h=1.5, mortar_col=(0.3, 0.28, 0.3), var=0.35, damp_h=5.0)
    M["slate"] = toon("SlateRoof", srgb("#3e4252"), srgb("#0e1018"), rim=(0.6, 0.72, 1.0), rim_amt=0.6, paint=0.25)
    M["rust"] = toon("RustIron", srgb("#6a4434"), srgb("#160e10"), rim=(0.6, 0.72, 1.0), rim_amt=0.45)
    M["iron"] = toon("Iron", srgb("#2a2e36"), srgb("#08090e"), rim=(1.0, 0.7, 0.4), rim_amt=0.4)
    M["win_warm"] = flat("WinWarm", (1.0, 0.5, 0.18), 5.0)
    M["rock"] = toon("CliffRock", srgb("#6a6470"), srgb("#1a1a26"), rim=(1.0, 0.62, 0.4), rim_amt=0.45, paint=0.3)
    masonry(M["rock"], brick_w=9.0, row_h=2.2, mortar_col=(0.12, 0.12, 0.16), var=0.35, damp_h=0.0, streaks=True)
    M["sub"] = toon("Substructure", srgb("#5c5c66"), srgb("#161824"), rim=(0.6, 0.72, 1.0), rim_amt=0.5, paint=0.25)
    masonry(M["sub"], brick_w=1.2, row_h=0.5, mortar_col=(0.15, 0.15, 0.2), var=0.25, damp_h=4.0)
    M["sill"] = toon("TenementTrim", srgb("#7a7470"), srgb("#1c1c26"), rim=(0.6, 0.72, 1.0), rim_amt=0.5)
    M["cloth"] = toon("Laundry", srgb("#b89a84"), srgb("#3a2a34"), rim=(1.0, 0.8, 0.6), rim_amt=0.5)
    M["refl"] = flat("RiverGlints", (1.0, 0.55, 0.22), 1.2)
    M["lamp"] = flat("StreetLamp", (1.0, 0.65, 0.3), 12.0)
    M["clock"] = flat("ClockFace", (1.0, 0.85, 0.55), 5.0)
    M["rock_lit"] = M["rock"]
    # windows: no flat clipped rectangles — per-window (world-position cell noise) variation of brightness and hue:
    # bright warm / dim amber / candle-dark, plus a vertical gradient (lamp-lit lower sash, darker head = interior hint)
    for nm, base in (("WinGold", 1.6), ("WinWarm", 1.4)):
        mt = bpy.data.materials[nm]; n = mt.node_tree.nodes; l = mt.node_tree.links
        em = next(x for x in n if x.type == "EMISSION")
        geo = n.new("ShaderNodeNewGeometry"); vor = n.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 0.55
        l.new(geo.outputs["Position"], vor.inputs["Vector"])
        st = n.new("ShaderNodeValToRGB"); l.new(vor.outputs["Color"], st.inputs[0]); r = st.color_ramp
        r.elements[0].color = (0.08, 0.08, 0.08, 1); r.elements[1].position = 0.75; r.elements[1].color = (1, 1, 1, 1)
        e = r.elements.new(0.35); e.color = (0.35, 0.35, 0.35, 1)
        sep = n.new("ShaderNodeSeparateRGB") if hasattr(bpy.types, "ShaderNodeSeparateRGB") else n.new("ShaderNodeSeparateColor")
        l.new(st.outputs[0], sep.inputs[0])
        nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.8; l.new(geo.outputs["Position"], nz.inputs["Vector"])
        mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"; mm.inputs[1].default_value = 0.6; mm.inputs[2].default_value = 0.6
        l.new(nz.outputs["Fac"], mm.inputs[0])
        sm = n.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; l.new(sep.outputs[0], sm.inputs[0]); l.new(mm.outputs[0], sm.inputs[1])
        sm2 = n.new("ShaderNodeMath"); sm2.operation = "MULTIPLY"; sm2.inputs[1].default_value = base; l.new(sm.outputs[0], sm2.inputs[0])
        l.new(sm2.outputs[0], em.inputs["Strength"])
        hue = n.new("ShaderNodeValToRGB"); l.new(vor.outputs["Distance"], hue.inputs[0]); hr = hue.color_ramp
        hr.elements[0].color = (1.0, 0.62, 0.28, 1); hr.elements[1].color = (0.95, 0.36, 0.1, 1)
        l.new(hue.outputs[0], em.inputs["Color"])
    M["river"] = toon("River", srgb("#26344c"), srgb("#0a0e18"), rim=(1.0, 0.6, 0.3), rim_amt=0.8)
    M["ground"] = toon("LowerGround", srgb("#22242e"), srgb("#08090e"))
    M["cypress"] = toon("Cypress", srgb("#1f3524"), srgb("#060c08"), rim=(1.0, 0.7, 0.4), rim_amt=0.4)
    M["hull"] = toon("AirshipHull", srgb("#b89a74"), srgb("#2a1a14"), rim=(1.0, 0.7, 0.4), rim_amt=0.6)
    return M


# ============================================================ building grammar — Upper City
def _frame(x, y, z0, face):
    rz = math.degrees(math.atan2(face[1], face[0])) - 90   # local -y faces `face`
    m = Batch.mat((x, y, z0), (0, 0, rz))
    return rz, (lambda px, py, pz: m @ Vector((px, py, pz)))


def frustum(b, P, w, d, z, hgt, inset, rz_unused=None, top_inset=None):
    """Rectangular frustum (mansard / hipped roof) in a local frame."""
    ti = inset if top_inset is None else top_inset
    vs = [P(-w / 2, -d / 2, z), P(w / 2, -d / 2, z), P(w / 2, d / 2, z), P(-w / 2, d / 2, z),
          P(-w / 2 + ti, -d / 2 + inset, z + hgt), P(w / 2 - ti, -d / 2 + inset, z + hgt),
          P(w / 2 - ti, d / 2 - inset, z + hgt), P(-w / 2 + ti, d / 2 - inset, z + hgt)]
    b.add([tuple(v) for v in vs], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])


def prism(b, P, x0, x1, y0, y1, z, hgt):
    """Triangular pediment / gable prism, ridge along local x, apex centred."""
    xm = (x0 + x1) / 2
    vs = [P(x0, y0, z), P(x1, y0, z), P(xm, y0, z + hgt), P(x0, y1, z), P(x1, y1, z), P(xm, y1, z + hgt)]
    b.add([tuple(v) for v in vs], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])


def arch_opening(b, P, rz, cx, cy, zb, ow, oh):
    """Arched opening: rectangle + half-round head (on the local -y face)."""
    b.box(P(cx, cy, zb + (oh - ow / 2) / 2), (ow, 0.14, oh - ow / 2), (0, 0, rz))
    b.cyl(P(cx, cy, zb + oh - ow / 2), ow / 2, 0.14, (90, 0, rz), seg=10)


def neoclassical(B, W, x, y, z0, w, d, floors, face, detail=True):
    """Neoclassical block, front (local -y) toward `face`. Grammar: plinth, rusticated arcaded ground floor,
    piano nobile with pedimented windows + balconies, giant-order pilasters, string courses, entablature + cornice,
    balustrade or copper mansard with dormers, chimney stacks. Far LOD keeps silhouette (mansard, cornice, windows)."""
    fh = 4.0; gh = 5.2
    h = gh + (floors - 1) * fh
    rz, P = _frame(x, y, z0, face)
    lime = B["lime"]; trim = B["trim"]
    lime.box(P(0, 0, h / 2), (w, d, h), (0, 0, rz))
    trim.box(P(0, 0, 0.5), (w + 0.6, d + 0.6, 1.0), (0, 0, rz))                              # plinth
    trim.box(P(0, 0, gh - 0.25), (w + 0.35, d + 0.35, 0.5), (0, 0, rz))                       # ground-floor cornice
    trim.box(P(0, 0, h - 0.5), (w + 0.25, d + 0.25, 1.0), (0, 0, rz))                         # entablature
    trim.box(P(0, 0, h + 0.25), (w + 1.3, d + 1.3, 0.5), (0, 0, rz))                          # projecting cornice
    roof = rnd.random()
    mansard = roof < 0.72
    if mansard:
        frustum(B["copper"], P, w - 0.4, d - 0.4, h + 0.5, 3.6, 1.7)
        frustum(B["copper"], P, w - 3.8, d - 3.8, h + 4.1, 1.0, max(1.0, min(w, d) * 0.25))
    else:
        trim.box(P(0, 0, h + 1.1), (w, d, 1.2), (0, 0, rz))                                    # balustrade attic
        if rnd.random() < 0.5:
            frustum(B["copper"], P, w * 0.45, d * 0.45, h + 1.7, 2.5, 1.2)                      # hipped lantern roof
    for k in range(rnd.choice((2, 3, 4))):                                                     # chimney stacks
        cx = rnd.uniform(-w / 2 + 2, w / 2 - 2); cy = rnd.choice((-1, 1)) * (d / 2 - 3)
        trim.box(P(cx, cy, h + 3.6), (1.1, 2.4, 5.0), (0, 0, rz))
        trim.box(P(cx, cy, h + 6.2), (1.5, 2.8, 0.4), (0, 0, rz))
    nb = max(3, int(w / 3.4))
    bw = w / nb
    lit_p = rnd.uniform(0.35, 0.8)                     # per-building occupancy -> window variation
    # windows on sides + back (all LODs)
    for f in range(floors):
        wz = (1.6 if f == 0 else gh + (f - 1) * fh + 1.1)
        for (px, py, sw, sd) in ((0, d / 2 + 0.05, w * 0.84, 0.1), (-w / 2 - 0.05, 0, 0.1, d * 0.84), (w / 2 + 0.05, 0, 0.1, d * 0.84)) + \
                (() if detail else ((0, -d / 2 - 0.05, w * 0.84, 0.1),)):
            nwin = max(2, int(max(sw, sd) / 3.2))
            for i in range(nwin):
                t = (i + 0.5) / nwin - 0.5
                cx, cy = (px + t * sw, py) if sw > sd else (px, py + t * sd)
                W["lit" if rnd.random() < lit_p * 0.7 else "dark"].box(P(cx, cy, wz + 1.1), (1.2 if sw > sd else 0.12, 0.12 if sw > sd else 1.2, 2.2), (0, 0, rz))
    if mansard:
        for i in range(nb):                                                                     # dormers (all LODs)
            bx = -w / 2 + (i + 0.5) * bw
            trim.box(P(bx, -d / 2 + 1.0, h + 1.9), (1.4, 1.4, 1.8), (0, 0, rz))
            prism(B["copper"], P, bx - 0.9, bx + 0.9, -d / 2 + 0.2, -d / 2 + 1.8, h + 2.8, 0.8)
            W["lit" if rnd.random() < 0.3 else "dark"].box(P(bx, -d / 2 + 0.28, h + 1.8), (0.8, 0.1, 1.1), (0, 0, rz))
    if not detail:
        return h
    fy = -d / 2
    giant = rnd.random() < 0.55 and floors >= 4
    central = w > 19 and rnd.random() < 0.7
    for i in range(nb):
        bx = -w / 2 + (i + 0.5) * bw
        # ground floor: arcade of arched openings (shops / carriage arches) with keystones
        arch_opening(W["lit" if rnd.random() < 0.6 else "dark"], P, rz, bx, fy - 0.08, 0.9, bw * 0.62, 3.9)
        trim.box(P(bx, fy - 0.15, 4.35), (0.45, 0.3, 0.6), (0, 0, rz))
        trim.box(P(-w / 2 + i * bw, fy - 0.12, gh / 2), (0.5, 0.25, gh), (0, 0, rz))            # rusticated piers
        for f in range(1, floors):
            wz = gh + (f - 1) * fh
            lit = rnd.random() < lit_p
            W["lit" if lit else "dark"].box(P(bx, fy - 0.06, wz + 1.0 + (0.3 if f == 1 else 0) + 0.9), (1.25, 0.12, 2.9 if f == 1 else 2.3), (0, 0, rz))
            trim.box(P(bx, fy - 0.15, wz + 0.55), (1.8, 0.3, 0.2), (0, 0, rz))                  # sill
            if f == 1:                                                                         # piano nobile: pediments + balconies
                if i % 2 == 0: prism(trim, P, bx - 1.05, bx + 1.05, fy - 0.35, fy, wz + 3.8, 0.55)
                else: trim.box(P(bx, fy - 0.17, wz + 3.85), (2.0, 0.35, 0.3), (0, 0, rz))
                if rnd.random() < 0.6:
                    trim.box(P(bx, fy - 0.7, wz + 0.25), (2.4, 1.3, 0.22), (0, 0, rz))
                    trim.box(P(bx, fy - 1.3, wz + 0.75), (2.4, 0.12, 0.85), (0, 0, rz))       # balustrade
            elif f == floors - 1 and rnd.random() < 0.35:
                B["bronze"].box(P(bx, fy - 0.6, wz + 0.4), (2.0, 1.0, 0.12), (0, 0, rz))       # iron balcony
                B["bronze"].box(P(bx, fy - 1.05, wz + 0.9), (2.0, 0.06, 0.8), (0, 0, rz))
            else:
                trim.box(P(bx, fy - 0.15, wz + 3.45), (1.6, 0.28, 0.22), (0, 0, rz))           # lintel
        if giant and 0 < i:
            px = -w / 2 + i * bw
            trim.box(P(px, fy - 0.25, gh + (h - gh) / 2 - 0.5), (0.55, 0.4, h - gh - 1.0), (0, 0, rz))   # giant pilaster
            trim.box(P(px, fy - 0.35, h - 1.15), (0.85, 0.55, 0.35), (0, 0, rz))                         # capital
    for f in range(2, floors):                                                                 # string courses
        trim.box(P(0, fy - 0.1, gh + (f - 1) * fh), (w + 0.1, 0.25, 0.22), (0, 0, rz))
    for sx in (-1, 1):                                                                         # corner quoins
        trim.box(P(sx * (w / 2 - 0.2), fy - 0.12, h / 2), (0.7, 0.3, h - 0.4), (0, 0, rz))
    if floors >= 5 and rnd.random() < 0.45:                                                    # hanging banners
        for i in range(1, nb, 2):
            px = -w / 2 + i * bw
            B["banner"].box(P(px, fy - 0.45, gh + (h - gh) * 0.55), (1.1, 0.08, (h - gh) * 0.7), (0, 0, rz))
            B["gold"].box(P(px, fy - 0.5, gh + (h - gh) * 0.9 + 0.2), (1.5, 0.15, 0.2), (0, 0, rz))
    if rnd.random() < 0.5:                                                                     # sculpted relief frieze
        B["relief"].box(P(0, fy - 0.2, h - 0.5), (w - 1, 0.3, 0.9), (0, 0, rz))
        for q in range(int(w / 0.9)):
            B["relief"].box(P(-w / 2 + 0.6 + q * 0.9, fy - 0.4, h - 0.5 + rnd.uniform(-0.15, 0.15)), (0.45, 0.25, rnd.uniform(0.4, 0.8)), (0, 0, rz))
    if central:                                                                                # avant-corps + pediment
        cw = bw * (3 if nb >= 5 else 1)
        trim.box(P(0, fy - 0.35, h / 2), (cw + 0.8, 0.6, h), (0, 0, rz))
        for k in range(4 if cw > 6 else 2):
            px = -cw / 2 + k * cw / (3 if cw > 6 else 1)
            trim.cyl(P(px, fy - 0.85, gh + (h - gh) / 2), 0.38, h - gh, (0, 0, rz), seg=8)
        prism(trim, P, -cw / 2 - 0.8, cw / 2 + 0.8, fy - 1.3, fy + 0.6, h + 0.5, min(3.5, cw * 0.22))
    return h


def colonnade_front(B, x, y, z0, w, h, face, ncol):
    rz, P = _frame(x, y, z0, face)
    for i in range(ncol):
        px = -w / 2 + (i + 0.5) * w / ncol
        B["trim"].cyl(P(px, -2.5, 0.6 + h / 2), 0.62, h - 1.2, (0, 0, rz), seg=12, r2=0.55)   # tapered shaft
        B["trim"].box(P(px, -2.5, 0.35), (1.6, 1.6, 0.7), (0, 0, rz))                         # base
        B["trim"].box(P(px, -2.5, h - 0.3), (1.6, 1.6, 0.6), (0, 0, rz))                      # capital
    B["trim"].box(P(0, -2.5, h + 0.6), (w + 1, 3.0, 1.2), (0, 0, rz))                          # entablature
    B["trim"].box(P(0, -2.5, h + 1.35), (w + 1.8, 3.6, 0.35), (0, 0, rz))
    prism(B["trim"], P, -w / 2 - 0.9, w / 2 + 0.9, -4.3, -0.7, h + 1.5, w * 0.16)              # pediment
    prism(B["copper"], P, -w / 2 - 1.1, w / 2 + 1.1, -4.4, 1.0, h + 1.9, w * 0.16)             # pediment roof
    for s in range(7):   # grand stair
        B["trim"].box(P(0, -4.5 - s * 0.9, -s * 0.45 + 0.2), (w * 0.85 + s * 0.6, 0.9, 0.45), (0, 0, rz))


def dome(B, L, x, y, z, r, colonnaded=False):
    B["trim"].cyl((x, y, z + r * 0.3), r * 1.25, r * 0.6, seg=24)                             # base drum
    B["trim"].cyl((x, y, z + r * 0.85), r * 1.06, r * 0.5, seg=24)                            # windowed drum
    nw = 16
    for k in range(nw):
        a = 2 * math.pi * k / nw; c, s = math.cos(a), math.sin(a)
        if colonnaded:
            B["trim"].cyl((x + c * r * 1.18, y + s * r * 1.18, z + r * 0.85), r * 0.045, r * 0.5, seg=6)
        L["warm"].box((x + c * r * 1.07, y + s * r * 1.07, z + r * 0.85), (r * 0.12, r * 0.12, r * 0.3), (0, 0, math.degrees(a)))
    B["trim"].cyl((x, y, z + r * 1.12), r * 1.15, r * 0.08, seg=24)                           # cornice ring
    B["copper"].sphere((x, y, z + r * 1.15), r, (1, 1, 1.05), seg=24, rings=12)
    for k in range(8):                                                                       # ribs
        a = 2 * math.pi * k / 8
        for t in range(5):
            ph = t / 5 * math.pi / 2
            B["gold"].box((x + math.cos(a) * r * math.cos(ph) * 1.01, y + math.sin(a) * r * math.cos(ph) * 1.01, z + r * 1.15 + r * 1.05 * math.sin(ph)),
                          (r * 0.06, r * 0.06, r * 0.32))
    B["trim"].cyl((x, y, z + r * 2.35), r * 0.2, r * 0.4, seg=10)                             # lantern
    B["copper"].cyl((x, y, z + r * 2.7), r * 0.24, r * 0.3, seg=10, r2=0.02)
    B["gold"].cyl((x, y, z + r * 3.0), r * 0.03, r * 0.5, seg=6)


def tower(B, L, x, y, z, w, h):
    """Ornate clock / bell tower: rusticated base, shaft with quoins + string courses, clock stage with 4 lit faces,
    open arched belfry (corner piers, trapped-shadow lantern inside), balustrade, octagonal drum, copper cupola, gold spire."""
    lime = B["lime"]; trim = B["trim"]
    trim.box((x, y, z + 4), (w + 2, w + 2, 8))
    lime.box((x, y, z + h / 2), (w, w, h))
    for sx in (-1, 1):
        for sy in (-1, 1):
            trim.box((x + sx * w / 2, y + sy * w / 2, z + h / 2), (1.0, 1.0, h))              # quoins
    for k in range(1, int(h / 10)):
        trim.box((x, y, z + k * 10), (w + 0.5, w + 0.5, 0.5))
    for k in range(int(h / 10)):                                                             # slit windows
        for a in range(4):
            dx, dy = [(0, -1), (1, 0), (0, 1), (-1, 0)][a]
            L["dark"].box((x + dx * (w / 2 + 0.05), y + dy * (w / 2 + 0.05), z + 6 + k * 10), (0.9 if dy else 0.12, 0.12 if dy else 0.9, 2.6))
    zc = z + h
    trim.box((x, y, zc + 0.6), (w + 2.2, w + 2.2, 1.2))
    lime.box((x, y, zc + 4.5), (w + 0.8, w + 0.8, 7))                                         # clock stage
    for a in range(4):
        dx, dy = [(0, -1), (1, 0), (0, 1), (-1, 0)][a]
        rot = (90, 0, 0) if dy else (0, 90, 0)
        L["clock"].cyl((x + dx * (w / 2 + 0.5), y + dy * (w / 2 + 0.5), zc + 4.5), w * 0.32, 0.2, rot, seg=20)
        trim.cyl((x + dx * (w / 2 + 0.45), y + dy * (w / 2 + 0.45), zc + 4.5), w * 0.38, 0.2, rot, seg=20)
    trim.box((x, y, zc + 8.4), (w + 2.0, w + 2.0, 0.8))
    zb = zc + 8.8; bh = w * 0.9                                                              # belfry
    for sx in (-1, 1):
        for sy in (-1, 1):
            lime.box((x + sx * (w / 2 - 0.6), y + sy * (w / 2 - 0.6), zb + bh / 2), (1.4, 1.4, bh))
    for a in range(4):
        dx, dy = [(0, -1), (1, 0), (0, 1), (-1, 0)][a]
        rot = (90, 0, 0) if dy else (0, 90, 0)
        trim.cyl((x + dx * (w / 2 - 0.2), y + dy * (w / 2 - 0.2), zb + bh - w * 0.33), w * 0.36, 0.8, rot, seg=12)   # arch heads
    L["glass"].cyl((x, y, zb + bh * 0.45), w * 0.22, bh * 0.6, seg=12)
    L["shadow"].sphere((x, y, zb + bh * 0.45), w * 0.12, (1, 1, 2.0), seg=10, rings=8)
    trim.box((x, y, zb + bh + 0.5), (w + 1.6, w + 1.6, 1.0))
    trim.box((x, y, zb + bh + 1.6), (w + 0.6, w + 0.6, 1.2))                                  # balustrade
    trim.cyl((x, y, zb + bh + 3.6), w * 0.42, 3.2, seg=8)                                     # octagonal drum
    B["copper"].sphere((x, y, zb + bh + 5.2), w * 0.44, (1, 1, 1.35), seg=16, rings=8)
    B["copper"].cyl((x, y, zb + bh + 5.2 + w * 0.6 + 2), w * 0.08, 4.0, seg=8, r2=0.02)
    B["gold"].cyl((x, y, zb + bh + 5.2 + w * 0.6 + 5), 0.15, 4, seg=6)


def palace(B, W, L, x, y, z, face, scale=1.0):
    w, d = 96 * scale, 44 * scale
    rz, P = _frame(x, y, z, face)
    h = neoclassical(B, W, x, y, z, w, d, 4, face)
    off = Vector((face[0], face[1], 0)) * (d / 2)
    colonnade_front(B, x + off.x, y + off.y, z, w * 0.46, h * 0.95, face, int(12 * scale))
    # end pavilions stepping forward with their own pediments
    side = Vector((-face[1], face[0], 0))
    for sx in (-1, 1):
        c = Vector((x, y, 0)) + side * sx * w * 0.42 + off * 0.3
        neoclassical(B, W, c.x, c.y, z, 16 * scale, d * 0.9, 5, face)
        dome(B, L, c.x, c.y, z + h + 6, 5.5 * scale)
    dome(B, L, x - off.x * 0.2, y - off.y * 0.2, z + h + 2, 15 * scale, colonnaded=True)        # great dome
    B["relief"].box(P(0, -d / 2 - 5.0, h * 0.95 + 2.2), (w * 0.3, 0.6, w * 0.06), (0, 0, rz))   # pediment sculpture group
    for q in range(14):
        B["relief"].sphere(P(-w * 0.15 + q * w * 0.3 / 13, -d / 2 - 5.2, h * 0.95 + 2.2 + rnd.uniform(0, w * 0.04)), 0.7 * scale, (1, 0.6, 1.8), seg=6, rings=4)
    for i in range(6):                                                                       # great banners on portico
        B["banner"].box(P(-w * 0.2 + i * w * 0.08, -d / 2 - 6.0, h * 0.55), (2.2, 0.1, h * 0.7), (0, 0, rz))
    # terrace + balustrade in front
    B["trim"].box(P(0, -d / 2 - 14, -1.5), (w * 1.2, 16, 3), (0, 0, rz))
    for k in range(int(w * 1.2 / 3)):
        B["trim"].box(P(-w * 0.6 + k * 3 + 1.5, -d / 2 - 21.6, 0.5), (0.4, 0.4, 1.2), (0, 0, rz))
    B["trim"].box(P(0, -d / 2 - 21.6, 1.15), (w * 1.2, 0.6, 0.25), (0, 0, rz))


def shadow_lantern(B, L, x, y, z, h=6.0):
    B["bronze"].cyl((x, y, z + h / 2), 0.12, h, seg=6)
    B["bronze"].cyl((x, y, z + h + 1.1), 0.55, 0.2, seg=8)
    L["glass"].cyl((x, y, z + h + 0.5), 0.45, 1.1, seg=8)
    L["shadow"].sphere((x, y, z + h + 0.45), 0.2, (0.8, 0.8, 2.0), seg=6, rings=5)


def statues(B, x, y, z, w, d, side):
    """Rooftop statue row on the gorge-facing cornice (pedestal, robed figure, head)."""
    fx = x - side * (d / 2 - 0.6)
    for k in range(rnd.choice((2, 3, 4))):
        sy = y - w / 2 + 1.5 + k * (w - 3) / 3
        B["trim"].box((fx, sy, z + 0.6), (1.4, 1.4, 1.2))
        B["relief"].cyl((fx, sy, z + 2.6), 0.55, 2.8, seg=8, r2=0.35)
        B["relief"].sphere((fx, sy, z + 4.3), 0.38, seg=6, rings=4)


def cypress(B, x, y, z, h):
    B["cypress"].cyl((x, y, z + h / 2), h * 0.12, h, seg=8, r2=0.2)


def bush(B, x, y, z, r):
    B["cypress"].sphere((x, y, z + r * 0.6), r, (1, 1, 0.8), seg=7, rings=4)


def upper_city(B, W, L, side):
    """Street grid on one plateau. Near rim: detailed blocks facing the gorge; inland: LOD blocks; terraces step up
    inland with arcaded retaining walls; heights vary; avenues of cypress; plazas."""
    face = (-side, 0)
    for gy in range(int(Y0) + 10, int(Y1), 28):
        for gi, gx in enumerate(range(8, 760, 28)):
            if rnd.random() < 0.07:  # plazas / gardens
                px0 = side * (RIM + gx + 12)
                B["trim"].box((px0, gy, TOP + 0.15), (24, 24, 0.3))
                for e in (-1, 1):
                    B["cypress"].box((px0 + e * 10, gy, TOP + 0.9), (1.4, 20, 1.5)); B["cypress"].box((px0, gy + e * 10, TOP + 0.9), (20, 1.4, 1.5))
                B["bronze"].box((px0, gy, TOP + 2), (2, 2, 4)); B["lime"].box((px0, gy, TOP + 5.5), (1, 1, 3))
                for k in range(4): bush(B, side * (RIM + gx + 12) + rnd.uniform(-8, 8), gy + rnd.uniform(-8, 8), TOP + 0.5, rnd.uniform(2, 3.5))
                continue
            x = side * (RIM + gx + 12); y = gy + rnd.uniform(-1.5, 1.5)
            if abs(y - BY) < 44: continue
            if any(math.hypot(x - px, y - py) < pr for px, py, pr in PALACE_SITES): continue                               # railway corridor
            lev = min(7, max(0, int((gx - 40) / 55)))
            z = TOP + lev * 9                                           # terraces stepping back
            near = gx < 180 and gy < 1000
            floors = rnd.choice((3, 3, 4, 5, 5, 6, 7, 8, 9)) + (1 if lev > 2 else 0)
            w = rnd.uniform(15, 27); d = rnd.uniform(14, 22)
            h = neoclassical(B, W, x, y, z, w, d, floors, face, detail=near)
            if near and gx < 70 and rnd.random() < 0.3:
                ox = x - side * d / 2
                colonnade_front(B, ox, y, z, w * 0.7, min(h * 0.8, 18), face, max(4, int(w / 3.5)))
            if near or rnd.random() < 0.4:
                statues(B, x, y, z + h + 0.5, w, d, side)
            r = rnd.random()
            if r < 0.09:
                dome(B, L, x, y, z + h + 1.0, rnd.uniform(4.5, 8.5), colonnaded=rnd.random() < 0.4)
            elif r < 0.12 and gy > 100:
                tower(B, L, x, y, z + h, rnd.uniform(5, 7), rnd.uniform(10, 26))
            elif r < 0.16:
                B["copper"].cyl((x, y, z + h + 4), min(w, d) * 0.28, 8, seg=4, r2=0.3)          # pyramidal spire roof
            if gi == 0 or rnd.random() < 0.08:
                shadow_lantern(B, L, x + side * -14, y + 13, z)
            if rnd.random() < 0.35:
                for k in range(3): cypress(B, x - side * 13, y + rnd.uniform(-10, 10), z, rnd.uniform(8, 13))
            # terrace retaining wall + arcade where the level steps
            if gx >= 40 and (gx - 40) % 55 < 28 and lev > 0:
                wx = x - side * 15
                B["lime"].box((wx, y, z - 4.5), (3, 28, 9))
                B["trim"].box((wx, y, z + 0.2), (3.6, 28, 0.5))
                if near or gy < 1200:
                    for k in range(4):
                        W["dark"].box((wx - side * 1.55, y - 10.5 + k * 7, z - 5.5), (0.12, 3.6, 5.5))
    # rim: arcaded retaining wall + buttresses + balustrade + lanterns + vegetation (weathered stone, catches rim light)
    for k in range(int((Y1 - Y0) / 8)):
        y = Y0 + k * 8
        B["wall"].box((side * (RIM - 2), y, TOP - 8), (8, 8, 16))
        if k % 3 == 0:
            B["wall"].box((side * (RIM - 6.8), y + 4, TOP - 9), (2.4, 2.2, 18))                 # buttress
            B["wall"].box((side * (RIM - 7.6), y + 4, TOP - 17.5), (3.4, 3.0, 2))
        lit = rnd.random() < 0.3
        W["lit" if lit else "dark"].box((side * (RIM - 6.08), y, TOP - 8.5), (0.14, 3.4, 4.4))  # arcade
        W["lit" if lit else "dark"].cyl((side * (RIM - 6.08), y, TOP - 6.3), 1.7, 0.14, (0, 90, 0), seg=10)
        B["trim"].box((side * (RIM - 6.3), y, TOP - 3.2), (0.8, 8, 0.5))
        B["trim"].box((side * (RIM - 5.8), y, TOP + 0.2), (1.8, 8, 0.6))
        B["trim"].box((side * (RIM - 6.2), y, TOP + 1.3), (0.5, 8, 0.3))                        # balustrade rail
        for q in range(4):
            B["trim"].box((side * (RIM - 6.2), y - 3 + q * 2, TOP + 0.8), (0.35, 0.35, 1.0))
        if k % 4 == 0:
            shadow_lantern(B, L, side * (RIM - 5), y, TOP + 0.5, 5)
        if rnd.random() < 0.6:
            bush(B, side * (RIM - 3), y + rnd.uniform(-3, 3), TOP + 0.4, rnd.uniform(1.5, 2.8))
        if rnd.random() < 0.5:
            bush(B, side * (RIM - 7.5 + rnd.uniform(-1, 1)), y + rnd.uniform(-3, 3), TOP - 17 - rnd.uniform(0, 6), rnd.uniform(1.2, 2.6))   # growth below wall
    B["lime"].box((side * (RIM + 400), (Y0 + Y1) / 2, TOP - 6), (800, Y1 - Y0, 12))


# ============================================================ Lower City grammar
LAUNDRY = []


def tenement(B, W, x, y, z0, w, d, h, rz, detail=True):
    m = Batch.mat((x, y, z0), (0, 0, rz))
    P = lambda px, py, pz: m @ Vector((px, py, pz))
    mat_ = rnd.choice(("brick", "plaster", "plaster", "plaster2"))
    B[mat_].box(P(0, 0, h / 2), (w, d, h), (0, 0, rz))
    rh = rnd.uniform(1.5, 3.0)                                       # pitched roof w/ eaves (prism)
    pts = [(-w / 2 - 0.6, -d / 2 - 0.6, h), (w / 2 + 0.6, -d / 2 - 0.6, h), (w / 2 + 0.6, d / 2 + 0.6, h), (-w / 2 - 0.6, d / 2 + 0.6, h),
           (-w / 2 - 0.6, 0, h + rh), (w / 2 + 0.6, 0, h + rh)]
    rt = rnd.random()
    if rt < 0.22:                                                    # flat roof: parapet + water tank / rooftop shack
        B["sill"].box(P(0, 0, h + 0.5), (w + 0.3, d + 0.3, 1.0), (0, 0, rz))
        if rnd.random() < 0.5:
            B["rust"].cyl(P(rnd.uniform(-w / 4, w / 4), rnd.uniform(-d / 4, d / 4), h + 3.2), 1.3, 2.6, seg=8)
            B["rust"].cyl(P(0, 0, h + 4.8), 1.4, 0.8, seg=8, r2=0.1) if False else None
        else:
            B["plaster2"].box(P(rnd.uniform(-w / 4, w / 4), d / 5, h + 1.6), (w * 0.35, d * 0.35, 2.6), (0, 0, rz))
    elif rt < 0.35:                                                  # mansard-ish garret
        frustum(B["slate"], P, w + 0.6, d + 0.6, h, rh + 1.2, 1.4)
    else:
        B["slate" if rnd.random() < 0.7 else "rust"].add([tuple(P(*p)) for p in pts], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    floors = max(2, int(h / 3.0))
    nwx = max(1, int(w / 2.4))
    occ = rnd.uniform(0.25, 0.65)
    for f in range(floors):
        for i in range(nwx):
            px = -w / 2 + (i + 0.5) * w / nwx
            if rnd.random() < 0.75:
                lit = rnd.random() < occ
                W["warm" if lit else "dark"].box(P(px, -d / 2 - 0.05, 1.6 + f * 3.0), (0.9, 0.1, 1.4), (0, 0, rz))
                if detail:
                    B["sill"].box(P(px, -d / 2 - 0.1, 0.85 + f * 3.0), (1.2, 0.3, 0.14), (0, 0, rz))           # sill
                    B["sill"].box(P(px, -d / 2 - 0.08, 2.4 + f * 3.0), (1.15, 0.2, 0.16), (0, 0, rz))           # lintel
                    if not lit and rnd.random() < 0.5:                                                         # shutters
                        sh = B["rust"] if rnd.random() < 0.5 else B["slate"]
                        for e in (-1, 1): sh.box(P(px + e * 0.72, -d / 2 - 0.1, 1.6 + f * 3.0), (0.5, 0.08, 1.5), (0, 0, rz))
            if detail and rnd.random() < 0.25:
                W["warm" if rnd.random() < occ * 0.6 else "dark"].box(P(-w / 2 - 0.05, -d / 2 + (i + 0.5) * d / nwx, 1.6 + f * 3.0), (0.1, 0.9, 1.4), (0, 0, rz))
        if detail:
            B["sill"].box(P(0, -d / 2 - 0.12, 0.6 + f * 3.0), (w + 0.1, 0.25, 0.18), (0, 0, rz))       # floor band
            if rnd.random() < 0.3 and f > 0:                                                       # wooden/iron balcony
                bw = w * rnd.uniform(0.4, 0.9)
                B["rust"].box(P(0, -d / 2 - 0.7, 0.4 + f * 3.0), (bw, 1.4, 0.15), (0, 0, rz))
                B["rust"].box(P(0, -d / 2 - 1.35, 0.9 + f * 3.0), (bw, 0.06, 0.9), (0, 0, rz))
                for q in range(int(bw / 0.9)):
                    B["rust"].box(P(-bw / 2 + q * 0.9, -d / 2 - 1.35, 0.9 + f * 3.0), (0.06, 0.06, 0.95), (0, 0, rz))
                if rnd.random() < 0.6:                                                             # laundry
                    for q in range(rnd.randint(2, 5)):
                        LAUNDRY.append((P(-bw / 2 + 0.4 + q * bw / 5, -d / 2 - 1.5, 1.9 + f * 3.0), rz))
    if detail and rnd.random() < 0.35:                                                             # external zig-zag stair
        sx = rnd.choice((-1, 1)) * (w / 2 + 0.7)
        for f in range(floors):
            B["rust"].box(P(sx, -d / 2 + 1.2, 3.0 * f + 1.5), (1.2, 2.6, 0.12), (0, 0, rz))
            B["rust"].box(P(sx, -d / 2 + 1.2, 3.0 * f + 1.5), (1.2, 0.08, 3.2), (math.degrees(math.atan2(3, 2.4)) * (1 if f % 2 else -1), 0, rz))
            B["rust"].box(P(sx + (0.6 if sx > 0 else -0.6), -d / 2 + 1.2, 3.0 * f + 2.0), (0.06, 2.6, 1.0), (0, 0, rz))
    if rnd.random() < 0.6:
        B["brick"].box(P(w * rnd.uniform(-0.35, 0.35), d * 0.2, h + rh + 0.4), (0.8, 0.8, 2.6), (0, 0, rz))    # chimney stack
    if detail and rnd.random() < 0.25:
        B["rust"].box(P(rnd.uniform(-w / 3, w / 3), -d / 2 - 0.9, 3.0), (2.5, 1.8, 0.12), (12, 0, rz))       # shop awning
    if detail:
        B["iron"].box(P(rnd.choice((-1, 1)) * (w / 2 - 0.3), -d / 2 - 0.2, h / 2), (0.18, 0.18, h), (0, 0, rz))   # drainpipe
        if rnd.random() < 0.4:                                                                         # shop sign, lit
            W["warm" if rnd.random() < 0.6 else "dark"].box(P(rnd.uniform(-w / 4, w / 4), -d / 2 - 0.25, rnd.choice((3.6, 6.6))), (rnd.uniform(2, 4), 0.12, 0.8), (0, 0, rz))
        if rnd.random() < 0.3:                                                                         # projecting blade sign
            B["rust"].box(P(-w / 2 + 0.3, -d / 2 - 0.9, rnd.uniform(4, h - 2)), (0.12, 1.4, 2.4), (0, 0, rz))


def lower_city(B, W, F):
    # urban hill: terraces of tenements climbing the cliff bases on both sides, stacked, with walkways and stairs
    for i in range(int(os.environ.get("NTEN", "2600"))):
        side = rnd.choice((-1, 1)); y = rnd.uniform(Y0 + 40, Y1 - 300)
        u = rnd.random() ** 1.2
        zb = u * 62
        x = side * (GX - 36 + u * 42 + rnd.uniform(-3, 3))
        w, d, h = rnd.uniform(6, 12), rnd.uniform(6, 10), rnd.uniform(8, 18)
        h += u * 26                                                                 # taller up the slope -> urban hill
        if rnd.random() < 0.18: w, d, h = rnd.uniform(8, 12), rnd.uniform(7, 10), rnd.uniform(34, 52)   # tenement towers
        if abs(y - CAM[1]) < 110 and abs(x - CAM[0]) < 70: continue                      # keep camera terrace clear
        if y < 380: w, d, h = rnd.uniform(10, 16), rnd.uniform(8, 12), rnd.uniform(18, 34) + u * 15   # big tenements near camera
        # front (local -y) faces the gorge axis for half, the camera (-y) for the other half
        rz = ((-90 if side < 0 else 90) + rnd.uniform(-10, 10)) if rnd.random() < 0.5 else rnd.uniform(-10, 10)
        near = y < 650
        B["sub"].box((x + side * 4, y, zb / 2 - 2), (w + 6, d, zb + 4))       # stone substructure on the slope
        if zb > 8 and near and rnd.random() < 0.5:
            W["dark"].box((x, y - d / 2 - 0.05, zb - 3.2), (2.2, 0.1, 3.0))     # cellar arch
        tenement(B, W, x, y, zb, w, d, h, rz, near)
        if rnd.random() < 0.55:
            tenement(B, W, x - side * 2, y + rnd.uniform(-2, 2), zb + h + 1.8, w * 0.75, d * 0.8, rnd.uniform(5, 9), rz + 6, near)
        if rnd.random() < 0.25:
            B["rust"].box((x - side * 7, y, zb + h * 0.55), (10, 1.3, 0.3))   # walkway
            B["rust"].box((x - side * 7, y - 0.6, zb + h * 0.55 + 0.6), (10, 0.06, 0.9))
        if rnd.random() < 0.15:
            B["rust"].box((x - side * 5, y + 5, zb * 0.5), (1.6, 1.6, zb + 2))  # stair tower
            W["warm"].box((x - side * 5, y + 4.15, zb * 0.5), (0.5, 0.1, zb * 0.8))
    # gorge floor: dense blocks along the river
    for i in range(int(os.environ.get("NFLOOR", "1700"))):
        y = rnd.uniform(Y0 + 40, Y1 - 200); x = rnd.uniform(-GX + 18, GX - 18)
        if abs(x - river_x(y)) < 15: continue
        if y < CAM[1] + 130: continue
        w, d, h = rnd.uniform(6, 11), rnd.uniform(6, 10), rnd.uniform(7, 20)
        if y < 380: w, d, h = rnd.uniform(9, 15), rnd.uniform(8, 12), rnd.uniform(14, 28)
        tenement(B, W, x, y, 0, w, d, h, rnd.uniform(-12, 12) + rnd.choice((0, 0, 90)), y < 500)
    # factories: brick halls, sawtooth roofs, tall lit arched windows, chimneys
    chim = []
    for i in range(14):
        side = rnd.choice((-1, 1)); x = side * rnd.uniform(35, 65); y = 80 + i * 85 + rnd.uniform(-20, 20)
        B["brick"].box((x, y, 9), (26, 42, 18))
        for k in range(6):
            pts = [(x - 13, y - 21 + k * 7, 18), (x + 13, y - 21 + k * 7, 18), (x + 13, y - 21 + k * 7, 22.5), (x - 13, y - 21 + k * 7, 22.5),
                   (x - 13, y - 14 + k * 7, 18), (x + 13, y - 14 + k * 7, 18)]
            B["slate"].add(pts, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)])
            F["dim"].add([(x - 12.8, y - 21 + k * 7 - 0.05, 18.3), (x + 12.8, y - 21 + k * 7 - 0.05, 18.3), (x + 12.8, y - 21 + k * 7 - 0.05, 22.2), (x - 12.8, y - 21 + k * 7 - 0.05, 22.2)], [(0, 1, 2, 3)])
        for k in range(5):                                                       # tall arched windows facing camera + gorge
            for (wx, wy, sx, sy) in ((x - 10 + k * 5, y - 21.06, 2.6, 0.1), (x - side * 13.06, y - 16 + k * 8, 0.1, 2.6)):
                F["dim"].box((wx, wy, 8), (sx, sy, 9))
                F["dim"].cyl((wx, wy, 12.5), 1.3, 0.1, (90, 0, 0) if sy < 1 else (0, 90, 0), seg=10)
        B["slate"].box((x, y, 18.2), (26.6, 42.6, 0.6))
        for k in range(rnd.choice((2, 2, 3))):
            cx, cy, ch = x + rnd.uniform(-8, 8), y + rnd.uniform(-15, 15), rnd.uniform(45, 70)
            B["brick"].cyl((cx, cy, ch / 2), 2.0, ch, seg=12, r2=1.4)
            B["rust"].cyl((cx, cy, ch - 1), 1.8, 1.2, seg=12)
            for q in range(3): B["rust"].cyl((cx, cy, ch * (0.3 + q * 0.2)), 2.0 - q * 0.15, 0.4, seg=12)
            chim.append((cx, cy, ch))
        # gantry / conveyor toward the cliff
        B["iron"].box((x + side * 22, y + 10, 26), (20, 1.6, 1.4), (0, -side * 25, 0))
    # river + stone bridges + light reflections
    for k in range(199):
        ya = Y0 + k * (Y1 - Y0) / 199; yb = Y0 + (k + 1) * (Y1 - Y0) / 199
        F["river"].add([(river_x(ya) - 14, ya, 0.3), (river_x(ya) + 14, ya, 0.3), (river_x(yb) + 14, yb, 0.3), (river_x(yb) - 14, yb, 0.3)], [(0, 1, 2, 3)])
    for k in range(500):
        y = rnd.uniform(Y0 + 40, Y1 - 300); x = river_x(y) + rnd.choice((-1, 1)) * rnd.uniform(3, 13)
        F["refl"].box((x, y, 0.35), (rnd.uniform(0.08, 0.25), rnd.uniform(0.8, 3.5), 0.02))
    for k in range(9):
        y = 40 + k * 150
        B["slate"].box((river_x(y), y, 6), (34, 6, 1.6))
        for s in (-1, 0, 1):
            B["sub"].box((river_x(y) + s * 9, y, 2.6), (2.4, 6, 5.2))
        B["sub"].box((river_x(y), y - 3.1, 7.3), (34, 0.4, 1.0))
        for q in range(4):
            F["lamp"].sphere((river_x(y) - 15 + q * 10, y - 3, 8.6), 0.35)
    # quays along the river
    for s in (-1, 1):
        for k in range(120):
            y = Y0 + 40 + k * 12
            B["sub"].box((river_x(y) + s * 15, y, 1.4), (2.5, 12.4, 2.8))
            if k % 3 == 0: F["lamp"].sphere((river_x(y) + s * 15, y, 4.0), 0.3)
    return chim


def laundry(coll, M):
    b = Batch()
    for p, rz in LAUNDRY:
        b.box(p, (rnd.uniform(0.5, 0.9), 0.05, rnd.uniform(0.6, 1.1)), (0, 0, rz))
    return b.finish("Laundry", M["cloth"], coll)


# ============================================================ cliffs, bridge, lifts, train, airships
def cliffs(coll, M):
    objs = []
    for side in (-1, 1):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=110, y_subdivisions=340, size=1)
        o = bpy.context.object; o.name = f"Cliff{side}"
        for c in o.users_collection: c.objects.unlink(o)
        coll.objects.link(o)
        for v in o.data.vertices:
            u, t = v.co.x + 0.5, v.co.y + 0.5
            z = -2 + u * (TOP + 2)
            # overhangs & ledges: profile with steps
            # sedimentary strata: sawtooth ledges (beds overhang slightly, then step back), thick beds every ~22 m
            bed = (z / 7.5 + 0.6 * math.sin(t * 13 + side)) % 1.0
            thick = (z / 22.0 + 0.3 * math.sin(t * 5)) % 1.0
            strata = 2.6 * bed + (4.5 if thick > 0.82 else 0.0)
            # buttresses / ribs: vertical fins between gullies
            rib = 7 * max(0.0, math.sin(t * 95 + 2 * math.sin(t * 23))) ** 3
            prof = LEAN * u + 6 * math.sin(u * 9 + t * 7) + strata - rib
            x = side * (GX + prof + 8 * math.sin(t * 31 + side) + 5 * math.sin(t * 77))
            v.co = Vector((x, Y0 + t * (Y1 - Y0), z))
        for nm, ts, st in (("rock", 18, 6), ("crack", 4, 2)):
            tx = bpy.data.textures.new(f"{nm}{side}", "CLOUDS" if nm == "rock" else "STUCCI"); tx.noise_scale = ts
            d = o.modifiers.new(nm, "DISPLACE"); d.texture = tx; d.strength = st; d.direction = "X"; d.texture_coords = "GLOBAL"
        o.data.materials.append(M["rock"])
        for p in o.data.polygons: p.use_smooth = False
        objs.append(o)
    return objs


def bridge(B, W):
    BZ = TOP + 8
    span = 2 * RIM + 20
    B["iron"].box((0, BY, BZ), (span, 46, 2.4))
    for s in (-1, 1):
        B["iron"].box((0, BY + s * 23, BZ + 1.6), (span, 0.5, 1.6))
    n = 48
    pts = []
    for k in range(n + 1):
        t = k / n; x = -span / 2 + t * span; z = BZ - 3 - 40 * (1 - (2 * t - 1) ** 2)
        pts.append((x, z))
    for s in (-1, 1):
        for k in range(n):
            (x0, z0), (x1, z1) = pts[k], pts[k + 1]
            L = math.hypot(x1 - x0, z1 - z0); ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
            B["iron"].box(((x0 + x1) / 2, BY + s * 20, (z0 + z1) / 2), (L + 0.2, 1.6, 2.6), (0, -ang, 0))
            if k % 2 == 0:
                B["iron"].box((x0, BY + s * 20, (z0 + BZ) / 2), (0.4, 0.4, max(0.5, BZ - z0)))
                if k % 4 == 0 and 0 < k < n:   # X bracing
                    B["iron"].box((x0, BY, (z0 + BZ) / 2), (0.4, 40, 0.4), (30, 0, 0))
    # continuous railway: arched masonry viaduct from each bridge abutment inland to the horizon, rails + catenary
    for s in (-1, 1):
        x0 = s * (RIM - 8); n = 70
        for k in range(n):
            x = x0 + s * k * 12
            B["wall"].box((x, BY, BZ - 0.8), (12.2, 46, 2.4))
            B["trim"].box((x, BY - 23.2, BZ + 0.2), (12.2, 0.5, 1.4)); B["trim"].box((x, BY + 23.2, BZ + 0.2), (12.2, 0.5, 1.4))
            B["wall"].box((x + s * 6, BY, (BZ + TOP) / 2 - 1), (3.2, 44, BZ - TOP))                # pier
            if k % 3 == 0:
                B["iron"].box((x, BY - 22.6, BZ + 6), (0.4, 0.4, 12)); B["iron"].box((x, BY, BZ + 12), (0.3, 45, 0.3))
        L = n * 12
        for o in (-11, -6, 6, 11):                                                                 # 4 broad-gauge tracks
            B["iron"].box((x0 + s * L / 2, BY + o, BZ + 0.7), (L, 0.4, 0.4))
            B["iron"].box((x0 + s * L / 2, BY + o * 0.2, BZ + 0.7), (L, 0.4, 0.4))
    # grand terminal stations on both clifftops: arched iron train sheds the tracks run into, lit gable screens
    for s in (-1, 1):
        sx0 = s * (RIM + 30); L = 130
        cx = sx0 + s * L / 2
        for q in range(14):                                                                    # arched ribs
            x = sx0 + s * q * L / 13
            for a in range(12):
                a0 = math.pi * a / 12; a1 = math.pi * (a + 1) / 12; rr = 30
                p0 = (rr * math.cos(a0), BZ + 2 + rr * 0.8 * math.sin(a0)); p1 = (rr * math.cos(a1), BZ + 2 + rr * 0.8 * math.sin(a1))
                ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
                B["iron"].box((x, BY + (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), (1.0, ln + 0.2, 1.0), (ang, 0, 0))
        for a in range(12):                                                                    # roof skin bands (copper, glazed strips lit)
            a0 = math.pi * (a + 0.5) / 12
            yy = BY + 30 * math.cos(a0); zz = BZ + 2 + 24 * math.sin(a0)
            (W["lit"] if a % 3 == 1 else B["copper"]).box((cx, yy, zz), (L, 7.6, 0.5), (math.degrees(a0) - 90, 0, 0))
        B["lime"].box((cx, BY - 33, BZ - 2), (L, 6, 22)); B["lime"].box((cx, BY + 33, BZ - 2), (L, 6, 22))     # side halls
        for q in range(12):
            W["lit"].box((sx0 + s * (5 + q * 10), BY - 36.1, BZ + 1), (4.5, 0.2, 9))
        for q in range(-5, 6):                                                                 # gable screen mullions facing the gorge
            B["iron"].box((sx0, BY + q * 5, BZ + 2 + 12), (0.6, 0.5, 24 * math.cos(q / 6 * math.pi / 2) + 0.1))
        for q in range(3):
            W["lit"].box((sx0 + s * 2, BY, BZ + 4 + q * 7), (0.2, 40 - q * 10, 0.6))
    for o in (-11, -6, -2.2, 2.2, 6, 11):                                                          # rails over the bridge
        B["iron"].box((0, BY + o, BZ + 1.4), (2 * RIM + 20, 0.4, 0.4))
    return BY, BZ


def train(coll, M, BY, BZ):
    """Gold freight train at true scale (director notes 020 v2): one wide, heavy, monolithic-style design, but a locomotive
    plus N_CARS separate wagons with visible gaps and couplers. Car ~10 m x 5 m wide x 4.6 m tall on bogies; whole train
    ~80 m, about 0.3 of the 260 m bridge span, running on the near broad-gauge pair (rails BY-11 / BY-6)."""
    B = Batch(); W = Batch(); G = Batch(); S = Batch()
    n_cars = int(os.environ.get("N_CARS", "6"))
    CL, CW, CH, GAP = 9.6, 5.0, 4.6, 1.3
    LL = 13.0
    z0 = 1.0                                                        # body floor above rail (bogies below)
    def wagon(x0, L, loco=False):
        cx = x0 + L / 2
        B.box((cx, 0, z0 + CH / 2), (L, CW, CH))                                     # monolithic gold hull
        B.box((cx, 0, z0 + CH + 0.25), (L - 0.8, CW - 0.6, 0.5))                       # roof step
        G.box((cx, 0, z0 + 0.35), (L + 0.1, CW + 0.15, 0.7))                           # bronze sill
        G.box((cx, 0, z0 + CH - 0.3), (L + 0.1, CW + 0.12, 0.25))                      # top strake
        for q in range(1, int(L // 2.4)):                                             # panel ribs
            G.box((x0 + q * L / int(L // 2.4), 0, z0 + CH / 2), (0.18, CW + 0.1, CH - 0.8))
        for bx in (x0 + 1.8, x0 + L - 1.8):                                           # bogies + wheels
            G.box((bx, 0, 0.55), (2.6, CW - 0.6, 0.6))
            for wx in (bx - 0.75, bx + 0.75):
                for sy in (-1, 1): G.cyl((wx, sy * 2.2, 0.5), 0.5, 0.25, (90, 0, 0), seg=8)
        nw = int(L // 1.6)
        for sy in (-1, 1):                                                             # lit window slots
            for q in range(nw):
                W.box((x0 + 0.9 + q * (L - 1.8) / max(1, nw - 1), sy * (CW / 2 + 0.03), z0 + CH * 0.62), (0.7, 0.06, 0.8))
    x = 0.0
    starts = []
    for i in range(n_cars):                                         # wagons tail -> head, loco last (front, +X)
        wagon(x, CL); starts.append(x); x += CL + GAP
    lx = x
    wagon(lx, LL, loco=True)
    B.box((lx + LL + 1.2, 0, z0 + CH * 0.42), (2.4, CW - 0.4, CH * 0.84), (0, 18, 0))  # raked armoured nose
    G.box((lx + LL + 2.2, 0, 0.7), (1.6, CW, 0.5))                                       # cow-catcher
    W.box((lx + LL - 0.6, 0, z0 + CH * 0.8), (0.3, CW - 1.2, 0.7))                       # cab glass
    W.sphere((lx + LL + 2.3, 0, z0 + 1.4), 0.45, seg=10, rings=6)                         # headlamp
    G.cyl((lx + 3.0, 0, z0 + CH + 1.0), 0.6, 1.6, seg=10)                                 # steam stack
    for i in range(n_cars):                                         # couplers + bellows across each gap
        gx = starts[i] + CL + GAP / 2
        G.box((gx, 0, z0 + 0.5), (GAP + 0.4, 0.35, 0.35))
        G.box((gx, 0, z0 + 0.5), (0.5, 0.7, 0.6))
    total = lx + LL + 3.0
    for k in range(10):                                             # wheel sparks (flicker via WinGold noise)
        S.sphere((rnd.uniform(0, total), rnd.choice((-2.4, 2.4)), 0.25), 0.12, seg=6, rings=4)
    off = Matrix.Translation((-total / 2, 0, 0))
    body = B.finish("FreightTrain", M["gold"], coll)
    w = W.finish("FreightTrainWindows", M["win_lit"], coll); w.parent = body
    g = G.finish("FreightTrainRunningGear", M["bronze"], coll); g.parent = body
    sp = S.finish("FreightTrainSparks", flat("TrainSparks", (1.0, 0.75, 0.35), 25.0), coll); sp.parent = body
    for o in (body, w, g, sp): o.data.transform(off)
    hl = bpy.data.lights.new("TrainHeadlamp", "SPOT"); hl.energy = 2.0e4; hl.color = (1.0, 0.85, 0.6); hl.spot_size = R(40); hl.use_shadow = False
    ho = bpy.data.objects.new("TrainHeadlamp", hl); coll.objects.link(ho); ho.parent = body
    ho.location = (total / 2, 0, z0 + 1.4); ho.rotation_euler = (0, R(90), 0)
    body.location = (float(os.environ.get("TRAIN_X0", "-88")), BY - 8.5, BZ + 1.6)
    return body


def airship(coll, M, name, loc, s):
    """Rigid airship: streamlined envelope (smooth), ring frames, cruciform tail fins, long gondola on struts,
    engine pods with propellers, lit gondola windows."""
    B = Batch(); W = Batch(); G = Batch()
    B.sphere((0, 0, 0), 1.0, (16 * s, 4.2 * s, 4.2 * s), seg=32, rings=16)
    B.sphere((-9 * s, 0, 0), 1.0, (9 * s, 3.4 * s, 3.4 * s), seg=24, rings=12)          # tapering tail
    for k in range(-5, 6):                                                              # ring frames
        x = k * 2.6 * s; rr = 4.2 * s * math.sqrt(max(0.05, 1 - (x / (16 * s)) ** 2)) * 1.01
        G.cyl((x, 0, 0), rr, 0.25 * s, (0, 90, 0), seg=24)
    for a in range(4):                                                                  # tail fins
        ang = a * 90
        G.box((-16 * s, 0, 0), (5 * s, 0.25 * s, 7 * s), (ang, 0, 0))
    G.box((0, 0, -5.6 * s), (11 * s, 1.9 * s, 1.6 * s))                                # gondola
    G.box((5.5 * s, 0, -5.6 * s), (1.2 * s, 1.5 * s, 1.3 * s), (0, 25, 0))
    for x in (-4, 0, 4):
        for sy in (-1, 1): G.box((x * s, sy * 0.8 * s, -4.4 * s), (0.12 * s, 0.12 * s, 1.6 * s), (sy * 20, 0, 0))
    for sy in (-1, 1):                                                                  # engine pods + props
        G.sphere((-6 * s, sy * 5.0 * s, -2.5 * s), 1.0, (1.6 * s, 0.6 * s, 0.6 * s), seg=10, rings=6)
        G.box((-6 * s, sy * 3.8 * s, -2.0 * s), (0.3 * s, 2.0 * s, 0.2 * s))
        G.box((-7.7 * s, sy * 5.0 * s, -2.5 * s), (0.1 * s, 0.25 * s, 2.6 * s))
    for i in range(9):
        W.box((-4.5 * s + i * 1.1 * s, -0.97 * s, -5.5 * s), (0.7 * s, 0.05, 0.6 * s))
        W.box((-4.5 * s + i * 1.1 * s, 0.97 * s, -5.5 * s), (0.7 * s, 0.05, 0.6 * s))
    o = B.finish(name, M["hull"], coll, smooth=True); w = W.finish(name + "_win", M["win_lit"], coll); w.parent = o
    g = G.finish(name + "_frame", M["bronze"], coll); g.parent = o
    o.location = loc
    return o


def lifts(coll, M):
    out = []
    B = Batch()
    for i, (side, y) in enumerate(((-1, 140), (1, 230), (-1, 620), (1, 800), (-1, 1000))):
        top = Vector((side * (RIM + 4), y, TOP + 8)); bot = Vector((side * (GX - 34), y - 50, 16))
        d = (top - bot); L = d.length
        q = d.normalized().to_track_quat("Z", "Y").to_euler()
        for off in (-1.6, 1.6):
            B.cyl(((top + bot) / 2) + Vector((0, off, 0)), 0.18, L, (math.degrees(q.x), math.degrees(q.y), math.degrees(q.z)), seg=5)
        B.box((bot.x, bot.y, 8), (6, 6, 16)); B.box((top.x + side * 5, top.y, TOP + 10), (8, 8, 7))
        cab = Batch(); cw = Batch()
        cab.box((0, 0, -3), (5, 4, 4), bevel=0.3); cw.box((0, -2.05, -2.7), (3.6, 0.1, 1.3))
        co = cab.finish(f"LiftCabin{i}", M["rust"], coll); wo = cw.finish(f"LiftCabinWin{i}", M["win_warm"], coll); wo.parent = co
        out.append((co, bot, top, i))
    B.finish("LiftCables", M["iron"], coll)
    return out


def smoke_cards(coll, chim):
    """Rising chimney smoke: a few volumetric columns (animated) + their colour is cold grey."""
    objs = []
    for i, (x, y, h) in enumerate(chim[:28]):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        me = bpy.data.meshes.new(f"Smoke{i}"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(f"Smoke{i}", me); coll.objects.link(o)
        o.location = (x + 8, y + 10, h + 55); o.scale = (22, 26, 115); o.rotation_euler.z = R(rnd.uniform(-20, 20))
        m = bpy.data.materials.new(f"SmokeVol{i}"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
        n.remove(n["Principled BSDF"])
        v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (0.12, 0.11, 0.13, 1)
        tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
        nz.inputs["Detail"].default_value = 4; l.new(tc.outputs["Object"], nz.inputs["Vector"])
        sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs[0])
        g = n.new("ShaderNodeMath"); g.operation = "SUBTRACT"; g.inputs[0].default_value = 1.0; l.new(sep.outputs[2], g.inputs[1])
        col = n.new("ShaderNodeMath"); col.operation = "MULTIPLY"; l.new(nz.outputs["Fac"], col.inputs[0]); l.new(g.outputs[0], col.inputs[1])
        rr = n.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.2; rr.inputs["From Max"].default_value = 0.6
        rr.inputs["To Max"].default_value = 1.2; l.new(col.outputs[0], rr.inputs["Value"])
        l.new(rr.outputs[0], v.inputs["Density"]); l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
        o.data.materials.append(m); o.display_type = "BOUNDS"
        objs.append(o)
    return objs


def painted_smoke(coll, chim):
    """Painted smoke plumes: leaning, widening ribbon cards facing the camera, noise-broken alpha, dark sooty body
    with the factory fire glow on the underside. Cheap and they read as thick columns rising past the cliffs."""
    m = bpy.data.materials.new("SmokeCard"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    n.remove(n["Principled BSDF"])
    uv = n.new("ShaderNodeUVMap"); geo = n.new("ShaderNodeNewGeometry")
    sub = n.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0); l.new(uv.outputs[0], sub.inputs[0])
    ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; l.new(sub.outputs[0], ln.inputs[0])
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6
    l.new(geo.outputs["Position"], nz.inputs["Vector"])
    off = n.new("ShaderNodeMath"); off.operation = "MULTIPLY_ADD"; off.inputs[1].default_value = 0.34; off.inputs[2].default_value = 0.12
    l.new(nz.outputs["Fac"], off.inputs[0])
    df = n.new("ShaderNodeMath"); df.operation = "SUBTRACT"; l.new(off.outputs[0], df.inputs[0]); l.new(ln.outputs["Value"], df.inputs[1])
    a = n.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value = 0.0; a.inputs["From Max"].default_value = 0.12; l.new(df.outputs[0], a.inputs["Value"])
    sz = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Position"], sz.inputs[0])
    hf = n.new("ShaderNodeMapRange"); hf.inputs["From Min"].default_value = 150; hf.inputs["From Max"].default_value = 70;   # 020 v2: plumes die out below the bridge deck (z~158) so they never veil the train
    l.new(sz.outputs[2], hf.inputs["Value"])
    al = n.new("ShaderNodeMath"); al.operation = "MULTIPLY"; l.new(a.outputs[0], al.inputs[0]); l.new(hf.outputs[0], al.inputs[1])
    al2 = n.new("ShaderNodeMath"); al2.operation = "MULTIPLY"; al2.inputs[1].default_value = 0.85; l.new(al.outputs[0], al2.inputs[0])
    cr = n.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = 45; cr.inputs["From Max"].default_value = 110; l.new(sz.outputs[2], cr.inputs["Value"])
    ramp = n.new("ShaderNodeValToRGB"); l.new(cr.outputs[0], ramp.inputs[0]); r = ramp.color_ramp
    r.elements[0].color = (0.32, 0.09, 0.025, 1); r.elements[1].position = 0.6; r.elements[1].color = (0.018, 0.016, 0.022, 1)
    e = r.elements.new(0.25); e.color = (0.08, 0.035, 0.025, 1)
    sh = n.new("ShaderNodeMapRange"); sh.inputs["From Min"].default_value = 0.35; sh.inputs["From Max"].default_value = 0.75; l.new(nz.outputs["Fac"], sh.inputs["Value"])
    mx_ = n.new("ShaderNodeMix"); mx_.data_type = "RGBA"; mx_.blend_type = "ADD"
    l.new(sh.outputs[0], mx_.inputs["Factor"]); l.new(ramp.outputs[0], mx_.inputs["A"]); mx_.inputs["B"].default_value = (0.03, 0.026, 0.04, 1)
    em = n.new("ShaderNodeEmission"); l.new(mx_.outputs["Result"], em.inputs["Color"])
    tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader")
    l.new(al2.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], n["Material Output"].inputs["Surface"])
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    objs = []
    cam = Vector(CAM)
    for i, (x, y, h) in enumerate(sorted(chim, key=lambda c: c[1])[:18]):
        if abs(y - BY) < 60: continue
        lean = rnd.uniform(0.35, 0.7); ang = rnd.uniform(-0.4, 0.4)
        vs = []; fs = []; uvs = []
        for k in range(16):                                   # puffs growing + drifting downwind
            t = k / 15; r = 4 + t * rnd.uniform(18, 26) + rnd.uniform(-2, 2)
            z = t * rnd.uniform(170, 210); ox = lean * z * t + rnd.uniform(-4, 4)
            c = Vector((ox * math.cos(ang), ox * math.sin(ang), z))
            d = (cam - Vector((x, y, h)) - c); d.z = 0; d.normalize(); rt = Vector((-d.y, d.x, 0)); up = Vector((0, 0, 1))
            rot = rnd.uniform(0, 6.28); ra = rt * math.cos(rot) + up * math.sin(rot); ua = -rt * math.sin(rot) + up * math.cos(rot)
            o0 = len(vs)
            for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                vs.append(tuple(c + (ra * su + ua * sv) * r - d * k * 0.3)); uvs.append(((su + 1) / 2, (sv + 1) / 2))
            fs.append((o0, o0 + 1, o0 + 2, o0 + 3))
        me = bpy.data.meshes.new(f"SmokeCard{i}"); me.from_pydata(vs, [], fs)
        ul = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices: ul.data[li].uv = uvs[me.loops[li].vertex_index]
        me.materials.append(m)
        o = bpy.data.objects.new(f"SmokeCard{i}", me); coll.objects.link(o)
        o.location = (x, y, h - 2); o.visible_shadow = False
        objs.append(o)
    return objs


def fog_volume(coll, name, loc, size, dens, color, aniso=0.3, soft=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc; o.scale = size
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    n.remove(n["Principled BSDF"])
    v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*color, 1); v.inputs["Anisotropy"].default_value = aniso
    tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
    l.new(tc.outputs["Generated"], nz.inputs["Vector"])
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs[0])
    g = n.new("ShaderNodeMath"); g.operation = "SUBTRACT"; g.inputs[0].default_value = 1.15; l.new(sep.outputs[2], g.inputs[1])
    mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; l.new(nz.outputs["Fac"], mm.inputs[0]); l.new(g.outputs[0], mm.inputs[1])
    m2 = n.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = dens * 2
    l.new(mm.outputs[0], m2.inputs[0])
    if soft:   # ellipsoidal falloff + wispy noise so cloud boxes never show edges
        nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8
        sub = n.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
        l.new(tc.outputs["Generated"], sub.inputs[0])
        ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; l.new(sub.outputs[0], ln.inputs[0])
        fo = n.new("ShaderNodeMapRange"); fo.inputs["From Min"].default_value = 0.5; fo.inputs["From Max"].default_value = 0.15
        l.new(ln.outputs["Value"], fo.inputs["Value"])
        nm2 = n.new("ShaderNodeMapRange"); nm2.inputs["From Min"].default_value = 0.45; nm2.inputs["From Max"].default_value = 0.7
        l.new(nz.outputs["Fac"], nm2.inputs["Value"])
        m3 = n.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; l.new(fo.outputs[0], m3.inputs[0]); l.new(nm2.outputs[0], m3.inputs[1])
        m4 = n.new("ShaderNodeMath"); m4.operation = "MULTIPLY"; m4.inputs[1].default_value = dens
        l.new(m3.outputs[0], m4.inputs[0]); l.new(m4.outputs[0], v.inputs["Density"])
    else:
        l.new(m2.outputs[0], v.inputs["Density"])
    l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
    o.data.materials.append(m); o.display_type = "BOUNDS"
    return o


def sky_and_mountains(coll, M):
    w = bpy.data.worlds.new("DuskWorld"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; n = nt.nodes; l = nt.links
    bg = n["Background"]; bg.inputs["Strength"].default_value = 1.0
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.35, 0.1, 0.06, 1)
    cr.elements[1].position = 0.4; cr.elements[1].color = (0.008, 0.01, 0.03, 1)
    e = cr.elements.new(0.1); e.color = (0.09, 0.05, 0.12, 1)
    e = cr.elements.new(0.2); e.color = (0.025, 0.03, 0.07, 1)
    l.new(sep.outputs[2], ramp.inputs[0]); l.new(ramp.outputs[0], bg.inputs["Color"])
    # painted-matte mountain ridges (two layers), cold, catching the last red
    for k, (y, h, col) in enumerate([(2600, 700, (0.09, 0.09, 0.16)), (1900, 420, (0.05, 0.05, 0.1))]):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=20, size=1)
        o = bpy.context.object; o.name = f"Mountains{k}"
        for c in o.users_collection: c.objects.unlink(o)
        coll.objects.link(o)
        for v in o.data.vertices:
            v.co = Vector((v.co.x * 6000, y + v.co.y * 400, -100))
        tx = bpy.data.textures.new(f"ridge{k}", "CLOUDS"); tx.noise_scale = 320 if k == 0 else 220; tx.noise_depth = 6
        d = o.modifiers.new("disp", "DISPLACE"); d.texture = tx; d.strength = h * 2.2; d.mid_level = 0.35
        d.direction = "Z"; d.texture_coords = "GLOBAL"
        o.data.materials.append(toon(f"Mount{k}", col, tuple(c * 0.4 for c in col), rim=(1.0, 0.45, 0.3), rim_amt=0.7))


# ============================================================ animation
def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=f)


def linear_all():
    for o in bpy.data.objects:
        if o.animation_data:
            for fc in fcurves_of(o):
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def animate(sc, cam, trn, ships, cabins, smokes, mists, M):
    sc.frame_start, sc.frame_end = 1, NF; sc.render.fps = FPS
    key(cam, 1, location=cam.location.copy()); key(cam, NF, location=cam.location + Vector((1.5, 14, 1.5)))
    key(trn, 1, location=trn.location.copy()); key(trn, NF, location=trn.location + Vector((float(os.environ.get("TRAIN_DX", "170")), 0, 0)))
    for o, dv in ships:
        key(o, 1, location=o.location.copy()); key(o, NF, location=o.location + Vector(dv))
    for co, bot, top, i in cabins:
        a, b = (0.25, 0.55) if i % 2 else (0.7, 0.4)
        p0 = top.lerp(bot, a); p1 = top.lerp(bot, b)
        key(co, 1, location=p0); key(co, NF, location=p1)
    for o in smokes:
        key(o, 1, location=o.location.copy()); key(o, NF, location=o.location + Vector((5, 3, 9)))
        key(o, 1, scale=o.scale.copy()); key(o, NF, scale=o.scale * 1.15)
    for o in mists:
        key(o, 1, location=o.location.copy()); key(o, NF, location=o.location + Vector((0, 22, 0)))
    # flicker: lantern glass + windows emission strength with noise
    for mname, amt in (() if os.environ.get("NOFLICKER") else (("ShadowLanternGlass", 0.25), ("WinGold", 0.12), ("WinWarm", 0.2))):
        m = bpy.data.materials[mname]
        em = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
        s = em.inputs["Strength"]; s.keyframe_insert("default_value", frame=1)
        for fc in fcurves_of(m.node_tree):
            mod = fc.modifiers.new("NOISE"); mod.scale = 1.5; mod.strength = s.default_value * amt
    linear_all()


# ============================================================ build
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    setup_look(sc, ink=False)
    sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ.get("RES", "960x540").split("x"))
    e = sc.eevee
    for k, v in (("taa_render_samples", int(os.environ.get("SAMPLES", "16"))), ("use_gtao", True), ("volumetric_tile_size", os.environ.get("VTILE", "8")), ("volumetric_samples", 32),
                 ("volumetric_end", 4000.0), ("use_volumetric_shadows", False), ("use_shadows", True)):
        try: setattr(e, k, v)
        except Exception: pass
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    M = materials()
    Cu = collection("UpperCity"); Cl = collection("LowerCity"); Cg = collection("Geology"); Ca = collection("Atmos"); Cm = collection("Moving")

    UB = {k: Batch() for k in ("lime", "trim", "wall", "banner", "relief", "copper", "gold", "bronze", "cypress", "iron")}
    UW = {"lit": Batch(), "dark": Batch()}
    UL = {"glass": Batch(), "shadow": Batch(), "warm": Batch(), "dark": Batch(), "clock": Batch()}
    PAL = [(-(RIM + 75), 130, TOP + 1, (0.55, -0.83), 1.0), ((RIM + 80), 190, TOP + 1, (-0.6, -0.8), 0.9),
           ((RIM + 70), 620, TOP + 1, (-1, 0), 0.85), (-(RIM + 150), 900, TOP + 19, (1, 0), 0.9), ((RIM + 170), 1150, TOP + 28, (-1, 0), 1.0)]
    PALACE_SITES.extend((p[0], p[1], 75 * p[4]) for p in PAL)
    for side in (-1, 1):
        upper_city(UB, UW, UL, side)
    for px, py, pz, pf, ps in PAL:
        n_ = math.hypot(*pf); palace(UB, UW, UL, px, py, pz, (pf[0] / n_, pf[1] / n_), ps)
    # grand palaces (colonnade + portico + great dome) on the rims, facing the gorge / camera
    # a few ornate clock / bell towers as crowns
    for side, y, zt, h in ((-1, 470, TOP + 10, 62), (1, 380, TOP + 10, 50), (1, 820, TOP + 19, 70), (-1, 1250, TOP + 37, 60)):
        tower(UB, UL, side * (RIM + 120), y, zt, 13, h)
    BY, BZ = bridge(UB, UW)
    for k in range(-6, 7):
        shadow_lantern(UB, UL, k * 18, BY - 23.6, BZ + 1.2, 5)
    for nm, b in UB.items():
        b.finish(f"Upper_{nm}", {"lime": M["lime"], "trim": M["lime_trim"], "wall": M["wall"], "banner": M["banner"], "relief": M["relief"], "copper": M["copper"], "gold": M["gold"],
                                 "bronze": M["bronze"], "cypress": M["cypress"], "iron": M["iron"]}[nm], Cu)
    UW["lit"].finish("Upper_windows_lit", M["win_lit"], Cu); UW["dark"].finish("Upper_windows_dark", M["win_dark"], Cu)
    UL["glass"].finish("ShadowLanterns_glass", M["lantern"], Cu); UL["shadow"].finish("ShadowLanterns_shadows", M["shadow"], Cu)
    UL["warm"].finish("Upper_drum_windows", M["win_lit"], Cu); UL["dark"].finish("Upper_tower_slits", M["win_dark"], Cu)
    UL["clock"].finish("ClockFaces", M["clock"], Cu)

    LB = {k: Batch() for k in ("brick", "plaster", "plaster2", "slate", "rust", "sub", "sill", "iron")}
    LW = {"warm": Batch(), "dark": Batch()}
    F = {"river": Batch(), "refl": Batch(), "lamp": Batch(), "dim": Batch()}
    chim = lower_city(LB, LW, F)
    for nm, b in LB.items():
        b.finish(f"Lower_{nm}", M[nm], Cl)
    LW["warm"].finish("Lower_windows_warm", M["win_warm"], Cl); LW["dark"].finish("Lower_windows_dark", M["win_dark"], Cl)
    F["river"].finish("River", M["river"], Cl); F["refl"].finish("RiverGlints", M["refl"], Cl); F["lamp"].finish("StreetLamps", M["lamp"], Cl); F["dim"].finish("FactoryGlass", M["win_dim"], Cl)
    laundry(Cl, M)
    g = Batch(); g.box((0, (Y0 + Y1) / 2, -1), (2 * GX + 40, Y1 - Y0, 2)); g.finish("GorgeFloor", M["ground"], Cl)
    cliffs(Cg, M)
    sky_and_mountains(Cg, M)

    trn = train(Cm, M, BY, BZ)
    # director 020 v2: no airship may cross the bridge / train. Only two small, distant ships high in the sky, far to the
    # sides, drifting outward (away from the bridge line).
    ships = [] if os.environ.get("NOSHIPS") else [
        (airship(Cm, M, "Airship0", (-330, 1500, TOP + 420), 0.8), (-10, 0, 0)),
        (airship(Cm, M, "Airship1", (360, 1800, TOP + 470), 0.7), (10, 0, 0))]
    for o, _ in ships: o.rotation_euler.z = R(rnd.uniform(-25, 25))
    cabins = lifts(Cm, M)
    smokes = painted_smoke(Ca, chim)
    mists = [fog_volume(Ca, "GorgeMist", (0, 700, 14), (2 * GX + 60, Y1 - Y0, 28), 0.0016, (0.45, 0.5, 0.65))]
    for k, (cx, cy, cz, sx, sy) in enumerate(((-500, 2600, 650, 1600, 500), (600, 3000, 800, 1800, 600), (0, 2200, 520, 1200, 300), (-900, 1800, 900, 1400, 500))):
        fog_volume(Ca, f"Cloud{k}", (cx, cy, cz), (sx, sy, 160), 0.006, (0.8, 0.55, 0.55), 0.5, soft=True)
    fog_volume(Ca, "LayerHaze", (0, 1500, 60), (900, 900, 160), 0.0008, (0.45, 0.45, 0.65), 0.3)
    fog_volume(Ca, "DepthHaze", (0, 900, 120), (700, 1400, 260), 0.0005, (0.4, 0.42, 0.6), 0.4)
    fog_volume(Ca, "AerialHaze", (0, 2000, 200), (4000, 1400, 700), 0.00012, (0.25, 0.25, 0.4), 0.6)

    # light: cold moon key from up-gorge, last red sunset rim, gold glow over the plateaus
    def sun(name, en, col, rot):
        d = bpy.data.lights.new(name, "SUN"); d.energy = en; d.color = col; d.angle = R(2)
        o = bpy.data.objects.new(name, d); Cg.objects.link(o); o.rotation_euler = rot
        d.use_shadow = name == "MoonKey"
    sun("MoonKey", 0.9, (0.5, 0.62, 1.0), (R(55), 0, R(200)))
    sun("SunsetRim", 1.2, (1.0, 0.4, 0.22), (R(86), 0, R(175)))
    sun("CoolRim", 1.4, (0.45, 0.6, 1.0), (R(70), 0, R(160)))
    for side in (-1, 1):
        for y in (150, 500, 900):
            d = bpy.data.lights.new(f"UpperGlow{side}{y}", "AREA"); d.energy = 4.0e5; d.color = (1.0, 0.55, 0.2); d.size = 300; d.use_shadow = False
            o = bpy.data.objects.new(d.name, d); Cu.objects.link(o); o.location = (side * (RIM + 160), y, TOP + 120)

    # foreground: stone terrace balustrade with a shadow lantern (left), the camera stands on a Lower City roof terrace
    fg = {k: Batch() for k in ("trim", "bronze", "sub")}; fl = {"glass": Batch(), "shadow": Batch()}
    cx0, cy0, cz0 = CAM
    p0 = Vector((cx0 - 22, cy0 + 6, cz0 - 5.5)); p1 = Vector((cx0 - 4, cy0 + 26, cz0 - 5.5))
    dv = p1 - p0; L_ = dv.length; ang = math.degrees(math.atan2(dv.y, dv.x))
    fg["sub"].box((p0 + p1) / 2 - Vector((0, 0, 30)), (L_ + 4, 5, 60), (0, 0, ang))
    fg["trim"].box((p0 + p1) / 2 + Vector((0, 0, 0.3)), (L_ + 4, 3.2, 0.6), (0, 0, ang))
    fg["trim"].box((p0 + p1) / 2 + Vector((0, 0, 3.3)), (L_ + 2, 1.6, 0.5), (0, 0, ang))
    nbal = int(L_ / 0.9)
    for k in range(nbal):
        q = p0 + dv * (k + 0.5) / nbal
        fg["trim"].cyl(q + Vector((0, 0, 1.0)), 0.32, 1.0, seg=8, r2=0.18); fg["trim"].cyl(q + Vector((0, 0, 2.2)), 0.18, 1.4, seg=8, r2=0.32)
    lp = p0 + dv * 0.82
    fg["trim"].box(lp + Vector((0, 0, 1.8)), (1.8, 1.8, 3.6))
    fg["bronze"].cyl(lp + Vector((0, 0, 7.6)), 0.22, 8.0, seg=10, r2=0.14)
    fg["bronze"].box(lp + Vector((0.9, 0.6, 11.0)), (2.4, 0.2, 0.2), (0, 0, ang))
    for zz in (11.3, 14.0): fg["bronze"].cyl(lp + Vector((1.6, 1.2, zz)), 0.9 if zz > 12 else 0.75, 0.3, seg=8)
    fg["bronze"].cyl(lp + Vector((1.6, 1.2, 14.6)), 0.7, 0.9, seg=8, r2=0.05)
    fl["glass"].cyl(lp + Vector((1.6, 1.2, 12.65)), 0.7, 2.4, seg=8)
    fl["shadow"].sphere(lp + Vector((1.6, 1.2, 12.6)), 0.32, (0.8, 0.8, 2.2), seg=8, rings=6)
    for nm, bb in fg.items(): bb.finish(f"FG_{nm}", {"trim": M["lime_trim"], "bronze": M["bronze"], "sub": M["sub"]}[nm], Cl)
    fl["glass"].finish("FG_lantern_glass", flat("FGLanternGlass", (1.0, 0.45, 0.12), 4.0), Cl); fl["shadow"].finish("FG_lantern_shadow", M["shadow"], Cl)
    pl = bpy.data.lights.new("FGLanternLight", "POINT"); pl.energy = 3000; pl.color = (1.0, 0.5, 0.15); pl.use_shadow = False
    po = bpy.data.objects.new("FGLanternLight", pl); Cl.objects.link(po); po.location = lp + Vector((1.6, -0.5, 12.6))
    for i, (x, y, h) in enumerate(sorted(chim, key=lambda c: c[1])[:10]):                                  # factory fire glow
        fl_ = bpy.data.lights.new(f"Forge{i}", "POINT"); fl_.energy = 6.0e4; fl_.color = (1.0, 0.38, 0.1); fl_.use_shadow = False
        fo = bpy.data.objects.new(fl_.name, fl_); Cl.objects.link(fo); fo.location = (x, y, 24)

    cd = bpy.data.cameras.new("CAM_020"); cd.lens = float(os.environ.get("LENS", "24")); cd.clip_end = 8000
    cam = bpy.data.objects.new("CAM_020", cd); sc.collection.objects.link(cam)
    tz = float(os.environ.get("TGTZ", "185"))
    cam.location = CAM
    cam.rotation_euler = (Vector((10, 650, tz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    animate(sc, cam, trn, ships, cabins, smokes, mists, M)
    return sc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = a[0] if a and not a[0].startswith("--") else "still"
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    ver = a[a.index("--ver") + 1] if "--ver" in a else "v2"
    sc = build()
    tree = getattr(sc, "compositing_node_group", None) or getattr(sc, "node_tree", None)
    for nd in (tree.nodes if tree else []):
        if nd.bl_idname == "CompositorNodeKuwahara":
            sz = max(2, min(5, int(round(3 * pct / 100))))
            if "Size" in nd.inputs: nd.inputs["Size"].default_value = sz
            if hasattr(nd, "size"): nd.size = sz
            nd.mute = not os.environ.get("PAINT")     # director: true 3D look, paint filter off by default
    sc.render.resolution_percentage = pct
    if not os.environ.get("NOSAVE"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "city_gorge.blend"), compress=True)
    os.makedirs(OUT, exist_ok=True)
    import time; t = time.time()
    if mode == "still":
        sc.frame_set(36)
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.join(OUT, f"city_ews_{ver}.png")
        bpy.ops.render.render(write_still=True)
    else:
        fr = os.path.join(os.environ.get("FRAMEDIR") or os.path.join(FILM, "review", "sets_final", "_city_frames"), "f_")
        os.makedirs(os.path.dirname(fr), exist_ok=True)
        sc.render.filepath = fr; sc.render.image_settings.file_format = "PNG"
        sc.render.use_overwrite = False; sc.render.use_placeholder = True   # resumable: rerun skips finished frames
        if os.environ.get("FRAMES"): sc.frame_start, sc.frame_end = map(int, os.environ["FRAMES"].split("-"))
        sc.frame_step = int(os.environ.get("STEP", "1"))
        bpy.ops.render.render(animation=True)
    print("DONE", mode, round(time.time() - t, 1))
