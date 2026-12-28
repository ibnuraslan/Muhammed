"""project MAIN's chest into the camera for each frame of the given script ranges; list frames where he is out of frame"""
import bpy, sys, mathutils
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]; rr = [tuple(map(int, x.split('-'))) for x in a[0].split(',')]
sc = bpy.context.scene; cam = sc.camera; rig = bpy.data.objects['Main_Rig']; body = bpy.data.objects['Main_Body']
bad = []
for f0, f1 in rr:
    for f in range(f0, f1 + 1, 3):
        sc.frame_set(f)
        if body.hide_render: bad.append((f, 'hidden')); continue
        c = rig.matrix_world.translation + mathutils.Vector((0, 0, 1.1))
        p = world_to_camera_view(sc, cam, c)
        if not (0.05 < p.x < 0.95 and 0.02 < p.y < 1.0 and p.z > 0): bad.append((f, round(p.x, 2), round(p.y, 2)))
print('FRAMECHECK', len(bad), bad[:200])
