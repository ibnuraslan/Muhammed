# build.py -- builds RealWinnie_v101 from scratch.
# blender -b --factory-startup --python build.py -- out.blend
import bpy, sys, math, os
sys.path.insert(0, os.path.dirname(__file__))
import importlib, lib; importlib.reload(lib)
from lib import *
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 3744
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'; sc.cycles.samples = 128; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5

SH = {1: (1, 366), 2: (367, 756), 3: (757, 1290), 4: (1291, 1656), 5: (1657, 2118), 6: (2119, 2412), 7: (2413, 2658),
      8: (2659, 3048), 9: (3049, 3342), 10: (3343, 3744)}
X1, X3, X4, X5, X8, X9 = 0, 200, 400, 600, 800, 1000

# ---------------------------------------------------------------- world: approved sky gradient, no clouds
w = bpy.data.worlds.new("SkyGradient"); sc.world = w
N = w.node_tree.nodes; Lk = w.node_tree.links
bg = N["Background"]; bg.inputs[1].default_value = 1.0
tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Generated"], sp.inputs[0])
mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.75; Lk.new(sp.outputs[2], mr.inputs[0])
cr = N.new("ShaderNodeValToRGB"); Lk.new(mr.outputs[0], cr.inputs[0])
cr.color_ramp.elements[0].color = hexc("#5CCFF5"); cr.color_ramp.elements[1].color = hexc("#0E8FCF")
Lk.new(cr.outputs[0], bg.inputs[0])

C_ENV = coll("ENV"); C_CHR = coll("CHARS"); C_CAM = coll("CAM")

# sun (warm key) -- glints on snow and speculars
sun = bpy.data.lights.new("Sun", 'SUN'); sun.energy = 6.0; sun.color = (1.0, 0.93, 0.82); sun.angle = r(2)
so = bpy.data.objects.new("Sun", sun); C_ENV.objects.link(so); so.rotation_euler = (r(40), 0, r(35))

# ---------------------------------------------------------------- shared materials
M_SNOW = pbr("Snow", "snow_02", 0.25, tint="#F4FAFF", rough_mul=0.7)
M_PLANK = pbr("Planks", "brown_planks_03", 0.4, sat=1.3)
M_DOCK = pbr("Dock", "wood_planks", 0.3, sat=1.2)
M_GRASS = pbr("Grass", "aerial_grass_rock", 0.12, sat=1.5, val=1.1)
M_WALL = pbr("WallTeal", "painted_plaster_wall", 0.5, tint="#3FB7C4", sat=0.4)
M_FLOOR = pbr("Floor", "wood_planks", 0.6, sat=1.2)
M_WATER = flat("Water", "#0F8FB8", rough=0.04); M_WATER.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.3
M_BRASS = flat("Brass", "#C9922B", rough=0.35, metal=0.55)
M_LEATHER = flat("Collar", "#8E2A18", rough=0.55)
M_INK = flat("Ink", "#13233F", rough=0.15)
M_PAPER = flat("Paper", "#F6EBD2", rough=0.7)
M_SIGN = flat("SignBoard", "#1C6E7A", rough=0.5)
M_SIGNTXT = flat("SignText", "#F7F1DE", rough=0.5)

# ---------------------------------------------------------------- assets
pines = imp("pines", 9.0, c=C_ENV, exclude=("Plane", "BushBare"), join=False)
tree_a = [o for o in pines if "SnowTree1_" in o.name or o.name.startswith("pines")]
pine_src = []
for o in pines:
    o.hide_render = True; o.hide_viewport = True
# group trunk+branches of each tree by their x position
import collections
grp = collections.defaultdict(list)
for o in pines:
    xs = [v.co.x for v in o.data.vertices]; grp[round(sum(xs) / len(xs))].append(o)
trees = []
for k, objs in grp.items():
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, object=objs[0]):
        if len(objs) > 1: bpy.ops.object.join()
    t = objs[0]; t.name = "PineSrc"
    pts = [v.co for v in t.data.vertices]; cx = sum(p.x for p in pts) / len(pts); cy = sum(p.y for p in pts) / len(pts)
    z0 = min(p.z for p in pts); t.data.transform(Matrix.Translation((-cx, -cy, -z0)))
    trees.append(t)
print("TREES", len(trees))
pine2 = imp("pine2", 10.0, c=C_ENV, exclude=("UCX",), maxv=25000); pine2.hide_render = True; pine2.hide_viewport = True
trees.append(pine2)

