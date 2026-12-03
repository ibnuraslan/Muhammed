"""Detailed hand-modelled period vehicles (no CC vehicle source reachable here): body shells from real side profiles
with tumblehome, wheel-arch cut-outs, rounded edges, panel seams, rubber/chrome trim, lamps, grilles, mirrors, plates.
Dimensions from the real classes: Ford E-series cargo van (1992-2002), Cadillac-based funeral coach (1990s),
Crown Victoria police sedan, International 4700-class propane bobtail. All face +x; built at the origin; rz in degrees."""
import math
import bpy, bmesh
from mathutils import Vector as V
import tk as T
import tsets as TS


def M():
    return dict(glass=T.mat("auto_glass", (0.02, 0.025, 0.03), 0.02, coat=1.0),
                chrome=T.mat("chrome", (0.62, 0.6, 0.57), 0.18, 1.0),
                black=T.mat("trim_black", (0.025, 0.025, 0.025), 0.5),
                rubber=T.mat("rubber", (0.02, 0.02, 0.02), 0.8),
                lens=T.mat("headlens", (0.75, 0.73, 0.68), 0.05, coat=1.0),
                amber=T.mat("lens_amber", (0.6, 0.3, 0.05), 0.1, coat=1.0),
                red=T.mat("lens_red", (0.45, 0.03, 0.02), 0.1, coat=1.0),
                plate=T.mat("plate", (0.75, 0.74, 0.7), 0.4))


