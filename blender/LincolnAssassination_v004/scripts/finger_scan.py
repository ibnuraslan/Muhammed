"""FINGER SCAN (director's mandatory hand-contact check), on the delivered file:
   blender --factory-startup -b <pkg>.blend --python finger_scan.py -- <out.json> [step=1] [f0] [f1]
Uses the RENDERED skin, not bone points: every vertex of every hand (fingers + palm) of every character, on the
evaluated (posed) body mesh, is tested against every surface near that hand with a signed distance
(BVH nearest point, + outside along the face normal, - inside):
  - set and prop meshes (floor, boards, ledge, hay, chairs, gun, torches, horse...)
  - other characters' bodies and clothes
  - the character's own clothes, and own skin away from the hand/forearm (a palm on the chest or thigh)
A FINGERTIP is a vertex whose dominant group is a distal finger bone (finger*-3) or the thumb tip (finger1-3).
CONTACT = within 3 mm of a surface.  HIT = inside a surface by more than TOL.  Pass: 0 hits; every contact 0-3 mm.
Only frames where the hand is inside the camera view (or within 1 m of its edge) are scanned."""
import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]
step = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene
f0 = int(a[2]) if len(a) > 2 else sc.frame_start; f1 = int(a[3]) if len(a) > 3 else sc.frame_end
TOL = 0.0003; NEAR = 0.05; CONTACT = 0.003
cam = sc.camera
RIGS = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name != "Horse"]
HANDISH = ("finger", "metacarpal", "wrist", "hand", "lowerarm")

def dom_groups(me_obj):
    names = {g.index: g.name for g in me_obj.vertex_groups}
    dom = []
    e = me_obj.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = e.to_mesh()   # evaluated: helper geometry removed
    for v in em.vertices:
        best = None; bw = 0
        for g in v.groups:
            n = names.get(g.group, "")
            if g.weight > bw and not n.startswith(("Left", "Right", "Mid", "Helper", "Joint", "DEF-")) and "." in n:
                best, bw = n, g.weight
        dom.append(best or "")
    e.to_mesh_clear()
    return dom

info = {}
for r in RIGS:
    bodies = [c for c in r.children if c.type == 'MESH' and any(g.name.startswith("finger") for g in c.vertex_groups)
              and not c.hide_render and ("body" in c.name.lower() or "high-poly" in c.name.lower())]
    if not bodies: continue
    body = max(bodies, key=lambda c: len(c.data.vertices))
    dom = dom_groups(body)
    hand = [i for i, n in enumerate(dom) if n.startswith(("finger", "metacarpal"))]
    fing = set(i for i, n in enumerate(dom) if n.startswith("finger"))
    tips = set(i for i, n in enumerate(dom) if n.startswith("finger") and n.split(".")[0].endswith("-3"))
    near_hand = set(i for i, n in enumerate(dom) if n.startswith(HANDISH))
    clothes = [c for c in r.children if c.type == 'MESH' and c is not body and not c.hide_render
               and not any(k in c.name.lower() for k in ("eyebrow", "eyelash", "teeth", "tongue", "eye", "high-poly", "body"))]
    cl_ex = {c.name: set(i for i, n in enumerate(dom_groups(c)) if n.startswith(HANDISH)) for c in clothes}
    info[r.name] = dict(dom=dom, cl_ex=cl_ex, body=body, hand=hand, fing=fing, tips=tips, near_hand=near_hand, clothes=clothes,
                        side={i: dom[i][-1] for i in hand})
    print("RIG", r.name, "body", body.name, "hand verts", len(hand), "tips", len(tips), "clothes", [c.name for c in clothes])

char_objs = set()
for r in RIGS: char_objs |= {c.name for c in r.children}
def is_env(o):
    return (o.type == 'MESH' and o.name not in char_objs and not o.name.startswith(("CAM_", "Fire", "Flame", "Smoke", "Muzzle"))
            and o.name not in ("FireVolume",) and o.visible_get() is not None)
ENV = [o for o in bpy.data.objects if is_env(o)]
def animated(o):
    p = o
    while p:
        if p.animation_data and (p.animation_data.action or p.animation_data.drivers): return True
        if p.constraints: return True
        p = p.parent
    return False
static_bvh = {}
dg = bpy.context.evaluated_depsgraph_get()
def bvh_of(o, dg, exclude=None):
    e = o.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
    vs = [M @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons if not (exclude and any(i in exclude for i in p.vertices))]
    t = BVHTree.FromPolygons(vs, polys) if polys else None
    e.to_mesh_clear(); return t
def wbbox(o):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector((min(p.x for p in bb), min(p.y for p in bb), min(p.z for p in bb))), Vector((max(p.x for p in bb), max(p.y for p in bb), max(p.z for p in bb)))
def near_box(p, bb, m=0.25):
    return all(bb[0][i] - m <= p[i] <= bb[1][i] + m for i in range(3))
sc.frame_set(f0)
for o in ENV:
    if not animated(o) and not o.hide_render:
        bb = wbbox(o)
        if (bb[1] - bb[0]).length < 80: static_bvh[o.name] = (bb, None)
print("ENV", len(ENV), "static", len(static_bvh))

def in_view(p):
    v = world_to_camera_view(sc, cam, p); return -0.05 < v.x < 1.05 and -0.05 < v.y < 1.05 and v.z > 0
