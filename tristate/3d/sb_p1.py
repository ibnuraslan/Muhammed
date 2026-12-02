"""Part 1 storyboard shots (one function per base shot; second angles come from extra cams or sb.alt_cam).
Property coordinates: see tsets.property_tsp (crematory at the origin, front door at (1.5, -3.5), office door (-7.1, -2.75),
propane tank (9, 1.5), chimney (4.3, 2.3), tree line + covered shapes y 9.5-16, shed (-17, 5), vaults x 13.5-17.7 y 11.5,
hearse (-9.5, -6.8), van (-14.5, -3.5), gravel drive south from (-2, -6))."""
import math
import bpy
from mathutils import Vector as V
import tk as T
import tsets as TS
import sb_sets as SS
from sb import open_set

DUSK = dict(sun_e=2.2, sun_dir=(10, 235))
MORN = dict(sun_e=1.6, sun_dir=(14, 120))


def tsp(**kw):
    return open_set("TSP", SS.build_TSP)


def walker(role, feet, heading, phase=0.25, look=None, name=None):
    return T.person(role, feet, heading, name=name, act=lambda st: st.walk(phase), look=look)


def stander(role, feet, heading, look=None, name=None, act=None):
    return T.person(role, feet, heading, name=name, act=act, look=look)


def torch(fig, target, energy=600, side="R", size=22):
    """A flashlight held in the figure's hand, beam toward target: the barrel sits in front of the palm (never inside
    the forearm), and the spot starts at its lens."""
    st = fig["st"]; w = st.wrist(side)
    d = (V(target) - w); d.normalize()
    c = w + d * 0.23
    fl = T.cyl("flashlight", tuple(c), 0.022, 0.16, T.mat("torch_black", (0.03, 0.03, 0.03), 0.4), verts=12)
    fl.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    T.spot("torch", tuple(c + d * 0.11), target, energy, (1.0, 0.92, 0.8), size_deg=size, blend=0.5, soft=0.02)


def torch_pose(target, side="R"):
    def f(st):
        import poses as PO
        st.hand(side, target_near(st, target, side), elbow=(0.7, 0.2, -0.8))
        PO.grip(st.m.h, side, 1.0)              # closed fist round the barrel
    return f


def target_near(st, target, side):
    sh = st.M @ st.m.h.bone_head(f"upperarm01.{side}")
    d = (V(target) - sh); d.normalize()
    return tuple(sh + d * 0.5 + V((0, 0, -0.1)))


# ============================================================================ hook
def P1_01():
    tsp(); TS.propane_truck((-5.6, -22, 0), 75)
    T.look((-5, -20, 1), 12, **DUSK)
    return dict(cams=[((-4.0, -26.2, 1.3), (-5.6, -20.5, 1.7), 24, 4.0)])


def P1_02():
    tsp(); TS.propane_truck((-3.6, -13.5, 0), 72)
    T.look((-3, -12, 1), 12, **DUSK)
    return dict(cams=[((0.6, -20.5, 1.1), (-2.8, -10.5, 1.6), 26)])


def P1_03():
    tsp(); TS.propane_truck((-3.0, -10.0, 0), 80, lights=False)
    w = walker("worker", (6.4, -1.2), 75, 0.3, look=(9, 1.5, 1.0), name="cook")
    T.look((6.5, 0, 1), 10, **DUSK)
    return dict(cams=[((6.2, -4.4, 1.7), (8.2, 1.2, 1.0), 35, 4.5)])


def P1_04():
    tsp()
    stander("worker", (5.8, 4.6), 120, look=(2.5, 10.5, 0.2), name="cook")
    T.look((4, 7, 1), 10, **DUSK)
    return dict(cams=[((7.9, 2.3, 2.0), (1.6, 10.6, 0.2), 50, 4.0)])


