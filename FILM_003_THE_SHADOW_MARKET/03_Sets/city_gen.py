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
FPS, NF = 12, 72


def river_x(y):
    return 16 * math.sin(y / 140.0) + 5 * math.sin(y / 47.0)


# ============================================================ materials (painted toon + overlays)
def materials():
    M = {}
    M["lime"] = toon("Limestone", srgb("#c89c5c"), srgb("#3a2a2c"), rim=(1.0, 0.7, 0.4), rim_amt=0.45)
    masonry(M["lime"], brick_w=1.4, row_h=0.6, mortar_col=(0.55, 0.5, 0.45), var=0.12, damp_h=0.0, streaks=False)
    M["lime_trim"] = toon("LimeTrim", srgb("#c9a874"), srgb("#3a2e40"), rim_amt=0.5)
    M["bronze"] = toon("Bronze", srgb("#8a5a22"), srgb("#2a1a14"), rim=(1.0, 0.7, 0.35), rim_amt=0.6)
    M["copper"] = toon("CopperRoof", srgb("#3f7a64"), srgb("#14262a"), rim_amt=0.3)
    M["gold"] = toon("Gold", srgb("#d9a040"), srgb("#4a2a10"), rim=(1, 0.85, 0.5), rim_amt=0.8)
    M["win_lit"] = flat("WinGold", (1.0, 0.6, 0.24), 6.0)
    M["win_dark"] = toon("WinDark", srgb("#1c1e2a"), srgb("#0a0b12"), rim_amt=0.0)
    M["lantern"] = flat("ShadowLanternGlass", (1.0, 0.62, 0.22), 14.0)
    M["shadow"] = flat("TrappedShadow", (0.0, 0.0, 0.0), 1.0)
    M["brick"] = toon("TenementBrick", srgb("#40465a"), srgb("#10131e"), rim=(0.6, 0.7, 1.0), rim_amt=0.25)
    masonry(M["brick"], brick_w=0.5, row_h=0.25, mortar_col=(0.2, 0.2, 0.25), var=0.3, damp_h=6.0)
    M["plaster"] = toon("TenementPlaster", srgb("#4c5468"), srgb("#141a28"), rim=(0.6, 0.7, 1.0), rim_amt=0.25)
    M["slate"] = toon("SlateRoof", srgb("#2e3240"), srgb("#0c0e16"), rim=(0.5, 0.6, 0.9), rim_amt=0.3)
    M["rust"] = toon("RustIron", srgb("#4a3026"), srgb("#120c0c"), rim_amt=0.2)
    M["iron"] = toon("Iron", srgb("#2a2e36"), srgb("#08090e"), rim=(1.0, 0.7, 0.4), rim_amt=0.4)
    M["win_warm"] = flat("WinWarm", (1.0, 0.5, 0.18), 5.0)
    M["rock"] = toon("CliffRock", srgb("#2c2e3c"), srgb("#08090f"), rim=(0.5, 0.6, 0.9), rim_amt=0.1, paint=0.15)
    M["rock_lit"] = M["rock"]
    M["river"] = toon("River", srgb("#1a2436"), srgb("#06080e"), rim=(1.0, 0.6, 0.3), rim_amt=0.6)
    M["ground"] = toon("LowerGround", srgb("#22242e"), srgb("#08090e"))
    M["cypress"] = toon("Cypress", srgb("#1f3524"), srgb("#060c08"), rim=(1.0, 0.7, 0.4), rim_amt=0.4)
    M["hull"] = toon("AirshipHull", srgb("#8a6a48"), srgb("#2a1a14"), rim=(1.0, 0.7, 0.4), rim_amt=0.6)
    return M


