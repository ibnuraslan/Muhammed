"""TOMAS - the executioner's son (original character, Film 001 bible).
19 years old, ~174 cm, thin, narrow shoulders, long neck. Soft oval face, big frightened eyes, straight
brows, bruise + graze on the LEFT cheekbone, mud on the face, small scar under the chin.
Messy thick dark-brown hair (sculpted locks over forehead and ears). Dirty torn off-white linen shirt
(open collar, loose sleeves) -> rope belt -> brown trousers, bare muddy feet. Wrists tied with rope
behind his back. Optional black sack-cloth prisoner hood: build(hooded=True).

Style: stylised and painted, not realistic. build() returns (body, rig)."""
import os, sys, math, random
import bpy
import bmesh
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from mpfb_tools import build_human, equip
from stylize import restyle_materials, attach, extract_region
from look import toon, flat
from costume_tomas import (Shaped, shell, overlay, weave, paint_marks, lock_mesh, bind_nearest, bone_parent,
                           to_mesh, add_armature, alpha_card_material)

MACRO = {
    "gender": 1.0, "age": 0.43, "muscle": 0.38, "weight": 0.22, "height": 0.5, "proportions": 0.85,
    "race": {"caucasian": 0.7, "asian": 0.1, "african": 0.2},
}
EXPR = "expression/units/caucasian/"
FACE = {   # soft oval face, big eyes, straight brows, long neck, narrow shoulders
    "head/head-oval": 0.6,
    "chin/chin-height-decr": 0.3,
    "head/head-scale-vert-decr": 0.15,
    "head/head-scale-horiz-decr": 0.15,
    "chin/chin-width-decr": 0.4,
    "chin/chin-prominent-decr": 0.2,
    "cheek/l-cheek-volume-decr": 0.3, "cheek/r-cheek-volume-decr": 0.3,
    "cheek/l-cheek-bones-incr": 0.3, "cheek/r-cheek-bones-incr": 0.3,
    "eyes/l-eye-scale-incr": 0.9, "eyes/r-eye-scale-incr": 0.9,
    "eyes/l-eye-height2-incr": 0.6, "eyes/r-eye-height2-incr": 0.6,
    "eyes/l-eye-height1-incr": 0.4, "eyes/r-eye-height1-incr": 0.4,
    "eyes/l-eye-height3-incr": 0.3, "eyes/r-eye-height3-incr": 0.3,
    "eyebrows/eyebrows-trans-up": 0.2,
    "nose/nose-scale-horiz-decr": 0.3,
    "nose/nose-point-width-decr": 0.4,
    "mouth/mouth-scale-horiz-decr": 0.15,
    "mouth/mouth-lowerlip-volume-incr": 0.3,
    "neck/neck-scale-vert-incr": 0.7,
    "neck/neck-scale-horiz-decr": 0.4,
    "torso/measure-shoulder-dist-decr": 0.6,
    "torso/torso-scale-horiz-decr": 0.3,
    # fear: inner brows up, eyes wide, lips parted
    EXPR + "eyebrows-left-inner-up": 0.85, EXPR + "eyebrows-right-inner-up": 0.85,
    EXPR + "eye-left-opened-up": 0.35, EXPR + "eye-right-opened-up": 0.35,
    EXPR + "mouth-open": 0.05,
}
PAL = {
    "skin": (0.42, 0.25, 0.15), "skin_shadow": (0.15, 0.065, 0.06), "rim": (1.0, 0.66, 0.45),
    "brow": (0.06, 0.035, 0.025), "lash": (0.03, 0.02, 0.02),
    "hair": (0.021, 0.012, 0.008), "hair_sh": (0.004, 0.003, 0.004), "hair_hi": (0.075, 0.045, 0.03),
    "linen": (0.27, 0.235, 0.175), "linen_sh": (0.075, 0.07, 0.085), "dirt": (0.10, 0.075, 0.045),
    "trousers": (0.10, 0.06, 0.035), "trousers_sh": (0.025, 0.018, 0.022),
    "rope": (0.36, 0.27, 0.15), "rope_sh": (0.09, 0.06, 0.05),
    "hood": (0.04, 0.037, 0.046), "hood_sh": (0.008, 0.008, 0.014),
}


