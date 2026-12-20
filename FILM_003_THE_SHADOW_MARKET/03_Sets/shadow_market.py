"""VEYR - THE SHADOW MARKET : Shadow Market interior (shots 130-240).  Procedural, painted look (same pipeline as
lower_market.py: FILM_001 lib look.toon + masonry, Kuwahara + bloom post).

    blender -b -P 03_Sets/shadow_market.py -- [render 130,140,200] [--pct 100] [--nosave]
Output: 03_Sets/shadow_market.blend (gitignored), review/sets_final/shadow_market_<shot>.png, cameras CAM_130..CAM_240.

Director brief: a VAST cavern under the Lower City (scale/haze/light-shaft language of ref_train_megaship): brick vault on
iron trusses, three tiers of shelving + gantries holding thousands of glowing shadow jars, cold shafts through haze from
skylight grates, violet/teal sinister light with the Merchant's gold lamps the only warm accent.

Layout (metres, +Y into the cavern, floor z=0, hall x -20..20, y -12..66, vault crown z~30):
  entrance: tunnel mouth in the LEFT wall (x=-20, y=15, z=6.6) -> landing -> stair down along the wall toward -Y to (-16, 3)
  queue: real cast, hunched, from the stair foot diagonally across the hall to the Merchant's desk (rope posts)
  Merchant's desk (5.5, 34) facing -Y, jar rack behind him (y=36.6); Mara stands at (5.5, 32.5)
  main EXTRACTION MACHINE (0, 50): dais, chair, three spinning rings (keyed 1..240), lamp hood, giant collection vessel
  extraction stations (rows): (-10,26) (-11,38) (10,18) (7.2,27.2) (11,40)
  crates "UPPER CITY - LUMIERE JEWELLERS": right front x 9..15, y 2..13 (worker at the open crate)
  skylight grates in the vault -> cold shafts (spot lights in the hall fog + soft shaft cards)."""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
from cast_lib import *
from cast_lib import _nt

R = math.radians
rnd = random.Random(11)
W = 20.0          # half width
Y0, Y1 = -12.0, 66.0
VZ = 17.0         # springing line of the vault
VR = 13.0         # vault rise
DESK = Vector((5.5, 34.0, 0.0))
MX = Vector((0.0, 50.0, 0.0))
DOOR = Vector((-W, 24.0, 6.6))
CHAIR = Vector((0.0, 49.4, 0.9))
VIOLET = (0.5, 0.25, 1.0)
TEAL = (0.15, 0.8, 0.85)
COLD = (0.62, 0.82, 1.0)
GOLD = (1.0, 0.6, 0.22)
AMBER = (1.0, 0.45, 0.1)


def materials():
    M = {}
    cold = (0.45, 0.75, 1.0)
    def T(n, b, s, rim=None, ra=None, paint=None):
        lo = n.lower()
        met = 1.0 if any(k in lo for k in ("iron", "brass", "gilt", "coin", "tin", "bronze")) else (0.6 if "rust" in lo else 0.0)
        rough = 0.32 if "floor" in lo and "sm_" in lo else 0.38 if any(k in lo for k in ("polwood", "gilt", "coin", "brass")) else \
            0.5 if met else 0.85
        return pbr(n, srgb(b), rough=rough, metal=met)
    M["brick"] = T("SM_Brick", "#4c4458", "#1a1828"); masonry(M["brick"], brick_w=0.44, row_h=0.2, mortar_col=(0.26, 0.26, 0.34), var=0.35, damp_h=5.0)
    M["brick2"] = T("SM_BrickRed", "#5a4046", "#1e1824"); masonry(M["brick2"], brick_w=0.42, row_h=0.2, mortar_col=(0.26, 0.24, 0.3), var=0.35, damp_h=4.0)
    M["vault"] = T("SM_VaultBrick", "#3e3a50", "#151422"); masonry(M["vault"], brick_w=0.5, row_h=0.24, mortar_col=(0.22, 0.22, 0.3), var=0.3, damp_h=0.0)
    M["rock"] = T("SM_Rock", "#45404e", "#16141e", ra=0.4); masonry(M["rock"], brick_w=5.0, row_h=1.6, mortar_col=(0.12, 0.12, 0.16), var=0.4, damp_h=0.0, streaks=True)
    M["stone"] = T("SM_Stone", "#5e5a66", "#1e1c28")
    M["stonedk"] = T("SM_StoneDk", "#3a3846", "#14121c"); masonry(M["stonedk"], brick_w=0.9, row_h=0.4, mortar_col=(0.12, 0.12, 0.16), var=0.3, damp_h=0.0, streaks=False)
    M["floor"] = T("SM_Floor", "#34323e", "#121018", rim=(1.0, 0.7, 0.4), ra=0.3)
    masonry(M["floor"], brick_w=1.3, row_h=0.9, mortar_col=(0.08, 0.08, 0.1), var=0.3, damp_h=0.0, streaks=False)
    p = bpy.data.materials.new("SM_Puddle"); p.use_nodes = True; b = p.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.01, 0.01, 0.018, 1); b.inputs["Roughness"].default_value = 0.05
    M["puddle"] = p
    M["halo"] = flat("SM_Halo", (0.7, 0.55, 1.0), 3.5)
    M["halo2"] = flat("SM_HaloRim", (0.85, 0.75, 1.0), 9.0)
    M["iron"] = T("SM_Iron", "#33323e", "#101018", rim=(0.6, 0.8, 1.0), ra=0.5)
    M["rust"] = T("SM_Rust", "#6a4232", "#22161a", ra=0.45)
    M["wood"] = T("SM_Wood", "#3a2c26", "#141012", rim=(1.0, 0.7, 0.45), ra=0.4); planks(M["wood"], width=0.16, var=0.25)
    M["crate"] = T("SM_Crate", "#8a6c4c", "#30242a", rim=(1.0, 0.7, 0.45), ra=0.4); planks(M["crate"], width=0.14, var=0.2)
    M["brass"] = T("SM_Brass", "#b08a40", "#3a2814", rim=(1.0, 0.8, 0.5), ra=0.9, paint=0.15)
    M["gilt"] = T("SM_Gilt", "#d4a248", "#4a2c12", rim=(1.0, 0.85, 0.5), ra=0.9, paint=0.15)
    M["polwood"] = T("SM_PolWood", "#3e1c14", "#120806", rim=(1.0, 0.8, 0.5), ra=1.0, paint=0.08)
    M["felt"] = T("SM_Felt", "#1e4a3a", "#0a1a16", ra=0.3)
    M["paper"] = T("SM_Paper", "#c8b890", "#4a4038", rim=(1.0, 0.85, 0.6), ra=0.3)
    M["leather"] = T("SM_Leather", "#4a1e18", "#180a0a", ra=0.6)
    M["velvet"] = T("SM_Velvet", "#2a0610", "#0e0206", ra=0.6)
    M["rope"] = T("SM_Rope", "#6a1a20", "#200808", ra=0.4)
    M["stencil"] = T("SM_Stencil", "#1a120c", "#0a0604", paint=0.6)
    M["cork"] = T("SM_Cork", "#6a4a30", "#2a1a14")
    M["coin"] = T("SM_Coin", "#e0a850", "#5a3410", rim=(1.0, 0.85, 0.5), ra=1.0, paint=0.1)
    M["black"] = flat("SM_Black", (0.004, 0.003, 0.008), 1.0)
    M["violet"] = flat("SM_VioletGlow", (0.62, 0.35, 1.0), 18.0)
    M["violet2"] = flat("SM_VioletDim", (0.5, 0.3, 1.0), 4.0)
    M["teal"] = flat("SM_TealGlow", (0.25, 1.0, 0.9), 8.0)
    M["gold"] = flat("SM_GoldGlow", (1.0, 0.62, 0.25), 22.0)
    M["amber"] = flat("SM_AmberGlow", (1.0, 0.45, 0.1), 6.0)
    M["red"] = flat("SM_RedInd", (1.0, 0.12, 0.05), 14.0)
    M["sky"] = flat("SM_SkyGrate", (0.65, 0.85, 1.0), 9.0)
    M["door"] = flat("SM_TunnelGlow", (0.45, 0.62, 0.9), 3.0)
    M["lens"] = flat("SM_Lens", (1.0, 0.9, 0.7), 40.0)
    finalize_all()
    return M


