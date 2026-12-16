# posetest.py -- pose a rigged cast char (arms forward/bent, head turn, knee bend) and render front + 3/4.
import bpy, sys, math
a = sys.argv[sys.argv.index("--")+1:]; img = a[0]
ao = bpy.data.objects["Rig"]; pb = ao.pose.bones
def R(n, x=0, y=0, z=0):
    b = pb[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
R("upperarmL", 50, 0, 0); R("forearmL", 70, 0, 0); R("upperarmR", 20, 0, -10); R("forearmR", 40); R("head", 0, 0, 25)
R("thighL", 30); R("shinL", -50); R("spine1", 10)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16
sc.render.resolution_x = 700; sc.render.resolution_y = 1000
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 2.5
cam = bpy.data.cameras.new("c"); cam.lens = 50; co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
tr = co.constraints.new('TRACK_TO'); e = bpy.data.objects.new("t", None); sc.collection.objects.link(e); e.location = (0, 0, 1.0); tr.target = e
for nm, loc in (("f", (0, -4.5, 1.1)), ("q", (3.2, -3.2, 1.3))):
    co.location = loc; sc.render.filepath = img + nm + ".png"; bpy.ops.render.render(write_still=True)
