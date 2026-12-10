"""PERSON CHECK: no stretch longer than MAX seconds without a person on screen (default 0.7 s).

blender -b film.blend --python blender/pipeline/person_check.py -- out.json [step=2] [max_s=0.7]

Per frame, every MPFB character contributes sample points (head, neck, chest, pelvis, both hands). A point counts when it
projects inside the frame and the first surface the camera ray meets is that character (water, splash rings and
alpha-card vegetation are looked through). A frame "has a person" when any character has a visible head, or at least
two visible body points. A frame "has a face" when a head point is visible. Reports the longest runs without a
person and without a face, in frames and seconds.
"""
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 2; MAXS = float(a[2]) if len(a) > 2 else 0.7
sc = bpy.context.scene; fps = sc.render.fps / sc.render.fps_base
SEE_THROUGH = ("Water", "Ripple", "pine_tree", "fir_tree", "fern", "grass", "twig")
chars = [o for o in bpy.data.objects if o.type == 'ARMATURE' and any(c.name.endswith(".body") for c in o.children)]
PTS = [("head", "head"), ("neck01", "head"), ("spine03", "body"), ("spine01", "body"), ("wrist.L", "body"), ("wrist.R", "body")]

def visible_point(dg, cam_pos, p, arm):
    d = p - cam_pos; dist = d.length; d.normalize(); origin = cam_pos.copy()
    for _ in range(8):
        hit, loc, nrm, idx, ob, M = sc.ray_cast(dg, origin, d, distance=dist - (origin - cam_pos).length + 0.05)
        if not hit: return True          # nothing in the way (the point is inside the body: reached it)
        if ob.parent == arm or ob == arm: return True
        if any(s in ob.name for s in SEE_THROUGH):
            origin = loc + d * 0.002; continue
        return (loc - p).length < 0.06   # hit something right at the point (skin/clothes of a neighbour) counts
    return False

rows = []
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera; cp = cam.matrix_world.translation
    who = []; face = []
    for arm in chars:
        body = next(c for c in arm.children if c.name.endswith(".body"))
        if body.hide_render: continue
        nb = 0; nh = 0
        for b, kind in PTS:
            p = arm.matrix_world @ arm.pose.bones[b].head
            v = world_to_camera_view(sc, cam, p)
            if not (0.0 <= v.x <= 1.0 and 0.0 <= v.y <= 1.0 and cam.data.clip_start < v.z < cam.data.clip_end): continue
            if visible_point(dg, cp, p, arm):
                nb += 1; nh += kind == "head"
        if nh or nb >= 2: who.append(arm.name)
        if nh: face.append(arm.name)
    rows.append(dict(f=f, who=who, face=face))

def runs(key):
    out = []; cur = None
    for r in rows:
        empty = not r[key]
        if empty and cur is None: cur = [r["f"], r["f"]]
        elif empty: cur[1] = r["f"]
        elif cur is not None: out.append(cur); cur = None
    if cur: out.append(cur)
    return [dict(f0=x, f1=y, seconds=round((y - x + STEP) / fps, 3)) for x, y in out]
np, nf = runs("who"), runs("face")
worst = max([r["seconds"] for r in np] + [0])
json.dump(dict(step=STEP, max_s=MAXS, no_person=np, no_face=nf, worst_no_person_s=worst, frames=rows), open(OUT, "w"), indent=0)
for r in np: print("PERSON gap f%d-%d %.2fs" % (r["f0"], r["f1"], r["seconds"]))
for r in nf: print("FACE gap f%d-%d %.2fs" % (r["f0"], r["f1"], r["seconds"]))
print("PERSONCHECK worst_no_person=%.2fs limit=%.2fs %s" % (worst, MAXS, "PASS" if worst <= MAXS else "FAIL"))