# ------------------------------------------------------------------ structure
def vault(B):
    """brick barrel vault on iron trusses (megaship hangar language), rock above the side walls."""
    n = 24
    for y in range(int(Y0), int(Y1) + 1, 2):
        pass
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        p0 = Vector((-W * math.cos(a0), 0, VZ + VR * math.sin(a0))); p1 = Vector((-W * math.cos(a1), 0, VZ + VR * math.sin(a1)))
        B["vault"].quad([(p0.x, Y0, p0.z + 0.6), (p0.x, Y1, p0.z + 0.6), (p1.x, Y1, p1.z + 0.6), (p1.x, Y0, p1.z + 0.6)])
    for i, y in enumerate(range(int(Y0) + 2, int(Y1), 6)):      # trusses: arched chord + straight tie + diagonals
        pts = [Vector((-W * math.cos(math.pi * k / n), y, VZ + VR * math.sin(math.pi * k / n))) for k in range(n + 1)]
        for a, b in zip(pts, pts[1:]): B["iron"].seg(a, b, 0.22)
        inner = [Vector((p.x * 0.9, y, VZ + (p.z - VZ) * 0.72 - 0.6)) for p in pts]
        for a, b in zip(inner, inner[1:]): B["iron"].seg(a, b, 0.12)
        for k in range(1, n, 2): B["iron"].seg(pts[k], inner[k + 1], 0.06); B["iron"].seg(pts[k], inner[k - 1], 0.06)
        for k in (4, 8, 12, 16, 20):                         # hanging lamp cables / chains
            if rnd.random() < 0.5:
                B["iron"].seg(inner[k], inner[k] + Vector((0, 0, -rnd.uniform(3, 9))), 0.025)
    for y in range(int(Y0) + 2, int(Y1), 6):              # longitudinal purlins
        pass
    for k in range(2, n - 1, 3):
        x = -W * math.cos(math.pi * k / n); z = VZ + VR * math.sin(math.pi * k / n)
        B["iron"].box((x, (Y0 + Y1) / 2, z - 0.2), (0.2, Y1 - Y0, 0.3))


def side_walls(B):
    for sd in (-1, 1):
        B["brick"].box((sd * (W + 1.0), (Y0 + Y1) / 2, VZ / 2), (2.0, Y1 - Y0, VZ))
        B["rock"].box((sd * (W + 1.4), (Y0 + Y1) / 2, VZ + 2), (2.0, Y1 - Y0, 5))
        for k in range(14):                                 # rough rock bulges above the shelving
            B["rock"].sphere((sd * (W + 0.2), rnd.uniform(Y0, Y1), rnd.uniform(16, 21)), rnd.uniform(1.8, 3.6), (0.5, 1.4, 0.8), seg=8, rings=5)
        # brick pilasters + arcade where the vault springs
        for y in range(int(Y0) + 2, int(Y1), 6):
            B["brick2"].box((sd * (W - 0.5), y, VZ / 2), (1.2, 1.4, VZ))
            B["stonedk"].box((sd * (W - 0.6), y, VZ + 0.2), (1.5, 1.7, 0.5))
    B["brick"].box((0, Y1 + 0.5, (VZ + VR) / 2), (2 * W + 2, 1.0, VZ + VR + 1))
    B["brick"].box((0, Y0 - 0.5, (VZ + VR) / 2), (2 * W + 2, 1.0, VZ + VR + 1))
    B["floor"].box((0, (Y0 + Y1) / 2, -0.1), (2 * W, Y1 - Y0, 0.2))
    # tunnel mouth (entrance) in the left wall + landing + stair down toward -Y
    B["black"].box((-W - 0.3, DOOR.y, DOOR.z + 1.6), (0.6, 3.0, 3.4))
    B["door"].box((-W - 0.55, DOOR.y, DOOR.z + 1.6), (0.1, 2.6, 3.2))
    for k in range(11):
        a = math.pi * k / 10
        B["stone"].box((-W + 0.1, DOOR.y - 1.9 * math.cos(a), DOOR.z + 3.2 + 1.5 * math.sin(a)), (0.6, 0.6, 0.5), (math.degrees(a) - 90, 0, 0))
    B["stonedk"].box((-W + 2.2, DOOR.y, DOOR.z - 0.2), (4.4, 4.0, 0.4))
    steps = 18; ys, ye = DOOR.y - 2.0, 8.0
    for s in range(steps):
        t = s / (steps - 1); y = ys + (ye - ys) * t; z = DOOR.z * (1 - t)
        B["stonedk"].box((-W + 2.2, y, z / 2 - 0.1), (2.6, abs(ye - ys) / steps + 0.02, z + 0.2))
    for s in range(0, steps, 2):
        t = s / (steps - 1); y = ys + (ye - ys) * t; z = DOOR.z * (1 - t)
        B["iron"].cyl((-W + 3.5, y, z + 0.5), 0.03, 1.0, seg=6)
    B["iron"].seg((-W + 3.5, ys, DOOR.z + 1.0), (-W + 3.5, ye, 1.0), 0.04)
    B["iron"].seg((-W + 4.4, DOOR.y + 2, DOOR.z + 1.0), (-W + 4.4, DOOR.y - 2, DOOR.z + 1.0), 0.04)


def far_jar(B, loc, s=1.0, ghost=True):
    """batched low-poly storm jar (one mesh for the whole hall): body + shoulder + neck in storm/glass, dark huddled
    silhouette inside, cork."""
    x, y, z = loc
    st = "storm" if rnd.random() < 0.7 else "storm_dim"
    B[st].cyl((x, y, z + 0.13 * s), 0.09 * s, 0.22 * s, seg=8)
    B[st].cyl((x, y, z + 0.27 * s), 0.09 * s, 0.05 * s, seg=8, r2=0.035 * s)
    B["glass"].cyl((x, y, z + 0.33 * s), 0.03 * s, 0.06 * s, seg=6)
    B["cork"].cyl((x, y, z + 0.37 * s), 0.024 * s, 0.03 * s, seg=6)
    if ghost:
        B["black"].sphere((x, y, z + 0.12 * s), 0.045 * s, (1, 1, 1.6), seg=6, rings=4)
        B["black"].sphere((x, y, z + 0.2 * s), 0.025 * s, seg=6, rings=4)


def near(sd, ti, r, y):
    """boards close enough to a hero camera to need full instanced jars with real ghosts."""
    return (ti == 0 and r < 5 and 14 < y < 56) or (ti == 0 and r < 3 and y < 14)


