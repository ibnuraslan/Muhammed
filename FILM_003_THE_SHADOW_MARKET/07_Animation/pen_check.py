"""Per-frame interpenetration check (director rule: nothing may pass through anything, fail > 1 cm).

Characters = every visible mesh in the Heroes / AnimCrowd collections (props bone-parented to a rig count as part of
that rig's owner). Obstacles = the other characters + every other visible mesh/instance in the set (stalls, carts,
barrels, crates, posed extras, walls), restricted to the region each character occupies during the shot.
Ground contact is not a penetration: upward-facing faces below 0.35 m (cobbles, sidewalk, step tops) are left out,
as are volumes (fog/steam) and rain.

Depth: for every triangle pair that overlaps (BVHTree.overlap), each vertex of the overlapping triangles is tested
against the other mesh's nearest surface; a vertex behind the surface (dot with the face normal < 0) is inside, and its
distance is the penetration depth. Checked both ways (A into B and B into A).
"""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TOL = 0.01
SKIP_NAMES = ("Rain", "Fog", "Steam", "Smoke", "Mist", "Haze", "Volume", "AnimCrowdSrc", "Puff")


def _owner(o):
    p = o
    while p.parent is not None: p = p.parent
    return p.name


def _tris_world(ob_eval, mw):
    me = ob_eval.to_mesh()
    try:
        me.calc_loop_triangles()
        nv = len(me.vertices); nt = len(me.loop_triangles)
        if nt == 0: return None, None
        co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        tr = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", tr); tr = tr.reshape(-1, 3)
    finally:
        ob_eval.to_mesh_clear()
    M = np.array(mw, np.float32)
    co = co @ M[:3, :3].T + M[:3, 3]
    return co, tr


def _bvh(co, tr):
    return BVHTree.FromPolygons([tuple(v) for v in co.tolist()], tr.tolist(), all_triangles=True, epsilon=0.0)


def char_objects():
    import os
    only = [x for x in os.environ.get("PEN_ONLY", "").split(",") if x]
    out = []
    for cn in ("Heroes", "AnimCrowd"):
        c = bpy.data.collections.get(cn)
        if not c: continue
        for o in c.all_objects:
            if o.type == "MESH" and not o.hide_render and not any(s in o.name for s in SKIP_NAMES):
                if only and not any(o.name.startswith(x) for x in only): continue
                out.append(o)
    return out


def static_obstacles(chars):
    """world-space triangles of every visible non-character mesh/instance (frame-independent set geometry)"""
    dg = bpy.context.evaluated_depsgraph_get()
    cset = {o.name for o in chars}
    COs, TRs = [], []; off = 0
    for inst in dg.object_instances:
        ob = inst.object
        if ob.type != "MESH": continue
        src = inst.instance_object if inst.is_instance else ob
        if src.original.name in cset: continue
        par = inst.parent.original if inst.is_instance and inst.parent else None
        if par is not None and par.hide_render: continue
        if not inst.is_instance and ob.original.hide_render: continue
        if any(s in ob.name for s in SKIP_NAMES): continue
        mats = [s.material for s in ob.material_slots if s.material]
        if mats and all(m.node_tree and any(n.bl_idname == "ShaderNodeOutputMaterial" and n.inputs["Volume"].links and not n.inputs["Surface"].links
                                           for n in m.node_tree.nodes) for m in mats if m.use_nodes):
            continue
        co, tr = _tris_world(ob, inst.matrix_world.copy())
        if co is None: continue
        # drop ground contact faces
        a, b, c = co[tr[:, 0]], co[tr[:, 1]], co[tr[:, 2]]
        n = np.cross(b - a, c - a); ln = np.linalg.norm(n, axis=1) + 1e-12; nz = n[:, 2] / ln
        cz = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
        keep = ~((nz > 0.85) & (cz < 0.35))
        tr = tr[keep]
        if len(tr) == 0: continue
        COs.append(co); TRs.append(tr + off); off += len(co)
    co = np.concatenate(COs); tr = np.concatenate(TRs)
    return co, tr


def _depth(coA, trA, pairs_idx, bvhB):
    worst = 0.0; wp = None
    vs = np.unique(trA[pairs_idx].ravel())
    for vi in vs:
        v = Vector(coA[vi].tolist())
        loc, nrm, _, d = bvhB.find_nearest(v)
        if loc is None or d is None: continue
        if (v - loc).dot(nrm) < 0 and d > worst:
            worst, wp = d, v
    return worst, wp


def _bone(name, p):
    o = bpy.data.objects.get(name)
    rig = o.parent if o and o.parent and o.parent.type == "ARMATURE" else None
    if rig is None: return "?"
    best = min(rig.pose.bones, key=lambda pb: ((rig.matrix_world @ ((pb.head + pb.tail) / 2)) - p).length)
    return best.name


def _region(co, tr, lo, hi):
    m = np.all((co >= lo) & (co <= hi), axis=1)
    keep = m[tr].any(axis=1)
    return tr[keep]


def check(sc, frs, tol=TOL, log=print):
    chars = char_objects()
    f0 = sc.frame_current
    sc.frame_set(frs[0])
    sco, str_ = static_obstacles(chars)
    log(f"PEN static tris {len(str_)}  characters {len(chars)}")
    fails = []
    for f in frs:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        data = {}
        for o in chars:
            co, tr = _tris_world(o.evaluated_get(dg), o.matrix_world.copy())
            if co is None: continue
            data[o.name] = (co, tr, co.min(0) - 0.02, co.max(0) + 0.02, _owner(o))
        names = list(data)
        bv = {n: _bvh(data[n][0], data[n][1]) for n in names}
        # character vs set
        for n in names:
            co, tr, lo, hi, ow = data[n]
            st = _region(sco, str_, lo, hi)
            if len(st) == 0: continue
            bs = _bvh(sco, st)
            pr = bv[n].overlap(bs)
            if not pr: continue
            dA, pA = _depth(co, tr, [p[0] for p in pr], bs)
            dB, pB = _depth(sco, st, [p[1] for p in pr], bv[n])
            d, p = (dA, pA) if dA >= dB else (dB, pB)
            if d > tol: fails.append((f, n, "SET", round(d, 3), tuple(round(x, 2) for x in p)))
        # character vs character (different owners)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                A, B = data[a], data[b]
                if A[4] == B[4]: continue
                if np.any(A[3] < B[2]) or np.any(B[3] < A[2]): continue
                pr = bv[a].overlap(bv[b])
                if not pr: continue
                dA, pA = _depth(A[0], A[1], [p[0] for p in pr], bv[b])
                dB, pB = _depth(B[0], B[1], [p[1] for p in pr], bv[a])
                d, p = (dA, pA) if dA >= dB else (dB, pB)
                if d > tol:
                    fails.append((f, a, b, round(d, 3), tuple(round(x, 2) for x in p)))
                    log(f"PENPART f{f} {a}:{_bone(a, p)} x {b}:{_bone(b, p)}")
    sc.frame_set(f0)
    for fl in fails: log("PENFAIL f%d %s x %s depth %.3f m at %s" % fl)
    log(f"PEN {len(fails)} failures over {len(frs)} frames")
    return fails
