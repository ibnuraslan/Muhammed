"""Detailed custom props for Midnight (things Poly Haven doesn't carry): the reel-to-reel recorder, headphones,
period glassware, the dropper bottle, a portable camp toilet, ashtray, panelled door, sash window with venetian blinds,
table lamp, documents, banknote bundle, FBN-style badge (generic, no insignia text), LSD ampoules."""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix
import mk
from mk import V, box, cyl, lathe, sphere, mat, emission, group, plane


def split_planar(obj, axis=1, min_frac=0.25):
    """Split the largest flat face set facing +/-axis off `obj` (e.g. an asset mirror's glass) into its own object."""
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    buckets = {}
    for f in bm.faces:
        n = f.normal
        if abs(n[axis]) > 0.995:
            k = round(f.calc_center_median()[axis], 3)
            buckets.setdefault(k, []).append(f)
    if not buckets:
        bm.free(); return None
    k = max(buckets, key=lambda kk: sum(f.calc_area() for f in buckets[kk]))
    sel = set(f.index for f in buckets[k])
    bm.free()
    # duplicate the object, keep the plane in the copy, delete it in the original
    g = obj.copy(); g.data = obj.data.copy(); bpy.context.collection.objects.link(g); g.name = obj.name + "_glass"
    for o, keep_sel in ((g, True), (obj, False)):
        b2 = bmesh.new(); b2.from_mesh(o.data); b2.faces.ensure_lookup_table()
        kill = [f for f in b2.faces if (f.index in sel) != keep_sel]
        bmesh.ops.delete(b2, geom=kill, context='FACES'); b2.to_mesh(o.data); b2.free()
    return g


# ------------------------------------------------------------------------------------------------------ glassware
def tumbler(name, loc, fill=0.45, liquid_col=(1.0, 0.62, 0.25), s=1.0):
    """Heavy-bottomed old-fashioned glass (8.5 cm tall) with whisky."""
    g = mk.glass(name + "_m", (0.95, 0.95, 0.93), 0.01)
    prof = [(0.0, 0.0), (0.036, 0.0), (0.039, 0.004), (0.041, 0.085), (0.0385, 0.085), (0.036, 0.02), (0.0, 0.018)]
    o = lathe(name, [(r * s, z * s) for r, z in prof], g, loc)
    objs = [o]
    if fill > 0:
        h = 0.02 + fill * 0.06
        lq = lathe(name + "_liq", [(0.0, 0.0205 * s), (0.0335 * s, 0.0205 * s), (0.0352 * s, h * s), (0.0, h * s)], mk.liquid(name + "_lq", liquid_col), loc)
        objs.append(lq)
    return objs


def coupe(name, loc, fill=0.7, liquid_col=(0.9, 0.55, 0.2), s=1.0):
    """1950s champagne/cocktail coupe."""
    g = mk.glass(name + "_m", (0.95, 0.95, 0.93), 0.01)
    prof = [(0.0, 0.0), (0.035, 0.0), (0.036, 0.004), (0.006, 0.01), (0.004, 0.08), (0.012, 0.095), (0.05, 0.115),
            (0.056, 0.128), (0.053, 0.128), (0.047, 0.116), (0.0, 0.098)]
    o = lathe(name, [(r * s, z * s) for r, z in prof], g, loc)
    objs = [o]
    if fill:
        lq = lathe(name + "_liq", [(0.0, 0.0995 * s), (0.044 * s, 0.114 * s), (0.049 * s, (0.1 + 0.022 * fill) * s), (0.0, (0.1 + 0.022 * fill) * s)],
                   mk.liquid(name + "_lq", liquid_col), loc)
        objs.append(lq)
    return objs


def dropper_bottle(name, loc, s=1.0):
    """Amber glass dropper bottle with black rubber bulb (the dosing prop)."""
    amber = mk.glass(name + "_amber", (0.55, 0.25, 0.05), 0.05)
    b = lathe(name, [(0.0, 0.0), (0.016, 0.0), (0.017, 0.003), (0.017, 0.05), (0.008, 0.06), (0.007, 0.066), (0.0, 0.066)], amber, loc)
    cap = lathe(name + "_cap", [(0.0, 0.064), (0.0095, 0.064), (0.0095, 0.08), (0.0075, 0.084), (0.0075, 0.095), (0.006, 0.105),
                                (0.0, 0.108)], mat("rubber_black", (0.015, 0.015, 0.015), 0.45, coat=0.2), loc)
    for o in (b, cap):
        o.scale = (s, s, s)
    return [b, cap]


