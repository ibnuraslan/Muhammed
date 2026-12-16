# prep_char.py -- import a Tripo cast GLB, normalise (feet at z=0, height H), decimate, save; render ortho front/side.
# blender -b --factory-startup --python prep_char.py -- in.glb out.blend HEIGHT RATIO imgprefix
import bpy, sys, math, mathutils
a = sys.argv[sys.argv.index("--")+1:]
src, out, H, ratio, img = a[0], a[1], float(a[2]), float(a[3]), a[4]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
me = [o for o in bpy.data.objects if o.type == 'MESH'][0]
for o in list(bpy.data.objects):
    if o != me: bpy.data.objects.remove(o)
me.parent = None
bpy.context.view_layer.objects.active = me; me.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
dm = me.modifiers.new("dec", 'DECIMATE'); dm.ratio = ratio
bpy.ops.object.modifier_apply(modifier="dec")
vs = [v.co for v in me.data.vertices]
zmin = min(v.z for v in vs); zmax = max(v.z for v in vs)
s = H / (zmax - zmin)
cx = sum(v.x for v in vs)/len(vs); cy = sum(v.y for v in vs)/len(vs)
me.location = (-cx*s, -cy*s, -zmin*s); me.scale = (s, s, s)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me.name = "Body"
print("VERTS", len(me.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=out)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE' if False else 'CYCLES'
sc.cycles.samples = 8; sc.render.resolution_x = 600; sc.render.resolution_y = 1000
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
cam = bpy.data.cameras.new("c"); cam.type = 'ORTHO'; cam.ortho_scale = H*1.1
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
for nm, loc, rot in (("px", (5, 0, H/2), (90, 0, 90)), ("nx", (-5, 0, H/2), (90, 0, -90)), ("ny", (0, -5, H/2), (90, 0, 0)), ("py", (0, 5, H/2), (90, 0, 180))):
    co.location = loc; co.rotation_euler = [math.radians(r) for r in rot]
    sc.render.filepath = img + nm + ".png"; bpy.ops.render.render(write_still=True)