def shelving(B, coll, jars):
    """three tiers of shelving with gantries on both walls; thousands of jars."""
    tiers = ((0.0, 5.0), (5.4, 10.4), (10.8, 15.6))
    x_face = W - 2.4
    n_inst = 0
    for sd in (-1, 1):
        for ti, (z0, z1) in enumerate(tiers):
            if ti > 0 and not (sd < 0 and ti == 1):   # gantry deck + rail
                B["iron"].box((sd * (x_face - 0.9), (Y0 + Y1) / 2, z0 - 0.08), (1.8, Y1 - Y0 - 2, 0.12))
                for k in (0.5, 1.05):
                    B["iron"].box((sd * (x_face - 1.75), (Y0 + Y1) / 2, z0 + k), (0.05, Y1 - Y0 - 2, 0.05))
                for y in range(int(Y0) + 1, int(Y1), 2):
                    B["iron"].box((sd * (x_face - 1.75), y, z0 + 0.55), (0.04, 0.04, 1.1))
                for y in range(int(Y0) + 2, int(Y1), 6):         # brackets
                    B["iron"].seg((sd * (x_face - 1.75), y, z0 - 0.1), (sd * (W - 0.6), y, z0 - 1.6), 0.07)
                for y in range(int(Y0) + 5, int(Y1), 12):
                    B["red" if (y // 12) % 2 else "amber"].sphere((sd * (x_face - 1.75), y, z0 - 0.2), 0.07, seg=6, rings=4)
            gap = (sd < 0 and ti < 2)            # entrance stair + tunnel mouth on the left wall
            ya, yb = (Y0, Y1)
            segs = [(Y0 + 1, 5.0), (27.5, Y1 - 1)] if gap else [(Y0 + 1, Y1 - 1)]
            rows = int((z1 - z0 - 0.3) / 0.62)
            for (sa, sb) in segs:
                for r in range(rows + 1):
                    B["wood"].box((sd * (x_face + 0.35), (sa + sb) / 2, z0 + 0.3 + r * 0.62), (0.75, sb - sa, 0.05))
                B["black"].box((sd * (x_face + 0.78), (sa + sb) / 2, (z0 + z1) / 2), (0.05, sb - sa, z1 - z0))
            for y in range(int(Y0) + 1, int(Y1), 3):
                if gap and 5.0 < y < 27.5: continue
                B["wood"].box((sd * (x_face + 0.35), y, (z0 + z1) / 2), (0.8, 0.1, z1 - z0))
            for r in range(rows):
                z = z0 + 0.3 + r * 0.62 + 0.03
                y = Y0 + 1.4
                while y < Y1 - 1.4:
                    if gap and 4.8 < y < 27.7: y += 0.4; continue
                    if rnd.random() > 0.1:
                        x = sd * (x_face + rnd.uniform(0.25, 0.45)); sc_ = rnd.uniform(1.15, 1.45)
                        if near(sd, ti, r, y):
                            inst(coll, rnd.choice(jars), (x, y + rnd.uniform(-0.04, 0.04), z), rz=R(rnd.uniform(0, 360)), s=sc_); n_inst += 1
                        else:
                            far_jar(B, (x, y, z), sc_, ghost=rnd.random() < 0.85)
                    y += rnd.uniform(0.34, 0.42)
        for y, z0 in ((4.0, 0), (22.0, 5.4), (40.0, 0), (54.0, 5.4)):        # ladders between tiers
            for dy in (-0.25, 0.25):
                B["iron"].box((sd * (x_face - 1.5), y + dy, z0 + 2.7), (0.05, 0.05, 5.4))
            for k in range(14):
                B["iron"].box((sd * (x_face - 1.5), y, z0 + 0.3 + k * 0.38), (0.04, 0.5, 0.03))
    print("jar instances", n_inst)


def machine(B, coll, M):
    """main extraction machine (monumental focal point): dais, chair, lamp hood, collection vessel, pipes, lit halo."""
    x, y = MX.x, MX.y
    cx, cy, cz = CHAIR
    B["stonedk"].cyl((x, y, 0.3), 7.5, 0.6, seg=56)
    B["brass"].cyl((x, y, 0.63), 7.55, 0.06, seg=56)
    B["stone"].cyl((x, y, 0.75), 4.6, 0.3, seg=48)
    for s in range(3):
        B["stonedk"].box((x, y - 7.8 - s * 0.45, 0.1 + 0.1 * (2 - s)), (5.0, 0.45, 0.2 * (3 - s)))
    # chair
    B["iron"].box((cx, cy, cz + 0.5), (0.8, 0.75, 0.12)); B["iron"].box((cx, cy + 0.42, cz + 1.4), (0.8, 0.12, 1.8))
    B["brass"].box((cx, cy + 0.36, cz + 2.4), (0.55, 0.25, 0.3)); B["brass"].cyl((cx, cy, cz + 0.2), 0.2, 0.5, seg=16)
    for sd in (-1, 1):
        B["brass"].box((cx + 0.3 * sd, cy - 0.05, cz + 0.85), (0.1, 0.8, 0.1))
        B["iron"].box((cx + 0.3 * sd, cy - 0.38, cz + 0.65), (0.08, 0.08, 0.4))
        B["leather"].box((cx + 0.3 * sd, cy - 0.12, cz + 0.915), (0.13, 0.1, 0.03))
    # great frame: two brass-banded towers and a crossbeam carrying the vessel
    for sd in (-1, 1):
        B["iron"].box((x + 6.4 * sd, y + 1.5, 8.0), (0.7, 0.7, 16))
        B["brass"].box((x + 6.4 * sd, y + 1.5, 1.0), (1.2, 1.2, 0.8))
        for z in (3.5, 7.0, 10.5, 14.0):
            B["brass"].box((x + 6.4 * sd, y + 1.5, z), (0.9, 0.9, 0.2))
        B["iron"].seg((x + 6.4 * sd, y + 1.5, 15.5), (x + 2.0 * sd, y + 1.5, 17.0), 0.25)
    B["iron"].box((x, y + 1.5, 16.0), (13.5, 0.8, 0.8))
    # beam lamp on a side arm (front-left, angled down at the chair) - keeps the column above the chair clear
    LP = Vector((cx - 3.2, cy - 2.4, 7.2)); d = (Vector((cx, cy, cz + 0.8)) - LP).normalized()
    B["brass"].seg((x - 6.4, y + 1.5, 12.0), LP - d * 0.9, 0.2)
    rot_ = (0, math.degrees(math.acos(max(-1, min(1, d.z)))), math.degrees(math.atan2(d.y, d.x)))
    B["brass"].cyl(tuple(LP), 0.45, 1.1, rot_, seg=24, r2=1.05)
    B["lens"].cyl(tuple(LP + d * 0.5), 0.95, 0.04, rot_, seg=24)
    # funnel above the chair (the shadow is sucked up through it into the vessel)
    B["brass"].cyl((cx, cy + 0.6, 11.6), 0.35, 1.6, seg=24, r2=1.3)
    B["brass"].seg((cx, cy + 0.6, 12.4), (x, y + 1.5, 16.6), 0.3)
    gl = glass_mat(); st = storm_mat("VesselStorm", strength=2.2)
    vme = bottle_mesh("VesselGlass", h=6.0, w=3.4); vsm = bottle_mesh("VesselStormMesh", h=6.0, w=3.4, inner=0.8)
    for nm, me, m in (("MX_VesselGlass", vme, gl), ("MX_VesselStorm", vsm, st)):
        me.materials.append(m); o = bpy.data.objects.new(nm, me); coll.objects.link(o); o.location = (x, y + 1.5, 16.4); o.visible_shadow = False
    B["brass"].cyl((x, y + 1.5, 16.5), 2.0, 0.35, seg=32)
    B["brass"].cyl((x, y + 1.5, 22.5), 0.5, 0.5, seg=16)
    B["brass"].seg((x, y + 1.5, 22.7), (x, y + 1.5, VZ + VR), 0.3)
    # pipes
    for k in range(12):
        a = R(-75 + k * 13.6)
        if abs(math.sin(a)) < 0.62: continue           # keep the halo clear behind the chair
        px, py = x + math.sin(a) * 7.0, y + 3.2 + math.cos(a) * 2.6
        r = 0.18 + 0.08 * (k % 3)
        B["rust" if k % 2 else "brass"].cyl((px, py, (VZ + VR) / 2 + 1), r, VZ + VR + 2, seg=12)
        for z in (2.5, 8.0, 14.0, 20.0):
            B["iron"].cyl((px, py, z), r + 0.1, 0.18, seg=12)
    # cogs at the base (dark foreground for 200)
    for (gx, gy, gz, rr, rot) in ((4.8, y - 4.6, 1.3, 1.0, 30), (-5.0, y - 4.0, 1.1, 0.8, -20), (6.6, y - 1.8, 2.0, 1.4, 15)):
        cog(B["iron"], (gx, gy, gz), rr, rot)
    for k in range(20):
        a = 2 * math.pi * k / 20
        B["violet2"].box((x + math.cos(a) * 6.9, y + math.sin(a) * 6.9, 0.62), (0.6, 0.08, 0.03), (0, 0, math.degrees(a) + 90))
    # lit halo on the back wall: the bright field the rings, chair and torn shadow silhouette against
    hx, hy, hz = x, Y1 - 0.05, 10.0
    hb = Batch()
    n = 64
    vs = [(hx, hy, hz)] + [(hx + math.cos(2 * math.pi * k / n) * 8.5, hy, hz + math.sin(2 * math.pi * k / n) * 8.5) for k in range(n)]
    hb.add(vs, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)])
    hm = _halo_mat()
    ho = hb.finish("MX_Halo", hm, coll); ho.visible_shadow = False
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        B["brass"].seg((hx + math.cos(a0) * 8.7, hy - 0.1, hz + math.sin(a0) * 8.7), (hx + math.cos(a1) * 8.7, hy - 0.1, hz + math.sin(a1) * 8.7), 0.2)
    for k in range(12):
        a = 2 * math.pi * k / 12
        B["iron"].seg((hx, hy - 0.15, hz), (hx + math.cos(a) * 8.6, hy - 0.15, hz + math.sin(a) * 8.6), 0.08)
    return Vector((cx, cy, cz))


