"""Full-resolution (1080x1920) film-camera renders of the hand frames, then crops around each visible hand.
blender -b film.blend --python hand_crops.py -- <out_dir> f1,f2,...  (crops written as crop_<frame>_<rig>_<side>.jpg)"""
import bpy, sys, os
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; frames = [int(x) for x in a[1].split(",")]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 16; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
r.image_settings.file_format = 'PNG'
RIGS = [bpy.data.objects[n] for n in ("Mark", "Wife", "Daughter", "Bro")]
for f in frames:
    sc.frame_set(f); p = os.path.join(out, "full_%04d.png" % f); r.filepath = p
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(p)
    W, H = img.size
    import numpy as np
    px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]
    for rig in RIGS:
        for s in "LR":
            w = rig.matrix_world @ rig.pose.bones["wrist." + s].tail
            c = world_to_camera_view(sc, sc.camera, w)
            if not (0 < c.x < 1 and 0 < c.y < 1 and c.z > 0): continue
            x, y = int(c.x * W), int((1 - c.y) * H)
            half = max(90, min(380, int(110 / max(c.z, 0.15))))
            x0, x1, y0, y1 = max(0, x - half), min(W, x + half), max(0, y - half), min(H, y + half)
            crop = px[y0:y1, x0:x1]
            ci = bpy.data.images.new("c", x1 - x0, y1 - y0); ci.pixels = crop[::-1].ravel()
            ci.filepath_raw = os.path.join(out, "crop_%04d_%s_%s.png" % (f, rig.name, s)); ci.file_format = 'PNG'; ci.save()
            bpy.data.images.remove(ci)
    bpy.data.images.remove(img)
print("CROPS done")
