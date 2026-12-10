"""CarWontStop v001 stage A: the freeway at night, the hero sedan (interior, pedals, gauge), traffic, the intersection,
the four passengers (one MPFB model each, real MakeHuman garments).
blender -b --factory-startup --python 01_build.py -- <glb_dir> <out.blend>

Frame of reference: the hero car stays at the world origin facing +Y (driver on the left, x<0); the world (road, lamps,
signs, traffic, the intersection) lives under the empty SCROLL, which is keyed to y = -S(f) in stage B (timing.py)."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
exec(open(os.path.join(HERE, "timing.py")).read())
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
AS = os.path.join(PKG, "assets")
random.seed(1)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.render.fps_base = 1.0
sc.frame_start, sc.frame_end = 1, FRAME_END
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples = 16; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 4
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.cycles.texture_limit_render = '2048'

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CAR, C_WORLD, C_CHAR, C_TRAF = col("CAR"), col("WORLD"), col("CHAR"), col("TRAFFIC")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o); return o
def empty(name, loc=(0, 0, 0), parent=None, c=None):
    o = bpy.data.objects.new(name, None); (c or sc.collection).objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

# ================================================================== look: night sky (deep navy -> violet horizon glow)
w = bpy.data.worlds.new("NightSky"); sc.world = w; w.use_nodes = True; nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
cr.elements[0].position = 0.0; cr.elements[0].color = (0.16, 0.07, 0.20, 1)      # violet glow at the horizon
cr.elements[1].position = 0.35; cr.elements[1].color = (0.010, 0.016, 0.075, 1)    # deep navy above
e = cr.elements.new(0.08); e.color = (0.07, 0.04, 0.16, 1)
lp = nt.nodes.new("ShaderNodeLightPath"); mixs = nt.nodes.new("ShaderNodeMixShader"); bg2 = nt.nodes.new("ShaderNodeBackground")
bg2.inputs["Color"].default_value = (0.03, 0.045, 0.10, 1); bg2.inputs["Strength"].default_value = 1.0   # dim blue fill for lighting
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
# stars: a sparse voronoi on the view direction, only above the horizon
vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = 'F1'; vor.inputs["Scale"].default_value = 180
mth = nt.nodes.new("ShaderNodeMath"); mth.operation = 'LESS_THAN'; mth.inputs[1].default_value = 0.035
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.08
addc = nt.nodes.new("ShaderNodeMix"); addc.data_type = 'RGBA'; addc.blend_type = 'ADD'
nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"]); nt.links.new(vor.outputs["Distance"], mth.inputs[0])
nt.links.new(sep.outputs["Z"], gt.inputs[0]); nt.links.new(mth.outputs[0], mul.inputs[0]); nt.links.new(gt.outputs[0], mul.inputs[1])
nt.links.new(mul.outputs[0], addc.inputs["Factor"]); nt.links.new(ramp.outputs["Color"], addc.inputs["A"]); addc.inputs["B"].default_value = (0.8, 0.85, 1.0, 1)
nt.links.new(addc.outputs["Result"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0
nt.links.new(bg2.outputs[0], mixs.inputs[1]); nt.links.new(bg.outputs[0], mixs.inputs[2])
nt.links.new(lp.outputs["Is Camera Ray"], mixs.inputs["Fac"]); nt.links.new(mixs.outputs[0], out.inputs["Surface"])
sc.world.cycles_visibility.diffuse = True

def emis(name, colr, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    for n in list(t.nodes):
        if n.type != 'OUTPUT_MATERIAL': t.nodes.remove(n)
    e = t.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*colr, 1); e.inputs["Strength"].default_value = strength
    t.links.new(e.outputs[0], t.nodes["Material Output"].inputs["Surface"]); return m
def img(path):
    im = bpy.data.images.load(path, check_existing=True); return im
def tex_mat(name, path, rough=0.5, emit=0.0, alpha=False, emit_col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = t.nodes["Principled BSDF"]
    ti = t.nodes.new("ShaderNodeTexImage"); ti.image = img(path); ti.interpolation = 'Cubic'
    t.links.new(ti.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough
    if emit:
        t.links.new(ti.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    if alpha:
        t.links.new(ti.outputs["Alpha"], p.inputs["Alpha"])
    return m

# ================================================================== the hero car (Kiri '86, CC-BY): normalised to 4.85 m, front +Y
CAR_LEN = 4.85
def import_glb(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH':
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    keep = []
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
        else: keep.append(o)
    return keep

def normalise(objs, length, src_front_negx=True, extra=None):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    mn = Vector([min(q[i] for q in pts) for i in range(3)]); mx = Vector([max(q[i] for q in pts) for i in range(3)])
    s = length / (mx.x - mn.x)
    cx, cy_ = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    T = Matrix.Scale(s, 4) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Translation((-cx, -cy_, -mn.z))
    if extra is not None: T = extra @ T
    for o in objs:
        o.data.transform(T @ o.matrix_world); o.matrix_world = Matrix.Identity(4)
    return s

CAR = empty("HERO", c=C_CAR)
parts = import_glb(os.path.join(GLB, "kiri.glb"))
for o in list(parts):
    if any(k in o.name for k in ("badge", "Numberplate", "Engine")):        # no text, no badges
        parts.remove(o); bpy.data.objects.remove(o, do_unlink=True)
CS = normalise(parts, CAR_LEN)
print("CAR scale", CS)
M_PAINT = mat("M_CarPaint", (0.55, 0.012, 0.02), rough=0.22, metal=0.35, coat=1.0)
M_GLASS = bpy.data.materials.new("M_CarGlass"); M_GLASS.use_nodes = True
g_ = M_GLASS.node_tree; pg = g_.nodes["Principled BSDF"]
pg.inputs["Base Color"].default_value = (0.05, 0.07, 0.09, 1); pg.inputs["Roughness"].default_value = 0.04
pg.inputs["Alpha"].default_value = 0.10; pg.inputs["Specular IOR Level"].default_value = 0.35
M_HEAD = emis("M_Headlight", (1.0, 0.95, 0.85), 40.0)
M_BRAKE = emis("M_BrakeLight", (1.0, 0.02, 0.01), 35.0)
M_TURN = emis("M_TurnSig", (1.0, 0.35, 0.02), 1.5)
M_INT = mat("M_Interior", (0.06, 0.055, 0.06), rough=0.65)
M_SEAT = fabric("M_Seat", (0.10, 0.085, 0.08), scale=600)
M_DARK = mat("M_Underbody", (0.02, 0.02, 0.022), rough=0.6)
M_CHROME = mat("M_Chrome", (0.8, 0.8, 0.82), rough=0.15, metal=1.0)
M_TYRE = mat("M_Tyre", (0.025, 0.025, 0.028), rough=0.75)
wheels = {}
for o in parts:
    n = o.name; to_col(o, C_CAR); o.parent = CAR
    for p in o.data.polygons: p.use_smooth = True
    if n.startswith("Wheel_"):
        wheels[n[6:8]] = o; continue
    if "Bodycolor" in n:
        o.data.materials.clear(); o.data.materials.append(M_PAINT)
    elif "GLASS" in n:
        o.data.materials.clear(); o.data.materials.append(M_GLASS)
    elif "Headlights_glass" in n:
        o.data.materials.clear(); o.data.materials.append(M_HEAD)
    elif "Brakelights_glass" in n or "Stoplight" in n:
        o.data.materials.clear(); o.data.materials.append(M_BRAKE)
    elif "Turnsignals" in n:
        o.data.materials.clear(); o.data.materials.append(M_TURN)
    elif "Seats" in n:
        o.data.materials.clear(); o.data.materials.append(M_SEAT)
    elif "INTERIOR" in n:
        o.data.materials.clear(); o.data.materials.append(M_INT)
    elif "UCB_BOTTOM" in n and not any(k in n for k in ("Healights", "Taillights")):
        o.data.materials.clear(); o.data.materials.append(M_DARK)
# wheels: origin at the hub, spin about X in stage B; a glowing brake disc behind each rim
for k, o in wheels.items():
    vv = [o.matrix_world @ v.co for v in o.data.vertices]
    ctr = Vector([(min(q[i] for q in vv) + max(q[i] for q in vv)) / 2 for i in range(3)])
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    o.data.transform(Matrix.Translation(-ctr)); o.location = ctr; o.name = "Wheel_" + k
    for m_ in o.data.materials:
        if m_ and m_.use_nodes:
            for n_ in m_.node_tree.nodes:
                if n_.type == 'BSDF_PRINCIPLED': n_.inputs["Roughness"].default_value = max(0.3, n_.inputs["Roughness"].default_value)
    zs = [v.co.z for v in o.data.vertices]; r = (max(zs) - min(zs)) / 2
    o["radius"] = r; print("WHEEL", k, round(r, 3), tuple(round(x, 3) for x in ctr))
    side = -1 if k[1] == "L" else 1
    bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.52, depth=0.03, vertices=40, location=ctr + Vector((-side * 0.07, 0, 0)), rotation=(0, math.radians(90), 0))
    d_ = bpy.context.active_object; d_.name = "BrakeDisc_" + k; to_col(d_, C_CAR); d_.parent = CAR
    md = bpy.data.materials.get("M_BrakeGlow") or mat("M_BrakeGlow", (0.25, 0.05, 0.02), rough=0.4, metal=0.6, emit=((1.0, 0.28, 0.03), 0.0))
    d_.data.materials.append(md)
sc["WHEEL_R"] = wheels["FL"]["radius"]
# interior reference points (ray cast on the seats)
from mathutils.bvhtree import BVHTree
def bvh_of(objs):
    vs, fs_ = [], []
    for o in objs:
        me = o.data; base = len(vs); mw = o.matrix_world
        vs += [mw @ v.co for v in me.vertices]; fs_ += [[base + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(vs, fs_)
seat_obj = [o for o in parts if "Seats" in o.name][0]
interior = [o for o in parts if "Interior_GEN4DR" in o.name][0]
SB = bvh_of([seat_obj]); IB = bvh_of([interior])
def down(b, x, y, z0=1.3):
    h = b.ray_cast(Vector((x, y, z0)), Vector((0, 0, -1)), 3.0); return h[0].z if h[0] else None
for nm, x, y in (("SEAT_FL", -0.40, 0.05), ("SEAT_FR", 0.40, 0.05), ("SEAT_RL", -0.42, -0.85), ("SEAT_RC", 0.0, -0.85), ("SEAT_RR", 0.42, -0.85)):
    z = down(SB, x, y); sc[nm] = (x, y, z if z else 0.0); print("SEAT", nm, x, y, z)
for nm, x, y in (("FLOOR_FL", -0.38, 0.65), ("FLOOR_FR", 0.38, 0.65), ("FLOOR_RL", -0.40, -0.40), ("FLOOR_RR", 0.40, -0.40), ("FLOOR_RC", 0.0, -0.40)):
    z = down(IB, x, y); sc[nm] = (x, y, z if z else 0.3); print("FLOOR", nm, z)
# seat backs: find the front-seat back plane by casting rays forward at shoulder height
for nm, x in (("BACK_FL", -0.40), ("BACK_FR", 0.40)):
    h = SB.ray_cast(Vector((x, 0.8, 0.95)), Vector((0, -1, 0)), 2.0); sc[nm] = tuple(h[0]) if h[0] else (x, -0.3, 0.95); print("BACK", nm, sc[nm])
sw = [o for o in parts if "Steering" in o.name][0]
bb = [sw.matrix_world @ Vector(c) for c in sw.bound_box]; swc = sum(bb, Vector()) / 8
sc["WHEEL_C"] = tuple(swc); print("STEERING", swc, sw.dimensions)
# re-pivot the steering wheel at its own centre so it can be turned (keyed in stage B)
sw.data.transform(Matrix.Translation(-swc)); sw.location = swc; sw.name = "SteeringWheel"
for o_ in [o for o in parts if o.name.startswith(("Interior_GEN4DR", "bottom_UCB_BOTTOM"))]:
    bm_ = bmesh.new(); bm_.from_mesh(o_.data)
    ztop = 1.47 if o_.name.startswith("bottom") else 1.43
    kill = [v for v in bm_.verts if abs(v.co.x) < 0.22 and 0.12 < v.co.y < 0.66 and 1.10 < v.co.z < ztop]
    bmesh.ops.delete(bm_, geom=kill, context='VERTS'); bm_.to_mesh(o_.data); bm_.free(); print("MIRROR verts removed", o_.name, len(kill))
# front headrests flattened onto the seat backs: the lens looks between the front seats at the faces (no headrest walls)
for o_ in [o for o in parts if o.name.startswith("Seats_GEN4DR")]:
    n_ = 0
    for v in o_.data.vertices:
        if v.co.y > -0.55 and v.co.z > 1.10: v.co.z = 1.10 + (v.co.z - 1.10) * 0.12; n_ += 1
    print("HEADRESTS flattened", o_.name, n_)
dash = [o for o in parts if "Dashboard" in o.name][0]; dash.name = "Dashboard"

# ---- speedometer (generic dial texture) in the cluster behind the wheel, a needle keyed in stage B
SPD_C = Vector((0.05, 0.66, 0.985))
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.075, fill_type='NGON', location=SPD_C, rotation=(math.radians(60), 0, 0))
dial = bpy.context.active_object; dial.name = "SpeedoDial"; to_col(dial, C_CAR); dial.parent = CAR
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cube_project(); bpy.ops.object.mode_set(mode='OBJECT')
me = dial.data; uvl = me.uv_layers.active
for poly in me.polygons:
    for li in poly.loop_indices:
        v = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (0.5 + v.x / 0.15, 0.5 + v.y / 0.15)
dial.data.materials.append(tex_mat("M_SpeedoDial", os.path.join(AS, "speedo_dial.png"), rough=0.3, emit=2.5))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); ndl = bpy.context.active_object; ndl.name = "SpeedoNeedle"
ndl.scale = (0.004, 0.060, 0.002); bpy.ops.object.transform_apply(scale=True)
ndl.data.transform(Matrix.Translation((0, 0.024, 0.0)))
ndl.data.materials.append(emis("M_Needle", (1.0, 0.18, 0.05), 8.0)); to_col(ndl, C_CAR)
piv = empty("SpeedoPivot", c=C_CAR); piv.parent = CAR; piv.matrix_world = dial.matrix_world.copy()
ndl.parent = piv; ndl.matrix_parent_inverse = Matrix.Identity(4); ndl.location = (0, 0, 0.003)
bpy.ops.mesh.primitive_cylinder_add(radius=0.009, depth=0.006, location=(0, 0, 0)); hub = bpy.context.active_object
hub.parent = piv; hub.location = (0, 0, 0.004); hub.data.materials.append(M_CHROME); to_col(hub, C_CAR)
sc["SPEEDO_C"] = tuple(SPD_C)
# cluster hood glow (cool dash light on the driver)
bpy.ops.object.light_add(type='AREA', location=SPD_C + Vector((0, -0.05, 0.02)))
dl = bpy.context.active_object; dl.name = "L_DashGlow"; dl.data.energy = 6; dl.data.color = (0.35, 0.75, 1.0); dl.data.size = 0.25
dl.rotation_euler = (math.radians(-80), 0, 0); dl.parent = CAR; to_col(dl, C_CAR)

# ---- pedals (driver footwell): brake pad + arm pivoting under the dash; accelerator beside it
FL = Vector((sc["FLOOR_FL"][0], sc["FLOOR_FL"][1], sc["FLOOR_FR"][2]))
def pedal(name, x, w, h_):
    piv = empty(name + "_Pivot", (x, 0.98, FL.z + 0.42), parent=CAR, c=C_CAR)
    bpy.ops.mesh.primitive_cube_add(size=1); arm = bpy.context.active_object; arm.scale = (0.022, 0.022, 0.32)
    bpy.ops.object.transform_apply(scale=True); arm.data.transform(Matrix.Translation((0, 0, -0.16)))
    arm.data.transform(Matrix.Rotation(math.radians(-28), 4, 'X'))
    arm.data.materials.append(M_DARK); arm.parent = piv; arm.location = (0, 0, 0); to_col(arm, C_CAR); arm.name = name + "_Arm"
    tip = Matrix.Rotation(math.radians(-28), 4, 'X') @ Vector((0, 0, -0.32))
    bpy.ops.mesh.primitive_cube_add(size=1); pad = bpy.context.active_object; pad.scale = (w, 0.018, h_)
    bpy.ops.object.transform_apply(scale=True)
    b = pad.modifiers.new("bev", 'BEVEL'); b.width = 0.006; b.segments = 3
    pad.data.transform(Matrix.Rotation(math.radians(-62), 4, 'X')); pad.data.transform(Matrix.Translation(tip))
    rub = mat("M_PedalRubber", (0.03, 0.03, 0.035), rough=0.8)
    pad.data.materials.append(rub); pad.parent = piv; to_col(pad, C_CAR); pad.name = name + "_Pad"
    return piv
BRAKE = pedal("Brake", FL.x + 0.05, 0.085, 0.07)
GAS = pedal("Gas", FL.x + 0.22, 0.045, 0.11)

# ---- the phone (brother-in-law): a slim slab with a glowing screen
bpy.ops.mesh.primitive_cube_add(size=1); ph = bpy.context.active_object; ph.name = "Phone"
ph.scale = (0.072, 0.150, 0.009); bpy.ops.object.transform_apply(scale=True)
bv = ph.modifiers.new("bev", 'BEVEL'); bv.width = 0.008; bv.segments = 4
ph.data.materials.append(mat("M_PhoneBody", (0.03, 0.035, 0.05), rough=0.3, metal=0.4))
bpy.ops.mesh.primitive_plane_add(size=1); scr = bpy.context.active_object; scr.name = "PhoneScreen"
scr.scale = (0.062, 0.135, 1); bpy.ops.object.transform_apply(scale=True); scr.location = (0, 0, 0.0047)
scr.data.materials.append(emis("M_PhoneScreen", (0.55, 0.8, 1.0), 2.5)); scr.parent = ph
bpy.ops.object.light_add(type='AREA', location=(0, 0, 0.03)); pl = bpy.context.active_object; pl.name = "L_PhoneGlow"
pl.data.energy = 0.15; pl.data.color = (0.55, 0.78, 1.0); pl.data.size = 0.08; pl.parent = ph; pl.rotation_euler = (math.pi, 0, 0)
for o_ in (ph, scr, pl): to_col(o_, C_CAR)

# headlight beams + interior fill (soft, cool, keeps the faces readable at night)
for x in (-0.62, 0.62):
    bpy.ops.object.light_add(type='SPOT', location=(x, 2.35, 0.72)); L = bpy.context.active_object
    L.data.energy = 9000; L.data.spot_size = math.radians(55); L.data.spot_blend = 0.6; L.data.color = (1.0, 0.95, 0.85)
    L.rotation_euler = (math.radians(-84), 0, 0); L.parent = CAR; L.name = "L_Headbeam"; to_col(L, C_CAR)
bpy.ops.object.light_add(type='AREA', location=(0.0, 0.45, 1.30)); L = bpy.context.active_object
L.data.energy = 18; L.data.size = 0.9; L.data.color = (0.55, 0.70, 1.0); L.rotation_euler = (math.radians(35), 0, 0)
L.parent = CAR; L.name = "L_CabinFill"; to_col(L, C_CAR)
bpy.ops.object.light_add(type='AREA', location=(0.0, -0.35, 1.32)); L = bpy.context.active_object
L.data.energy = 14; L.data.size = 0.8; L.data.color = (0.55, 0.70, 1.0); L.rotation_euler = (math.radians(-30), 0, 0)
L.parent = CAR; L.name = "L_CabinFillRear"; to_col(L, C_CAR)
bpy.ops.object.light_add(type='POINT', location=(0.0, -3.2, 0.6)); L = bpy.context.active_object
L.data.energy = 60; L.data.color = (1.0, 0.05, 0.02); L.data.shadow_soft_size = 0.4; L.parent = CAR; L.name = "L_BrakeGlow"; to_col(L, C_CAR)

# rim lights (cool, from the window side and behind) + warm key catchlights on every face; a footwell light
for nm, loc, tgt, e_, c_ in (("RimMark", (-0.78, -0.30, 1.40), (-0.37, 0.05, 1.18), 10, (0.45, 0.7, 1.0)),
                             ("RimWife", (0.78, -0.30, 1.40), (0.37, 0.05, 1.18), 10, (0.45, 0.7, 1.0)),
                             ("RimDaug", (-0.55, -1.25, 1.38), (-0.04, -0.62, 1.12), 8, (0.45, 0.7, 1.0)),
                             ("RimBro", (0.78, -1.20, 1.38), (0.42, -0.62, 1.18), 8, (0.45, 0.7, 1.0)),
                             ("KeyFront", (0.0, 0.62, 1.05), (0.0, 0.0, 1.18), 6, (1.0, 0.78, 0.6)),
                             ("KeyRear", (0.15, -0.10, 1.40), (0.2, -0.62, 1.12), 2, (1.0, 0.8, 0.65)),
                             ("FootwellLight", (-0.12, 0.62, 0.70), (-0.33, 0.83, 0.45), 4, (1.0, 0.85, 0.7))):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.active_object; L.name = "L_" + nm
    L.data.energy = e_; L.data.size = 0.12; L.data.color = c_
    L.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    L.visible_camera = False; L.parent = CAR; to_col(L, C_CAR)

# ================================================================== the world (scrolls past the car)
SCROLL = empty("SCROLL", c=C_WORLD)
L_ROAD = S(FRAME_END) + 700.0
Y0 = -250.0
def plane(name, x0, x1, y0, y1, z, m, parent=SCROLL):
    bm = bmesh.new()
    vs = [bm.verts.new((x0, y0, z)), bm.verts.new((x1, y0, z)), bm.verts.new((x1, y1, z)), bm.verts.new((x0, y1, z))]
    bm.faces.new(vs); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_WORLD.objects.link(o); o.parent = parent; o.data.materials.append(m); return o

def road_mat(name, lines):
    """asphalt with painted lines; lines = [(x, width, dashed, colour)] in object x"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = t.nodes["Principled BSDF"]
    tc = t.nodes.new("ShaderNodeTexCoord"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"], sp.inputs[0])
    nz = t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
    t.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = t.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.018, 0.020, 0.030, 1); cr.color_ramp.elements[1].color = (0.050, 0.052, 0.068, 1)
    t.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    base = cr.outputs["Color"]; rough = t.nodes.new("ShaderNodeValue"); rough.outputs[0].default_value = 0.55
    cur = base; curm = None
    for x, wdt, dashed, colr in lines:
        sub = t.nodes.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = x; t.links.new(sp.outputs["X"], sub.inputs[0])
        ab = t.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; t.links.new(sub.outputs[0], ab.inputs[0])
        lt = t.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = wdt / 2; t.links.new(ab.outputs[0], lt.inputs[0])
        mask = lt.outputs[0]
        if dashed:
            md = t.nodes.new("ShaderNodeMath"); md.operation = 'FLOORED_MODULO'; md.inputs[1].default_value = 12.0; t.links.new(sp.outputs["Y"], md.inputs[0])
            l2 = t.nodes.new("ShaderNodeMath"); l2.operation = 'LESS_THAN'; l2.inputs[1].default_value = 3.0; t.links.new(md.outputs[0], l2.inputs[0])
            mm = t.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; t.links.new(mask, mm.inputs[0]); t.links.new(l2.outputs[0], mm.inputs[1]); mask = mm.outputs[0]
        mx = t.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; t.links.new(mask, mx.inputs["Factor"])
        t.links.new(cur, mx.inputs["A"]); mx.inputs["B"].default_value = (*colr, 1); cur = mx.outputs["Result"]
    t.links.new(cur, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.5
    bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; t.links.new(nz.outputs["Fac"], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
LANE = 3.7
M_ROAD = road_mat("M_Road", [(-LANE * 1.5 + 0.15, 0.15, False, (0.85, 0.62, 0.05)), (-LANE / 2, 0.14, True, (0.85, 0.85, 0.85)),
                              (LANE / 2, 0.14, True, (0.85, 0.85, 0.85)), (LANE * 1.5, 0.15, False, (0.85, 0.85, 0.85))])
M_ROAD2 = road_mat("M_RoadOpp", [(-LANE / 2, 0.14, True, (0.8, 0.8, 0.8)), (LANE / 2, 0.14, True, (0.8, 0.8, 0.8)), (-LANE * 1.5, 0.15, False, (0.8, 0.8, 0.8))])
M_GRASS = mat("M_Grass", (0.012, 0.045, 0.030), rough=0.9)
M_CONC = mat("M_Concrete", (0.32, 0.30, 0.34), rough=0.7)
M_METAL = mat("M_Metal", (0.35, 0.37, 0.40), rough=0.35, metal=0.9)
road = plane("Road", -LANE * 1.5 - 0.6, LANE * 1.5 + 3.0, Y0, L_ROAD, 0.0, M_ROAD)
MED_X = -LANE * 1.5 - 1.25
plane("RoadOpp", MED_X - 0.75 - LANE * 3 - 0.6, MED_X - 0.75, Y0, L_ROAD, 0.0, M_ROAD2).location.x = 0
o_ = bpy.data.objects["RoadOpp"]
for v in o_.data.vertices: pass
# opposite carriageway lines are centred on its own middle: shift the material coords by moving the object
o_.data.transform(Matrix.Translation((-(MED_X - 0.75 - LANE * 1.5 - 0.3), 0, 0))); o_.location.x = MED_X - 0.75 - LANE * 1.5 - 0.3
plane("GrassR", LANE * 1.5 + 3.0, 400, Y0, L_ROAD, -0.02, M_GRASS)
plane("GrassL", -400, MED_X - 0.75 - LANE * 3 - 0.6, Y0, L_ROAD, -0.02, M_GRASS)
# jersey barrier on the median, and a steel guard rail on the right shoulder (long extrusions)
def extrude(name, prof, y0, y1, m, x=0.0):
    bm = bmesh.new(); a_ = [bm.verts.new((x + px, y0, pz)) for px, pz in prof]; b_ = [bm.verts.new((x + px, y1, pz)) for px, pz in prof]
    for i in range(len(prof) - 1): bm.faces.new((a_[i], a_[i + 1], b_[i + 1], b_[i]))
    bm.faces.new(list(reversed(a_))); bm.faces.new(b_)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); C_WORLD.objects.link(o)
    o.parent = SCROLL; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = False
    return o
JERSEY = [(-0.30, 0.0), (-0.20, 0.08), (-0.075, 0.33), (-0.075, 0.81), (0.075, 0.81), (0.075, 0.33), (0.20, 0.08), (0.30, 0.0)]
FWY_END = None   # set in stage B (the barrier stops before the intersection); length placeholder
BARRIER = extrude("MedianBarrier", JERSEY, Y0, L_ROAD, M_CONC, x=MED_X)
RAIL_X = LANE * 1.5 + 2.6
extrude("GuardRail", [(0.0, 0.50), (0.05, 0.55), (0.0, 0.62), (0.05, 0.70), (0.0, 0.75)], Y0, L_ROAD, M_METAL, x=RAIL_X)

# lamp posts on the median every 48 m: pole, two arms, glowing heads, a sodium spot over each carriageway
LAMP_DY = 48.0
M_LAMPH = emis("M_LampHead", (1.0, 0.62, 0.28), 30.0)
M_POLE = mat("M_Pole", (0.22, 0.23, 0.26), rough=0.45, metal=0.8)
def lamp_mesh():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.16, radius2=0.09, depth=10.0, matrix=Matrix.Translation((0, 0, 5.0)))
    for sg in (1, -1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sg * 1.9, 0, 9.85)) @ Matrix.Diagonal((3.6, 0.12, 0.10, 1)))
    me = bpy.data.meshes.new("LampPole"); bm.to_mesh(me); bm.free(); me.materials.append(M_POLE); return me
