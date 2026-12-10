"""Per-frame finger/hand penetration scan (fast: BVH of nearby surfaces only).
blender -b pkg.blend --python fingerscan2.py -- out.json step sub f0 f1
For every character body: the evaluated vertices whose dominant bone group is a finger/thumb/metacarpal/wrist bone.
Each vertex casts a ray UP (0.12 m) against every visible non-character mesh whose box is within 0.13 m of the hand;
a first hit on an UP-facing face = the vertex is under that surface top (inside the solid): depth = hit distance.
A ray DOWN (0.02 m) records the contact gap. Characters (parented to an armature, any depth) are skipped."""
import bpy, sys, json, time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; step = int(a[1]); SUB = int(a[2]); F0, F1 = int(a[3]), int(a[4]); MODE = a[5] if len(a) > 5 else "hands"
sc = bpy.context.scene
def is_char(o):
    p = o
    while p:
        if p.type == 'ARMATURE': return True
        p = p.parent
    return False
bodies = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith(".body") and is_char(o)]
dg = bpy.context.evaluated_depsgraph_get()
HANDV = {}
for b in bodies:
    arm = b.find_armature() or b.parent; bones = {bb.name for bb in arm.data.bones}
    gi = {g.index: g.name for g in b.vertex_groups}
    ev = b.evaluated_get(dg); me = ev.to_mesh(); ids = []
    for v in me.vertices:
        if any((gi.get(g.group, "") in ("HelperGeometry", "JointCubes") or gi.get(g.group, "").startswith("joint-")) and g.weight > 0.01 for g in v.groups): continue
        cand = [g for g in v.groups if gi.get(g.group, "") in bones]
        if not cand: continue
        n = gi[max(cand, key=lambda g: g.weight).group]
        if MODE == "body" or n.startswith(("finger", "metacarpal", "wrist")): ids.append((v.index, n))
    ev.to_mesh_clear(); HANDV[b.name] = ids[::SUB]
    print("BODY", b.name, len(HANDV[b.name]), flush=True)
SURF = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT') and not is_char(o)]
CACHE = {}
def bvh_of(o, dg):
    key = o.name; M = o.matrix_world
    deform = any(m.type in ('ARMATURE', 'CLOTH', 'SOFT_BODY', 'SHRINKWRAP', 'DISPLACE', 'WAVE', 'MESH_DEFORM') for m in getattr(o, 'modifiers', [])) or \
        (o.data and getattr(o.data, 'shape_keys', None) is not None)
    sig = tuple(round(x, 6) for r in M for x in r)
    c = CACHE.get(key)
    if c and c[0] == sig and not deform: return c[1], c[2]
    ev = o.evaluated_get(dg)
    try: t = BVHTree.FromObject(ev, dg)
    except Exception: return None, None
    CACHE[key] = (sig, t, M.inverted()); return t, CACHE[key][2]
def wbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
res = {"pen": [], "contacts": {}, "frames": [F0, F1, step], "sub": SUB}
t0 = time.time()
for f in range(F0, F1 + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for b in bodies:
        if not b.visible_get(): continue
        ev = b.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
        P = [(M @ me.vertices[vi].co, g) for vi, g in HANDV[b.name]]
        ev.to_mesh_clear()
        lo = Vector((min(p.x for p, _ in P), min(p.y for p, _ in P), min(p.z for p, _ in P))) - Vector((0.02, 0.02, 0.13))
        hi = Vector((max(p.x for p, _ in P), max(p.y for p, _ in P), max(p.z for p, _ in P))) + Vector((0.02, 0.02, 0.13))
        near = []
        for o in SURF:
            if not o.visible_get(): continue
            bl, bh = wbox(o)
            if bl.x > hi.x or bh.x < lo.x or bl.y > hi.y or bh.y < lo.y or bl.z > hi.z or bh.z < lo.z: continue
            t, Mi = bvh_of(o, dg)
            if t: near.append((o, t, Mi, o.matrix_world))
        worst = None; mingap = None
        if near:
            for p, g in P:
                bu = None; bd = None
                for o, t, Mi, Mw in near:
                    lp = Mi @ p
                    for dvec, dist, kind in ((Vector((0, 0, 1)), 0.12, "u"), (Vector((0, 0, -1)), 0.02, "d")):
                        ld = (Mi.to_3x3() @ dvec).normalized()
                        loc, nrm, idx, _d = t.ray_cast(lp, ld, dist / max(1e-9, (Mi.to_3x3() @ dvec).length) )
                        if loc is None: continue
                        wl = Mw @ loc; dd = (wl - p).length
                        wn = (Mi.to_3x3().transposed() @ nrm).normalized()
                        if kind == "u":
                            if bu is None or dd < bu[0]: bu = (dd, wn.z, o.name)
                        else:
                            if bd is None or dd < bd[0]: bd = (dd, o.name)
                if bu and bu[1] > 0.5 and (worst is None or bu[0] > worst[0]): worst = (bu[0], g, bu[2], tuple(round(x, 3) for x in p))
                if bd and (mingap is None or bd[0] < mingap[0]): mingap = (bd[0], g, bd[1])
        if worst and worst[0] > 0.0005:
            res["pen"].append([f, b.name, round(worst[0] * 1000, 1), worst[1], worst[2], worst[3]])
            print("PEN", res["pen"][-1], flush=True)
        if mingap: res["contacts"].setdefault(b.name, []).append([f, round(mingap[0] * 1000, 1), mingap[1], mingap[2]])
    if (f - F0) % (step * 50) == 0: print("SCAN f", f, "t", round(time.time() - t0), "pen", len(res["pen"]), flush=True)
json.dump(res, open(out, "w"))
print("FINGERSCAN done pen_frames", len(res["pen"]), "time", round(time.time() - t0))
