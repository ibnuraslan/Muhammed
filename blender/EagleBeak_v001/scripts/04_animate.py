"""Animate C21: eagle, beak states, bullet + shards, fish, towel, printer, camera (baked, level horizon, focus empty).
blender -b scene.blend --python 04_animate.py -- out.blend"""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eagle_pose as EP
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
D = bpy.data.objects
rig = D["Eagle"]
FZ = 1.0; TZ = FZ + 0.88
def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
def link(o, c):
    for uc in list(o.users_collection): uc.objects.unlink(o)
    col(c).objects.link(o); return o

# beat frames (2.4 wps blocking; replaced by VO anchors later)
B = dict(B1=1, B2=244, B3=594, B4=819, B5=1044, B6=1269, B7=1518, B8=1843, B9=2118, END=2400)

def key_loc_rot(o, f, loc=None, rot=None, interp=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
def key_vis(o, f, visible):
    o.hide_render = not visible; o.hide_viewport = not visible
    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
def const_interp(o):
    ad = o.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def _fcurves(act):
    if hasattr(act, "fcurves") and len(act.fcurves): return list(act.fcurves)
    out = []
    for l in getattr(act, "layers", []):
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
def R(*d): return Euler([math.radians(x) for x in d], 'XYZ')

# ------------------------------------------------------------------ rock top height (raycast)
rock = D["Rock"]
def rock_z(x, y):
    dg = bpy.context.evaluated_depsgraph_get()
    ok, loc, *_ = sc.ray_cast(dg, Vector((x, y, 5)), Vector((0, 0, -1)))
    return loc.z if ok else 1.0
for o in sc.objects:
    if o.name.startswith(("Water", "Bank", "Cliff")): o.hide_viewport = False
ZT = rock_z(0, 0)
print("ROCK_TOP", ZT)

# ------------------------------------------------------------------ eagle poses over time
def pose(name, f, extra=None):
    EP.apply(rig, name, f, extra)
EP.POSES.update({
    "flap_up":   {"upperwing.L": (0, -18, 0), "forewing.L": (0, -6, 0), "handwing.L": (0, 8, 0), "tail": (-4, 0, 0)},
    "flap_down": {"upperwing.L": (0, 22, 0), "forewing.L": (0, 6, 0), "handwing.L": (0, -6, 0), "tail": (4, 0, 0)},
    "flinch":    {"upperwing.L": (0, -10, 0), "neck": (-10, 0, 0), "head": (-18, 0, -16), "tail": (-10, 0, 0)},
    "dive":      {"upperwing.L": (0, -12, 25), "forewing.L": (0, 0, -25), "handwing.L": (0, 0, 20), "neck": (10, 0, 0), "head": (-12, 0, 0),
                  "thigh.L": (40, 0, 0)},
    "flare":     {"root": (-55, 0, 0), "upperwing.L": (-30, -40, -10), "forewing.L": (0, 0, 0), "handwing.L": (0, -10, 0),
                  "neck": (35, 0, 0), "head": (20, 0, 0), "thigh.L": (95, 0, 0), "foot.L": (-40, 0, 0), "tail": (35, 0, 0)},
    "perch_look": {"root": (-55, 0, 0), "neck": (30, 0, 0), "head": (28, 0, 0),
                  "upperwing.L": (0, -35, 80), "forewing.L": (0, 0, -150), "handwing.L": (0, 10, 160), "shoulder.L": (0, -10, 10),
                  "thigh.L": (75, 0, 0), "foot.L": (-30, 0, 0), "tail": (40, 0, 0), "tail2": (5, 0, 0)},
    "perch_dip":  {"root": (-35, 0, 0), "neck": (45, 0, 0), "head": (35, 0, 0),
                  "upperwing.L": (0, -35, 80), "forewing.L": (0, 0, -150), "handwing.L": (0, 10, 160), "shoulder.L": (0, -10, 10),
                  "thigh.L": (60, 0, 0), "foot.L": (-25, 0, 0), "tail": (25, 0, 0)},
    "table":      {"neck": (-12, 0, 0), "head": (8, 0, 0),
                  "upperwing.L": (0, -20, 80), "forewing.L": (0, 0, -150), "handwing.L": (0, 10, 160), "shoulder.L": (0, -5, 10),
                  "thigh.L": (20, 0, 0), "tail": (4, 0, 0)},
    "mantle":     {"root": (-50, 0, 0), "neck": (28, 0, 0), "head": (22, 0, 0),
                  "upperwing.L": (-15, -25, -5), "forewing.L": (0, 0, 8), "handwing.L": (0, 0, -5),
                  "thigh.L": (75, 0, 0), "foot.L": (-30, 0, 0), "tail": (40, 0, 0)},
})
def jaw(f, deg):
    rig.pose.bones["jaw"].rotation_mode = 'QUATERNION'
    EP.rot(rig, "jaw", (deg, 0, 0), f)

# --- B1: slow-motion glide, impact at F_HIT, flinch, ramp up, bank and dive
F_HIT = 70
YAW = 90   # heading +X
P0 = Vector((-3.2, -0.6, 7.0))
def at(f, v, rot=(0, 0, YAW)):
    key_loc_rot(rig, f, v, R(*rot))
at(1, P0); at(150, P0 + Vector((0.9, 0, 0.05)))
at(190, P0 + Vector((1.8, 0.05, -0.4)), (-8, -18, YAW))
at(244, Vector((-1.35, -0.1, ZT + 1.1)), (-25, -10, YAW))
for f, pn in ((1, "flap_down"), (60, "flap_up"), (F_HIT, "flap_up"), (F_HIT + 18, "flinch"), (140, "flap_down"), (165, "flap_up"),
              (185, "dive"), (225, "dive")):
    pose(pn, f)
jaw(1, 0); jaw(F_HIT + 4, 10); jaw(F_HIT + 30, 2)
# --- B2: flare + land on the rock facing +X, then two failed bites
LAND = 292
def land_pos(pname):
    """rig location so the feet touch the rock top at (0,0) for pose pname at yaw 90"""
    sc.frame_set(1); EP.apply(rig, pname); rig.location = (0, 0, 0); rig.rotation_euler = R(0, 0, YAW)
    bpy.context.view_layer.update()
    feet = [rig.matrix_world @ rig.pose.bones["foot." + s].tail for s in "LR"]
    fx = sum((p for p in feet), Vector()) / 2
    return Vector((-fx.x, -fx.y, ZT + 0.01 - min(p.z for p in feet)))
PL = land_pos("perch_look"); PF = land_pos("flare"); PD = land_pos("perch_dip"); PM = land_pos("mantle")
# re-key everything that land_pos disturbed (it set rest-frame values without keys; keys win at evaluation)
at(270, PF + Vector((-0.25, 0, 0.18)), (0, 0, YAW))
pose("flare", 262); pose("flare", LAND - 4)
at(LAND, PF, (0, 0, YAW)); at(LAND + 14, PL, (0, 0, YAW))
pose("perch_look", LAND + 22)
# bite 1
for f, pn, loc in ((330, "perch_look", PL), (352, "perch_dip", PD), (372, "perch_dip", PD), (392, "perch_look", PL), (410, "perch_look", PL),
                   (440, "perch_dip", PD), (458, "perch_dip", PD), (478, "perch_look", PL), (500, "perch_look", PL),
                   (520, "perch_look", PL), (594, "perch_look", PL)):
    pose(pn, f); at(f, loc, (0, 0, YAW))
jaw(340, 0); jaw(350, 22); jaw(360, 4); jaw(392, 6); jaw(398, 18); jaw(412, 0)
jaw(432, 0); jaw(446, 22); jaw(458, 4); jaw(478, 6); jaw(486, 20); jaw(500, 0)
# frustrated head shake 525-560 (yaw on the head) + look at the camera
for f, z in ((522, 0), (530, 22), (538, -22), (546, 18), (554, -12), (562, 0)):
    pose("perch_look", f, {"head": (28, 0, z)})
pose("perch_look", 594, {"head": (20, 0, -12)})
# --- B3..B8: on the exam table (teleport while the camera flies to the window), lying in the towel, head toward -X
F_TP = 655
TBL = Vector((0.22, 7.18, TZ + 0.012 + 0.062))
key_loc_rot(rig, F_TP - 1, PL, R(0, 0, YAW)); key_loc_rot(rig, F_TP, TBL, R(0, 0, -90))
pose("perch_look", F_TP - 1, {"head": (20, 0, -12)}); pose("table", F_TP)
# breathing / small head moves on the table; head steadies for the work
for f, hd in ((700, (8, 0, 4)), (760, (6, 0, -3)), (819, (8, 0, 0)), (900, (8, 0, 2)), (1000, (6, 0, -6)), (1100, (8, 0, 4)),
              (1269, (8, 0, 0)), (1400, (8, 0, 0)), (1518, (8, 0, 0)), (1700, (8, 0, 0)), (1843, (6, 0, 8))):
    pose("table", f, {"head": hd}); key_loc_rot(rig, f, TBL, R(0, 0, -90))
# B8: stand up on the table, rouse, spread wings, fly out of the window
ST = TBL.copy();
def table_stand_pos():
    sc.frame_set(1); EP.apply(rig, "perch_look"); rig.location = (0, 0, 0); rig.rotation_euler = R(0, 0, -90); bpy.context.view_layer.update()
    feet = [rig.matrix_world @ rig.pose.bones["foot." + s].tail for s in "LR"]
    return Vector((0.12, 7.18, TZ + 0.012 + 0.01 - min(p.z for p in feet)))
PST = table_stand_pos()
key_loc_rot(rig, 1880, TBL, R(0, 0, -90)); pose("table", 1880)
key_loc_rot(rig, 1910, PST, R(0, 0, -90)); pose("perch_look", 1910)
key_loc_rot(rig, 1940, PST, R(0, 0, -90)); pose("perch_look", 1925, {"head": (28, 0, 18)}); pose("perch_look", 1945, {"head": (24, 0, -10)})
# turn toward the window (-Y) and launch
key_loc_rot(rig, 1965, PST, R(0, 0, 0)); pose("mantle", 1972)
key_loc_rot(rig, 1990, PST + Vector((0, -0.25, 0.25)), R(-30, 0, 0)); pose("flap_down", 1990)
key_loc_rot(rig, 2010, Vector((0.0, 5.9, 2.55)), R(-8, 0, 0)); pose("flap_up", 2004)
key_loc_rot(rig, 2030, Vector((0.0, 4.2, 2.6)), R(-4, 0, 0)); pose("flap_down", 2018); pose("flap_up", 2032)
key_loc_rot(rig, 2070, Vector((-0.6, 1.6, 2.2)), R(-10, 12, -50)); pose("flap_down", 2046); pose("flap_up", 2060)
# B9: land on the rock facing +X (the same rock and fish), take the fish, mantle with wings spread to the camera
key_loc_rot(rig, 2100, PF + Vector((-0.4, 0.2, 0.3)), R(0, 0, YAW)); pose("flare", 2092)
key_loc_rot(rig, 2118, PF, R(0, 0, YAW)); pose("flare", 2116)
key_loc_rot(rig, 2132, PL, R(0, 0, YAW)); pose("perch_look", 2138)
for f, pn, loc in ((2160, "perch_dip", PD), (2178, "perch_dip", PD), (2200, "perch_look", PL), (2240, "perch_look", PL)):
    pose(pn, f); key_loc_rot(rig, f, loc, R(0, 0, YAW))
jaw(2150, 0); jaw(2160, 22); jaw(2176, 5); jaw(2400, 5)
# turn slightly to the camera and spread the wings (mantle) 2260-2300, breathe to the end
key_loc_rot(rig, 2262, PL, R(0, 0, YAW)); key_loc_rot(rig, 2300, PM, R(0, 0, YAW + 38))
pose("perch_look", 2262, {"head": (20, 0, -20)}); pose("mantle", 2298, {"head": (20, 0, -25)})
pose("mantle", 2350, {"head": (22, 0, -30), "upperwing.L": (-18, -28, -5)}); pose("mantle", 2400, {"head": (20, 0, -25)})
key_loc_rot(rig, 2400, PM + Vector((0, 0, 0.01)), R(0, 0, YAW + 44))

# ------------------------------------------------------------------ beak states (one instance visible at a time)
intact, stump, tip = D["Beak_intact"], D["Beak_stump"], D["Beak_tip"]
key_vis(intact, 1, True); key_vis(intact, F_HIT, False)
key_vis(stump, 1, False); key_vis(stump, F_HIT, True)
key_vis(tip, 1, False)

# shards from the tip mesh: split it with 3 random planes into pieces
def shatter(src, n_planes=3, seed=5):
    rng = np.random.default_rng(seed); pieces = [src.data.copy()]
    for k in range(n_planes):
        no = Vector(rng.normal(size=3)).normalized(); co = Vector(np.mean([v.co[:] for v in src.data.vertices], 0)) + Vector(rng.normal(size=3)) * 0.004
        new = []
        for me in pieces:
            for keep in (True, False):
                bm = bmesh.new(); bm.from_mesh(me)
                r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_inner=keep, clear_outer=not keep)
                edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
                bmesh.ops.holes_fill(bm, edges=edges, sides=0)
                if len(bm.verts) > 8:
                    m2 = bpy.data.meshes.new("shard"); bm.to_mesh(m2); new.append(m2)
                bm.free()
        pieces = new
    return pieces