def P1_05():
    """Macro at ground level: the stained sheet's hem on the leaf litter, its mound (a human-sized covered form)
    silhouetted against the dark tree line; a corner lifts in the wind. Nothing beneath is ever visible."""
    tsp()
    c = bpy.data.objects.get("cover1"); p = c.location if c else V((-1.2, 10.4, 0))
    TS.leaves((p.x, p.y), 1.6, 60, seed=55)
    T.look((p.x, p.y, 0.2), 4, **DUSK)
    T.spot("sheet_rake", (p.x + 2.5, p.y - 0.6, 0.5), (p.x, p.y, 0.15), 1800, (1.0, 0.8, 0.5), 35, 0.7)
    T.spot("sheet_rim", (p.x - 1.5, p.y + 2.5, 1.2), (p.x, p.y, 0.2), 900, (1.0, 0.9, 0.7), 35, 0.7)
    return dict(cams=[((p.x + 1.6, p.y - 1.7, 0.28), (p.x - 0.1, p.y + 0.1, 0.16), 45, 3.5)])


# ============================================================================ teaser
def P1_06():
    tsp()
    T.look((2, 0, 2), 14, **DUSK)
    return dict(cams=[((-6.0, -13.0, 2.2), (1.5, -1.0, 2.5), 32)])


def P1_07():
    tsp(); TS.propane_truck((-3.0, -10.0, 0), 80, lights=False)
    T.look((0, 0, 0), 30, **DUSK)
    return dict(cams=[((-32, -40, 30), (0, 0, 0), 32)])


def P1_08():
    tsp(); TS.propane_truck((-3.5, -11.0, 0), 80, lights=False)
    stander("worker", (-7.25, -3.3), 80, look=(-7.0, -2.7, 1.55), name="cook",
            act=lambda st: st.hand("R", (-6.95, -2.86, 1.42), elbow=(0.3, 0.1, -1.0), hand_dir=(0.1, 1.0, 0.2)))
    T.look((-7, -3, 1), 8, **DUSK)
    return dict(cams=[((-5.4, -4.9, 1.6), (-7.2, -2.9, 1.3), 35)])


def P1_09():
    tsp()
    walker("worker", (-3.4, 4.1), 0, 0.6, look=(2, 4.5, 1.2), name="cook")
    T.look((-3, 4, 1), 9, **DUSK)
    return dict(cams=[((-4.4, 7.6, 1.5), (-2.6, 3.8, 1.1), 28), ((6.2, 5.0, 1.6), (9.0, 1.5, 0.9), 35, 4.0)])


def P1_10():
    tsp(); tr = TS.propane_truck((-3.0, -10.0, 0), 80, lights=False)
    bpy.context.view_layer.update(); M = tr.matrix_world
    tgt = M @ V((-3.8, 0.0, 1.25)); cam = M @ V((-6.2, 2.4, 1.55))
    T.spot("reel_key", tuple(M @ V((-5.5, -2.0, 2.6))), tuple(tgt), 500, (1.0, 0.85, 0.6), 30)
    T.look(tuple(tgt), 5, **DUSK)
    return dict(cams=[(tuple(cam), tuple(tgt), 35, 4.0)], luma=(12, 20))


def P1_11():
    tsp()
    stander("worker", (-0.8, 7.2), 95, look=(-1, 11, 0.2), name="cook")
    T.look((-0.8, 8, 1), 8, **DUSK)
    return dict(cams=[((-0.4, 4.3, 0.55), (-0.9, 9.0, 1.2), 26, 4.0)])


def P1_12():
    tsp()
    stander("worker", (-0.8, 7.2), 95, look=(-1, 11, 0.2), name="cook")
    T.look((0, 10, 1), 12, **DUSK)
    return dict(cams=[((3.6, 5.8, 2.9), (0.2, 10.6, 0.0), 30), ((1.2, 8.9, 0.4), (-0.4, 10.2, 0.12), 35, 3.2)])


def P1_13():
    tsp(); TS.propane_truck((-7.0, -11.5, 0), 80, lights=False)
    walker("worker", (-1.6, -5.8), 235, 0.2, look=(-5, -10, 1.6), name="cook")
    T.look((-1.5, -6, 1), 8, **DUSK)
    return dict(cams=[((-0.2, -10.2, 1.5), (-1.6, -5.6, 1.2), 34, 4.0)])