def pipette(name, tip, s=1.0):
    """A glass dropper held vertically with its tip at `tip`; returns objects (bulb up)."""
    g = mk.glass(name + "_g", (0.95, 0.95, 0.93), 0.01)
    t = V(tip)
    tube = lathe(name, [(0.0, 0.0), (0.0012, 0.0), (0.0035, 0.025), (0.0035, 0.085), (0.0, 0.085)], g, t)
    bulb = lathe(name + "_bulb", [(0.0, 0.08), (0.0062, 0.08), (0.0085, 0.095), (0.0082, 0.115), (0.005, 0.125), (0.0, 0.127)],
                 mat("rubber_black", (0.015, 0.015, 0.015), 0.45, coat=0.2), t)
    drop = sphere(name + "_drop", t + V((0, 0, -0.012)), 0.0022, mk.liquid(name + "_dq", (0.95, 0.95, 0.9)), scale=(1, 1, 1.35))
    return [tube, bulb, drop]


def ashtray(name, loc, butts=3):
    g = mk.glass(name + "_m", (0.8, 0.85, 0.82), 0.04)
    o = lathe(name, [(0.0, 0.0), (0.055, 0.0), (0.062, 0.006), (0.064, 0.024), (0.05, 0.024), (0.045, 0.012), (0.0, 0.011)], g, loc)
    objs = [o]
    paper = mat("cig_paper", (0.85, 0.83, 0.78), 0.8); filt = mat("cig_filter", (0.75, 0.5, 0.25), 0.7)
    ash = mat("ash", (0.25, 0.24, 0.23), 0.95)
    random.seed(hash(name) % 1000)
    for i in range(butts):
        a = random.uniform(0, 6.28); L = random.uniform(0.025, 0.04)
        c = V(loc) + V((math.cos(a) * 0.028, math.sin(a) * 0.028, 0.017))
        d = V((math.cos(a + 2.6), math.sin(a + 2.6), 0.35)).normalized()
        objs.append(cyl(name + f"_butt{i}", c, c + d * L, 0.0042, paper, 12))
        objs.append(cyl(name + f"_f{i}", c - d * 0.004, c, 0.0043, filt, 12))
        objs.append(sphere(name + f"_ash{i}", c + d * L, 0.004, ash))
    return objs


# ------------------------------------------------------------------------------------------------------ recorder
def reel(name, c, r=0.09, tape_r=0.065, rz=0.0):
    """A 7-inch metal reel: two flanges (outer rim + three spokes + hub, open windows between) and the tape pack."""
    alu = mat("reel_alu", (0.78, 0.78, 0.76), 0.25, 1.0)
    tape = mat("tape", (0.09, 0.055, 0.03), 0.4, coat=0.3)
    parts = []
    c = V(c)
    for z in (0.0, 0.016):
        t = 0.0015
        parts.append(lathe(name + f"_rim{z}", [(r * 0.86, z), (r, z), (r, z + t), (r * 0.86, z + t), (r * 0.86, z)], alu, c))
        parts.append(lathe(name + f"_hubd{z}", [(0.0, z), (r * 0.36, z), (r * 0.36, z + t), (0.0, z + t)], alu, c))
        for k in range(3):
            a = rz + k * 2 * math.pi / 3
            mid = c + V((math.cos(a) * r * 0.61, math.sin(a) * r * 0.61, z + t / 2))
            parts.append(box(name + f"_spoke{z}{k}", mid, (r * 0.56, r * 0.2, t), alu, rot=(0, 0, a)))
    parts.append(lathe(name + "_tape", [(0.0, 0.0015), (tape_r, 0.0015), (tape_r, 0.016), (0.0, 0.016)], tape, c))
    parts.append(cyl(name + "_hub", c + V((0, 0, -0.004)), c + V((0, 0, 0.026)), 0.012, alu, 32))
    return parts


def recorder(name="recorder", loc=(0, 0, 0), rz=0.0, rec_lamp=True):
    """Portable 1950s reel-to-reel tape recorder: tolex case, brushed top plate, two reels, heads cover, knobs,
    amber VU meter, red REC lamp (the shot's red accent)."""
    tolex = mk.tex_mat("brown_leather", 2.0, tint=(0.35, 0.3, 0.26))
    plate = mat("plate_brushed", (0.62, 0.6, 0.56), 0.32, 0.85)
    black = mat("bakelite", (0.02, 0.02, 0.02), 0.3, coat=0.4)
    cream = mat("knob_cream", (0.8, 0.75, 0.62), 0.35)
    W, D, Hh = 0.42, 0.32, 0.17
    o = []
    o.append(box(name + "_case", (0, 0, Hh / 2), (W, D, Hh), tolex, bevel=0.012))
    o.append(box(name + "_plate", (0, 0, Hh + 0.002), (W - 0.03, D - 0.03, 0.004), plate, bevel=0.002))
    o += reel(name + "_rl", (-0.1, 0.035, Hh + 0.006), rz=0.3)
    o += reel(name + "_rr", (0.1, 0.035, Hh + 0.006), rz=1.1, tape_r=0.04)
    o.append(box(name + "_heads", (0, -0.06, Hh + 0.02), (0.11, 0.045, 0.035), black, bevel=0.008))
    for i, x in enumerate((-0.15, -0.09, 0.09, 0.15)):
        o.append(cyl(name + f"_knob{i}", (x, -0.115, Hh + 0.004), (x, -0.115, Hh + 0.024), 0.013, cream if i % 2 else black, 32, bevel=0.002))
    o.append(box(name + "_vu", (0.0, -0.118, Hh + 0.006), (0.06, 0.03, 0.01), emission("vu_amber", (1.0, 0.6, 0.15), 6.0), bevel=0.003))
    for i in range(4):
        o.append(box(name + f"_key{i}", (-0.045 + i * 0.03, -0.145, Hh + 0.008), (0.022, 0.012, 0.012), cream, bevel=0.002))
    if rec_lamp:
        lamp = sphere(name + "_rec", (0.06, -0.118, Hh + 0.012), 0.006, emission("rec_red", (1.0, 0.05, 0.02), 12.0))
        o.append(lamp)
    o.append(box(name + "_handle", (0, 0, Hh + 0.07), (0.16, 0.02, 0.018), tolex, bevel=0.008))
    for x in (-0.085, 0.085):
        o.append(box(name + f"_hpost{x}", (x, 0, Hh + 0.035), (0.016, 0.016, 0.07), plate, bevel=0.004))
    # tape path between reels
    tp = mat("tape", (0.08, 0.05, 0.03), 0.45, coat=0.2)
    o.append(box(name + "_tapepath", (0.0, -0.035, Hh + 0.014), (0.2, 0.002, 0.0063), tp))
    g = group(name, o, loc, math.radians(rz))
    return g, o