def head_mesh():
    bm = bmesh.new()
    for sg in (1, -1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sg * 3.6, 0, 9.78)) @ Matrix.Diagonal((0.9, 0.38, 0.14, 1)))
    me = bpy.data.meshes.new("LampHeads"); bm.to_mesh(me); bm.free(); me.materials.append(M_LAMPH); return me
LP, LH = lamp_mesh(), head_mesh()
n_l = 0
y = Y0 + 20
while y < L_ROAD - 50:
    o = bpy.data.objects.new("Lamp", LP); C_WORLD.objects.link(o); o.parent = SCROLL; o.location = (MED_X, y, 0)
    h = bpy.data.objects.new("LampHead", LH); C_WORLD.objects.link(h); h.parent = SCROLL; h.location = (MED_X, y, 0)
    ld = bpy.data.lights.get("L_Sodium") or bpy.data.lights.new("L_Sodium", 'SPOT')
    ld.energy = 4200; ld.color = (1.0, 0.58, 0.25); ld.spot_size = math.radians(120); ld.spot_blend = 0.8; ld.shadow_soft_size = 0.4
    L = bpy.data.objects.new("Sodium", ld); C_WORLD.objects.link(L); L.parent = SCROLL; L.location = (MED_X + 3.6, y, 9.6)
    n_l += 1; y += LAMP_DY