shards = []
for i, me in enumerate(shatter(tip)):
    c = Vector(np.mean([v.co[:] for v in me.vertices], 0)); me.transform(Matrix.Translation(-c))
    o = bpy.data.objects.new(f"Shard_{i}", me); link(o, "FX"); o.data.materials.append(tip.data.materials[0])
    o["c"] = list(c); shards.append(o)
print("SHARDS", len(shards))
sc.frame_set(F_HIT); bpy.context.view_layer.update()
HM = rig.matrix_world @ rig.pose.bones["head"].matrix   # head bone world matrix at impact
HB_rest = rig.data.bones["head"].matrix_local
# tip mesh is in rig-rest space; world = rig.matrix_world @ (pose head) @ rest_inv @ v
TIPM = rig.matrix_world @ rig.pose.bones["head"].matrix @ HB_rest.inverted()
rng = np.random.default_rng(11)
bullet_dir = Vector((-0.6, 1, 0)).normalized()
for o in shards:
    c0 = TIPM @ Vector(o["c"])
    v = (Vector(rng.normal(size=3)) * 0.5 + bullet_dir * 1.0 + Vector((0.4, 0, 0.3))).normalized() * float(rng.uniform(0.0035, 0.007))  # m / frame (slow-mo)
    w = Vector(rng.normal(size=3)) * 0.05
    rot0 = TIPM.to_euler()
    key_vis(o, 1, False); key_vis(o, F_HIT, True)
    for f in range(F_HIT, 191, 6):
        t = f - F_HIT
        speed = 1.0 if f < 150 else 1.0 + (f - 150) * 0.15   # ramp back to real time
        p = c0 + v * t * (1 + max(0, f - 150) * 0.12) + Vector((0, 0, -0.00002 * t * t))
        # the shards travel in the world while the eagle moves on: keep them in world space
        o.location = p; o.keyframe_insert("location", frame=f)
        o.rotation_euler = Euler((rot0.x + w.x * t, rot0.y + w.y * t, rot0.z + w.z * t)); o.keyframe_insert("rotation_euler", frame=f)
    key_vis(o, 192, False)

