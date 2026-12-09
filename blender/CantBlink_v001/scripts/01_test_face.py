import bpy, sys, math, os
sys.path.insert(0, os.path.dirname(__file__))
import charlib as C
from mathutils import Vector
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
rig, objs = C.build("Girl")
C.eye_fix(objs)
sc = bpy.context.scene
for f, up, br in ((1, 0.0, 0), (2, 0.55, 0), (3, 0.55, 6), (4, 1.0, 0), (5, 0.0, 8)):
    C.lids(rig, f, up); C.brows(rig, f, br)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
head = rig.matrix_world @ rig.data.bones['head'].head_local
eye = rig.matrix_world @ rig.data.bones['eye.L'].head_local
tgt = (eye + rig.matrix_world @ rig.data.bones['eye.R'].head_local) / 2
cam.location = tgt + Vector((0.0, -0.42, 0.01))
cam.rotation_euler = (math.radians(90), 0, 0)
L = bpy.data.objects.new("Key", bpy.data.lights.new("Key", 'AREA')); sc.collection.objects.link(L)
L.data.energy = 60; L.data.size = 0.6; L.location = tgt + Vector((-0.5, -0.8, 0.4)); 
L.rotation_euler = (Vector((0,0,0)) ).to_track_quat('Z','Y').to_euler()
d = (tgt - L.location); L.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.3, 0.6, 0.8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True
sc.render.resolution_x = 540; sc.render.resolution_y = 960
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
out = sys.argv[-1]
for f in range(1, 6):
    sc.frame_set(f); sc.render.filepath = out + "_%d.png" % f; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=out + ".blend")