print("LAMPS", n_l)
# far city lights on the horizon (tiny emissive dots, a few clusters)
M_CITY = emis("M_CityLights", (1.0, 0.75, 0.45), 12.0)
bm = bmesh.new()
for i in range(900):
    side = random.choice((-1, 1)); x = side * random.uniform(120, 380); yy = random.uniform(Y0, L_ROAD + 300); z = random.uniform(0.5, 6)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, yy, z)) @ Matrix.Diagonal((0.6, 0.6, 0.6, 1)))
me = bpy.data.meshes.new("CityLights"); bm.to_mesh(me); bm.free(); me.materials.append(M_CITY)
o = bpy.data.objects.new("CityLights", me); C_WORLD.objects.link(o); o.parent = SCROLL
o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False

# the overhead gantry sign (generic, no brand) and the logo billboard: their y are set in stage B
M_SIGN = tex_mat("M_SignFreewayEnds", os.path.join(AS, "sign_freeway_ends.png"), rough=0.35, emit=0.6)
GANTRY = empty("Gantry", parent=SCROLL, c=C_WORLD)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); sg_ = bpy.context.active_object; sg_.name = "SignFreewayEnds"
sg_.scale = (6.4, 3.2, 1); bpy.ops.object.transform_apply(scale=True); sg_.rotation_euler = (math.radians(90), 0, 0)
sg_.data.materials.append(M_SIGN); sg_.parent = GANTRY; sg_.location = (0.0, -0.08, 7.6); to_col(sg_, C_WORLD)
for x in (MED_X, RAIL_X + 0.4):
    p_ = cyl("GantryPost", 0.17, 9.4, (x, 0, 4.7), M_METAL); p_.parent = GANTRY; p_.location = (x, 0, 4.7); to_col(p_, C_WORLD)
