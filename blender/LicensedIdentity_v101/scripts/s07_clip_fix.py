"""Clip fix, run on the saved film (after s03/s04/s06):  blender -b film.blend --python s07_clip_fix.py -- clip_scan.json
For the frame spans clip_scan.py flagged (hands/fingers deeper than 2 cm inside the character's own head/torso/legs,
or inside another character), the hand's IK target is pushed out along the surface normal until the hand clears the
body by 2 cm. Same probe/target classes as clip_scan.py. Measured every 2nd frame, keyed with +-10 frame ramps,
three passes. Saves in place."""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a_ = sys.argv[sys.argv.index("--") + 1:]
CS = json.load(open(a_[0]))
S = bpy.context.scene
ARM = ("hand", "finger", "metacarpal", "thumb", "palm")
SKIP = ("lowerarm", "wrist", "upperarm", "clavicle", "shoulder", "deltoid", "breast", "pectoral", "scapula")
SELF_T = ("head", "neck", "jaw", "spine", "pelvis", "upperleg", "lowerleg", "thigh", "calf", "foot", "toe", "root", "eye", "ear", "nose", "lip", "oris", "brow", "cheek", "temporal", "tongue", "levator", "risorius", "special", "orbicularis", "glute")
RIGS = [bpy.data.objects[n] for n in ("LEAD", "DBL", "EMP", "G1", "G2", "STRANGER")]
INFO = {}
for r in RIGS:
    body = max([c for c in r.children_recursive if c.type == 'MESH' and c.name.endswith(".body")], key=lambda c: len(c.data.vertices))
    for m in body.modifiers:
        if m.type in ('MASK', 'SUBSURF', 'MULTIRES'): m.show_viewport = False
    bones = {b.name for b in r.data.bones}; gi = {g.index: g.name for g in body.vertex_groups}
    helper = {i for i, n in gi.items() if n.lower().startswith(("helper", "joint")) or n in ("HelperGeometry", "JointCubes")}
    probe = {"L": [], "R": []}; selft = set(); skin = set()
    for v in body.data.vertices:
        if any(g.group in helper and g.weight > 0.5 for g in v.groups): continue
        skin.add(v.index)
        dg_ = [g for g in v.groups if gi.get(g.group) in bones]
        if not dg_: continue
        nm = gi[max(dg_, key=lambda x: x.weight).group]; n = nm.lower()
        if any(k in n for k in SKIP): continue
        if any(k in n for k in ARM) and nm[-2:] in (".L", ".R"): probe[nm[-1]].append(v.index)
        elif any(k in n for k in SELF_T): selft.add(v.index)
    INFO[r.name] = (r, body, probe, selft, skin)


def bvh(body, dg, keep):
    ev = body.evaluated_get(dg); me = ev.to_mesh(); mw = body.matrix_world
    vs = [mw @ v.co for v in me.vertices]; ps = [tuple(p.vertices) for p in me.polygons if all(i in keep for i in p.vertices)]
    ev.to_mesh_clear()
    return (BVHTree.FromPolygons(vs, ps) if ps else None), vs


FR = set()
for a, b in CS["bad_ranges"]:
    FR |= set(range(max(1, a - 12), b + 13, 2))
FR = sorted(FR); RAMP = 10
for it in range(3):
    need = {}; mats = {}
    for f in FR:
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        vis = [n for n, (r, body, *_ ) in INFO.items() if not body.hide_render and not r.hide_render]
        built = {n: (bvh(INFO[n][1], dg, INFO[n][3]), bvh(INFO[n][1], dg, INFO[n][4])) for n in vis}
        for n in vis:
            r, body, probe, selft, skin = INFO[n]
            (sb, vs), _ = built[n]
            for sd in "LR":
                ik = r.pose.bones.get("IK_hand." + sd)
                if ik is None: continue
                mats[(n, sd, f)] = r.matrix_world @ ik.matrix
                push = Vector(); cnt = 0; worst = 0.0
                targets = [sb] + [built[o][1][0] for o in vis if o != n]
                for i in probe[sd]:
                    p = vs[i]
                    for t in targets:
                        if t is None: continue
                        loc, nrm, _, d = t.find_nearest(p, 0.08)
                        if loc is not None and d > 0.02 and (p - loc).dot(nrm) < 0:
                            push += nrm * (d + 0.02); cnt += 1; worst = max(worst, d + 0.02); break
                if cnt >= 3:
                    v = push / cnt
                    if v.length > 1e-4: need.setdefault((n, sd), {})[f] = v.normalized() * worst
    n_keys = 0
    for (n, sd), dd in need.items():
        r = INFO[n][0]; ik = r.pose.bones["IK_hand." + sd]; off = {}
        for g, v in dd.items():
            for k in range(-RAMP, RAMP + 1, 2):
                f = g + k
                if (n, sd, f) not in mats: continue
                w = 1.0 - abs(k) / (RAMP + 2.0)
                if f not in off or (v * w).length > off[f].length: off[f] = v * w
        for f in sorted(off):
            S.frame_set(f)
            Wm = mats[(n, sd, f)].copy(); Wm.translation += off[f]
            ik.matrix = r.matrix_world.inverted() @ Wm
            ik.keyframe_insert("location", frame=f); n_keys += 1
    print("CLIPFIX pass", it, "hand-frames", sum(len(v) for v in need.values()), "keys", n_keys, sorted({k for k in need}))
S.frame_set(1)
bpy.ops.wm.save_mainfile(compress=True)
