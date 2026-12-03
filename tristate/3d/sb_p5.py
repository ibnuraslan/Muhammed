"""Part 5 storyboard shots."""
import math
import bpy
from mathutils import Vector as V
import tk as T
import tsets as TS
import sb_sets as SS
import exp as X
from sb import open_set
from sb_p1 import mrg, stander, walker, DUSK, MORN
from sb_p2 import kit, lab, off, fun, NIGHT, kit_urn
from sb_p3 import por, hse, container
from sb_p4 import board


def lak():
    return open_set("LAK", lambda: SS.build_LAK(False))


def lakd():
    return open_set("LAKD", lambda: SS.build_LAK(True))


def P5_01():
    lak(); T.look((0, 0, 0), 20, sun_e=1.0, sun_dir=(6, 220))
    return dict(cams=[((-14, -20, 5), (2, 2, -0.5), 30)], grade=dict(fog=dict(start=6, depth=40, amount=0.65)))


def gz(x, y, names=("ground", "lakebed", "terrain")):
    """Highest ground surface under a boot footprint at (x, y) (the ground is displaced, never flat)."""
    dg = bpy.context.evaluated_depsgraph_get(); best = None
    for dx in (-0.16, 0.0, 0.16):
        for dy in (-0.16, 0.0, 0.16):
            o = V((x + dx, y + dy, 30.0))
            for _ in range(4):
                hit, loc, nrm, idx, ob, mtx = bpy.context.scene.ray_cast(dg, o, V((0, 0, -1)))
                if not hit:
                    break
                if ob.name.startswith(names):
                    best = loc.z if best is None else max(best, loc.z); break
                o = loc - V((0, 0, 0.001))
    return (best or 0.0) + 0.012


def jonboat(loc, rz=0.0, name="jonboat"):
    """A 14 ft aluminium jon boat: flat bottom, flared sides, raised square bow, two bench seats, rivet seams along the
    sides, a transom with a small outboard motor."""
    import bmesh
    al = T.mat("aluminium", (0.55, 0.57, 0.58), 0.38, 1.0); dk = T.mat("motor_black", (0.03, 0.03, 0.035), 0.4)
    secs = [(-2.1, 1.40, 0.00, 0.55), (-1.0, 1.44, 0.00, 0.56), (0.8, 1.42, 0.00, 0.56), (1.6, 1.30, 0.08, 0.58),
            (2.0, 1.05, 0.30, 0.62)]
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for (x, w, zb, zt) in secs:
        rings.append([bm.verts.new((x, -w / 2, zb)), bm.verts.new((x, -w / 2 * 1.08, zt)),
                      bm.verts.new((x, w / 2 * 1.08, zt)), bm.verts.new((x, w / 2, zb))])
    for a, b in zip(rings, rings[1:]):
        bm.faces.new((a[0], b[0], b[3], a[3]))          # bottom
        bm.faces.new((a[0], a[1], b[1], b[0]))          # side -y
        bm.faces.new((a[3], b[3], b[2], a[2]))          # side +y
    bm.faces.new((rings[0][0], rings[0][3], rings[0][2], rings[0][1]))     # transom
    bm.faces.new((rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3]))  # bow plate
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    hull = bpy.data.objects.new(name + "_hull", me); T.link(hull); me.materials.append(al)
    sd = hull.modifiers.new("thick", "SOLIDIFY"); sd.thickness = 0.012
    bv = hull.modifiers.new("bev", "BEVEL"); bv.width = 0.01; bv.segments = 2
    parts = [hull]
    for xb in (-1.2, 0.6):
        parts.append(T.box(name + "_bench", (xb, 0, 0.36), (0.28, 1.46, 0.04), al, bevel=0.008))
    for sgn in (-1, 1):
        parts.append(T.box(name + "_gunwale", (0.0, sgn * 0.765, 0.565), (4.0, 0.04, 0.03), al, bevel=0.008))
        for k in range(12):
            parts.append(T.box(name + "_rib", (-1.9 + k * 0.32, sgn * 0.735, 0.28), (0.02, 0.006, 0.5), al))
    parts.append(T.box(name + "_motor_head", (-2.32, 0, 0.82), (0.36, 0.3, 0.34), dk, bevel=0.05))
    parts.append(T.box(name + "_motor_clamp", (-2.14, 0, 0.58), (0.1, 0.2, 0.14), dk, bevel=0.01))
    parts.append(T.box(name + "_motor_shaft", (-2.3, 0, 0.25), (0.08, 0.06, 0.8), dk, bevel=0.01))
    parts.append(T.cyl(name + "_tiller", (-1.95, 0, 0.82), 0.02, 0.6, dk, verts=10, rot=(0, math.pi / 2, 0)))
    root = T.empty(name, (0, 0, 0))
    for o in parts:
        o.parent = root
    root.location = loc; root.rotation_euler.z = math.radians(rz)
    bpy.context.view_layer.update()
    return root