for z in (8.9, 6.3):
    bm_ = box("GantryBeam", (RAIL_X + 0.4 - MED_X + 0.4, 0.22, 0.22), (0, 0, 0), M_METAL, bevel=0.02)
    bm_.parent = GANTRY; bm_.location = ((MED_X + RAIL_X + 0.4) / 2, 0.15, z); to_col(bm_, C_WORLD)
for x in (-2.2, 0.0, 2.2):
    bpy.ops.object.light_add(type='SPOT', location=(0, 0, 0)); L = bpy.context.active_object; L.name = "L_SignLight"
    L.data.energy = 180; L.data.spot_size = math.radians(70); L.data.color = (0.9, 0.95, 1.0)
    L.parent = GANTRY; L.location = (x, -1.4, 5.7); L.rotation_euler = (math.radians(-110), 0, 0); to_col(L, C_WORLD)

BILL = empty("Billboard", parent=SCROLL, c=C_WORLD)
M_BB = mat("M_BillboardBack", (0.015, 0.03, 0.12), rough=0.5)
bp = box("BillboardPanel", (13.0, 0.3, 5.6), (0, 0, 0), M_BB, bevel=0.05); bp.parent = BILL; bp.location = (0, 0, 9.0); to_col(bp, C_WORLD)
bpy.ops.mesh.primitive_plane_add(size=1); lg = bpy.context.active_object; lg.name = "BillboardLogo"
lg.scale = (10.6, 10.6 * 414 / 967, 1); bpy.ops.object.transform_apply(scale=True); lg.rotation_euler = (math.radians(90), 0, 0)
m_lg = tex_mat("M_LogoWhite", os.path.join(AS, "DaKrasFilms_logo_white.png"), rough=0.4, emit=1.2, alpha=True)
lg.data.materials.append(m_lg); lg.parent = BILL; lg.location = (0, -0.17, 9.0); to_col(lg, C_WORLD)
for x in (-4.0, 4.0):
    p_ = cyl("BillboardPost", 0.22, 6.5, (0, 0, 0), M_METAL); p_.parent = BILL; p_.location = (x, 0.3, 3.25); to_col(p_, C_WORLD)