def _halo_mat():
    """radial glow: white-violet core fading to deep violet at the rim."""
    m, nt, n, l, out = _nt("SM_HaloGlow")
    tc = n.new("ShaderNodeTexCoord"); vm = n.new("ShaderNodeVectorMath"); vm.operation = "LENGTH"
    sub = n.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (MX.x, Y1, 10.0)
    l.new(tc.outputs["Object"], sub.inputs[0]); l.new(sub.outputs[0], vm.inputs[0])
    mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 8.5
    l.new(vm.outputs["Value"], mr.inputs["Value"])
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (1.0, 0.85, 1.0, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.12, 0.04, 0.35, 1)
    e2 = cr.elements.new(0.35); e2.color = (0.7, 0.45, 1.0, 1)
    l.new(mr.outputs["Result"], ramp.inputs[0])
    em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 2.2
    l.new(ramp.outputs[0], em.inputs["Color"]); l.new(em.outputs[0], out.inputs["Surface"])
    return m


def cog(b, loc, r, rz, teeth=14, w=0.25):
    m = Batch.mat(loc, (90, 0, rz))
    b.cyl(loc, r * 0.82, w, (90, 0, rz), seg=28)
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        p = m @ Vector((math.cos(a) * r * 0.92, math.sin(a) * r * 0.92, 0))
        b.box(tuple(p), (r * 0.18, r * 0.18, w), (90, math.degrees(-a), rz))