def P5_02():
    lak(); jonboat((1.0, -1.0, -0.28), 30)
    from acts import Kneel
    m = T.Tri("cam_op", **T.ROLES["tech"]); st = Kneel(m, (0.95, -1.05, -0.268), 120, lean=25)
    st.hand("R", (0.66, -0.4, 0.36), elbow=(0.7, 0.2, -0.8)); st.finish(density=0.0)
    objs = T._restyle(m, "tech"); T.ST["figs"].append(dict(m=m, st=st, objs=objs, name=m.name))
    bpy.context.view_layer.update(); w = st.wrist("R")
    top = V((w.x + 0.04, w.y + 0.08, w.z - 0.05)); bot = V((top.x + 0.02, top.y + 0.04, -0.42)); d = top - bot
    c = T.cyl("cam_cable", tuple((top + bot) / 2), 0.006, d.length, T.mat("cable", (0.02, 0.02, 0.02), 0.5), verts=6)
    c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    T.cyl("uw_camera", (bot.x, bot.y, bot.z - 0.08), 0.045, 0.16, T.mat("rugged_black", (0.04, 0.04, 0.04), 0.6), verts=20)
    T.look((1, -1, 0.5), 8, sun_e=1.0, sun_dir=(8, 220))
    T.spot("boat_key", (-2.5, 3.5, 3.0), (0.9, -0.9, 0.1), 900, (1.0, 0.85, 0.65), 35, 0.6)
    return dict(cams=[((-3.4, 4.6, 1.7), (1.0, -1.0, 0.05), 30)])


def P5_03():
    lak(); jonboat((1.0, -1.0, -0.28), 30)
    T.box("monitor_case", (1.72, -1.05, 0.25), (0.42, 0.06, 0.3), T.mat("rugged_black", (0.04, 0.04, 0.04), 0.6), bevel=0.02)
    T.box("monitor_screen", (1.72, -1.085, 0.26), (0.34, 0.005, 0.22), murky_screen())
    T.look((1.5, -1.2, 0.1), 2, sun_e=0.6, sun_dir=(8, 220))
    T.cyl("cam_cable", (0.55, -0.9, -0.05), 0.006, 1.4, T.mat("cable", (0.02, 0.02, 0.02), 0.5), verts=6, rot=(0.5, 0, 0))
    return dict(cams=[((1.55, -1.85, 0.46), (1.72, -1.07, 0.26), 50, 2.8), ((3.0, -3.4, 1.2), (1.0, -1.1, -0.1), 30)], luma=(10, 18))


def P5_04():
    lak()
    for i, (x, y, hd) in enumerate(((-21.5, -1.5, 0), (-22, 1.8, 10))):
        stander("tech", (x, y, gz(x, y)), hd, name=f"pump{i}")
    T.look((-19, 0, 0.5), 10, sun_e=1.4, sun_dir=(20, 140))
    return dict(cams=[((-26, -9, 4.0), (-18, 0.5, -0.3), 30)])


def P5_05():
    open_set("LAKM", lambda: (SS.build_LAK(False), [setattr(o.location, "z", -1.4) for o in bpy.data.objects if o.name == "water"]))
    T.look((0, 0, -1), 20, sun_e=1.4, sun_dir=(20, 140))
    return dict(cams=[((-16, -16, 4.5), (2, 2, -1.6), 32)])


