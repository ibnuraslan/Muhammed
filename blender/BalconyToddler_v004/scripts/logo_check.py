"""Logo visibility per frame: all four corners in frame, facing the camera (<55 deg), corners + centre unoccluded,
width >= 12% of the frame. Prints the runs where it reads in full.
blender -b film.blend --python logo_check.py -- Logo_A,Logo_B [step=1]"""
import bpy, sys, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index("--") + 1:]; names = A[0].split(","); step = int(A[1]) if len(A) > 1 else 1
sc = bpy.context.scene; cam = sc.camera
for nm in names:
    o = bpy.data.objects[nm]
    loc = [Vector(c) for c in o.bound_box]
    xs = sorted(set(round(v.x, 5) for v in loc)); ys = sorted(set(round(v.y, 5) for v in loc))
    corners_l = [Vector((x, y, 0)) for x in (xs[0], xs[-1]) for y in (ys[0], ys[-1])]
    ok_frames = []
    for f in range(sc.frame_start, sc.frame_end + 1, step):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); C = cam.matrix_world.translation
        M = o.matrix_world; cw = [M @ c for c in corners_l]; ctr = sum(cw, Vector()) / 4
        n = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
        if math.degrees(n.angle(C - ctr)) > 55: continue
        vs = [world_to_camera_view(sc, cam, p) for p in cw]
        if not all(0.0 <= v.x <= 1.0 and 0.0 <= v.y <= 1.0 and v.z > 0 for v in vs): continue
        if max(v.x for v in vs) - min(v.x for v in vs) < 0.12: continue
        clear = True
        for p in cw + [ctr]:
            p2 = p + n * 0.01; d = p2 - C
            hit, L, nn, ii, ob, mm = sc.ray_cast(dg, C, d.normalized(), distance=d.length - 0.005)
            if hit: clear = False; break
        if clear: ok_frames.append(f)
    runs = []; 
    for f in ok_frames:
        if runs and f - runs[-1][1] <= step: runs[-1][1] = f
        else: runs.append([f, f])
    print("LOGO", nm, "frames", len(ok_frames) * step, "runs", [(a, b, round((b - a + 1) / 60, 2)) for a, b in runs])
