"""The royal execution courtyard (Film 001 — The Executioner's Son).

build(sc) creates the whole environment procedurally in the painted look:
  * modular castle walls (masonry painted on, corbelled crenellated parapets, ground arcades)
  * a tall square NW tower with belfry + royal bell, a lower NE tower, a gatehouse with two towers
  * the royal balcony at the north end (stone balustrade, red/gold banners, KING_MARK empty)
  * six execution stations in a row along X (platform, block, sawdust); the 3rd from the left
    (seen from the crowd / gates) is the hero station at the world origin
  * wooden crowd barriers on both sides of a central aisle that runs south to huge wooden gates
  * torches and braziers with warm flickering point lights
  * wet cobblestones with puddles, layered fog cards, a cold overcast morning sky, light rain
  * three test cameras (CAM_Establish_24, CAM_Hero_50, CAM_LowBalcony_35)

World layout (metres): +Y = north (balcony), -Y = south (gates), Z up.
  hero station / origin (0,0,0); aisle centre line x = AISLE_X; stations at y = 0.

Collections: COURTYARD (all), COURTYARD_Atmos (fog/rain/ground: excluded from ink lines),
COURTYARD_Lights, COURTYARD_Cams, COURTYARD_Proxies (crowd/guard scale stand-ins: hide for final).
"""
import math
import os
import random
import sys

import bpy

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "lib"))

from look import toon, flat  # noqa: E402
import env_tools as et  # noqa: E402
from env_tools import Batch, srgb  # noqa: E402

# ----------------------------------------------------------------------------- layout constants
STATION_DX = 4.2
STATIONS_X = [(i - 2) * STATION_DX for i in range(6)]      # 3rd from the left (index 2) = 0.0
AISLE_X = (STATIONS_X[0] + STATIONS_X[-1]) / 2             # courtyard centred on the row of stations
HALF_W = 17.0                                               # inner half width of the courtyard
X_W = AISLE_X - HALF_W                                      # west inner wall face
X_E = AISLE_X + HALF_W                                      # east inner wall face
Y_N = 15.0                                                  # north inner wall face (balcony wall)
Y_S = -36.0                                                 # south inner wall face (gates)
WALL_T = 2.6
H_SIDE = 12.0
H_NORTH = 15.0
H_SOUTH = 12.0
BALCONY_Z = 6.6
BALCONY_D = 3.2                                             # projection from the north wall
BALCONY_W = 10.0
BARRIER_HALF = 2.4                                          # aisle half width
GATE_W = 6.4
GATE_SPRING = 6.6

PAL = {
    "shadow": srgb("#202932"),
    "stone": srgb("#596673"),
    "red": srgb("#632E35"),
    "gold": srgb("#80633B"),
    "skin": srgb("#887968"),
    "freedom": srgb("#D5AE76"),
}


def _mats():
    M = {}
    sh = PAL["shadow"]
    M["stone"] = et.stone_mat("Stone_Wall", "#596673", "#202932", brick_w=1.05, row_h=0.48, var=0.28)
    M["stone_trim"] = et.masonry(toon("Stone_Trim", srgb("#5D6975"), sh, rim=(0.75, 0.82, 0.95), rim_amt=0.12, paint=0.25),
                                 brick_w=0.9, row_h=0.45, mortar=0.012, var=0.15, bump=0.15, streaks=False)
    M["stone_tower"] = et.stone_mat("Stone_Tower", "#56636F", "#202932", brick_w=0.95, row_h=0.46, var=0.28)
    M["opening"] = flat("Opening_Dark", (0.010, 0.013, 0.019))
    M["opening_warm"] = flat("Opening_Warm", (0.06, 0.03, 0.02))
    M["wood"] = et.planks(toon("Wood_Worn", srgb("#5C4A38"), (0.03, 0.03, 0.04), rim=(0.9, 0.7, 0.5), rim_amt=0.15, paint=0.3))
    M["wood_v"] = et.planks(toon("Wood_Gate", srgb("#4E3D2D"), (0.025, 0.025, 0.035), rim=(0.9, 0.7, 0.5), rim_amt=0.12, paint=0.3),
                            width=0.42, axis="Z")
    M["wood_dark"] = toon("Wood_Dark", srgb("#3B2E24"), (0.02, 0.02, 0.03), rim_amt=0.12, paint=0.3)
    M["block"] = toon("Wood_Block", srgb("#4A3A2C"), (0.03, 0.022, 0.025), rim_amt=0.1, paint=0.4)
    M["iron"] = toon("Iron", srgb("#2C3036"), (0.01, 0.012, 0.016), hi=(0.35, 0.4, 0.48), rim=(0.8, 0.85, 1.0), rim_amt=0.3, paint=0.15)
    M["gold"] = toon("Gold_Metal", PAL["gold"], (0.05, 0.03, 0.02), hi=(0.75, 0.55, 0.25), rim=(1.0, 0.8, 0.5), rim_amt=0.4, paint=0.15)
    red = toon("Cloth_Royal_Red", PAL["red"], (0.035, 0.012, 0.022), rim=(1.0, 0.5, 0.4), rim_amt=0.2, paint=0.25)
    gold_tint = tuple(g / max(r, 1e-3) for g, r in zip(PAL["gold"], PAL["red"]))
    M["banner"] = et.trim(red, lambda nt: et.banner_mask(nt), gold_tint)
    red2 = toon("Cloth_Royal_Red_Plain", PAL["red"], (0.035, 0.012, 0.022), rim=(1.0, 0.5, 0.4), rim_amt=0.2, paint=0.25)
    M["drape"] = et.trim(red2, lambda nt: et.banner_mask(nt, border=0.06, emblem=False), gold_tint)
    M["sawdust"] = toon("Sawdust", srgb("#9C8763"), (0.08, 0.07, 0.06), paint=0.5)
    M["slate"] = toon("Roof_Slate", srgb("#2E3640"), (0.012, 0.016, 0.022), paint=0.3)
    M["bg_stone"] = toon("Stone_Far", srgb("#4E5A66"), sh, paint=0.3)
    M["ground"] = et.cobbles(toon("Cobbles", srgb("#4A5560"), (0.012, 0.016, 0.022), rim_amt=0.05, paint=0.25))
    M["flame"] = flat("Flame", (1.0, 0.42, 0.10), 9.0)
    M["flame_core"] = flat("FlameCore", (1.0, 0.78, 0.40), 14.0)
    M["ember"] = flat("Embers", (0.9, 0.25, 0.05), 5.0)
    M["crowd"] = toon("Crowd_Cloth", srgb("#3A3A40"), (0.015, 0.016, 0.022), rim_amt=0.15, paint=0.3)
    M["crowd2"] = toon("Crowd_Cloth2", srgb("#4A4038"), (0.02, 0.016, 0.02), rim_amt=0.15, paint=0.3)
    M["crowd3"] = toon("Crowd_Cloth3", srgb("#3F4A55"), (0.012, 0.016, 0.024), rim_amt=0.15, paint=0.3)
    M["crowd4"] = toon("Crowd_Cloth4", srgb("#5A5040"), (0.025, 0.02, 0.02), rim_amt=0.15, paint=0.3)
    M["hair"] = toon("Crowd_Hair", srgb("#2A221E"), (0.01, 0.008, 0.01), paint=0.2)
    M["skin"] = toon("Crowd_Skin", PAL["skin"], (0.08, 0.05, 0.05), paint=0.2)
    M["guard_cloak"] = toon("Guard_Cloak", srgb("#4D2830"), (0.03, 0.012, 0.02), paint=0.25)
    return M