for x in (-4.5, 0, 4.5):
    bpy.ops.object.light_add(type='SPOT', location=(0, 0, 0)); L = bpy.context.active_object; L.name = "L_BillLight"
    L.data.energy = 900; L.data.spot_size = math.radians(80); L.data.color = (1.0, 0.97, 0.92)
    L.parent = BILL; L.location = (x, -2.2, 5.4); L.rotation_euler = (math.radians(-62), 0, 0); to_col(L, C_WORLD)

# ================================================================== the intersection (fixed in the world, y set in stage B)
INTX = empty("INTX", parent=SCROLL, c=C_WORLD)
M_STRIPE = mat("M_Paint", (0.85, 0.85, 0.85), rough=0.5)
M_CROSS = road_mat("M_CrossRoad", [(0.0, 0.15, False, (0.85, 0.62, 0.05))])
cr_ = plane("CrossRoad", -14, 14, -200, 200, 0.004, M_CROSS, parent=INTX)
cr_.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z')); cr_.location = (0, 14, 0)
for i in range(14):        # crosswalk bars before and after the cross road
    for yy in (-3.0, 31.0):
        b_ = box("Crosswalk", (0.55, 2.6, 0.01), (0, 0, 0), M_STRIPE, bevel=0); b_.parent = INTX
        b_.location = (-LANE * 1.5 + 0.5 + i * 0.85, yy, 0.006); to_col(b_, C_WORLD)
