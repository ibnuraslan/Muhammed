"""Finger/hand-into-surface scan (director's mandatory check): no fingertip or hand vertex may sink into a surface.
blender -b film.blend --python 05_finger_scan.py -- out.json [step=3] [tol_mm=3]

Per sampled frame, for every visible MPFB character: the evaluated body vertices whose dominant weight is a finger/hand/
wrist bone are tested against every visible non-character mesh whose bounds come within 0.25 m of that hand. A vertex is
INSIDE when it lies more than `tol` behind the nearest surface point (signed distance along that point's normal).
Reports per frame: {char.side|object: [count, max depth mm, in camera view]} and the list of frames with any hit."""
import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 3; TOL = (float(a[2]) if len(a) > 2 else 3.0) / 1000.0
sc = bpy.context.scene; cam = sc.camera; O = bpy.data.objects
for o in O:                                   # keep evaluated vertex order = original (group labels)
    for m in getattr(o, "modifiers", []):
        if m.type in ("SUBSURF", "MULTIRES", "MASK"): m.show_viewport = False
RIGS = [o for o in O if o.type == 'ARMATURE' and "finger1-1.L" in o.pose.bones]
SKIP_PREFIX = ("FX_", "FOG_", "ARW_", "CUT_Cap", "MASK_tube", "RWY_", "GROUND", "CLOUD", "SKY", "EXT_", "WORLD")
def char_of(o):
    p = o
    while p is not None:
        if p in RIGS: return p
        p = p.parent
    for m in getattr(o, "modifiers", []):
        if m.type == 'ARMATURE' and m.object in RIGS: return m.object
    return None
CHAR_MESH = {o.name for o in O if o.type == 'MESH' and char_of(o) is not None}
BODY = {}
for r in RIGS:
    bod = [o for o in O if o.type == 'MESH' and char_of(o) is r and o.name.endswith(".body")]
    if not bod: continue
    b = bod[0]; gname = {g.index: g.name for g in b.vertex_groups}; idx = {"L": [], "R": []}
    for v in b.data.vertices:
        if not v.groups: continue
        g = max(v.groups, key=lambda x: x.weight); n = gname.get(g.group, "")
        if n.startswith(("finger", "metacarpal", "wrist", "hand", "palm", "thumb")) and n[-2:] in (".L", ".R"):
            idx[n[-1]].append(v.index)
    BODY[r.name] = (b, idx)
SURF = [o for o in O if o.type == 'MESH' and o.name not in CHAR_MESH and not o.name.startswith(SKIP_PREFIX)]
static_cache = {}
def animated(o):
    p = o
    while p is not None:
        if p.animation_data and p.animation_data.action: return True
        if p.constraints: return True
        p = p.parent
    return False
def bvh_of(o, dg):
    if not animated(o) and o.name in static_cache: return static_cache[o.name]
    ev = o.evaluated_get(dg); me = ev.to_mesh(); M = o.matrix_world
    verts = [M @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    if not polys: return None
    t = BVHTree.FromPolygons(verts, polys, all_triangles=False)
    if not animated(o): static_cache[o.name] = t
    return t
def vis_cam(p):
    u = world_to_camera_view(sc, cam, p); return 0 <= u.x <= 1 and 0 <= u.y <= 1 and u.z > 0
rep = {}; bad = []
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); fr = {}
    for rn, (b, idx) in BODY.items():
        if b.hide_render or O[rn].hide_render: continue
        eb = b.evaluated_get(dg); me = eb.to_mesh(); M = b.matrix_world
        for s, ids in idx.items():
            if not ids: continue
            pts = [M @ me.vertices[i].co for i in ids if i < len(me.vertices)]
            lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))) - Vector((0.25, 0.25, 0.25))
            hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))) + Vector((0.25, 0.25, 0.25))
            for o in SURF:
                if o.hide_render: continue
                bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
                if max(c.x for c in bb) < lo.x or min(c.x for c in bb) > hi.x or max(c.y for c in bb) < lo.y or min(c.y for c in bb) > hi.y \
                   or max(c.z for c in bb) < lo.z or min(c.z for c in bb) > hi.z: continue
                t = bvh_of(o, dg)
                if t is None: continue
                n_in = 0; dmax = 0.0; seen = False
                for p in pts:
                    loc, nrm, _, dist = t.find_nearest(p, 0.05)
                    if loc is None: continue
                    sd = (p - loc).dot(nrm)
                    if sd < -TOL:
                        n_in += 1; dmax = max(dmax, -sd); seen = seen or vis_cam(p)
                if n_in:
                    fr["%s.%s|%s" % (rn, s, o.name)] = [n_in, round(dmax * 1000, 1), seen]
        eb.to_mesh_clear()
    if fr:
        rep[f] = fr; bad.append(f)
    print("FS", f, fr if fr else "")
json.dump(dict(step=STEP, tol_mm=TOL * 1000, frames=rep, bad_frames=bad), open(OUT, "w"), indent=1)
print("FS_DONE checked", len(range(sc.frame_start, sc.frame_end + 1, STEP)), "frames; frames with hits:", len(bad))