def P1_14():
    tsp(); TS.propane_truck((-3.0, -10.0, 0), 80, lights=False)
    T.look((0, 0, 0), 30, **DUSK)
    return dict(cams=[((24, -30, 22), (-2, 2, 0), 30)])


def P1_15():
    tsp()
    for o in list(bpy.data.objects):          # explainer: drop the trees beyond the clearing, keep the model readable
        if o.instance_type == 'COLLECTION' and (o.location.length > 26):
            bpy.data.objects.remove(o)
    pins = []
    import random
    rng = random.Random(5)
    for i, o in enumerate([o for o in bpy.data.objects if o.name.startswith("cover") and o.type == 'MESH']):
        pins.append(o.location.copy())
    for (x, y) in ((-16, 5), (14.5, 11.5), (16, 11.6), (-9.5, -6.8), (-14.5, -3.5), (3, 1), (-12, 9), (8, 12), (-6, 13)):
        pins.append(V((x, y, 0)))
    SS.exp_restyle()
    hot = T.mat("exp_hot", T.YEL, 0.4, emit=T.YEL, estr=3.0)
    for i, p in enumerate(pins):
        T.cyl(f"pin{i}", (p.x, p.y, 1.6), 0.14, 3.2, hot, verts=12); T.sphere(f"pinh{i}", (p.x, p.y, 3.4), 0.7, hot)
    T.area("exp_key", (-10, -20, 40), (0, 0, 0), 20, 30000, (0.9, 0.95, 1.0))
    return dict(cams=[((0, -6, 58), (0, 3, 0), 30)], luma=(25, 35), clip=False)


def P1_16():
    tsp()
    for i, x in enumerate((-4.5, -9.0)):
        TS.patrol_car((x, -12 - i * 6.5, 0), 70 + i * 8, name=f"patrol{i}")
    a = stander("deputy", (-2.0, -7.4), 70, name="dep1", act=torch_pose((-0.5, -3.4, 1.2)))
    b = walker("deputy", (-3.2, -8.3), 68, 0.55, name="dep2")
    torch(a, (1.0, -3.4, 1.0))
    T.look((-2.5, -8, 1), 10, sun_e=0.4, sun_dir=(5, 240))
    return dict(cams=[((-0.6, -12.6, 1.4), (-1.9, -5.5, 1.3), 30, 4.0)])


def P1_17():
    tsp()
    a = stander("deputy", (0.9, -5.2), 75, name="dep1", act=torch_pose((1.5, -3.3, 1.2)))
    b = stander("deputy", (2.0, -5.5), 100, name="dep2", act=torch_pose((1.6, -3.3, 1.3), side="L"))
    torch(a, (1.5, -2.0, 1.0)); torch(b, (1.6, -2.0, 1.3), side="L")
    T.look((1.5, -4, 1), 8, sun_e=0.3, sun_dir=(5, 240))
    return dict(cams=[((1.6, -8.6, 1.6), (1.5, -3.4, 1.25), 30)], luma=(10, 18))


# ============================================================================ the urn at home
def hom():
    return open_set("HOM", SS.build_HOM)


def P1_18():
    hom(); T.look((1, 0.5, 1), 6, fill=0.25, moon=0.2)
    return dict(cams=[((-1.2, -2.3, 1.45), (2.55, 1.2, 1.1), 26)])


def P1_19():
    hom(); T.look((2.5, 1.2, 1.1), 3, fill=0.2, moon=0.2)
    T.spot("urn_kiss", (1.6, 0.4, 1.9), (2.55, 1.25, 1.18), 80, (1.0, 0.7, 0.4), 18)
    return dict(cams=[((1.75, 0.75, 1.28), (2.55, 1.25, 1.17), 65, 2.0)])


# ============================================================================ the search
def P1_21():
    tsp()
    for i, (x, y, rz) in enumerate(((-4.5, -12, 70), (-9, -18.5, 78), (-2.0, -8.0, 30))):
        TS.patrol_car((x, y, 0), rz, name=f"patrol{i}")
    T.look((-3, -8, 1), 20, **MORN)
    return dict(cams=[((-18, -26, 9), (-2, -6, 1), 30)])