def P5_06():
    lakd()
    for i, x in enumerate((-4, -2, 0, 2)):
        y = -4.0 + (i % 2) * 0.3
        stander("tech", (x, y, gz(x, y)), 90, name=f"s{i}")
    T.look((-1, -3, -1.2), 10, sun_e=1.5, sun_dir=(20, 140))
    return dict(cams=[((-6, -10, 0.4), (-1, -3.4, -1.0), 30), ((8, -14, 9), (-1, -3.6, -1.9), 30)])


def P5_07():
    lakd()
    for i, (x, y, hd) in enumerate(((1.0, -0.2, 40), (4.0, -0.4, 140), (2.6, 2.6, 270))):
        stander("tech", (x, y, gz(x, y)), hd, name=f"s{i}", look=(2.5, 1.0, -1.7))
    T.look((2.5, 1, -1.5), 6, sun_e=1.4, sun_dir=(20, 140))
    return dict(cams=[((-1.6, -6.6, -0.3), (2.5, 1.0, -1.6), 38), ((2.3, -0.8, -1.2), (2.5, 1.0, -1.75), 35, 4.0)])


def P5_08():
    lakd(); T.look((0, 0, -1), 25, sun_e=1.2, sun_dir=(15, 140))
    return dict(cams=[((-3, -24, 22), (0, 0, -2), 30)])


def P5_09():
    mrg(); board((2.5, -6.5, 1.3), filled=[(0, 5), (1, 5), (3, 5), (0, 4), (6, 5), (2, 4)])
    T.look((2.5, -6.5, 1.3), 4, fill=0.5, moon=0.4)
    return dict(cams=[((3.8, -8.6, 1.4), (2.3, -6.5, 1.3), 40, 2.8), ((1.6, -8.4, 0.5), (2.5, -6.5, 1.8), 26)])


def P5_10():
    por(); container((-0.6, 0.35, 1.0))
    for i, x in enumerate((-2.15, -1.45)):
        T.person("official" if i == 0 else "civil", None, -90, name=f"ak{i}", seated=dict(seat=T.seat_at(x, 0.42), floor=0.5))
    T.look((-1.5, 0.3, 1.2), 5, sun_e=0.6, sun_dir=(5, 240))
    return dict(cams=[((-4.2, -2.6, 1.7), (-1.2, 0.4, 1.2), 32), ((-7.0, -7.0, 3.4), (-1.5, 0.3, 1.0), 30)])


def P5_11():
    from sb_p4 import chair_back, SEAT
    off(); chair_back(); container((0.6, 0.6, 0.77))
    T.person("detective", None, -90, name="inv", seated=SEAT())
    stander("civil", (0.6, 0.12), 90, name="mother",
            act=lambda st: (st.hand("R", (0.735, 0.6, 0.86), elbow=(0.7, 0.2, -0.8)), st.hand("L", (0.465, 0.6, 0.86), elbow=(0.7, -0.2, -0.8))))
    T.look((0.6, 0.7, 0.9), 4, fill=0.35, moon=0.3)
    return dict(cams=[((2.0, 0.15, 1.35), (0.6, 0.55, 0.86), 40, 5.6), ((-0.5, 0.2, 1.05), (0.6, 0.62, 0.85), 45, 2.8)])


def P5_12():
    lab(); soil_tray(); T.look((-0.35, 1.3, 0.95), 2, fill=0.35, moon=0.3)
    T.spot("tray_lamp", (-0.8, 0.9, 1.6), (-0.35, 1.3, 0.94), 150, (1.0, 0.82, 0.6), 30, 0.5)
    return dict(cams=[((-0.62, 1.0, 1.12), (-0.35, 1.3, 0.95), 50, 4.0), ((0.8, 0.6, 1.3), (-0.35, 1.3, 0.94), 35)], luma=(11, 19))


def P5_13():
    hse(); T.look((0, 1, 1.5), 12, sun_e=0.8, sun_dir=(6, 250))
    return dict(cams=[((-9.5, -13.0, 1.6), (-1.5, 2.0, 1.4), 32)])


