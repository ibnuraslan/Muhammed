"""Framing report: where each character's head and pelvis land in the camera view (0..1), every N frames.
blender -b FILM.blend --python framing.py -- STEP [START END]"""
import bpy, sys
from bpy_extras.object_utils import world_to_camera_view as w2c
a = sys.argv[sys.argv.index("--") + 1:]
step = int(a[0]); sc = bpy.context.scene
f0, f1 = (int(a[1]), int(a[2])) if len(a) > 2 else (sc.frame_start, sc.frame_end)
rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); out = []
    for r in rigs:
        body = [c for c in r.children if c.type == 'MESH']
        if body and body[0].hide_render: continue
        h = w2c(sc, sc.camera, r.matrix_world @ r.pose.bones["head"].tail)
        p = w2c(sc, sc.camera, r.matrix_world @ r.pose.bones["pelvis"].head)
        tag = r.name.split("_")[0][:5]
        inf = 0 <= h.x <= 1 and 0 <= h.y <= 1 and h.z > 0
        out.append("%s head(%.2f,%.2f)%s pel(%.2f,%.2f)" % (tag, h.x, h.y, "" if inf else "OUT", p.x, p.y))
    print("FR", f, "%.2fs" % ((f - 1) / 60), " | ".join(out))
