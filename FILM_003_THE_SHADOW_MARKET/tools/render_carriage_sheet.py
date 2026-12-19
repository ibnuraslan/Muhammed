"""Turntable sheet for the carriage: night, wet street, warm street lamps.
blender -b -P FILM_003_THE_SHADOW_MARKET/tools/render_carriage_sheet.py -- [res%]"""
import math, os, sys, subprocess
import bpy
from mathutils import Vector

ROOT = os.getcwd()
pct = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else 100
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
src = os.path.join(ROOT, "FILM_003_THE_SHADOW_MARKET/03_Sets/props/carriage_final.blend")
with bpy.data.libraries.load(src, link=False) as (a, b):
    b.collections = ["Carriage"]
sc.collection.children.link(b.collections[0])

# world
w = bpy.data.worlds.new("night"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.018, 0.035, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

# wet cobble street
bpy.ops.mesh.primitive_plane_add(size=40)
g = bpy.context.object
m = bpy.data.materials.new("wet_street"); m.use_nodes = True; nt = m.node_tree
pb = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 5.0; vor.feature = "DISTANCE_TO_EDGE"
nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.02; ramp.color_ramp.elements[1].position = 0.08
ramp.color_ramp.elements[0].color = (0.006, 0.006, 0.008, 1); ramp.color_ramp.elements[1].color = (0.035, 0.03, 0.03, 1)
nt.links.new(vor.outputs["Distance"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], pb.inputs["Base Color"])
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6
r2 = nt.nodes.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position = 0.45; r2.color_ramp.elements[1].position = 0.55
r2.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1); r2.color_ramp.elements[1].color = (0.3, 0.3, 0.3, 1)
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs[0], r2.inputs[0]); nt.links.new(r2.outputs[0], pb.inputs["Roughness"])
bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.3
nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"]); nt.links.new(bmp.outputs[0], pb.inputs["Normal"])
g.data.materials.append(m)

# street lamps (warm) + cool moon rim
def lamp(loc, e=900, col=(1.0, 0.66, 0.32)):
    li = bpy.data.lights.new("street", "POINT"); li.energy = e; li.color = col; li.shadow_soft_size = 0.15
    o = bpy.data.objects.new("street", li); sc.collection.objects.link(o); o.location = loc
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=loc)
    gm = bpy.data.materials.new("lampglow"); gm.use_nodes = True
    gm.node_tree.nodes.clear(); em = gm.node_tree.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = 30
    out = gm.node_tree.nodes.new("ShaderNodeOutputMaterial"); gm.node_tree.links.new(em.outputs[0], out.inputs[0])
    bpy.context.object.data.materials.append(gm)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=loc[2], location=(loc[0], loc[1], loc[2] / 2))
lamp((1.5, 4.5, 4.2), 1100); lamp((-3.5, -1.0, 4.0), 700); lamp((3.0, -3.8, 4.2), 600)
fi = bpy.data.lights.new("fill", "AREA"); fi.energy = 250; fi.size = 6; fi.color = (0.5, 0.6, 0.9)
fo = bpy.data.objects.new("fill", fi); sc.collection.objects.link(fo); fo.location = (6, 2, 5); fo.rotation_euler = (math.radians(50), 0, math.radians(110))
mo = bpy.data.lights.new("moon", "SUN"); mo.energy = 0.6; mo.color = (0.55, 0.65, 1.0)
mob = bpy.data.objects.new("moon", mo); sc.collection.objects.link(mob); mob.rotation_euler = (math.radians(55), 0, math.radians(200))

sc.render.engine = "BLENDER_EEVEE"
ee = sc.eevee
for k, v in (("use_raytracing", True), ("taa_render_samples", 24), ("use_shadows", True), ("volumetric_tile_size", "4")):
    if hasattr(ee, k):
        setattr(ee, k, v)
if hasattr(ee, "ray_tracing_options"):
    ee.ray_tracing_options.resolution_scale = "1"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 1280, 900
sc.render.resolution_percentage = pct
sc.render.film_transparent = False

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
VIEWS = [("a_34front", (5.2, 5.8, 1.9), (0, 0.2, 1.05), 40),
         ("b_side", (8.4, 0.25, 1.4), (0, 0.25, 1.15), 42),
         ("c_34back", (-4.6, -6.2, 2.2), (0, -0.4, 1.0), 40),
         ("d_detail", (1.9, -2.6, 1.1), (0.35, -1.0, 0.95), 50)]
outdir = os.path.join(ROOT, "FILM_003_THE_SHADOW_MARKET/review/sets_final")
os.makedirs(outdir, exist_ok=True)
tmp = "/tmp/claude-0/s/815176734357/scratchpad/car"
os.makedirs(tmp, exist_ok=True)
files = []
for name, loc, tgt, lens in VIEWS:
    cam.location = loc; cam.data.lens = lens
    d = Vector(tgt) - Vector(loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{tmp}/{name}.png"
    bpy.ops.render.render(write_still=True)
    files.append(sc.render.filepath)
subprocess.run(["montage", *files, "-tile", "2x2", "-geometry", "+6+6", "-background", "#111",
                os.path.join(outdir, "carriage_sheet.png")], check=True)
print("SHEET DONE")