def P1_22():
    tsp()
    h = bpy.data.objects.get("cr_door_hinge")
    if h:
        h.rotation_euler.z = math.radians(-100)
    a = walker("deputy", (1.5, -5.15), 90, 0.3, name="dep1")
    b = stander("deputy", (0.5, -5.4), 75, name="dep2", act=torch_pose((1.5, -3.0, 1.4)))
    torch(b, (1.5, -1.0, 1.1))
    T.point("inside_dark", (1.5, -1.5, 2.2), 5, (1.0, 0.7, 0.4))
    T.look((1.2, -4.5, 1), 8, **MORN)
    return dict(cams=[((0.8, -8.4, 1.75), (1.4, -3.0, 1.3), 28)])


def P1_23():
    open_set("MAP", SS.build_MAP)
    import mapgeo as MG
    MG.pin("NOBLE, GA", h=2.2)
    for nm in ("CHATTANOOGA",):
        x, y = MG.xy(*MG.PLACES[nm]); T.sphere("city_" + nm, (x, y, 0.62), 0.14, T.mat("city", (0.9, 0.9, 0.85), 0.4, emit=(1, 1, 1), estr=1))
    x, y = MG.xy(*MG.PLACES["NOBLE, GA"])
    T.area("map_key", (x - 6, y - 10, 18), (x, y - 2, 0), 14, 6000, (1.0, 0.85, 0.6))
    T.area("map_fill", (x + 6, y + 6, 12), (x, y, 0), 14, 1500, (0.7, 0.8, 1.0))
    return dict(cams=[((x - 0.8, y - 10.5, 11.0), (x - 0.4, y - 2.2, 0.3), 30), ((x - 0.6, y - 4.0, 4.6), (x, y - 0.3, 0.4), 35)], luma=(16, 28), clip=False)


def exp_chain(items, hot=(), lines=(), size=(9, 6)):
    """Explainer: small models on the blue-grey slab + #E3FF00 links."""
    T.setup(); SS.exp_slab(size)
    hotm = T.mat("exp_hot", T.YEL, 0.4, emit=T.YEL, estr=2.5); clay = T.mat("exp_clay", (0.3, 0.33, 0.38), 0.7)
    objs = {}
    for name, (aid, loc, h, rz) in items.items():
        piv, ms = T.model(aid, loc, rz, height=h)
        for o in ms:
            o.data.materials.clear(); o.data.materials.append(hotm if name in hot else clay)
        objs[name] = piv
    for (a, b) in lines:
        pa, pb = V(items[a][1]), V(items[b][1])
        d = pb - pa; L = d.length
        c = T.cyl("link", tuple((pa + pb) / 2 + V((0, 0, 0.05))), 0.03, L, hotm, verts=10)
        c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return objs


def house_model(name, loc, w=1.0, d=0.8, h=0.6, mat=None):
    x, y, z = loc
    T.box(name + "_b", (x, y, z + h / 2), (w, d, h), mat)
    T.box(name + "_r", (x, y, z + h + 0.12), (w * 1.05, d * 0.75, 0.25), mat, rot=(math.radians(0), 0, 0))


def star(name, loc, r=0.5, h=0.12, mat=None):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); pts = []
    for i in range(12):
        rr = r if i % 2 == 0 else r * 0.5; a = math.pi / 2 + i * math.pi / 6
        pts.append(bm.verts.new((loc[0] + rr * math.cos(a), loc[1] + rr * math.sin(a), loc[2])))
    f = bm.faces.new(pts); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += h
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); T.link(o); me.materials.append(mat)
    b = o.modifiers.new("bev", "BEVEL"); b.width = 0.02; b.segments = 2
    return o


def bldg(name, loc, w, d, h, mat, roof=True):
    x, y, z = loc
    T.box(name, (x, y, z + h / 2), (w, d, h), mat, bevel=0.02)
    for i in range(int(w / 0.35)):
        for j in range(max(1, int(h / 0.35) - 1)):
            T.box(name + "_win", (x - w / 2 + 0.2 + i * 0.35, y - d / 2 - 0.005, z + 0.25 + j * 0.35), (0.16, 0.01, 0.18),
                  T.mat("exp_win", (0.12, 0.14, 0.18), 0.4))


