"""Camera clearance audit: blender -b B.blend --python check_camera.py -- [step] [clear_m]
Every `step` frames, casts 26 rays from the camera; any surface (except the ground) nearer than `clear_m` is listed."""
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
step = int(a[0]) if a else 2; clear = float(a[1]) if len(a) > 1 else 0.25
sc = bpy.context.scene; cam = sc.camera
dirs = [Vector((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
bad = []
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); p = cam.matrix_world.translation.copy()
    for d in dirs:
        hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, p, d, distance=clear)
        if hit and ob and ob.name != "Ground" and not ob.name.startswith(("Dust_", "Chunk_", "SmokeCol_", "Tracer_", "MuzzleFlash")):
            bad.append((f, ob.name, round((loc - p).length, 3))); break
print("CAMCHECK frames", sc.frame_start, sc.frame_end, "step", step, "too close:", len(bad))
for b in bad: print("CAMNEAR", *b)
