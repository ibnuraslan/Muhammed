"""Lens clearance: every 2nd frame, cast rays from the camera in 14 directions; flag frames where a surface is
closer than 4 cm (camera brushing or inside geometry) or where the view ray hits something within 8 cm (lens blocker)."""
import bpy, sys
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera
dirs = [Vector(d).normalized() for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(1,1,1),(-1,-1,1),(1,-1,-1),(-1,1,-1),(1,-1,1),(-1,1,1),(1,1,-1),(-1,-1,-1)]]
bad = []
for f in range(sc.frame_start, sc.frame_end + 1, 2):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); p = cam.matrix_world.translation
    view = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    near = 9.0; who = ""
    for d in dirs:
        ok, loc, n, i, ob, m = sc.ray_cast(dg, p, d, distance=0.2)
        if ok and (loc - p).length < near: near = (loc - p).length; who = ob.name
    ok, loc, n, i, ob, m = sc.ray_cast(dg, p, view, distance=0.3)
    front = (loc - p).length if ok else 9.0
    if near < 0.04 or front < 0.08:
        bad.append((f, round(near, 3), who, round(front, 3), ob.name if ok else ""))
for b in bad: print("LENS", *b)
print("LENS_DONE", len(bad))
