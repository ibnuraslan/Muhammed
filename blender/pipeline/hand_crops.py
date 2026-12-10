"""Close-up crops of hands at FULL 1080x1920 resolution (border render, cheap): the hand check the client asks for.

blender -b film.blend --python blender/pipeline/hand_crops.py -- OUT_DIR "Char:Side:f1,f2,..;Char:Side:f..." [size=420] [spp=16]

Each crop is a size x size pixel window of the real 1080x1920 frame centred on the hand (wrist-to-fingertip midpoint),
saved as OUT_DIR/<Char>_<Side>_<frame>.png. Crops whose hand is outside the frame are skipped (reported).
"""
import bpy, sys, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; JOBS = a[1]; SZ = int(a[2]) if len(a) > 2 else 420; SPP = int(a[3]) if len(a) > 3 else 16
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = SPP
r.use_border = True; r.use_crop_to_border = True
r.image_settings.file_format = 'PNG'
W, H = 1080, 1920
for job in JOBS.split(";"):
    ch, side, frames = job.split(":")
    arm = bpy.data.objects[ch]
    for f in [int(x) for x in frames.split(",")]:
        sc.frame_set(f)
        wr = arm.matrix_world @ arm.pose.bones["wrist." + side].head
        tip = arm.matrix_world @ arm.pose.bones["finger3-3." + side].tail
        c = (wr + tip) / 2
        v = world_to_camera_view(sc, sc.camera, c)
        if not (0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0):
            print("CROP skip (off frame)", ch, side, f, tuple(round(x, 2) for x in v)); continue
        # scale the window with the hand's on-screen size (at least SZ px)
        v2 = world_to_camera_view(sc, sc.camera, tip); v1 = world_to_camera_view(sc, sc.camera, wr)
        span = max(abs(v2.x - v1.x) * W, abs(v2.y - v1.y) * H)
        sz = max(SZ, int(span * 2.6))
        cx, cy = v.x * W, v.y * H
        x0 = max(0, min(W - sz, cx - sz / 2)); y0 = max(0, min(H - sz, cy - sz / 2))
        r.border_min_x, r.border_max_x = x0 / W, min(1.0, (x0 + sz) / W)
        r.border_min_y, r.border_max_y = y0 / H, min(1.0, (y0 + sz) / H)
        r.filepath = os.path.join(OUT, "%s_%s_%04d.png" % (ch, side, f))
        bpy.ops.render.render(write_still=True)
        print("CROP", ch, side, f, "window %dpx at (%d,%d)" % (sz, cx, cy), flush=True)
