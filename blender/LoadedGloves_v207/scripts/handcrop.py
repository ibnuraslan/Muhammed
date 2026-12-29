"""full-res crops round a bone: blender -b X.blend --python handcrop.py -- OUTDIR 'frame:Rig:Bone' ..."""
import bpy, sys, os
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--')+1:]; out = a[0]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = False
r.use_motion_blur = False; r.use_border = True; r.use_crop_to_border = True; r.use_compositing = False
r.image_settings.file_format = 'JPEG'
for spec in a[1:]:
    f, rig, bone = spec.split('|'); f = int(f); sc.frame_set(f)
    o = bpy.data.objects[rig]; pb = o.pose.bones[bone]; p = o.matrix_world @ (pb.head + (pb.tail - pb.head) * 2.0)
    c = world_to_camera_view(sc, sc.camera, p)
    w, h = 0.46, 0.26
    r.border_min_x, r.border_max_x = max(0, c.x - w / 2), min(1, c.x + w / 2)
    r.border_min_y, r.border_max_y = max(0, c.y - h / 2), min(1, c.y + h / 2)
    if r.border_max_x - r.border_min_x < 0.05 or r.border_max_y - r.border_min_y < 0.03: print('OFFFRAME', f, bone, c[:]); continue
    r.filepath = f'{out}/{f}_{bone.split(":")[-1]}.jpg'; bpy.ops.render.render(write_still=True)
    print('CROP', f, bone, round(c.x, 2), round(c.y, 2))
