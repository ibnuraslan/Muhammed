"""Camera clearance check: no camera inside/through geometry.  blender -b film.blend --python camcheck.py -- [step]
Flags CROSS (the path between consecutive frames passes through a surface) and NEAR (geometry closer than 6 cm)."""
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
step = int(a[0]) if a else 1
sc = bpy.context.scene; cam = sc.camera
dirs = [Vector(d).normalized() for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(1,1,1),(-1,-1,1),(1,-1,-1),(-1,1,-1)]]
bad = []
prev = None
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    p = cam.matrix_world.translation.copy()
    if prev is not None:
        d = p - prev; L = d.length
        if L > 1e-4:
            hit, loc, nrm, idx, ob, M = sc.ray_cast(dg, prev, d.normalized(), distance=L)
            if hit:
                bad.append((f, "CROSS", ob.name))
    for d in dirs:
        hit, loc, nrm, idx, ob, M = sc.ray_cast(dg, p, d, distance=0.06)
        if hit:
            bad.append((f, "NEAR", ob.name)); break
    prev = p
for b in bad:
    print("CAMBAD", *b)
print("CAMCHECK_DONE bad=%d" % len(bad))
