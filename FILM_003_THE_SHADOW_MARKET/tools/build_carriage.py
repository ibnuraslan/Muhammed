"""VEYR hero carriage: Upper City steam carriage, built procedurally.
blender -b -P FILM_003_THE_SHADOW_MARKET/tools/build_carriage.py -- [render]
Teardrop coach body (dark wood, gilded trim, rivets, curved glass, red velvet seat, brass lamps, plate)
on a bronze/iron chassis: one 2 m spoked rear drive wheel with toothed ring + chain, small front wheel on
curved iron arms, gears, piston, pipes, boiler, low steam. +Y forward, origin at ground centre.
Rig: root empty custom prop "travel" (metres) drives wheel spin / gears / piston via drivers.
"""
import math, os, sys, random
import bpy, bmesh
from mathutils import Vector, Matrix

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "FILM_001_THE_EXECUTIONERS_SON/lib"))
from look import toon, flat
import prop_tools as P

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
coll = bpy.data.collections.new("Carriage")
sc.collection.children.link(coll)


def L(o):
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)
    return o


# ------------------------------------------------------------------ materials
def M(name, base, shadow, spec=None, grain=None, **kw):
    m = toon(name, base, shadow, **kw)
    if spec:
        P.add_spec(m, **spec)
    if grain:
        P.add_grain(m, **grain)
    return m

WOOD = M("car_wood", (0.16, 0.06, 0.035), (0.05, 0.018, 0.015), rim=(1.0, 0.7, 0.4), rim_amt=0.45,
         spec=dict(color=(1.0, 0.85, 0.6), rough=0.15, lo=0.35, hi=0.5, amount=0.8, streak=0.35),
         grain=dict(scale=6.0, axis="Y", dark=0.6, stretch=14.0))
GOLD = M("car_gold", (0.85, 0.6, 0.22), (0.33, 0.17, 0.05), rim=(1.0, 0.85, 0.5), rim_amt=0.6,
         spec=dict(color=(1.0, 0.95, 0.75), rough=0.12, lo=0.2, hi=0.38, amount=1.2))
BRASS = M("car_brass", (0.62, 0.42, 0.16), (0.2, 0.1, 0.04), rim_amt=0.5,
          spec=dict(color=(1.0, 0.9, 0.65), rough=0.2, lo=0.25, hi=0.45, amount=1.0))
BRONZE = M("car_bronze", (0.38, 0.22, 0.1), (0.1, 0.05, 0.03), rim_amt=0.45,
           spec=dict(color=(1.0, 0.8, 0.55), rough=0.25, lo=0.3, hi=0.5, amount=0.8))
IRON = M("car_iron", (0.09, 0.085, 0.09), (0.025, 0.022, 0.03), rim=(0.9, 0.7, 0.5), rim_amt=0.4,
         spec=dict(color=(0.85, 0.85, 0.9), rough=0.2, lo=0.3, hi=0.5, amount=0.7, streak=0.3))
CREAM = M("car_cream", (0.85, 0.76, 0.58), (0.4, 0.3, 0.22),
          spec=dict(color=(1, 1, 0.95), rough=0.2, lo=0.35, hi=0.5, amount=0.5))
VELVET = M("car_velvet", (0.45, 0.03, 0.05), (0.12, 0.0, 0.02), rim=(1.0, 0.3, 0.3), rim_amt=0.6)
TYRE = M("car_tyre", (0.05, 0.045, 0.045), (0.015, 0.012, 0.015), spec=dict(rough=0.3, amount=0.4, streak=0.5))
LAMP = flat("car_lamp_glow", (1.0, 0.72, 0.35), 6.0)
PLATE = M("car_plate", (0.08, 0.1, 0.09), (0.02, 0.03, 0.03), spec=dict(rough=0.2, amount=0.5))

GLASS = bpy.data.materials.new("car_glass")
GLASS.use_nodes = True
nt = GLASS.node_tree; nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputMaterial")
pb = nt.nodes.new("ShaderNodeBsdfPrincipled")
pb.inputs["Base Color"].default_value = (0.25, 0.3, 0.32, 1)
pb.inputs["Roughness"].default_value = 0.04
pb.inputs["Alpha"].default_value = 0.12
pb.inputs["Metallic"].default_value = 0.0
nt.links.new(pb.outputs[0], o_.inputs[0])
GLASS.surface_render_method = "BLENDED" if hasattr(GLASS, "surface_render_method") else None

STEAM = bpy.data.materials.new("car_steam")
STEAM.use_nodes = True
nt = STEAM.node_tree; nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputMaterial")
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 1.6
vol.inputs["Color"].default_value = (0.9, 0.88, 0.85, 1)
nt.links.new(vol.outputs[0], o_.inputs["Volume"])

