"""VEYR - THE MONSTER BEYOND THE WALL : walled town set for scenes 01-03 (shots 010-200 of 01_Preproduction/shotlist.py).

Imperial outer wall (40 m, director 2026-12-20; master plan's 80 m was provisional) with the great gatehouse, the
public square, the sentencing dais + ceremonial bell, the lower street Rowan runs in on, the stable/supply yard
(scene 03) and the road + forest beyond the gate. Characters from 02_Characters/final at true scale (Rowan 1.50 m).

    blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/03_Sets/town_gate.py -- [render 010,050|all] [--pct 100]
            [--samples 64] [--nosave] [--nochars]
Output: 03_Sets/town_gate.blend (gitignored), review/sets/town_gate_<shot>.png

World axes: +Y = north (out through the gate, into the forest), +X = east, z up, metres.
  wall city face y=0, thickness 10; gatehouse x +-24, y -12..12; passage 11 m wide, crown 18 m; gate leaves 17 m.
  square x -50..50, y -12..-102; sentencing dais (-16,-22); barrier y=-30; Rowan's street x=-10 runs south from y=-104.
  stable/supply yard x 64..108, y -4..-78 through the archway at (52,-40).
Each camera renders at its own frame (shot order) so per-shot props (Rowan, wagons, loaf, gate angle) are keyed by
frame: objects carry a "shots" list and get hide_render keys.
"""
import os, sys, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import setkit as K
from setkit import Batch, Bank, R, srgb

FILM = K.FILM
OUT = os.path.join(FILM, "review", "sets")
rnd = random.Random(4)

WALL_H = 40.0
WALL_T = 10.0
GF = 4.2       # ground floor
FH = 3.3       # upper floor

SHOT_IDS = ["010", "020", "030", "040", "050", "060", "070", "080", "090", "100", "110", "120", "130",
            "140", "150", "160", "170", "180", "190", "200"]
FRAME = {s: i + 1 for i, s in enumerate(SHOT_IDS)}


# ============================================================ townhouse
SHUTTERS = ["shutter_teal", "shutter_ochre", "shutter_red", "shutter_blue"]
WALLS = ["plaster", "plaster2", "plaster3", "ashlar", "plaster", "ashlar"]


def window(B, u, z, ww, wh, shutter, kind, depth_wall=0.55):
    """real recessed window: reveal, interior box behind, sill, lintel w/ keystone, frame, mullions or open shutters.
    facade plane y=0 (outside -y)."""
    t = depth_wall
    # interior room box behind the opening (dark), with a warm one now and then
    room = "interior_warm" if kind == "lit" else "interior"
    B[room].box2((u - ww / 2 - 0.4, t + 1.6, z - 0.3), (u + ww / 2 + 0.4, t + 1.7, z + wh + 0.3))
    B["interior"].box2((u - ww / 2 - 0.4, t, z - 0.35), (u + ww / 2 + 0.4, t + 1.7, z - 0.3))          # room floor
    B["interior"].box2((u - ww / 2 - 0.4, t, z + wh + 0.3), (u + ww / 2 + 0.4, t + 1.7, z + wh + 0.36))  # ceiling
    # sill + lintel + surround
    B["trim"].box2((u - ww / 2 - 0.14, -0.14, z - 0.16), (u + ww / 2 + 0.14, 0.25, z - 0.02))
    B["trim"].box2((u - ww / 2 - 0.18, -0.08, z + wh), (u + ww / 2 + 0.18, 0.1, z + wh + 0.28))
    B["trim"].box((u, -0.11, z + wh + 0.16), (0.3, 0.12, 0.42))
    for s in (-1, 1):
        B["trim"].box2((u + s * ww / 2, -0.05, z), (u + s * (ww / 2 + 0.13), 0.08, z + wh))
    # window frame + glazing at mid-reveal
    if kind in ("glass", "lit", "curtain"):
        y = t * 0.55
        B["timber"].box2((u - ww / 2, y - 0.04, z), (u + ww / 2, y + 0.04, z + 0.07))
        B["timber"].box2((u - ww / 2, y - 0.04, z + wh - 0.07), (u + ww / 2, y + 0.04, z + wh))
        for s in (-1, 1): B["timber"].box2((u + s * ww / 2 - 0.035 * s, y - 0.04, z), (u + s * ww / 2, y + 0.04, z + wh))
        B["timber"].box2((u - 0.025, y - 0.03, z), (u + 0.025, y + 0.03, z + wh))
        for k in (1, 2):
            zz = z + wh * k / 3; B["timber"].box2((u - ww / 2, y - 0.03, zz - 0.02), (u + ww / 2, y + 0.03, zz + 0.02))
        B["glass"].box2((u - ww / 2, y + 0.01, z), (u + ww / 2, y + 0.015, z + wh))
        if kind == "curtain":
            B["fabric_cream"].box2((u - ww / 2 + 0.05, y + 0.12, z + 0.2), (u - 0.05, y + 0.16, z + wh - 0.05))
    # shutters: open against the wall (most), or closed
    if kind == "closed":
        for s in (-1, 1):
            B[shutter].box2((u if s > 0 else u - ww / 2, 0.05, z + 0.02), (u + ww / 2 if s > 0 else u, 0.12, z + wh - 0.02))
            for zz in (0.25, 0.75): B["iron"].box2((u - ww / 2 + 0.05, 0.02, z + wh * zz), (u + ww / 2 - 0.05, 0.05, z + wh * zz + 0.04))
    elif shutter:
        for s in (-1, 1):
            x0 = u + s * (ww / 2 + 0.16); x1 = x0 + s * ww / 2
            B[shutter].box2((min(x0, x1), -0.13, z + 0.02), (max(x0, x1), -0.06, z + wh - 0.02))
            for zz in (0.12, 0.5, 0.88): B[shutter].box2((min(x0, x1) + 0.03, -0.16, z + wh * zz - 0.03), (max(x0, x1) - 0.03, -0.13, z + wh * zz + 0.03))


def facade_band(B, mat, u0, u1, z0, z1, openings, t):
    """wall slab with rectangular holes: openings = [(uc, w, zo0, zo1)] (all inside z0..z1)"""
    B[mat].box2((u0, 0, z0), (u1, t, z1)) if not openings else None
    if not openings: return
    lo = min(o[2] for o in openings); hi = max(o[3] for o in openings)
    if lo > z0: B[mat].box2((u0, 0, z0), (u1, t, lo))
    if hi < z1: B[mat].box2((u0, 0, hi), (u1, t, z1))
    xs = sorted(openings)
    cur = u0
    for uc, w, a, b in xs:
        if uc - w / 2 > cur: B[mat].box2((cur, 0, lo), (uc - w / 2, t, hi))
        if a > lo: B[mat].box2((uc - w / 2, 0, lo), (uc + w / 2, t, a))
        if b < hi: B[mat].box2((uc - w / 2, 0, b), (uc + w / 2, t, hi))
        cur = uc + w / 2
    if cur < u1: B[mat].box2((cur, 0, lo), (u1, t, hi))