def rings(coll, M, centre, radii=(2.4, 3.1, 3.8), frames=240):
    """three brass rings with violet inner bands spinning about tilted axes (linear keys, 1..frames)."""
    out = []
    for k, (Rr, tilt, spd) in enumerate(zip(radii, ((90, 0, 0), (68, 22, 0), (108, -16, 30)), (1, -1, 1))):
        e = bpy.data.objects.new(f"MX_RingPivot{k}", None); coll.objects.link(e)
        e.location = centre; e.rotation_euler = tuple(R(t) for t in tilt)
        for nm, rad, th, m in ((f"MX_Ring{k}", Rr, 0.13, M["brass"]), (f"MX_RingGlow{k}", Rr - 0.16, 0.05, M["violet"])):
            bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=64, radius=rad)
            me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new(nm, me); coll.objects.link(o); o.parent = e; me.materials.append(m)
            o.modifiers.new("t", "SKIN")
            for v in me.skin_vertices[0].data: v.radius = (th, th)
            sd = o.modifiers.new("s", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
        Bs = Batch()
        for j in range(12):
            a = j * 2 * math.pi / 12
            Bs.sphere((math.cos(a) * Rr, math.sin(a) * Rr, 0), 0.16, seg=8, rings=5)
        st = Bs.finish(f"MX_Studs{k}", M["brass"], coll); st.parent = e
        e.keyframe_insert("rotation_euler", index=2, frame=1)
        e.rotation_euler.z += spd * R(360) * frames / 240
        e.keyframe_insert("rotation_euler", index=2, frame=frames)
        try:
            from env_tools import fcurves_of
            for fc in fcurves_of(e):
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        except Exception as ex: print("ring interp", ex)
        out.append(e)
    return out


def desk(B, coll, M, jars):
    dx, dy = DESK.x, DESK.y
    B["polwood"].box((dx, dy, 1.12), (3.0, 1.2, 0.1))
    B["polwood"].box((dx, dy - 0.5, 0.55), (2.9, 0.12, 1.05))
    for sd in (-1, 1): B["polwood"].box((dx + 1.42 * sd, dy, 0.55), (0.16, 1.15, 1.05))
    B["gilt"].box((dx, dy - 0.57, 1.0), (2.9, 0.03, 0.06)); B["gilt"].box((dx, dy - 0.57, 0.12), (2.9, 0.03, 0.06))
    B["felt"].box((dx - 0.1, dy - 0.1, 1.18), (1.7, 0.75, 0.01))
    B["leather"].box((dx - 0.35, dy - 0.2, 1.19), (0.8, 0.52, 0.02))         # open ledger
    for sd in (-1, 1): B["paper"].box((dx - 0.35 + 0.19 * sd, dy - 0.2, 1.205), (0.36, 0.48, 0.015), (0, -4 * sd, 0))
    for c in range(40):
        B["coin"].cyl((dx + rnd.uniform(0.2, 1.2), dy + rnd.uniform(-0.45, 0.35), 1.19 + (c % 6) * 0.011 if c < 24 else 1.19), 0.026, 0.01, seg=10)
    B["brass"].cyl((dx + 1.05, dy + 0.3, 1.45), 0.025, 0.55, seg=8); B["brass"].box((dx + 1.05, dy + 0.3, 1.72), (0.6, 0.025, 0.025))
    for sd in (-1, 1): B["brass"].cyl((dx + 1.05 + 0.28 * sd, dy + 0.3, 1.45 + 0.05 * sd), 0.1, 0.015, seg=16)
    # desk lamps (gold under-light)
    for sd in (-1, 1):
        lx = dx + 1.25 * sd
        B["brass"].cyl((lx, dy - 0.1, 1.2), 0.1, 0.06, seg=12); B["brass"].cyl((lx, dy - 0.1, 1.45), 0.015, 0.5, seg=6)
        B["gold"].sphere((lx, dy - 0.1, 1.72), 0.09, seg=10, rings=6); B["brass"].cyl((lx, dy - 0.1, 1.84), 0.14, 0.08, seg=12, r2=0.06)
    for k in range(3):
        inst(coll, jars[k % len(jars)], (dx + 0.6 + k * 0.26, dy + 0.4, 1.17), rz=R(rnd.uniform(0, 360)), s=1.0)
    # chair + tall jar rack behind him
    B["velvet"].box((dx, dy + 1.4, 1.5), (0.9, 0.12, 1.9)); B["polwood"].box((dx, dy + 1.25, 0.5), (0.9, 0.8, 0.12))
    ry = dy + 2.6
    for r in range(6):
        B["polwood"].box((dx, ry, 0.4 + r * 0.6), (4.4, 0.5, 0.05))
        for k in range(11):
            if rnd.random() < 0.88:
                inst(coll, rnd.choice(jars), (dx - 2.0 + k * 0.4, ry + rnd.uniform(-0.05, 0.05), 0.43 + r * 0.6), rz=R(rnd.uniform(0, 360)), s=1.3)
    for sd in (-1, 1): B["polwood"].box((dx + 2.25 * sd, ry, 1.9), (0.1, 0.55, 3.8))
    B["black"].box((dx, ry + 0.27, 1.9), (4.4, 0.03, 3.8))
    B["gilt"].box((dx, ry - 0.2, 3.85), (4.6, 0.12, 0.15))


def station(B, coll, M, loc, rot=0):
    x, y = loc
    B["stonedk"].cyl((x, y, 0.15), 1.6, 0.3, seg=28); B["brass"].cyl((x, y, 0.31), 1.62, 0.03, seg=28)
    B["iron"].box((x, y, 0.85), (0.65, 0.6, 0.08)); B["iron"].box((x + 0.3 * math.cos(R(rot)), y + 0.3 * math.sin(R(rot)), 1.5), (0.6, 0.08, 1.3))
    B["iron"].box((x, y, 0.55), (0.2, 0.2, 0.5))
    for k in range(2):
        B["iron"].box((x + 1.25 * (1 if k else -1), y, 2.0), (0.14, 0.14, 4.0))
    B["iron"].box((x, y, 4.0), (2.6, 0.18, 0.18))
    B["brass"].cyl((x, y, 3.5), 0.45, 0.5, seg=16, r2=0.25); B["violet"].cyl((x, y, 3.24), 0.38, 0.03, seg=16)
    torus = Batch()
    for j in range(40):
        a0, a1 = 2 * math.pi * j / 40, 2 * math.pi * (j + 1) / 40
        p0 = Vector((math.cos(a0) * 1.2, 0, math.sin(a0) * 1.2)); p1 = Vector((math.cos(a1) * 1.2, 0, math.sin(a1) * 1.2))
        Rm = Matrix.Rotation(R(rot + 90), 3, "Z") @ Matrix.Rotation(R(12), 3, "X")
        B["brass"].seg(Vector((x, y, 1.6)) + Rm @ p0, Vector((x, y, 1.6)) + Rm @ p1, 0.06)
        B["violet"].seg(Vector((x, y, 1.6)) + Rm @ (p0 * 0.92), Vector((x, y, 1.6)) + Rm @ (p1 * 0.92), 0.022)


def crate(B, loc, rz=0, s=1.0):
    x, y, z = loc
    m = Batch.mat((x, y, z), (0, 0, rz))
    w, d, h = 0.9 * s, 0.7 * s, 0.8 * s
    B["crate"].box(tuple(m @ Vector((0, 0, h / 2))), (w, d, h), (0, 0, rz))
    for zz in (0.06, h - 0.06):
        B["wood"].box(tuple(m @ Vector((0, -d / 2 - 0.015, zz))), (w + 0.02, 0.03, 0.1), (0, 0, rz))
    for xx in (-w / 2 + 0.04, w / 2 - 0.04):
        B["wood"].box(tuple(m @ Vector((xx, -d / 2 - 0.015, h / 2))), (0.08, 0.03, h), (0, 0, rz))


def crate_text(coll, M, loc, rz, s=1.0):
    m = Matrix.Translation(loc) @ Matrix.Rotation(R(rz), 4, "Z")
    for k, (body, sz, zz) in enumerate((("UPPER CITY", 0.105, 0.49), ("LUMIERE JEWELLERS", 0.062, 0.34))):
        p = m @ Vector((0, -0.7 * s / 2 - 0.034, zz * s))
        text(coll, f"CrateTxt_{len(coll.objects)}", body, sz * s, tuple(p), (R(90), 0, R(rz)), M["stencil"], extrude=0.002)


# ------------------------------------------------------------------ build
QPATH = [(-15.6, 8.4), (-13.0, 10.6), (-10.0, 12.8), (-7.2, 15.8), (-5.0, 19.6), (-3.1, 23.2), (-1.3, 26.8), (0.6, 30.0),
         (2.8, 32.0), (4.6, 32.5)]
ST = [((-10.0, 26.0), 0), ((-11.0, 38.0), 0), ((10.0, 18.0), 180), ((7.2, 27.2), 180), ((11.0, 40.0), 180)]
OX, OY = 8.6, 6.4      # open crate (230)


def place_cast(cast, Cx, Cfx):
    """all character instances first (pose variants are built while the scene is still light)."""
    path = [Vector(p) for p in QPATH]
    def along(d):
        acc = 0.0
        for a, b in zip(path, path[1:]):
            L = (b - a).length
            if acc + L >= d: return a.lerp(b, (d - acc) / L), (b - a).normalized()
            acc += L
        return path[-1], (path[-1] - path[-2]).normalized()
    total = sum((b - a).length for a, b in zip(path, path[1:]))
    names = ["crowd_a", "crowd_b", "crowd_c", "pedestrian", "crowd_d", "baker", "waiter", "butcher"]
    poses = ["queue", "queue2", "queue3", "queue", "queue_hold", "queue2", "queue3"]
    d = total - 2.4; i = 0
    while d > 0.5:
        p, t = along(d)
        q = p + Vector((-t.y, t.x)) * rnd.uniform(-0.18, 0.18)
        nm = names[(i * 5 + 3) % len(names)]
        child = nm == "crowd_d" and rnd.random() < 0.35
        s = rnd.uniform(0.95, 1.04) * (0.72 if child else 1.0)
        cast.place(Cx, nm, poses[i % len(poses)], (q.x, q.y, 0), math.degrees(math.atan2(t.y, t.x)) + rnd.uniform(-18, 18), s)
        d -= rnd.uniform(0.85, 1.15); i += 1
    print("queue", i)
    wisp = smoke_mat("WispAmber", (1.0, 0.45, 0.12), 0.55, 2.5)
    for k, (p, r) in enumerate(ST):
        if k == 3: continue
        nm = names[(k * 3) % len(names)]
        cast.place(Cx, nm, "slump" if k % 2 else "sit_rigid", (p[0] - 0.05 * math.cos(R(r)), p[1], 0.38), r + 180, 0.98)
        g = cast.place(Cfx, nm, "reach", (p[0], p[1], 1.5), r + 180, 0.95, kind="ghost")
        g.scale.z = 1.25
        ribbon(Cfx, f"StWisp{k}", [(p[0], p[1], 1.4), (p[0] + 0.1, p[1] + 0.05, 2.3), (p[0] - 0.05, p[1], 3.2)], [0.25, 0.2, 0.12], wisp)
    cast.place(Cx, "butcher", "carry", (OX + 0.05, OY + 0.85, 0), -90, 0.98, label="Worker230")
    cast.place(Cx, "crowd_c", "stand", (2.0, 46.0, 0.62), 120, 1.0, label="MachineHand")      # operator at the dais
    for k in range(4):                                                                      # tiny figures on the gantries
        sd = -1 if k % 2 else 1
        cast.place(Cx, names[k], "walk" if k < 2 else "stand", (sd * (W - 3.6), 10 + k * 11, 5.4 if k < 2 else 10.8), 90 + 180 * (k % 2), 1.0)
    H = {}
    H["mara_desk"] = cast.place(Cx, "mara", "stand", (DESK.x - 0.1, DESK.y - 1.55, 0), 90, label="Mara_desk")
    H["elias_desk"] = cast.place(Cx, "elias", "stand", (DESK.x - 0.75, DESK.y - 1.85, 0), 70, label="Elias_desk")
    H["merchant"] = cast.place(Cx, "merchant", "merchant", (DESK.x, DESK.y + 0.75, 0), -90, 1.08, label="Merchant")
    H["merchant150"] = cast.place(Cx, "merchant", "lean_in", (DESK.x, DESK.y + 0.62, 0), -90, 1.1, label="Merchant150")
    H["mara_door"] = cast.place(Cx, "mara", "walk", (-17.2, 8.9, 0), 15, label="Mara_door")       # just down the stair
    H["elias_door"] = cast.place(Cx, "elias", "walk2", (-16.8, 8.3, 0), 15, label="Elias_door")
    H["mara_chair"] = cast.place(Cx, "mara", "sit_rigid", (CHAIR.x, CHAIR.y + 0.05, CHAIR.z + 0.06), -90, label="Mara_chair")
    H["anon_chair"] = cast.place(Cx, "crowd_b", "sit_rigid", (CHAIR.x, CHAIR.y + 0.05, CHAIR.z + 0.06), -90, label="Anon_chair")
    H["hollow"] = cast.place(Cx, "crowd_b", "stagger", (-11.6, 4.0, 0), 35, 1.0, label="HollowWoman", shadow=False)
    H["mara_240"] = cast.place(Cx, "mara", "walk", (-2.2, 7.4, 0), -110, label="Mara_240", shadow=False)
    H["elias_240"] = cast.place(Cx, "elias", "walk2", (-1.55, 7.6, 0), -110, label="Elias_240")
    # 200: Mara's shadow torn out of her, stretched, sucked up toward the funnel (real posed mesh as a ghost)
    g = cast.place(Cfx, "mara", "torn", (CHAIR.x, CHAIR.y + 0.35, CHAIR.z + 1.3), -90, 1.0, kind="ghost", seed="hero", label="Ghost200")
    g.scale = (2.6, 2.6, 3.5); H["g200"] = g
    g2 = cast.place(Cfx, "crowd_b", "reach", (CHAIR.x, CHAIR.y + 0.5, CHAIR.z + 2.4), -90, 1.0, kind="ghost", seed="hero", label="Ghost130")
    g2.scale = (2.0, 2.0, 2.6); H["g130"] = g2
    wm = smoke_mat("WispDark", (1.0, 0.42, 0.1), 0.65, 3.0, dark=True)
    H["wisps"] = []
    for k in range(9):
        a = k * 2 * math.pi / 9
        x0 = CHAIR.x + math.cos(a) * 0.7; y0 = CHAIR.y + 0.4 + math.sin(a) * 0.4
        pts = [(x0 + math.sin(j * 1.3 + k) * 0.9 * (1 - j / 8), y0 + math.cos(j * 0.9 + k) * 0.5 * (1 - j / 8), CHAIR.z + 0.3 + j * 1.35) for j in range(8)]
        pts[-1] = (CHAIR.x, CHAIR.y + 0.6, 10.9)
        if k % 2 == 0: H["wisps"].append(ribbon(Cfx, f"Wisp200_{k}", pts, [0.5, 0.65, 0.6, 0.5, 0.4, 0.3, 0.22, 0.12], wm))
    return H


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    setup_render(sc, samples=16, vol_end=110.0, look="AgX - Punchy")
    sc.frame_start, sc.frame_end = 1, 240
    M = materials()
    M["storm"] = storm_mat("JarStormFar", strength=4.0, c0=(0.06, 0.006, 0.001), c1=(1.0, 0.2, 0.02))
    M["storm_dim"] = storm_mat("JarStormFarDim", strength=1.2, c0=(0.04, 0.005, 0.001), c1=(1.0, 0.25, 0.03))
    M["glass"] = glass_mat("JarGlassFar", tint=(0.2, 0.6, 0.6), rim=0.35)
    Cs = collection("Set"); Cp = collection("Props"); Cj = collection("Jars"); Ca = collection("Atmos")
    Cx = collection("Cast"); Cl = collection("Lights"); Cc = collection("Cams"); Cfx = collection("FX")
    B = Bank()

    t0 = time.time()
    cast = Cast()
    for nm in ("crowd_a", "crowd_b", "crowd_c", "crowd_d", "pedestrian", "baker", "waiter", "butcher"):
        cast.load(nm, face="default" if nm not in ("crowd_d", "waiter") else "fear")
    cast.load("mara", face="fear", desat=0.8, val=0.95, lod=1.0)
    cast.load("elias", face="fear", desat=0.85, val=0.95, lod=1.0)
    cast.load("merchant", face="merchant", desat=0.9, val=0.95, lod=1.0)
    H = place_cast(cast, Cx, Cfx)
    jars = make_jars(cast, M, [("crowd_a", "pound", 180), ("crowd_c", "crouch", 200), ("pedestrian", "press", 170),
                               ("crowd_b", "reach", 160), ("baker", "crouch", 150), ("waiter", "pound", 190)])
    cast.finish()
    print(f"cast {time.time() - t0:.1f}s", flush=True)

    vault(B); side_walls(B); shelving(B, Cj, jars)
    chair = machine(B, Cp, M)
    rings(Cp, M, (chair.x, chair.y, chair.z + 2.2), radii=(3.3, 4.1, 4.9))
    desk(B, Cj, M, jars)
    for (p, r) in ST: station(B, Cp, M, p, r)
    print(f"set {time.time() - t0:.1f}s", flush=True)

    # wet floor puddles (reflect the lamps / machine)
    pb = Batch()
    pts = [(rnd.uniform(-14, 14), rnd.uniform(-8, 60), rnd.uniform(0.6, 2.0)) for _ in range(26)] + [(1.5, 40.0, 2.4), (-2.0, 13.0, 1.8), (3.0, 22.0, 1.5)]
    for (x, y, r) in [p for p in pts if (Vector(p[:2]) - Vector((-1.8, 7.3))).length > 4.5]:
        n = 16; vs = [(x, y, 0.004)]
        for i in range(n):
            a = 2 * math.pi * i / n; rr = r * rnd.uniform(0.7, 1.0)
            vs.append((x + rr * math.cos(a) * 1.4, y + rr * math.sin(a), 0.004))
        pb.add(vs, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
    pb.finish("Puddles", M["puddle"], Cs)

    # crates (right front) + open crate (230)
    CR = [(10.0, 4.0, 0, 5), (11.0, 4.1, 0, -6), (12.0, 3.9, 0, 8), (10.5, 4.05, 0.8, -3), (11.5, 4.0, 0.8, 4), (11.0, 4.1, 1.6, 0),
          (13.6, 5.2, 0, 92), (13.6, 6.2, 0, 88), (13.6, 5.7, 0.8, 90), (10.2, 8.6, 0, 3), (11.3, 8.7, 0, -4), (10.7, 8.65, 0.8, 2),
          (12.6, 9.8, 0, 0), (12.6, 9.8, 0.8, 6), (14.3, 11.0, 0, -2), (14.3, 11.0, 0.8, 3), (14.3, 11.0, 1.6, -5), (9.4, 12.4, 0, 12)]
    for (x, y, z, rz) in CR:
        crate(B, (x, y, z), rz); crate_text(Cp, M, Vector((x, y, z)), rz)
    B["crate"].box((OX, OY, 0.35), (0.9, 0.7, 0.7)); B["paper"].box((OX, OY, 0.68), (0.8, 0.6, 0.05))
    crate_text(Cp, M, Vector((OX, OY, -0.1)), 0)
    B["crate"].box((OX - 0.9, OY - 0.7, 0.03), (0.95, 0.75, 0.05), (0, 0, 24))
    text(Cp, "CrateLidTxt", "UPPER CITY - LUMIERE JEWELLERS", 0.055, (OX - 0.9, OY - 0.7, 0.058), (0, 0, R(24)), M["stencil"], 0.002)
    for k in range(3): inst(Cj, jars[k], (OX - 0.25 + k * 0.25, OY + 0.05, 0.64), R(rnd.uniform(0, 360)), 1.3)

    # rope line along the queue
    path = [Vector(p) for p in QPATH]
    for a, b in zip(path, path[1:-1]):
        t = (b - a).normalized(); nrm = Vector((-t.y, t.x)); L = (b - a).length
        for k in range(int(L // 2) + 1):
            p = a + t * min(k * 2.0, L)
            for sd in (-1, 1):
                q = p + nrm * 0.75 * sd
                B["brass"].cyl((q.x, q.y, 0.5), 0.04, 1.0, seg=8); B["brass"].sphere((q.x, q.y, 1.02), 0.07, seg=8, rings=5)
                q2 = a + t * min(k * 2.0 + 2.0, L) + nrm * 0.75 * sd
                for j in range(6):
                    u = q.lerp(q2, j / 6); v = q.lerp(q2, (j + 1) / 6)
                    B["rope"].seg((u.x, u.y, 0.92 - 0.16 * math.sin(math.pi * j / 6)), (v.x, v.y, 0.92 - 0.16 * math.sin(math.pi * (j + 1) / 6)), 0.022)

    # hanging gold lamps (the only warm accent)
    LAMPS = [(-6.0, 12.0, 6.5), (2.0, 20.0, 6.0), (-3.0, 30.0, 5.5), (DESK.x, DESK.y - 0.4, 4.2), (-9.0, 22.0, 7.0), (8.0, 14.0, 6.5),
             (OX + 1.4, OY, 5.0), (-12.0, 4.0, 7.5), (8.0, 40.0, 7.0), (-7.0, 42.0, 7.0)]
    for k, (x, y, z) in enumerate(LAMPS):
        B["iron"].cyl((x, y, (z + VZ + VR - 2) / 2), 0.02, VZ + VR - 2 - z, seg=4)
        B["brass"].cyl((x, y, z + 0.45), 0.28, 0.1, seg=12); B["brass"].cyl((x, y, z - 0.45), 0.3, 0.08, seg=12)
        B["gold"].cyl((x, y, z), 0.22, 0.85, seg=12)
        light(Cl, f"GoldLampP{k}", "POINT", (x, y, z), 200, GOLD, 0.2, volume=0.3)
        light(Cl, f"GoldLampS{k}", "SPOT", (x, y, z - 0.5), 1600, GOLD, 0.1, target=(x, y, 0), spot=70, blend=0.8, shadow=(k in (3, 6)), volume=0.35)

    for nm, b in list(B.items()):
        o = b.finish(f"Set_{nm}", M[nm], Cs)
        if o and nm in ("violet", "violet2", "gold", "amber", "red", "sky", "lens", "door", "teal", "storm", "storm_dim", "glass", "halo", "halo2"):
            o.visible_shadow = False
    print(f"batched {time.time() - t0:.1f}s", flush=True)

    # ---------------------------------------------------------------- light
    world = bpy.data.worlds.new("MarketNight"); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.012, 0.012, 0.026, 1); bg.inputs["Strength"].default_value = 1.0
    SKY = [(-6.0, 6.0), (4.0, 20.0), (-3.0, 33.0)]
    sm = shaft_mat("ShaftCold", COLD, alpha=0.22, strength=2.0)
    for k, (x, y) in enumerate(SKY):
        top = Vector((x, y, VZ + VR + 0.2)); bot = Vector((x + 4.0, y - 8.0, 0.0))
        g = Batch(); g.box(tuple(top), (2.6, 2.6, 0.1)); g.finish(f"SkyGrate{k}", M["sky"], Cs).visible_shadow = False
        gi = Batch()
        for j in range(6): gi.box((x - 1.25 + j * 0.5, y, top.z - 0.15), (0.1, 2.7, 0.25))
        gi.finish(f"SkyGrateBars{k}", M["iron"], Cs)
        cone_shaft(Ca, f"ShaftCard{k}", top - Vector((0, 0, 0.3)), bot, 1.2, 3.0, sm, seg=24)
        light(Cl, f"SkyShaft{k}", "SPOT", tuple(top - Vector((0, 0, 0.4))), 26000, COLD, 0.6, target=tuple(bot), spot=11, blend=0.3,
              shadow=(k < 2), volume=2.0)
    light(Cl, "MX_Beam", "SPOT", (chair.x - 3.0, chair.y - 2.25, 6.9), 12000, (1.0, 0.88, 0.65), 0.2, target=tuple(chair), spot=26, blend=0.3, shadow=True, volume=4.0)
    light(Cl, "MX_Core", "POINT", (chair.x, chair.y, chair.z + 2.2), 2500, VIOLET, 1.0, volume=0.3)
    light(Cl, "MX_Vessel", "POINT", (MX.x, MX.y + 1.5, 19.0), 8000, AMBER, 2.0, volume=0.3)
    light(Cl, "MX_HaloWash", "AREA", (MX.x, Y1 - 2.0, 10.0), 30000, (0.7, 0.5, 1.0), 12, target=(MX.x, MX.y - 6, 2), volume=0.2)
    light(Cl, "MX_Under", "AREA", (MX.x, MX.y, 0.9), 1500, VIOLET, 10, rot=(0, 0, 0), volume=0.0)
    for sd in (-1, 1):
        for y in range(int(Y0) + 4, int(Y1), 12):
            for z in (2.5, 8.0, 13.2):
                light(Cl, f"JarWash{sd}_{y}_{z}", "AREA", (sd * (W - 4.0), y, z), 60, AMBER, 6, rot=(0, R(90 * sd), 0), volume=0.0)
        light(Cl, f"TealRim{sd}", "AREA", (sd * 14, 20, 24), 8000, TEAL, 30, target=(-sd * 4, 30, 0), volume=0.3)
    light(Cl, "VioletFill", "AREA", (0, 20, VZ + VR - 1), 3500, VIOLET, 40, rot=(0, 0, 0), volume=0.3)
    light(Cl, "DoorSpill", "AREA", (DOOR.x + 0.6, DOOR.y, DOOR.z + 2.5), 4000, (0.5, 0.65, 1.0), 2.5, target=(DOOR.x + 6, DOOR.y - 2, DOOR.z))
    light(Cl, "DeskUnder", "AREA", (DESK.x, DESK.y - 0.2, 1.3), 450, GOLD, 0.6, target=(DESK.x, DESK.y + 0.8, 2.3))
    light(Cl, "DeskUnderMara", "AREA", (DESK.x - 0.2, DESK.y - 0.75, 1.3), 300, GOLD, 0.6, target=(DESK.x - 0.1, DESK.y - 1.6, 1.6))
    light(Cl, "HollowTop", "SPOT", (-11.6, 4.0, 9.0), 6000, (0.85, 0.9, 1.0), 0.05, target=(-11.6, 4.0, 0), spot=22, blend=0.25, shadow=True, volume=0.6)
    light(Cl, "Pool240", "SPOT", (-0.2, 9.5, 9.0), 9000, (1.0, 0.75, 0.42), 0.05, target=(-1.9, 7.3, 0), spot=28, blend=0.3, shadow=True, volume=0.4)
    light(Cl, "CrateLamp", "SPOT", (OX, OY - 0.5, 6.0), 3000, GOLD, 0.2, target=(OX, OY, 0.6), spot=40, shadow=True, volume=0.4)
    for k, (p, r) in enumerate(ST):
        light(Cl, f"StGlow{k}", "POINT", (p[0], p[1], 2.2), 700, VIOLET, 0.5, volume=0.2)
    light(Cl, "Ghost200Glow", "POINT", (chair.x, chair.y + 1.0, 5.0), 1500, AMBER, 1.5, volume=0.2)
    light(Cl, "ChairFront", "SPOT", (chair.x - 1.5, chair.y - 6.0, 3.0), 2500, (1.0, 0.85, 0.7), 0.3, target=(chair.x, chair.y, chair.z + 0.9), spot=14, blend=0.5, volume=0.0)

    fog_volume(Ca, "HallHaze", (0, (Y0 + Y1) / 2, (VZ + VR) / 2), (2 * W, Y1 - Y0, VZ + VR), 0.009, (0.6, 0.58, 0.95), 0.6, height=True, nscale=3.0)
    fog_volume(Ca, "FloorHaze", (0, 26, 0.7), (2 * W - 4, 70, 1.6), 0.02, (0.55, 0.5, 0.9), 0.3, nscale=5.0)

    # ---------------------------------------------------------------- cameras
    cams = {
        "130": camera(Cc, "CAM_130", 24, (5.0, -9.0, 9.5), (-1.5, 45.0, 4.5)),
        "140": camera(Cc, "CAM_140", 35, (-8.6, 0.4, 1.55), (-11.6, 4.3, 1.05), 2.8),
        "150": camera(Cc, "CAM_150", 18, (DESK.x - 0.3, DESK.y - 1.05, 1.08), (DESK.x, DESK.y + 0.5, 2.15)),
        "160": camera(Cc, "CAM_160", 50, (DESK.x + 0.4, DESK.y + 1.18, 2.08), (DESK.x - 0.1, DESK.y - 1.55, 1.45), 2.8),
        "170": camera(Cc, "CAM_170", 85, (DESK.x - 0.15, DESK.y - 1.3, 1.45), (DESK.x, DESK.y + 0.75, 1.92), 2.0),
        "180": camera(Cc, "CAM_180", 100, (DESK.x - 0.08, DESK.y - 0.6, 1.46), (DESK.x - 0.1, DESK.y - 1.55, 1.44), 2.8),
        "190": camera(Cc, "CAM_190", 50, (chair.x + 0.5, chair.y - 0.55, chair.z + 1.9), (chair.x + 0.28, chair.y - 0.15, chair.z + 0.9), 2.8),
        "200": camera(Cc, "CAM_200", 24, (-1.8, MX.y - 13.5, 0.9), (MX.x, MX.y, 7.0)),
        "210": camera(Cc, "CAM_210", 50, (DESK.x + 0.2, DESK.y - 0.55, 2.35), (DESK.x + 0.2, DESK.y - 0.1, 1.18), 4.0),
        "220": camera(Cc, "CAM_220", 35, (DESK.x - 0.95, DESK.y - 1.6, 1.15), (DESK.x, DESK.y + 0.75, 1.9), 2.8),
        "230": camera(Cc, "CAM_230", 35, (OX - 1.8, OY - 2.0, 2.6), (OX, OY + 0.2, 0.7), 4.0),
        "240": camera(Cc, "CAM_240", 28, (-1.6, 7.1, 5.2), (-1.7, 7.3, 0.0)),
    }
    fgc = Batch(); cog(fgc, (-2.9, MX.y - 12.0, 0.45), 0.8, 25); cog(fgc, (-1.5, MX.y - 11.6, 0.25), 0.5, 10); fgc.box((-2.4, MX.y - 11.7, 0.3), (0.4, 0.4, 0.6))
    fg_cog = fgc.finish("FG_Cog200", M["iron"], Cs)
    fgb = Batch(); fgb.box((-1.2, -6.2, 10.6), (9.0, 0.22, 0.3), (0, -22, 8)); fgb.box((-3.6, -6.0, 9.4), (0.18, 0.18, 3.0), (0, 10, 0))
    fg_beam = fgb.finish("FG_Beam130", M["iron"], Cs)
    show = {"150": [H["merchant150"]], "!150": [H["merchant"]], "130": [H["mara_door"], H["elias_door"], H["g130"], H["anon_chair"], fg_beam] + H["wisps"],
            "!130": [H["mara_desk"], H["elias_desk"]],
            "200": [H["mara_chair"], H["g200"], fg_cog] + H["wisps"], "190": [H["mara_chair"]], "240": [H["mara_240"], H["elias_240"]]}
    sc.camera = cams["130"]
    sc.frame_set(60)
    return sc, cams, show


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    t = time.time()
    sc, cams, show = build()
    print(f"BUILD {time.time() - t:.1f}s", flush=True)
    if "--nosave" not in a:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "shadow_market.blend"), compress=True)
    if a and a[0] == "render":
        shots = a[1].split(",") if len(a) > 1 and not a[1].startswith("--") else ["130", "140", "200"]
        render_shots(sc, cams, "shadow_market", shots, show, pct)