# feathers knocked loose
fm = bpy.data.materials.new("Down_feather"); fm.use_nodes = True; fp = fm.node_tree.nodes["Principled BSDF"]
fp.inputs["Base Color"].default_value = (0.92, 0.92, 0.9, 1); fp.inputs["Roughness"].default_value = 0.6; fp.inputs["Sheen Weight"].default_value = 0.8
fp.inputs["Subsurface Weight"].default_value = 0.3; fp.inputs["Subsurface Radius"].default_value = (0.01, 0.01, 0.01)
for i in range(5):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.name = f"Feather_{i}"
    o.scale = (0.012, 0.035, 1); bpy.ops.object.transform_apply(scale=True)
    sd = o.modifiers.new("Sub", 'SUBSURF'); sd.levels = 2; sd.render_levels = 2
    bd = o.modifiers.new("Bend", 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'; bd.angle = math.radians(40); bd.deform_axis = 'X'
    o.data.materials.append(fm); link(o, "FX")
    c0 = TIPM @ Vector((0, -0.38, 0.13)) + Vector(rng.normal(size=3)) * 0.01
    v = (Vector(rng.normal(size=3)) * 0.5 + Vector((0.3, -0.6, 0.4))).normalized() * 0.003
    key_vis(o, 1, False); key_vis(o, F_HIT + 2, True)
    for f in range(F_HIT + 2, 200, 8):
        t = f - F_HIT
        o.location = c0 + v * t + Vector((math.sin(t * 0.08 + i) * 0.02, 0, -0.00001 * t * t)); o.keyframe_insert("location", frame=f)
        o.rotation_euler = (t * 0.03 + i, math.sin(t * 0.05) * 0.8, t * 0.02); o.keyframe_insert("rotation_euler", frame=f)
    key_vis(o, 200, False)

# bullet: copper jacket + brass base, slow-motion pass across the beak tip at F_HIT, travelling -Y
bm = bmesh.new()
prof = [(0, 0.0), (0.0042, 0.0), (0.0045, 0.004), (0.0045, 0.016), (0.0040, 0.022), (0.0028, 0.027), (0.0012, 0.030), (0.0, 0.0305)]
verts_r = []
for k in range(32):
    a_ = 2 * math.pi * k / 32
    verts_r.append([bm.verts.new((r_ * math.cos(a_), r_ * math.sin(a_), z_)) for r_, z_ in prof])
for k in range(32):
    A, Bv = verts_r[k], verts_r[(k + 1) % 32]
    for j in range(len(prof) - 1): bm.faces.new((A[j], Bv[j], Bv[j + 1], A[j + 1]))
bme = bpy.data.meshes.new("Bullet"); bm.to_mesh(bme); bm.free()
bul = bpy.data.objects.new("Bullet", bme); link(bul, "FX")
for p in bme.polygons: p.use_smooth = True
mcop = bpy.data.materials.new("Copper"); mcop.use_nodes = True; pc = mcop.node_tree.nodes["Principled BSDF"]
pc.inputs["Base Color"].default_value = (0.95, 0.45, 0.25, 1); pc.inputs["Metallic"].default_value = 1; pc.inputs["Roughness"].default_value = 0.18
bme.materials.append(mcop)
bul.scale = (1.5, 1.5, 1.5)   # read better at macro
tipW = TIPM @ Vector(np.mean([v.co[:] for v in tip.data.vertices], 0))
bul.rotation_euler = bullet_dir.to_track_quat('Z', 'Y').to_euler()
speed = 0.0022
for f in (1, F_HIT, 150):
    bul.location = tipW + Vector((0, 1, 0)) * speed * (F_HIT - f) * -1 * -1 + Vector((0, speed * (F_HIT - f), 0)) * 0
    bul.location = tipW - bullet_dir * speed * (F_HIT - f); bul.keyframe_insert("location", frame=f)
for fc in _fcurves(bul.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
key_vis(bul, 1, True); key_vis(bul, 150, False)
# heat shimmer ring behind the bullet (thin emissive torus)
bpy.ops.mesh.primitive_torus_add(major_radius=0.007, minor_radius=0.0006, location=(0, 0, 0)); ring = bpy.context.object; ring.name = "Shock_ring"
mr = bpy.data.materials.new("Shock"); mr.use_nodes = True; nr = mr.node_tree; nr.nodes.remove(nr.nodes["Principled BSDF"])
gl = nr.nodes.new("ShaderNodeBsdfGlass"); gl.inputs["IOR"].default_value = 1.08; gl.inputs["Roughness"].default_value = 0.05
nr.links.new(gl.outputs[0], nr.nodes["Material Output"].inputs[0]); ring.data.materials.append(mr)
ring.parent = bul; ring.location = (0, 0, -0.006); link(ring, "FX"); ring.hide_render = True; ring.hide_viewport = True

# ------------------------------------------------------------------ fish (trout): on the rock in front of the eagle; held / slips in B2; held in B9
if "Fish" not in D:
    before = set(D.keys())
    bpy.ops.import_scene.gltf(filepath="/tmp/claude-0/s/802993721882/scratchpad/glb/trout_a.glb" if not os.environ.get("FISH_GLB") else os.environ["FISH_GLB"])
    new = [D[n] for n in set(D.keys()) - before]
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    f_ = bpy.context.object; f_.name = "Fish"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    co = np.array([v.co[:] for v in f_.data.vertices]); c = (co.min(0) + co.max(0)) / 2; L = (co.max(0) - co.min(0))
    ax = int(np.argmax(L)); sc_ = 0.34 / L[ax]
    for v in f_.data.vertices: v.co = (Vector(v.co) - Vector(c)) * sc_
    if ax != 0:   # long axis -> X
        f_.data.transform(Euler((0, 0, math.radians(90))).to_matrix().to_4x4() if ax == 1 else Euler((0, math.radians(90), 0)).to_matrix().to_4x4())
    co = np.array([v.co[:] for v in f_.data.vertices]); print("FISH_DIMS", co.max(0) - co.min(0))
    link(f_, "River"); f_.location = (0, 0, 0)
    for p_ in f_.data.polygons: p_.use_smooth = True
fish = D.get("Fish")
if fish:
    def head_world(f):
        sc.frame_set(f); return rig.matrix_world @ rig.pose.bones["head"].matrix
    FISH_REST = Vector((0.55, -0.05, 0))
    fz = max(rock_z(FISH_REST.x + dx, FISH_REST.y + dy) for dx in (-0.15, 0, 0.15) for dy in (-0.02, 0.02)) + 0.022
    rest_m = Matrix.Translation(Vector((FISH_REST.x, FISH_REST.y, fz))) @ Euler((math.radians(90), 0, math.radians(75))).to_matrix().to_4x4()
    sc.frame_set(360); off = None
    def held(f0, f1, slip_f=None):
        H0 = head_world(f0)
        tipw = rig.matrix_world @ rig.pose.bones["head"].matrix @ HB_rest.inverted() @ Vector((0, -0.49, 0.06))
        # grip point: the fish's mid-section sits across the beak
        M_fish0 = rest_m.copy(); M_fish0.translation = tipw + Vector((0, 0, -0.02))
        offm = H0.inverted() @ M_fish0
        for f in range(f0, f1 + 1, 2):
            fish.matrix_world = head_world(f) @ offm
            fish.keyframe_insert("location", frame=f); fish.keyframe_insert("rotation_euler", frame=f)
        return head_world(f1) @ offm
    def on_rock(f, jitter=0.0):
        m = rest_m.copy(); m.translation += Vector((jitter, 0, 0)); fish.matrix_world = m
        fish.keyframe_insert("location", frame=f); fish.keyframe_insert("rotation_euler", frame=f)
    on_rock(1); on_rock(358)
    last = held(360, 392)
    # slip: falls out of the beak, flips and slaps onto the rock
    fish.matrix_world = last; fish.keyframe_insert("location", frame=394); fish.keyframe_insert("rotation_euler", frame=394)
    on_rock(404, 0.04); m = rest_m.copy(); m.translation += Vector((0.05, 0, 0.03)); fish.matrix_world = m
    fish.keyframe_insert("location", frame=408); fish.keyframe_insert("rotation_euler", frame=408); on_rock(412, 0.06)
    on_rock(456, 0.06)
    last = held(458, 482)
    fish.matrix_world = last; fish.keyframe_insert("location", frame=484); fish.keyframe_insert("rotation_euler", frame=484)
    on_rock(494, 0.02); on_rock(2174, 0.02)
    held(2176, 2400)
    # water drops at the slaps
    wd = bpy.data.materials.new("Drops"); wd.use_nodes = True; wdp = wd.node_tree.nodes["Principled BSDF"]
    wdp.inputs["Transmission Weight"].default_value = 1; wdp.inputs["Roughness"].default_value = 0.02; wdp.inputs["IOR"].default_value = 1.33
    for i in range(10):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004 + 0.003 * (i % 3), segments=12, ring_count=8); dr = bpy.context.object; dr.name = f"Drop_{i}"
        dr.data.materials.append(wd); link(dr, "FX"); bpy.ops.object.shade_smooth()
        f0 = 404 if i < 5 else 494
        p0 = rest_m.translation + Vector((0.06, 0, 0.02))
        v = Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0.6, 1.2))) * 0.012
        key_vis(dr, 1, False); key_vis(dr, f0, True)
        for k in range(0, 26, 2):
            dr.location = p0 + v * k + Vector((0, 0, -0.0009 * k * k)); dr.keyframe_insert("location", frame=f0 + k)
        key_vis(dr, f0 + 26, False)

