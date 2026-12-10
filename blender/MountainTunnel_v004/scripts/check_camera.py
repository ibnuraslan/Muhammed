"""Camera + people audit for the one-camera film.
blender -b --factory-startup film.blend --python check_camera.py -- out.json [step=1] [f0] [f1]

Per frame:
- CLEAR: nearest surface around the lens (26 rays, 5 m); INSIDE: the camera is inside a closed mesh (most rays hit
  back faces) or under the ground
- BLOCK: a surface less than 0.4 m in front of the lens inside the view (a lens blocker)
- PEOPLE: for each character, body samples that are in frame AND seen by the camera (ray test, so walls and rock
  occlude); a person counts when >= 4 samples are seen and the seen part spans >= 60 px (of 1920) on screen
- FLASH: frames where the white flash card is >= 0.5 opaque count as frames without a person
Summary: worst clearance, inside/blocked frames, and the longest run of frames without a person (limit 42 = 0.7 s).
"""
import bpy, sys, json, math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene
F0 = int(a[2]) if len(a) > 2 else sc.frame_start
F1 = int(a[3]) if len(a) > 3 else sc.frame_end
cam = sc.camera
RIGS = ["Man", "Wife", "V1", "V2", "V3"]
fl = bpy.data.objects.get("FlashCard")
fac_fc = None
if fl:
    fl.hide_viewport = True
    mt = fl.data.materials[0].node_tree
    ad = mt.animation_data
    if ad and ad.action:
        for layer in ad.action.layers:
            for st in layer.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        fac_fc = fc
# flash card keys are on the material node tree; viewport hide only removes it from ray casts.
# Boolean cutters and other render-hidden helpers must not block the rays either.
def _animated_hide(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return False
    for layer in ad.action.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                if any("hide" in fc.data_path for fc in cb.fcurves):
                    return True
    return False
for o in bpy.data.objects:
    if o.hide_render and not _animated_hide(o):
        o.hide_viewport = True
dirs = []
for x in (-1, 0, 1):
    for y in (-1, 0, 1):
        for z in (-1, 0, 1):
            if (x, y, z) != (0, 0, 0):
                dirs.append(V((x, y, z)).normalized())
SAMPLES = {}
dg = bpy.context.evaluated_depsgraph_get()
def body_of(n):
    return bpy.data.objects[n + ".body"]
for n in RIGS:
    me = body_of(n).data
    k = max(1, len(me.vertices) // 160)
    SAMPLES[n] = list(range(0, len(me.vertices), k))
W, H = sc.render.resolution_x, sc.render.resolution_y
rows = []
for f in range(F0, F1 + 1, STEP):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    c = cam.matrix_world.translation.copy()
    fwd = cam.matrix_world.to_3x3() @ V((0, 0, -1))
    # clearance / inside
    clear = 5.0; back = 0; hits = 0
    for d in dirs:
        hit, loc, nrm, idx, ob, mat = sc.ray_cast(dg, c, d, distance=5.0)
        if hit:
            hits += 1
            dist = (loc - c).length
            clear = min(clear, dist)
            if nrm.dot(d) > 0:
                back += 1
    hit_up, _, nu, _, _, _ = sc.ray_cast(dg, c, V((0, 0, 1)), distance=1000.0)
    inside = back >= 6 or (hit_up and nu.z > 0 and c.z < 0.05)
    # lens blockers: a 5x5 grid of view rays, 0.4 m
    block = 0
    for i in range(5):
        for j in range(5):
            pt = cam.matrix_world @ V(((i - 2) * 0.004, (j - 2) * 0.007, -0.02))
            d = (pt - c).normalized()
            hit, loc, nrm, idx, ob, mat = sc.ray_cast(dg, c + d * 0.021, d, distance=0.4)
            if hit:
                block += 1
    # people
    people = {}
    for n in RIGS:
        bo = body_of(n).evaluated_get(dg)
        me = bo.to_mesh()
        M = bo.matrix_world
        seen = []
        rig = bpy.data.objects[n]
        for vi in SAMPLES[n]:
            if vi >= len(me.vertices):
                continue
            p = M @ me.vertices[vi].co
            q = world_to_camera_view(sc, cam, p)
            if q.z <= 0.05 or not (0.0 <= q.x <= 1.0 and 0.0 <= q.y <= 1.0):
                continue
            d = p - c; L = d.length
            if L > 400:
                continue
            hit, loc, nrm, idx, ob, mat = sc.ray_cast(dg, c, d.normalized(), distance=L + 0.05)
            if hit and ob is not None and (ob.original == body_of(n) or ob.original.parent == rig) and (loc - c).length > L - 0.12:
                seen.append(q)
            elif not hit:
                seen.append(q)
        bo.to_mesh_clear()
        if len(seen) >= 4:
            ys = [q.y * H for q in seen]; xs = [q.x * W for q in seen]
            span = max(max(ys) - min(ys), max(xs) - min(xs))
            if span >= 60:
                people[n] = round(span)
    alpha = fac_fc.evaluate(f) if fac_fc else 0.0
    rows.append(dict(f=f, clear=round(clear, 3), inside=bool(inside), block=block, people=people, flash=round(alpha, 2),
                     cam=[round(x, 2) for x in c]))
    if f % 50 == 0:
        print("CHK", f, rows[-1], flush=True)

# summary
def has_person(r):
    return bool(r["people"]) and r["flash"] < 0.5
runs = []; cur = None
for r in rows:
    if not has_person(r):
        cur = cur or [r["f"], r["f"]]; cur[1] = r["f"]
    else:
        if cur: runs.append(cur); cur = None
if cur: runs.append(cur)
runs = [(a_, b_, b_ - a_ + STEP) for a_, b_ in runs]
worst = max(runs, key=lambda r: r[2]) if runs else None
summ = dict(frames=len(rows), step=STEP,
            min_clear=min((r["clear"], r["f"]) for r in rows),
            inside=[r["f"] for r in rows if r["inside"]],
            blocked=[r["f"] for r in rows if r["block"]],
            no_person_runs=[r for r in runs if r[2] > 12],
            worst_no_person=worst)
json.dump(dict(summary=summ, rows=rows), open(OUT, "w"))
print("SUMMARY", json.dumps(summ))