def _smooth01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build(hooded=None, bound=True, seed=7):
    if hooded is None:
        hooded = bool(os.environ.get("TOMAS_HOODED"))
    random.seed(seed)
    body, rig = build_human("Tomas", MACRO, FACE)
    parts = equip(body, skin=None, eyes="brown", eyebrows="eyebrow001", eyelashes="eyelashes01", hair=None)
    skin = restyle_materials(body, parts, PAL)
    D = "/root/.config/blender/5.3/extensions/.user/user_default/mpfb/data"
    if parts.get("eyelashes"):
        parts["eyelashes"].data.materials.clear()
        parts["eyelashes"].data.materials.append(alpha_card_material("Tomas_lashes", PAL["lash"], D + "/eyelashes/eyelashes01/eyelashes01.png", 0.22))
    if parts.get("eyebrows"):
        parts["eyebrows"].data.materials.clear()
        parts["eyebrows"].data.materials.append(alpha_card_material("Tomas_brows", PAL["brow"], D + "/eyebrows/eyebrow001/eyebrow001.png", 0.25))
    S = Shaped(body)

    # ---------------------------------------------------------- landmarks (shaped body)
    hlo, hhi = S.bbox(["head"])
    hc = (hlo + hhi) / 2
    sx, sy, sz = (hhi - hlo) / 2
    eL = S.bbox(["helper-l-eye"], 0.5, helpers=True)
    eR = S.bbox(["helper-r-eye"], 0.5, helpers=True)
    eyeL, eyeR = (eL[0] + eL[1]) / 2, (eR[0] + eR[1]) / 2
    eye_z = (eyeL.z + eyeR.z) / 2
    elo, ehi = S.bbox(["ears"], 0.5) if "ears" in S.names else (hlo, hhi)
    ear_mid = (elo.z + ehi.z) / 2
    nlo, nhi = S.bbox(["neck"])
    lip = S.bbox(["lips"], 0.5)
    mouth_z = (lip[0].z + lip[1].z) / 2
    pb = rig.pose.bones
    hipz = pb["upperleg01.L"].head.z
    kneez = pb["lowerleg01.L"].head.z
    chestz = pb["spine02"].head.z if "spine02" in pb else hipz + 0.35
    side_L = 1 if pb["upperarm01.L"].head.x > 0 else -1
    print("LANDMARKS head", [round(v, 3) for v in hlo], [round(v, 3) for v in hhi], "eyeL", [round(v, 3) for v in eyeL],
          "ear", round(elo.z, 3), round(ehi.z, 3), "neck", round(nlo.z, 3), round(nhi.z, 3), "hip", round(hipz, 3),
          "knee", round(kneez, 3), "chest", round(chestz, 3), "sideL", side_L)

    # ---------------------------------------------------------- painted marks on the skin
    fy = hlo.y
    cheek = Vector((eyeL.x + side_L * 0.004, 0, eyeL.z - 0.026))
    loc, nrm, _, _ = S.bvh.ray_cast(Vector((cheek.x, fy - 0.3, cheek.z)), Vector((0, 1, 0)))
    cheek = loc if loc else Vector((cheek.x, fy + 0.02, cheek.z))
    forehead = S.bvh.ray_cast(Vector((hc.x - side_L * 0.03, fy - 0.3, eye_z + 0.05)), Vector((0, 1, 0)))[0]
    cheek2 = S.bvh.ray_cast(Vector((eyeR.x - side_L * 0.01, fy - 0.3, eyeR.z - 0.04)), Vector((0, 1, 0)))[0]
    jaw = S.bvh.ray_cast(Vector((hc.x - side_L * 0.035, fy - 0.3, mouth_z - 0.03)), Vector((0, 1, 0)))[0]
    marks = [
        # bruise painted in layers: yellow-green fading edge -> blue-violet -> dark plum core
        {"c": cheek + Vector((side_L * 0.004, 0, -0.002)), "r": Vector((0.033, 0.04, 0.025)), "col": (0.40, 0.36, 0.12), "a": 0.6, "front": True},
        {"c": cheek, "r": Vector((0.022, 0.03, 0.017)), "col": (0.19, 0.08, 0.23), "a": 1.1, "front": True},
        {"c": cheek + Vector((side_L * 0.003, 0, 0.002)), "r": Vector((0.013, 0.03, 0.01)), "col": (0.20, 0.03, 0.09), "a": 1.8, "front": True},
        {"c": forehead, "r": Vector((0.02, 0.03, 0.012)), "col": (0.28, 0.18, 0.10), "a": 0.7, "front": True},   # mud
        {"c": jaw, "r": Vector((0.025, 0.03, 0.012)), "col": (0.28, 0.18, 0.10), "a": 0.6, "front": True},
        {"c": cheek2, "r": Vector((0.018, 0.03, 0.01)), "col": (0.26, 0.17, 0.09), "a": 0.55, "front": True},
        {"c": Vector((0, 0, 0.0)), "r": Vector((2.0, 2.0, 0.16)), "col": (0.22, 0.14, 0.08), "a": 0.9},          # muddy feet
    ]
    paint_marks(body, skin, S, marks)
    # small scar under the chin
    scar = flat("Tomas_scar", (0.75, 0.45, 0.38))
    chin_pt = S.bvh.ray_cast(Vector((hc.x + side_L * 0.01, hlo.y + 0.03, hlo.z - 0.2)), Vector((0, 0, 1)))[0]

    head_items = []
    graze = flat("Tomas_graze", (0.40, 0.07, 0.05))
    # a few short, uneven scratches across the cheekbone (not parallel stripes)
    for k, (dz, dx0, dx1, rise, bend) in enumerate(((0.007, 0.0, 0.013, 0.004, 0.0015), (0.002, 0.003, 0.010, 0.006, -0.001),
                                                    (-0.002, -0.002, 0.016, 0.002, 0.002), (-0.007, 0.006, 0.012, 0.007, 0.0))):
        pts = []
        for t in (0.0, 0.5, 1.0):
            x = cheek.x + side_L * (dx0 + (dx1 - dx0) * t)
            z = cheek.z + dz + rise * t + bend * math.sin(math.pi * t)
            h = S.bvh.ray_cast(Vector((x, fy - 0.3, z)), Vector((0, 1, 0)))[0]
            if h:
                pts.append(h + Vector((0, -0.0012, 0)))
        if len(pts) == 3:
            head_items.append(tube("Tomas_graze%d" % k, pts, 0.00045 + 0.0001 * (k % 2), graze))

    # ---------------------------------------------------------- hair
    hair_mat = toon("Tomas_hair", PAL["hair"], PAL["hair_sh"], hi=PAL["hair_hi"], rim=(0.9, 0.6, 0.4), rim_amt=0.35, paint=0.1)
    hair_objs, hair_bvh = make_hair(S, hc, hlo, hhi, eye_z, ear_mid, elo, ehi, mouth_z, hair_mat, side_L, flyaways=not hooded)
    head_items += hair_objs

    # ---------------------------------------------------------- shirt
    linen = toon("Tomas_linen", PAL["linen"], PAL["linen_sh"], rim_amt=0.25, paint=0.12)
    overlay(linen, PAL["dirt"], scale=3.0, lo=0.47, hi=0.62, amount=0.8, seed=1.3)
    overlay(linen, PAL["dirt"], scale=1.2, lo=0.3, hi=0.75, amount=0.45, seed=6.6, coord="Object")
    overlay(linen, (0.30, 0.25, 0.18), scale=9.0, lo=0.55, hi=0.62, amount=0.45, seed=4.1)
    neck_base = nlo.z
    cx = hc.x

    def shirt_keep(i):
        co, g = S.co[i], S.g[i]
        if S.gsum(i, ["neck", "head", "jaw"]) > 0.3:
            return False
        if co.z < hipz - 0.045 + noise.noise(co * 14) * 0.035:
            return False
        if S.gsum(i, ["lowerarm02", "wrist", "finger", "metacarpal"]) > 0.4 + noise.noise(co * 18 + Vector((3, 1, 2))) * 0.3:
            return False
        dz = co.z - (neck_base - 0.12)
        if dz > 0 and S.n[i].y < -0.1 and abs(co.x - cx) < dz * 0.45 + 0.008:
            return False                       # open V collar
        # tear: a ragged hole on the right side of the belly
        # tear: a ragged diagonal rip on the right flank
        hole = Vector((cx - side_L * 0.075, 0, hipz + 0.16))
        dv = Vector((co.x, 0, co.z)) - hole
        along = dv.x * 0.8 + dv.z * 0.6
        across = -dv.x * 0.6 + dv.z * 0.8
        wid = 0.009 * max(0.0, 1 - (along / 0.05) ** 2) + noise.noise(co * 40) * 0.004
        if S.n[i].y < 0.1 and abs(along) < 0.05 and abs(across) < wid:
            return False
        return True

    def shirt_off(i):
        co = S.co[i]
        loose = _smooth01((chestz - co.z) / 0.35)
        return 0.011 + 0.014 * loose + 0.016 * S.gsum(i, ["lowerarm"]) + 0.006 * S.gsum(i, ["upperarm"])

    def shirt_folds(co, n):
        k = _smooth01((chestz - co.z) / 0.3)
        a = math.atan2(co.x - cx, co.y)
        return n * (math.sin(a * 7 + noise.noise(co * 6) * 2) * 0.006 * k)

    overlay(linen, (0.07, 0.05, 0.03), scale=8.0, lo=0.6, hi=0.66, amount=0.7, seed=3.3)     # grime spots
    shirt = shell(S, "Tomas_shirt", shirt_keep, shirt_off, linen, rig, thickness=0.005, smooth=4, clear=0.008,
                  folds=shirt_folds)

    # ---------------------------------------------------------- trousers
    trou = toon("Tomas_trousers", PAL["trousers"], PAL["trousers_sh"], rim_amt=0.25, paint=0.12)
    overlay(trou, (0.17, 0.12, 0.07), scale=4.0, lo=0.52, hi=0.66, amount=0.7, seed=2.2)      # worn, faded patches
    overlay(trou, (0.035, 0.025, 0.015), scale=7.0, lo=0.56, hi=0.64, amount=0.8, seed=5.5)    # dark mud / grime stains
    overlay(trou, (0.24, 0.18, 0.11), scale=2.2, lo=0.62, hi=0.75, amount=0.5, seed=9.1, coord="Object")  # dusty knees

    def trou_keep(i):
        co = S.co[i]
        if co.z > hipz + 0.11:
            return False
        if S.gsum(i, ["wrist", "finger", "metacarpal", "lowerarm", "upperarm"]) > 0.2:
            return False
        cut = kneez - 0.17 + noise.noise(co * 16) * 0.03
        return co.z > cut

    def trou_off(i):
        co = S.co[i]
        return 0.007 + 0.012 * _smooth01((kneez + 0.05 - co.z) / 0.2)

    trousers = shell(S, "Tomas_trousers", trou_keep, trou_off, trou, rig, thickness=0.005, smooth=3, clear=0.006)

    # ---------------------------------------------------------- rope belt
    rope = toon("Tomas_rope", PAL["rope"], PAL["rope_sh"], rim_amt=0.3, paint=0.15)
    overlay(rope, (0.18, 0.12, 0.07), scale=60.0, lo=0.45, hi=0.6, amount=0.6, coord="Object", stretch=(1, 1, 1))
    zb = hipz + 0.085
    tc = Vector((cx, sum(S.co[i].y for i in range(0, len(S.co), 50)) / len(range(0, len(S.co), 50)), zb))
    tlo = [S.co[i] for i in range(len(S.co)) if abs(S.co[i].z - zb) < 0.01 and abs(S.co[i].x - cx) < 0.2 and not S.helper[i]]
    tc.y = (min(p.y for p in tlo) + max(p.y for p in tlo)) / 2
    pts = []
    for k in range(40):
        a = 2 * math.pi * k / 40
        d = Vector((math.sin(a), -math.cos(a), 0))
        hit = S.bvh.ray_cast(tc + d * 0.4, -d)[0]
        r = (hit - tc).length if hit else 0.14
        pts.append(tc + d * (r + 0.032) + Vector((0, 0, math.sin(a * 3) * 0.004)))
    belt = tube("Tomas_belt", pts, 0.0065, rope, cyclic=True)
    front = pts[0]
    ends = [tube("Tomas_belt_end%d" % j, [front + Vector((s * 0.01, -0.012, 0)),
                                          front + Vector((s * 0.025, -0.02, -0.06)),
                                          front + Vector((s * 0.02 + 0.01, -0.02, -0.15 - 0.03 * j))], 0.006, rope)
            for j, s in enumerate((-1, 1))]
    knot = tube("Tomas_belt_knot", [front + Vector((-0.012, -0.012, 0.0)), front + Vector((0.0, -0.02, 0.01)),
                                    front + Vector((0.012, -0.012, 0.0)), front + Vector((0.0, -0.02, -0.01)),
                                    front + Vector((-0.012, -0.012, 0.0))], 0.0085, rope)
    for o in [belt, knot] + ends:
        bind_nearest(o, S, rig, only=["spine", "pelvis", "root"])

    # ---------------------------------------------------------- scar line under the chin
    if chin_pt:
        sc_o = tube("Tomas_chinscar", [chin_pt + Vector((-0.008, -0.002, -0.002)), chin_pt + Vector((0, -0.0025, -0.0025)),
                                       chin_pt + Vector((0.009, -0.001, -0.002))], 0.0009, scar)
        head_items.append(sc_o)

    # ---------------------------------------------------------- hood
    if hooded:
        hood_mat = toon("Tomas_hood", PAL["hood"], PAL["hood_sh"], hi=(0.06, 0.055, 0.065), rim=(0.5, 0.5, 0.6), rim_amt=0.25, paint=0.2)
        weave(hood_mat, (0.0, 0.0, 0.0), scale=110.0, amount=0.55)
        overlay(hood_mat, (0.09, 0.08, 0.075), scale=5.0, lo=0.55, hi=0.7, amount=0.5, seed=8.0)
        make_hood(S, hc, hlo, hhi, eye_z, nlo, nhi, hair_bvh, hood_mat, rig)

    for o in head_items:
        attach(o, rig, "head")

    # ---------------------------------------------------------- pose: arms behind the back, wrists tied
    if bound:
        pose_bound(rig, S, hipz, side_L)
        wrist_rope(rig, rope)
    bpy.context.view_layer.update()
    return body, rig