b_ = box("StopLine", (LANE * 3, 0.45, 0.01), (0, 0, 0), M_STRIPE, bevel=0); b_.parent = INTX; b_.location = (0, -0.5, 0.006); to_col(b_, C_WORLD)
# signal masts with RED lights over the three lanes (and on the far side)
M_SIGHOUSE = mat("M_SignalHousing", (0.12, 0.10, 0.02), rough=0.5)
M_RED = emis("M_SignalRed", (1.0, 0.03, 0.01), 60.0); M_OFF = mat("M_SignalOff", (0.05, 0.05, 0.05), rough=0.3)
def signal_head(par, loc):
    h = box("SignalHead", (0.36, 0.30, 1.05), (0, 0, 0), M_SIGHOUSE, bevel=0.03); h.parent = par; h.location = loc; to_col(h, C_WORLD)
    for k, (zz, mm) in enumerate(((0.32, M_RED), (0.0, M_OFF), (-0.32, M_OFF))):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.04, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
        l_ = bpy.context.active_object; l_.data.materials.append(mm); l_.parent = par; to_col(l_, C_WORLD)
        l_.location = Vector(loc) + Vector((0, -0.16, zz)); l_.name = "SignalLamp"
for yy in (2.5, 30.0):
    p_ = cyl("SignalMast", 0.16, 7.0, (0, 0, 0), M_METAL); p_.parent = INTX; p_.location = (LANE * 1.5 + 2.2, yy, 3.5); to_col(p_, C_WORLD)
    arm = box("SignalArm", (LANE * 3 + 2.6, 0.16, 0.16), (0, 0, 0), M_METAL, bevel=0.01); arm.parent = INTX
    arm.location = (0.9, yy, 6.7); to_col(arm, C_WORLD)
    for x in (-LANE, 0.0, LANE):
        signal_head(INTX, (x, yy - 0.2, 6.0))
bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); L = bpy.context.active_object; L.name = "L_SignalRedGlow"
L.data.energy = 1500; L.data.color = (1.0, 0.05, 0.02); L.data.shadow_soft_size = 1.5; L.parent = INTX; L.location = (0, 1.5, 5.6); to_col(L, C_WORLD)
# corner buildings (a lit forecourt canopy and two low shops), simple shapes in the deep background
M_BLD = mat("M_Building", (0.10, 0.06, 0.16), rough=0.7); M_WIN = emis("M_ShopWindow", (1.0, 0.62, 0.30), 1.4)
M_CANOPY = emis("M_CanopyGlow", (0.9, 0.95, 1.0), 6.0)
for (x, yy, sx, sy, sz) in ((-26, 48, 22, 16, 7), (28, 52, 24, 18, 9), (-30, -24, 18, 20, 6)):
    b_ = box("Building", (sx, sy, sz), (0, 0, 0), M_BLD, bevel=0.1); b_.parent = INTX; b_.location = (x, yy, sz / 2); to_col(b_, C_WORLD)
    w_ = box("ShopWindows", (sx * 0.8, 0.1, sz * 0.35), (0, 0, 0), M_WIN, bevel=0); w_.parent = INTX
    w_.location = (x, yy - sy / 2 - 0.06, sz * 0.4); to_col(w_, C_WORLD)
cn = box("Canopy", (14, 10, 0.6), (0, 0, 0), M_BLD, bevel=0.05); cn.parent = INTX; cn.location = (24, 2, 5.5); to_col(cn, C_WORLD)
cg = box("CanopyLight", (13, 9, 0.05), (0, 0, 0), M_CANOPY, bevel=0); cg.parent = INTX; cg.location = (24, 2, 5.17); to_col(cg, C_WORLD)
# road paint countdown before the intersection (positions along y set in stage B)
for v in ("05", "04", "03", "02", "01"):
    bpy.ops.mesh.primitive_plane_add(size=1); pv = bpy.context.active_object; pv.name = "Pave_" + v
    pv.scale = (3.2, 8.0, 1); bpy.ops.object.transform_apply(scale=True)
    pv.data.materials.append(tex_mat("M_Pave_" + v, os.path.join(AS, "pave_%s.png" % v), rough=0.45, alpha=True))
    pv.parent = SCROLL; pv.location = (0, 0, 0.008); to_col(pv, C_WORLD); pv.visible_shadow = False


