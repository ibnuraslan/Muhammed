"""Close-up crops of hand contacts, exactly as the film camera sees them, at full resolution.
blender -b --factory-startup film.blend --python hand_crops.py -- OUT_DIR "f:rig:side,f:rig:side,..." [samples=24]

For each item the hand (wrist + 5 fingertips) is projected into the film camera; a render border (hand box + margin,
at least 240 px) is rendered at 1080x1920 and cropped, so the crop shows real pixels of the delivered frame.
Hands that are off screen are listed as OFFSCREEN (the client cannot see them). Prints CROP <file> or OFFSCREEN.
"""
import bpy, sys
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
ITEMS = [x.split(":") for x in a[1].split(",") if x]
S = int(a[2]) if len(a) > 2 else 24
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = S
r.image_settings.file_format = "JPEG"
r.use_border = True; r.use_crop_to_border = True
for f, n, s in ITEMS:
    f = int(f)
    sc.frame_set(f)
    rig = bpy.data.objects[n]; M = rig.matrix_world
    pts = [M @ rig.pose.bones["wrist." + s].head] + [M @ rig.pose.bones[f"finger{k}-3.{s}"].tail for k in range(1, 6)]
    q = [world_to_camera_view(sc, sc.camera, p) for p in pts]
    if all(v.z <= 0 or not (0 <= v.x <= 1 and 0 <= v.y <= 1) for v in q):
        print("OFFSCREEN", f, n, s, flush=True)
        continue
    xs = [min(1, max(0, v.x)) for v in q]; ys = [min(1, max(0, v.y)) for v in q]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    w = max(max(xs) - min(xs) + 0.10, 240 / 1080); h = max(max(ys) - min(ys) + 0.06, 240 / 1920)
    h = max(h, w * 1080 / 1920); w = max(w, h * 1920 / 1080 * 0.5625)
    r.border_min_x, r.border_max_x = max(0, cx - w / 2), min(1, cx + w / 2)
    r.border_min_y, r.border_max_y = max(0, cy - h / 2), min(1, cy + h / 2)
    r.filepath = f"{OUT}/crop_{f:04d}_{n}_{s}.jpg"
    bpy.ops.render.render(write_still=True)
    print("CROP", r.filepath, flush=True)