def roof_gable(B, mat, u0, u1, depth, z, pitch=38, over=0.7, side_over=0.4, thick=0.22, wall="plaster"):
    """gable roof, ridge parallel to the facade; returns ridge z"""
    run = depth / 2 + over; rise = math.tan(R(pitch)) * (depth / 2)
    zr = z + rise; ze = z - math.tan(R(pitch)) * over
    a, b = u0 - side_over, u1 + side_over
    for y0, y1 in ((-over, depth / 2), (depth + over, depth / 2)):
        z0 = ze; z1 = zr
        vs = [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1),
              (a, y0, z0 + thick), (b, y0, z0 + thick), (b, y1, z1 + thick), (a, y1, z1 + thick)]
        B[mat].add(vs, Batch._CF)
    B["roof"].cyl(((a + b) / 2, depth / 2, zr + thick + 0.05), 0.16, b - a, rot=(0, 90, 0), seg=8)   # ridge tiles
    # gable end walls (triangles)
    for u in (u0, u1 - 0.5):
        vs = [(u, 0, z), (u, depth, z), (u, depth / 2, zr), (u + 0.5, 0, z), (u + 0.5, depth, z), (u + 0.5, depth / 2, zr)]
        B[wall].add(vs, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    # timber fascia + rafter tails under the front eave
    B["timber"].box2((a, -over - 0.06, ze - 0.22), (b, -over + 0.06, ze + 0.05))
    k = a + 0.3
    while k < b:
        B["timber"].seg((k, -over + 0.05, ze - 0.1), (k, 0.2, z - 0.05), 0.1, 0.14); k += 0.6
    return zr


def chimney(B, u, y, z0, z1):
    B["ashlar"].box2((u - 0.45, y - 0.35, z0), (u + 0.45, y + 0.35, z1))
    B["trim"].box2((u - 0.55, y - 0.45, z1), (u + 0.55, y + 0.45, z1 + 0.18))
    for d in (-0.18, 0.18): B["stone_dark"].cyl((u + d, y, z1 + 0.45), 0.11, 0.55, seg=8)


def townhouse(B, rnd, w, depth, floors, gf="shop", wall=None, roof="roof", timber=False, lit=0.08, low=False,
              balcony=None, awning=None, ends=(False, False)):
    """one house, local frame: facade plane y=0 facing -y, from u=0..w. Returns top z.
    ends = (left, right): exposed end walls get real windows (rows' first/last houses)."""
    wall = wall or rnd.choice(WALLS)
    shutter = rnd.choice(SHUTTERS)
    t = 0.55
    H = GF + floors * FH
    nb = max(2, int(round(w / 2.5)))
    bw = w / nb
    # plinth + side walls + solid core behind the rooms
    B["stone_dark"].box2((-0.02, -0.1, 0), (w + 0.02, t, 0.55))
    if low: ends = (False, False)
    base0 = B.get("__xf__", Matrix())
    for side, exposed in enumerate(ends):
        u_wall = 0.0 if side == 0 else w - 0.35
        if not exposed:
            B[wall].box2((u_wall, t, 0), (u_wall + 0.35, depth, H)); continue
        # end wall in its own facade frame: x' runs along the depth, -y' points out of the house
        fr = (Matrix.Translation((0, depth, 0)) @ Matrix.Rotation(R(-90), 4, "Z")) if side == 0 else \
             (Matrix.Translation((w, t, 0)) @ Matrix.Rotation(R(90), 4, "Z"))
        B.frame(base0 @ fr)
        L = depth - t
        nwin = max(1, int((L - 1.5) / 3.0))
        B[wall].box2((0, 0, 0), (L, 0.35, GF))
        for f in range(floors):
            z0 = GF + f * FH
            ops = [(L * (k + 0.5) / nwin, 0.9, z0 + 0.9, z0 + 2.5) for k in range(nwin)]
            facade_band(B, wall, 0, L, z0, z0 + FH, ops, 0.35)
            for uc, ow, a, b in ops:
                window(B, uc, a, ow, b - a, shutter, rnd.choice(("glass", "closed", "curtain", "glass")), 0.35)
        B.frame(base0)
    cl = 2.0 if ends[0] else 0.35; cr = 2.0 if ends[1] else 0.35
    B["interior"].box2((cl, t + 1.7, 0), (w - cr, depth - (2.0 if any(ends) else 0), H))
    if low:
        # background house: shallow window recesses, no interior detail
        B[wall].box2((0, 0, 0.55), (w, t, H))
        for f in range(floors):
            z = GF + f * FH + 0.9
            for k in range(nb):
                u = bw * (k + 0.5)
                B["interior"].box2((u - 0.45, -0.02, z), (u + 0.45, 0.02, z + 1.6))
                B["trim"].box2((u - 0.6, -0.1, z - 0.12), (u + 0.6, 0.05, z))
        B["trim"].box2((0, -0.25, H - 0.3), (w, 0.2, H))
        zr = roof_gable(B, roof, 0, w, depth, H, pitch=rnd.uniform(32, 42), wall=wall)
        if rnd.random() < 0.5: chimney(B, rnd.uniform(1, w - 1), depth * 0.7, H, zr + 0.8)
        return zr
    # ---- ground floor
    gmat = "ashlar" if wall != "ashlar" and rnd.random() < 0.6 else wall
    if gf == "arcade":
        for k in range(nb):
            u0 = bw * k
            K.arch_frame(B[gmat], u0 + bw / 2, 0, t, bw, GF, bw - 0.9, GF - 0.6 - (bw - 0.9) / 2)
            # shop recess behind the arch
            B["interior"].box2((u0, t + 2.2, 0), (u0 + bw, t + 2.3, GF))
            B["wood"].box2((u0 + 0.5, t + 1.0, 0), (u0 + bw - 0.5, t + 1.6, 0.95))
    else:
        ops = []
        for k in range(nb):
            u = bw * (k + 0.5)
            if gf == "shop":
                ops.append((u, bw - 0.6, 0.55 if k % 3 else 0.0, GF - 0.5))
            else:
                ops.append((u, 1.1, 0.0, 2.6) if k == nb // 2 else (u, 1.0, 1.0, 2.8))
        facade_band(B, gmat, 0, w, 0.55, GF, ops, t)
        B[gmat].box2((0, 0, 0.0), (w, t, 0.55)) if False else None
        for uc, ow, a, b in ops:
            if b - a > 2.5 and a < 0.3:   # door / open shop front
                B["interior"].box2((uc - ow / 2, t + 2.4, 0), (uc + ow / 2, t + 2.5, b))
                B["timber"].box2((uc - ow / 2, 0.1, b - 0.2), (uc + ow / 2, t, b))
                if gf == "home":
                    B["wood_red" if rnd.random() < 0.5 else "timber"].box2((uc - ow / 2 + 0.05, t * 0.7, 0), (uc + ow / 2 - 0.05, t * 0.7 + 0.08, b - 0.2))
                else:
                    # open shop: counter + goods shelf inside
                    B["wood"].box2((uc - ow / 2 + 0.2, t + 0.3, 0), (uc + ow / 2 - 0.2, t + 0.9, 0.95))
                    for zz in (1.4, 2.1):
                        B["wood"].box2((uc - ow / 2 + 0.2, t + 2.0, zz), (uc + ow / 2 - 0.2, t + 2.4, zz + 0.05))
            else:
                window(B, uc, a, ow, b - a, None if gf == "shop" else shutter, "glass" if rnd.random() < 0.6 else "curtain", t)
    if awning:   # slanted striped cloth awning over the shop front
        mat = awning
        vs = [(0.2, 0, GF - 0.3), (w - 0.2, 0, GF - 0.3), (w - 0.2, -1.8, GF - 1.0), (0.2, -1.8, GF - 1.0)]
        B[mat].add(vs + [(x, y, z + 0.03) for x, y, z in vs], Batch._CF)
        for u in (0.3, w - 0.3): B["timber"].seg((u, -1.8, GF - 1.0), (u, 0, GF - 0.6), 0.05)
    # ---- string course over the ground floor
    B["trim"].box2((-0.05, -0.2, GF - 0.05), (w + 0.05, 0.2, GF + 0.25))
    # ---- upper floors
    jet = 0.0
    for f in range(floors):
        z0 = GF + f * FH
        if timber: jet = 0.35 * (f + 1)
        top = f == floors - 1
        wh = 1.55 if top else 1.95; ww = 0.95 if top else 1.1
        ops = [(bw * (k + 0.5), ww, z0 + 0.85, z0 + 0.85 + wh) for k in range(nb)]
        base = B.get("__xf__", Matrix())
        B.frame(base @ Matrix.Translation((0, -jet, 0)))
        facade_band(B, wall, 0, w, z0 + 0.25, z0 + FH, ops, t)
        for uc, ow, a, b in ops:
            r = rnd.random()
            kind = "lit" if r < lit else ("closed" if r < lit + 0.12 else ("curtain" if r < 0.45 else "glass"))
            window(B, uc, a, ow, b - a, shutter, kind, t)
            if rnd.random() < 0.25 and not top:   # flower box
                B["wood"].box2((uc - ow / 2, -0.4, a - 0.3), (uc + ow / 2, -0.12, a - 0.05))
                B["foliage"].sphere((uc, -0.27, a), 0.22, scale=(ow * 2.0, 0.9, 0.7), seg=8, rings=5)
        if timber:   # dark structural timber over the plaster: posts, rails, braces
            for k in range(nb + 1):
                B["timber"].box2((bw * k - 0.11, -0.08, z0 + 0.25), (bw * k + 0.11, 0.02, z0 + FH))
            for zz in (z0 + 0.25, z0 + 0.75, z0 + FH - 0.2):
                B["timber"].box2((0, -0.08, zz), (w, 0.02, zz + 0.16))
            for k in range(nb):
                if k % 2 == 0:
                    B["timber"].seg((bw * k + 0.1, -0.05, z0 + 0.3), (bw * k + 0.45, -0.05, z0 + 0.8), 0.09)
            B["timber"].box2((-0.1, -0.12, z0 + 0.05), (w + 0.1, 0.4, z0 + 0.28))   # jetty beam
            for k in range(nb + 1):
                B["timber"].seg((bw * k, 0.3, z0 - 0.6), (bw * k, -0.2, z0 + 0.1), 0.12)  # brackets
        if balcony == f and not top:
            B["trim"].box2((bw * 0.5 - 0.9, -1.1, z0 + 0.65), (bw * (nb - 0.5) + 0.9, 0.1, z0 + 0.85))
            for k in range(nb):
                B["trim"].seg((bw * (k + 0.5), 0.0, z0 + 0.2), (bw * (k + 0.5), -0.9, z0 + 0.65), 0.18)
            x = bw * 0.5 - 0.85
            while x < bw * (nb - 0.5) + 0.85:
                B["iron"].box2((x, -1.05, z0 + 0.85), (x + 0.025, -1.02, z0 + 1.85)); x += 0.14
            B["iron"].box2((bw * 0.5 - 0.9, -1.07, z0 + 1.82), (bw * (nb - 0.5) + 0.9, -1.0, z0 + 1.9))
        if f < floors - 1:
            B["trim" if not timber else "timber"].box2((-0.03, -0.1, z0 + FH - 0.05), (w + 0.03, 0.1, z0 + FH + 0.12))
        B.frame(base)
    # ---- cornice + roof
    jt = jet
    base = B.get("__xf__", Matrix())
    B.frame(base @ Matrix.Translation((0, -jt, 0)))
    if not timber:
        for i, (p, h) in enumerate(((0.15, 0.2), (0.32, 0.18), (0.5, 0.22))):
            B["trim"].box2((-0.1, -p, H - 0.6 + i * 0.2), (w + 0.1, 0.3, H - 0.4 + i * 0.2))
    zr = roof_gable(B, roof, 0, w, depth + jt, H, pitch=rnd.uniform(33, 44), over=0.8 if timber else 0.5, wall=wall)
    # dormers on the front slope
    if w > 6 and rnd.random() < 0.7:
        nd = 1 if w < 9 else 2
        for k in range(nd):
            u = w * (k + 1) / (nd + 1)
            dz = H + 0.6; dy = 1.2
            B[wall].box2((u - 0.8, dy, dz - 0.4), (u + 0.8, dy + 1.4, dz + 1.5))
            B["interior"].box2((u - 0.4, dy - 0.02, dz), (u + 0.4, dy + 0.1, dz + 1.1))
            B["trim"].box2((u - 0.55, dy - 0.08, dz - 0.1), (u + 0.55, dy + 0.05, dz))
            vs = [(u - 1.0, dy - 0.25, dz + 1.45), (u + 1.0, dy - 0.25, dz + 1.45), (u, dy - 0.25, dz + 2.2),
                  (u - 1.0, dy + 1.6, dz + 1.45), (u + 1.0, dy + 1.6, dz + 1.45), (u, dy + 1.6, dz + 2.2)]
            B[roof].add(vs, [(0, 1, 2), (5, 4, 3), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)])
    for k in range(rnd.choice((1, 2, 2))):
        chimney(B, rnd.choice((0.6, w - 0.6)) if k == 0 else rnd.uniform(1.5, w - 1.5), (depth + jt) * rnd.uniform(0.3, 0.75), H, zr + rnd.uniform(0.6, 1.6))
    B.frame(base)
    return zr


def frame_for(origin, facing):
    """local facade frame -> world: local -y points along `facing`"""
    ang = {(1, 0): 90, (-1, 0): -90, (0, 1): 180, (0, -1): 0}[facing]
    return Matrix.Translation((origin[0], origin[1], 0.0)) @ Matrix.Rotation(R(ang), 4, "Z")


def house_row(B, rnd, start, facing, length, depth=12.0, floors=(3, 5), low=False, timber=0.0, gf=("shop", "home", "arcade"),
              awning=0.3):
    """consecutive houses along the facade direction; start = world point of the row's first facade corner"""
    f = Vector((facing[0], facing[1], 0)); start = Vector((start[0], start[1], 0.0))
    # local +u maps to world via the frame rotation; compute it from the frame itself
    m0 = frame_for(Vector(start), facing)
    u_world = (m0.to_3x3() @ Vector((1, 0, 0)))
    s = 0.0; first = True
    while s < length - 3.0:
        w = min(rnd.uniform(6.0, 11.0), length - s)
        if length - s - w < 4.0: w = length - s
        last = s + w >= length - 0.01
        org = Vector(start) + u_world * s + f * rnd.uniform(-0.25, 0.25)
        B.frame(frame_for(org, facing))
        fl = rnd.randint(*floors)
        is_t = rnd.random() < timber
        townhouse(B, rnd, w, depth, fl, gf=rnd.choice(gf), timber=is_t, low=low,
                  roof="roof" if rnd.random() < 0.7 else "roof2",
                  balcony=0 if (not is_t and rnd.random() < 0.3) else None,
                  awning=rnd.choice(("fabric_cream", "fabric_blue", "fabric_ochre", "fabric_red")) if (not low and rnd.random() < awning) else None,
                  ends=(first, last))
        s += w; first = False
    B.frame(Matrix())


# ============================================================ wall + gatehouse
def wall_run(B, x0, x1, rnd):
    """outer curtain wall from x0 to x1 (city face y=0): battered body, string courses, buttresses, parapet, towers"""
    lo, hi = min(x0, x1), max(x0, x1)
    L = hi - lo
    B["wall"].add([(lo, -0.8, 0), (hi, -0.8, 0), (hi, WALL_T + 0.8, 0), (lo, WALL_T + 0.8, 0),
                   (lo, 0.3, WALL_H), (hi, 0.3, WALL_H), (hi, WALL_T - 0.3, WALL_H), (lo, WALL_T - 0.3, WALL_H)], Batch._CF)
    B["stone_dark"].box2((lo, -1.3, 0), (hi, WALL_T + 1.3, 2.2))
    for z in (14.0, 29.0):
        yf = -0.8 + 1.1 * z / WALL_H
        B["trim"].box2((lo, yf - 0.35, z), (hi, WALL_T, z + 0.5))
    # machicolation corbels + parapet with merlons (both faces)
    B["trim"].box2((lo, -0.9, WALL_H - 0.2), (hi, WALL_T + 0.9, WALL_H + 0.4))
    x = lo
    while x < hi:
        for y in (-0.6, WALL_T + 0.6):
            B["trim"].taper((x + 0.6, y, WALL_H - 1.6), 0.5, 0.5, 0.5, 1.2, 1.4)
        x += 1.6
    for y0, y1 in ((-0.9, -0.1), (WALL_T + 0.1, WALL_T + 0.9)):
        B["ashlar"].box2((lo, y0, WALL_H + 0.4), (hi, y1, WALL_H + 1.5))
        x = lo + 0.4
        while x < hi - 1.2:
            B["ashlar"].box2((x, y0, WALL_H + 1.5), (x + 1.4, y1, WALL_H + 3.0)); x += 2.6
    # buttresses (city side), stepped
    x = lo + 12
    while x < hi - 6:
        B["wall"].taper((x, -2.0, 0), 3.2, 4.0, 2.6, 0.6, 30)
        B["trim"].taper((x, -1.8, 12), 3.3, 3.4, 3.0, 2.8, 0.6)
        x += 26
    # towers every ~92 m
    x = lo + 46
    while x < hi - 20:
        tower(B, x, -7.0, 15.0, 22.0, 50.0, rnd)
        x += 92


def tower(B, cx, y0, w, d, h, rnd, roof=True):
    """rectangular wall tower (front face at y0, depth d), battered base, slits, corbelled parapet, hip-roof pavilion"""
    B["wall"].taper((cx, y0 + d / 2, 0), w + 1.6, d + 1.6, w, d, 8)
    B["wall"].box2((cx - w / 2, y0, 8), (cx + w / 2, y0 + d, h))
    B["stone_dark"].box2((cx - w / 2 - 1.0, y0 - 1.0, 0), (cx + w / 2 + 1.0, y0 + d + 1.0, 2.4))
    for z in (14.0, 29.0, h - 6):
        B["trim"].box2((cx - w / 2 - 0.25, y0 - 0.25, z), (cx + w / 2 + 0.25, y0 + d, z + 0.5))
    # arrow slits / small windows (real recesses)
    for z in (18.0, 24.0, 33.0, 39.0):
        for u in (-w / 4, w / 4):
            B["black"].box2((cx + u - 0.25, y0 - 0.02, z), (cx + u + 0.25, y0 + 0.6, z + 2.2))
            B["trim"].box2((cx + u - 0.45, y0 - 0.15, z - 0.2), (cx + u + 0.45, y0 + 0.05, z))
            B["trim"].box2((cx + u - 0.45, y0 - 0.15, z + 2.2), (cx + u + 0.45, y0 + 0.05, z + 2.5))
    # corbels + parapet
    k = cx - w / 2
    while k < cx + w / 2:
        B["trim"].taper((k + 0.5, y0 - 0.5, h - 1.8), 0.5, 0.4, 0.5, 1.2, 1.6); k += 1.4
    B["trim"].box2((cx - w / 2 - 0.9, y0 - 0.9, h - 0.2), (cx + w / 2 + 0.9, y0 + d + 0.9, h + 0.4))
    for (a, b) in (((cx - w / 2 - 0.9, y0 - 0.9), (cx + w / 2 + 0.9, y0 - 0.2)),):
        B["ashlar"].box2((a[0], a[1], h + 0.4), (b[0], b[1], h + 1.4))
        x = a[0] + 0.3
        while x < b[0] - 1:
            B["ashlar"].box2((x, a[1], h + 1.4), (x + 1.2, b[1], h + 2.6)); x += 2.2
    if roof:
        pavilion(B, cx, y0 + d / 2, w - 4, d - 6, h + 0.4, 5.5, rnd)


def pavilion(B, cx, cy, w, d, z0, ch, rnd, bays=None):
    """watch pavilion: rectangular columns, timber beams, dark tiled hip roof with flared eaves (city silhouette)"""
    nb = bays or max(3, int(w / 3))
    for i in range(nb + 1):
        for y in (cy - d / 2, cy + d / 2):
            x = cx - w / 2 + w * i / nb
            B["wood_red"].box2((x - 0.3, y - 0.3, z0), (x + 0.3, y + 0.3, z0 + ch))
    nd = max(2, int(d / 3))
    for j in range(1, nd):
        for x in (cx - w / 2, cx + w / 2):
            y = cy - d / 2 + d * j / nd
            B["wood_red"].box2((x - 0.3, y - 0.3, z0), (x + 0.3, y + 0.3, z0 + ch))
    B["timber"].box2((cx - w / 2 - 0.4, cy - d / 2 - 0.4, z0 + ch), (cx + w / 2 + 0.4, cy + d / 2 + 0.4, z0 + ch + 0.7))
    B["interior"].box2((cx - w / 2 + 1, cy - d / 2 + 1, z0), (cx + w / 2 - 1, cy + d / 2 - 1, z0 + ch))
    # hip roof with flared (two-pitch) eaves
    zE = z0 + ch + 0.5; ov = 2.2
    ex0, ex1, ey0, ey1 = cx - w / 2 - ov, cx + w / 2 + ov, cy - d / 2 - ov, cy + d / 2 + ov
    bx0, bx1, by0, by1 = cx - w / 2 + 0.3, cx + w / 2 - 0.3, cy - d / 2 + 0.3, cy + d / 2 - 0.3
    zb = zE + 1.6
    rise = min(w, d) * 0.42
    rx0, rx1 = cx - max(0.5, (w - d) / 2), cx + max(0.5, (w - d) / 2)
    for (ring0, z_0, ring1, z_1) in (((ex0, ex1, ey0 - 0.0, ey1), zE - 0.3, (bx0, bx1, by0, by1), zb),):
        pass
    def slab(p, th=0.35):
        B["roof"].add(p + [(x, y, z + th) for x, y, z in p], Batch._CF if len(p) == 4 else [])
    # lower flared skirt
    E = [(ex0, ey0, zE - 0.4), (ex1, ey0, zE - 0.4), (ex1, ey1, zE - 0.4), (ex0, ey1, zE - 0.4)]
    Bb = [(bx0, by0, zb), (bx1, by0, zb), (bx1, by1, zb), (bx0, by1, zb)]
    top = [(rx0, cy, zb + rise), (rx1, cy, zb + rise), (rx1, cy, zb + rise), (rx0, cy, zb + rise)]
    for ring_a, ring_b in ((E, Bb), (Bb, top)):
        for i in range(4):
            a0, a1 = ring_a[i], ring_a[(i + 1) % 4]; b0, b1 = ring_b[i], ring_b[(i + 1) % 4]
            vs = [a0, a1, b1, b0]
            B["roof"].add(vs + [(x, y, z + 0.3) for x, y, z in vs], Batch._CF)
    # ridge + upturned corner tips + finial
    B["roof"].box2((rx0 - 0.2, cy - 0.25, zb + rise), (rx1 + 0.2, cy + 0.25, zb + rise + 0.55))
    for (x, y) in ((ex0, ey0), (ex1, ey0), (ex1, ey1), (ex0, ey1)):
        B["roof"].seg((x + (cx - x) * 0.04, y + (cy - y) * 0.04, zE - 0.2), (x - (cx - x) * 0.03, y - (cy - y) * 0.03, zE + 0.6), 0.35)
    B["bronze"].cyl((cx, cy, zb + rise + 1.0), 0.18, 1.6, seg=8)
    B["bronze"].sphere((cx, cy, zb + rise + 1.9), 0.35, seg=10, rings=6)


def gatehouse(B, rnd):
    """the great gate: three receding arch layers, barrel passage, relief, crest, machinery gallery, towers, pavilion"""
    GW = 48.0; GH = 46.0
    # layer A (outer frame) y -12..-9
    K.arch_frame(B["wall"], 0, -12, 3, GW, GH, 22.0, 16.0)
    K.voussoirs(B["trim"], 0, -12, 22.0, 16.0, n=25, size=1.6, proud=0.35, depth=0.8)
    # layer B y -9..-6
    K.arch_frame(B["ashlar"], 0, -9, 3, 22.0, 27.0, 16.0, 13.0)
    K.voussoirs(B["trim"], 0, -9, 16.0, 13.0, n=19, size=1.2, proud=0.3)
    # layer C: the passage y -6..12 (barrel vault)
    K.arch_frame(B["wall"], 0, -6, 18, 16.2, 27.0, 11.0, 12.5)
    B["stone_dark"].box2((-5.5, -12, -0.02), (5.5, 12, 0.03))     # passage floor
    # gatehouse body behind/around (to the wall top), outer face beyond the wall
    B["wall"].box2((-GW / 2, -9, 27), (GW / 2, 12, GH))
    for s in (-1, 1):
        B["wall"].box2((s * 8.1, -6, 0), (s * GW / 2, 12, 27))      # behind layer B (no coplanar visible faces)
    # outer (forest-side) arch face
    K.arch_frame(B["wall"], 0, 12, 1.5, 30, 30, 11.0, 12.5)
    # plinth, string courses, buttresses on the front
    B["stone_dark"].box2((-GW / 2 - 0.6, -12.6, 0), (-11, -11.8, 2.6)); B["stone_dark"].box2((11, -12.6, 0), (GW / 2 + 0.6, -11.8, 2.6))
    for z in (29.0, GH - 1.5):
        B["trim"].box2((-GW / 2 - 0.3, -12.5, z), (GW / 2 + 0.3, -11.6, z + 0.7))
    for s in (-1, 1):
        B["wall"].taper((s * 22.5, -13.5, 0), 3.2, 3.4, 2.4, 0.8, 38)
    # relief frame (the Tripo relief panel is placed in build())
    B["trim"].box2((-6.4, -12.6, 30.6), (6.4, -11.9, 31.2)); B["trim"].box2((-6.4, -12.6, 42.4), (6.4, -11.9, 43.0))
    for s in (-1, 1): B["trim"].box2((s * 5.8, -12.6, 30.6), (s * 6.4, -11.9, 43.0))
    # crest above the passage arch (inside layer B's spandrel): bronze, legible from the square
    K.crest(B["bronze"], 0, -9.0, 23.6, 2.3, depth=0.3)
    # corbelled parapet + top pavilion
    k = -GW / 2
    while k < GW / 2:
        B["trim"].taper((k + 0.6, -12.6, GH - 1.8), 0.6, 0.4, 0.6, 1.3, 1.8); k += 1.6
    B["trim"].box2((-GW / 2 - 1, -13.2, GH), (GW / 2 + 1, 13, GH + 0.5))
    B["ashlar"].box2((-GW / 2 - 1, -13.2, GH + 0.5), (GW / 2 + 1, -12.4, GH + 1.6))
    x = -GW / 2 - 0.6
    while x < GW / 2:
        B["ashlar"].box2((x, -13.2, GH + 1.6), (x + 1.3, -12.4, GH + 3.0)); x += 2.4
    pavilion(B, 0, -1, 26, 14, GH + 0.5, 7.0, rnd, bays=7)
    # flanking towers + imperial banners (crest legible from the square)
    for s in (-1, 1):
        tower(B, s * 32.5, -17.0, 17.0, 29.0, 56.0, rnd)
        banner(B, s * 32.5, -17.0, 49.0, 5.0, 20.0, crest_r=1.8)
    # machinery gallery: timber platform over layer B's arch, winch drums, chain guides
    B["timber"].box2((-8, -11.8, 21.2), (8, -9.0, 21.6))
    for x in (-7.6, -3, 3, 7.6):
        B["timber"].seg((x, -9.1, 18.5), (x, -11.6, 21.2), 0.25)
    x = -7.8
    while x <= 7.8:
        B["timber"].box2((x - 0.06, -11.75, 21.6), (x + 0.06, -11.6, 22.7)); x += 0.8
    B["timber"].box2((-8, -11.8, 22.6), (8, -11.55, 22.8))
    for s in (-1, 1):
        B["timber"].cyl((s * 4.2, -10.2, 22.6), 0.8, 2.2, rot=(0, 90, 0), seg=16)
        B["iron"].cyl((s * 4.2, -10.2, 22.6), 0.85, 0.15, rot=(0, 90, 0), seg=16)
        B["wood_red"].box2((s * 4.2 - 1.3, -10.6, 21.6), (s * 4.2 - 1.1, -9.8, 23.8))
        B["wood_red"].box2((s * 4.2 + 1.1, -10.6, 21.6), (s * 4.2 + 1.3, -9.8, 23.8))


def banner(B, cx, yf, ztop, w, L, crest_r=None, seg=24):
    """long burgundy banner hanging on a face at y=yf (facing -y) with a gentle wave, bronze rod, crest emblem"""
    amp = 0.12
    for i in range(seg):
        z0 = ztop - L * i / seg; z1 = ztop - L * (i + 1) / seg
        d0 = amp * math.sin(i / seg * math.pi * 2.2); d1 = amp * math.sin((i + 1) / seg * math.pi * 2.2)
        vs = [(cx - w / 2, yf - 0.25 - d0, z0), (cx + w / 2, yf - 0.25 - d0, z0), (cx + w / 2, yf - 0.25 - d1, z1), (cx - w / 2, yf - 0.25 - d1, z1)]
        B["fabric_red"].add(vs + [(x, y + 0.05, z) for x, y, z in vs], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    # swallow-tail end
    zb = ztop - L
    for sx in (-1, 1):
        B["fabric_red"].add([(cx + sx * w / 2, yf - 0.25, zb), (cx, yf - 0.25, zb), (cx + sx * w / 2, yf - 0.25, zb - w * 0.45),
                             (cx + sx * w / 2, yf - 0.2, zb), (cx, yf - 0.2, zb), (cx + sx * w / 2, yf - 0.2, zb - w * 0.45)],
                            [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    B["bronze"].cyl((cx, yf - 0.3, ztop + 0.1), 0.09, w + 0.8, rot=(0, 90, 0), seg=8)
    B["fabric_ochre"].box2((cx - w / 2, yf - 0.33, ztop - 0.5), (cx + w / 2, yf - 0.29, ztop - 0.35))
    if crest_r:
        K.crest(B["bronze"], cx, yf - 0.32, ztop - L * 0.3, crest_r, depth=0.06)


def gate_leaves(coll, M):
    """two iron-banded timber leaves hinged at the passage mouth (y=-5.6), rotated per shot (keyed by frame)"""
    leaves = []
    for s in (-1, 1):
        piv = bpy.data.objects.new(f"GateLeaf_{'L' if s < 0 else 'R'}_pivot", None); coll.objects.link(piv)
        piv.location = (s * 5.45, -5.6, 0)
        name = "gateleaf"
        if K.prop_path(name):
            e = K.place_prop(coll, name, (0, 0, 0), 0, size=16.8)
            d = K.load_glb(K.prop_path(name), name)["dims"]
            # this Tripo panel already faces -Y (into the city when closed): stretch to 5.4 x 0.8 x 16.8
            e.scale = (5.4 / d[0], 0.8 / d[1], 16.8 / d[2])
            e.rotation_euler = (0, 0, 0)
            e.location = (-s * 2.7, 0.4, 0)
            if s > 0: e.scale = (-e.scale[0], e.scale[1], e.scale[2])     # mirror the right leaf
            e.parent = piv
        else:
            B = Bank()
            B["timber"].box2((0, -0.35, 0), (-s * 5.4, 0.35, 16.8))
            for z in (1.5, 4.5, 8.0, 11.5, 15.0):
                B["iron"].box2((0, -0.42, z), (-s * 5.4, -0.35, z + 0.45))
            objs = B.finish(M, coll, f"GateLeaf{s}")
            for o in objs: o.parent = piv
        leaves.append(piv)
    return leaves


# ============================================================ square furniture
def dais(B):
    """sentencing place: stone platform with steps, lectern, crest banners on poles"""
    x0, x1, y0, y1, h = -21.0, -11.0, -26.0, -19.0, 1.4
    B["stone_dark"].box2((x0 - 0.3, y0 - 0.3, 0), (x1 + 0.3, y1 + 0.3, 0.35))
    B["ashlar"].box2((x0, y0, 0.35), (x1, y1, h - 0.2))
    B["trim"].box2((x0 - 0.25, y0 - 0.25, h - 0.2), (x1 + 0.25, y1 + 0.25, h))
    for i in range(5):   # steps toward the gate axis (+x), non-overlapping treads (no coplanar faces)
        B["trim"].box2((x1 + 0.3 + 0.4 * (4 - i), -24.0, 0), (x1 + 0.3 + 0.4 * (5 - i), -21.0, h * (i + 1) / 5.5))
    B["wood"].taper((-16, -23.5, h), 0.7, 0.5, 0.9, 0.6, 1.15)
    B["wood"].box2((-16.5, -23.9, h + 1.15), (-15.5, -23.1, h + 1.22))
    for x in (-20.4, -11.6):
        B["iron"].cyl((x, -19.3, h + 3), 0.06, 6, seg=8)
        B["bronze"].sphere((x, -19.3, h + 6.1), 0.16, seg=8, rings=5)


def barrier(B, x0, x1, y):
    """low timber security barrier (posts + two rails), opening at the axis"""
    x = x0
    while x <= x1:
        if abs(x) > 2.0:
            B["timber"].box2((x - 0.08, y - 0.08, 0), (x + 0.08, y + 0.08, 1.1))
        x += 2.0
    for xa, xb in ((x0, -2.0), (2.0, x1)):
        for z in (0.55, 1.0):
            B["timber"].box2((xa, y - 0.05, z), (xb, y + 0.05, z + 0.1))


def loaf(B, loc, r=0.13):
    """round-ended country loaf: lumpy crust, three diagonal scores showing pale crumb, flattened base"""
    x, y, z = loc
    B["bread"].sphere((x, y, z + r * 0.05), r, scale=(1.95, 1.0, 0.62), seg=24, rings=14, jitter=0.03, rnd=rnd)
    for k in (-1, 0, 1):
        B["crumb"].sphere((x + k * 0.085, y, z + r * 0.6), 0.034, scale=(0.6, 3.0, 0.45), rot=(0, 0, 32), seg=12, rings=6)


def sack(B, loc, s=1.0, rz=0):
    """grain sack: squat full body, cinched neck, tied ear of cloth"""
    x, y, z = loc
    B["sack"].sphere((x, y, z + 0.3 * s), 0.3 * s, scale=(1.0, 0.72, 1.05), seg=16, rings=10, rot=(0, 0, rz), jitter=0.06, rnd=rnd)
    B["sack"].cyl((x, y, z + 0.6 * s), 0.07 * s, 0.1 * s, seg=10, r2=0.05 * s)
    B["sack"].sphere((x, y, z + 0.7 * s), 0.09 * s, scale=(1.3, 0.8, 0.9), seg=10, rings=6, jitter=0.15, rnd=rnd)
    B["rope"].cyl((x, y, z + 0.61 * s), 0.075 * s, 0.03 * s, seg=10)


def chicken_cage(B, loc, rz=0, n=3):
    x, y, z = loc
    m = Batch.mat(loc, (0, 0, rz))
    for i in range(6):
        for (a, b) in (((-0.5, -0.35), (-0.5, 0.35)), ((0.5, -0.35), (0.5, 0.35))):
            pass
    B["wood"].box2((x - 0.55, y - 0.4, z), (x + 0.55, y + 0.4, z + 0.05))
    B["wood"].box2((x - 0.55, y - 0.4, z + 0.6), (x + 0.55, y + 0.4, z + 0.65))
    k = -0.55
    while k <= 0.56:
        for yy in (-0.4, 0.4): B["wood"].box2((x + k - 0.015, y + yy - 0.015, z), (x + k + 0.015, y + yy + 0.015, z + 0.62))
        k += 0.11
    k = -0.4
    while k <= 0.41:
        for xx in (-0.55, 0.55): B["wood"].box2((x + xx - 0.015, y + k - 0.015, z), (x + xx + 0.015, y + k + 0.015, z + 0.62))
        k += 0.1
    for i in range(n):
        cx = x - 0.3 + 0.3 * i; cy = y + rnd.uniform(-0.15, 0.15)
        chicken(B, (cx, cy, z + 0.05), rnd.uniform(0, 360), rnd.choice(("bread", "fabric_cream", "sack")))


def chicken(B, loc, rz, mat):
    x, y, z = loc
    d = Vector((math.cos(R(rz)), math.sin(R(rz)), 0))
    B[mat].sphere((x, y, z + 0.2), 0.14, scale=(1.4, 1.0, 1.0), rot=(0, -15, rz), seg=10, rings=6)
    hx, hy = x + d.x * 0.17, y + d.y * 0.17
    B[mat].sphere((hx, hy, z + 0.36), 0.07, seg=8, rings=5)
    B["fabric_red"].box((hx, hy, z + 0.44), (0.06, 0.015, 0.05), rot=(0, 0, rz))
    B["shutter_ochre"].box((hx + d.x * 0.07, hy + d.y * 0.07, z + 0.35), (0.06, 0.03, 0.025), rot=(0, 0, rz))
    B[mat].sphere((x - d.x * 0.17, y - d.y * 0.17, z + 0.28), 0.07, scale=(0.6, 1.2, 1.4), seg=8, rings=5)


# ============================================================ yard
def yard(B, rnd):
    """stable / supply yard (scene 03): stables with oversized sloping roofs, tack lean-to against the wall,
    blacksmith corner, loading barn; muted red timber"""
    # yard ground dirt over cobble is in build(); enclosing walls
    # --- stables along the east side: x 106..120, y -8..-74, roof slopes down toward the yard (west)
    x0, x1, ya, yb = 106.0, 120.0, -74.0, -8.0
    B["stone_dark"].box2((x0, ya, 0), (x1, yb, 0.8))
    B["wood_red"].box2((x1 - 0.5, ya, 0.8), (x1, yb, 9.0))     # back wall
    for yy in (ya, yb - 0.5): B["wood_red"].box2((x0, yy, 0.8), (x1, yy + 0.5, 6.5))
    # stalls: partitions every 3.6 m, hay racks, half doors
    y = ya + 0.5
    while y < yb - 0.5:
        B["timber"].box2((x0 + 1.0, y - 0.08, 0.8), (x1 - 0.5, y + 0.08, 2.4))
        B["timber"].box2((x0 + 1.0, y - 0.12, 0), (x0 + 1.24, y + 0.12, 4.0))
        B["wood"].box2((x1 - 1.4, y + 0.4, 1.6), (x1 - 0.5, y + 3.2, 1.7))
        B["sack"].box2((x1 - 1.3, y + 0.5, 1.7), (x1 - 0.6, y + 3.1, 2.2))   # hay in the rack
        if rnd.random() < 0.5:
            B["wood"].box2((x0 + 1.0, y + 0.3, 0), (x0 + 1.1, y + 1.6, 1.3))
        y += 3.6
    B["interior"].box2((x0 + 1.4, ya + 0.5, 0.05), (x1 - 0.6, yb - 0.5, 0.06))
    # gallery floor + railing
    B["wood"].box2((x0 + 1.0, ya, 4.0), (x1 - 0.5, yb, 4.25))
    yy = ya
    while yy < yb:
        B["wood_red"].box2((x0 + 1.0, yy, 4.25), (x0 + 1.12, yy + 0.08, 5.3)); yy += 0.6
    B["wood_red"].box2((x0 + 0.95, ya, 5.25), (x0 + 1.15, yb, 5.4))
    # front posts (muted red) carrying the deep eave
    for k in range(19):
        yy = ya + 1.0 + k * (yb - ya - 2.0) / 18
        B["wood_red"].box2((x0 - 3.8, yy - 0.22, 0), (x0 - 3.36, yy + 0.22, 6.2))
        B["stone_dark"].box2((x0 - 3.9, yy - 0.3, 0), (x0 - 3.26, yy + 0.3, 0.4))
        B["timber"].seg((x0 - 3.6, yy, 5.0), (x0 + 1.0, yy, 6.6), 0.2)
    B["timber"].box2((x0 - 3.9, ya, 6.2), (x0 - 3.2, yb, 6.6))
    # the oversized roof: from eave x0-5.5 (z 6.0) up to ridge x1+0.8 (z 13.5), dark tiles
    th = 0.3
    vs = [(x0 - 5.6, ya - 1.0, 5.9), (x1 + 0.8, ya - 1.0, 13.5), (x1 + 0.8, yb + 1.0, 13.5), (x0 - 5.6, yb + 1.0, 5.9)]
    B["roof"].add(vs + [(x, y_, z + th) for x, y_, z in vs], Batch._CF)
    B["roof"].cyl((x1 + 0.8, (ya + yb) / 2, 13.75), 0.2, yb - ya + 2, rot=(90, 0, 0), seg=8)
    B["timber"].box2((x0 - 5.7, ya - 1.0, 5.7), (x0 - 5.5, yb + 1.0, 6.0))
    for yy in (ya, yb - 0.5):
        vs = [(x0, yy, 6.5), (x1, yy, 6.5), (x1, yy, 13.3), (x0, yy + 0.5, 6.5), (x1, yy + 0.5, 6.5), (x1, yy + 0.5, 13.3)]
        B["wood_red"].add(vs, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    for yc in (-28.0, -54.0):   # two cross-gables break the long roof: red timber gable faces with loft doors
        gx0, gx1, hw = x0 - 6.2, x0 + 6.0, 4.2
        zr = 12.4
        for sy in (-1, 1):
            vs = [(gx0, yc + sy * (hw + 0.6), 6.4), (gx1, yc + sy * (hw + 0.6), 9.8), (gx1, yc, zr + 0.3), (gx0, yc, zr - 0.5)]
            B["roof"].add(vs + [(x, y, z + 0.3) for x, y, z in vs], Batch._CF)
        B["wood_red"].add([(gx0 + 0.6, yc - hw, 6.6), (gx0 + 0.6, yc + hw, 6.6), (gx0 + 0.6, yc, zr - 0.6),
                           (gx0 + 1.0, yc - hw, 6.6), (gx0 + 1.0, yc + hw, 6.6), (gx0 + 1.0, yc, zr - 0.6)],
                          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
        B["timber"].box2((gx0 + 0.45, yc - 1.0, 7.4), (gx0 + 0.62, yc + 1.0, 9.6))
        B["interior"].box2((gx0 + 0.5, yc - 0.85, 7.55), (gx0 + 0.63, yc + 0.85, 9.45))
        B["timber"].seg((gx0 + 0.3, yc, 10.4), (gx0 - 0.8, yc, 10.4), 0.2)          # hoist beam
        B["iron"].seg((gx0 - 0.6, yc, 10.3), (gx0 - 0.6, yc, 7.0), 0.03)
        for sy in (-1, 1):
            B["wood_red"].box2((gx0 + 0.4, yc + sy * hw - 0.25, 0), (gx0 + 0.85, yc + sy * hw + 0.25, 6.7))
    for k in range(4):   # roof vents / dormers along the slope
        yy = ya + 8 + k * 16
        B["wood_red"].box2((x1 - 4, yy - 1.4, 10.6), (x1 - 1.5, yy + 1.4, 13.2))
        vs = [(x1 - 4.3, yy - 1.8, 13.0), (x1 - 4.3, yy + 1.8, 13.0), (x1 - 4.3, yy, 14.4), (x1 - 1.2, yy - 1.8, 13.0), (x1 - 1.2, yy + 1.8, 13.0), (x1 - 1.2, yy, 14.4)]
        B["roof"].add(vs, [(0, 1, 2), (5, 4, 3), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)])
    # --- tack lean-to against the city wall (north side): x 64..104, y -9..0
    for k in range(11):
        x = 66 + k * 3.8
        B["wood_red"].box2((x - 0.2, -9.2, 0), (x + 0.2, -8.8, 4.6))
        B["stone_dark"].box2((x - 0.28, -9.28, 0), (x + 0.28, -8.72, 0.35))
    vs = [(64, -10.5, 4.4), (104, -10.5, 4.4), (104, -0.2, 8.2), (64, -0.2, 8.2)]
    B["roof2"].add(vs + [(x, y_, z + 0.25) for x, y_, z in vs], Batch._CF)
    B["timber"].box2((64, -9.3, 4.4), (104, -8.7, 4.8))
    # harness / tack on the wall: hanging straps (dark leather) on pegs + collars
    for k in range(26):
        x = 66.5 + k * 1.45
        B["timber"].box2((x - 0.04, -0.6, 2.6), (x + 0.04, -0.1, 2.7))
        B["iron"].seg((x, -0.55, 2.6), (x + rnd.uniform(-0.1, 0.1), -0.5, 1.2 + rnd.uniform(0, 0.5)), 0.06, 0.02)
        if k % 3 == 0:
            B["timber"].cyl((x, -0.45, 2.15), 0.38, 0.14, rot=(90, 0, 0), seg=14, r2=0.38)
            B["sack"].cyl((x, -0.38, 2.15), 0.26, 0.1, rot=(90, 0, 0), seg=12)
    # wooden benches, saddle racks
    for x in (70, 82, 94):
        B["wood"].box2((x, -4.0, 0.8), (x + 3.0, -3.2, 0.9))
        for xx in (x + 0.2, x + 2.8): B["wood"].box2((xx - 0.05, -3.9, 0), (xx + 0.05, -3.3, 0.8))
    # --- blacksmith corner (north-east): forge, chimney, anvil, quench barrel
    fx, fy = 100.0, -5.0
    B["stone_dark"].box2((fx - 1.4, fy - 1.0, 0), (fx + 1.4, fy + 1.0, 1.0))
    B["lamp"].box2((fx - 0.8, fy - 0.6, 1.0), (fx + 0.8, fy + 0.6, 1.08))
    B["ashlar"].taper((fx, fy + 0.2, 1.0), 2.4, 1.8, 1.0, 1.0, 3.0)
    B["ashlar"].box2((fx - 0.5, fy - 0.3, 4.0), (fx + 0.5, fy + 0.7, 9.6))
    B["iron"].taper((fx - 2.6, fy - 1.8, 0), 0.5, 0.4, 0.35, 0.3, 0.6)
    B["iron"].box2((fx - 3.0, fy - 2.0, 0.6), (fx - 2.2, fy - 1.6, 0.85))
    # --- loading barn (south side): x 64..106, y -88..-76, big doors open
    bx0, bx1, by0, by1 = 64.0, 106.0, -90.0, -76.0
    B["stone_dark"].box2((bx0, by0, 0), (bx1, by1, 0.8))
    B["wood_red"].box2((bx0, by0, 0.8), (bx1, by0 + 0.5, 7.0))
    for x in (bx0, bx1 - 0.5): B["wood_red"].box2((x, by0, 0.8), (x + 0.5, by1, 7.0))
    door_xs = [70, 81, 92, 101]
    cur = bx0
    for dx in door_xs:
        B["wood_red"].box2((cur, by1 - 0.5, 0.8), (dx - 2.2, by1, 7.0))
        B["timber"].box2((dx - 2.2, by1 - 0.5, 4.6), (dx + 2.2, by1, 7.0))
        B["interior"].box2((dx - 2.2, by0 + 0.6, 0.05), (dx + 2.2, by1 - 0.6, 4.6))
        for s in (-1, 1):   # open barn door leaves
            B["timber"].box2((dx + s * 2.2, by1, 0.1), (dx + s * 2.3, by1 + 2.2 * 0.0 + 0.0 + 2.1, 4.5)) if False else None
            B["wood"].box2((dx + s * 2.25 - (0.06 if s > 0 else -0.06), by1, 0.1), (dx + s * 2.31, by1 + 2.1, 4.5))
        cur = dx + 2.2
    B["wood_red"].box2((cur, by1 - 0.5, 0.8), (bx1, by1, 7.0))
    roof_frame = Matrix.Translation((bx1, by1, 0)) @ Matrix.Rotation(R(180), 4, "Z")
    old = B.get("__xf__", Matrix()); B.frame(roof_frame)
    roof_gable(B, "roof", 0, bx1 - bx0, by1 - by0, 7.0, pitch=36, over=1.4, wall="wood_red")
    B.frame(old)
    # gallery bridge between barn and stables, ladder etc.
    # --- west side: back of the east row is the archway building; add a covered wagon shed along x 64..70
    for k in range(6):
        y = -18 - k * 9
        B["wood_red"].box2((69.6, y - 0.2, 0), (70.0, y + 0.2, 5.0))
    vs = [(63.6, -14.0, 6.6), (63.6, -68.0, 6.6), (71.0, -68.0, 4.8), (71.0, -14.0, 4.8)]
    B["roof2"].add(vs + [(x, y_, z + 0.25) for x, y_, z in vs], Batch._CF)
    # water trough, feed bins
    B["wood"].box2((96, -30, 0), (99.5, -29.0, 0.7)); B["puddle"].box2((96.1, -29.9, 0.55), (99.4, -29.1, 0.62))
    for k in range(5):
        x = 74 + k * 1.4
        B["wood"].box2((x, -74.5, 0), (x + 1.1, -73.4, 1.0))


# ============================================================ forest + landscape
def tree(B, rnd, h, trunk_r):
    """giant forest tree: flared trunk, a few limbs, layered lumpy canopy masses"""
    B["bark"].cyl((0, 0, h * 0.35), trunk_r, h * 0.7, seg=10, r2=trunk_r * 0.6)
    B["bark"].cyl((0, 0, 1.0), trunk_r * 1.8, 2.0, seg=10, r2=trunk_r)
    for k in range(5):   # roots
        a = k * 72 + rnd.uniform(-20, 20)
        d = Vector((math.cos(R(a)), math.sin(R(a)), 0))
        B["bark"].seg(d * trunk_r * 0.6 + Vector((0, 0, 1.6)), d * trunk_r * 3.0 + Vector((0, 0, -0.2)), trunk_r * 0.45)
    for k in range(4):
        a = rnd.uniform(0, 360); z = h * rnd.uniform(0.45, 0.7)
        d = Vector((math.cos(R(a)), math.sin(R(a)), 0.6)).normalized()
        B["bark"].seg((0, 0, z), Vector((0, 0, z)) + d * h * 0.25, trunk_r * 0.35)
    n = rnd.randint(14, 22)
    for k in range(n):
        a = rnd.uniform(0, 360); rr = rnd.uniform(0, h * 0.2)
        z = h * rnd.uniform(0.55, 0.97)
        s = h * rnd.uniform(0.06, 0.11) * (1.2 - 0.4 * rr / (h * 0.2))
        B["foliage" if rnd.random() < 0.75 else "foliage_far"].sphere((rr * math.cos(R(a)), rr * math.sin(R(a)), z), s,
                                                                       scale=(1.35, 1.35, 0.75), seg=18, rings=10, jitter=0.12, rnd=rnd)


def forest(coll, M, rnd):
    src = K.collection("TreeSrc")
    variants = []
    for i in range(6):
        B = Bank(); tree(B, rnd, rnd.uniform(34, 56), rnd.uniform(1.0, 1.8))
        c = bpy.data.collections.new(f"Tree_{i}"); src.children.link(c)
        for o in B.finish(M, c, f"Tree{i}"): pass
        variants.append(c)
    lc = bpy.context.view_layer.layer_collection.children.get("TreeSrc"); lc.exclude = True
    pts = []
    for k in range(900):
        x = rnd.uniform(-420, 420); y = rnd.uniform(28, 900)
        if abs(x - math.sin(y / 90) * 8) < 9 + y * 0.01: continue     # keep the road corridor open
        pts.append((x, y))
    for k, (x, y) in enumerate(pts):
        e = bpy.data.objects.new(f"Tree_i{k}", None); coll.objects.link(e)
        e.instance_type = "COLLECTION"; e.instance_collection = rnd.choice(variants)
        e.location = (x, y, 0); e.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); s = rnd.uniform(0.75, 1.25); e.scale = (s, s, s)
    # distant mountains: lumpy ridges far to the north
    B = Bank()
    for k in range(14):
        x = -2400 + k * 370 + rnd.uniform(-100, 100); y = rnd.uniform(1800, 2600)
        B["mountain"].sphere((x, y, -50), rnd.uniform(380, 620), scale=(1.4, 0.8, rnd.uniform(0.55, 0.9)), seg=16, rings=10, jitter=0.12, rnd=rnd)
    B.finish(M, coll, "Mountains")


# ============================================================ city fill (background blocks)
def city_fill(B, rnd):
    """low-detail houses filling the city to the south and on the flanks (rooftop sea seen from high + over the square)"""
    for bx in range(-300, 301, 52):
        for by in range(-40, -560, -48):
            if -72 < bx < 72 and by > -230: continue      # square + Rowan's street are built in detail
            if 50 <= bx <= 150 and by > -110: continue    # the stable yard
            for facing, start, length in (((0, -1), (bx - 20, by - 18), 40), ((0, 1), (bx + 20, by + 18), 40),
                                          ((-1, 0), (bx - 20, by + 18), 36), ((1, 0), (bx + 20, by - 18), 36)):
                house_row(B, rnd, start, facing, length, depth=10.0, floors=(2, 4), low=True)
    # flanks of the square beyond the detailed rows (east of the yard, west of the west row)
    for by in (-20, -70):
        house_row(B, rnd, (-75, by - 20), (1, 0), 40, depth=10, floors=(3, 4), low=True)
    # monumental landmarks: a civic hall with a dark hip roof and a bell tower, far south
    tower(B, -60, -330, 14, 14, 52, rnd)
    tower(B, 140, -420, 12, 12, 46, rnd)
    B["ashlar"].box2((40, -300, 0), (110, -260, 22))
    pavilion(B, 75, -280, 66, 36, 22, 8, rnd, bays=12)


# ============================================================ scene / look
def setup_scene(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"; cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO"     # no normal pass: fewer full-res buffers (15 GB container)
        cy.denoising_prefilter = "FAST"
    except Exception as ex: print("denoise cfg", ex)
    cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transmission_bounces = 2
    cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
    cy.blur_glossy = 1.0; cy.sample_clamp_indirect = 6.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x = 1920; sc.render.resolution_y = 1080
    sc.render.image_settings.file_format = "PNG"
    sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1
    try: cy.texture_limit_render = "2048"
    except Exception: pass
    vt = [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items]
    sc.view_settings.view_transform = "AgX" if "AgX" in vt else "Filmic"
    for lk in ("AgX - Medium High Contrast", "AgX - Base Contrast", "Medium High Contrast"):
        try: sc.view_settings.look = lk; break
        except Exception: pass
    sc.view_settings.exposure = 0.0
    # morning sun from the south-east, low (sunlit city face of the wall; the forest side in its shadow)
    sun_dir = Vector((0.52, -0.66, 0.42)).normalized()
    ld = bpy.data.lights.new("Sun", "SUN"); ld.energy = 4.2; ld.color = (1.0, 0.86, 0.68); ld.angle = R(1.2)
    sun = bpy.data.objects.new("Sun", ld); sc.collection.objects.link(sun)
    sun.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    for st in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING", "HOSEK_WILKIE"):
        try: sky.sky_type = st; break
        except Exception: pass
    try:
        sky.sun_elevation = math.asin(sun_dir.z); sky.sun_rotation = math.atan2(sun_dir.x, sun_dir.y) * -1 + math.pi / 2
        sky.sun_disc = False; sky.air_density = 1.4; sky.dust_density = 2.5; sky.altitude = 200
    except Exception as ex: print("sky", ex)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.35
    nt.links.new(sky.outputs[0], mix.inputs["A"]); mix.inputs["B"].default_value = (1.0, 0.93, 0.85, 1)
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
    # compositor: aerial perspective from the mist pass (depth haze, warm-cool), no painterly filter
    vl = sc.view_layers[0]; vl.use_pass_mist = True
    w.mist_settings.start = 25; w.mist_settings.depth = 900; w.mist_settings.falloff = "QUADRATIC"
    try:
        if hasattr(sc, "compositing_node_group"):
            tree = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); sc.compositing_node_group = tree
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = tree.nodes.new("NodeGroupOutput"); out_in = out.inputs[0]
        else:
            sc.use_nodes = True; tree = sc.node_tree; tree.nodes.clear()
            out = tree.nodes.new("CompositorNodeComposite"); out_in = out.inputs[0]
        rl = tree.nodes.new("CompositorNodeRLayers")
        mr = tree.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 1.0
        mr.inputs[3].default_value = 0.0; mr.inputs[4].default_value = 0.62; mr.clamp = True
        tree.links.new(rl.outputs["Mist"], mr.inputs[0])
        mx = tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        tree.links.new(mr.outputs[0], mx.inputs["Factor"]); tree.links.new(rl.outputs["Image"], mx.inputs["A"])
        mx.inputs["B"].default_value = (0.62, 0.66, 0.70, 1)
        tree.links.new(mx.outputs["Result"], out_in)
        print("COMPOSITOR OK")
    except Exception as ex:
        print("COMPOSITOR FAILED", ex)
    return sc


def key_visibility(sc):
    """objects with a 'shots' list render only on those shots' frames"""
    n = 0
    for o in bpy.data.objects:
        if "shots" not in o: continue
        shots = list(o["shots"])
        for s, f in FRAME.items():
            o.hide_render = s not in shots; o.hide_viewport = o.hide_render
            o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        n += 1
    print("per-shot objects", n)


# ============================================================ build
def build(samples=64, chars_on=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
    sc = setup_scene(samples)
    M = K.materials()
    M["paving"] = K.ground_material("Paving_Square", "cobblestone_large_01", 0.3, ruts=(0.0,))
    M["paving_street"] = K.ground_material("Paving_Street", "cobblestone_square", 0.45, ruts=(-10.0,))
    M["yard_ground"] = K.ground_material("Yard_Ground", "cobblestone_square", 0.5, ruts=(80.0, 88.0), tint="#7d6a52", val=0.6)
    M["road"] = K.pbr("Road_Old", "castle_wall_slates", 0.3, tint=srgb("#7d7a6c"), tint_amt=0.4, sat=0.5, val=0.8, grime=0.0, var=0.35)

    # characters first, in a near-empty scene: every bone edit re-evaluates the depsgraph, so pose all variants now
    CH = prepare_people() if chars_on else None
    C_arch = K.collection("Architecture"); C_ground = K.collection("Ground"); C_props = K.collection("Props")
    C_forest = K.collection("Forest"); C_crowd = K.collection("Crowd"); C_shot = K.collection("PerShot")

    # ---- ground
    G = Bank()
    G["paving"].box2((-60, -104, -0.3), (60, -12, 0.0))
    G["paving"].box2((-60, -12, -0.3), (-5.5, 0.0, 0.0)); G["paving"].box2((5.5, -12, -0.3), (60, 0.0, 0.0))
    G["paving_street"].box2((-16, -260, -0.3), (-4, -104, 0.0))
    G["paving_street"].box2((-700, -700, -0.32), (700, -104, -0.02)); G["paving_street"].box2((-700, -104, -0.32), (-60, 0, -0.02))
    G["paving_street"].box2((60, -104, -0.32), (700, 0, -0.02))
    G["yard_ground"].box2((60, -92, -0.29), (124, 0.0, 0.0))
    G["ground_forest"].box2((-3000, 10, -0.3), (3000, 4000, 0.0))
    G["road"].box2((-5.5, 0, -0.29), (5.5, 12, 0.01))
    # road beyond the gate: cracked slabs that wander and break up into roots
    y = 12.0
    while y < 700:
        xc = math.sin(y / 90) * 8
        w = 8.0 - min(3.5, y / 200)
        for k in range(int(w / 1.6)):
            if rnd.random() < 0.15 + y / 1400: continue
            x = xc - w / 2 + k * 1.6 + rnd.uniform(-0.1, 0.1)
            G["road"].box((x + 0.8, y + 0.8, 0.02 + rnd.uniform(-0.03, 0.04)), (1.5, 1.5, 0.12), rot=(rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(-6, 6)))
        y += 1.6
    G.finish(M, C_ground, "Ground")

    # ---- wall, gate, towers
    A = Bank()
    gatehouse(A, rnd)
    wall_run(A, 24, 720, rnd); wall_run(A, -720, -24, rnd)
    A.finish(M, C_arch, "Wall")
    gate_leaves(C_arch, M)

    # ---- square frontage
    H = Bank()
    # west row (facing +X) x=-52: admin station block near the wall, side street gap y -60..-68
    # (a +X-facing row runs north from its start; -X runs south; +Y runs west)
    house_row(H, rnd, (-52, -60.0), (1, 0), 32.0, floors=(3, 4), gf=("arcade", "shop"))
    house_row(H, rnd, (-52, -102.0), (1, 0), 34.0, floors=(3, 5))
    # east row (facing -X) x=52, archway to the yard at y -36..-44
    house_row(H, rnd, (52, -14.0), (-1, 0), 22.0, floors=(3, 4), gf=("shop", "arcade"))
    house_row(H, rnd, (52, -44.0), (-1, 0), 58.0, floors=(3, 5))
    # south row (facing +Y) y=-104, Rowan's street gap x -14..-6
    house_row(H, rnd, (-14.0, -104.0), (0, 1), 38.0, floors=(3, 5), awning=0.5)
    house_row(H, rnd, (52.0, -104.0), (0, 1), 58.0, floors=(3, 5), awning=0.5)
    # Rowan's street: narrow, timber-framed, jettied, shadowed (x -16..-4)
    house_row(H, rnd, (-16.0, -200.5), (1, 0), 96.0, depth=10, floors=(3, 4), timber=0.75, gf=("shop", "home"), awning=0.45)
    house_row(H, rnd, (-4.0, -104.5), (-1, 0), 96.0, depth=10, floors=(3, 4), timber=0.75, gf=("shop", "home"), awning=0.45)
    house_row(H, rnd, (-4.0, -201.0), (0, 1), 12.0, depth=10, floors=(4, 4), timber=1.0)
    # administrative station by the gate (west): arcaded, crest banner
    H.frame(frame_for(Vector((-50.0, -24.0)), (1, 0)))
    townhouse(H, rnd, 22.0, 12.0, 2, gf="arcade", wall="ashlar", roof="roof2", balcony=0, lit=0.0)
    H.frame(Matrix())
    # yard archway block (east row gap)
    H.frame(frame_for(Vector((52.0, -36.0)), (-1, 0)))
    K.arch_frame(H["ashlar"], 4.0, 0, 12.0, 8.0, 11.0, 5.6, 4.2)
    K.voussoirs(H["trim"], 4.0, 0, 5.6, 4.2, n=13, size=0.7, proud=0.15, depth=0.4)
    H["trim"].box2((-0.2, -0.3, 10.6), (8.2, 12.0, 11.2))
    H.frame(frame_for(Vector((52.0, -36.0)), (-1, 0)))
    zr = roof_gable(H, "roof", 0, 8.0, 12.0, 11.2, pitch=40, wall="ashlar")
    H.frame(Matrix())
    dais(H)
    barrier(H, -30.0, 30.0, -30.0)
    city_fill(H, rnd)
    yard(H, rnd)
    H.finish(M, C_arch, "Town")

    # ---- forest beyond the wall
    forest(C_forest, M, rnd)

    # ---- hero props (Tripo + Poly Haven CC0)
    for s in (-1, 1):   # colossal statues flanking the gate, facing the square
        K.place_prop(C_props, "statue", (s * 17.5, -19.5, 0), -90 + 180 * 0, size=23.0)
    rel = K.place_prop(C_props, "relief", (0, -12.9, 30.9), -90, size=11.8)
    if rel: rel.scale = (rel.scale[0] * 0.25, rel.scale[1], rel.scale[2])     # panel was 4 m deep at this size: 1 m
    K.place_prop(C_props, "bell", (-27.5, -21.0, 0), 0, size=7.0)
    # Tripo props face +X: west side rz 0, east side 180, south side (facing north) 90
    stalls = [("stall_veg", (-43, -50, 0), 0), ("stall_cloth", (-43, -40, 0), 0), ("stall_veg", (43, -60, 0), 180),
              ("stall_cloth", (43, -72, 0), 180), ("stall_veg", (-30, -97, 0), 90), ("stall_cloth", (20, -97, 0), 90),
              ("stall_veg", (-43, -86, 0), 0), ("stall_cloth", (43, -88, 0), 180)]
    for nm, loc, rz in stalls:
        K.place_prop(C_props, nm, loc, rz, size=3.6, axis="y")
    K.place_prop(C_props, "nutcart", (-24, -58, 0), 30, size=2.6, axis="x")
    # barrels / crates / baskets dressing (CC0)
    dress = [("Barrel_01", 1.0), ("wooden_barrels_01", 1.0), ("wooden_crate_01", 1.0), ("wooden_crate_02", 1.0),
             ("wicker_basket_01", 1.0), ("wicker_basket_02", 1.0), ("wooden_bucket_01", 1.0)]
    spots = [(-44.5, -46), (-44.5, -55), (44.5, -64), (44.5, -77), (-12.5, -99), (-6.5, -110), (-13.5, -122), (-5.2, -131),
             (-44.5, -80), (45, -20), (-45, -33), (30, -98), (-30, -99), (-13, -140), (-5, -150)]
    for (x, y) in spots:
        for k in range(rnd.randint(2, 4)):
            nm, s = rnd.choice(dress)
            K.place_prop(C_props, nm, (x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), 0), rnd.uniform(0, 360), s=s)
    # street lanterns on brackets along the frontages
    for (x, y, rz) in ((-51.4, -36, 90), (-51.4, -80, 90), (51.4, -60, -90), (51.4, -90, -90), (-15.4, -120, 90), (-4.6, -150, -90)):
        K.place_prop(C_props, "Lantern_01", (x, y, 3.2), rz, size=0.55)

    # ---- wagons: square (scene 02 convoy crossing / loaf), yard (scene 03), gate (200)
    WAG = 3.6          # wagon roof height (Tripo proportions: ~4.8 m long at this height)
    K.place_prop(C_shot, "wagon", (7.2, -35.9, 0), 96, size=WAG, axis="z", tag=["120"])
    K.place_prop(C_shot, "wagon", (-1.5, -39.2, 0), 8, size=WAG, axis="z", tag=["130", "140"])
    K.place_prop(C_shot, "wagon", (-9.0, -118.0, 0), 12, size=WAG, axis="z", tag=["010"])
    K.place_prop(C_props, "wagon", (79.0, -26.0, 0), 75, size=WAG, axis="z", tag=["140", "150", "160", "170", "180"])
    K.place_prop(C_props, "wagon", (87.0, -38.0, 0), 95, size=WAG, axis="z", tag=["150", "160", "170", "180"])
    K.place_prop(C_props, "wagon", (84.0, -52.0, 0), 90, size=WAG, axis="z", tag=["150", "160", "170", "180"])
    for k, (x, y) in enumerate(((0.0, -2.0), (0.4, -14.0), (0.0, -26.0))):
        K.place_prop(C_shot, "wagon", (x, y, 0), 90, size=WAG, axis="z", tag=["200"])

    # yard dressing: sacks, barrels, chicken cages, bread baskets
    Y = Bank()
    for (x, y) in ((76, -46), (78, -47.2), (91, -44), (92, -45.5), (80, -60), (88, -58), (73, -33)):
        for k in range(rnd.randint(3, 6)): sack(Y, (x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), 0), rnd.uniform(0.8, 1.1), rnd.uniform(0, 360))
    for (x, y) in ((81, -57.5), (90, -50), (75, -40)):
        chicken_cage(Y, (x, y, 0), 0, n=3)
    chicken(Y, (82.5, -44.0, 0), 140, "fabric_cream")        # the escapee, under the carriage
    for (x, y) in ((74, -56), (94, -54), (98, -24), (70, -64), (90, -68), (76, -18), (100, -40)):
        for k in range(rnd.randint(4, 8)): sack(Y, (x + rnd.uniform(-1.4, 1.4), y + rnd.uniform(-1.4, 1.4), 0), rnd.uniform(0.85, 1.1), rnd.uniform(0, 360))
    for (x, y) in ((102.5, -14), (102.5, -46), (101.5, -66), (66.5, -30)):     # hay piles under the eaves
        for k in range(5):
            Y["hay"].sphere((x + rnd.uniform(-1, 1), y + rnd.uniform(-1.5, 1.5), 0.2), rnd.uniform(0.7, 1.1), scale=(1.2, 1.4, 0.6), seg=14, rings=8, jitter=0.18, rnd=rnd)
    for (x, y) in ((97.0, -51.0), (77.5, -36.0), (92.0, -30.0)):
        chicken_cage(Y, (x, y, 0), 0, n=2)
        chicken_cage(Y, (x, y, 0.66), 0, n=2)
    for (x, y) in ((70, -48), (95, -62), (72, -20), (78, -64), (98, -34), (90, -20), (69, -56), (95, -46)):
        for k in range(4):
            K.place_prop(C_props, rnd.choice(("Barrel_01", "wooden_crate_01", "wicker_basket_01")), (x + rnd.uniform(-1.2, 1.2), y + rnd.uniform(-1.2, 1.2), 0), rnd.uniform(0, 360))
    # loaf: discarded under the carriage (130/140)
    LB = Bank(); loaf(LB, (0.3, -36.6, 0.08))
    for o in LB.finish(M, C_shot, "Loaf"): o["shots"] = ["130", "140"]
    # bread crate on the passing wagon (120)
    Y.finish(M, C_props, "YardDress")

    # ---- wagon interior pocket (190), built off-set at y=-2000 (canvas tunnel, sacks, crates, chickens)
    I = Bank(); ox, oy = 0.0, -2000.0
    I["wood"].box2((ox - 1.3, oy - 3.7, 0), (ox + 1.3, oy + 3.7, 0.12))
    for s in (-1, 1): I["wood"].box2((ox + s * 1.3 - 0.06, oy - 3.7, 0), (ox + s * 1.3 + 0.06, oy + 3.7, 0.7))
    for k in range(5):   # canvas hoops + canvas
        y = oy - 3.2 + k * 1.6
        pts = [(ox + 1.3 * math.cos(math.pi * j / 12), 0.7 + 1.5 * math.sin(math.pi * j / 12)) for j in range(13)]
        for (xa, za), (xb, zb) in zip(pts[:-1], pts[1:]):
            I["timber"].seg((xa, y, za), (xb, y, zb), 0.05)
    for j in range(12):
        a0, a1 = math.pi * j / 12, math.pi * (j + 1) / 12
        if j == 9: continue  # the gap: daylight sliver
        vs = [(ox + 1.36 * math.cos(a0), oy - 3.8, 0.7 + 1.56 * math.sin(a0)), (ox + 1.36 * math.cos(a0), oy + 3.8, 0.7 + 1.56 * math.sin(a0)),
              (ox + 1.36 * math.cos(a1), oy + 3.8, 0.7 + 1.56 * math.sin(a1)), (ox + 1.36 * math.cos(a1), oy - 3.8, 0.7 + 1.56 * math.sin(a1))]
        I["canvas"].add(vs + [(x * 1.0 + (0.03 if x > 0 else -0.03), y, z + 0.03) for x, y, z in vs], Batch._CF)
    I["canvas"].box2((ox - 1.4, oy + 3.75, 0), (ox + 1.4, oy + 3.85, 2.3))
    I["canvas"].box2((ox - 1.4, oy - 3.85, 0), (ox + 1.4, oy - 3.75, 2.3))
    for (x, y) in ((-0.85, 1.4), (-0.85, 2.1), (-0.8, 2.8), (0.85, 1.6), (0.9, 2.4), (0.0, 3.0), (-0.4, 3.1),
                   (-0.9, -0.6), (-0.95, -1.4), (0.9, 0.4), (0.95, -0.4), (-0.2, 1.6)):
        sack(I, (ox + x, oy + y, 0.12), rnd.uniform(0.95, 1.15), rnd.uniform(0, 360))
    for (x, y) in ((-0.5, 2.2), (0.5, 2.0), (-0.1, 2.6)):
        sack(I, (ox + x, oy + y, 0.72), rnd.uniform(0.9, 1.05), rnd.uniform(0, 360))
    for (x, y) in ((ox + 0.7, oy + 1.0 - 0.0), (ox - 0.85, oy - 2.4)):
        I["wood"].box2((x - 0.45, y - 0.4, 0.12), (x + 0.45, y + 0.4, 0.82))
    chicken_cage(I, (ox + 0.68, oy - 0.25, 0.12), 0, n=3)
    for o in I.finish(M, C_shot, "WagonInterior"): o["shots"] = ["190"]
    li = bpy.data.lights.new("CanvasSliver", "AREA"); li.energy = 900; li.size = 0.4; li.color = (1.0, 0.9, 0.75)
    lo = bpy.data.objects.new("CanvasSliver", li); C_shot.objects.link(lo)
    lo.location = (ox - 1.9, oy + 0.4, 2.6); lo.rotation_euler = (0, R(-50), 0); lo["shots"] = ["190"]
    lf = bpy.data.lights.new("CanvasFill", "POINT"); lf.energy = 15; lf.color = (1.0, 0.8, 0.6); lf.shadow_soft_size = 1.0
    lfo = bpy.data.objects.new("CanvasFill", lf); C_shot.objects.link(lfo); lfo.location = (ox, oy, 1.5); lfo["shots"] = ["190"]

    # ---- gate leaves angle per shot: open (0 deg rotation = closed plane; open = swung 88 deg into the passage)
    leaves = [o for o in bpy.data.objects if o.name.startswith("GateLeaf_") and o.name.endswith("_pivot")]
    for s, f in FRAME.items():
        ang = {"110": 30.0, "120": 0.0, "130": 0.0}.get(s, 88.0)
        for lv in leaves:
            side = -1 if "_L_" in lv.name else 1
            lv.rotation_euler = (0, 0, R(-side * ang)); lv.keyframe_insert("rotation_euler", frame=f)

    # ---- characters
    if chars_on:
        place_people(C_crowd, C_shot, CH)

    cams = cameras()
    key_visibility(sc)
    K.hide_sources()
    return sc, cams


# ============================================================ people
CIVIL = ["sec_woman_offended", "sec_woman_friend", "sec_merchant_horse", "sec_vegetable_merchant", "sec_nut_vendor",
         "sec_stable_supervisor", "sec_convoy_supervisor", "sec_convoy_driver", "sec_carpenter", "sec_musician",
         "sec_child_refugee", "sec_scout", "sec_elder_healer", "sec_teen_exile"]
GUARDS = ["guard_gate", "guard_cavalry", "guard_veteran", "sec_guard_elite"]
PRIS = ["sec_prisoner_elderly", "sec_prisoner_woman", "sec_prisoner_young"]
HEROES = ["rowan", "elara", "varen"]


CROWD_POSES = ("watch", "stand", "point", "haggle", "walk", "carry")
NEEDED = [(nm, p) for nm in CIVIL for p in CROWD_POSES] + [(nm, p) for nm in GUARDS for p in ("stand", "walk", "point")] + \
         [(nm, "walk") for nm in PRIS] + [("elara", p) for p in ("walk", "stand", "kneel")] + \
         [("varen", p) for p in ("stand", "walk")] + [("rowan", p) for p in ("crouch", "run", "stand", "walk", "haggle")]


def prepare_people():
    ch = K.load_chars(HEROES + GUARDS + PRIS + CIVIL + ["horse_black", "horse_mare"],
                      hi_res=HEROES + ["guard_gate", "sec_merchant_horse", "sec_stable_supervisor", "sec_woman_offended", "horse_mare"])
    pr = random.Random(5)
    t = time.time()
    for nm, p in NEEDED:
        K.variant(ch, nm, p, pr, lod=0.7 if nm in HEROES else (0.35 if nm in GUARDS + PRIS else 0.28))
    print(f"pose variants {len(NEEDED)} in {time.time() - t:.1f}s", flush=True)
    return ch


def place_people(C, CS, ch):
    pr = random.Random(11)
    P = lambda nm, loc, rz, pose="stand", **kw: K.place_char(kw.pop("coll", C), ch, nm, loc, rz, pose, pr, **kw)
    face_gate = 90       # character faces +X -> rz 90 faces +Y (the gate)
    # --- crowd behind the barrier (y -31.5 .. -80), densest at the front
    # keep-clear discs (x, y, r): in-crowd cameras, Rowan's marks, the horse corner, nut cart, stalls
    CLEAR = [(2.5, -61.5, 0.9), (1.6, -36.4, 1.6), (0.6, -31.4, 1.0), (13.0, -37.0, 3.2), (5.8, -32.2, 1.2),
             (1.4, -31.2, 0.8), (1.8, -37.5, 1.3), (9.8, -34.6, 1.4), (0.4, -31.8, 0.9), (-23.5, -58.5, 2.2),
             (3.6, -57.0, 0.7), (4.6, -55.9, 0.7)]
    WAGONS_LATE = [(2.0, -40.0, 3.4), (-1.5, -39.2, 3.4), (0.8, -34.0, 1.2), (-6.0, -43.0, 1.0), (-4.5, -42.5, 1.0),
                   (5.8, -35.0, 3.2), (0.4, -31.8, 2.2), (0.0, -36.0, 3.5), (0.0, -44.0, 3.5), (0.0, -52.0, 3.5)]
    early = [s for s in SHOT_IDS if s < "120"]
    # sight lines camera -> subject kept open (x0, y0, x1, y1, half-width)
    LINES = [(10.6, -40.2, 13.0, -36.9, 1.2), (15.2, -42.4, 12.2, -38.4, 1.3), (1.6, -36.4, 0.6, -31.4, 1.0),
             (5.8, -32.2, 1.4, -31.2, 0.9), (1.8, -37.5, 0.4, -31.8, 0.9), (9.8, -34.6, 0.4, -31.8, 1.0),
             (0.8, -34.0, 0.3, -36.6, 0.8), (-0.6, -36.1, 3.0, -37.6, 1.0), (-0.5, -36.0, -3.0, -60.0, 0.4)]
    def seg_d(x, y, x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0; t = max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        return math.hypot(x - x0 - t * dx, y - y0 - t * dy)
    clear = lambda x, y, zones: any(math.hypot(x - a, y - b) < r for a, b, r in zones) or \
        any(seg_d(x, y, *l[:4]) < l[4] for l in LINES)
    n = 0
    for row in range(44):
        y = -31.6 - row * 1.1 - pr.uniform(0, 0.3)
        dens = max(0.3, 1.0 - row * 0.018)
        x = -40.0 + pr.uniform(0, 0.6)
        while x < 40.0:
            xx = x + pr.uniform(-0.2, 0.2); yy = y + pr.uniform(-0.3, 0.3)
            if pr.random() < dens and not clear(xx, yy, CLEAR):
                nm = pr.choice(CIVIL)
                pose = pr.choice(("watch", "watch", "stand", "stand", "point", "haggle"))
                rz = face_gate + pr.uniform(-25, 25) + (180 if pr.random() < 0.06 else 0)
                # after the gates close (120-140) most of the crowd has gone; the rest drift away
                stays = pr.random() < 0.22 and not clear(xx, yy, WAGONS_LATE)
                P(nm, (xx, yy, 0), rz, pose, s=pr.uniform(0.95, 1.06), tag=None if stays else early)
                n += 1
            x += pr.uniform(0.6, 0.9)
    print("crowd", n)
    late = ["120", "130", "140", "200"]
    for k in range(45):   # the crowd breaking up: people walking away south / to the stalls
        x = pr.uniform(-36, 36); y = pr.uniform(-75, -38)
        if clear(x, y, WAGONS_LATE + CLEAR): continue
        P(pr.choice(CIVIL), (x, y, 0), -90 + pr.uniform(-50, 50), pr.choice(("walk", "walk", "carry", "haggle")), tag=late)
    for (x, y, rz) in ((-7.5, -30.6, -20), (-6.6, -31.4, 150)):   # two soldiers joking on the way back
        P(pr.choice(GUARDS[:3]), (x, y, 0), rz, "haggle", tag=["120", "130", "140"])
    # people standing on crates at the back, edges of the square, vendors
    for (x, y) in ((-26, -70), (24, -74), (-12, -79)):
        K.place_prop(C, "wooden_crate_01", (x, y, 0), pr.uniform(0, 90), size=0.7)
        P(pr.choice(CIVIL), (x, y, 0.7), face_gate, "watch")
    for k in range(40):   # ordinary business continues at the edges
        side = pr.choice((-1, 1))
        x = side * pr.uniform(38, 47); y = pr.uniform(-100, -34)
        P(pr.choice(CIVIL), (x, y, 0), pr.uniform(0, 360), pr.choice(("haggle", "walk", "carry", "stand")))
    for k in range(18):
        x = pr.uniform(-48, 48); y = pr.uniform(-101, -84)
        P(pr.choice(CIVIL), (x, y, 0), pr.uniform(0, 360), pr.choice(("walk", "carry", "stand")))
    P("sec_nut_vendor", (-23.0, -59.5, 0), 20, "haggle")
    # --- guards: barrier line, gate, dais
    x = -29.0
    while x <= 29.0:
        if abs(x) > 1.5:
            P(pr.choice(GUARDS[:3]), (x, -29.2, 0), -90 + pr.uniform(-10, 10), "stand", lod=0.4)
        x += 3.2
    for (x, y, rz) in ((-4.2, -13.5, 0), (4.2, -13.5, 180), (-4.6, -6.5, 0), (4.6, -6.5, 180), (-9, -17, 60), (9, -17, 120),
                       (-17.5, -18.5, -90), (-13.5, -20.5, -60)):
        P(pr.choice(GUARDS), (x, y, 0 if y < -18.9 or x > -12 else 0), rz, "stand", lod=0.5)
    P("guard_veteran", (-18.5, -22.0, 1.4), -45, "stand", lod=0.5)          # on the dais
    P("sec_guard_elite", (-14.5, -24.5, 1.4), 0, "stand", lod=0.5)
    # --- prisoners being escorted into the passage + Elara (red scarf) + Varen
    for nm, (x, y), pose in (("sec_prisoner_elderly", (-1.6, -6.0), "walk"), ("sec_prisoner_woman", (1.4, -8.6), "walk"),
                             ("sec_prisoner_young", (-1.0, -11.0), "walk")):
        P(nm, (x, y, 0), face_gate + pr.uniform(-8, 8), pose, lod=0.6, tag=[s for s in SHOT_IDS if s < "140"])
    P("sec_prisoner_elderly", (-2.0, 8.0, 0), face_gate, "walk", lod=0.6, tag=["110"])
    P("elara", (1.0, -15.0, 0), face_gate, "walk", lod=1.0, tag=["010", "020", "030", "040", "050"])
    P("elara", (0.9, -15.2, 0), -95, "stand", lod=1.0, tag=["060", "070"])            # turned toward Rowan's voice
    P("elara", (0.0, -20.6, 0), -90, "kneel", lod=1.0, tag=["080", "090"])
    P("elara", (0.0, -18.6, 0), 95, "walk", lod=1.0, tag=["100"])
    P("elara", (0.6, 14.0, 0), face_gate - 160, "walk", lod=1.0, tag=["110"])          # beyond the gate, looking back
    P("varen", (6.5, -9.5, 0), -110, "stand", lod=1.0, tag=[s for s in SHOT_IDS if s < "140"])
    P("varen", (72.0, -39.0, 0), -30, "walk", lod=1.0, tag=["170"])
    for (x, y) in ((70.8, -40.2), (71.2, -37.6)):
        P("guard_cavalry", (x, y, 0), -30, "walk", lod=0.6, tag=["170"])
    P("sec_convoy_supervisor", (73.8, -41.6, 0), 150, "haggle", lod=0.8, tag=["170"])
    P("sec_convoy_supervisor", (-4.5, -42.5, 0), 0, "haggle", lod=0.8, tag=["130"])
    P("varen", (-6.0, -43.0, 0), 180, "stand", lod=1.0, tag=["130"])
    # --- the horse + merchant + guard conversation at the barrier edge (030/040)
    P("horse_black", (13.0, -36.5, 0), 0, None, lod=0.5)
    P("sec_merchant_horse", (14.6, -34.8, 0), -150, "haggle", lod=1.0)
    P("guard_gate", (11.4, -34.4, 0), -40, "stand", lod=1.0, tag=["010", "020", "030", "050", "060", "070", "080", "090", "100", "110", "120", "130"])
    # --- ROWAN per shot (1.50 m)
    R_ = lambda loc, rz, pose, shots: P("rowan", loc, rz, pose, lod=1.0, tag=shots)
    R_((13.0, -36.9, 0), 90, "crouch", ["030"])                     # crawling under the horse
    R_((12.4, -38.6, 0.25), 60, "run", ["040"])                     # lifted by the guard
    P("guard_gate", (11.6, -39.2, 0), 30, "point", lod=1.0, tag=["040"])
    R_((0.6, -31.4, 0), face_gate, "run", ["050"])                  # breaks through to the front, back to camera
    R_((1.4, -31.2, 0), 100, "run", ["070"])                        # between two soldiers
    R_((0.1, -22.4, 0), 90, "run", ["080"])                         # runs into her arms
    R_((0.0, -21.2, 0), 90, "stand", ["090", "100"])
    R_((0.4, -31.8, 0), face_gate, "stand", ["110", "120", "130"])
    P("guard_cavalry", (1.2, -32.6, 0), face_gate + 20, "stand", lod=0.8, tag=["110", "120", "130"])
    R_((1.25, -36.75, 0), 180, "crouch", ["140"])
    R_((64.6, -40.3, 0), -8, "walk", ["150"])                        # entering the yard
    R_((83.0, -48.6, 0), 0, "haggle", ["160"])                       # harnessing the mare
    R_((83.9, -46.4, 0), 160, "haggle", ["170"])
    R_((86.0, -54.4, 0), 135, "crouch", ["180"])                      # slipping round the tail to climb in
    P("sec_stable_supervisor", (80.8, -47.8, 0), -20, "haggle", lod=1.0, tag=["160"])
    P("sec_stable_supervisor", (72.0, -30.0, 0), 0, "point", lod=0.8, tag=["150", "170", "180"])
    R_((-0.2, -1999.6, 0.12), -90, "crouch", ["190"])
    P("horse_mare", (83.0, -47.0, 0), 90, None, lod=0.6)
    # yard workers
    YCLEAR = [(83.5, -48.0, 4.0), (80.0, -43.5, 1.6), (76.5, -41.6, 1.6), (85.0, -45.8, 1.4), (60.6, -38.6, 2.5), (65.5, -40.5, 1.5), (78.8, -52.2, 1.5), (87.5, -47.2, 1.5),
              (88.0, -58.5, 2.0), (72.5, -39.5, 3.0), (84.0, -52.0, 3.2), (87.0, -38.0, 3.2), (79.0, -26.0, 3.2)]
    for k in range(70):
        x = pr.uniform(68, 103); y = pr.uniform(-72, -10)
        if any(math.hypot(x - a, y - b) < r for a, b, r in YCLEAR): continue
        P(pr.choice(("sec_convoy_driver", "sec_carpenter", "sec_scout", "sec_teen_exile", "sec_stable_supervisor", "sec_woman_friend")),
          (x, y, 0), pr.uniform(0, 360), pr.choice(("carry", "carry", "walk", "haggle", "stand")))
    for (x, y, rz) in ((112.0, -20.0, 180), (112.0, -34.0, 180), (112.0, -60.0, 180)):
        P("horse_mare" if pr.random() < 0.5 else "horse_black", (x, y, 0), rz, None, lod=0.5)
    # convoy at the gate (200): drivers, citizens stepping aside
    for (x, y) in ((1.6, 1.5), (1.8, -10.5), (1.5, -22.5)):
        P("sec_convoy_driver", (x, y, 1.6), 90, "stand", lod=0.4, tag=["200"])
    # street (010): vegetable man, pedestrians
    P("sec_vegetable_merchant", (-11.6, -126.0, 0), -70, "carry", lod=1.0, tag=["010"])
    for k in range(10):
        P(pr.choice(CIVIL), (pr.uniform(-14.5, -5.5), pr.uniform(-170, -106), 0), pr.choice((90, -90, 0, 180)) + pr.uniform(-20, 20),
          pr.choice(("walk", "carry", "haggle")))
    # 020: the gossiping women in Rowan's path
    P("sec_woman_offended", (3.6, -57.0, 0), -20, "haggle", lod=1.0, tag=["020"])
    P("sec_woman_friend", (4.6, -55.9, 0), -160, "point", lod=1.0, tag=["020"])
    K.finish_chars(ch)


# ============================================================ cameras (shotlist.py scenes 01-03)
def cameras():
    C = []
    def cam(sid, lens, loc, look, fstop=None, roll=0):
        o = K.camera(f"CAM_{sid}", lens, loc, look, fstop, roll=roll); C.append(o); return o
    # 01 The Sentence
    cam("010", 26, (-10.6, -132.0, 1.42), (-9.0, -40.0, 9.0), roll=-2)           # POV street: wall over rooftops, wagon crossing
    cam("020", 26, (2.5, -61.5, 1.40), (4.8, -40.0, 2.2), roll=3)              # POV crowd: shoulders, the women
    cam("030", 28, (10.6, -40.2, 0.45), (13.4, -35.8, 1.0), fstop=4.0)          # near-ground 3/4: Rowan under the horse
    cam("040", 40, (15.2, -42.4, 1.25), (12.2, -38.2, 1.35), fstop=3.2)         # MCU 3/4: guard lifts Rowan
    cam("050", 24, (1.6, -36.4, 1.15), (0.2, -4.0, 10.5))                      # EWS low behind Rowan: gate revealed
    # 02 The Last Goodbye
    cam("060", 65, (2.6, -18.6, 1.50), (0.95, -15.2, 1.52), fstop=2.2)          # MCU Elara, front-right
    cam("070", 35, (5.8, -32.2, 1.0), (0.8, -29.0, 1.4), fstop=4.0)             # low lateral: Rowan between soldiers
    cam("080", 35, (0.55, -19.45, 1.42), (-0.3, -30.0, 0.85), fstop=4.0)        # OTS above kneeling Elara: Rowan runs in
    cam("090", 85, (3.4, -22.2, 1.12), (0.0, -20.9, 1.2), fstop=2.4)           # 2-shot CU, shallow
    cam("100", 50, (-0.6, -24.6, 1.42), (0.2, -17.0, 1.55), fstop=3.0)          # MS behind Rowan: Elara, Varen behind
    cam("110", 24, (1.8, -37.5, 1.55), (0.0, 0.0, 12.0))                       # WS from the city: gates closing
    cam("120", 35, (9.8, -34.6, 1.35), (0.0, -33.2, 1.6))                      # MWS Rowan's side; wagon wipes frame
    cam("130", 50, (0.8, -34.0, 0.32), (0.4, -36.6, 0.15), fstop=2.8)           # loaf under the wheels
    # 03 The Offering
    cam("140", 50, (-0.55, -36.15, 0.15), (3.0, -37.6, 0.3), fstop=5.6)          # ECU ground 15 cm: loaf, Rowan's reach
    cam("150", 24, (61.0, -38.8, 2.3), (86.0, -44.0, 2.4))                     # WS behind Rowan into the yard
    cam("160", 50, (78.8, -52.2, 1.5), (82.4, -47.6, 1.45), fstop=3.0)          # 2-shot: supervisor + Rowan + mare
    cam("170", 85, (87.5, -47.2, 1.6), (72.4, -39.6, 1.6), fstop=2.8)           # LONG past the mare's neck: Varen
    cam("180", 35, (88.0, -58.5, 2.5), (83.6, -49.5, 1.3))                     # high 3/4 behind the carriage
    cam("190", 28, (0.05, -2002.9, 0.95), (-0.2, -1999.6, 0.55), fstop=4.0)       # inside the covered wagon
    cam("200", 24, (-46.0, -150.0, 62.0), (0.0, -10.0, 10.0))                  # EWS high over the square to the gate
    return C


def render(sc, shots, pct, outdir=OUT, bands=1):
    """bands > 1: render horizontal bands (border + crop) and stitch them with a feathered overlap. The full-res OIDN
    denoise of the whole frame does not fit next to this scene in the 15 GB cloud container; bands halve it."""
    os.makedirs(outdir, exist_ok=True)
    sc.render.resolution_percentage = pct
    for s in shots:
        sc.frame_set(FRAME[s])
        sc.camera = bpy.data.objects[f"CAM_{s}"]
        final = os.path.join(outdir, f"town_gate_{s}.png")
        t = time.time()
        if bands <= 1:
            sc.render.use_border = False
            sc.render.filepath = final; bpy.ops.render.render(write_still=True)
        else:
            H = int(sc.render.resolution_y * pct / 100); W = int(sc.render.resolution_x * pct / 100)
            ov = 24 / H   # overlap (fraction of height)
            parts = []
            for b in range(bands):
                y0 = max(0.0, b / bands - ov); y1 = min(1.0, (b + 1) / bands + ov)
                sc.render.use_border = True; sc.render.use_crop_to_border = True
                sc.render.border_min_x, sc.render.border_max_x = 0.0, 1.0
                sc.render.border_min_y, sc.render.border_max_y = y0, y1
                p = final.replace(".png", f"_band{b}.png"); sc.render.filepath = p
                bpy.ops.render.render(write_still=True); parts.append((p, y0, y1))
            stitch(parts, W, H, final)
            sc.render.use_border = False
        print(f"RENDERED {s} {time.time() - t:.1f}s", flush=True)


def stitch(parts, W, H, out):
    """stack border-rendered bands (bottom-up border coords) into one image, feathering the overlaps"""
    import numpy as np
    acc = np.zeros((H, W, 4), np.float32); wsum = np.zeros((H, 1, 1), np.float32)
    for p, y0, y1 in parts:
        im = bpy.data.images.load(p); w, h = im.size
        px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)        # rows bottom-up
        r0 = int(round(y0 * H)); r0 = min(r0, H - h) if y1 >= 1 else r0; r1 = min(H, r0 + h)
        px = px[: r1 - r0]; h = r1 - r0
        wt = np.ones((h, 1, 1), np.float32); f = min(48, h // 4)
        if y0 > 0: wt[:f, 0, 0] = np.linspace(0, 1, f)
        if y1 < 1: wt[-f:, 0, 0] = np.linspace(1, 0, f)
        acc[r0:r1, :w] += px * wt; wsum[r0:r1] += wt
        bpy.data.images.remove(im); os.remove(p)
    acc /= np.maximum(wsum, 1e-6)
    img = bpy.data.images.new("stitch", W, H, alpha=True)
    img.pixels[:] = acc.ravel(); img.filepath_raw = out; img.file_format = "PNG"; img.save()
    bpy.data.images.remove(img)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    smp = int(a[a.index("--samples") + 1]) if "--samples" in a else 64
    out = a[a.index("--out") + 1] if "--out" in a else OUT
    t = time.time()
    sc, cams = build(smp, chars_on="--nochars" not in a)
    print(f"BUILD {time.time() - t:.1f}s", flush=True)
    if "--nosave" not in a:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(K.HERE, "town_gate.blend"), compress=True)
    if a and a[0] == "render":
        shots = SHOT_IDS if len(a) < 2 or a[1] == "all" else a[1].split(",")
        render(sc, shots, pct, out, bands=int(a[a.index("--bands") + 1]) if "--bands" in a else (2 if pct > 60 else 1))