def headphones(name, loc, rz=0.0):
    blk = mat("bakelite", (0.02, 0.02, 0.02), 0.3, coat=0.4); band = mat("hp_band", (0.35, 0.33, 0.3), 0.3, 1.0)
    o = []
    for x in (-0.075, 0.075):
        o.append(cyl(name + f"_cup{x}", (x, 0, 0.035), (x + (0.02 if x > 0 else -0.02), 0, 0.035), 0.035, blk, 32, bevel=0.005))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.004, location=(0, 0, 0.04), rotation=(math.pi / 2, 0, 0))
    t = bpy.context.active_object; t.name = name + "_band"; t.data.materials.append(band)
    bm = bmesh.new(); bm.from_mesh(t.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context='VERTS'); bm.to_mesh(t.data); bm.free()
    o.append(t)
    return group(name, o, loc, math.radians(rz)), o


def cable(name, pts, r=0.004, m=None):
    m = m or mat("cable", (0.02, 0.02, 0.02), 0.5)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for p, q in zip(sp.bezier_points, pts):
        p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(m)
    return o


def microphone(name, loc, rz=0.0):
    """Small 1950s dynamic microphone (hidden-mic prop)."""
    chrome = mat("chrome", (0.8, 0.8, 0.78), 0.12, 1.0); grille = mat("grille", (0.25, 0.25, 0.24), 0.4, 1.0)
    o = [lathe(name, [(0.0, 0.0), (0.012, 0.0), (0.014, 0.03), (0.02, 0.05), (0.02, 0.075), (0.012, 0.09), (0.0, 0.092)], chrome),
         lathe(name + "_g", [(0.0, 0.05), (0.0205, 0.05), (0.0205, 0.074), (0.0, 0.074)], grille)]
    return group(name, o, loc, math.radians(rz)), o


def camp_toilet(name, loc, rz=0.0):
    """A portable camp commode: enamel bucket with a wooden seat ring and closed lid (period, discreet)."""
    enamel = mat("enamel", (0.72, 0.72, 0.68), 0.25, coat=0.6); rim = mat("enamel_rim", (0.05, 0.06, 0.1), 0.3, coat=0.5)
    wood = mk.tex_mat("wood_table_worn", 1.0)
    o = [lathe(name, [(0.0, 0.0), (0.15, 0.0), (0.16, 0.01), (0.17, 0.33), (0.0, 0.33)], enamel),
         lathe(name + "_rim", [(0.172, 0.325), (0.18, 0.33), (0.18, 0.345), (0.168, 0.345)], rim)]
    o.append(cyl(name + "_seat", (0, 0, 0.345), (0, 0, 0.37), 0.2, wood, 48, bevel=0.006))
    o.append(cyl(name + "_lid", (0, 0, 0.372), (0, 0, 0.39), 0.19, wood, 48, bevel=0.008))
    o.append(cyl(name + "_hinge", (-0.05, 0.19, 0.38), (0.05, 0.19, 0.38), 0.008, mat("brass", (0.8, 0.6, 0.3), 0.3, 1.0)))
    return group(name, o, loc, math.radians(rz)), o