# ----------------------------------------------------------------------------- modular pieces
def wall_run(b, b_trim, axis, fixed, a0, a1, h, inward, thick=WALL_T, merlon=True):
    """Straight wall. axis='x' -> runs along x at y=fixed (inner face); inward=+1/-1 is the direction
    from the inner face into the courtyard. Adds corbelled walkway ledge + parapet with merlons."""
    mid = (a0 + a1) / 2
    L = a1 - a0
    c_off = -inward * thick / 2          # centre of wall behind the inner face

    def P(a, d, z):  # along, depth (towards courtyard), z
        return (a, fixed + d, z) if axis == "x" else (fixed + d, a, z)

    def S(sa, sd, sz):
        return (sa, sd, sz) if axis == "x" else (sd, sa, sz)

    b.box(P(mid, c_off, h / 2), S(L, thick, h))
    if not merlon:
        return
    # string course + corbels + parapet on the courtyard side
    ledge = 0.4
    b_trim.box(P(mid, inward * (ledge / 2 - 0.05), h + 0.15), S(L, ledge + 0.1, 0.3), bevel=0.04)
    n = int(L / 1.25)
    for i in range(n):
        a = a0 + (i + 0.5) * L / n
        b_trim.box(P(a, inward * 0.15, h - 0.3), S(0.32, 0.3, 0.45), bevel=0.03)
        b_trim.box(P(a, inward * 0.08, h - 0.65), S(0.26, 0.16, 0.3), bevel=0.02)
    par_t = 0.55
    b.box(P(mid, inward * (ledge - par_t / 2), h + 0.3 + 0.5), S(L, par_t, 1.0))
    m = int(L / 1.9)
    for i in range(m):
        a = a0 + (i + 0.5) * L / m
        b_trim.box(P(a, inward * (ledge - par_t / 2), h + 1.3 + 0.55), S(1.05, par_t + 0.04, 1.1), bevel=0.05)
        b_trim.box(P(a, inward * (ledge - par_t / 2), h + 1.3 + 1.14), S(1.15, par_t + 0.12, 0.1), bevel=0.02)


def tower(b, b_trim, b_dark, cx, cy, w, h, slits=True, belfry_face=None):
    """Square tower centred at (cx, cy), footprint w x w, top at h: plinth, corner quoins,
    corbel ring, crenellations, arrow slits."""
    b.box((cx, cy, h / 2), (w, w, h))
    b_trim.box((cx, cy, 0.5), (w + 0.4, w + 0.4, 1.0), bevel=0.06)          # plinth
    # quoins on the corners (alternating long/short blocks)
    z = 1.0
    k = 0
    while z < h - 0.6:
        bh = 0.62
        for sx in (-1, 1):
            for sy in (-1, 1):
                lx, ly = (0.95, 0.55) if k % 2 == 0 else (0.55, 0.95)
                b_trim.box((cx + sx * (w / 2 - lx / 2 + 0.06), cy + sy * (w / 2 - ly / 2 + 0.06), z + bh / 2),
                           (lx, ly, bh * 0.94), bevel=0.04)
        z += bh
        k += 1
    # corbel ring + overhanging crenellated top
    top_w = w + 1.0
    n = int(w / 0.9)
    for side in range(4):
        for i in range(n):
            a = -w / 2 + (i + 0.5) * w / n
            o = w / 2 + 0.22
            pos = [(cx + a, cy - o), (cx + o, cy + a), (cx + a, cy + o), (cx - o, cy + a)][side]
            b_trim.box((pos[0], pos[1], h - 0.35), (0.36, 0.36, 0.7), bevel=0.04)
    b_trim.box((cx, cy, h + 0.15), (top_w, top_w, 0.3), bevel=0.05)
    b.box((cx, cy, h + 0.3 + 0.55), (top_w - 0.1, top_w - 0.1, 1.1))
    m = max(3, int(top_w / 1.7))
    for side in range(4):
        for i in range(m):
            if i % 2:
                continue
            a = -top_w / 2 + (i + 0.5) * top_w / m
            o = top_w / 2 - 0.3
            pos = [(cx + a, cy - o), (cx + o, cy + a), (cx + a, cy + o), (cx - o, cy + a)][side]
            sz = (top_w / m, 0.65, 1.2) if side % 2 == 0 else (0.65, top_w / m, 1.2)
            b_trim.box((pos[0], pos[1], h + 1.4 + 0.6), sz, bevel=0.05)
    if slits:
        for zz in [h * f for f in (0.35, 0.55, 0.72)]:
            for side in range(4):
                o = w / 2 + 0.02
                pos = [(cx, cy - o), (cx + o, cy), (cx, cy + o), (cx - o, cy)][side]
                sz = (0.22, 0.06, 1.3) if side % 2 == 0 else (0.06, 0.22, 1.3)
                b_dark.box((pos[0], pos[1], zz), sz)
                fr = (0.6, 0.14, 1.7) if side % 2 == 0 else (0.14, 0.6, 1.7)
        