def P5_14():
    kit()
    pap = T.mat("env_paper", (0.75, 0.73, 0.66), 0.85); let = T.mat("paper", (0.8, 0.78, 0.72), 0.85)
    T.box("envelope", (-0.2, 0.0, 0.7715), (0.23, 0.11, 0.003), pap, rot=(0, 0, 0.2))
    import bmesh
    me = bpy.data.meshes.new("flap"); bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-0.115, 0.055, 0.0), (0.115, 0.055, 0.0), (0.0, 0.13, 0.012))]
    bm.faces.new(vs); bm.to_mesh(me); bm.free()
    fl = bpy.data.objects.new("env_flap", me); T.link(fl); me.materials.append(pap)
    fl.location = (-0.2, 0.0, 0.7735); fl.rotation_euler.z = 0.2
    for k, (dy, rx) in enumerate(((0.0, 0.0), (0.052, -0.18))):         # tri-folded letter, top panel lifting
        T.box("letter_panel", (-0.47, 0.13 + dy, 0.7735 + k * 0.006), (0.21, 0.05, 0.002), let, rot=(rx, 0, -0.3))
    T.spot("table_lamp", (-0.1, -0.3, 1.5), (-0.3, 0.05, 0.78), 120, (1.0, 0.75, 0.45), 35, 0.5)
    T.look((-0.3, 0.1, 0.8), 2, **NIGHT)
    return dict(cams=[((0.15, -0.5, 1.05), (-0.32, 0.07, 0.775), 40, 4.0), ((2.0, -2.4, 1.6), (-0.3, 0.1, 0.8), 30)], luma=(10, 18))


def sieve(loc, name="sieve"):
    x, y, z = loc
    bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.012, location=(x, y, z))
    r = bpy.context.active_object; r.name = name; r.data.materials.append(T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0))
    T.cyl(name + "_mesh", (x, y, z - 0.01), 0.148, 0.002, T.mat("mesh_grey", (0.3, 0.3, 0.3), 0.5, 0.6, alpha=0.6), verts=32)


def P5_15():
    lab(); sieve((-0.3, 1.0, 1.05))
    for i, (x, hd) in enumerate(((-1.2, 90), (0.6, 90))):
        stander("tech", (x, 0.55), hd, name=f"ex{i}", look=(x + 0.4, 1.2, 0.95),
                act=lambda st, x=x: (st.hand("R", (x + 0.15, 1.0, 1.05), elbow=(0.7, 0.2, -0.8)), st.hand("L", (x - 0.15, 1.0, 1.05), elbow=(0.7, 0.2, -0.8))))
    T.look((-0.3, 1, 1), 5, fill=0.35, moon=0.3)
    return dict(cams=[((-2.8, -1.2, 1.7), (-0.3, 1.1, 1.0), 30)])


def P5_16():
    lab(); bone_tray(); T.look((0.4, 1.3, 0.95), 2, fill=0.35, moon=0.3)
    T.spot("tray_lamp", (0.9, 0.9, 1.6), (0.4, 1.3, 0.94), 150, (1.0, 0.85, 0.7), 30, 0.5)
    return dict(cams=[((0.62, 1.0, 1.12), (0.4, 1.3, 0.95), 50, 4.0), ((-1.8, -0.8, 1.7), (0.4, 1.3, 0.95), 30)], luma=(12, 20))


def P5_17():
    kit(); container((1.8, 2.1, 0.94))
    stander("civil", (1.6, 1.4), 90, name="mother", look=(1.6, 3.0, 1.5))
    T.look((1.6, 1.6, 1.2), 4, **NIGHT)
    return dict(cams=[((-1.0, -0.8, 1.5), (1.6, 1.6, 1.3), 34), ((1.1, 1.3, 1.15), (1.8, 2.1, 1.0), 45, 2.4)])


def P5_18():
    X.slab((6, 4))
    T.box("exp_container", (1.2, 0, 0.18), (0.4, 0.3, 0.36), X.CLAY, bevel=0.02)
    X.figure("civil", (-1.2, 0, 0), 0, scale=0.35, name="son")
    X.line((-0.8, 0), (0.0, 0), z=0.03)
    return dict(cams=[((0, -2.6, 3.2), (0, 0.1, 0.3), 40), ((-0.2, -1.1, 0.6), (-1.0, 0.0, 0.3), 40, 2.8)], luma=(20, 32), clip=False)