# ------------------------------------------------------------------------------------------------------ architecture
def door(name, loc, rz=0.0, open_deg=0.0, w=0.9, h=2.1, wood=None):
    """Panelled 1920s apartment door (6 raised panels), casing, brass knob; hinge on the -X edge, swings toward -Y."""
    wood = wood or mk.tex_mat("dark_wood", 1.0, tint=(0.55, 0.42, 0.32))
    brass = mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
    leaf = []
    t = 0.045
    leaf.append(box(name + "_leaf", (w / 2, 0, h / 2), (w, t, h), wood, bevel=0.004))
    for i, (zc, hz) in enumerate(((0.35, 0.45), (1.0, 0.65), (1.72, 0.55))):
        for xc in (0.24, 0.66):
            leaf.append(box(name + f"_pan{i}{xc}", (xc * w / 0.9, -t / 2 - 0.004, zc), (0.3 * w / 0.9, 0.012, hz), wood, bevel=0.01))
    leaf.append(sphere(name + "_knob", (w - 0.08, -t / 2 - 0.035, 1.0), 0.028, brass))
    leaf.append(cyl(name + "_neck", (w - 0.08, -t / 2, 1.0), (w - 0.08, -t / 2 - 0.03, 1.0), 0.008, brass))
    leaf.append(box(name + "_plate", (w - 0.08, -t / 2 - 0.003, 0.96), (0.05, 0.004, 0.18), brass, bevel=0.003))
    hinge = mk.empty(name + "_hinge")
    for o in leaf:
        o.parent = hinge
    hinge.rotation_euler.z = math.radians(-open_deg)
    case = []
    cw = 0.08
    case.append(box(name + "_jl", (-cw / 2, 0, (h + cw) / 2), (cw, 0.16, h + cw), wood, bevel=0.006))
    case.append(box(name + "_jr", (w + cw / 2, 0, (h + cw) / 2), (cw, 0.16, h + cw), wood, bevel=0.006))
    case.append(box(name + "_hd", (w / 2, 0, h + cw * 0.75), (w + 2 * cw + 0.04, 0.17, cw * 1.5), wood, bevel=0.006))
    g = group(name, [hinge] + case, loc, math.radians(rz))
    return g, hinge


def blinds(name, c, w, h, slats_open=0.35, m=None):
    m = m or mat("blind_slat", (0.78, 0.74, 0.64), 0.5)
    o = []
    n = int(h / 0.05)
    for i in range(n):
        s = box(name + f"_{i}", (0, 0, h - i * 0.05 - 0.025), (w, 0.045, 0.003), m, rot=(slats_open, 0, 0))
        o.append(s)
    o.append(box(name + "_rail", (0, 0, h + 0.01), (w + 0.02, 0.05, 0.03), m, bevel=0.004))
    for x in (-w * 0.3, w * 0.3):
        o.append(cyl(name + f"_cord{x}", (x, 0.02, 0.0), (x, 0.02, h), 0.0015, mat("cord", (0.6, 0.56, 0.48), 0.8)))
    return group(name, o, c)


def window(name, loc, rz=0.0, w=1.1, h=1.5, sill=0.85, glow=(1.0, 0.25, 0.08), glow_str=3.0, curtains=True, show_neon=False):
    """Double-hung sash window in a wall opening (wall built by the caller), venetian blind half down, velvet
    curtains; outside, a neon glow card (the nightlife)."""
    paint = mat("window_paint", (0.75, 0.72, 0.65), 0.45, coat=0.3)
    gl = mk.glass("window_glass", (0.85, 0.88, 0.86), 0.04)
    o = []
    fr = 0.06
    o.append(box(name + "_sill", (0, -0.05, sill - 0.02), (w + 0.2, 0.2, 0.04), paint, bevel=0.006))
    o.append(box(name + "_l", (-w / 2 - fr / 2, 0, sill + h / 2), (fr, 0.14, h), paint, bevel=0.004))
    o.append(box(name + "_r", (w / 2 + fr / 2, 0, sill + h / 2), (fr, 0.14, h), paint, bevel=0.004))
    o.append(box(name + "_t", (0, 0, sill + h + fr / 2), (w + 2 * fr, 0.14, fr), paint, bevel=0.004))
    o.append(box(name + "_mid", (0, 0.0, sill + h / 2), (w, 0.07, 0.045), paint, bevel=0.003))
    for zc in (sill + h / 4, sill + 3 * h / 4):
        o.append(box(name + f"_gl{zc:.2f}", (0, 0.01, zc), (w, 0.006, h / 2 - 0.05), gl))
        o.append(box(name + f"_bar{zc:.2f}", (0, 0.0, zc), (0.025, 0.05, h / 2 - 0.05), paint))
    o.append(blinds(name + "_blind", (0, -0.09, sill + h * 0.45), w - 0.02, h * 0.55))
    neon = plane(name + "_neon", (0, 1.4, sill + h / 2), (w * 3, h * 2), emission("neon_glow", glow, glow_str), rot=(math.pi / 2, 0, 0))
    neon.visible_camera = show_neon
    o.append(neon)
    if curtains:
        vel = mk.tex_mat("velour_velvet", 2.0, tint=(0.55, 0.12, 0.08))
        for sgn in (-1, 1):
            cu = _curtain(name + f"_cur{sgn}", w * 0.42, sill + h + 0.35, vel)
            cu.location = (sgn * (w / 2 + 0.18), -0.14, 0)
            o.append(cu)
        o.append(cyl(name + "_rod", (-w / 2 - 0.45, -0.14, sill + h + 0.38), (w / 2 + 0.45, -0.14, sill + h + 0.38), 0.012, mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)))
    return group(name, o, loc, math.radians(rz))