# ============================================================ building grammar — Upper City
def neoclassical(B, W, x, y, z0, w, d, floors, face, detail=True):
    """Neoclassical block facing direction `face` (unit vec in XY toward the street/gorge).
    plinth / rusticated ground floor / window bays per floor with cornice bands / pilasters / main cornice / attic /
    copper mansard roof. Windows go to W['lit'] or W['dark'] batches."""
    fh = 4.2
    h = 1.2 + floors * fh
    rz = math.degrees(math.atan2(face[1], face[0])) - 90   # local -y faces `face`
    m = Batch.mat((x, y, z0), (0, 0, rz))
    def P(px, py, pz): return m @ Vector((px, py, pz))
    B["lime"].box(P(0, 0, h / 2), (w, d, h), (0, 0, rz))
    B["trim"].box(P(0, 0, 0.6), (w + 0.6, d + 0.6, 1.2), (0, 0, rz))                       # plinth
    for f in range(1, floors):                                                             # string courses
        B["trim"].box(P(0, -d / 2 - 0.12, 1.2 + f * fh), (w + 0.2, 0.35, 0.3), (0, 0, rz))
    B["trim"].box(P(0, 0, h + 0.35), (w + 1.2, d + 1.2, 0.7), (0, 0, rz))                   # main cornice
    B["trim"].box(P(0, 0, h + 1.2), (w - 0.6, d - 0.6, 1.0), (0, 0, rz))                    # attic
    # mansard roof (4-sided frustum)
    B["copper"].cyl(P(0, 0, h + 1.7 + 1.4), min(w, d) * 0.62, 2.8, (0, 0, rz + 45), seg=4, r2=min(w, d) * 0.3)
    # window bands on all four sides (reads from any camera angle)
    for f in range(floors):
        wz = 1.2 + f * fh + 2.0
        for (px, py, sw, sd) in ((0, -d / 2 - 0.05, w * 0.84, 0.1), (0, d / 2 + 0.05, w * 0.84, 0.1),
                                 (-w / 2 - 0.05, 0, 0.1, d * 0.84), (w / 2 + 0.05, 0, 0.1, d * 0.84)):
            if detail and py < 0: continue
            nwin = max(2, int(max(sw, sd) / 3.0))
            for i in range(nwin):
                t = (i + 0.5) / nwin - 0.5
                cx, cy = (px + t * sw, py) if sw > sd else (px, py + t * sd)
                W["lit" if rnd.random() < 0.6 else "dark"].box(P(cx, cy, wz), (1.2 if sw > sd else 0.12, 0.12 if sw > sd else 1.2, 2.2), (0, 0, rz))
    if not detail:
        return h
    nb = max(2, int(w / 3.2))
    for i in range(nb):
        bx = -w / 2 + (i + 0.5) * w / nb
        if i % 2 == 0 and floors > 2:
            B["trim"].box(P(bx - w / nb / 2, -d / 2 - 0.15, h / 2 + 0.6), (0.45, 0.3, h - 1.2), (0, 0, rz))  # pilaster
        for f in range(floors):
            wz = 1.2 + f * fh + 2.0
            lit = rnd.random() < (0.5 if f > 0 else 0.75)
            W["lit" if lit else "dark"].box(P(bx, -d / 2 - 0.05, wz), (1.3, 0.12, 2.3 if f else 2.8), (0, 0, rz))
            B["trim"].box(P(bx, -d / 2 - 0.2, wz + 1.45), (1.7, 0.3, 0.22), (0, 0, rz))       # lintel / sill
    return h


