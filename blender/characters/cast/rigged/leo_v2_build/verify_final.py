import bpy, math, numpy as np
from mathutils import Vector
sc = bpy.context.scene
arm = bpy.data.objects['Leo_Rig']; lo = bpy.data.objects['Leo_Body']
dg = bpy.context.evaluated_depsgraph_get(); e = lo.evaluated_get(dg); m = e.to_mesh()
c = np.array([lo.matrix_world @ v.co for v in m.vertices]); e.to_mesh_clear()
print('VERIFY height m', round(c[:, 2].max() - c[:, 2].min(), 3), 'objects', sorted(o.name for o in bpy.data.objects))
print('VERIFY keys', [k.name for k in lo.data.shape_keys.key_blocks], 'mods', [x.type for x in lo.modifiers], 'cs bound', lo.modifiers['CorrectiveSmooth'].is_bind)
print('VERIFY images packed', [(i.name, bool(i.packed_file)) for i in bpy.data.images if i.size[0] > 0])
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.36, 0.7, 0.9, 1)
for loc, en in (((4, 1.5, 2.5), 600), ((3.5, -2.5, 1.6), 250)):
    l = bpy.data.lights.new('l', 'AREA'); l.size = 3; l.energy = en; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new('c'); cd.lens = 50; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (5.2, 0.6, 1.05); cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
pb = arm.pose.bones
from mathutils import Matrix
def rot(name, axis, deg):
    p = pb[name]; mm = p.matrix.copy(); h = mm.translation.copy()
    p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-h) @ mm; bpy.context.view_layer.update()
rot('Head', (0, 0, 1), 20); rot('L_Upperarm', (1, 0, 0), 50); rot('L_Forearm', (0, 1, 0), -70)
lo.data.shape_keys.key_blocks['smile'].value = 1; lo.data.shape_keys.key_blocks['vis_A'].value = 0.6
sc.render.filepath = '/tmp/leo_verify_final.png'; bpy.ops.render.render(write_still=True)
print('VERIFY rendered')
