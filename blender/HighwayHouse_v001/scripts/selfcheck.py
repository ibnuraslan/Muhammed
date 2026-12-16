"""Mesh self-intersection check (client fault: crossed forearms passing through each other).
blender -b film.blend --python selfcheck.py -- [step=1] [depth_cm=1.0] [frames=a-b]
For every visible character, every frame: vertices dominated by ForeArm/Hand bones (probes) are tested against
the surfaces of the torso (Hips/Spine*), neck/head, and the OTHER arm's forearm/hand. A probe deeper than depth_cm
under a target surface (nearest point + normal) is a hit. Prints SELFBAD lines and SELFCHECK_DONE bad=<frames>."""
import bpy, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
step = int(a[0]) if a else 1
depth = (float(a[1]) if len(a) > 1 else 1.0) / 100.0
sc = bpy.context.scene
f0, f1 = sc.frame_start, sc.frame_end
if len(a) > 2:
    f0, f1 = map(int, a[2].split("-"))
chars = []
for r in bpy.data.objects:
    if r.type != "ARMATURE" or "mixamorig:Hips" not in r.data.bones:
        continue
    body = [c for c in r.children if c.type == "MESH"][0]
    gi = {g.index: g.name.replace("mixamorig:", "") for g in body.vertex_groups}
    cls = np.full(len(body.data.vertices), -1, np.int8)
    # 0 torso, 1 head/neck, 2 L forearm/hand, 3 R forearm/hand
    for v in body.data.vertices:
        if not v.groups:
            continue
        g = max(v.groups, key=lambda x: x.weight); n = gi.get(g.group, "")
        if n in ("Hips", "Spine", "Spine1", "Spine2"):
            cls[v.index] = 0
        elif n in ("Neck", "Head"):
            cls[v.index] = 1
        elif n in ("LeftForeArm", "LeftHand"):
            cls[v.index] = 2
        elif n in ("RightForeArm", "RightHand"):
            cls[v.index] = 3
    polys = [tuple(p.vertices) for p in body.data.polygons]
    sub = {}
    for k in (0, 1, 2, 3):
        pk = [p for p in polys if all(cls[i] == k for i in p)]
        vids = sorted({i for p in pk for i in p})
        remap = {v: j for j, v in enumerate(vids)}
        sub[k] = (np.array(vids, np.int64), [tuple(remap[i] for i in p) for p in pk])
    chars.append((r, body, cls, sub))
print("SELFCHECK chars", [c[0].name for c in chars])
bad_frames = set()
for f in range(f0, f1 + 1, step):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for r, body, cls, sub in chars:
        if body.hide_render:
            continue
        ev = body.evaluated_get(dg)
        me = ev.to_mesh()
        N = len(me.vertices)
        co = np.empty(N * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(N, 3)
        ev.to_mesh_clear()
        M = np.array(body.matrix_world)
        cw = co @ M[:3, :3].T + M[:3, 3]
        trees = {k: BVHTree.FromPolygons(cw[vids].tolist(), pk) for k, (vids, pk) in sub.items() if pk}
        # inside test along bone axes (mesh normals of the scanned bodies are not reliable near the armpits):
        # a probe is inside a target if it is closer to the target's bone axis than the nearest target surface point
        P = lambda n: r.matrix_world @ r.pose.bones["mixamorig:" + n].head
        T = lambda n: r.matrix_world @ r.pose.bones["mixamorig:" + n].tail
        axes = {0: (P("Hips"), P("Neck")), 1: (P("Head"), T("Head")),
                2: (P("LeftForeArm"), T("LeftHand")), 3: (P("RightForeArm"), T("RightHand"))}
        def axd(q, ab):
            a_, b_ = ab; d = b_ - a_; t = max(0.0, min(1.0, (q - a_).dot(d) / max(d.length_squared, 1e-9)))
            return (q - (a_ + d * t)).length
        hits = []
        for probe, targets in ((2, (0, 1, 3)), (3, (0, 1, 2))):
            idx = np.nonzero(cls == probe)[0][::3]
            for t in targets:
                tr = trees.get(t)
                if tr is None:
                    continue
                n_in = 0
                for i in idx:
                    p = Vector(cw[i])
                    loc, nrm, fi, d = tr.find_nearest(p, 0.08)
                    if loc is not None and axd(p, axes[t]) < axd(loc, axes[t]) - depth:
                        n_in += 1
                if n_in >= 3:
                    hits.append((("L" if probe == 2 else "R") + "->" + ("torso", "head", "Larm", "Rarm")[t], n_in))
        if hits:
            bad_frames.add(f)
            print("SELFBAD", f, r.name, hits, flush=True)
print("SELFCHECK_DONE bad=%d" % len(bad_frames))