def _curtain(name, w, h, m, folds=7, depth=0.06):
    """Gathered drape: a pleated sheet from rod to floor."""
    bm = bmesh.new(); nx, nz = folds * 8, 24
    vs = [[bm.verts.new((-w / 2 + w * i / nx, depth * math.sin(i / nx * folds * 2 * math.pi) * (0.8 + 0.2 * (1 - j / nz)), h * j / nz))
           for i in range(nx + 1)] for j in range(nz + 1)]
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m); mk.solidify(o, 0.006)
    return o


def table_lamp(name, loc, on=True, energy=25.0, shade_col=(0.9, 0.8, 0.6)):
    brass = mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
    shade = mat(name + "_shade", shade_col, 0.7, trans=0.35)
    shade.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 0.0
    p = shade.node_tree.nodes["Principled BSDF"]; p.inputs['Subsurface Weight'].default_value = 0.0
    o = [lathe(name + "_base", [(0.0, 0.0), (0.075, 0.0), (0.078, 0.012), (0.03, 0.03), (0.045, 0.12), (0.05, 0.19), (0.02, 0.26),
                                (0.012, 0.3), (0.008, 0.42), (0.0, 0.42)], brass),
         lathe(name + "_shade", [(0.18, 0.33), (0.11, 0.55)], shade)]
    mk.solidify(o[1], 0.003)
    if on:
        bulb = sphere(name + "_bulb", (0, 0, 0.42), 0.03, emission(name + "_bulbm", (1.0, 0.7, 0.35), 30.0))
        o.append(bulb)
        L = mk.point(name + "_light", (0, 0, 0.44), energy, (1.0, 0.62, 0.3), radius=0.04)
        o.append(L)
    return group(name, o, loc)


# ------------------------------------------------------------------------------------------------------ paper
def paper_sheet(name, c, w, h, img=None, rot=(0, 0, 0), curl=0.0, col=(0.82, 0.79, 0.7)):
    m = mk.paper_mat(name + "_m", img) if img else mat("paper_" + name, col, 0.85, spec=0.3)
    bm = bmesh.new(); nx, ny = 12, 16
    vs = [[bm.verts.new((-w / 2 + w * i / nx, -h / 2 + h * j / ny, curl * ((i / nx - 0.5) ** 2))) for i in range(nx + 1)] for j in range(ny + 1)]
    uv_ = []
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    uvl = me.uv_layers.new()
    for l in me.loops:
        co = me.vertices[l.vertex_index].co
        uvl.data[l.index].uv = ((co.x + w / 2) / w, (co.y + h / 2) / h)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = c; o.rotation_euler = rot
    me.materials.append(m); mk.solidify(o, 0.0004)
    for p in me.polygons:
        p.use_smooth = True
    return o