def build_walls(C, M):
    st, trim, dark = Batch(), Batch(), Batch()
    tw = Batch()
    # side walls (with ground arcades), north wall, south wall
    wall_run(st, trim, "y", X_W, Y_S, Y_N, H_SIDE, +1)
    wall_run(st, trim, "y", X_E, Y_S, Y_N, H_SIDE, -1)
    wall_run(st, trim, "x", Y_N, X_W - WALL_T, X_E + WALL_T, H_NORTH, -1)
    wall_run(st, trim, "x", Y_S, X_W - WALL_T, AISLE_X - GATE_W / 2 - 2.6, H_SOUTH, +1)
    wall_run(st, trim, "x", Y_S, AISLE_X + GATE_W / 2 + 2.6, X_E + WALL_T, H_SOUTH, +1)
    # arcades on the side walls (blind arches with dark recesses) + a base course
    for x, face in ((X_W, +1), (X_E, -1)):
        trim.box((x + face * 0.15, (Y_S + Y_N) / 2, 0.3), (0.3, Y_N - Y_S, 0.6), bevel=0.05)
        y = Y_S + 6.0
        while y < Y_N - 3.0:
            et.add_arch(trim, dark, (x, y, 0.0), 2.6, 2.8, axis="x", facing=face, depth=0.6, vous=0.5, n_vous=11)
            y += 4.6
    # north wall: base course, central doorway under the balcony, two side doors
    trim.box((AISLE_X, Y_N - 0.15, 0.3), (2 * HALF_W, 0.3, 0.6), bevel=0.05)
    et.add_arch(trim, dark, (AISLE_X, Y_N, 0.0), 3.4, 3.4, axis="y", facing=-1, depth=0.7, vous=0.6, n_vous=13)
    for dx in (-8.5, 8.5):
        et.add_arch(trim, dark, (AISLE_X + dx, Y_N, 0.0), 2.2, 2.4, axis="y", facing=-1, depth=0.5, vous=0.45, n_vous=9)
    # high windows on the north wall (either side of the balcony)
    for dx in (-10.5, -6.8, 6.8, 10.5):
        et.add_arch(trim, dark, (AISLE_X + dx, Y_N, 7.4), 1.1, 1.6, axis="y", facing=-1, depth=0.4, vous=0.3, n_vous=7, jamb=0.3)
    # big NW tower (with belfry + bell), lower NE tower
    tx, ty, tw_ = AISLE_X - 10.6, Y_N + 1.0, 7.0
    tower(tw, trim, dark, tx, ty, tw_, 38.0)
    # belfry opening facing the courtyard (south face)
    et.add_arch(trim, dark, (tx, ty - tw_ / 2, 31.0), 2.4, 2.4, axis="y", facing=-1, depth=0.5, vous=0.45, n_vous=9)
    ex, ey = X_E - 1.5, Y_N + 0.5
    tower(tw, trim, dark, ex, ey, 6.0, 24.0)
    # gatehouse: two towers flanking the gate + the gate arch
    for s in (-1, 1):
        tower(tw, trim, dark, AISLE_X + s * (GATE_W / 2 + 2.6), Y_S - 0.3, 5.2, 20.0)
    gx0, gx1 = AISLE_X - GATE_W / 2 - 0.1, AISLE_X + GATE_W / 2 + 0.1
    st.box((AISLE_X, Y_S - WALL_T / 2, GATE_SPRING + GATE_W / 2 + 0.6 + (H_SOUTH + 2 - GATE_SPRING - GATE_W / 2) / 2),
           (gx1 - gx0, WALL_T, H_SOUTH + 2 - GATE_SPRING - GATE_W / 2 + 1.2))
    # spandrels either side of the gate's round head (fill the corners above the springing)
    for s in (-1, 1):
        for k in range(8):
            a = math.pi / 2 * (k + 0.5) / 8
            r = GATE_W / 2
            xw = r - r * math.cos(a)
            z0 = GATE_SPRING + r * math.sin(a)
            st.box((AISLE_X + s * (r - xw / 2 + 0.05), Y_S - WALL_T / 2, (z0 + GATE_SPRING + r + 0.6) / 2),
                   (xw + 0.1, WALL_T, GATE_SPRING + r + 0.6 - z0))
    et.add_arch(trim, None, (AISLE_X, Y_S, 0.0), GATE_W, GATE_SPRING, axis="y", facing=+1, depth=0.8,
                vous=0.75, n_vous=15, jamb=0.6, recess=False)
    st.finish("Walls", M["stone"], C)
    tw.finish("Towers", M["stone_tower"], C)
    trim.finish("Stone_Trim", M["stone_trim"], C)
    dark.finish("Openings", M["opening"], C)
    return (tx, ty, tw_)


def build_bell(C, M, tx, ty, tw_):
    b = Batch()
    bz = 31.0 + 1.4
    by = ty - tw_ / 2 - 0.05
    b.cyl((tx, by, bz), 0.62, 1.1, r2=0.36, seg=16)
    b.cyl((tx, by, bz - 0.6), 0.7, 0.12, seg=16)
    b.cyl((tx, by, bz + 0.62), 0.18, 0.2, seg=10)
    g = b.finish("Royal_Bell", M["gold"], C, smooth=True)
    w = Batch()
    w.box((tx, by, bz + 0.8), (2.6, 0.2, 0.22), bevel=0.02)
    w.finish("Bell_Beam", M["wood_dark"], C)
    return g