# ------------------------------------------------------------------ root / rig
root = bpy.data.objects.new("Carriage_root", None)
root.empty_display_type = "ARROWS"
L(root)
root["travel"] = 0.0
root.id_properties_ui("travel").update(min=-1e5, max=1e5, description="distance driven (m)")


def obj(o, parent=root):
    L(o)
    if parent and o.parent is None:
        o.parent = parent
    return o


def drive(o, path, idx, expr):
    fc = o.driver_add(path, idx)
    d = fc.driver
    d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "t"
    v.targets[0].id = root; v.targets[0].data_path = '["travel"]'
    d.expression = expr


def bm_obj(name, bm, mat, parent=root, smooth=True):
    o = P.mesh_obj(name, bm, mat, None, smooth)
    return obj(o, parent)


def cyl(name, r, depth, mat, loc, rot=(0, 0, 0), seg=32, parent=root, bev=0.006):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    o = bm_obj(name, bm, mat, parent)
    o.location = loc; o.rotation_euler = rot
    if bev:
        P.bevel(o, bev, 2, 40)
    return o


def box(name, size, mat, loc, rot=(0, 0, 0), parent=root, bev=0.004):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = bm_obj(name, bm, mat, parent, smooth=False)
    o.location = loc; o.rotation_euler = rot
    if bev:
        P.bevel(o, bev, 2, 40)
    return o