def P1_24():
    """A tip: phone call -> EPA office -> sheriff. Real-detail miniatures on the explainer slab."""
    import exp as X
    X.slab((10, 6))
    X.desk_phone((-3.4, -0.2, 0), 5.0, rz=20)
    ob = X.office_building((0.2, 0.8, 0), 0.065, hot=False)
    bpy.context.view_layer.update()
    W, D, H = 24 * 0.065, 14 * 0.065, (4 * 3.6 + 0.8) * 0.065
    for (dx, dy, sx, sy) in ((0, -D / 2 - 0.013, W + 0.05, 0.02), (0, D / 2 + 0.013, W + 0.05, 0.02), (W / 2 + 0.013, 0, 0.02, D + 0.05), (-W / 2 - 0.013, 0, 0.02, D + 0.05)):
        T.box("epa_rim", (0.2 + dx, 0.8 + dy, H + 0.01), (sx, sy, 0.025), X.HOT)
    T.box("epa_door_glow", (0.2, 0.8 - D / 2 - 0.02, 0.15), (0.35, 0.01, 0.2), X.HOT)
    T.point("epa_glow", (0.2, 0.8 - D / 2 - 0.4, 0.4), 15, (0.85, 1.0, 0.2), soft=0.2)
    X.sheriff_badge((3.5, -0.3, 0.02), 11.0, rz=-10)
    X.line((-2.6, -0.1), (-0.9, 0.2), z=0.03); X.line((1.4, 0.2), (2.9, -0.2), z=0.03)
    for (x, y) in ((-4.2, 1.8), (-1.6, 2.2), (2.2, 2.0), (4.3, 1.4)):
        TS.tree((x, y), 1.2, x * 40, var=int(abs(x) * 3) % 6)
    X.restyle_instances()
    return dict(cams=[((0, -5.6, 4.4), (0, 0.4, 0.3), 32), ((3.0, -1.6, 1.0), (3.5, -0.3, 0.1), 50, 2.8)], clip=False)


def P1_25():
    spec = P1_15()
    return dict(cams=[((0, -2, 70), (0, 3, 0), 30)], luma=(25, 35), clip=False)


def P1_26():
    tsp()
    for i, (x, y, hd) in enumerate(((-6, 14.5, 95), (-3.2, 15.8, 90), (-0.4, 15.0, 85), (2.6, 16.2, 92))):
        f = stander("deputy" if i % 2 else "detective", (x, y), hd, name=f"line{i}", act=torch_pose((x + 0.3, y + 2.5, 0.2)))
        torch(f, (x + 0.4, y + 4.0, 0.0), energy=400)
    T.look((-2, 15, 1), 10, **MORN)
    return dict(cams=[((-7.5, 10.8, 1.5), (-1.0, 16.5, 1.0), 28)])


def P1_27():
    tsp()
    flag = T.mat("flag_yel", T.YEL, 0.4, emit=T.YEL, estr=0.6)
    for i, (x, y) in enumerate(((-2.4, 9.2), (-0.7, 10.0), (1.0, 9.5), (2.4, 10.8))):
        T.cyl(f"flagwire{i}", (x, y, 0.35), 0.003, 0.7, T.mat("wire", (0.6, 0.6, 0.6), 0.3, 1.0), verts=6)
        T.box(f"flag{i}", (x + 0.05, y, 0.65), (0.1, 0.005, 0.07), flag)
    walker("deputy", (0.0, 8.6), 0, 0.5, name="boots")
    T.look((0, 9.5, 0.3), 5, **MORN)
    return dict(cams=[((-2.6, 8.0, 0.28), (0.6, 9.8, 0.25), 32, 3.0)])


def shd():
    return open_set("SHD", SS.build_SHD)


def P1_28():
    shd()
    f = stander("deputy", (0.3, -3.4), 90, name="dep1", act=torch_pose((0.2, 0.0, 0.9)))
    torch(f, (-1.4, 0.6, 0.3), energy=900)
    T.look((0, -1, 1), 6, fill=0.15, moon=0.15)
    return dict(cams=[((1.2, -6.5, 1.55), (0.0, 0.0, 0.9), 26)], luma=(10, 18))