def build_balcony(C, M):
    """Royal balcony on the north wall: slab on stepped corbels, balustrade, canopy cloth,
    drapes over the rail, a high-backed chair and the KING_MARK empty."""
    st, rail, dark = Batch(), Batch(), Batch()
    y0 = Y_N
    y1 = Y_N - BALCONY_D
    cx = AISLE_X
    W = BALCONY_W
    # slab + moulded edge
    st.box((cx, (y0 + y1) / 2, BALCONY_Z - 0.3), (W, BALCONY_D, 0.6), bevel=0.06)
    st.box((cx, (y0 + y1) / 2 - 0.05, BALCONY_Z - 0.68), (W - 0.3, BALCONY_D - 0.2, 0.16), bevel=0.03)
    # big stepped corbels under the slab
    for dx in (-W / 2 + 0.7, -W / 6, W / 6, W / 2 - 0.7):
        for k, (d, h) in enumerate(((BALCONY_D * 0.92, 0.6), (BALCONY_D * 0.7, 0.6), (BALCONY_D * 0.48, 0.6), (BALCONY_D * 0.26, 0.7))):
            st.box((cx + dx, y0 - d / 2, BALCONY_Z - 0.6 - 0.3 - k * 0.6), (0.7, d, h), bevel=0.05)
    # balustrade: plinth, balusters, handrail on front and both sides
    rz = BALCONY_Z
    H = 1.05

    def run(p0, p1, n):
        (xa, ya), (xb, yb) = p0, p1
        L = math.hypot(xb - xa, yb - ya)
        along_x = abs(xb - xa) > abs(yb - ya)
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        sz = lambda t, h: (L + 0.2, t, h) if along_x else (t, L + 0.2, h)
        rail.box((mx, my, rz + 0.1), sz(0.42, 0.2), bevel=0.03)
        rail.box((mx, my, rz + H - 0.05), sz(0.46, 0.16), bevel=0.04)
        rail.box((mx, my, rz + H - 0.16), sz(0.36, 0.08), bevel=0.02)
        for i in range(n):
            t = (i + 0.5) / n
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            rail.cyl((x, y, rz + 0.28), 0.07, 0.16, seg=8)
            rail.cyl((x, y, rz + 0.48), 0.11, 0.26, seg=8, r2=0.06)
            rail.sphere((x, y, rz + 0.66), 0.12, seg=8, rings=6)
            rail.cyl((x, y, rz + 0.8), 0.06, 0.22, seg=8, r2=0.09)
    run((cx - W / 2 + 0.2, y1 + 0.2), (cx + W / 2 - 0.2, y1 + 0.2), 26)
    run((cx - W / 2 + 0.2, y1 + 0.2), (cx - W / 2 + 0.2, y0 - 0.1), 7)
    run((cx + W / 2 - 0.2, y1 + 0.2), (cx + W / 2 - 0.2, y0 - 0.1), 7)
    # newel posts with finials
    for x in (cx - W / 2 + 0.2, cx - 1.6, cx + 1.6, cx + W / 2 - 0.2):
        rail.box((x, y1 + 0.2, rz + H / 2 + 0.05), (0.5, 0.5, H + 0.1), bevel=0.05)
        rail.sphere((x, y1 + 0.2, rz + H + 0.32), 0.2, scale=(1, 1, 1.3), seg=10, rings=6)
    # doorway into the king's hall behind the balcony (warm glow inside)
    warm = Batch()
    et.add_arch(rail, warm, (cx, y0, BALCONY_Z), 2.6, 2.6, axis="y", facing=-1, depth=0.6, vous=0.5, n_vous=11)
    # stone canopy / hood over the balcony on two big brackets
    st.box((cx, y0 - 1.0, BALCONY_Z + 5.0), (W + 0.6, 2.0, 0.45), bevel=0.06)
    st.box((cx, y0 - 0.9, BALCONY_Z + 5.35), (W + 0.2, 1.8, 0.25), bevel=0.04)
    for s in (-1, 1):
        for k in range(3):
            st.box((cx + s * (W / 2 - 0.1), y0 - 0.35 - k * 0.3, BALCONY_Z + 4.6 - k * 0.45), (0.5, 0.7 + k * 0.0, 0.45), bevel=0.04)
    st.finish("Balcony", M["stone_trim"], C)
    rail.finish("Balcony_Balustrade", M["stone_trim"], C)
    warm.finish("Balcony_Door", M["opening_warm"], C)
    # throne-like high-backed chair (place for the king)
    ch = Batch()
    ky = y0 - 1.3
    ch.box((cx, ky, BALCONY_Z + 0.25), (1.0, 0.9, 0.5), bevel=0.04)
    ch.box((cx, ky + 0.42, BALCONY_Z + 1.4), (1.1, 0.16, 2.3), bevel=0.04)
    for s in (-1, 1):
        ch.box((cx + s * 0.55, ky, BALCONY_Z + 0.75), (0.14, 0.9, 0.12), bevel=0.02)
        ch.sphere((cx + s * 0.55, ky + 0.42, BALCONY_Z + 2.62), 0.11, seg=8, rings=6)
    ch.finish("King_Chair", M["wood_dark"], C)
    cush = Batch()
    cush.box((cx, ky + 0.33, BALCONY_Z + 1.5), (0.8, 0.06, 1.5), bevel=0.03)
    cush.box((cx, ky - 0.02, BALCONY_Z + 0.53), (0.84, 0.76, 0.08), bevel=0.03)
    cush.finish("King_Chair_Cushion", M["drape"], C)
    king = bpy.data.objects.new("KING_MARK", None)
    king.empty_display_type = "ARROWS"
    king.location = (cx, y1 + 0.9, BALCONY_Z)
    king.rotation_euler = (0, 0, math.radians(180))   # faces south (towards the stations)
    C.objects.link(king)
    # cloth: drapes hanging over the balustrade + tall banners either side + canopy valance
    for i, dx in enumerate((-3.3, 0.0, 3.3)):
        et.cloth_banner(f"Balcony_Drape_{i}", C, M["drape"], (cx + dx, y1 - 0.02, BALCONY_Z + H + 0.02),
                        1.1 if dx else 1.5, 1.5 if dx else 2.1, facing="-y", sway=0.0, seed=i + 3)
    for s in (-1, 1):
        et.cloth_banner(f"Balcony_Banner_{'L' if s < 0 else 'R'}", C, M["banner"],
                        (cx + s * (W / 2 + 1.05), y0 - 0.25, H_NORTH - 0.4), 1.55, 11.5, facing="-y", sway=0.08, seed=s + 10)
    et.cloth_banner("Balcony_Valance", C, M["drape"], (cx, y0 - 2.0, BALCONY_Z + 4.8), W + 0.4, 0.8,
                    facing="-y", sway=0.0, seed=1, subdiv=(30, 3))
    return king


def build_wall_banners(C, M):
    """Banners down the side walls and on the towers (8 in total with the two balcony banners)."""
    out = []
    ys = (-22.0, -4.0)
    for side, x in (("W", X_W + 0.08), ("E", X_E - 0.08)):
        for i, y in enumerate(ys):
            out.append(et.cloth_banner(f"Banner_{side}{i}", C, M["banner"], (x, y, H_SIDE - 0.2), 1.7, 8.6,
                                       facing="x" if side == "W" else "-x", seed=i * 3 + (side == "E")))
    # on the big tower and the gatehouse inner faces
    out.append(et.cloth_banner("Banner_Tower", C, M["banner"], (AISLE_X - 10.6, Y_N + 1.0 - 3.55, 22.0), 2.0, 12.0, seed=21))
    out.append(et.cloth_banner("Banner_Gate", C, M["banner"], (AISLE_X, Y_S + 0.1, H_SOUTH + 1.2), 2.2, 3.2, facing="y", seed=5))
    return out


def station(b_wood, b_dark, b_block, b_saw, x, y, hero=False, rnd=None):
    """Execution station: plank platform on posts, skirt boards, steps on the south side, block, sawdust."""
    w, d, h = 3.4, 3.0, 0.75
    b_wood.box((x, y, h - 0.06), (w, d, 0.12))                         # deck (planks painted on)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b_dark.box((x + sx * (w / 2 - 0.1), y + sy * (d / 2 - 0.1), (h - 0.12) / 2), (0.22, 0.22, h - 0.12))
    b_dark.box((x, y - d / 2 + 0.03, (h - 0.12) / 2 + 0.05), (w - 0.1, 0.06, h - 0.22))    # skirts
    b_dark.box((x, y + d / 2 - 0.03, (h - 0.12) / 2 + 0.05), (w - 0.1, 0.06, h - 0.22))
    for sx in (-1, 1):
        b_dark.box((x + sx * (w / 2 - 0.03), y, (h - 0.12) / 2 + 0.05), (0.06, d - 0.1, h - 0.22))
    # steps (south side, towards the crowd)
    for k in range(2):
        sh = h * (k + 1) / 3
        b_wood.box((x + 0.6, y - d / 2 - 0.3 - (1 - k) * 0.32, sh - 0.05), (1.2, 0.34, 0.1))
        b_dark.box((x + 0.6, y - d / 2 - 0.3 - (1 - k) * 0.32, (sh - 0.1) / 2), (1.1, 0.3, sh - 0.1))
    # the block (with a notch) slightly off centre
    bx, by = x - 0.15, y + 0.2
    b_block.box((bx, by, h + 0.22), (0.75, 0.5, 0.44), rot=(0, 0, rnd.uniform(-6, 6)), bevel=0.05)
    # sawdust: irregular low mounds around the block
    for i in range(9):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.0, 0.85)
        s = rnd.uniform(0.25, 0.55)
        b_saw.sphere((bx + math.cos(a) * r, by + math.sin(a) * r * 0.8, h + 0.0), s, scale=(1.0, rnd.uniform(0.6, 1.0), 0.06),
                     seg=10, rings=4)