def sphere(name, r, mat, loc, parent=root, seg=16, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    o = bm_obj(name, bm, mat, parent)
    o.location = loc; o.scale = scale
    return o


def torus(name, R, r, mat, loc, rot=(0, 0, 0), parent=root, seg=96, mseg=12):
    path = [(R * math.cos(2 * math.pi * i / seg), R * math.sin(2 * math.pi * i / seg), 0) for i in range(seg)]
    o = obj(P.tube(name, path, r, mat, None, seg=mseg, closed=True), parent)
    o.location = loc; o.rotation_euler = rot
    return o


def tube(name, pts, r, mat, parent=root, n=10, seg=12):
    path = P.catmull([Vector(p) for p in pts], n) if len(pts) > 2 else [Vector(p) for p in pts]
    return obj(P.tube(name, path, r, mat, None, seg=seg), parent)


# ------------------------------------------------------------------ coach body (teardrop)
BY0, BY1 = -0.55, 2.05          # body tail / nose (y)
BZ0 = 0.78                       # keel height


def prof(t):
    """t: 0 tail .. 1 nose -> (half width, half height, centre z). Teardrop: full nose, tapering tail."""
    s = math.sin(math.pi * min(1, t ** 0.62))           # rounded nose, long tail
    s = max(s, 0) ** 0.8
    hw = 0.74 * s + 0.02
    hh = 0.80 * s + 0.02
    cz = BZ0 + 0.64 + 0.10 * (1 - t) - 0.04 * t       # tail lifts slightly
    return hw, hh, cz


def body_pt(t, a, inflate=0.0):
    hw, hh, cz = prof(t)
    y = BY0 + (BY1 - BY0) * t
    ca, sa = math.cos(a), math.sin(a)
    e = 2.6                                               # superellipse squareness
    x = (hw + inflate) * math.copysign(abs(ca) ** (2 / e), ca)
    zz = (hh + inflate) * math.copysign(abs(sa) ** (2 / e), sa)
    if zz < 0:
        zz *= 0.72                                         # flatter belly
    return Vector((x, y, cz + zz))


NT, NA = 72, 64
bm = bmesh.new()
grid = []
for i in range(NT + 1):
    t = i / NT
    row = [bm.verts.new(body_pt(t, 2 * math.pi * k / NA)) for k in range(NA)]
    grid.append(row)
for i in range(NT):
    for k in range(NA):
        bm.faces.new((grid[i][k], grid[i][(k + 1) % NA], grid[i + 1][(k + 1) % NA], grid[i + 1][k]))
bm.faces.new(list(reversed(grid[0]))); bm.faces.new(grid[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
body = bm_obj("body_shell", bm, WOOD)
P.subsurf(body, 1)


def surf_line(tf, a_fn, inflate=0.012, n=80, t0=0.0, t1=1.0):
    return [body_pt(t0 + (t1 - t0) * i / n, a_fn(t0 + (t1 - t0) * i / n), inflate) for i in range(n + 1)]


# gilded belt line, roof ridge, keel band (both sides)
for side, sgn in (("L", 1), ("R", -1)):
    a_belt = (lambda t, s=sgn: 0.02 if s > 0 else math.pi - 0.02)
    obj(P.tube(f"trim_belt_{side}", surf_line(None, a_belt, 0.01, t0=0.03, t1=0.985), 0.022, GOLD, None, seg=10))
    a_low = (lambda t, s=sgn: -0.55 if s > 0 else math.pi + 0.55)
    obj(P.tube(f"trim_low_{side}", surf_line(None, a_low, 0.01, t0=0.06, t1=0.97), 0.014, GOLD, None, seg=8))
    a_roof = (lambda t, s=sgn: 1.05 if s > 0 else math.pi - 1.05)
    pass  # obj(P.tube(f"trim_roof_{side}", surf_line(None, a_roof, 0.008, t0=0.12, t1=0.95), 0.012, GOLD, None, seg=8))
obj(P.tube("trim_ridge", surf_line(None, lambda t: math.pi / 2, 0.008, t0=0.05, t1=0.97), 0.018, GOLD, None, seg=10))
obj(P.tube("trim_keel", surf_line(None, lambda t: -math.pi / 2, 0.008, t0=0.08, t1=0.95), 0.03, BRASS, None, seg=10))

# nose cap + tail finial
nose = body_pt(1.0, 0)
sphere("nose_boss", 0.07, GOLD, (0, BY1 + 0.03, prof(1.0)[2]), seg=24)
tail_c = Vector((0, BY0 - 0.02, prof(0)[2]))
obj(P.lathe("tail_finial", [(0, 0), (0.05, 0.0), (0.035, -0.08), (0.06, -0.14), (0, -0.24)], GOLD, None, seg=24)).update_tag()
fin = bpy.data.objects["tail_finial"]; fin.rotation_euler = (-math.pi / 2, 0, 0); fin.location = tail_c

# rivets along the belt lines
rv = bmesh.new()
for sgn in (1, -1):
    for a0 in (0.09, -0.62):
        for i in range(56):
            t = 0.06 + 0.9 * i / 55
            a = a0 if sgn > 0 else math.pi - a0
            p = body_pt(t, a, 0.012)
            g = bmesh.ops.create_uvsphere(rv, u_segments=8, v_segments=5, radius=0.011)
            bmesh.ops.translate(rv, vec=p, verts=g["verts"])
bm_obj("rivets", rv, BRASS)

# windows: glass patches conforming to the shell + gold frames.  (t range, a range)
WINS = [(0.30, 0.52, 0.18, 0.95), (0.56, 0.80, 0.18, 0.95)]


def patch(name, t0, t1, a0, a1, mat, infl, nt_=14, na_=14):
    bm = bmesh.new()
    g = [[bm.verts.new(body_pt(t0 + (t1 - t0) * i / nt_, a0 + (a1 - a0) * k / na_, infl)) for k in range(na_ + 1)]
         for i in range(nt_ + 1)]
    for i in range(nt_):
        for k in range(na_):
            bm.faces.new((g[i][k], g[i + 1][k], g[i + 1][k + 1], g[i][k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm_obj(name, bm, mat)


def frame_loop(t0, t1, a0, a1, infl, n=20):
    pts = []
    pts += [body_pt(t0 + (t1 - t0) * i / n, a0, infl) for i in range(n)]
    pts += [body_pt(t1, a0 + (a1 - a0) * i / n, infl) for i in range(n)]
    pts += [body_pt(t1 - (t1 - t0) * i / n, a1, infl) for i in range(n)]
    pts += [body_pt(t0, a1 - (a1 - a0) * i / n, infl) for i in range(n)]
    return pts


for side, sgn in (("L", 1), ("R", -1)):
    for j, (t0, t1, a0, a1) in enumerate(WINS):
        if sgn < 0:
            a0, a1 = math.pi - a1, math.pi - a0
        # dark interior inset (reads as depth) then glass on top
        patch(f"win_dark_{side}{j}", t0, t1, a0, a1, VELVET, -0.005)
        patch(f"glass_{side}{j}", t0, t1, a0, a1, GLASS, 0.004)
        obj(P.tube(f"winframe_{side}{j}", frame_loop(t0, t1, a0, a1, 0.012), 0.02, GOLD, None, seg=8, closed=True))
    # door outline around rear window, handle
    t0, t1 = 0.27, 0.55
    a0, a1 = (-0.5, 1.0) if sgn > 0 else (math.pi - 1.0, math.pi + 0.5)
    obj(P.tube(f"door_line_{side}", frame_loop(t0, t1, a0, a1, 0.006), 0.007, GOLD, None, seg=6, closed=True))
    hp = body_pt(0.5, -0.25 if sgn > 0 else math.pi + 0.25, 0.03)
    cyl(f"door_handle_{side}", 0.012, 0.12, GOLD, hp, (math.pi / 2, 0, 0))
    # gold filigree scroll on tail panel
    pts = []
    for i in range(40):
        u = i / 39
        ang = (-0.35 + 0.5 * math.sin(u * math.pi * 2.0) * (1 - u)) if sgn > 0 else math.pi - (-0.35 + 0.5 * math.sin(u * math.pi * 2.0) * (1 - u))
        pts.append(body_pt(0.07 + 0.18 * u, ang, 0.008))
    obj(P.tube(f"filigree_{side}", pts, 0.008, GOLD, None, seg=6))
    # emblem medallion
    mp = body_pt(0.14, 0.32 if sgn > 0 else math.pi - 0.32, 0.01)
    md = cyl(f"crest_{side}", 0.08, 0.02, GOLD, mp, (0, math.pi / 2, 0))
    md.rotation_euler = (0, math.pi / 2 * sgn, 0)
    # brass lamp on the nose shoulders
    lp = body_pt(0.9, 0.25 if sgn > 0 else math.pi - 0.25, 0.08)
    lb = obj(P.lathe(f"lamp_body_{side}", [(0, -0.12), (0.05, -0.1), (0.07, 0.0), (0.06, 0.06), (0.03, 0.1), (0.015, 0.16), (0, 0.18)], BRASS, None, seg=24))
    lb.location = lp
    sphere(f"lamp_glow_{side}", 0.055, LAMP, lp + Vector((0, 0.03, 0.0)), scale=(0.9, 0.9, 1.0))
    tube(f"lamp_arm_{side}", [body_pt(0.86, 0.12 if sgn > 0 else math.pi - 0.12, 0.0), lp + Vector((0, -0.02, -0.1))], 0.012, BRASS)
    li = bpy.data.lights.new(f"lamp_light_{side}", "POINT"); li.energy = 12; li.color = (1, 0.7, 0.35); li.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(f"lamp_light_{side}", li); obj(lo); lo.location = lp + Vector((0, 0.04, 0))

# red velvet seat inside (visible through glass) + driver bench
box("seat_back", (0.8, 0.16, 0.5), VELVET, (0, 0.55, BZ0 + 0.72), bev=0.05)
box("seat_base", (0.8, 0.45, 0.14), VELVET, (0, 0.8, BZ0 + 0.42), bev=0.05)
box("seat_back2", (0.7, 0.16, 0.42), VELVET, (0, 1.35, BZ0 + 0.7), (0.1, 0, 0), bev=0.05)
for i in range(5):
    sphere(f"seat_button{i}", 0.018, GOLD, (-0.4 + 0.2 * i, 0.52, BZ0 + 0.85))

# roof: small gilded crown rail + lantern
for i, t in enumerate((0.3, 0.45, 0.6, 0.75)):
    p = body_pt(t, math.pi / 2, 0.0)
    cyl(f"roof_post{i}", 0.012, 0.09, GOLD, p + Vector((0, 0, 0.045)), seg=12)
pass  # tube("roof_rail", [body_pt(0.28, math.pi / 2, 0.09), body_pt(0.5, math.pi / 2, 0.1), body_pt(0.77, math.pi / 2, 0.09)], 0.014, GOLD)

# number plate at the tail under the finial
pl = box("number_plate", (0.34, 0.015, 0.12), PLATE, (0, BY0 + 0.13, BZ0 + 0.5), bev=0.005)
box("plate_frame", (0.37, 0.01, 0.15), GOLD, (0, BY0 + 0.137, BZ0 + 0.5), bev=0.004)
txt = bpy.data.curves.new("plate_txt", "FONT"); txt.body = "UC 7"; txt.size = 0.085; txt.align_x = "CENTER"; txt.align_y = "CENTER"; txt.extrude = 0.004
to = bpy.data.objects.new("plate_text", txt); obj(to); to.data.materials.append(CREAM)
to.location = (0, BY0 + 0.118, BZ0 + 0.5); to.rotation_euler = (math.pi / 2, 0, math.pi)

# ------------------------------------------------------------------ chassis
RW_Y, RW_R = -1.45, 1.0           # rear drive wheel
FW_Y, FW_R = 2.05, 0.42           # front wheel


def wheel(name, R, y, width, spokes, mat_rim, mat_spoke, teeth=0, hub_r=0.12):
    piv = bpy.data.objects.new(name, None); obj(piv); piv.location = (0, y, R); piv.empty_display_size = R
    # tyre + rim (wheel plane = YZ, axle = X)
    rot = (0, math.pi / 2, 0)
    torus(name + "_tyre", R - 0.035, 0.045, TYRE, (0, 0, 0), rot, piv, seg=128, mseg=14)
    for xo in (-width / 2, width / 2):
        torus(name + f"_rim{xo:+.2f}", R - 0.09, 0.028, mat_rim, (xo, 0, 0), rot, piv, seg=128)
    rb = bmesh.new()
    seg = 128
    vs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for xo in (-width / 2, width / 2):
            vs.append(rb.verts.new((xo, (R - 0.08) * math.cos(a), (R - 0.08) * math.sin(a))))
    for i in range(seg):
        j = (i + 1) % seg
        rb.faces.new((vs[2 * i], vs[2 * j], vs[2 * j + 1], vs[2 * i + 1]))
    band = bm_obj(name + "_rimband", rb, mat_rim, piv)
    sol = band.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.025
    # spokes: double-laced, tapered, curved
    sp = bmesh.new()
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        for side in (-1, 1):
            p0 = Vector((side * hub_r * 0.9, hub_r * math.cos(a + side * 0.08), hub_r * math.sin(a + side * 0.08)))
            p1 = Vector((side * width * 0.2, (R - 0.09) * math.cos(a), (R - 0.09) * math.sin(a)))
            mid = (p0 + p1) / 2 + Vector((side * 0.02, 0, 0))
            path = P.catmull([p0, mid, p1], 6)
            to_ = P.tube("_sp", path, 0.016 if R > 0.6 else 0.011, mat_spoke, None, seg=8, radius_fn=lambda t: 1.3 - 0.5 * t)
            sp.from_mesh(to_.data); bpy.data.objects.remove(to_)
    bm_obj(name + "_spokes", sp, mat_spoke, piv)
    # hub
    hb = obj(P.lathe(name + "_hub", [(0, -0.2), (0.05, -0.2), (0.06, -0.14), hub_r * 0.8 and (hub_r * 0.8, -0.1), (hub_r, -0.04),
                                     (hub_r, 0.04), (hub_r * 0.8, 0.1), (0.06, 0.14), (0.05, 0.2), (0, 0.2)], mat_rim, None, seg=32), piv)
    hb.rotation_euler = (0, math.pi / 2, 0)
    for k in range(8):
        a = 2 * math.pi * k / 8
        sphere(name + f"_hubbolt{k}", 0.012, BRASS, (0.045 * (1 if k % 2 else -1) + 0, hub_r * 0.6 * math.cos(a), hub_r * 0.6 * math.sin(a)), piv, seg=8)
    if teeth:
        # outer toothed drive ring on the left face
        TR = R * 0.72
        torus(name + "_gear_ring", TR, 0.03, BRONZE, (0.17, 0, 0), rot, piv, seg=128)
        tb = bmesh.new()
        for k in range(teeth):
            a = 2 * math.pi * k / teeth
            g = bmesh.ops.create_cube(tb, size=1)
            bmesh.ops.scale(tb, vec=(0.04, 0.05, 0.055), verts=g["verts"])
            bmesh.ops.translate(tb, vec=(0, 0, TR + 0.045), verts=g["verts"])
            bmesh.ops.rotate(tb, cent=(0, 0, 0), matrix=Matrix.Rotation(a, 3, "X"), verts=g["verts"])
            bmesh.ops.translate(tb, vec=(0.17, 0, 0), verts=g["verts"])
        to_ = bm_obj(name + "_gear_teeth", tb, BRONZE, piv, smooth=False); P.bevel(to_, 0.006, 1)
        for k in range(6):
            a = 2 * math.pi * k / 6
            tube(name + f"_gear_spoke{k}", [(0.17, hub_r * math.cos(a), hub_r * math.sin(a)), (0.17, TR * math.cos(a), TR * math.sin(a))], 0.02, BRONZE, piv)
    return piv


rw = wheel("rear_wheel", RW_R, RW_Y, 0.18, 20, BRONZE, IRON, teeth=72)
fw = wheel("front_wheel", FW_R, FW_Y, 0.1, 12, BRONZE, IRON)
drive(rw, "rotation_euler", 0, f"-t/{RW_R}")
drive(fw, "rotation_euler", 0, f"-t/{FW_R}")

# rear fork: iron plates either side of the big wheel, sweeping forward to the body
for sgn in (1, -1):
    x = 0.26 * sgn
    tube(f"rear_arm_upper_{'L' if sgn>0 else 'R'}", [(x, RW_Y, RW_R), (x, RW_Y + 0.5, RW_R + 0.25), (x * 1.2, -0.2, BZ0 + 0.35), (x * 1.6, 0.4, BZ0 + 0.1)], 0.045, IRON)
    tube(f"rear_arm_lower_{'L' if sgn>0 else 'R'}", [(x, RW_Y, RW_R), (x, RW_Y + 0.6, 0.72), (x * 1.3, 0.0, 0.62), (x * 1.6, 0.5, BZ0 - 0.02)], 0.04, IRON)
    cyl(f"axle_cap_{sgn}", 0.09, 0.06, BRASS, (x + 0.03 * sgn, RW_Y, RW_R), (0, math.pi / 2, 0))
    # long swan-neck front arms
    tube(f"front_arm_{'L' if sgn>0 else 'R'}", [(0.55 * sgn, 0.6, BZ0 - 0.02), (0.6 * sgn, 1.3, BZ0 - 0.1), (0.4 * sgn, 1.75, 1.0), (0.17 * sgn, FW_Y, FW_R + 0.25), (0.13 * sgn, FW_Y, FW_R)], 0.035, IRON, n=12)
    tube(f"front_brace_{'L' if sgn>0 else 'R'}", [(0.5 * sgn, 1.1, BZ0 - 0.05), (0.3 * sgn, 1.6, 0.6), (0.13 * sgn, FW_Y, FW_R)], 0.022, BRONZE)
    cyl(f"front_axle_cap_{sgn}", 0.05, 0.05, BRASS, (0.15 * sgn, FW_Y, FW_R), (0, math.pi / 2, 0))
    # leaf springs under body
    for yy in (0.2, 1.25):
        tube(f"spring_{sgn}_{yy}", [(0.5 * sgn, yy - 0.35, BZ0 + 0.02), (0.5 * sgn, yy, BZ0 - 0.1), (0.5 * sgn, yy + 0.35, BZ0 + 0.02)], 0.02, IRON)
        tube(f"spring2_{sgn}_{yy}", [(0.5 * sgn, yy - 0.25, BZ0 - 0.02), (0.5 * sgn, yy, BZ0 - 0.13), (0.5 * sgn, yy + 0.25, BZ0 - 0.02)], 0.016, IRON)
cyl("rear_axle", 0.035, 0.6, IRON, (0, RW_Y, RW_R), (0, math.pi / 2, 0))
cyl("front_axle", 0.025, 0.32, IRON, (0, FW_Y, FW_R), (0, math.pi / 2, 0))
# gilded swan-neck hangers carrying the coach on the chassis
for sgn in (1, -1):
    for yy in (-0.15, 0.45, 1.1, 1.6):
        t = (yy - BY0) / (BY1 - BY0)
        top = body_pt(t, (-0.9 if sgn > 0 else math.pi + 0.9), 0.0)
        base = Vector((0.52 * sgn, yy, BZ0 - 0.04))
        mid = (top + base) / 2 + Vector((0.1 * sgn, 0.06, 0))
        tube(f"hanger_{sgn}_{yy}", [base, mid, top], 0.022, GOLD)
        sphere(f"hanger_knob_{sgn}_{yy}", 0.03, BRASS, top)
# chassis spine
tube("spine_L", [(0.5, -0.1, BZ0 - 0.04), (0.55, 0.8, BZ0 - 0.06), (0.52, 1.6, BZ0 + 0.02)], 0.035, IRON)
tube("spine_R", [(-0.5, -0.1, BZ0 - 0.04), (-0.55, 0.8, BZ0 - 0.06), (-0.52, 1.6, BZ0 + 0.02)], 0.035, IRON)
for yy in (0.0, 0.7, 1.4):
    cyl(f"crossbar{yy}", 0.025, 1.1, IRON, (0, yy, BZ0 - 0.05), (0, math.pi / 2, 0))

# boiler slung under the body (brass, banded, rivets) + firebox
bo = obj(P.lathe("boiler", [(0, -0.5), (0.12, -0.5), (0.2, -0.46), (0.22, -0.4), (0.22, 0.4), (0.2, 0.46), (0.12, 0.5), (0, 0.5)], BRASS, None, seg=40))
bo.rotation_euler = (math.pi / 2, 0, 0); bo.location = (0, 0.55, 0.45)
for i in range(5):
    torus(f"boiler_band{i}", 0.225, 0.012, IRON, (0, 0.17 + 0.19 * i, 0.45), (math.pi / 2, 0, 0), seg=48, mseg=8)
box("firebox", (0.42, 0.32, 0.34), IRON, (0, -0.05, 0.46), bev=0.03)
box("firebox_door", (0.2, 0.02, 0.16), BRASS, (0, -0.22, 0.44), bev=0.01)
sphere("firebox_glow", 0.05, flat("car_fire", (1.0, 0.4, 0.1), 8.0), (0, -0.215, 0.4), scale=(1.4, 0.2, 0.6))
fl = bpy.data.lights.new("firebox_light", "POINT"); fl.energy = 8; fl.color = (1, 0.45, 0.15)
flo = bpy.data.objects.new("firebox_light", fl); obj(flo); flo.location = (0, -0.32, 0.4)
cyl("steam_dome", 0.07, 0.12, BRASS, (0, 0.75, 0.7), seg=24)
sphere("pressure_gauge", 0.06, CREAM, (0.24, 0.55, 0.52), scale=(0.3, 1, 1))
torus("gauge_bezel", 0.062, 0.01, GOLD, (0.25, 0.55, 0.52), (0, math.pi / 2, 0), seg=32, mseg=6)

# piston + cylinder on the left side, crank pin on the big wheel
CYL_P = Vector((0.33, -0.25, 0.62))
cyl("piston_cylinder", 0.075, 0.42, BRASS, CYL_P, (math.pi / 2 - 0.25, 0, 0))
torus("piston_cyl_ring_a", 0.08, 0.012, GOLD, CYL_P + Vector((0, 0.2, 0.05)), (math.pi / 2 - 0.25, 0, 0), seg=32, mseg=6)
torus("piston_cyl_ring_b", 0.08, 0.012, GOLD, CYL_P + Vector((0, -0.2, -0.05)), (math.pi / 2 - 0.25, 0, 0), seg=32, mseg=6)
CR = 0.35   # crank radius
crank = bpy.data.objects.new("crank_pin", None); obj(crank, rw); crank.location = (0.33, CR, 0)
cyl("crank_pin_geo", 0.03, 0.08, BRASS, (0, 0, 0), (0, math.pi / 2, 0), parent=crank)
# connecting rod: driven object positioned at cylinder; points at crank via damped track
rod_piv = bpy.data.objects.new("piston_rod", None); obj(rod_piv)
rod_piv.location = CYL_P + Vector((0, -0.2, -0.05))
cyl("piston_rod_geo", 0.018, 1.0, IRON, (0, 0, -0.5), (0, 0, 0), parent=rod_piv, seg=12)
dt = rod_piv.constraints.new("DAMPED_TRACK"); dt.target = crank; dt.track_axis = "TRACK_NEGATIVE_Z"
# stretch rod length to crank distance via driver-free approach: scale by distance constraint is overkill; rod geo length chosen to reach
# drive cylinder linkage arm
tube("cyl_steam_pipe", [(0.2, 0.25, 0.55), (0.32, 0.05, 0.75), CYL_P + Vector((0, 0.15, 0.1))], 0.022, BRASS)

# exposed gear train between boiler and big wheel (left side), driven
def gear(name, r, teeth, w, loc, mat, ratio, parent=root):
    piv = bpy.data.objects.new(name, None); obj(piv, parent); piv.location = loc
    cyl(name + "_disc", r, w, mat, (0, 0, 0), (0, math.pi / 2, 0), parent=piv, seg=64)
    tb = bmesh.new()
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        g = bmesh.ops.create_cube(tb, size=1)
        bmesh.ops.scale(tb, vec=(w, 0.03, 0.04), verts=g["verts"])
        bmesh.ops.translate(tb, vec=(0, 0, r + 0.015), verts=g["verts"])
        bmesh.ops.rotate(tb, cent=(0, 0, 0), matrix=Matrix.Rotation(a, 3, "X"), verts=g["verts"])
    bm_obj(name + "_teeth", tb, mat, piv, smooth=False)
    for k in range(5):
        a = 2 * math.pi * k / 5
        cyl(name + f"_hole{k}", r * 0.18, w + 0.01, IRON, (0, r * 0.55 * math.cos(a), r * 0.55 * math.sin(a)), (0, math.pi / 2, 0), 16, piv, 0)
    cyl(name + "_hubcap", r * 0.2, w + 0.03, GOLD, (0, 0, 0), (0, math.pi / 2, 0), parent=piv, seg=24)
    drive(piv, "rotation_euler", 0, f"-t/{RW_R}*{ratio}")
    return piv

gear("gear_a", 0.22, 26, 0.04, (0.5, -0.55, 0.95), BRONZE, -3.0)
gear("gear_b", 0.13, 16, 0.04, (0.5, -0.22, 0.88), BRASS, 5.0)
gear("gear_c", 0.16, 20, 0.04, (-0.5, -0.5, 0.92), BRONZE, -4.0)

# drive sprocket + chain from gear to toothed ring (left)
SPR = Vector((0.43, -0.45, 0.6)); SR = 0.11
gear("sprocket", SR, 14, 0.03, SPR, IRON, -6.5)
TR = RW_R * 0.72 + 0.06
cw = Vector((0.43, RW_Y, RW_R))
# chain: tangent loop around sprocket and ring (approximate: arc sampling of convex hull)
pts = []
for i in range(90):
    a = 2 * math.pi * i / 90
    pts.append(Vector((0, cw.y + TR * math.cos(a), cw.z + TR * math.sin(a))))
for i in range(40):
    a = 2 * math.pi * i / 40
    pts.append(Vector((0, SPR.y + SR * math.cos(a), SPR.z + SR * math.sin(a))))
# convex hull in YZ
P2 = sorted(set((round(p.y, 4), round(p.z, 4)) for p in pts))
def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
lo_, up_ = [], []
for p in P2:
    while len(lo_) >= 2 and cross(lo_[-2], lo_[-1], p) <= 0: lo_.pop()
    lo_.append(p)
for p in reversed(P2):
    while len(up_) >= 2 and cross(up_[-2], up_[-1], p) <= 0: up_.pop()
    up_.append(p)
hull = [Vector((0.43, y, z)) for y, z in lo_[:-1] + up_[:-1]]
chain_path = P.resample(hull + [hull[0]], 0.035)
cb = bmesh.new()
for i in range(len(chain_path) - 1):
    a, b = chain_path[i], chain_path[i + 1]
    d = b - a
    g = bmesh.ops.create_cube(cb, size=1)
    bmesh.ops.scale(cb, vec=(0.035 if i % 2 else 0.025, 0.04, 0.018), verts=g["verts"])
    ang = math.atan2(d.z, d.y)
    bmesh.ops.rotate(cb, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, "X"), verts=g["verts"])
    bmesh.ops.translate(cb, vec=(a + b) / 2, verts=g["verts"])
bm_obj("chain", cb, IRON, smooth=False)

# pipes: boiler -> cylinder, boiler -> exhaust stack behind cabin, whistle
tube("pipe_main", [(0.0, 0.95, 0.5), (0.25, 1.05, 0.55), (0.42, 0.9, 0.7), (0.45, 0.2, 0.72), (0.35, -0.1, 0.7)], 0.025, BRASS, n=12)
tube("pipe_b", [(-0.15, 0.95, 0.45), (-0.35, 0.9, 0.5), (-0.45, 0.3, 0.62), (-0.45, -0.3, 0.8), (-0.3, -0.5, 1.4)], 0.022, BRONZE, n=12)
tube("pipe_c", [(0.1, -0.2, 0.62), (0.15, -0.4, 0.9), (0.22, -0.48, 1.3), (0.2, -0.52, 1.6)], 0.03, BRASS, n=12)
stk = obj(P.lathe("exhaust_stack", [(0, 0), (0.05, 0), (0.045, 0.3), (0.05, 0.42), (0.09, 0.5), (0.1, 0.56), (0.07, 0.58), (0.06, 0.56), (0, 0.56)], BRASS, None, seg=32))
stk.location = (0.2, -0.52, 1.55); stk.rotation_euler = (-0.25, 0, 0)
torus("stack_band", 0.052, 0.01, GOLD, (0.2, -0.51, 1.75), (-0.25, 0, 0), seg=32, mseg=6)
for ex in (-0.18, 0.18):
    tube(f"exhaust_low_{ex}", [(ex, -0.15, 0.32), (ex * 1.4, -0.35, 0.22), (ex * 1.6, -0.55, 0.18)], 0.03, IRON)
    torus(f"exhaust_lip_{ex}", 0.032, 0.008, BRASS, (ex * 1.6, -0.56, 0.18), (math.pi / 2, 0, 0), seg=24, mseg=6)
cyl("whistle", 0.02, 0.14, GOLD, (0, 1.0, 0.72), seg=16)
# driver step + rear footman's step
box("step_L", (0.25, 0.3, 0.02), BRASS, (0.62, 0.45, 0.55)); box("step_R", (0.25, 0.3, 0.02), BRASS, (-0.62, 0.45, 0.55))
tube("step_hanger_L", [(0.6, 0.45, BZ0 - 0.02), (0.65, 0.45, 0.55)], 0.012, IRON)
tube("step_hanger_R", [(-0.6, 0.45, BZ0 - 0.02), (-0.65, 0.45, 0.55)], 0.012, IRON)

# low steam: volume puffs (shot dressing) + emitter empty for FX
st = bpy.data.objects.new("steam_emitter", None); obj(st); st.location = (0, -0.6, 0.18); st.empty_display_type = "SPHERE"; st.empty_display_size = 0.2
steam = bpy.data.collections.new("Carriage_steam"); coll.children.link(steam)
for i, (x, y, z, r) in enumerate([(-0.32, -0.7, 0.2, 0.16), (-0.42, -0.95, 0.22, 0.22), (-0.5, -1.25, 0.28, 0.28),
                                  (0.3, -0.72, 0.18, 0.15), (0.42, -1.0, 0.2, 0.2), (0.55, -1.3, 0.26, 0.26),
                                  (0.0, -1.1, 0.12, 0.2), (0.7, -1.6, 0.3, 0.32), (-0.75, -1.65, 0.32, 0.3)]):
    s = sphere(f"steam_puff{i}", r, STEAM, (x, y, z), parent=st, seg=16, scale=(1.3, 1.5, 0.7))
    s.location = Vector((x, y, z)) - st.location
    for c in s.users_collection: c.objects.unlink(s)
    steam.objects.link(s)
    dm = s.modifiers.new("disp", "DISPLACE"); tx = bpy.data.textures.new(f"cloud{i}", "CLOUDS"); tx.noise_scale = 0.12
    dm.texture = tx; dm.strength = r * 0.6

# ------------------------------------------------------------------ smooth + save
for o in coll.all_objects:
    if o.type == "MESH" and o.name.startswith(("trim", "winframe", "door_line", "filigree", "rear_arm", "front_arm", "pipe", "spring")):
        for p in o.data.polygons: p.use_smooth = True

out = os.path.join(ROOT, "FILM_003_THE_SHADOW_MARKET/03_Sets/props/carriage_final.blend")
for o in list(sc.collection.objects):
    pass
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out, len(coll.all_objects))
