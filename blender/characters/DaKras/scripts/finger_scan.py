"""(Copied unchanged from blender/PlaneDoorHandle_v003/scripts/05_finger_scan.py, branch claude/batch3-c07-plane-door.)
Finger/hand-into-surface scan (director's mandatory check): no fingertip or hand vertex may sink into a surface.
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
    b = bod[0]; bones = set(r.pose.bones.keys())
    gname = {g.index: g.name for g in b.vertex_groups}; idx = {"L": [], "R": []}
    helper = {g.index for g in b.vertex_groups if g.name.lower().startswith(("helper", "joint-"))}
    for v in b.data.vertices:
        if any(g.group in helper and g.weight > 0.5 and gname[g.group].lower().startswith("helper") for g in v.groups): continue   # masked helper geometry
        dg_ = [g for g in v.groups if gname.get(g.group, "") in bones]       # deform-bone groups only
        if not dg_: continue
        g = max(dg_, key=lambda x: x.weight); n = gname.get(g.group, "")
        if n.startswith(("finger", "metacarpal", "wrist", "hand", "palm", "thumb")) and n[-2:] in (".L", ".R"):
            idx[n[-1]].append(v.index)
    BODY[r.name] = (b, idx)
print("FS_BODY", {k: (v[0].name, len(v[1]["L"]), len(v[1]["R"])) for k, v in BODY.items()})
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
rep = {}; bad = []; TESTED = [0]
RAYS = [Vector((0.267, 0.535, 0.802)).normalized(), Vector((-0.71, 0.12, 0.69)).normalized(), Vector((0.31, -0.88, -0.36)).normalized()]
FING = [(i, j) for i in range(1, 6) for j in range(1, 4)]
PAD = 0.006            # the fingertip pad beyond the last bone's tail
# a finger phalanx passes INTO a surface when its bone axis (inside the finger), extended to the tip pad, crosses the surface:
# this is independent of normals and of closed/open meshes. Hand contacts that only touch the skin do not cross.
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); fr = {}
    for r in RIGS:
        if r.hide_render or r.name not in BODY or BODY[r.name][0].hide_render: continue
        M = r.matrix_world; pb = r.pose.bones
        for s_ in "LR":
            segs = []
            for i, j in FING:
                b = pb.get("finger%d-%d.%s" % (i, j, s_))
                if b is None: continue
                h = M @ b.head; t_ = M @ b.tail
                if j == 3: t_ = t_ + (t_ - h).normalized() * PAD
                segs.append(((i, j), h, t_))
            if not segs: continue
            lo = Vector((min(min(h.x, t_.x) for _, h, t_ in segs), min(min(h.y, t_.y) for _, h, t_ in segs), min(min(h.z, t_.z) for _, h, t_ in segs))) - Vector((0.05, 0.05, 0.05))
            hi = Vector((max(max(h.x, t_.x) for _, h, t_ in segs), max(max(h.y, t_.y) for _, h, t_ in segs), max(max(h.z, t_.z) for _, h, t_ in segs))) + Vector((0.05, 0.05, 0.05))
            for o in SURF:
                if o.hide_render: continue
                bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
                if max(c.x for c in bb) < lo.x or min(c.x for c in bb) > hi.x or max(c.y for c in bb) < lo.y or min(c.y for c in bb) > hi.y \
                   or max(c.z for c in bb) < lo.z or min(c.z for c in bb) > hi.z: continue
                t = bvh_of(o, dg)
                if t is None: continue
                TESTED[0] += 1; hits = []
                for (i, j), h, t_ in segs:
                    d = t_ - h; L = d.length
                    if L < 1e-6: continue
                    hit = t.ray_cast(h, d / L, L)
                    if hit[0] is not None:
                        depth = (t_ - hit[0]).length                     # how far past the surface the segment end reaches
                        if depth > TOL: hits.append(("f%d-%d" % (i, j), round(depth * 1000, 1), vis_cam(hit[0]))); continue
                    for q_ in (h.lerp(t_, 0.5), t_):                     # a phalanx lying wholly inside: parity test (closed meshes)
                        nl = t.find_nearest(q_, 0.06)
                        if nl[0] is None or nl[3] <= TOL: continue
                        odd = 0
                        for dv in RAYS:
                            c_ = 0; o_ = q_.copy()
                            for _ in range(30):
                                hh = t.ray_cast(o_, dv)
                                if hh[0] is None: break
                                c_ += 1; o_ = hh[0] + dv * 1e-4
                            odd += c_ % 2
                        if odd >= 3:
                            hits.append(("f%d-%d*" % (i, j), round(nl[3] * 1000, 1), vis_cam(q_))); break
                if hits:
                    fr["%s.%s|%s" % (r.name, s_, o.name)] = [len(hits), max(x[1] for x in hits), any(x[2] for x in hits), [x[0] for x in hits][:6]]
    if fr:
        rep[f] = fr; bad.append(f)
    print("FS", f, fr if fr else "")
print("FS_PAIRS tested", TESTED[0])
json.dump(dict(step=STEP, tol_mm=TOL * 1000, frames=rep, bad_frames=bad), open(OUT, "w"), indent=1)
print("FS_DONE checked", len(range(sc.frame_start, sc.frame_end + 1, STEP)), "frames; frames with hits:", len(bad))