def build_stations(C, M):
    rnd = random.Random(7)
    bw, bd, bb, bs = Batch(), Batch(), Batch(), Batch()
    for i, x in enumerate(STATIONS_X):
        station(bw, bd, bb, bs, x, 0.0, hero=(i == 2), rnd=rnd)
    bw.finish("Station_Decks", M["wood"], C)
    bd.finish("Station_Frames", M["wood_dark"], C)
    bb.finish("Station_Blocks", M["block"], C)
    bs.finish("Station_Sawdust", M["sawdust"], C, smooth=True)
    hero = bpy.data.objects.new("HERO_STATION", None)
    hero.empty_display_type = "PLAIN_AXES"
    hero.location = (STATIONS_X[2], 0.0, 0.75)
    C.objects.link(hero)
    return hero


def build_barriers(C, M):
    """Post-and-rail crowd barriers both sides of the aisle + across the front of the crowd."""
    b = Batch()
    rnd = random.Random(3)

    def fence(p0, p1, step=2.4):
        (xa, ya), (xb, yb) = p0, p1
        L = math.hypot(xb - xa, yb - ya)
        n = max(1, int(L / step))
        ang = math.degrees(math.atan2(yb - ya, xb - xa))
        for i in range(n + 1):
            t = i / n
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            b.box((x, y, 0.58), (0.16, 0.16, 1.16), rot=(0, 0, rnd.uniform(-4, 4)), bevel=0.02)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            xm, ym = xa + (xb - xa) * (t0 + t1) / 2, ya + (yb - ya) * (t0 + t1) / 2
            seg = L / n + 0.15
            for z in (1.0, 0.55):
                b.box((xm, ym, z + rnd.uniform(-0.03, 0.03)), (seg, 0.08, 0.13),
                      rot=(rnd.uniform(-1.5, 1.5), 0, ang), bevel=0.015)
    y_front, y_back = -3.6, -30.5
    for s in (-1, 1):
        fence((AISLE_X + s * BARRIER_HALF, y_front), (AISLE_X + s * BARRIER_HALF, y_back))
    fence((X_W + 0.6, y_front), (AISLE_X - BARRIER_HALF, y_front))
    fence((AISLE_X + BARRIER_HALF, y_front), (X_E - 0.6, y_front))
    return b.finish("Crowd_Barriers", M["wood"], C)


def build_gates(C, M):
    """Huge two-leaf plank gates in the south gatehouse arch (slightly ajar -> hinge empties for animation)."""
    out = []
    r = GATE_W / 2
    for s in (-1, 1):
        piv = bpy.data.objects.new(f"Gate_Hinge_{'L' if s < 0 else 'R'}", None)
        piv.location = (AISLE_X + s * r, Y_S - 0.45, 0.0)
        C.objects.link(piv)
        wb, ib = Batch(), Batch()
        n = 7
        for i in range(n):
            u0 = (i / n) * r
            u1 = ((i + 1) / n) * r
            uc = (u0 + u1) / 2
            dist = r - uc                        # distance from the arch centre line
            top = GATE_SPRING + math.sqrt(max(0.0, r * r - dist * dist)) - 0.08
            lx = -s * uc
            wb.box((lx, 0, top / 2), (r / n - 0.02, 0.22, top))
        for z in (1.2, 3.4, 5.6, 7.6):
            ib.box((-s * r / 2, -0.15, z), (r - 0.15, 0.06, 0.22), bevel=0.01)
            for k in range(7):
                ib.sphere((-s * (0.25 + k * (r - 0.5) / 6), -0.19, z), 0.05, seg=6, rings=4)
        # diagonal brace (Z-brace look) on the courtyard face
        ib.box((-s * 0.12, -0.16, 3.0), (0.1, 0.08, 1.2), bevel=0.01)              # ring bolt plate
        o1 = wb.finish(f"Gate_Leaf_{'L' if s < 0 else 'R'}", M["wood_v"], C)
        o2 = ib.finish(f"Gate_Iron_{'L' if s < 0 else 'R'}", M["iron"], C)
        for o in (o1, o2):
            o.parent = piv
        piv.rotation_euler = (0, 0, math.radians(-s * 4))      # a crack of fog light between the leaves
        out.append(piv)
    # beyond the gate: foggy outside (a pale card) so an opening reads
    return out