def colonnade_front(B, x, y, z0, w, h, face, ncol):
    rz = math.degrees(math.atan2(face[1], face[0])) - 90
    m = Batch.mat((x, y, z0), (0, 0, rz))
    for i in range(ncol):
        px = -w / 2 + (i + 0.5) * w / ncol
        B["trim"].cyl(m @ Vector((px, -2.5, h / 2)), 0.7, h, (0, 0, rz), seg=12)
    B["trim"].box(m @ Vector((0, -2.5, h + 0.6)), (w + 1, 2.4, 1.2), (0, 0, rz))
    # pediment: triangular prism
    tri = [(-w / 2 - 0.5, 0), (w / 2 + 0.5, 0), (0, w * 0.14)]
    vs = [tuple(m @ Vector((tx, -3.7, h + 1.2 + tz))) for tx, tz in tri] + [tuple(m @ Vector((tx, -1.3, h + 1.2 + tz))) for tx, tz in tri]
    B["trim"].add(vs, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    for s in range(5):   # stairs
        B["trim"].box(m @ Vector((0, -4.5 - s * 0.9, -s * 0.45 + 0.2)), (w * 0.8, 0.9, 0.45), (0, 0, rz))


def dome(B, L, x, y, z, r):
    B["trim"].cyl((x, y, z + r * 0.35), r * 1.05, r * 0.7, seg=24)                 # drum
    B["copper"].sphere((x, y, z + r * 0.7), r, (1, 1, 0.85), seg=24, rings=12)
    B["gold"].cyl((x, y, z + r * 1.6), r * 0.18, r * 0.5, seg=10)                  # lantern cupola
    L["glass"].cyl((x, y, z + r * 1.6), r * 0.14, r * 0.45, seg=10)


def tower(B, L, x, y, z, w, h):
    B["lime"].box((x, y, z + h / 2), (w, w, h))
    for k in range(int(h / 12)):
        B["trim"].box((x, y, z + 8 + k * 12), (w + 0.6, w + 0.6, 0.6))
    B["trim"].box((x, y, z + h + 1), (w + 1.5, w + 1.5, 2))
    # lantern crown: glass belfry holding a giant trapped shadow
    L["glass"].cyl((x, y, z + h + 6), w * 0.38, 8, seg=16)
    L["shadow"].sphere((x, y, z + h + 5.6), w * 0.2, (1, 1, 2.0), seg=10, rings=8)
    B["copper"].cyl((x, y, z + h + 12), w * 0.55, 5, seg=4, r2=0.3)


def palace(B, W, L, x, y, z, face, scale=1.0):
    w, d = 90 * scale, 40 * scale
    h = neoclassical(B, W, x, y, z, w, d, 4, face)
    off = Vector((face[0], face[1], 0)) * (d / 2)
    colonnade_front(B, x + off.x, y + off.y, z, w * 0.55, h * 0.8, face, int(14 * scale))
    tower(B, L, x - off.x * 0.6, y - off.y * 0.6, z + h, 14 * scale, 55 * scale)
    for sx in (-1, 1):
        side = Vector((-face[1], face[0], 0)) * sx * w * 0.42
        dome(B, L, x + side.x, y + side.y, z + h + 1.5, 8 * scale)


def shadow_lantern(B, L, x, y, z, h=6.0):
    B["bronze"].cyl((x, y, z + h / 2), 0.12, h, seg=6)
    B["bronze"].cyl((x, y, z + h + 1.1), 0.55, 0.2, seg=8)
    L["glass"].cyl((x, y, z + h + 0.5), 0.45, 1.1, seg=8)
    L["shadow"].sphere((x, y, z + h + 0.45), 0.2, (0.8, 0.8, 2.0), seg=6, rings=5)


def cypress(B, x, y, z, h):
    B["cypress"].cyl((x, y, z + h / 2), h * 0.12, h, seg=8, r2=0.2)


def upper_city(B, W, L, side):
    """Street grid on one plateau. Near rim: detailed blocks facing the gorge; inland: LOD blocks; terraces rise inland."""
    face = (-side, 0)
    for gy in range(int(Y0) + 10, int(Y1), 30):
        for gi, gx in enumerate(range(8, 1000, 30)):
            if rnd.random() < 0.08:  # plazas
                continue
            x = side * (RIM + gx + 12); y = gy + rnd.uniform(-1.5, 1.5)
            terr = min(60.0, max(0.0, (gx - 60) * 0.08))
            z = TOP + round(terr / 6) * 6                  # stepped terraces
            near = gx < 200 and gy < 900
            floors = rnd.choice((4, 5, 5, 6, 7)) + (1 if gx > 300 else 0)
            w = rnd.uniform(18, 24); d = rnd.uniform(16, 22)
            h = neoclassical(B, W, x, y, z, w, d, floors, face, detail=near)
            r = rnd.random()
            if r < 0.04:
                dome(B, L, x, y, z + h + 1.5, rnd.uniform(5, 9))
            elif r < 0.06:
                tower(B, L, x, y, z + h, 8, rnd.uniform(25, 45))
            if gi == 0 or rnd.random() < 0.15:
                shadow_lantern(B, L, x + side * -14, y + 13, z)
            if rnd.random() < 0.25:
                for k in range(3): cypress(B, x - side * 13, y + rnd.uniform(-10, 10), z, rnd.uniform(8, 13))
            # terrace retaining wall where the level steps
            if gx > 60 and int(terr / 6) != int(min(60.0, max(0.0, (gx - 90) * 0.08)) / 6):
                B["lime"].box((x - side * 15, y, z - 3), (2, 30, 6))
    # rim: balustraded arcade wall + lanterns + cypress
    for k in range(int((Y1 - Y0) / 9)):
        y = Y0 + k * 9
        B["trim"].box((side * (RIM + 2), y, TOP + 1.2), (1.2, 9, 2.4))
        if k % 3 == 0:
            shadow_lantern(B, L, side * (RIM + 3), y, TOP + 2.4, 5)
        if k % 2 == 0:
            W["lit"].box((side * (RIM + 1.3), y, TOP - 3), (0.2, 3.2, 3.4))   # arcade arches lit
    B["lime"].box((side * (RIM + 520), (Y0 + Y1) / 2, TOP - 6), (1040, Y1 - Y0, 12))


# ============================================================ Lower City grammar
def tenement(B, W, x, y, z0, w, d, h, rz):
    m = Batch.mat((x, y, z0), (0, 0, rz))
    mat_ = "brick" if rnd.random() < 0.6 else "plaster"
    B[mat_].box(m @ Vector((0, 0, h / 2)), (w, d, h), (0, 0, rz))
    # pitched slate roof (prism)
    rh = rnd.uniform(1.5, 3.0)
    pts = [(-w / 2 - 0.4, -d / 2 - 0.4, h), (w / 2 + 0.4, -d / 2 - 0.4, h), (w / 2 + 0.4, d / 2 + 0.4, h), (-w / 2 - 0.4, d / 2 + 0.4, h),
           (-w / 2 - 0.4, 0, h + rh), (w / 2 + 0.4, 0, h + rh)]
    B["slate"].add([tuple(m @ Vector(p)) for p in pts], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    floors = max(2, int(h / 3.0))
    for f in range(floors):
        for i in range(max(1, int(w / 2.6))):
            px = -w / 2 + (i + 0.5) * w / max(1, int(w / 2.6))
            if rnd.random() < 0.65:
                lit = rnd.random() < 0.2
                W["warm" if lit else "dark"].box(m @ Vector((px, -d / 2 - 0.05, 1.6 + f * 3.0)), (0.9, 0.1, 1.3), (0, 0, rz))
        if rnd.random() < 0.18:   # balcony
            B["rust"].box(m @ Vector((0, -d / 2 - 0.6, 0.9 + f * 3.0)), (w * 0.6, 1.2, 0.15), (0, 0, rz))
            B["rust"].box(m @ Vector((0, -d / 2 - 1.15, 1.4 + f * 3.0)), (w * 0.6, 0.06, 0.9), (0, 0, rz))
    if rnd.random() < 0.5:
        B["brick"].box(m @ Vector((w * 0.3, 0, h + rh + 0.6)), (0.8, 0.8, 2.4), (0, 0, rz))    # chimney stack


def lower_city(B, W, F):
    # urban hill: terraces of tenements climbing the cliff bases on both sides, stacked, with walkways and stairs
    for i in range(3600):
        side = rnd.choice((-1, 1)); y = rnd.uniform(Y0, Y1 - 300)
        u = rnd.random() ** 1.3
        zb = u * 75
        x = side * (GX - 34 + u * 40 + rnd.uniform(-3, 3))
        w, d, h = rnd.uniform(6, 11), rnd.uniform(6, 10), rnd.uniform(7, 16)
        rz = math.degrees(math.atan2(0, -side)) + rnd.uniform(-12, 12) + (90 if side > 0 else -90)
        B["plaster"].box((x + side * 4, y, zb / 2 - 2), (w + 6, d, zb + 4))       # substructure on the slope
        tenement(B, W, x, y, zb, w, d, h, rz)
        if rnd.random() < 0.35:
            tenement(B, W, x - side * 2, y + rnd.uniform(-2, 2), zb + h + 1.5, w * 0.75, d * 0.8, rnd.uniform(5, 9), rz + 8)
        if rnd.random() < 0.22:
            B["rust"].box((x - side * 7, y, zb + h * 0.55), (10, 1.3, 0.3), (0, 0, 0))   # walkway
        if rnd.random() < 0.12:
            B["rust"].box((x - side * 5, y + 5, zb * 0.5), (1.6, 1.6, zb + 2), (0, 0, 0))  # stair tower
    # gorge floor: dense blocks along the river, bigger near the banks
    for i in range(2600):
        y = rnd.uniform(Y0, Y1 - 200); x = rnd.uniform(-GX + 18, GX - 18)
        if abs(x - river_x(y)) < 15: continue
        w, d, h = rnd.uniform(6, 11), rnd.uniform(6, 10), rnd.uniform(7, 22)
        tenement(B, W, x, y, 0, w, d, h, rnd.uniform(-15, 15) + rnd.choice((0, 90)))
    # factories with chimneys
    chim = []
    for i in range(16):
        side = rnd.choice((-1, 1)); x = side * rnd.uniform(30, 70); y = rnd.uniform(0, 1300)
        B["brick"].box((x, y, 7), (24, 40, 14))
        for k in range(5):
            B["slate"].cyl((x, y - 16 + k * 8, 15.5), 3.4, 24, (0, 90, 0), seg=3)
        W["warm"].box((x - side * 12.1, y, 6), (0.2, 34, 3))
        for k in range(rnd.choice((1, 2, 3))):
            cx, cy, ch = x + rnd.uniform(-8, 8), y + rnd.uniform(-15, 15), rnd.uniform(38, 60)
            B["brick"].cyl((cx, cy, ch / 2), 1.6, ch, seg=10, r2=1.2)
            chim.append((cx, cy, ch))
    # river + stone bridges
    for k in range(199):
        ya = Y0 + k * (Y1 - Y0) / 199; yb = Y0 + (k + 1) * (Y1 - Y0) / 199
        F["river"].add([(river_x(ya) - 14, ya, 0.3), (river_x(ya) + 14, ya, 0.3), (river_x(yb) + 14, yb, 0.3), (river_x(yb) - 14, yb, 0.3)], [(0, 1, 2, 3)])
    for k in range(8):
        y = 60 + k * 160
        B["trim_low"].box((river_x(y), y, 5), (34, 6, 1.6))
        for s in (-1, 1): B["trim_low"].box((river_x(y) + s * 9, y, 2.5), (3, 6, 5))
    return chim


# ============================================================ cliffs, bridge, lifts, train, airships
def cliffs(coll, M):
    objs = []
    for side in (-1, 1):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=70, y_subdivisions=260, size=1)
        o = bpy.context.object; o.name = f"Cliff{side}"
        for c in o.users_collection: c.objects.unlink(o)
        coll.objects.link(o)
        for v in o.data.vertices:
            u, t = v.co.x + 0.5, v.co.y + 0.5
            z = -2 + u * (TOP + 2)
            # overhangs & ledges: profile with steps
            prof = LEAN * u + 6 * math.sin(u * 9 + t * 7) + 10 * (1 if (u * 5) % 1 > 0.7 else 0) * u
            x = side * (GX + prof + 8 * math.sin(t * 31 + side) + 5 * math.sin(t * 77))
            v.co = Vector((x, Y0 + t * (Y1 - Y0), z))
        for nm, ts, st in (("rock", 18, 9), ("crack", 5, 3)):
            tx = bpy.data.textures.new(f"{nm}{side}", "CLOUDS" if nm == "rock" else "STUCCI"); tx.noise_scale = ts
            d = o.modifiers.new(nm, "DISPLACE"); d.texture = tx; d.strength = st; d.direction = "X"; d.texture_coords = "GLOBAL"
        o.data.materials.append(M["rock"])
        for p in o.data.polygons: p.use_smooth = True
        objs.append(o)
    return objs


def bridge(B, W):
    BY, BZ = 420.0, TOP + 8
    span = 2 * RIM + 20
    B["iron"].box((0, BY, BZ), (span, 9, 1.4))
    for s in (-1, 1):
        B["iron"].box((0, BY + s * 4.5, BZ + 1.3), (span, 0.3, 1.2))
    n = 48
    pts = []
    for k in range(n + 1):
        t = k / n; x = -span / 2 + t * span; z = BZ - 3 - 40 * (1 - (2 * t - 1) ** 2)
        pts.append((x, z))
    for s in (-1, 1):
        for k in range(n):
            (x0, z0), (x1, z1) = pts[k], pts[k + 1]
            L = math.hypot(x1 - x0, z1 - z0); ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
            B["iron"].box(((x0 + x1) / 2, BY + s * 3.8, (z0 + z1) / 2), (L + 0.2, 1.0, 1.6), (0, -ang, 0))
            if k % 2 == 0:
                B["iron"].box((x0, BY + s * 3.8, (z0 + BZ) / 2), (0.4, 0.4, max(0.5, BZ - z0)))
                if k % 4 == 0 and 0 < k < n:   # X bracing
                    B["iron"].box((x0, BY, (z0 + BZ) / 2), (0.3, 7.6, 0.3), (30, 0, 0))
    # lanterns on the bridge
    return BY, BZ


def train(coll, M, BY, BZ):
    """Gold train (3 cars), one object so it can be keyed."""
    B = Batch(); W = Batch()
    for k in range(3):
        x = k * 17.5
        B.box((x, 0, 2.2), (16.5, 3.4, 3.6), bevel=0.4)
        B.box((x, 0, 4.2), (16, 3.0, 0.6), bevel=0.25)
        for i in range(7): W.box((x - 6.5 + i * 2.2, -1.72, 2.6), (1.4, 0.06, 1.1))
        for i in range(7): W.box((x - 6.5 + i * 2.2, 1.72, 2.6), (1.4, 0.06, 1.1))
    body = B.finish("GoldTrain", M["gold"], coll); win = W.finish("GoldTrainWindows", M["win_lit"], coll)
    win.parent = body
    body.location = (-RIM - 80, BY, BZ + 0.7)
    return body


def airship(coll, M, name, loc, s):
    B = Batch(); W = Batch()
    B.sphere((0, 0, 0), 1.0, (14 * s, 4 * s, 4 * s), seg=24, rings=12)
    B.box((0, 0, -5 * s), (9 * s, 2.4 * s, 2 * s), bevel=0.3 * s)
    for sx in (-1, 1): B.box((-13 * s, sx * 3 * s, 0), (4 * s, 0.3 * s, 3 * s))
    W.box((0, -1.25 * s, -5 * s), (8 * s, 0.1, 0.8 * s))
    o = B.finish(name, M["hull"], coll, smooth=True); w = W.finish(name + "_win", M["win_lit"], coll); w.parent = o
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
    for i, (x, y, h) in enumerate(chim[:12]):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        me = bpy.data.meshes.new(f"Smoke{i}"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(f"Smoke{i}", me); coll.objects.link(o)
        o.location = (x + 5, y + 6, h + 18); o.scale = (14, 18, 40); o.rotation_euler.z = R(rnd.uniform(-20, 20))
        m = bpy.data.materials.new(f"SmokeVol{i}"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
        n.remove(n["Principled BSDF"])
        v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (0.22, 0.23, 0.28, 1)
        tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
        nz.inputs["Detail"].default_value = 4; l.new(tc.outputs["Object"], nz.inputs["Vector"])
        sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs[0])
        g = n.new("ShaderNodeMath"); g.operation = "SUBTRACT"; g.inputs[0].default_value = 1.0; l.new(sep.outputs[2], g.inputs[1])
        col = n.new("ShaderNodeMath"); col.operation = "MULTIPLY"; l.new(nz.outputs["Fac"], col.inputs[0]); l.new(g.outputs[0], col.inputs[1])
        rr = n.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.25; rr.inputs["From Max"].default_value = 0.6
        rr.inputs["To Max"].default_value = 0.08; l.new(col.outputs[0], rr.inputs["Value"])
        l.new(rr.outputs[0], v.inputs["Density"]); l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
        o.data.materials.append(m); o.display_type = "BOUNDS"
        objs.append(o)
    return objs


def fog_volume(coll, name, loc, size, dens, color, aniso=0.3):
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
    l.new(mm.outputs[0], m2.inputs[0]); l.new(m2.outputs[0], v.inputs["Density"])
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
    key(cam, 1, location=cam.location.copy()); key(cam, NF, location=cam.location + Vector((2, 40, -3)))
    key(trn, 1, location=trn.location.copy()); key(trn, NF, location=trn.location + Vector((95, 0, 0)))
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
    for mname, amt in (("ShadowLanternGlass", 0.25), ("WinGold", 0.12), ("WinWarm", 0.2)):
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
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    e = sc.eevee
    for k, v in (("taa_render_samples", int(os.environ.get("SAMPLES", "16"))), ("use_gtao", True), ("volumetric_tile_size", os.environ.get("VTILE", "8")), ("volumetric_samples", 32),
                 ("volumetric_end", 2500.0), ("use_volumetric_shadows", False), ("use_shadows", True)):
        try: setattr(e, k, v)
        except Exception: pass
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    M = materials()
    Cu = collection("UpperCity"); Cl = collection("LowerCity"); Cg = collection("Geology"); Ca = collection("Atmos"); Cm = collection("Moving")

    UB = {k: Batch() for k in ("lime", "trim", "copper", "gold", "bronze", "cypress", "iron")}
    UW = {"lit": Batch(), "dark": Batch()}
    UL = {"glass": Batch(), "shadow": Batch()}
    for side in (-1, 1):
        upper_city(UB, UW, UL, side)
    palace(UB, UW, UL, -(RIM + 70), 200, TOP + 6, (1, 0))
    palace(UB, UW, UL, (RIM + 95), 520, TOP + 12, (-1, 0), 0.8)
    palace(UB, UW, UL, -(RIM + 260), 760, TOP + 30, (1, 0), 0.9)
    for side, y in ((-1, 380), (1, 300), (1, 900)):
        tower(UB, UL, side * (RIM + 140), y, TOP + 20, 16, 95)
    BY, BZ = bridge(UB, UW)
    for k in range(-6, 7):
        shadow_lantern(UB, UL, k * 18, BY - 4.6, BZ + 0.7, 4)
    for nm, b in UB.items():
        b.finish(f"Upper_{nm}", {"lime": M["lime"], "trim": M["lime_trim"], "copper": M["copper"], "gold": M["gold"],
                                 "bronze": M["bronze"], "cypress": M["cypress"], "iron": M["iron"]}[nm], Cu)
    UW["lit"].finish("Upper_windows_lit", M["win_lit"], Cu); UW["dark"].finish("Upper_windows_dark", M["win_dark"], Cu)
    UL["glass"].finish("ShadowLanterns_glass", M["lantern"], Cu); UL["shadow"].finish("ShadowLanterns_shadows", M["shadow"], Cu)

    LB = {k: Batch() for k in ("brick", "plaster", "slate", "rust", "trim_low")}
    LW = {"warm": Batch(), "dark": Batch()}
    F = {"river": Batch()}
    chim = lower_city(LB, LW, F)
    for nm, b in LB.items():
        b.finish(f"Lower_{nm}", {"brick": M["brick"], "plaster": M["plaster"], "slate": M["slate"], "rust": M["rust"],
                                 "trim_low": M["rock"]}[nm], Cl)
    LW["warm"].finish("Lower_windows_warm", M["win_warm"], Cl); LW["dark"].finish("Lower_windows_dark", M["win_dark"], Cl)
    F["river"].finish("River", M["river"], Cl)
    g = Batch(); g.box((0, (Y0 + Y1) / 2, -1), (2 * GX + 40, Y1 - Y0, 2)); g.finish("GorgeFloor", M["ground"], Cl)
    cliffs(Cg, M)
    sky_and_mountains(Cg, M)

    trn = train(Cm, M, BY, BZ)
    ships = [(airship(Cm, M, "Airship0", (-60, 760, TOP + 95), 1.6), (22, 6, 0)),
             (airship(Cm, M, "Airship1", (150, 1050, TOP + 150), 1.2), (-15, -4, 2)),
             (airship(Cm, M, "Airship2", (-220, 1300, TOP + 170), 1.0), (12, 0, 0))]
    cabins = lifts(Cm, M)
    smokes = smoke_cards(Ca, chim)
    mists = [fog_volume(Ca, "GorgeMist", (0, 700, 14), (2 * GX + 60, Y1 - Y0, 28), 0.0025, (0.3, 0.36, 0.5))]
    fog_volume(Ca, "AerialHaze", (0, 2000, 200), (4000, 1400, 700), 0.00012, (0.25, 0.25, 0.4), 0.6)

    # light: cold moon key from up-gorge, last red sunset rim, gold glow over the plateaus
    def sun(name, en, col, rot):
        d = bpy.data.lights.new(name, "SUN"); d.energy = en; d.color = col; d.angle = R(2)
        o = bpy.data.objects.new(name, d); Cg.objects.link(o); o.rotation_euler = rot
    sun("MoonKey", 0.9, (0.5, 0.62, 1.0), (R(55), 0, R(200)))
    sun("SunsetRim", 1.2, (1.0, 0.4, 0.22), (R(86), 0, R(175)))
    for side in (-1, 1):
        for y in (150, 500, 900):
            d = bpy.data.lights.new(f"UpperGlow{side}{y}", "AREA"); d.energy = 4.0e5; d.color = (1.0, 0.55, 0.2); d.size = 300
            o = bpy.data.objects.new(d.name, d); Cu.objects.link(o); o.location = (side * (RIM + 160), y, TOP + 120)

    cd = bpy.data.cameras.new("CAM_020"); cd.lens = 26; cd.clip_end = 8000
    cam = bpy.data.objects.new("CAM_020", cd); sc.collection.objects.link(cam)
    cam.location = (-20, -190, 185)
    cam.rotation_euler = (Vector((10, 650, 115)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    animate(sc, cam, trn, ships, cabins, smokes, mists, M)
    return sc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = a[0] if a and not a[0].startswith("--") else "still"
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    ver = a[a.index("--ver") + 1] if "--ver" in a else "v2"
    sc = build()
    sc.render.resolution_percentage = pct
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "city_gorge.blend"), compress=True)
    os.makedirs(OUT, exist_ok=True)
    import time; t = time.time()
    if mode == "still":
        sc.frame_set(36)
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.join(OUT, f"city_ews_{ver}.png" if pct != 200 else "city_ews_1080.png")
        bpy.ops.render.render(write_still=True)
    else:
        fr = os.path.join(FILM, "review", "sets_final", "_city_frames", "f_")
        os.makedirs(os.path.dirname(fr), exist_ok=True)
        sc.render.filepath = fr; sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(animation=True)
    print("DONE", mode, round(time.time() - t, 1))