# ====================================================================== pieces
def tube(name, pts, radius, mat, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    cu.resolution_u = 6
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.use_cyclic_u = cyclic
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    return to_mesh(o)


def make_hair(S, hc, hlo, hhi, eye_z, ear_mid, elo, ehi, mouth_z, mat, side_L, flyaways=True):
    """Base scalp shell + layered sculpted locks flowing from the crown over forehead, ears and nape."""
    cx = hc.x
    cc = Vector((hc.x, hc.y + 0.01, eye_z + 0.01))      # cranium centre for projection rays
    front_z = eye_z + 0.05
    side_z = ear_mid - 0.024
    back_z = mouth_z - 0.005

    def tip_z(phi):
        a = abs(phi)
        if a < 30:
            return front_z
        if a < 75:
            return front_z + (side_z - front_z) * _smooth01((a - 30) / 45)
        if a < 115:
            return side_z
        if a < 155:
            return side_z + (back_z - side_z) * _smooth01((a - 115) / 40)
        return back_z

    def cap_z(phi):
        a = abs(phi)
        f = eye_z + 0.07
        if a < 35:
            return f
        if a < 80:
            return f + (ehi.z + 0.005 - f) * _smooth01((a - 35) / 45)
        if a < 120:
            return ehi.z + 0.005
        return ehi.z + 0.005 + (back_z + 0.01 - ehi.z - 0.005) * _smooth01((a - 120) / 40)

    def phi_of(co):
        return math.degrees(math.atan2(co.x - cx, -(co.y - cc.y)))

    def proj(q, off):
        d = (q - cc)
        if d.length < 1e-6:
            d = Vector((0, 0, 1))
        d.normalize()
        hit, nrm, _, _ = S.bvh.ray_cast(cc + d * 0.4, -d)
        if hit is None:
            return cc + d * 0.1, d
        nn = (nrm * 0.5 + d * 0.5).normalized()
        return hit + nn * off, nn

    # scalp shell (fills the gaps between locks)
    def scalp(co, g):
        if g.get("head", 0) < 0.4 or g.get("ears", 0) > 0.2:
            return False
        return co.z > cap_z(phi_of(co))
    cap = extract_region_body(S, "Tomas_hair_cap", scalp, mat, offset=0.016, thickness=0.014)

    crown = proj(Vector((cx, hc.y + 0.35 * (hhi.y - hlo.y) / 2, hhi.z + 0.02)), 0)[0]
    bm = bmesh.new()

    def add_lock(phi, tz, w0, base_off, vol, start, swirl, flick, steps=12, lift=0.0):
        phi = phi + rnd.uniform(-14, 14)
        a = math.radians(phi)
        d = Vector((math.sin(a), -math.cos(a), 0))
        hit = S.bvh.ray_cast(Vector((cx, cc.y, tz)) + d * 0.4, -d)[0]
        if hit is None:
            return
        tip = hit
        side = Vector((math.cos(a), math.sin(a), 0))
        pts, ups, ws = [], [], []
        for k in range(steps):
            t = start + (1 - start) * k / (steps - 1)
            q = crown.lerp(tip, t) + side * math.sin(math.pi * t) * swirl
            off = base_off + vol * max(0.0, 1 - t) ** 0.7
            if k >= steps - 2:
                off += flick * (k - steps + 3)
            p, n = proj(q, off)
            if lift and k == steps - 1:
                p += n * lift
            pts.append(p)
            ups.append(n)
            u = k / (steps - 1)
            ws.append(w0 * (1 - 0.88 * u ** 1.4) * (0.75 + 0.25 * math.sin(math.pi * min(1, u * 2))))
        lock_mesh(bm, pts, ups, ws, thick=0.55)

    rnd = random.Random(11)
    # layer 1: full coverage, long locks to the hairline
    n1 = 24
    for i in range(n1):
        phi = -180 + 360 * (i + rnd.uniform(-0.3, 0.3)) / n1
        add_lock(phi, tip_z(phi) + rnd.uniform(-0.01, 0.006), rnd.uniform(0.027, 0.034), 0.010, 0.032,
                 rnd.uniform(0.0, 0.12), rnd.uniform(-0.02, 0.02), rnd.uniform(0.0, 0.004))
    # layer 2: shorter, messier locks on top for volume
    n2 = 16
    for i in range(n2):
        phi = -180 + 360 * (i + 0.5 + rnd.uniform(-0.4, 0.4)) / n2
        tz = tip_z(phi) + rnd.uniform(0.0, 0.035)
        add_lock(phi, tz, rnd.uniform(0.022, 0.03), 0.020, 0.034, rnd.uniform(0.05, 0.2),
                 rnd.uniform(-0.03, 0.03), rnd.uniform(0.002, 0.007), lift=rnd.uniform(0.0, 0.008))
    # fringe: a few heavy locks falling over the forehead (asymmetric, one over the left brow)
    for phi, dz, w in ((-20, 0.004, 0.026), (-4, -0.004, 0.028), (12, 0.006, 0.026), (26, -0.002, 0.024)):
        add_lock(phi * side_L, front_z + dz, w, 0.022, 0.03, 0.1, rnd.uniform(-0.025, 0.025), 0.005)
    # crown flyaways
    for k in range(7 if flyaways else 0):
        phi = rnd.uniform(-180, 180)
        add_lock(phi, hhi.z - rnd.uniform(0.03, 0.07), rnd.uniform(0.008, 0.012), 0.026, 0.012, 0.0,
                 rnd.uniform(-0.02, 0.02), 0.01, steps=8, lift=0.012)
    me = bpy.data.meshes.new("Tomas_hair_locks")
    bm.to_mesh(me)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    locks = bpy.data.objects.new("Tomas_hair_locks", me)
    bpy.context.collection.objects.link(locks)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    sd = locks.modifiers.new("subd", "SUBSURF")
    sd.levels = sd.render_levels = 1
    return [cap, locks], bvh


def extract_region_body(S, name, keep, mat, offset=0.01, thickness=0.01):
    """Like stylize.extract_region but from the cached Shaped data (no weights; bind with attach)."""
    bm = bmesh.new()
    src = {}
    ks = set(i for i in range(len(S.co)) if not S.helper[i] and keep(S.co[i], S.g[i]))
    for i in ks:
        src[i] = bm.verts.new(S.co[i] + S.n[i] * offset)
    for p in S.polys:
        if all(i in ks for i in p):
            try:
                bm.faces.new([src[i] for i in p])
            except ValueError:
                pass
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    so = o.modifiers.new("thick", "SOLIDIFY")
    so.thickness = thickness
    so.offset = 1.0
    sd = o.modifiers.new("subd", "SUBSURF")
    sd.levels = sd.render_levels = 1
    return o


def make_hood(S, hc, hlo, hhi, eye_z, nlo, nhi, hair_bvh, mat, rig):
    """Black sack-cloth prisoner hood: draped over head + hair, gathered by a drawstring at the neck,
    flaring onto the shoulders. Bound to head (top) and neck (skirt)."""
    cc = Vector((hc.x, hc.y + 0.005, eye_z + 0.005))
    chin_z = hlo.z
    zg = nlo.z + (nhi.z - nlo.z) * 0.35          # drawstring height
    zb = zg - 0.13
    off = 0.022

    def hit(o, d):
        best = None
        for b in (S.bvh, hair_bvh):
            h = b.ray_cast(o, d)[0]
            if h is not None and (best is None or (h - o).length < (best - o).length):
                best = h
        return best

    NA = 48
    rows = []          # list of (points, outward dirs)
    for k in range(1, 11):                      # dome: polar angle from top
        th = math.radians(9 * k)
        pts, dirs = [], []
        for j in range(NA):
            a = 2 * math.pi * j / NA
            d = Vector((math.sin(th) * math.sin(a), -math.sin(th) * math.cos(a), math.cos(th)))
            h = hit(cc + d * 0.5, -d)
            r = ((h - cc).length if h else 0.1) + off
            pts.append(cc + d * r)
            dirs.append(d)
        rows.append((pts, dirs))
    z = cc.z - 0.012
    chin_r = None
    gather_r = None
    while z > zb:
        pts, dirs = [], []
        rr = []
        for j in range(NA):
            a = 2 * math.pi * j / NA
            d = Vector((math.sin(a), -math.cos(a), 0))
            ax = Vector((cc.x, cc.y, z))
            h = hit(ax + d * 0.5, -d)
            rs = ((h - ax).length if h else 0.06)
            rr.append(rs)
        if z > chin_z:
            r = [x + off for x in rr]
            chin_r = r
        elif z > zg:
            s = _smooth01((chin_z - z) / (chin_z - zg))
            # hangs from the jaw, gathered toward the neck
            r = [max(rr[j] + 0.008, chin_r[j] * (1 - s) + (rr[j] + 0.01) * s) for j in range(NA)]
            gather_r = r
        else:
            s = (zg - z)
            r = [max(rr[j] + off, gather_r[j] + s * 0.9) for j in range(NA)]
        for j in range(NA):
            a = 2 * math.pi * j / NA
            d = Vector((math.sin(a), -math.cos(a), 0))
            pts.append(Vector((cc.x, cc.y, z)) + d * r[j])
            dirs.append(d)
        rows.append((pts, dirs))
        z -= 0.012
    # closing: fill concavities (eye sockets, under the nose) so the sack tents over the face
    P = [list(p) for p, _ in rows]
    D = [d for _, d in rows]
    for it in range(6):
        Q = [list(r) for r in P]
        for k in range(len(P)):
            for j in range(NA):
                nb = [P[k][(j - 1) % NA], P[k][(j + 1) % NA]]
                if k > 0:
                    nb.append(P[k - 1][j])
                if k < len(P) - 1:
                    nb.append(P[k + 1][j])
                m = sum(nb, Vector()) / len(nb)
                push = (m - P[k][j]).dot(D[k][j])
                if push > 0:
                    Q[k][j] = P[k][j] + D[k][j] * push
        P = Q
    # wrinkles
    for k in range(len(P)):
        for j in range(NA):
            p = P[k][j]
            corner = 0.0
            if p.z > cc.z + 0.03:          # a sack has two top corners: square the silhouette off
                corner = 0.034 * abs(D[k][j].x) ** 1.5 * _smooth01((p.z - cc.z - 0.03) / 0.07)
            P[k][j] = p + D[k][j] * (corner + noise.noise(p * 7) * 0.011 + noise.noise(p * 20) * 0.004 +
                                     (math.sin(j * 1.3 + k * 0.4) * 0.004 if p.z < zg else 0))
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in row] for row in P]
    top = bm.verts.new(cc + Vector((0, 0, max(0.1, (hit(cc + Vector((0, 0, 0.5)), Vector((0, 0, -1))) or cc + Vector((0, 0, 0.1))).z - cc.z) + off)))
    for j in range(NA):
        bm.faces.new((top, V[0][j], V[0][(j + 1) % NA]))
    for k in range(len(V) - 1):
        for j in range(NA):
            bm.faces.new((V[k][j], V[k + 1][j], V[k + 1][(j + 1) % NA], V[k][(j + 1) % NA]))
    bm.normal_update()
    me = bpy.data.meshes.new("Tomas_hood")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Tomas_hood", me)
    bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    gh = o.vertex_groups.new(name="head")
    gn = o.vertex_groups.new(name="neck01")
    for v in me.vertices:
        w = _smooth01((v.co.z - (zg - 0.01)) / 0.05)
        gh.add([v.index], w, "REPLACE")
        gn.add([v.index], 1 - w, "REPLACE")
    add_armature(o, rig)
    so = o.modifiers.new("thick", "SOLIDIFY")
    so.thickness = 0.005
    so.offset = 1.0
    sd = o.modifiers.new("subd", "SUBSURF")
    sd.levels = sd.render_levels = 1
    # drawstring
    ring = [Vector((cc.x, cc.y, zg)) + Vector((math.sin(2 * math.pi * j / 24), -math.cos(2 * math.pi * j / 24), 0)) *
            ((P[0][0] - P[0][0]).length + 0) for j in range(24)]
    kz = min(range(len(P)), key=lambda k: abs(P[k][0].z - zg))
    ring = [P[kz][j * 2] + D[kz][j * 2] * 0.006 for j in range(24)]
    rope = bpy.data.materials.get("Tomas_rope")
    ds = tube("Tomas_hood_string", ring, 0.004, rope, cyclic=True)
    f = ring[0]
    ends = tube("Tomas_hood_string_end", [f, f + Vector((0.01, -0.01, -0.04)), f + Vector((0.005, -0.012, -0.09))], 0.0035, rope)
    for x in (ds, ends):
        attach(x, rig, "head")
    return o