def P5_19():
    lab()
    T.model("magnifying_glass_01", (0.4, 1.2, 1.05), 40, height=0.03)
    stander("tech", (0.3, 0.6), 90, name="ex", look=(0.4, 1.3, 0.93),
            act=lambda st: (st.hand("L", (0.32, 1.12, 1.0), elbow=(0.7, 0.2, -0.8)), st.hand("R", (0.6, 1.05, 0.98), elbow=(0.7, 0.2, -0.8))))
    T.look((0.4, 1.1, 1), 4, fill=0.3, moon=0.3)
    return dict(cams=[((1.9, 0.2, 1.4), (0.4, 1.1, 1.0), 40, 2.8), ((1.0, 1.55, 1.2), (0.45, 1.12, 0.96), 40, 3.2)])


def card(loc, name="card"):
    T.box(name, loc, (0.12, 0.09, 0.002), T.mat("card_white", (0.78, 0.77, 0.72), 0.8))


def P5_20():
    lab(); card((0.6, 1.0, 0.922))
    T.cyl("rivet", (0.6, 1.0, 0.927), 0.006, 0.004, T.mat("copper_scorched", (0.35, 0.16, 0.06), 0.4, 1.0), verts=20)
    T.sphere("rivet_cap", (0.6, 1.0, 0.929), 0.0055, T.mat("copper_scorched", (0.35, 0.16, 0.06), 0.4, 1.0), scale=(1, 1, 0.4))
    T.spot("rivet_warm", (0.4, 0.8, 1.3), (0.6, 1.0, 0.925), 60, (1.0, 0.7, 0.4), 6)
    T.look((0.6, 1.0, 0.93), 1, fill=0.25, moon=0.25)
    return dict(cams=[((0.7, 0.86, 1.03), (0.6, 1.0, 0.925), 70, 5.6)], luma=(10, 18))


def P5_21():
    """A loop of twisted surgical steel wire on the next evidence card."""
    lab(); card((0.85, 1.0, 0.922))
    wm = T.mat("wire_steel", (0.62, 0.62, 0.6), 0.22, 1.0)
    cu = bpy.data.curves.new("wire_c", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0007; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); pts = []
    for k in range(120):                       # two strands twisted together, closing in a loop with short tails
        t = k / 119 * 2 * math.pi * 1.1
        R = 0.016; tw = 0.0012 * math.cos(t * 9)
        pts.append((0.85 + (R + tw) * math.cos(t), 1.0 + (R + tw) * 0.8 * math.sin(t), 0.9245 + 0.0012 * math.sin(t * 9)))
    pts += [(0.85 + 0.03, 1.0 - 0.006, 0.9245), (0.85 + 0.036, 1.0 - 0.012, 0.9245)]
    sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts):
        p_.co = (*q, 1.0)
    w = bpy.data.objects.new("wire", cu); T.link(w); cu.materials.append(wm)
    T.spot("wire_key", (0.6, 0.8, 1.3), (0.85, 1.0, 0.925), 80, (1.0, 0.85, 0.7), 10)
    T.look((0.85, 1.0, 0.93), 1, fill=0.25, moon=0.25)
    return dict(cams=[((0.93, 0.88, 1.0), (0.85, 1.0, 0.925), 70, 5.6)], luma=(10, 18))


def P5_22():
    fun()
    T.model("dining_chair_02", (-2.6, 3.0, 0), 200, height=0.95)
    T.box("suit_folded", (-2.6, 3.0, 0.5), (0.4, 0.35, 0.06), T.mat("suit_wool", (0.035, 0.035, 0.04), 0.85), bevel=0.02)
    T.look((-3.5, 3.2, 0.8), 5, fill=0.3, moon=0.2)
    return dict(cams=[((-1.4, 0.8, 1.3), (-3.6, 3.3, 0.7), 34), ((-1.9, 2.1, 0.9), (-2.6, 3.0, 0.55), 45, 2.4)])