def build_ground(C, Ca, M):
    me = bpy.data.meshes.new("Ground")
    s = 90
    me.from_pydata([(-s, -s - 20, 0), (s, -s - 20, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(M["ground"])
    o = bpy.data.objects.new("Cobbles_Ground", me)
    Ca.objects.link(o)
    # gutter channel down the aisle + kerb stones line
    g = Batch()
    for s_ in (-1, 1):
        g.box((AISLE_X + s_ * 3.4, (Y_S + Y_N) / 2 - 3, 0.04), (0.35, Y_N - Y_S - 6, 0.08), bevel=0.02)
    g.finish("Kerbs", M["stone_trim"], C)
    return o


def build_torches(C, Cl, M):
    """Wall torches (iron bracket + wooden stick + flame) and pedestal braziers, each with a warm point light."""
    iron, wood, fl, core, emb = Batch(), Batch(), Batch(), Batch(), Batch()
    lights = []
    seed = 0

    def flame(x, y, z, s=1.0):
        fl.cyl((x, y, z + 0.22 * s), 0.13 * s, 0.5 * s, r2=0.0, seg=7)
        fl.cyl((x + 0.04 * s, y, z + 0.38 * s), 0.07 * s, 0.32 * s, r2=0.0, seg=6, rot=(0, 12, 0))
        core.cyl((x, y, z + 0.14 * s), 0.07 * s, 0.25 * s, r2=0.0, seg=6)

    def wall_torch(x, y, z, nx, ny):
        nonlocal seed
        iron.box((x, y, z - 0.25), (0.16 if nx == 0 else 0.06, 0.06 if nx == 0 else 0.16, 0.3))
        ox, oy = x + nx * 0.28, y + ny * 0.28
        iron.box(((x + ox) / 2, (y + oy) / 2, z - 0.2), (abs(nx) * 0.3 + 0.05, abs(ny) * 0.3 + 0.05, 0.05))
        iron.cyl((ox, oy, z - 0.05), 0.09, 0.12, seg=8)
        wood.cyl((ox, oy, z - 0.25), 0.045, 0.7, rot=(ny * 12, -nx * 12, 0), seg=6)
        flame(ox, oy, z + 0.02)
        lights.append(et.flicker_light(f"TorchLight_{seed:02d}", Cl, (ox + nx * 0.15, oy + ny * 0.15, z + 0.35),
                                       650, seed=seed, shadow=False))
        seed += 1

    def brazier(x, y, h=1.1, s=1.0):
        nonlocal seed
        for k in range(3):
            a = k * math.tau / 3
            iron.cyl((x + math.cos(a) * 0.25 * s, y + math.sin(a) * 0.25 * s, h / 2), 0.035, h, seg=6,
                     rot=(math.degrees(math.sin(a)) * -0.2, math.degrees(math.cos(a)) * 0.2, 0))
        iron.cyl((x, y, h + 0.12 * s), 0.42 * s, 0.3 * s, r2=0.28 * s, seg=12)
        iron.cyl((x, y, h + 0.29 * s), 0.46 * s, 0.05 * s, seg=12)
        emb.cyl((x, y, h + 0.27 * s), 0.38 * s, 0.04, seg=12)
        for k in range(4):
            a = k * 1.7
            flame(x + math.cos(a) * 0.15 * s, y + math.sin(a) * 0.15 * s, h + 0.25 * s, s=1.5 * s)
        lights.append(et.flicker_light(f"BrazierLight_{seed:02d}", Cl, (x, y, h + 0.9 * s), 1400 * s, seed=seed,
                                       radius=0.3))
        seed += 1

    # side walls: between the arcade arches
    y = Y_S + 6.0 + 2.3
    while y < Y_N - 3.0:
        if int((y - Y_S) / 4.6) % 2 == 0:
            wall_torch(X_W + 0.05, y, 3.2, 1, 0)
            wall_torch(X_E - 0.05, y, 3.2, -1, 0)
        y += 4.6
    # gate towers (courtyard faces) and the north wall either side of the doorway
    for s in (-1, 1):
        wall_torch(AISLE_X + s * (GATE_W / 2 + 2.6), Y_S + 2.32, 3.6, 0, 1)
        wall_torch(AISLE_X + s * 3.2, Y_N - 0.05, 3.2, 0, -1)
    # braziers between the stations and at the ends of the row
    for x in (STATIONS_X[0] - 2.6, (STATIONS_X[1] + STATIONS_X[2]) / 2, (STATIONS_X[3] + STATIONS_X[4]) / 2,
              STATIONS_X[-1] + 2.6):
        brazier(x, 1.6)
    iron.finish("Torch_Iron", M["iron"], C)
    wood.finish("Torch_Wood", M["wood_dark"], C)
    f1 = fl.finish("Torch_Flames", M["flame"], C)
    f2 = core.finish("Torch_FlameCores", M["flame_core"], C)
    e = emb.finish("Brazier_Embers", M["ember"], C)
    return lights, (f1, f2, e)


def build_background(C, Ca, M):
    """Keep and roofs beyond the north wall, rooftops beyond the side walls (low detail, fogged)."""
    b, r = Batch(), Batch()
    rnd = random.Random(11)
    blocks = [(AISLE_X + 1.0, Y_N + 9, 16, 9, 24), (AISLE_X + 12, Y_N + 14, 9, 8, 27), (AISLE_X - 8, Y_N + 16, 9, 7, 19),
              (X_W - 9, -6, 8, 12, 15), (X_E + 9, -12, 9, 14, 17), (X_E + 16, 8, 7, 8, 21), (X_W - 8, -24, 9, 10, 13)]
    for (x, y, w, d, h) in blocks:
        b.box((x, y, h / 2), (w, d, h))
        # pitched roof
        rh = min(w, d) * 0.55
        r.poly([(x - w / 2 - 0.4, y - d / 2 - 0.4), (x + w / 2 + 0.4, y - d / 2 - 0.4), (x + w / 2 + 0.4, y + d / 2 + 0.4),
                (x - w / 2 - 0.4, y + d / 2 + 0.4)], h, h + 0.3)
        if w > d:
            pts = [(x - w / 2 - 0.4, y - d / 2 - 0.4, h + 0.3), (x + w / 2 + 0.4, y - d / 2 - 0.4, h + 0.3),
                   (x + w / 2 + 0.4, y, h + rh), (x - w / 2 - 0.4, y, h + rh)]
            pts2 = [(x - w / 2 - 0.4, y + d / 2 + 0.4, h + 0.3), (x - w / 2 - 0.4, y, h + rh), (x + w / 2 + 0.4, y, h + rh),
                    (x + w / 2 + 0.4, y + d / 2 + 0.4, h + 0.3)]
        else:
            pts = [(x - w / 2 - 0.4, y - d / 2 - 0.4, h + 0.3), (x, y - d / 2 - 0.4, h + rh), (x, y + d / 2 + 0.4, h + rh),
                   (x - w / 2 - 0.4, y + d / 2 + 0.4, h + 0.3)]
            pts2 = [(x + w / 2 + 0.4, y - d / 2 - 0.4, h + 0.3), (x + w / 2 + 0.4, y + d / 2 + 0.4, h + 0.3),
                    (x, y + d / 2 + 0.4, h + rh), (x, y - d / 2 - 0.4, h + rh)]
        r.quad(*pts)
        r.quad(*pts2)
    # a slim conical-roofed turret on the keep for the skyline
    tx, ty = AISLE_X + 12, Y_N + 14
    b.cyl((tx - 3.5, ty - 3.0, 31), 1.6, 8, seg=12)
    r.cyl((tx - 3.5, ty - 3.0, 37.5), 2.1, 5, r2=0.0, seg=12)
    b.finish("BG_Buildings", M["bg_stone"], C)
    r.finish("BG_Roofs", M["slate"], C)


def build_proxies(Cp, M):
    """Scale stand-ins: crowd behind the barriers (varied hooded / bare-headed figures facing the
    stations), guards along the aisle and under the balcony. Replace with real extras later."""
    rnd = random.Random(5)
    bodies = [Batch() for _ in range(4)]
    heads, hair = Batch(), Batch()
    guards, gmetal = Batch(), Batch()

    def person(x, y, h):
        b = bodies[rnd.randrange(4)]
        sw = rnd.uniform(0.85, 1.2)                      # build
        yaw = rnd.uniform(-25, 25)
        lean = (rnd.uniform(-4, 4), rnd.uniform(-4, 4), 0)
        fy = math.cos(math.radians(yaw)) * 0.1           # faces north (towards the stations)
        fx = -math.sin(math.radians(yaw)) * 0.1
        # legs / skirt of the coat, torso, shoulders, neck
        b.cyl((x, y, h * 0.25), 0.25 * sw, h * 0.5, r2=0.21 * sw, seg=8, rot=lean)
        b.cyl((x, y, h * 0.6), 0.21 * sw, h * 0.32, r2=0.23 * sw, seg=8, rot=lean)
        b.sphere((x, y, h * 0.79), 0.2, scale=(1.25 * sw, 0.75 * sw, 0.45), seg=10, rings=5)
        kind = rnd.random()
        hz = h * 0.9
        if kind < 0.45:                                   # hood up
            b.sphere((x, y - fy * 0.1, hz + 0.01), 0.14, scale=(1.0, 1.1, 1.2), seg=8, rings=5)
            b.cyl((x - fx * 0.2, y - fy * 0.4, h * 0.72), 0.05, 0.3, r2=0.12, seg=6)   # hood drape down the back
            heads.sphere((x + fx * 0.5, y + fy * 0.5, hz - 0.01), 0.075, scale=(0.9, 0.8, 1.1), seg=6, rings=4)
        else:                                             # bare head with hair, some with caps
            heads.sphere((x, y, hz), 0.105, scale=(0.9, 0.95, 1.15), seg=8, rings=5)
            hair.sphere((x - fx * 0.15, y - fy * 0.15, hz + 0.035), 0.108, scale=(0.95, 1.0, 0.9), seg=8, rings=5)
            if kind > 0.85:
                b.cyl((x, y, hz + 0.1), 0.13, 0.08, seg=8)
        if rnd.random() < 0.3:                            # a shawl / cape layer
            b.cyl((x, y, h * 0.66), 0.27 * sw, h * 0.22, r2=0.2 * sw, seg=8, rot=lean)

    for s in (-1, 1):
        x0 = AISLE_X + s * (BARRIER_HALF + 0.55)
        x1 = X_W + 1.6 if s < 0 else X_E - 1.6
        for i in range(80):
            x = x0 + (x1 - x0) * rnd.random() ** 1.4     # denser near the aisle
            y = rnd.uniform(-29.5, -4.3)
            h = rnd.uniform(1.25, 1.45) if rnd.random() < 0.12 else rnd.uniform(1.58, 1.86)
            person(x, y, h)
    # guards: along the aisle, at the stations, under the balcony
    spots = [(AISLE_X + s * (BARRIER_HALF - 0.4), y + (s > 0) * 4.5) for s in (-1, 1) for y in (-10, -19, -28)]
    spots += [(AISLE_X + s * 5.5, Y_N - 4.6) for s in (-1, 1)] + [(AISLE_X + s * 2.0, Y_N - 0.9) for s in (-1, 1)]
    for (x, y) in spots:
        guards.cyl((x, y, 0.9), 0.27, 1.8 * 0.95, r2=0.2, seg=8)
        heads.sphere((x, y, 1.72), 0.12, seg=8, rings=5)
        gmetal.sphere((x, y, 1.8), 0.15, scale=(1, 1, 0.8), seg=8, rings=5)
        gmetal.cyl((x, y, 1.73), 0.2, 0.03, seg=10)
        gmetal.cyl((x + 0.3, y, 1.3), 0.02, 2.6, seg=5)
        gmetal.cyl((x + 0.3, y, 2.7), 0.05, 0.3, r2=0.0, seg=5)
        gmetal.box((x, y - 0.02, 1.35), (0.5, 0.42, 0.5), bevel=0.05)
    for i, k in enumerate(("crowd", "crowd2", "crowd3", "crowd4")):
        bodies[i].finish(f"Proxy_Crowd_{'ABCD'[i]}", M[k], Cp)
    heads.finish("Proxy_Heads", M["skin"], Cp, smooth=True)
    hair.finish("Proxy_Hair", M["hair"], Cp, smooth=True)
    guards.finish("Proxy_Guards", M["guard_cloak"], Cp)
    gmetal.finish("Proxy_Guard_Steel", M["iron"], Cp)


def build_atmosphere(Ca, M):
    """Layered fog cards (thicker low, softer high), a dense outside fog behind the gate,
    a tall haze card between the walls and the background, and light rain streaks."""
    fogc = (0.44, 0.50, 0.58)
    cards = [  # (y, z_bottom, width, height, alpha)
        (11.5, -0.2, 60, 5.0, 0.18), (5.0, -0.2, 60, 3.0, 0.10), (-6.0, -0.2, 60, 4.0, 0.12),
        (-14.0, -0.2, 60, 5.0, 0.22), (-22.0, -0.2, 60, 6.0, 0.25), (-30.0, -0.2, 60, 7.0, 0.30),
        (Y_N + 7.0, -1.0, 90, 46.0, 0.40), (Y_N + 20.0, -1.0, 120, 50.0, 0.55),
        (Y_S - 3.0, -0.5, 30, 20.0, 0.85),
    ]
    for i, (y, z0, w, h, a) in enumerate(cards):
        m = et.fog_mat(f"Fog_{i}", fogc if y < Y_N + 1 else (0.58, 0.63, 0.70), a)
        et.uv_plane(f"Fog_Card_{i}", Ca, m, (AISLE_X, y, z0 + h / 2), (w, h), rot=(90, 0, 0))
    # side haze cards beyond the east/west walls (rooftops recede)
    for s in (-1, 1):
        m = et.fog_mat(f"Fog_Side_{s}", (0.58, 0.63, 0.70), 0.5)
        et.uv_plane(f"Fog_Side_{'W' if s < 0 else 'E'}", Ca, m, (AISLE_X + s * (HALF_W + 4.5), -10, 12), (70, 30), rot=(90, 0, 90))
    # rain: thin crossed streak quads, denser around the three camera set-ups
    rnd = random.Random(2)
    b = Batch()

    def streak(x, y, z, L, w=0.012):
        tilt = 0.12
        for ang in (0.0, math.pi / 2):
            dx, dy = math.cos(ang) * w, math.sin(ang) * w
            top = (x + tilt * L * 0.3, y, z + L / 2)
            bot = (x - tilt * L * 0.3, y, z - L / 2)
            b.quad((bot[0] - dx, bot[1] - dy, bot[2]), (bot[0] + dx, bot[1] + dy, bot[2]),
                   (top[0] + dx, top[1] + dy, top[2]), (top[0] - dx, top[1] - dy, top[2]))

    for _ in range(1400):
        streak(rnd.uniform(X_W, X_E), rnd.uniform(Y_S, Y_N), rnd.uniform(0.3, 14), rnd.uniform(0.4, 0.8), w=0.01)
    from mathutils import Vector
    for lens, loc, look in CAM_SPECS.values():
        fwd = (Vector(look) - Vector(loc)).normalized()
        side = fwd.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(fwd)
        half = 18.0 / lens                                # tan(half vertical fov), portrait
        for _ in range(220):
            d = rnd.uniform(3.0, 16)
            p = Vector(loc) + fwd * d + side * rnd.uniform(-0.6, 0.6) * half * d + up * rnd.uniform(-1, 1) * half * d
            streak(p.x, p.y, max(0.2, p.z), rnd.uniform(0.15, 0.35) * (0.6 + d / 14), w=0.0035 + d * 0.0005)
    rain = b.finish("Rain_Streaks", et.alpha_flat("Rain", (0.66, 0.72, 0.80), 0.08, strength=1.0), Ca)
    me = rain.data
    uv = me.uv_layers.new()
    for p in me.polygons:
        for k, li in enumerate(p.loop_indices):
            uv.data[li].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[k % 4]
    # rain moves down over time (loops every 12 frames)
    rain.location.z = 0
    rain.keyframe_insert("location", index=2, frame=1)
    rain.location.z = -6.0
    rain.keyframe_insert("location", index=2, frame=13)
    for fc in et.fcurves_of(rain):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.modifiers.new("CYCLES")
    rain.location.z = 0
    return rain


def build_world(sc):
    """Cold overcast morning sky: pale grey-blue horizon, darker slate zenith, soft cloud masses."""
    w = bpy.data.worlds.new("Courtyard_Overcast")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new("ShaderNodeOutputWorld")
    bg = n.new("ShaderNodeBackground")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Generated"], sep.inputs[0])
    norm = n.new("ShaderNodeVectorMath")
    norm.operation = "NORMALIZE"
    l.new(tc.outputs["Generated"], norm.inputs[0])
    sz = n.new("ShaderNodeSeparateXYZ")
    l.new(norm.outputs[0], sz.inputs[0])
    ramp = n.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.50, 0.55, 0.62, 1)
    cr.elements[1].position = 0.6
    cr.elements[1].color = (0.13, 0.17, 0.23, 1)
    e = cr.elements.new(0.18)
    e.color = (0.36, 0.42, 0.50, 1)
    l.new(sz.outputs["Z"], ramp.inputs[0])
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 4.0)
    l.new(norm.outputs[0], mp.inputs["Vector"])
    cn = n.new("ShaderNodeTexNoise")
    cn.inputs["Scale"].default_value = 2.2
    cn.inputs["Detail"].default_value = 5.0
    cn.inputs["Roughness"].default_value = 0.55
    l.new(mp.outputs[0], cn.inputs["Vector"])
    cramp = n.new("ShaderNodeValToRGB")
    cramp.color_ramp.elements[0].position = 0.42
    cramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1)
    cramp.color_ramp.elements[1].position = 0.68
    cramp.color_ramp.elements[1].color = (0.62, 0.66, 0.74, 1)
    l.new(cn.outputs["Fac"], cramp.inputs[0])
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    l.new(ramp.outputs["Color"], mx.inputs["A"])
    l.new(cramp.outputs["Color"], mx.inputs["B"])
    l.new(mx.outputs["Result"], bg.inputs["Color"])
    lp = n.new("ShaderNodeLightPath")
    st = n.new("ShaderNodeMapRange")
    st.inputs["To Min"].default_value = 0.22
    st.inputs["To Max"].default_value = 1.0
    l.new(lp.outputs["Is Camera Ray"], st.inputs["Value"])
    l.new(st.outputs["Result"], bg.inputs["Strength"])
    l.new(bg.outputs[0], out.inputs[0])
    return w