def banknote_bundle(name, c, rz=0.0, n=1, img=None):
    """Bundles of notes: a generic engraved face (data/tex/note_generic.png: guilloche border, empty oval, no text,
    no real design), page-edged sides, a paper band."""
    import os
    face = mk.paper_mat("note_face", img or os.path.join(mk.HERE, "data", "tex", "note_generic.png"), rough=0.8, tint=(0.9, 0.95, 0.88))
    edge = bpy.data.materials.get("note_edge")
    if edge is None:
        edge = mat("note_edge", (0.72, 0.75, 0.66), 0.85)
        N = edge.node_tree.nodes; L = edge.node_tree.links; p = N["Principled BSDF"]
        tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
        wv.inputs['Scale'].default_value = 120.0; wv.inputs['Distortion'].default_value = 3.0
        L.new(tc.outputs['Object'], wv.inputs['Vector'])
        ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.45, 0.48, 0.42, 1); ramp.color_ramp.elements[1].color = (0.8, 0.82, 0.74, 1)
        L.new(wv.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    band = mat("note_band", (0.82, 0.76, 0.6), 0.7)
    o = []
    for i in range(n):
        zc = 0.008 + i * 0.0165
        st = box(name + f"_stack{i}", (0, 0, zc), (0.156, 0.066, 0.0155), edge, rot=(0, 0, 0.02 * (i % 2)), bevel=0.0012)
        o.append(st)
        o.append(paper_sheet(name + f"_top{i}", (0, 0, zc + 0.0079), 0.156, 0.066, img=None, rot=(0, 0, 0.02 * (i % 2))))
        o[-1].data.materials.clear(); o[-1].data.materials.append(face)
        o.append(box(name + f"_band{i}", (0.0, 0, zc + 0.0003), (0.032, 0.0675, 0.0172), band, rot=(0, 0, 0.02 * (i % 2)), bevel=0.0005))
    return group(name, o, c, math.radians(rz))


def ampoules(name, c, n=6, rz=0.0):
    """A row of sealed glass ampoules in a wooden tray (LSD supply, generic)."""
    gl = mk.glass(name + "_g", (0.95, 0.95, 0.92), 0.01)
    wood = mk.tex_mat("wood_table_worn", 1.0)
    o = [box(name + "_tray", (0, 0, 0.012), (0.03 * n + 0.04, 0.07, 0.024), wood, bevel=0.003)]
    for i in range(n):
        x = -0.015 * (n - 1) + 0.03 * i
        o.append(lathe(name + f"_a{i}", [(0.0, 0.0), (0.006, 0.0), (0.0065, 0.003), (0.0065, 0.04), (0.0025, 0.05), (0.002, 0.058),
                                         (0.003, 0.063), (0.0025, 0.075), (0.0, 0.077)], gl, (x, 0, 0.02)))
        o.append(lathe(name + f"_l{i}", [(0.0, 0.003), (0.0058, 0.003), (0.0058, 0.02), (0.0, 0.02)], mk.liquid(name + "_lq", (0.95, 0.93, 0.85)), (x, 0, 0.02)))
    return group(name, o, c, math.radians(rz))


# ------------------------------------------------------------------------------------------------------ badge
def _poly_obj(name, pts, z0, z1, m, bevel=0.0008):
    """Extrude a 2D outline (list of (x, y)) from z0 to z1 with a soft bevel."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(m)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    return o


def _shield_outline(w=0.05, h=0.06, n=36):
    """Classic US federal shield: flat top with small notched corners, straight sides for the upper half,
    then convex curves meeting in a point at the base. Symmetric. Counter-clockwise from the top-left."""
    half = w / 2; top = h / 2; mid = top - h * 0.45
    right = [(half - 0.004, top), (half - 0.004, top - 0.003), (half, top - 0.004), (half, mid)]
    for i in range(1, n + 1):
        t = i / n
        x = half * (1 - t) ** 0.85 * (1 + 0.0 * t)
        y = mid - (mid + top) * 0.0 - t * (mid + h / 2)
        right.append((x * (1 - 0.15 * math.sin(math.pi * t) * 0) , y))
    left = [(-x, y) for x, y in reversed(right[:-1])]
    pts = left[:-1] + [(-half + 0.004, top)] + right[:]
    # de-duplicate the apex
    out = []
    for p_ in pts:
        if not out or (abs(out[-1][0] - p_[0]) > 1e-6 or abs(out[-1][1] - p_[1]) > 1e-6):
            out.append(p_)
    return [p_ for p_ in reversed(out)]


def _star(r=0.0018, ri=0.0008):
    return [((r if k % 2 == 0 else ri) * math.cos(math.pi / 2 + k * math.pi / 5), (r if k % 2 == 0 else ri) * math.sin(math.pi / 2 + k * math.pi / 5)) for k in range(10)]


def _rim_curve(name, pts, z, r, m, scallop=0.0009, k=46):
    """A raised scalloped bead running round an outline (curve with a round bevel)."""
    import itertools
    # resample the outline evenly
    seg = list(zip(pts, pts[1:] + pts[:1])); L = sum(math.dist(a, b) for a, b in seg)
    n = 220; out = []
    for i in range(n):
        d = L * i / n; acc = 0
        for a_, b_ in seg:
            sl = math.dist(a_, b_)
            if acc + sl >= d:
                t = (d - acc) / max(sl, 1e-9); out.append((a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t)); break
            acc += sl
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(out) - 1)
    for i, (x, y) in enumerate(out):
        sp.points[i].co = (x, y, z + scallop * abs(math.sin(i / n * k * math.pi)), 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(m)
    return o


def _eagle(name, c, m, s=1.0):
    """Small perched eagle, wings spread and raised (stylised, smooth)."""
    c = V(c); o = []
    o.append(sphere(name + "_body", c + V((0, 0, 0.004 * s)), 0.0045 * s, m, scale=(0.8, 0.6, 1.3)))
    o.append(sphere(name + "_head", c + V((0, -0.001 * s, 0.0105 * s)), 0.0026 * s, m))
    o.append(sphere(name + "_beak", c + V((0.0022 * s, -0.0012 * s, 0.0102 * s)), 0.0011 * s, m, scale=(1.4, 1, 0.8)))
    for sd in (-1, 1):
        wing = [(0, 0), (0.006, 0.0035), (0.012, 0.009), (0.0165, 0.012), (0.017, 0.0085), (0.0145, 0.0055), (0.0155, 0.004),
                (0.0125, 0.0025), (0.013, 0.0008), (0.009, 0.0005), (0.0045, -0.001)]
        wpts = [(c.x + sd * (0.002 * s + x * s), c.y, ) for x, y in wing]
        bm = bmesh.new()
        vs = [bm.verts.new((c.x + sd * (0.002 + x) * s, c.y + 0.0005, c.z + (0.003 + y) * s)) for x, y in wing]
        f = bm.faces.new(vs if sd > 0 else list(reversed(vs)))
        r_ = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [e for e in r_["geom"] if isinstance(e, bmesh.types.BMVert)]:
            v.co.y -= 0.0012 * s
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(name + f"_wing{sd}"); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name + f"_wing{sd}", me); bpy.context.collection.objects.link(ob); me.materials.append(m)
        bv = ob.modifiers.new("bev", "BEVEL"); bv.width = 0.0004; bv.segments = 2
        o.append(ob)
    # perch: a small ball under the feet
    o.append(sphere(name + "_perch", c + V((0, 0, -0.0005 * s)), 0.003 * s, m, scale=(1.6, 1, 0.6)))
    return o


def fed_badge(name, c, rz=0.0, s=1.0):
    """1950s US federal agent's shield badge (generic: no text, no real insignia): symmetric pointed shield, raised
    scalloped rim, central round seal ringed with stars, a small eagle perched on top with wings spread; polished
    brass; in an open stitched leather wallet with a blank ID card."""
    brass = mat("badge_brass", (0.95, 0.72, 0.36), 0.16, 1.0)
    brass_dk = mat("badge_brass_dk", (0.62, 0.43, 0.18), 0.32, 1.0)
    lea = mk.tex_mat("brown_leather", 1.2, tint=(0.32, 0.2, 0.12))
    stitch = mat("stitch", (0.75, 0.65, 0.45), 0.7)
    o = []
    for k, x0 in enumerate((-0.0505, 0.0505)):
        o.append(box(name + f"_leaf{k}", (x0, 0, 0.003), (0.098, 0.075, 0.006), lea, bevel=0.0025))
        for j in range(18):
            xx = x0 - 0.045 + j * 0.0053
            for yy in (-0.0335, 0.0335):
                o.append(box(name + f"_st{k}{j}{yy}", (xx, yy, 0.0062), (0.0028, 0.0008, 0.0005), stitch))
    o.append(cyl(name + "_fold", (0, -0.037, 0.004), (0, 0.037, 0.004), 0.004, lea, 16))
    o.append(box(name + "_card", (0.0505, 0, 0.0066), (0.08, 0.052, 0.0008), mat("id_card2", (0.9, 0.86, 0.74), 0.55)))
    o.append(box(name + "_photo_blank", (0.032, 0.004, 0.0072), (0.024, 0.03, 0.0003), mat("id_blank", (0.6, 0.58, 0.52), 0.7)))
    for k in range(4):
        o.append(box(name + f"_line{k}", (0.062, 0.012 - k * 0.008, 0.00705), (0.034, 0.0016, 0.0002), mat("id_ink", (0.35, 0.33, 0.3), 0.7)))
    bx, by = -0.0505, -0.006
    sh = [(bx + x, by + y) for x, y in _shield_outline()]
    o.append(_poly_obj(name + "_shield", sh, 0.006, 0.0082, brass_dk, bevel=0.0006))
    o.append(_rim_curve(name + "_rim", sh, 0.0084, 0.0011, brass))
    inner = [(bx + x * 0.8, by + y * 0.8 - 0.001) for x, y in _shield_outline()]
    o.append(_rim_curve(name + "_rim2", inner, 0.0084, 0.0005, brass, scallop=0.0, k=1))
    sc = (bx, by - 0.002)
    o.append(lathe(name + "_seal", [(0.0, 0.0082), (0.0135, 0.0082), (0.014, 0.0092), (0.0128, 0.0098), (0.0105, 0.0098),
                                    (0.0102, 0.0094), (0.0, 0.0094)], brass, (sc[0], sc[1], 0)))
    for k in range(13):
        a = math.pi / 2 + k * 2 * math.pi / 13
        o.append(_poly_obj(name + f"_star{k}", [(sc[0] + 0.0118 * math.cos(a) + x * 0.55, sc[1] + 0.0118 * math.sin(a) + y * 0.55) for x, y in _star()],
                           0.0097, 0.01, brass, bevel=0.0))
    o.append(_poly_obj(name + "_cstar", [(sc[0] + x * 3.2, sc[1] + y * 3.2) for x, y in _star()], 0.0094, 0.0101, brass, bevel=0.0002))
    o += _eagle(name + "_eagle", (bx, by + 0.031, 0.0075), brass, 1.0)
    for e in o[-6:]:
        e.rotation_euler.x = 0.0
    g = group(name, o, c, math.radians(rz))
    g.scale = (s, s, s)
    return g


def rubber_stamp(name, loc, rz=0.0, down=True):
    """A wooden-handled rubber stamp and an ink pad (no legible text)."""
    wood = mk.tex_mat("wood_table_worn", 1.0); rub = mat("stamp_rubber", (0.15, 0.05, 0.04), 0.7)
    z0 = 0.0 if down else 0.06
    o = [box(name + "_foot", (0, 0, z0 + 0.008), (0.06, 0.035, 0.016), rub, bevel=0.002),
         box(name + "_mount", (0, 0, z0 + 0.024), (0.064, 0.039, 0.016), wood, bevel=0.003),
         lathe(name + "_handle", [(0.0, 0.0), (0.012, 0.0), (0.009, 0.03), (0.014, 0.06), (0.02, 0.08), (0.0, 0.095)], wood, (0, 0, z0 + 0.032))]
    pad = [box(name + "_pad", (0.12, 0.02, 0.008), (0.1, 0.065, 0.016), mat("tin", (0.3, 0.3, 0.32), 0.4, 0.7), bevel=0.003),
           box(name + "_ink", (0.12, 0.02, 0.0165), (0.088, 0.054, 0.002), mat("ink_pad", (0.2, 0.05, 0.08), 0.6))]
    return group(name, o + pad, loc, math.radians(rz))


def ledger(name, loc, rz=0.0, img=None):
    """An open accounts ledger: two ruled pages over a cloth-bound board, blank."""
    import os
    img = img or os.path.join(mk.HERE, "data", "tex", "ledger_blank.png")
    cloth = mat("ledger_cloth", (0.15, 0.2, 0.3), 0.8)
    o = [box(name + "_board", (0, 0, 0.004), (0.44, 0.3, 0.008), cloth, bevel=0.003)]
    for sx in (-1, 1):
        o.append(paper_sheet(name + f"_page{sx}", (sx * 0.105, 0, 0.012), 0.205, 0.28, img=img, curl=0.006))
    return group(name, o, loc, math.radians(rz))


def balance_scale(name, loc, s=1.0):
    """Brass apothecary balance: turned base, pillar, beam with two hanging pans, equal weights (level)."""
    brass = mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
    o = [lathe(name + "_base", [(0.0, 0.0), (0.16, 0.0), (0.15, 0.03), (0.06, 0.05), (0.04, 0.08), (0.0, 0.08)], brass),
         cyl(name + "_pillar", (0, 0, 0.08), (0, 0, 0.55), 0.015, brass),
         sphere(name + "_knob", (0, 0, 0.57), 0.025, brass),
         cyl(name + "_beam", (-0.28, 0, 0.53), (0.28, 0, 0.53), 0.01, brass)]
    for sx in (-1, 1):
        x = sx * 0.27
        for a in range(3):
            ang = a * 2 * math.pi / 3
            o.append(cyl(name + f"_ch{sx}{a}", (x, 0, 0.53), (x + math.cos(ang) * 0.09, math.sin(ang) * 0.09, 0.25), 0.002, brass, 8))
        o.append(lathe(name + f"_pan{sx}", [(0.0, 0.22), (0.1, 0.25), (0.105, 0.255), (0.0, 0.23)], brass, (x, 0, 0)))
        for k in range(3):
            o.append(cyl(name + f"_w{sx}{k}", (x - 0.03 + k * 0.03, 0, 0.235), (x - 0.03 + k * 0.03, 0, 0.27), 0.012, brass, 16))
    g = group(name, o, loc); g.scale = (s, s, s)
    return g


def star_badge(name, loc, rz=0.0):
    """Generic US marshal-style badge: a six-point star inside a ring, in an open wallet (no text)."""
    brass = mat("badge_brass", (0.95, 0.72, 0.36), 0.16, 1.0); silver = mat("badge_silver", (0.85, 0.85, 0.83), 0.18, 1.0)
    lea = mk.tex_mat("brown_leather", 1.2, tint=(0.3, 0.18, 0.1))
    o = [box(name + "_leaf0", (-0.0505, 0, 0.003), (0.098, 0.075, 0.006), lea, bevel=0.0025),
         box(name + "_leaf1", (0.0505, 0, 0.003), (0.098, 0.075, 0.006), lea, bevel=0.0025),
         box(name + "_card", (0.0505, 0, 0.0066), (0.08, 0.052, 0.0008), mat("id_card2", (0.9, 0.86, 0.74), 0.55))]
    ring = lathe(name + "_ring", [(0.022, 0.006), (0.027, 0.006), (0.027, 0.009), (0.022, 0.009), (0.022, 0.006)], silver, (-0.0505, 0, 0))
    o.append(ring)
    star = [((0.024 if k % 2 == 0 else 0.012) * math.cos(math.pi / 2 + k * math.pi / 6), (0.024 if k % 2 == 0 else 0.012) * math.sin(math.pi / 2 + k * math.pi / 6)) for k in range(12)]
    o.append(_poly_obj(name + "_star", [(-0.0505 + x, y) for x, y in star], 0.006, 0.0095, silver))
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        o.append(sphere(name + f"_ball{k}", (-0.0505 + 0.024 * math.cos(a), 0.024 * math.sin(a), 0.0095), 0.0022, silver))
    o.append(lathe(name + "_seal", [(0.0, 0.0094), (0.008, 0.0094), (0.008, 0.0105), (0.0, 0.0108)], brass, (-0.0505, 0, 0)))
    return group(name, o, loc, math.radians(rz))