def P1_29():
    shd()
    for n in ("shd_cov3", "shd_tag3", "shd_tag3_string"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o)
    f = stander("detective", (2.2, -1.9), 160, name="inv", act=torch_pose((0, 0, 0.3)))
    torch(f, (-1.6, 0.4, 0.3), energy=700)
    T.look((0, 0, 0.6), 6, fill=0.2, moon=0.2)
    return dict(cams=[((-3.0, -2.2, 1.35), (0.0, 0.6, 0.35), 24)], luma=(11, 19))


def P1_30():
    tsp()
    from acts import Kneel
    T.look((15, 11, 0.6), 8, **MORN)
    f = stander("detective", (12.5, 10.0), 35, name="inv", act=torch_pose((14.9, 11.5, 0.6)))
    torch(f, (14.9, 11.6, 0.6))
    return dict(cams=[((11.0, 7.6, 1.6), (15.2, 11.4, 0.6), 30)])


def P1_31():
    tsp()
    hd = bpy.data.objects.get("hearse"); bpy.context.view_layer.update(); M = hd.matrix_world
    bag = TS.body_bag("hearse_bag", (0, 0), 0, L=1.9, z0=0.64); bag.parent = hd; bag.location = (-1.6, 0, 0.64); bag.rotation_euler = (0, 0, 0)
    TS.tag("hearse_tag", tuple(M @ V((-2.6, -0.25, 0.75))))
    T.spot("hearse_deck", tuple(M @ V((-5.5, 1.5, 2.4))), tuple(M @ V((-2.0, 0, 0.8))), 700, (1.0, 0.85, 0.6), 30)
    T.look(tuple(M @ V((-2.5, 0, 0.8))), 8, **MORN)
    return dict(cams=[(tuple(M @ V((-6.8, 2.4, 1.5))), tuple(M @ V((-2.4, 0.0, 0.85))), 30)])


def P1_32():
    """The white cargo van, sliding door open on the passenger side: covered shapes inside, the deputy's flashlight on them."""
    tsp()
    vn = bpy.data.objects.get("van"); bpy.context.view_layer.update(); M = vn.matrix_world
    for i in range(2):
        bg = TS.body_bag(f"van_bag{i}", (0, 0), 90, L=1.75, z0=0.38); bg.parent = vn; bg.location = (-0.32 + (i - 0.5) * 0.55, -0.1, 0.38); bg.rotation_euler = (0, 0, math.radians(90))
    dp = M @ V((-0.3, -2.6, 0)); hd = math.degrees(math.atan2((M @ V((-0.4, 0, 0)) - dp).y, (M @ V((-0.4, 0, 0)) - dp).x))
    f = stander("deputy", (dp.x, dp.y), hd, name="dep1", act=torch_pose(tuple(M @ V((-0.4, -0.6, 1.0)))))
    torch(f, tuple(M @ V((-0.32, -0.1, 0.5))), energy=1200, size=30)
    T.spot("van_cool", tuple(M @ V((1.5, -4.5, 3.0))), tuple(M @ V((-0.3, -1.0, 1.1))), 1200, (0.85, 0.9, 1.0), 40, 0.6)
    T.look(tuple(M @ V((-0.3, -1.0, 1.0))), 8, **MORN)
    return dict(cams=[(tuple(M @ V((2.6, -5.4, 1.6))), tuple(M @ V((-0.4, -0.6, 1.0))), 30)])