# ---------------------------------------------------------------------- pose
def _aim(rig, name, direction):
    pb = rig.pose.bones[name]
    M = pb.matrix.copy()
    y = M.col[1].xyz.normalized()
    q = y.rotation_difference(direction.normalized())
    R = q.to_matrix().to_4x4()
    rot = M.to_3x3().to_4x4()
    newM = Matrix.Translation(M.translation) @ R @ rot
    pb.matrix = newM
    bpy.context.view_layer.update()


def pose_bound(rig, S, hipz, side_L):
    """Arms pulled behind the back, wrists crossed over the sacrum (analytic two-bone solve)."""
    bpy.context.view_layer.update()
    pb = rig.pose.bones
    # back surface at wrist height
    zt = hipz + 0.07
    back = [S.co[i].y for i in range(len(S.co)) if abs(S.co[i].z - zt) < 0.015 and abs(S.co[i].x) < 0.05 and not S.helper[i]]
    yb = max(back) + 0.055
    # shoulders roll back a little
    for s in ("L", "R"):
        for nm in ("clavicle." + s, "shoulder01." + s):
            if nm in pb:
                b = pb[nm]
                b.rotation_mode = "XYZ"
    for s, sg in (("L", side_L), ("R", -side_L)):
        up1, up2, lo1, lo2 = (pb["upperarm01." + s], pb["upperarm02." + s], pb["lowerarm01." + s], pb["lowerarm02." + s])
        Sp = up1.head.copy()
        a = up1.length + up2.length
        b = lo1.length + lo2.length
        W = Vector((sg * 0.03, yb, zt))
        d = (W - Sp).length
        if d > a + b - 0.01:
            W = Sp + (W - Sp).normalized() * (a + b - 0.01)
            d = a + b - 0.01
        u = (W - Sp).normalized()
        pole = Vector((sg * 0.5, 0.8, -0.2))
        v = (pole - u * pole.dot(u)).normalized()
        cosA = (a * a + d * d - b * b) / (2 * a * d)
        cosA = max(-1, min(1, cosA))
        E = Sp + a * (cosA * u + math.sqrt(1 - cosA * cosA) * v)
        for nm in (up1, up2):
            _aim(rig, nm.name, E - Sp)
        for nm in (lo1, lo2):
            _aim(rig, nm.name, W - E)
        print("POSE", s, "S", [round(x, 3) for x in Sp], "E", [round(x, 3) for x in E], "W", [round(x, 3) for x in W],
              "wrist", [round(x, 3) for x in pb["wrist." + s].head])


