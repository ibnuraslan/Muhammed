"""FloatingCrosswalk v001 stage A: the street set, both anamorphic crosswalks, the cars and the van.
blender -b --factory-startup --python 01_set.py -- out.blend"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
D = os.path.dirname(os.path.abspath(__file__))
for f in ("lib_build.py", "design.py", "lib_set.py", "lib_xwalk.py"):
    exec(open(os.path.join(D, f)).read())
out = sys.argv[sys.argv.index("--") + 1]
A = ASSETS; GLB = A + "/glb/"
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
rnd = random.Random(15)

# ---------------------------------------------------------------- render + look
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FRAME_END
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
cy = sc.cycles; cy.samples = 32; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = cy.caustics_refractive = False; cy.use_denoising = True
r.use_persistent_data = True

w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]; env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(A + "/ph/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr")
hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.35
mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value[2] = math.radians(200)
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
nt.links.new(env.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.85
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4.2; sun.data.angle = math.radians(1.5); sun.data.color = (1.0, 0.96, 0.9)
sun.rotation_euler = (-SUN_DIR).to_track_quat('Z', 'Y').to_euler()

# ---------------------------------------------------------------- road, kerbs, sidewalks
cS = coll("Set"); bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["Set"]
asph = img_mat("Asphalt", A + "/ph/clean_asphalt/textures/clean_asphalt_diff_1k.jpg", A + "/ph/clean_asphalt/textures/clean_asphalt_nor_gl_1k.exr",
               scale=1.0, tint=(0.88, 0.89, 0.94), bump=0.25)
tiles = img_mat("Sidewalk", A + "/ph/concrete_tiles/textures/concrete_tiles_diff_1k.jpg", A + "/ph/concrete_tiles/textures/concrete_tiles_nor_gl_1k.exr",
                scale=1.0, tint=(1.0, 0.93, 0.85), bump=0.3)
kerb = mat("Kerb", (0.62, 0.62, 0.64), rough=0.6)
Y0, Y1 = -140.0, 90.0
plane("Road", -5.0, 5.0, Y0, Y1, 0.0, asph, uv_scale=0.25)
for sx in (-1, 1):
    x0, x1 = (5.0, 5.2) if sx > 0 else (-5.2, -5.0)
    slab("Kerb_%d" % sx, x0, x1, Y0, Y1, -0.05, 0.15, kerb, bevel=0.015)
    x0, x1 = (5.2, 12.0) if sx > 0 else (-12.0, -5.2)
    slab("Sidewalk_%d" % sx, x0, x1, Y0, Y1, -0.05, 0.15, tiles, uv_scale=0.5)
grass = mat("Lawn", (0.16, 0.42, 0.10), rough=0.9)
plane("Ground", -120, 120, Y0 - 40, Y1 + 60, -0.06, mat("Ground", (0.35, 0.33, 0.30), rough=0.9))

# lane markings: centre dashes + edge lines, kept clear of both crosswalks
white = mat("LinePaint", (0.85, 0.85, 0.82), rough=0.6)
def clear_of_xw(y0, y1):
    for yc in (XW_A, XW_B):
        if y1 > yc - STRIPE_L / 2 - EYE_BACK - 4 and y0 < yc + STRIPE_L / 2 + 3: return False
    return True
y = Y0
while y < Y1:
    if clear_of_xw(y, y + 3): plane("Dash_%d" % int(y), -0.07, 0.07, y, y + 3.0, 0.002, white)
    y += 9.0
for sx in (-1, 1):
    plane("EdgeLine_%d" % sx, 4.55 * sx - 0.06, 4.55 * sx + 0.06, Y0, Y1, 0.0015, white)
# stop lines before the design eye? no: real 3D crossings keep a plain road before the paint.

# ---------------------------------------------------------------- the two anamorphic crosswalks
xwA = build_crosswalk("XwalkA", E_A, XW_A)
xwB = build_crosswalk("XwalkB", E_B, XW_B, reveal_dir={"top": (0, 1, 0), "front": (0, -1, 0), "side": (0, -1, 0), "shadow": (0, -1, 0)})
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["Set"]

# ---------------------------------------------------------------- buildings
cB = coll("Buildings"); bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["Buildings"]
BLD = [("apt7", dict(height=23.0, front="-y")), ("apt_soviet", dict(height=19.0, front="-x")),
("apt1", dict(height=26.0, front="-y")), ("apt0", dict(height=16.0, front="-y"))]
protos = {}
for nm, kw in BLD:
    root, ms = asset(GLB + nm + ".glb", "BLD_" + nm, **kw)
    for o in ms:
        soften(o, rough_min=0.45)
        for m in o.data.materials:
            if m: tint(m, (1.15, 1.0, 0.85)) if nm in ("apt_soviet", "apt0") else tint(m, (1.0, 1.05, 1.2))
    protos[nm] = (root, ms)
# measured footprints decide the spacing; buildings face the street
def place_row(sx, y_start, y_end, seq):
    y = y_start; i = 0
    while y < y_end:
        nm = seq[i % len(seq)]; root, ms = protos[nm]
        mn, mx = bbox_world(ms)
        depth = mx.x - mn.x if True else 0
        width = mx.y - mn.y
        if i < len(seq):   # first use: move the prototype
            inst = root
        else:
            inst = root.copy(); cB.objects.link(inst)
            for o in ms:
                c2 = o.copy(); c2.parent = inst; cB.objects.link(c2)
        # the asset front (+Y local) must face the street: left row rotate -90 (front -> +X), right row +90 (front -> -X)
        rot = -90 if sx < 0 else 90
        fw = (mx.y - mn.y); dp = (mx.x - mn.x)
        inst.rotation_euler = (0, 0, math.radians(rot))
        inst.location = (sx * (12.5 + fw / 2), y + dp / 2, 0.0)
        y += dp + 1.5; i += 1
place_row(-1, -100.0, 45.0, ["apt7", "apt1", "apt_soviet", "apt0"])
place_row(1, -98.0, 45.0, ["apt_soviet", "apt0", "apt7", "apt1"])

# ---------------------------------------------------------------- street furniture
cF = coll("Furniture"); bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["Furniture"]
tree_r, tree_ms = asset(GLB + "maple.glb", "TREE", height=7.5, front="-y", drop=lambda o: any(m and m.name in ("grass", "Groundcover_Wood_Mix") for m in o.data.materials))
for o in tree_ms: soften(o, rough_min=0.5)
lamp_r, lamp_ms = asset(GLB + "lamp.glb", "LAMP", height=7.5, front="+y")
for o in lamp_ms:
    o.data.materials.clear(); o.data.materials.append(mat("LampMetal", (0.22, 0.24, 0.27), rough=0.4, metal=0.6))
ped_r, ped_ms = asset(GLB + "pedlight.glb", "PEDLIGHT", height=3.4, front="-y")
for o in ped_ms: soften(o)
def inst(proto_root, name, loc, rotz):
    root = proto_root.copy(); bpy.context.collection.objects.link(root); root.name = name
    for o in [c for c in bpy.data.objects if c.parent == proto_root]:
        c2 = o.copy(); c2.parent = root; bpy.context.collection.objects.link(c2)
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rotz)); return root
k = 0
for sx in (-1, 1):
    y = -126.0 + (6 if sx > 0 else 0)
    while y < 80:
        if all(abs(y - yc) > 6 for yc in (XW_A, XW_B)):
            inst(tree_r, "Tree_%d" % k, (sx * 9.2, y, 0.15), rnd.uniform(0, 360)); k += 1
        y += 13.0
    y = -130.0 + (10 if sx > 0 else 3)
    while y < 80:
        if all(abs(y - yc) > 5 for yc in (XW_A, XW_B)):
            inst(lamp_r, "Lamp_%d" % k, (sx * 5.7, y, 0.15), 90 if sx > 0 else -90); k += 1
        y += 24.0
for yc in (XW_A, XW_B):
    for sx in (-1, 1):
        inst(ped_r, "Ped_%d" % k, (sx * 5.55, yc - sx * 2.1, 0.15), 180 if sx > 0 else 0); k += 1
for o in (tree_r, lamp_r, ped_r):
    o.location = (0, 0, -50)   # prototypes parked under the ground (removed at packaging)

# ---------------------------------------------------------------- cars and the van
cC = coll("Cars"); bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["Cars"]
def car(name, glb, length, colour, open_driver_window=False):
    root, ms = asset(GLB + glb + ".glb", name, length=length, front="-x")
    body = bpy.data.objects.new(name + "_body", None); cC.objects.link(body); body.parent = root
    wheels = []
    paint = mat(name + "_Paint", colour, rough=0.28, coat=0.6)
    for o in ms:
        n = o.name.lower(); mn = [m.name.lower() for m in o.data.materials if m]
        if any("badge" in x for x in mn) or any("plate" in x for x in mn) and "numberplate" not in n:
            pass
        if any("badge" in x for x in mn):
            bpy.data.objects.remove(o, do_unlink=True); continue
        if any("numberplates" in x for x in mn):
            o.data.materials.clear(); o.data.materials.append(mat("PlateBlank", (0.85, 0.85, 0.82), rough=0.5));
        for i, m in enumerate(o.data.materials):
            if m and m.name.lower().startswith("bodycolor"): o.data.materials[i] = paint
            elif m and "glass" in m.name.lower():
                o.data.materials[i] = mat("CarGlass", (0.05, 0.07, 0.08), rough=0.05, alpha=1.0)
        if "wheel_" in n:
            wheels.append(o)
        else:
            o.parent = body
        if open_driver_window and "glass_door_fl" in n:
            bpy.data.objects.remove(o, do_unlink=True)
    # glass: dark tinted, partly transparent
    g = bpy.data.materials["CarGlass"]; nt = g.node_tree; p = nt.nodes["Principled BSDF"]
    if not any(nd.type == 'BSDF_TRANSPARENT' for nd in nt.nodes):
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = 0.35
        nt.links.new(p.outputs["BSDF"], mx.inputs[2]); nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(mx.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])
    # wheel pivots (spin about the local X axle)
    wl = []
    for o in wheels:
        mn_, mx_ = bbox_world([o]); c = (mn_ + mx_) / 2
        piv = bpy.data.objects.new(o.name + "_piv", None); cC.objects.link(piv); piv.parent = root; piv.location = c
        o.parent = piv; o.matrix_parent_inverse = Matrix.Translation(-c)
        wl.append(piv)
    root["wheel_r"] = (bbox_world([wheels[0]])[1].z - bbox_world([wheels[0]])[0].z) / 2 if wheels else 0.3
    return root, body, wl

car1, car1_body, car1_w = car("Car1", "kiri", 4.45, (0.04, 0.16, 0.62))
car2, car2_body, car2_w = car("Car2", "kiri", 4.45, (0.75, 0.05, 0.03), open_driver_window=True)
park = []
for i, (yy, col) in enumerate([(-30.0, (0.9, 0.75, 0.1)), (-58.0, (0.1, 0.5, 0.3)), (22.0, (0.85, 0.85, 0.88)), (-112.0, (0.5, 0.1, 0.5))]):
    rr, bb, ww = car("Parked%d" % i, "riverside", 4.6, col)
    rr.location = (-3.75, yy, 0.0); rr.rotation_euler = (0, 0, math.radians(180)); park.append(rr)
van, van_ms = asset(GLB + "van.glb", "Van", length=5.0, front="-x")
vpaint = mat("VanPaint", (0.93, 0.93, 0.95), rough=0.3, coat=0.5)
for o in list(van_ms):
    if not o.data.materials: continue
    if any(m and "badge" in m.name.lower() for m in o.data.materials): bpy.data.objects.remove(o, do_unlink=True); continue
    for i, m in enumerate(o.data.materials):
        if m and m.name.lower() in ("body",): o.data.materials[i] = vpaint
        elif m and "numberplate" in m.name.lower(): o.data.materials[i] = bpy.data.materials["PlateBlank"]
van_ms = [o for o in bpy.data.objects if o.parent == van]
vmn, vmx = bbox_world(van_ms)
print("VAN bbox", vmn, vmx)
# logo on the rear doors (faces -Y, toward the approaching camera) and on the street-side panel (faces -X)
logo_decal("Logo_VanRear", van, (0.0, vmn.y - 0.0, vmn.z + (vmx.z - vmn.z) * 0.55), (0, -1, 0), (0, 0, 1), 1.35)
logo_decal("Logo_VanSide", van, (vmn.x, (vmn.y + vmx.y) / 2 - 0.3, vmn.z + (vmx.z - vmn.z) * 0.58), (-1, 0, 0), (0, 0, 1), 2.2)
van.location = (3.65, 9.0, 0.0)

# ---------------------------------------------------------------- props near the painters
cP = coll("Props"); bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["Props"]

bpy.ops.wm.save_as_mainfile(filepath=out)
print("SET_SAVED", out)
