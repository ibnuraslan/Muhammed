"""Longest stretch with no person on screen (rule: never more than 0.7 s), plus the white-flash and whip lengths.

blender -b film.blend --python person_check.py -- out.json

A person counts as on screen when at least 3 of their head / chest / pelvis / hand / knee points project inside the
frame, in front of the camera, and a ray from the camera to the point is not blocked by set geometry (so a figure
behind a wall does not count). Whip frames are camera frames looking more than 50 deg above the horizon.
"""
import bpy, sys, json, math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
OB = bpy.data.objects
CH = [o for o in OB if o.type == 'ARMATURE']
PTS = ["head", "spine01", "pelvis.L", "pelvis.R", "wrist.L", "wrist.R", "lowerleg01.L", "lowerleg01.R", "neck01"]
fps = sc.render.fps
rows = []
run = best = 0; best_end = None
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    cam = sc.camera
    dg = bpy.context.evaluated_depsgraph_get()
    cpos = cam.matrix_world.translation
    present = []
    for r in CH:
        body = OB[r.name + ".body"]
        if body.hide_render:
            continue
        n_in = 0
        for b in PTS:
            pb = r.pose.bones.get(b)
            if not pb:
                continue
            p = r.matrix_world @ pb.head
            c = world_to_camera_view(sc, cam, p)
            if c.z <= 0 or not (0.0 <= c.x <= 1.0 and 0.0 <= c.y <= 1.0):
                continue
            d = p - cpos
            hit, loc, nor, idx, ob, M = sc.ray_cast(dg, cpos, d.normalized(), distance=d.length - 0.35)
            if hit and ob is not None and ob.parent not in CH and not (ob.parent and ob.parent.type == 'ARMATURE'):
                continue
            n_in += 1
        if n_in >= 3:
            present.append(r.name)
    up = (cam.matrix_world.to_3x3().col[2] * -1).z
    whip = up > math.sin(math.radians(50))
    rows.append((f, present, round(sc.view_settings.exposure, 2), whip))
    if present:
        run = 0
    else:
        run += 1
        if run > best:
            best = run; best_end = f
runs_empty = []
s = None
for f, p, e, w in rows:
    if not p and s is None:
        s = f
    if p and s is not None:
        runs_empty.append((s, f - 1)); s = None
if s is not None:
    runs_empty.append((s, rows[-1][0]))
flash = []
s = None
base = min(r[2] for r in rows)
for f, p, e, w in rows:
    if e > base + 1.0 and s is None:
        s = f
    if e <= base + 1.0 and s is not None:
        flash.append((s, f - 1)); s = None
whips = []
s = None
for f, p, e, w in rows:
    if w and s is None:
        s = f
    if not w and s is not None:
        whips.append((s, f - 1)); s = None
res = dict(longest_no_person_frames=best, longest_no_person_s=round(best / fps, 3), ends_at=best_end,
           no_person_runs=[r for r in runs_empty if r[1] - r[0] + 1 >= 6],
           flashes=[(a, b, round((b - a + 1) / fps, 3)) for a, b in flash],
           whip_sky_runs=[(a, b, round((b - a + 1) / fps, 3)) for a, b in whips])
json.dump(res, open(out, "w"), indent=1)
print("PERSON_CHECK", json.dumps(res))