import random
random.seed(28)
def forest(cx, cy, n, rx, ry, avoid=None, c=C_ENV, smin=0.8, smax=1.4):
    for i in range(n):
        for _ in range(30):
            x = cx + random.uniform(-rx, rx); y = cy + random.uniform(-ry, ry)
            if avoid and avoid(x, y): continue
            break
        t = random.choice(trees); o = t.copy(); c.objects.link(o); o.hide_render = False; o.hide_viewport = False
        place(o, (x, y, 0), random.uniform(0, 360), random.uniform(smin, smax))

# ---------------------------------------------------------------- SET 1: bright snowy forest
g = plane("SnowGround", 120, 120, M_SNOW, (X1, 10, 0), c=C_ENV, uv=0.25)
forest(X1, 30, 45, 50, 14, avoid=lambda x, y: abs(x - X1) < 6 and y < 22, smin=0.7, smax=1.1)
forest(X1, 0, 24, 50, 10, avoid=lambda x, y: abs(x - X1) < 16, smin=0.7, smax=1.1)
log = imp("fallen", 4.2, axis=0, c=C_ENV)
place(log, (X1 + 0.3, 9.0, -0.12), 3, 1.0)


# ---------------------------------------------------------------- characters
hunter = char("benny", "Hunter", C_CHR, tint=("#7A3B1E", 0.55, 0.75, 0.12), loc=(X1, 0, 0), rz=180)
leo = char("leo", "Leo", C_CHR, tint=("#8A7A45", 0.55, 0.75, 0.15), loc=(X3, 0, 0), rz=0)
keeper = char("benny", "Keeper", C_CHR, tint=("#2E5E34", 0.55, 0.75, 0.12), loc=(X5, 0, 0))
father = char("benny", "Father", C_CHR, loc=(X9, 0, 0))

# helmet on Leo (Brodie, child of head)
helmet = imp("helmet", 0.33, axis=0, c=C_CHR, maxv=6000)
HELMET_TODO = True
helmet.data.materials.clear(); helmet.data.materials.append(flat("HelmetKhaki", "#6E7442", 0.45, 0.3))

# rifle for hunter (parented to chest bone, keyed in bone space)
rifle = imp("rifle", 1.12, axis=1, c=C_CHR)

# ---------------------------------------------------------------- bears
def bear(name, scale, loc, rz, c=C_CHR):
    ctrl, arm, acts, meshes = rigged("bear", name, c, scale, loc, rz)
    for m in meshes:
        for i, mat in enumerate(m.data.materials):
            if mat is None: continue
            if not mat.get("blackened"):
                bs = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if bs and bs.inputs["Base Color"].links:
                    src = bs.inputs["Base Color"].links[0].from_socket
                    hs = mat.node_tree.nodes.new("ShaderNodeHueSaturation")
                    hs.inputs["Saturation"].default_value = 0.6; hs.inputs["Value"].default_value = 0.30
                    mat.node_tree.links.new(src, hs.inputs["Color"]); mat.node_tree.links.new(hs.outputs[0], bs.inputs["Base Color"])
                    bs.inputs["Roughness"].default_value = 0.55
                mat["blackened"] = 1
    return ctrl, arm, acts

mother, mother_arm, MA = bear("Mother", 0.9, (X1 + 0.9, 9.9, 0), 95)
nla(mother_arm, [(MA["Lying_Breathing_01"], 1, 400)])
cub1, cub1_arm, CA1 = bear("Cub1", 0.2, (X1 - 0.25, 9.45, -0.45), 170)
nla(cub1_arm, [(CA1["Stand_Idle_01"], 1, 400)])

# ---------------------------------------------------------------- camera
camd = bpy.data.cameras.new("Cam"); camd.lens = 28; camd.sensor_width = 36; camd.clip_start = 0.05; camd.clip_end = 2000
cam = bpy.data.objects.new("Camera", camd); C_CAM.objects.link(cam); sc.camera = cam
tgt = empty("CamTarget", c=C_CAM)
tt = cam.constraints.new('TRACK_TO'); tt.target = tgt; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
CAMK = []
def ck(f, loc, look, lens=None):
    CAMK.append((f, loc, look, lens))

exec(open(os.path.join(os.path.dirname(__file__), "shots.py")).read())

for f, loc, look, lens in CAMK:
    cam.location = loc; cam.keyframe_insert("location", frame=f)
    tgt.location = look; tgt.keyframe_insert("location", frame=f)
    if lens: camd.lens = lens; camd.keyframe_insert("lens", frame=f)
for o in (cam, tgt):
    for fc in objcurves(o):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
if camd.animation_data:
    for l in camd.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_OK", OUT)
