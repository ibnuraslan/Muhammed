"""C26 checks for the hand-built cast rigs (the pipeline's limb_check/clip_scan expect MPFB bone names).
blender -b FILM.blend --python cast_check.py -- out.json [step=4]
Per sampled frame:
  ARMBODY  points along upperarm/forearm/hand bone axes inside the OWN torso/head or inside the OTHER character (2 cm deep)
  ARMARM   points of the left arm axis inside the right arm region of the same body (and vice versa): crossed arms
  ARMBACK  wrist > 15 cm behind the shoulder plane
  HANDPROP hand/forearm axis points inside bench / microscope / printer meshes (1 cm deep)
  CAMIN    the camera inside, or closer than 3 cm to, any visible mesh surface (object within 1.5 m), and < 15 cm to a body
"""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; step = int(a[1]) if len(a) > 1 else 4
sc = bpy.context.scene; cam = sc.camera
CH = [("Mia", bpy.data.objects.get("Mia_Rig"), bpy.data.objects.get("Mia_Body")),
      ("Adam", bpy.data.objects.get("Adam_Rig"), bpy.data.objects.get("Adam_Body"))]
CH = [c for c in CH if c[1] and c[2]]
TORSO = ("spine", "hips", "neck", "head", "pelvis")
def groups(body):
    gi = {g.index: g.name for g in body.vertex_groups}
    dom = {}
    for v in body.data.vertices:
        if v.groups:
            g = max(v.groups, key=lambda x: x.weight); dom[v.index] = gi.get(g.group, "")
    return dom
DOM = {n: groups(b) for n, r, b in CH}
def bvh_of(ob, keep=None):
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
    M = ob.matrix_world
    vs = [M @ v.co for v in me.vertices]
    if keep is None:
        polys = [tuple(p.vertices) for p in me.polygons]
    else:
        polys = [tuple(p.vertices) for p in me.polygons if all(keep(i) for i in p.vertices)]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(vs, polys) if polys else None
def inside(t, p, depth):
    if t is None: return False
    hit = t.find_nearest(p, 0.3)
    if hit[0] is None: return False
    loc, nor, _, dist = hit
    return (p - loc).dot(nor) < 0 and dist > depth
def axis_pts(rig, bone, n=5):
    pb = rig.pose.bones.get(bone)
    if not pb: return []
    h = rig.matrix_world @ pb.head; t = rig.matrix_world @ pb.tail
    return [h.lerp(t, (i + 0.5) / n) for i in range(n)]
PROPS = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.parent and o.parent.name in ("Bench", "Microscope", "Printer")]
res = {"frames": {}, "summary": {}}
tot = {}
F0 = int(a[2]) if len(a) > 2 else sc.frame_start; F1 = int(a[3]) if len(a) > 3 else sc.frame_end
for f in range(F0, F1 + 1, step):
    sc.frame_set(f)
    fl = []
    torso_t = {}; arm_t = {}; full_t = {}
    for n, r, b in CH:
        d = DOM[n]
        torso_t[n] = bvh_of(b, lambda i, d=d: d.get(i, "").startswith(TORSO))
        full_t[n] = bvh_of(b)
        for s in ("L", "R"):
            arm_t[(n, s)] = bvh_of(b, lambda i, d=d, s=s: d.get(i, "").endswith("." + s) and d.get(i, "").startswith(("upperarm", "forearm", "hand")))
    for n, r, b in CH:
        for s in ("L", "R"):
            pts = []
            for bn in ("upperarm." + s, "forearm." + s, "hand." + s):
                pts += axis_pts(r, bn)
            o = "R" if s == "L" else "L"
            for p in pts[2:]:
                if inside(torso_t[n], p, 0.02): fl.append(f"ARMBODY {n}.{s} own torso")
                for m, _, _ in CH:
                    if m != n and inside(full_t[m], p, 0.02): fl.append(f"ARMBODY {n}.{s} in {m}")
                if inside(arm_t[(n, o)], p, 0.02): fl.append(f"ARMARM {n}.{s}")
            hand = axis_pts(r, "hand." + s) + axis_pts(r, "forearm." + s)
            for pr in PROPS:
                t = bvh_of(pr)
                for p in hand:
                    if inside(t, p, 0.01): fl.append(f"HANDPROP {n}.{s} {pr.parent.name}"); break
            sh = r.matrix_world @ r.pose.bones["upperarm." + s].head
            wr = r.matrix_world @ r.pose.bones["hand." + s].head
            fwd = (r.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
            # characters face +Y in the world: the 'front' is +Y
            if (wr - sh).y < -0.15: fl.append(f"ARMBACK {n}.{s}")
    cp = cam.matrix_world.translation
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render: continue
        if (o.matrix_world.translation - cp).length > 3.0 and o.name not in ("Mia_Body", "Adam_Body"): continue
        t = bvh_of(o)
        if t is None: continue
        hit = t.find_nearest(cp, 0.2)
        if hit[0] is not None:
            lim = 0.15 if o.name in ("Mia_Body", "Adam_Body") else min(0.03, cam.data.clip_start * 20)
            if hit[3] < lim or (cp - hit[0]).dot(hit[1]) < 0 and hit[3] < 0.05:
                fl.append(f"CAMIN {o.name} {hit[3]:.3f}")
    if fl:
        res["frames"][f] = sorted(set(fl))
        for k in set(x.split(" ")[0] + " " + x.split(" ")[1] for x in fl):
            tot[k] = tot.get(k, 0) + 1
    print("CHK", f, len(fl), flush=True)
res["summary"] = tot
json.dump(res, open(out, "w"), indent=1)
print("CAST_CHECK_DONE", tot)