hits = []; contacts = {}; worst = {}; nscan = 0
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cache = {}
    for rn, I in info.items():
        r = bpy.data.objects[rn]
        if r.matrix_world.translation.length > 1 or abs((r.matrix_world @ r.pose.bones["root"].head).x) > 260: continue
        for sd in ("L", "R"):
            w = r.matrix_world @ r.pose.bones["wrist." + sd].head
            if not in_view(w): continue
            dvec = w - cam.matrix_world.translation; L_ = dvec.length; dvec.normalize()
            hit_, loc_, n_, i_, ob_, _ = sc.ray_cast(dg, cam.matrix_world.translation + dvec * 0.05, dvec, distance=L_)
            if hit_ and ob_.name not in {c.name for c in r.children} and (loc_ - cam.matrix_world.translation).length < L_ - 0.12:
                continue                                         # the hand is hidden (chair back, another body, a wall)
            eb = I["body"].evaluated_get(dg); me = eb.to_mesh(); M = eb.matrix_world
            pts = [(i, M @ me.vertices[i].co) for i in I["hand"] if I["side"][i] == sd]
            eb.to_mesh_clear()
            # anchor of each skin point: the closest point on its own bone's axis (always inside the finger/palm)
            axis = {}
            for i, p in pts:
                bn = I["dom"][i]
                if bn not in axis:
                    pb = r.pose.bones.get(bn)
                    axis[bn] = (r.matrix_world @ pb.head, r.matrix_world @ pb.tail) if pb else None
            def anchor(i, p):
                ab = axis.get(I["dom"][i])
                if ab is None: return None
                h, t_ = ab; d_ = t_ - h; u = max(0.0, min(1.0, (p - h).dot(d_) / max(1e-9, d_.length_squared))); return h + d_ * u
            hc = sum((p for _, p in pts), Vector()) / max(1, len(pts))
            cands = []
            for o in ENV:
                if o.hide_render or o.name.startswith("CAM_"): continue
                bb = static_bvh[o.name][0] if o.name in static_bvh else wbbox(o)
                if near_box(hc, bb): cands.append(o)
            for r2n, I2 in info.items():
                for c in [I2["body"]] + I2["clothes"]:
                    if c.hide_render: continue
                    if near_box(hc, wbbox(c)): cands.append(c)
            for o in cands:
                key = o.name if o.name != I["body"].name else ("SELF:" + o.name)
                if key not in cache:
                    if o.name in static_bvh and static_bvh[o.name][1] is None:
                        static_bvh[o.name] = (static_bvh[o.name][0], bvh_of(o, dg))
                    if o.name in static_bvh: cache[key] = static_bvh[o.name][1]
                    elif o is I["body"]: cache[key] = bvh_of(o, dg, exclude=I["near_hand"])
                    else:
                        ex = None
                        for I2 in info.values():
                            if o.name in I2["cl_ex"]: ex = I2["cl_ex"][o.name]
                        cache[key] = bvh_of(o, dg, exclude=ex)
                t = cache[key]
                if t is None: continue
                own = o is I["body"] or o in I["clothes"]
                for i, p in pts:
                    if own and i not in I["fing"]: continue      # own sleeve/cuff: fingers only (the palm meets the cuff by design)
                    loc, nrm, idx, dist = t.find_nearest(p, NEAR)
                    if loc is None: continue
                    nscan += 1
                    A = anchor(i, p)
                    sdist = dist
                    if A is not None and (p - A).length > 1e-5:
                        dv = p - A; hl, hn, hi, hd = t.ray_cast(A, dv.normalized(), dv.length)
                        if hl is not None: sdist = -(p - hl).length     # the surface lies between the bone and the skin: inside
                    k = (rn, sd, o.name)
                    if sdist < worst.get(k, (9,))[0]: worst[k] = (sdist, f, i in I["tips"])
                    if sdist < -TOL:
                        hits.append((f, rn, sd, o.name, round(sdist * 1000, 2), i in I["tips"]))
                    elif sdist <= CONTACT:
                        contacts.setdefault(k, []).append(f)
    if f % 100 == 0: print("..", f, "hits so far", len(hits))
def runs(fs):
    o = []
    for x in sorted(set(fs)):
        if o and x - o[-1][1] <= step: o[-1][1] = x
        else: o.append([x, x])
    return o
print("SCAN frames %d-%d step %d, point-surface tests %d, HITS %d" % (f0, f1, step, nscan, len(hits)))
for k in sorted({(h[1], h[2], h[3]) for h in hits}):
    hs = [h for h in hits if (h[1], h[2], h[3]) == k]
    print("HIT", k, "n", len(hs), "deepest %.1f mm" % min(h[4] for h in hs), "tips", sum(h[5] for h in hs), "frames", runs([h[0] for h in hs])[:20])
for k, v in sorted(contacts.items()):
    print("CONTACT", k, "frames", runs(v)[:12])
for k, v in sorted(worst.items()):
    print("WORST", k, "%.2f mm" % (v[0] * 1000), "frame", v[1], "tip" if v[2] else "")
json.dump({"step": step, "range": [f0, f1], "tests": nscan, "hits": hits, "contacts": {"|".join(k): runs(v) for k, v in contacts.items()},
           "worst": {"|".join(k): v for k, v in worst.items()}}, open(out, "w"), indent=0)
