"""pose sheet for a rig: blender -b rig.blend --python rig_test.py -- PREFIX out.jpg"""
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]; P, OUT = a
rig = bpy.data.objects[P + '_Rig']; body = bpy.data.objects[P + '_Body']
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.render.resolution_x = 400; sc.render.resolution_y = 560
sc.cycles.use_denoising = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 3; sun.rotation_euler = (0.6, 0.3, 1.2); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
T = {}
for s, S in (('R', 'Right'), ('L', 'Left')):
    t = bpy.data.objects.new('IK_' + s, None); sc.collection.objects.link(t); pl = bpy.data.objects.new('Pole_' + s, None); sc.collection.objects.link(pl)
    c = rig.pose.bones['mixamorig:' + S + 'ForeArm'].constraints.new('IK'); c.target = t; c.pole_target = pl; c.chain_count = 2; c.pole_angle = 0
    T[s] = (t, pl)
POSES = {
 'rest': None,
 'guard': {'L': ((0.25, 0.12, 1.45), (-0.3, 0.6, 0.9)), 'R': ((0.22, -0.12, 1.42), (-0.3, -0.6, 0.9))},
 'jabL': {'L': ((0.62, 0.08, 1.45), (0.0, 0.7, 1.0)), 'R': ((0.22, -0.12, 1.42), (-0.3, -0.6, 0.9))},
 'raise': {'L': ((0.05, 0.25, 2.05), (-0.4, 0.8, 1.6)), 'R': ((0.05, -0.25, 2.05), (-0.4, -0.8, 1.6))},
}
import os
ims = []
for k, (name, p) in enumerate(POSES.items()):
    for s in ('L', 'R'):
        c = rig.pose.bones['mixamorig:' + ('Left' if s == 'L' else 'Right') + 'ForeArm'].constraints['IK']
        if p is None: c.influence = 0
        else:
            c.influence = 1; T[s][0].location = p[s][0]; T[s][1].location = p[s][1]
    bpy.context.view_layer.update()
    for j, d in enumerate((Vector((1, 0, 0)), Vector((0.6, 0.8, 0)))):
        cam.location = Vector((0, 0, 1.2)) + d * 4.8; cam.rotation_euler = (Vector((0, 0, 1.1)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        f = f'/tmp/claude-0/s/403951544488/scratchpad/work/_rt_{k}_{j}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); ims.append(f)
print('IMS', ' '.join(ims))