def build_key(Cl):
    """Cold blue-grey overcast key (soft sun) + faint cool bounce from the opposite side."""
    sd = bpy.data.lights.new("Key_Overcast", "SUN")
    sd.energy = 1.1
    sd.color = (0.62, 0.72, 0.92)
    sd.angle = math.radians(25)
    k = bpy.data.objects.new("Key_Overcast", sd)
    Cl.objects.link(k)
    k.rotation_euler = (math.radians(48), 0, math.radians(-150))
    fd = bpy.data.lights.new("Fill_Bounce", "SUN")
    fd.energy = 0.3
    fd.color = (0.55, 0.62, 0.75)
    fd.angle = math.radians(40)
    try:
        fd.use_shadow = False
    except Exception:
        pass
    f = bpy.data.objects.new("Fill_Bounce", fd)
    Cl.objects.link(f)
    f.rotation_euler = (math.radians(65), 0, math.radians(30))
    return k, f


# Test cameras for the 9:16 reel (1080x1920). Sensor fit AUTO -> the 36 mm sensor spans the frame height.
CAM_SPECS = {
    # behind the crowd near the gates, looking north: crowd at the bottom, balcony mid, tower + sky on top
    "CAM_Establish_24": (24, (AISLE_X - 1.0, Y_S + 5.0, 3.6), (AISLE_X - 2.6, Y_N, 11.5)),
    # behind the hero block at a standing eye line, looking south: deck + block low, aisle, gatehouse above
    "CAM_Hero_50": (50, (STATIONS_X[2] + 0.6, 6.0, 2.3), (AISLE_X - 0.6, Y_S, 4.2)),
    # low in the aisle, looking up at the balcony with the great tower climbing out of frame top
    "CAM_LowBalcony_35": (35, (AISLE_X - 1.2, -8.0, 0.4), (AISLE_X - 4.2, Y_N, 16.0)),
}