def P5_23():
    off(); card((0.0, 0.65, 0.773))
    T.box("medfile", (0.35, 0.75, 0.773), (0.3, 0.24, 0.01), T.mat("manila", (0.6, 0.5, 0.3), 0.8))
    T.look((0.2, 0.7, 0.8), 2, fill=0.3, moon=0.3)
    return dict(cams=[((-0.2, 0.2, 1.05), (0.2, 0.7, 0.78), 45, 2.4), ((0.55, 0.35, 0.95), (0.15, 0.68, 0.78), 50, 2.4)], luma=(11, 19))


def P5_24():
    lab(); bone_tray(); T.look((0.4, 1.3, 0.95), 2, fill=0.25, moon=0.2)
    T.spot("scope_lamp", (1.2, 1.2, 1.4), (0.4, 1.3, 0.93), 160, (1.0, 0.85, 0.65), 15)
    return dict(cams=[((-0.05, 0.75, 1.5), (0.45, 1.35, 0.95), 32, 5.6), ((-1.2, 0.0, 1.6), (0.4, 1.3, 0.95), 32)], luma=(11, 19))


def P5_25():
    kit(); container((-0.3, 0.1, 0.76))
    T.look((-0.3, 0.1, 0.9), 3, fill=0.15, moon=0.15)
    return dict(cams=[((1.6, -1.6, 1.3), (-0.3, 0.1, 0.85), 34), ((-2.4, -2.2, 1.7), (-0.3, 0.1, 0.8), 30)], luma=(9, 16))


def granules(cx, cy, z, n, cols, seed=1, rx=0.2, ry=0.12, rmin=0.0015, rmax=0.004, name="gran"):
    """Many small irregular particles heaped on a tray (granular material, nothing identifiable)."""
    import random as _r
    rng = _r.Random(seed)
    mats = [T.mat(f"{name}_m{i}", c, 0.85) for i, c in enumerate(cols)]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    src = bpy.context.active_object; me = src.data; bpy.data.objects.remove(src)
    for i in range(n):
        u, v = rng.uniform(-1, 1), rng.uniform(-1, 1)
        if u * u + v * v > 1:
            continue
        h = 0.028 * (1 - (u * u + v * v)) + 0.004
        r = rng.uniform(rmin, rmax)
        o = bpy.data.objects.new(f"{name}{i}", me.copy()); T.link(o)
        o.data.materials.append(mats[rng.randrange(len(mats))])
        o.location = (cx + u * rx, cy + v * ry, z + h + r * 0.4)
        o.scale = (r * rng.uniform(0.7, 1.3), r * rng.uniform(0.7, 1.3), r * rng.uniform(0.5, 0.9))
        o.rotation_euler = (rng.uniform(0, 3.14), rng.uniform(0, 3.14), rng.uniform(0, 3.14))


def soil_tray():
    """The Akers container's contents in the chips tray's place: dark potting soil with grey cement dust."""
    for o in list(bpy.data.objects):
        if o.name.startswith("tray1_chip"):
            bpy.data.objects.remove(o, do_unlink=True)
    h = bpy.data.objects.get("tray1_heap")
    if h:
        h.data.materials.clear(); h.data.materials.append(T.tex("brown_mud_02", scale=8.0, tint=(0.18, 0.13, 0.09), name="soil_heap"))
    granules(-0.35, 1.3, 0.92, 1400, [(0.035, 0.025, 0.018), (0.06, 0.042, 0.028), (0.05, 0.035, 0.022), (0.4, 0.4, 0.39)], seed=3, rmin=0.001, rmax=0.0028, name="soil")


def bone_tray():
    """Pale grey cremated granules on the grit tray (no identifiable shapes)."""
    granules(0.4, 1.3, 0.92, 700, [(0.62, 0.61, 0.58), (0.5, 0.5, 0.48), (0.7, 0.68, 0.64)], seed=5, name="ash")


def murky_screen():
    """A murky underwater-camera picture: dark green noise, nothing identifiable."""
    m = bpy.data.materials.new("murky_screen"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.02, 0.05, 0.03, 1); ramp.color_ramp.elements[1].color = (0.12, 0.2, 0.1, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 3.0; nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m