def shell(name, prof, width, mat, tumble=0.9, arches=(), arch_r=0.42, bevel=0.07):
    """Extrude a side profile (x, z) across the width; pull the upper vertices in (tumblehome); bevel; cut wheel arches."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    zmax = max(z for _, z in prof); zmin = min(z for _, z in prof)
    vs = [bm.verts.new((x, -width / 2, z)) for (x, z) in prof]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += width
    for v in bm.verts:
        t = (v.co.z - zmin) / (zmax - zmin)
        k = 1.0 - (1.0 - tumble) * max(0.0, (t - 0.5) / 0.5) ** 1.5
        v.co.y *= k
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); T.link(o); me.materials.append(mat)
    for (x, ) in [(a,) for a in arches]:
        cut = T.cyl(name + "_arch", (x, 0, 0.42), arch_r, width * 1.4, None, verts=48, rot=(math.pi / 2, 0, 0))
        md = o.modifiers.new("arch", "BOOLEAN"); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="arch"); bpy.data.objects.remove(cut)
    b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 5; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(25)
    o.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    return o


def seam(name, p, size, m):
    return T.box(name, p, size, m)


def headlamp(name, c, w=0.32, h=0.18, mm=None):
    P = [T.box(name + "_bezel", c, (0.04, w + 0.04, h + 0.04), mm["chrome"], bevel=0.01),
         T.box(name + "_lens", (c[0] + 0.015, c[1], c[2]), (0.03, w, h), mm["lens"], bevel=0.008)]
    return P


def grille(name, c, w, h, bars=6, mm=None):
    P = [T.box(name + "_frame", c, (0.04, w + 0.06, h + 0.06), mm["chrome"], bevel=0.01),
         T.box(name + "_back", (c[0] - 0.01, c[1], c[2]), (0.02, w, h), mm["black"])]
    for k in range(bars):
        P.append(T.box(name + "_bar", (c[0] + 0.01, c[1], c[2] - h / 2 + (k + 0.5) * h / bars), (0.02, w, 0.012), mm["chrome"]))
    return P


def mirror(name, c, side, mm):
    return [T.cyl(name + "_arm", (c[0], c[1] - side * 0.1, c[2]), 0.012, 0.22, mm["black"], verts=8, rot=(math.pi / 2, 0, 0)),
            T.box(name + "_head", c, (0.06, 0.14, 0.26), mm["black"], bevel=0.02)]


def finish(name, parts, loc, rz):
    piv = T.empty(name, (0, 0, 0))
    for o in parts:
        if o.parent is None:
            o.parent = piv
    piv.location = loc; piv.rotation_euler.z = math.radians(rz)
    return piv


# ---------------------------------------------------------------------------------------------------- cargo van
def cargo_van(loc, rz=0.0, color=(0.78, 0.77, 0.73), side_open=0.0, name="van"):
    mm = M(); paint = T.mat(name + "_paint", color, 0.28, coat=1.0)
    L = 5.4; W = 2.0
    prof = [(-2.7, 0.32), (-2.72, 1.98), (-2.6, 2.08), (1.15, 2.08), (1.35, 2.02), (1.85, 1.45), (2.55, 1.2), (2.72, 1.0), (2.75, 0.32)]
    body = shell(name + "_body", prof, W, paint, tumble=0.93, arches=(1.75, -1.55), arch_r=0.43, bevel=0.06)
    P = [body]
    # glass: windshield, cab side windows, rear door windows
    ws = T.box(name + "_ws", (1.6, 0, 1.74), (0.02, 1.68, 0.66), mm["glass"], rot=(0, math.radians(-40), 0)); P.append(ws)
    for s in (-1, 1):
        P.append(T.box(name + "_cabwin", (0.9, s * 0.95, 1.62), (0.72, 0.02, 0.52), mm["glass"]))
        P += mirror(f"{name}_mir{s}", (1.32, s * 1.14, 1.55), s, mm)
        P.append(seam(f"{name}_dseam{s}", (0.42, s * 0.985, 1.12), (0.012, 0.012, 1.55), mm["black"]))      # front door rear seam
        P.append(seam(f"{name}_dseam2{s}", (1.36, s * 0.97, 0.95), (0.012, 0.012, 1.0), mm["black"]))
        P.append(T.box(f"{name}_handle{s}", (0.55, s * 1.0, 1.25), (0.14, 0.02, 0.04), mm["black"], bevel=0.008))
        P.append(T.box(f"{name}_rocker{s}", (0, s * 0.995, 0.42), (5.0, 0.02, 0.07), mm["black"]))
        P.append(T.box(f"{name}_tail{s}", (-2.73, s * 0.86, 1.15), (0.04, 0.16, 0.42), mm["red"], bevel=0.01))
        P += headlamp(f"{name}_hl{s}", (2.74, s * 0.74, 0.86), mm=mm)
        P.append(T.box(f"{name}_sidemarker{s}", (2.5, s * 0.99, 0.82), (0.12, 0.02, 0.05), mm["amber"]))
    # sliding cargo door on the passenger (-y) side + seams
    P.append(seam(name + "_slideA", (-0.95, -0.985, 1.1), (0.012, 0.012, 1.6), mm["black"]))
    P.append(seam(name + "_slideB", (0.3, -0.985, 1.1), (0.012, 0.012, 1.6), mm["black"]))
    P.append(seam(name + "_slidetrack", (-1.3, -0.97, 1.42), (2.6, 0.015, 0.02), mm["black"]))
    if side_open:
        # a real opening into the cargo bay: cut deep into the shell, then line the bay (dark ribbed walls, floor, roof)
        hole = T.box(name + "_hole", (-0.32, -0.15, 1.12), (1.22, 1.9, 1.56), None)
        md = body.modifiers.new("door", "BOOLEAN"); md.object = hole; md.operation = 'DIFFERENCE'
        bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier="door"); bpy.data.objects.remove(hole)
        P.append(T.box(name + "_sdoor", (-0.32 - 1.2 * side_open, -1.06, 1.12), (1.24, 0.04, 1.56), paint, bevel=0.02))
        liner = T.mat("van_liner", (0.06, 0.06, 0.06), 0.8)
        P.append(T.box(name + "_bay_floor", (-0.32, -0.15, 0.36), (1.24, 1.92, 0.03), T.mat("van_floor", (0.05, 0.05, 0.05), 0.7)))
        P.append(T.box(name + "_bay_back", (-0.32, 0.79, 1.12), (1.24, 0.02, 1.58), liner))
        P.append(T.box(name + "_bay_roof", (-0.32, -0.15, 1.9), (1.24, 1.92, 0.02), liner))
        for sx in (-1, 1):
            P.append(T.box(name + "_bay_end", (-0.32 + sx * 0.61, -0.15, 1.12), (0.02, 1.92, 1.58), liner))
        for k in range(5):
            P.append(T.box(name + "_bay_rib", (-0.85 + k * 0.26, 0.77, 1.12), (0.04, 0.03, 1.5), T.mat("van_rib", (0.12, 0.12, 0.12), 0.6)))
    P.append(seam(name + "_rearseam", (-2.725, 0, 1.15), (0.012, 0.012, 1.6), mm["black"]))
    for s in (-1, 1):
        P.append(T.box(f"{name}_rearwin{s}", (-2.725, s * 0.45, 1.62), (0.02, 0.7, 0.42), mm["glass"]))
    P += grille(name + "_gr", (2.75, 0, 0.88), 0.9, 0.3, 5, mm)
    P.append(T.box(name + "_fbump", (2.82, 0, 0.45), (0.16, 2.0, 0.22), mm["chrome"], bevel=0.04))
    P.append(T.box(name + "_fbumpstrip", (2.91, 0, 0.45), (0.02, 1.9, 0.06), mm["rubber"]))
    P.append(T.box(name + "_rbump", (-2.8, 0, 0.45), (0.16, 2.0, 0.2), mm["chrome"], bevel=0.04))
    P.append(T.box(name + "_plate", (-2.89, 0, 0.72), (0.01, 0.3, 0.15), mm["plate"]))
    for (x, s) in ((1.75, 1), (1.75, -1), (-1.55, 1), (-1.55, -1)):
        P += TS._wheel(f"{name}_w", (x, s * 0.86, 0.37), r=0.37, w=0.24)
    return finish(name, P, loc, rz)


# ---------------------------------------------------------------------------------------------------- funeral coach
def funeral_coach(loc, rz=0.0, color=(0.03, 0.03, 0.035), rear_open=0.0, name="hearse"):
    mm = M(); paint = T.mat(name + "_paint", color, 0.2, coat=1.0)
    landau = T.mat("landau_vinyl", (0.02, 0.02, 0.022), 0.55)
    curtain = T.mat("curtain_pleat", (0.42, 0.4, 0.34), 0.85)
    prof = [(-3.1, 0.4), (-3.13, 0.92), (-3.05, 1.5), (-2.85, 1.56), (0.75, 1.58), (1.25, 1.12), (1.6, 1.02), (3.05, 0.92), (3.12, 0.5), (3.1, 0.4)]
    body = shell(name + "_body", prof, 1.98, paint, tumble=0.88, arches=(2.0, -1.85), arch_r=0.42, bevel=0.06)
    P = [body]
    P.append(T.box(name + "_ws", (1.0, 0, 1.34), (0.02, 1.6, 0.6), mm["glass"], rot=(0, math.radians(-52), 0)))
    for s in (-1, 1):
        P.append(T.box(f"{name}_frontwin{s}", (0.35, s * 0.9, 1.3), (0.75, 0.02, 0.4), mm["glass"]))
        P.append(T.box(f"{name}_sidewin{s}", (-1.0, s * 0.9, 1.3), (1.9, 0.02, 0.4), mm["glass"]))
        for k in range(14):                                   # pleated curtains behind the side glass
            P.append(T.cyl(f"{name}_pleat{s}", (-1.9 + k * 0.135, s * 0.88, 1.3), 0.03, 0.38, curtain, verts=10))
        P.append(T.box(f"{name}_landau{s}", (-2.45, s * 0.9, 1.3), (1.0, 0.02, 0.44), landau))
        sb = T.cyl(f"{name}_sbar{s}", (-2.45, s * 0.915, 1.3), 0.016, 0.62, mm["chrome"], verts=10, rot=(0, math.radians(65), 0)); P.append(sb)
        P.append(T.box(f"{name}_belt{s}", (-0.1, s * 0.96, 1.07), (5.8, 0.02, 0.025), mm["chrome"]))
        P.append(T.box(f"{name}_rocker{s}", (0, s * 0.98, 0.5), (5.6, 0.02, 0.05), mm["chrome"]))
        P.append(seam(f"{name}_dseam{s}", (0.0, s * 0.975, 0.95), (0.012, 0.012, 1.1), mm["black"]))
        P.append(T.box(f"{name}_handle{s}", (-0.1, s * 0.99, 1.05), (0.14, 0.02, 0.035), mm["chrome"], bevel=0.008))
        P.append(T.box(f"{name}_tail{s}", (-3.12, s * 0.82, 0.9), (0.04, 0.12, 0.5), mm["red"], bevel=0.01))
        P += headlamp(f"{name}_hl{s}", (3.12, s * 0.66, 0.74), w=0.3, h=0.14, mm=mm)
        P += mirror(f"{name}_mir{s}", (0.75, s * 1.05, 1.18), s, mm)
    P += grille(name + "_gr", (3.13, 0, 0.74), 0.9, 0.26, 7, mm)
    P.append(T.box(name + "_hood_orn", (3.0, 0, 1.0), (0.12, 0.03, 0.05), mm["chrome"]))
    P.append(T.box(name + "_fbump", (3.18, 0, 0.5), (0.14, 1.98, 0.18), mm["chrome"], bevel=0.04))
    P.append(T.box(name + "_rbump", (-3.17, 0, 0.5), (0.14, 1.98, 0.18), mm["chrome"], bevel=0.04))
    for (x, s) in ((2.0, 1), (2.0, -1), (-1.85, 1), (-1.85, -1)):
        P += TS._wheel(f"{name}_w", (x, s * 0.84, 0.38), r=0.38, w=0.24)
    # rear door (hinged on the -y side) opening onto the casket deck
    hole = T.box(name + "_hole", (-3.08, 0, 1.0), (0.3, 1.5, 0.98), None)
    md = body.modifiers.new("rear", "BOOLEAN"); md.object = hole; md.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier="rear"); bpy.data.objects.remove(hole)
    hinge = T.empty(name + "_rearhinge", (-3.1, -0.76, 0)); P.append(hinge)
    door = T.box(name + "_reardoor", (0, 0.76, 1.0), (0.05, 1.5, 0.98), paint, bevel=0.02); door.parent = hinge
    dgl = T.box(name + "_reargl", (-0.03, 0.76, 1.24), (0.02, 1.2, 0.36), mm["glass"]); dgl.parent = hinge
    hinge.rotation_euler.z = math.radians(100 * rear_open)
    P.append(T.box(name + "_deck", (-1.6, 0, 0.62), (2.9, 1.55, 0.02), T.mat("deck_carpet", (0.12, 0.1, 0.08), 0.9)))
    for k in range(6):
        P.append(T.cyl(name + "_roller", (-2.9 + k * 0.5, 0.45, 0.65), 0.02, 0.06, mm["chrome"], verts=10, rot=(0, math.pi / 2, 0)))
    P.append(T.box(name + "_inner", (-1.6, 0, 1.05), (2.9, 1.6, 0.85), T.mat("coach_inner", (0.06, 0.05, 0.045), 0.9)))
    P.append(T.point(name + "_coachlamp", (-1.6, 0, 1.45), 12, (1.0, 0.75, 0.45), soft=0.05))
    return finish(name, P, loc, rz)


# ---------------------------------------------------------------------------------------------------- police sedan
def police_sedan(loc, rz=0.0, lights_on=True, name="patrol"):
    mm = M(); paint = T.mat(name + "_paint", (0.72, 0.72, 0.7), 0.28, coat=1.0); dark = T.mat(name + "_dark", (0.05, 0.06, 0.08), 0.28, coat=1.0)
    low = shell(name + "_low", [(-2.65, 0.36), (-2.7, 0.92), (-1.6, 0.96), (1.25, 0.95), (2.6, 0.86), (2.68, 0.36)], 1.96, paint,
                tumble=0.97, arches=(1.55, -1.45), arch_r=0.38, bevel=0.07)
    cab = shell(name + "_cab", [(-1.6, 0.94), (-1.0, 1.42), (0.45, 1.44), (1.2, 0.94)], 1.6, dark, tumble=0.9, bevel=0.06)
    P = [low, cab]
    P.append(T.box(name + "_ws", (0.85, 0, 1.18), (0.02, 1.42, 0.58), mm["glass"], rot=(0, math.radians(-56), 0)))
    P.append(T.box(name + "_bw", (-1.33, 0, 1.18), (0.02, 1.42, 0.5), mm["glass"], rot=(0, math.radians(50), 0)))
    for s in (-1, 1):
        P.append(T.box(f"{name}_sw{s}", (-0.25, s * 0.76, 1.18), (1.55, 0.02, 0.36), mm["glass"]))
        P.append(seam(f"{name}_dseam{s}", (-0.25, s * 0.975, 0.66), (0.012, 0.012, 0.55), mm["black"]))
        P.append(T.box(f"{name}_star{s}", (0.4, s * 0.985, 0.72), (0.35, 0.01, 0.3), T.mat("door_star", (0.55, 0.45, 0.15), 0.4, 0.6)))
        P.append(T.box(f"{name}_tail{s}", (-2.71, s * 0.7, 0.8), (0.04, 0.4, 0.14), mm["red"]))
        P += headlamp(f"{name}_hl{s}", (2.66, s * 0.62, 0.7), w=0.38, h=0.14, mm=mm)
        P += mirror(f"{name}_mir{s}", (0.7, s * 0.98, 1.0), s, mm)
    P += grille(name + "_gr", (2.68, 0, 0.68), 0.6, 0.18, 5, mm)
    P.append(T.box(name + "_push", (2.85, 0, 0.6), (0.08, 1.2, 0.35), mm["black"], bevel=0.02))
    P.append(T.box(name + "_fb", (2.75, 0, 0.45), (0.12, 1.95, 0.16), mm["black"], bevel=0.03))
    P.append(T.box(name + "_rb", (-2.75, 0, 0.45), (0.12, 1.95, 0.16), mm["black"], bevel=0.03))
    # light bar: base, six segments (blue / amber), chrome end caps
    P.append(T.box(name + "_bar", (-0.25, 0, 1.49), (0.28, 1.35, 0.06), mm["black"], bevel=0.01))
    for k in range(6):
        col = (0.05, 0.25, 1.0) if k < 3 else (1.0, 0.45, 0.05)
        e = T.emission(f"{name}_seg{k}", col, 18.0 if lights_on else 0.4)
        P.append(T.box(name + "_seg", (-0.25, -0.6 + k * 0.24, 1.56), (0.24, 0.2, 0.09), e, bevel=0.015))
    if lights_on:
        P.append(T.point(name + "_blue", (-0.25, -0.5, 1.8), 150, (0.1, 0.3, 1.0), soft=0.3))
        P.append(T.point(name + "_amber", (-0.25, 0.5, 1.8), 150, (1.0, 0.5, 0.1), soft=0.3))
    for (x, s) in ((1.55, 1), (1.55, -1), (-1.45, 1), (-1.45, -1)):
        P += TS._wheel(f"{name}_w", (x, s * 0.84, 0.35), r=0.34, w=0.24)
    return finish(name, P, loc, rz)


# ---------------------------------------------------------------------------------------------------- bobtail cab
def bobtail_cab(name, paint, mm):
    """Conventional medium-duty cab + long hood for the propane truck (front at +x 4.3)."""
    P = []
    cab = shell(name + "_cab", [(1.55, 0.8), (1.55, 2.62), (1.75, 2.68), (2.45, 2.68), (2.62, 1.82), (2.7, 1.8), (4.0, 1.7), (4.28, 1.5), (4.3, 0.8)],
                2.25, paint, tumble=0.92, arches=(3.4,), arch_r=0.58, bevel=0.07)
    P.append(cab)
    P.append(T.box(name + "_ws", (2.56, 0, 2.22), (0.02, 1.95, 0.72), mm["glass"], rot=(0, math.radians(-13), 0)))
    for s in (-1, 1):
        P.append(T.box(f"{name}_sidewin{s}", (2.05, s * 1.06, 2.2), (0.7, 0.02, 0.58), mm["glass"]))
        P += mirror(f"{name}_mir{s}", (2.55, s * 1.32, 2.15), s, mm)
        P.append(T.box(f"{name}_step{s}", (2.05, s * 1.12, 0.55), (0.55, 0.22, 0.04), mm["black"]))
        P.append(T.box(f"{name}_fender{s}", (3.4, s * 1.1, 1.05), (1.4, 0.12, 0.08), mm["black"], bevel=0.03))
        P += headlamp(f"{name}_hl{s}", (4.31, s * 0.82, 1.28), w=0.26, h=0.2, mm=mm)
        P.append(T.box(f"{name}_dseam{s}", (1.62, s * 1.1, 1.75), (0.012, 0.012, 1.6), mm["black"]))
    P += grille(name + "_gr", (4.31, 0, 1.25), 1.0, 0.55, 8, mm)
    P.append(T.box(name + "_fbump", (4.4, 0, 0.62), (0.18, 2.3, 0.24), mm["chrome"], bevel=0.04))
    P.append(T.cyl(name + "_exhaust", (1.45, 1.0, 2.2), 0.06, 2.6, mm["chrome"], verts=16))
    return P


def civilian_sedan(loc, rz=0.0, color=(0.07, 0.075, 0.085), name="sedan"):
    """A plain 2010s mid-size sedan (no markings, no light bar): low body with a high beltline, a dark-glass greenhouse
    under a painted roof with B-pillars, swept headlamps, two-part grille, wrap-around tail lamps, door seams, handles,
    mirrors, plates and alloy wheels."""
    mm = M(); paint = T.mat(name + "_paint", color, 0.25, coat=1.0)
    gl = T.mat(name + "_glass", (0.015, 0.018, 0.022), 0.03, coat=1.0)
    low = shell(name + "_low", [(-2.42, 0.4), (-2.48, 0.62), (-2.47, 0.82), (-2.4, 0.96), (-2.1, 1.03), (-1.6, 1.05),
                                (1.0, 1.02), (1.6, 0.97), (2.1, 0.9), (2.38, 0.82), (2.48, 0.68), (2.5, 0.5), (2.46, 0.4)],
                1.84, paint, tumble=0.97, arches=(1.42, -1.42), arch_r=0.37, bevel=0.1)
    arc = [(-1.8, 1.0), (-1.45, 1.21), (-1.05, 1.37), (-0.5, 1.445), (0.1, 1.445), (0.5, 1.34), (0.85, 1.16), (1.12, 0.99)]
    green = shell(name + "_greenhouse", arc, 1.72, gl, tumble=0.8, bevel=0.05)
    roof = shell(name + "_roof", [(-1.0, 1.39), (-0.5, 1.458), (0.1, 1.458), (0.45, 1.37), (0.4, 1.35), (0.05, 1.43),
                                  (-0.5, 1.43), (-0.95, 1.37)], 1.42, paint, tumble=0.97, bevel=0.03)
    P = [low, green, roof]
    for s_ in (-1, 1):
        P.append(T.box(f"{name}_belt{s_}", (-0.3, s_ * 0.9, 1.0), (2.6, 0.02, 0.025), mm["black"]))
        for x in (-0.45, 0.55, -1.42):
            P.append(seam(f"{name}_dseam{s_}", (x, s_ * 0.92, 0.7), (0.008, 0.008, 0.55), mm["black"]))
        for x in (0.25, -0.75):
            P.append(T.box(f"{name}_handle{s_}", (x, s_ * 0.925, 0.88), (0.16, 0.02, 0.03), mm["chrome"], bevel=0.008))
        P.append(T.box(f"{name}_mir{s_}", (0.78, s_ * 0.98, 1.07), (0.1, 0.16, 0.1), paint, bevel=0.03))
        P.append(T.box(f"{name}_hl{s_}", (2.36, s_ * 0.62, 0.79), (0.08, 0.42, 0.09), mm["lens"], bevel=0.02,
                       rot=(0, 0, -s_ * math.radians(14))))
        P.append(T.box(f"{name}_tail{s_}", (-2.43, s_ * 0.6, 0.87), (0.06, 0.45, 0.1), mm["red"], bevel=0.015,
                       rot=(0, 0, s_ * math.radians(12))))
        P.append(T.box(f"{name}_fog{s_}", (2.45, s_ * 0.66, 0.5), (0.03, 0.14, 0.05), mm["lens"], bevel=0.01))
    P.append(T.box(name + "_grille_up", (2.44, 0, 0.75), (0.03, 0.55, 0.06), mm["black"], bevel=0.01))
    P.append(T.box(name + "_grille_lo", (2.46, 0, 0.53), (0.03, 0.85, 0.16), mm["black"], bevel=0.01))
    P.append(T.box(name + "_grille_chrome", (2.455, 0, 0.785), (0.02, 0.58, 0.012), mm["chrome"]))
    P.append(T.box(name + "_plate_f", (2.48, 0, 0.42), (0.01, 0.3, 0.15), mm["plate"]))
    P.append(T.box(name + "_plate_r", (-2.48, 0, 0.62), (0.01, 0.3, 0.15), mm["plate"]))
    P.append(T.box(name + "_rbump", (-2.44, 0, 0.45), (0.08, 1.7, 0.12), mm["black"], bevel=0.03))
    for (x, s_) in ((1.42, 1), (1.42, -1), (-1.42, 1), (-1.42, -1)):
        P += TS._wheel(f"{name}_w", (x, s_ * 0.8, 0.33), r=0.33, w=0.22)
    return finish(name, P, loc, rz)