def wrist_rope(rig, mat):
    pb = rig.pose.bones
    mw = rig.matrix_world
    wl, wr = mw @ pb["wrist.L"].head, mw @ pb["wrist.R"].head
    el, er = mw @ pb["lowerarm01.L"].head, mw @ pb["lowerarm01.R"].head
    ax = ((wl - el).normalized() + (wr - er).normalized()).normalized()
    c = (wl + wr) / 2 - ax * 0.025
    u = (wl - wr)
    u = (u - ax * u.dot(ax)).normalized()
    v = ax.cross(u).normalized()
    ru = (wl - wr).length / 2 + 0.042
    rv = 0.038
    pts = []
    turns = 3
    n = 18 * turns
    for k in range(n + 1):
        t = k / n
        a = 2 * math.pi * turns * t
        pts.append(c + u * math.cos(a) * ru + v * math.sin(a) * rv + ax * (t - 0.5) * 0.04)
    coil = tube("Tomas_wrist_rope", pts, 0.0065, mat)
    # cinch between the wrists and a dangling end
    cin = tube("Tomas_wrist_cinch", [c + v * (rv + 0.004) + ax * 0.03, c + v * (rv * 0.3) , c - v * (rv * 0.3), c - v * (rv + 0.004) - ax * 0.03], 0.006, mat)
    endp = pts[-1]
    end = tube("Tomas_wrist_rope_end", [endp, endp + Vector((0.01, 0.02, -0.08)), endp + Vector((-0.01, 0.03, -0.2)),
                                        endp + Vector((0.005, 0.02, -0.3))], 0.0055, mat)
    for o in (coil, cin, end):
        bone_parent(o, rig, "wrist.L")
