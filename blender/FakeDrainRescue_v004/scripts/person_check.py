"""Person-on-screen scan: finds stretches longer than MAX_S seconds with no person visible.

A person counts when at least 2 of their sample points (head, neck, chest, pelvis, hands)
are inside the frame and the camera ray to them first hits that person's own meshes.
blender -b film.blend --python person_check.py -- out.json [step=2] [max_s=0.7]
"""
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; step = int(a[1]) if len(a) > 1 else 2; MAX_S = float(a[2]) if len(a) > 2 else 0.7
sc = bpy.context.scene
arms = [o for o in sc.objects if o.type == "ARMATURE"]
owner = {}
for ar in arms:
    for c in sc.objects:
        if c.parent == ar or any(m.type == "ARMATURE" and m.object == ar for m in getattr(c, "modifiers", [])):
            owner[c.name] = ar.name
    for c in sc.objects:   # props parented to the hat etc.
        if c.name.startswith(ar.name + "_") or c.name.startswith(ar.name + "."):
            owner.setdefault(c.name, ar.name)
BONES = ["head", "neck01", "spine02", "spine04", "wrist.L", "wrist.R"]
res = {}
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera; co = cam.matrix_world.translation
    vis = []
    for ar in arms:
        if ar.hide_render: continue
        n = 0
        for b in BONES:
            pb = ar.pose.bones.get(b)
            if not pb: continue
            p = ar.matrix_world @ ((pb.head + pb.tail) / 2)
            v = world_to_camera_view(sc, cam, p)
            if v.z <= 0 or not (0.02 < v.x < 0.98 and 0.02 < v.y < 0.98): continue
            d = p - co; L = d.length
            hit, loc, nor, idx, obj, mw = sc.ray_cast(dg, co, d.normalized(), distance=L + 0.3)
            if hit and owner.get(obj.name) == ar.name:
                n += 1
        if n >= 2: vis.append(ar.name)
    res[f] = vis
gaps = []; start = None
fs = sorted(res)
for f in fs + [None]:
    empty = f is not None and not res[f]
    if empty and start is None: start = f
    if not empty and start is not None:
        end = (f - 1) if f is not None else fs[-1]
        if (end - start + 1) / sc.render.fps > MAX_S: gaps.append((start, end))
        start = None
json.dump({"frames": res, "gaps": gaps}, open(out, "w"))
print("PERSON_GAPS", gaps)
