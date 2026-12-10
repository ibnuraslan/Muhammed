"""Close-up crops of hand contacts from the FILM camera at full resolution.
Each crop is a 360x640 window of the 1080x1920 frame, centred on the hand (render border,
cropped), 24 samples. Used for the FINGER SCAN visual check.
blender -b film.blend --python hand_crops.py -- out_dir CHAR:SIDE:F0:F1:STEP [...]
"""
import bpy, sys, os
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 24; r.use_border = True; r.use_crop_to_border = True
r.image_settings.file_format = "JPEG"; r.use_stamp = False
W, H = 360 / 1080, 640 / 1920
for spec in a[1:]:
    ch, side, f0, f1, st = spec.split(":")
    ar = bpy.data.objects[ch]
    for f in range(int(f0), int(f1) + 1, int(st)):
        sc.frame_set(f)
        p = ar.matrix_world @ ar.pose.bones[f"finger3-2.{side}"].head
        v = world_to_camera_view(sc, sc.camera, p)
        if v.z <= 0 or not (0 <= v.x <= 1 and 0 <= v.y <= 1):
            print("OFFSCREEN", ch, side, f); continue
        x0 = min(max(v.x - W / 2, 0), 1 - W); y0 = min(max(v.y - H / 2, 0), 1 - H)
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x0 + W, y0, y0 + H
        r.filepath = os.path.join(out, f"{ch}_{side}_{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
print("CROPS done")