# ================================================================== world positions from the timing (re-run on a VO retime)
FRONT = 2.43                       # hero front bumper (car frame)
QUEUE_LEN = 23.7                   # stop line -> back of the centre-lane queue
Y_INT = S(END_BLACK) + FRONT + 12.0 + QUEUE_LEN
INTX.location = (0, Y_INT, 0)
Y_SIGN = S(T1(200)) + FRONT; GANTRY.location = (0, Y_SIGN, 0)
Y_BILL = S(T1(380)) + FRONT + 6.0; BILL.location = (17.5, Y_BILL, 0); BILL.rotation_euler = (0, 0, math.radians(-18))
for k, v in enumerate(("05", "04", "03", "02", "01")):
    fk = bf("B7", 0.50 + 0.105 * k); O_ = bpy.data.objects["Pave_" + v]; O_.location = (0, S(fk) + 1.2, 0.008)
Y_BEND = Y_INT - 150.0             # the freeway ends: the median barrier stops here (a crash cushion)
for o_ in (BARRIER,):
    for v in o_.data.vertices:
        if v.co.y > Y_BEND: v.co.y = Y_BEND
cush = box("CrashCushion", (0.9, 2.2, 0.9), (0, 0, 0), mat("M_Cushion", (0.95, 0.65, 0.02), rough=0.5), bevel=0.08)
cush.parent = SCROLL; cush.location = (MED_X, Y_BEND + 1.2, 0.45); to_col(cush, C_WORLD)
sc["Y_INT"] = Y_INT; sc["Y_SIGN"] = Y_SIGN; sc["Y_BILL"] = Y_BILL; sc["MED_X"] = MED_X; sc["LANE"] = LANE; sc["FRONT"] = FRONT
print("POS Y_INT", Y_INT, "SIGN", Y_SIGN, "BILL", Y_BILL)

# ================================================================== traffic (car pack, CC-BY): stopped queue + slower cars + oncoming
pack = import_glb(os.path.join(GLB, "carpack.glb"))
objs = []
for o in pack:
    if o.name.startswith("Cylinder"): bpy.data.objects.remove(o, do_unlink=True); continue
    to_col(o, C_TRAF); objs.append(o)
kinds = ["Compact", "Hatchback", "minivan", "Offroad", "Pickup", "Sedan", "SUV", "Wagon", "Coupe"]
# group meshes per vehicle by proximity of their bounding-box centres
centres = {o.name: sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8 for o in objs}
groups = {}
for o in objs:
    if not o.name.startswith("Wheel"):
        groups.setdefault(o.name.split(" ")[0].lower(), []).append(o)
gc = {g: sum((centres[o.name] for o in ms), Vector()) / len(ms) for g, ms in groups.items()}
for o in objs:
    if o.name.startswith("Wheel"):
        best = min(groups, key=lambda g: (gc[g].to_2d() - centres[o.name].to_2d()).length)
        groups[best].append(o)
TEMPL = {}
M_TAIL = emis("M_TrafficTail", (1.0, 0.03, 0.01), 18.0)
for g, members in groups.items():
    body = [o for o in members if "body" in o.name.lower() and not o.name.startswith("Wheel")][0]
    Mb = body.matrix_world.copy()
    for o in members:
        o.data.transform(Mb.inverted() @ o.matrix_world); o.matrix_world = Mb
    bpy.ops.object.select_all(action='DESELECT')
    for o in members: o.select_set(True)
    bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
    o = bpy.context.active_object
    o.matrix_world = Matrix.Identity(4)
    o.data.transform(Matrix.Scale(0.001, 4) @ Matrix.Rotation(math.radians(-90), 4, 'X'))   # pack: mm, -Y-up -> m, Z-up
    pts = [v.co for v in o.data.vertices]
    mn = Vector([min(q[i] for q in pts) for i in range(3)]); mx = Vector([max(q[i] for q in pts) for i in range(3)])
    o.data.transform(Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
    print("TPL ext", g, tuple(round(x, 2) for x in (mx - mn)))
    # which end is the front? the glass sits nearer the front; optics at both. use the highest roof point: rear of centre for sedans
    o.name = "TPL_" + g
    if g in ("coupe", "offroad"): bpy.data.objects.remove(o, do_unlink=True); continue   # coupe misgrouped; offroad has text
    # tail lights: optics faces at the back half -> red emission; head optics -> warm white
    TEMPL[o.name] = o
    o.hide_render = True; o.hide_viewport = True
for o in TEMPL.values(): o.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))     # the pack faces -Y: drive toward +Y
sc["TEMPLATES"] = list(TEMPL.keys())
print("TEMPLATES", list(TEMPL.keys()))
# box truck (CC-BY) for the logo-free queue (no text)
truck = import_glb(os.path.join(GLB, "boxtruck.glb"))
for o in list(truck):
    if any(k in o.name for k in ("Badge", "Numberplate")): truck.remove(o); bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in truck: o.select_set(True)
bpy.context.view_layer.objects.active = truck[0]; bpy.ops.object.join(); tr = bpy.context.active_object
pts = [tr.matrix_world @ v.co for v in tr.data.vertices]
mn = Vector([min(q[i] for q in pts) for i in range(3)]); mx = Vector([max(q[i] for q in pts) for i in range(3)])
tr.data.transform(tr.matrix_world); tr.matrix_world = Matrix.Identity(4)
ext = mx - mn; s_ = 7.2 / max(ext.x, ext.y, ext.z)
tr.data.transform(Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Scale(s_, 4) @ Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
tr.data.transform(Matrix.Rotation(math.pi, 4, 'Z')); tr.name = "TPL_Truck"; to_col(tr, C_TRAF); tr.hide_render = True; tr.hide_viewport = True; TEMPL[tr.name] = tr
for o in tr.data.materials:
    if o and "bodycolor" in o.name.lower():
        o.use_nodes = True; o.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.10, 0.30, 1)

# ================================================================== the passengers (one model each)
def dress(rig, tints, hair_col):
    for c in rig.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("ponytail", "bob", "short", "long", "eyebrow")):
            for m in c.data.materials: tint(m, hair_col)
        if "suit" in nl:
            for m in c.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                        base = nd.image.name.replace("_diffuse", "").split(".")[0]
                        pth = os.path.join(AS, "prot_%s_diffuse.png" % base)
                        if os.path.exists(pth):
                            im_ = bpy.data.images.get("prot_%s_diffuse" % base) or bpy.data.images.load(pth)
                            im_.name = "prot_%s_diffuse" % base; nd.image = im_; print("TEE print removed", c.name)
                tint(m, tints)
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if "suit" in nl or "shoes" in nl:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1: c.modifiers.move(i, i - 1); i -= 1
        to_col(c, C_CHAR)
    to_col(rig, C_CHAR)