def P1_33():
    shd()
    for n in ("shd_cov3", "shd_tag3", "shd_tag3_string"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o)
    from acts import Kneel
    for i, (x, hd) in enumerate(((-0.4, 90), (0.9, 90))):
        m = T.Tri(f"kneel{i}", **{k: v for k, v in T.ROLES["detective" if i else "deputy"].items()})
        st = Kneel(m, (x, -1.35, 0), hd, lean=25)
        st.finish(density=0.0)
        objs = T._restyle(m, "detective" if i else "deputy"); T.ST["figs"].append(dict(m=m, st=st, objs=objs, name=m.name))
    T.spot("torch_a", (-0.4, -1.9, 1.3), (0.0, -0.6, 0.5), 900, (1.0, 0.92, 0.8), 30)
    T.spot("box_key", (0.8, -2.4, 2.4), (0.2, -0.6, 0.4), 2500, (1.0, 0.88, 0.7), 50, 0.6)
    T.area("box_fill", (-1.5, -3.0, 1.6), (0.2, -0.6, 0.4), 1.5, 300, (0.9, 0.92, 1.0))
    T.look((0.2, -1, 0.6), 5, fill=0.5, moon=0.4)
    return dict(cams=[((1.3, -2.2, 1.35), (0.2, -0.7, 0.45), 30)])


def P1_34():
    shd()
    T.spot("torch_a", (0.2, -2.3, 1.2), (0.9, -0.9, 0.4), 2500, (1.0, 0.92, 0.8), 40)
    T.area("tag_fill", (1.9, -2.0, 0.9), (1.22, -0.92, 0.38), 0.6, 120, (0.9, 0.92, 1.0))
    T.look((0, -0.8, 0.5), 3, fill=0.5, moon=0.4)
    return dict(cams=[((1.75, -1.75, 0.8), (1.0, -0.85, 0.4), 40, 3.5)])


# ============================================================================ funerals
def fun():
    return open_set("FUN", SS.build_FUN)


def P1_35():
    fun(); T.look((-4, 1, 1), 8, fill=0.3, moon=0.2)
    return dict(cams=[((-4.8, -3.0, 2.3), (-4.8, 3.4, 0.6), 32)])


def P1_36():
    fun()
    T.person("official", None, -90, name="director", seated=dict(seat=T.seat_at(11.0, 1.75)))
    T.person("civil", None, 90, name="rel1", seated=dict(seat=T.seat_at(10.4, -0.42)))
    T.look((11, 0.6, 0.9), 5, fill=0.3, moon=0.25)
    return dict(cams=[((8.7, -2.3, 1.6), (11.0, 0.7, 0.85), 28)])


def P1_37():
    fun(); T.look((11.15, 0.45, 0.8), 2, fill=0.6, moon=0.5)
    T.spot("form_key", (11.6, 0.9, 1.6), (11.15, 0.45, 0.77), 300, (1.0, 0.82, 0.6), 30, 0.6)
    return dict(cams=[((10.75, 0.0, 0.95), (11.2, 0.48, 0.77), 45, 2.0)], luma=(12, 20))


def P1_38():
    tsp(); T.look((4.3, 2.3, 4), 14, **DUSK)
    return dict(cams=[((-1.0, -9.0, 1.0), (4.3, 2.3, 7.0), 28), ((0.5, -3.5, 7.5), (4.3, 2.3, 9.6), 55, 4.0)])


def P1_39():
    shd(); T.look((0, 0, 0.5), 6, fill=0.5, moon=0.4)
    T.spot("row_key", (0.5, -1.5, 2.6), (0.0, 0.3, 0.2), 900, (1.0, 0.85, 0.65), 60, 0.6)
    return dict(cams=[((0.0, -4.0, 1.4), (0.0, 0.6, 0.3), 24), ((-2.6, -0.9, 0.45), (1.5, 0.3, 0.3), 40, 2.4)])


# ============================================================================ emergency + morgue
def gov():
    return open_set("GOV", SS.build_GOV)


def P1_40():
    gov()
    walker("official", (-0.8, -0.4), 70, 0.35, name="gov")
    T.look((0, 1, 1), 7, fill=0.3, moon=0.3)
    return dict(cams=[((-2.2, -2.8, 1.5), (0.0, 1.6, 1.2), 26)])