# ------------------------------------------------------------------ towel over the eagle on the table (B3-B8)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); tw = bpy.context.object; tw.name = "Towel"
for v in tw.data.vertices:
    if v.co.z < 0: v.co.z = 0.0
tw.scale = (0.42, 0.21, 0.16); bpy.ops.object.transform_apply(scale=True)
sol = tw.modifiers.new("Solid", 'SOLIDIFY'); sol.thickness = 0.012
txw = bpy.data.textures.new("towelfold", 'CLOUDS'); txw.noise_scale = 0.05
dsp = tw.modifiers.new("Folds", 'DISPLACE'); dsp.texture = txw; dsp.strength = 0.015
bpy.ops.object.shade_smooth(); tw.data.materials.append(bpy.data.materials["PH_terry_cloth"]); link(tw, "Clinic")
import bpy as _b
_b.context.view_layer.objects.active = tw
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.sphere_project(); bpy.ops.object.mode_set(mode='OBJECT')
TW0 = Vector((0.38, 7.18, TZ + 0.012))
key_vis(tw, 1, False); key_vis(tw, F_TP, True)
key_loc_rot(tw, F_TP, TW0, R(0, 0, 0)); key_loc_rot(tw, 1880, TW0, R(0, 0, 0))
key_loc_rot(tw, 1912, TW0 + Vector((0.22, 0.12, -0.07)), R(0, 18, 25)); key_loc_rot(tw, 2400, TW0 + Vector((0.22, 0.12, -0.07)), R(0, 18, 25))