SPEC = [  # name, gender, age, race, hair, skin, eyebrow, height, weight, muscle, clothes, clothes tint, hair colour, skin tint
    ("Mark", 1.0, 0.62, {"caucasian": 0.9, "asian": 0.05, "african": 0.05}, "short02/short02.mhclo", "middleage_caucasian_male/middleage_caucasian_male.mhmat",
     "eyebrow001/eyebrow001.mhclo", 0.55, 0.55, 0.55, ["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], (0.55, 0.95, 1.6), (0.16, 0.10, 0.06), (1.0, 0.86, 0.74)),
    ("Wife", 0.0, 0.58, {"asian": 0.85, "caucasian": 0.15, "african": 0.0}, "ponytail01/ponytail01.mhclo", "young_asian_female/young_asian_female.mhmat",
     "eyebrow011/eyebrow011.mhclo", 0.40, 0.45, 0.45, ["female_casualsuit02/female_casualsuit02.mhclo", "shoes01/shoes01.mhclo"], (1.35, 0.35, 0.80), (0.03, 0.02, 0.02), (1.0, 0.88, 0.78)),
    ("Daughter", 0.0, 0.235, {"asian": 0.6, "caucasian": 0.4, "african": 0.0}, "ponytail01/ponytail01.mhclo", "young_asian_female/young_asian_female.mhmat",
     "eyebrow011/eyebrow011.mhclo", 0.42, 0.42, 0.40, ["female_casualsuit01/female_casualsuit01.mhclo", "shoes06/shoes06.mhclo"], (1.45, 1.20, 0.30), (0.06, 0.035, 0.02), (1.0, 0.88, 0.78)),
    ("Bro", 1.0, 0.92, {"asian": 0.65, "caucasian": 0.35, "african": 0.0}, "short02/short02.mhclo", "old_asian_male/old_asian_male.mhmat",
     "eyebrow002/eyebrow002.mhclo", 0.62, 0.86, 0.55, ["male_casualsuit04/male_casualsuit04.mhclo", "shoes02/shoes02.mhclo"], (0.45, 1.25, 0.65), (0.50, 0.48, 0.46), (1.0, 0.90, 0.82)),
]
for nm, g, ag, rc, hr, sk_, eb, ht, wt, mu, cl, ctint, hcol, stint in SPEC:
    r_, b_ = human(nm, g, ag, rc, hr, sk_, eb, height=ht, weight=wt, muscle=mu, clothes=cl)
    bake_keys(b_); eye_fix(r_)
    dress(r_, ctint, hcol)
    for m in b_.data.materials: tint(m, stint)
    for c in r_.children:
        if c.type == 'MESH' and "suit" in c.name.lower(): c.name = nm + ".clothes"
    if max(hcol) > 0.3:          # grey hair: the colour replaces most of the (dark) texture instead of multiplying it
        for c in r_.children:
            if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
                for m in c.data.materials:
                    for nd in m.node_tree.nodes:
                        if nd.type == 'MIX' and nd.blend_type == 'MULTIPLY': nd.blend_type = 'MIX'; nd.inputs['Factor'].default_value = 0.82
    if nm == "Bro":              # reading glasses (thin dark frames, no lenses) on the head bone
        bpy.context.view_layer.update()
        rb = r_.data.bones; Mw = r_.matrix_world
        eL = Mw @ rb["eye.L"].head_local; eR = Mw @ rb["eye.R"].head_local; hh = Mw @ rb["head"].head_local
        mid = (eL + eR) / 2; fwd = mid - hh; fwd.z = 0; fwd.normalize()
        sidev = (eL - eR); sidev.z = 0; sidev.normalize()
        parts_g = []
        for e_ in (eL, eR):
            c_ = e_ + fwd * 0.026
            bpy.ops.mesh.primitive_torus_add(major_radius=0.019, minor_radius=0.0021, major_segments=28, minor_segments=6, location=c_)
            t_ = bpy.context.active_object; t_.rotation_mode = 'QUATERNION'; t_.rotation_quaternion = fwd.to_track_quat('Z', 'Y')
            t_.scale = (1.15, 0.85, 1.0); parts_g.append(t_)
        def rod(p0, p1, r=0.0018):
            d_ = p1 - p0; bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=d_.length, location=(p0 + p1) / 2)
            o_ = bpy.context.active_object; o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = d_.to_track_quat('Z', 'Y'); parts_g.append(o_)
        cL = eL + fwd * 0.026; cR = eR + fwd * 0.026
        sgn = 1 if (cL - cR).dot(sidev) > 0 else -1
        rod(cL - sidev * sgn * 0.021, cR + sidev * sgn * 0.021)
        for c_, sd in ((cL, sidev * sgn), (cR, -sidev * sgn)):
            p0 = c_ + sd * 0.022; rod(p0, p0 - fwd * 0.10 + Vector((0, 0, -0.008)))
        bpy.ops.object.select_all(action='DESELECT')
        for o_ in parts_g: o_.select_set(True)
        bpy.context.view_layer.objects.active = parts_g[0]; bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bpy.ops.object.join(); gl = bpy.context.active_object; gl.name = nm + ".glasses"
        gm = bpy.data.materials.new("M_Glasses"); gm.use_nodes = True
        bs = gm.node_tree.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1); bs.inputs["Roughness"].default_value = 0.25
        bs.inputs["Metallic"].default_value = 0.6; gl.data.materials.append(gm)
        Mg = gl.matrix_world.copy(); gl.parent = r_; gl.parent_type = 'BONE'; gl.parent_bone = "head"
        bpy.context.view_layer.update(); gl.matrix_world = Mg; to_col(gl, C_CHAR); print("GLASSES", gl.name, tuple(round(x, 3) for x in mid))
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
for o in bpy.data.objects:
    if o.type == 'MESH' and "high-poly" in o.name:
        for m in o.data.materials:
            for n in m.node_tree.nodes:
                if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                    n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
for o in bpy.data.objects:          # no subdivision in the viewport (speed); render level from the modifiers
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
for o in bpy.data.objects:            # car lights light the scene but are never seen as glowing panels by the camera
    if o.type == 'LIGHT' and o.parent is not None and o.parent.name in ("HERO", "Phone"): o.visible_camera = False; o.visible_glossy = False if o.data.type == "AREA" else o.visible_glossy
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