def P1_41():
    gov()
    T.person("official", None, -90, name="gov", seated=dict(seat=T.seat_at(0.0, 2.6), feet_fwd=0.36),
             act=lambda st: (st.hand("L", (0.22, 1.78, 0.81), elbow=(0.8, 0.2, -0.6)), st.hand("R", (-0.22, 1.8, 0.8), elbow=(0.8, 0.2, -0.6))))
    T.look((0, 2, 1), 5, fill=0.3, moon=0.3)
    return dict(cams=[((-1.8, 0.4, 1.35), (0.0, 1.9, 0.95), 30)])


def mrg():
    return open_set("MRG", SS.build_MRG)


def P1_42():
    mrg()
    for i, (x, y, hd) in enumerate(((4.0, -6.0, 120), (2.2, -7.5, 60), (-3.5, -6.8, 80))):
        stander("tech", (x, y), hd, name=f"t{i}")
    T.look((0, 0, 1), 16, fill=0.6, moon=0.5)
    return dict(cams=[((-14, -18, 9), (0, 2, 0.5), 30)])


def P1_43():
    mrg()
    gz = 0.0
    tr = TS.gurney((5.0, -9.0, 0), 90, name="carry")
    for i, (y, hd) in enumerate(((-10.15, 90), (-7.85, 90))):
        stander("tech", (5.0, y + (-0.25 if i == 0 else 0.25)), hd, name=f"c{i}",
                act=lambda st, y=y: (st.hand("L", (4.73, y, 0.86), elbow=(0.7, 0.2, -0.8)), st.hand("R", (5.27, y, 0.86), elbow=(0.7, 0.2, -0.8))))
    T.look((5, -9, 1), 7, fill=0.5, moon=0.4)
    return dict(cams=[((8.2, -12.6, 1.5), (5.0, -8.8, 0.9), 30)])


def P1_44():
    mrg(); T.look((0, 0, 0), 30, fill=0.8)
    stander("tech", (-2.9, -6.0), 60, name="t_edge")
    return dict(cams=[((10, -30, 26), (0, 3, 0), 30), ((-1.6, -9.4, 1.5), (-4.2, -4.6, 1.6), 32)])


def P1_45():
    tsp()
    for o in list(bpy.data.objects):
        if o.instance_type == 'COLLECTION' and (o.location.length > 26):
            bpy.data.objects.remove(o)
    SS.exp_restyle()
    hot = T.mat("exp_hot", T.YEL, 0.4, emit=T.YEL, estr=1.0)
    line_m = T.mat("grid_line", (0.85, 0.88, 0.92), 0.4, emit=(0.85, 0.88, 0.92), estr=0.6)
    for i in range(-4, 5):
        T.box("gx", (i * 6, 0, 0.62), (0.05, 48, 0.01), line_m); T.box("gy", (0, i * 6, 0.62), (48, 0.05, 0.01), line_m)
    done = [(i, j) for j in range(1, 4) for i in range(-4, 4)][:13]
    for (i, j) in done:
        T.box(f"sq{i}{j}", (i * 6 + 3, j * 6 + 3, 0.6), (5.7, 5.7, 0.01), hot)
    T.area("exp_key", (-10, -20, 40), (0, 0, 0), 20, 30000, (0.9, 0.95, 1.0))
    return dict(cams=[((0, -4, 60), (0, 4, 0), 30)], clip=False)


def P1_46():
    mrg(); T.look((0, 3, 1), 8, fill=1.0, moon=0.8)
    for i in range(5):
        T.area(f"tent_panel{i}", (-2.2, -1.2 + i * 2.4, 2.6), (-2.2, -1.2 + i * 2.4, 0.8), 1.2, 120, (1.0, 0.88, 0.7))
    return dict(cams=[((-2.2, -3.4, 1.2), (-2.2, 4.0, 0.8), 30)], luma=(12, 20))


def P1_47():
    mrg(); T.look((0, 3, 1), 14, fill=1.2, moon=0.9)
    T.area("rows_top", (0, 4, 9), (0, 4, 0), 8, 2500, (1.0, 0.88, 0.7))
    for o in list(bpy.data.objects):        # crane up high: open the roof so we see the rows
        if o.name.startswith("tentA_roof"):
            bpy.data.objects.remove(o)
    return dict(cams=[((0.5, -3.5, 14.0), (0.0, 4.0, 0.0), 26)])