# ------------------------------------------------------------------ printer: nozzle traverses, beak grows layer by layer (B5)
pr = D.get("Printing_beak")
if pr:
    pr.data = tip.data.copy(); pr.data.name = "Print_tip_mesh"
    pla = bpy.data.materials.new("PLA_ivory"); pla.use_nodes = True; pp = pla.node_tree.nodes["Principled BSDF"]
    pp.inputs["Base Color"].default_value = (0.96, 0.96, 0.93, 1); pp.inputs["Roughness"].default_value = 0.35
    pp.inputs["Subsurface Weight"].default_value = 0.25; pp.inputs["Subsurface Radius"].default_value = (0.004, 0.004, 0.003)
    wv = pla.node_tree.nodes.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs["Scale"].default_value = 900
    bpn = pla.node_tree.nodes.new("ShaderNodeBump"); bpn.inputs["Strength"].default_value = 0.2; bpn.inputs["Distance"].default_value = 0.0003
    pla.node_tree.links.new(wv.outputs["Fac"], bpn.inputs["Height"]); pla.node_tree.links.new(bpn.outputs["Normal"], pp.inputs["Normal"])
    pr.data.materials.clear(); pr.data.materials.append(pla)
    tip.data.materials.clear(); tip.data.materials.append(pla)   # the prosthetic is the printed part
print("ANIM_A_DONE")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