def build_cameras(Cc):
    return {n: et.camera(n, Cc, lens, loc, look) for n, (lens, loc, look) in CAM_SPECS.items()}


def setup_eevee(sc):
    ee = sc.eevee
    for attr, v in (("use_raytracing", True), ("ray_tracing_method", "SCREEN"), ("use_shadows", True),
                    ("use_gtao", True), ("use_volumetric_shadows", False)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, v)
            except Exception:
                pass
    ro = getattr(ee, "ray_tracing_options", None)
    if ro is not None:
        for attr, v in (("resolution_scale", "2"), ("use_denoise", True), ("screen_trace_quality", 0.25)):
            if hasattr(ro, attr):
                try:
                    setattr(ro, attr, v)
                except Exception:
                    pass


def build(sc=None, proxies=True, rain=True):
    """Build the courtyard into scene `sc`. Returns a dict of key objects."""
    sc = sc or bpy.context.scene
    root = et.collection("COURTYARD", sc.collection)
    C = et.collection("COURTYARD_Architecture", root)
    Ca = et.collection("COURTYARD_Atmos", root)
    Cl = et.collection("COURTYARD_Lights", root)
    Cc = et.collection("COURTYARD_Cams", root)
    Cp = et.collection("COURTYARD_Proxies", root)
    M = _mats()
    build_world(sc)
    tx, ty, tw_ = build_walls(C, M)
    build_bell(C, M, tx, ty, tw_)
    king = build_balcony(C, M)
    build_wall_banners(C, M)
    hero = build_stations(C, M)
    build_barriers(C, M)
    gates = build_gates(C, M)
    build_ground(C, Ca, M)
    lights, flames = build_torches(C, Cl, M)
    build_background(C, Ca, M)
    if proxies:
        build_proxies(Cp, M)
    if rain:
        build_atmosphere(Ca, M)
    key = build_key(Cl)
    cams = build_cameras(Cc)
    # flames/fog/rain/ground cards carry no ink lines (setup_look reuses this lineset)
    for o in flames:
        o.users_collection[0].objects.unlink(o)
        Ca.objects.link(o)
    et.ink_exclude_setup(sc, Ca)
    setup_eevee(sc)
    sc.camera = cams["CAM_Establish_24"]
    return {"cams": cams, "king": king, "hero": hero, "gates": gates, "lights": lights, "key": key}


if __name__ == "__main__":
    build(bpy.context.scene)
