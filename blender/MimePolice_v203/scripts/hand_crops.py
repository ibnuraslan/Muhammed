"""Full-resolution hand crops (client rule: never ship a hand not seen at 1080x1920).
blender -b film.blend -t 4 --python hand_crops.py -- OUTDIR ACTOR f1 f2 ...   -> OUTDIR/hand_ACTOR_FFFF_S.png (both hands)"""
import bpy, sys, os
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]; out, key = a[0], a[1]; frames = [int(x) for x in a[2:]]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; cam = sc.camera
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 24; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.use_motion_blur = True; r.use_border = True; r.use_crop_to_border = True; r.image_settings.file_format = 'PNG'
rig = bpy.data.objects[key + '_Rig'] if (key + '_Rig') in bpy.data.objects else [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith(key)][0]
for f in frames:
    sc.frame_set(f)
    for S in ('Left', 'Right'):
        pb = rig.pose.bones['mixamorig:' + S + 'Hand']; p = rig.matrix_world @ ((pb.head + pb.tail) / 2)
        c = world_to_camera_view(sc, cam, p)
        if not (c.z > 0 and 0 < c.x < 1 and 0 < c.y < 1): continue
        hw, hh = 0.16, 0.09
        r.border_min_x, r.border_max_x = max(0, c.x - hw), min(1, c.x + hw)
        r.border_min_y, r.border_max_y = max(0, c.y - hh), min(1, c.y + hh)
        r.filepath = f'{out}/hand_{key}_{f:04d}_{S[0]}.png'; bpy.ops.render.render(write_still=True); print('CROP', f, S, flush=True)
