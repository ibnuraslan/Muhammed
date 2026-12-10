"""FINGER SCAN: every fingertip that touches a surface must sit 0-3 mm above it, never inside.
blender -b --factory-startup film.blend --python finger_scan.py -- out.json [step=1] [f0] [f1]

Fingertips = the skin vertices of each distal phalanx (finger1-3 .. finger5-3, L and R) in the tip half of the bone,
taken from the deformed body mesh every frame, for every character on set (parked rigs are skipped).
Surfaces = every visible mesh near the hand: props (hammer, chisel, stretcher poles/slats/cloth, crates), the rock,
ground and gorge floor, other people's bodies and clothes, and the character's own clothes (a hand on a thigh).
The character's own skin is not a "surface" (a fist touching its own palm is not a contact).
Per fingertip: signed distance to the nearest surface point within 5 cm (negative = inside: behind the face AND\ninside by ray parity, so deep penetrations are caught too).
A fingertip is IN CONTACT when the distance is < 10 mm. Result per contact frame: OK when 0 <= d <= 3 mm,
INSIDE when d < 0, GAP when 3 < d < 10 mm. Contacts are grouped into runs (rig, hand, finger, object).
"""
import bpy, sys, json, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene
F0 = int(a[2]) if len(a) > 2 else sc.frame_start
F1 = int(a[3]) if len(a) > 3 else sc.frame_end
RIGS = ["Man", "Wife", "V1", "V2", "V3"]
NEAR = 0.010
SKIP_SUFFIX = ("high-poly", "eyebrow", "eyelashes", "teeth", "tongue", "short0", "long0", "oldhair", "beard")

def fcurve_hide(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return False
    for layer in ad.action.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                if any("hide" in fc.data_path for fc in cb.fcurves):
                    return True
    return False

# tip vertices per rig/hand/finger, as indices of the EVALUATED body (the static Mask modifiers renumber vertices;
# the viewport evaluation has no subdivision, so this measures the cage - render subdivision only rounds tips inward)
TIPS = {}
sc.frame_set(F0)
_dg = bpy.context.evaluated_depsgraph_get()
for n in RIGS:
    body = bpy.data.objects[n + ".body"]
    bones = set(bpy.data.objects[n].pose.bones.keys())
    gi = {g.index: g.name for g in body.vertex_groups if g.name in bones}      # bone groups only (no joint/helper groups)
    want = {f"finger{k}-3.{s}" for k in range(1, 6) for s in "LR"}
    sel = {}
    _be = body.evaluated_get(_dg); _me = _be.to_mesh()
    for v in _me.vertices:
        best = max((g for g in v.groups if g.group in gi), key=lambda g: g.weight, default=None)
        if best is None:
            continue
        nm = gi.get(best.group)
        if nm in want and best.weight > 0.5:
            sel.setdefault(nm, []).append(v.index)
    _be.to_mesh_clear()
    TIPS[n] = sel
    print("TIPS", n, {k: len(v) for k, v in sel.items()})

def cand_objects():
    out = []
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE"):
            continue
        if o.hide_render:
            continue
        if o.name == "FlashCard" or o.name.startswith(("Cutter", "LedgeCutter")):
            continue
        if o.name.endswith(SKIP_SUFFIX) or any(s in o.name for s in SKIP_SUFFIX):
            continue
        out.append(o)
    return out

def world_aabb(o):
    pts = [o.matrix_world @ V(c) for c in o.bound_box]
    return (V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def aabb_near(A, B, m):
    return all(A[0][i] - m <= B[1][i] and B[0][i] - m <= A[1][i] for i in range(3))

STATIC_BVH = {}
def bvh_for(o, dg, frame):
    """BVH in world space. Rigid, unmodified meshes are cached in local space."""
    deform = bool(o.modifiers) or (o.parent and o.parent.type == "ARMATURE") or o.type == "CURVE"
    if not deform:
        if o.name not in STATIC_BVH:
            me = o.data
            STATIC_BVH[o.name] = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        return STATIC_BVH[o.name], o.matrix_world.copy()
    key = (o.name, frame)
    if key not in STATIC_BVH:
        for k in [k for k in STATIC_BVH if isinstance(k, tuple) and k[1] != frame]:
            del STATIC_BVH[k]
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        STATIC_BVH[key] = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        oe.to_mesh_clear()
    return STATIC_BVH[key], o.matrix_world.copy()

PAR_DIRS = [V((0.31, 0.17, 0.93)).normalized(), V((0.88, -0.41, 0.23)).normalized(), V((-0.27, 0.95, -0.12)).normalized()]
def parity_inside(tree, p):
    """inside a closed mesh: an odd number of surface crossings along a ray, in at least 2 of 3 directions"""
    odd = 0
    for d in PAR_DIRS:
        o = p.copy(); n = 0
        for _ in range(40):
            hit = tree.ray_cast(o, d, 100.0)
            if hit[0] is None:
                break
            n += 1; o = hit[0] + d * 1e-5
        odd += n % 2
    return odd >= 2
OPEN = {}
def open_surface(o):
    if o.name not in OPEN:
        me = o.data if o.type == "MESH" else None
        if me is None:
            OPEN[o.name] = False
        else:
            cnt = {}
            for p in me.polygons:
                vs = list(p.vertices)
                for i in range(len(vs)):
                    e = tuple(sorted((vs[i], vs[(i + 1) % len(vs)])))
                    cnt[e] = cnt.get(e, 0) + 1
            OPEN[o.name] = any(c == 1 for c in cnt.values())
    return OPEN[o.name]

contacts = []      # per frame records
stats = {"frames": 0, "tip_checks": 0}
for f in range(F0, F1 + 1, STEP):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cands = [o for o in cand_objects()]
    boxes = {o.name: world_aabb(o) for o in cands}
    stats["frames"] += 1
    for n in RIGS:
        rig = bpy.data.objects[n]
        root = rig.matrix_world @ rig.pose.bones["root"].head
        if abs(root.x) > 300:          # parked off-set
            continue
        body = bpy.data.objects[n + ".body"]
        be = body.evaluated_get(dg)
        me = be.to_mesh()
        Mb = be.matrix_world.copy()
        for grp, idxs in TIPS[n].items():
            pb = rig.pose.bones[grp]
            h = rig.matrix_world @ pb.head; t = rig.matrix_world @ pb.tail
            ax = (t - h); L = ax.length; ax.normalize()
            pts = []
            for i in idxs:
                p = Mb @ me.vertices[i].co
                if (p - h).dot(ax) / L >= 0.5:
                    pts.append(p)
            if not pts:
                continue
            lo = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            hi = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            best = None
            for o in cands:
                if o == body:
                    continue
                if o.parent == rig and o.name.endswith(".body"):
                    continue
                if not aabb_near((lo, hi), boxes[o.name], NEAR):
                    continue
                tree, M = bvh_for(o, dg, f)
                Mi = M.inverted(); R = M.to_3x3()
                for p in pts:
                    stats["tip_checks"] += 1
                    pl = Mi @ p
                    loc, nrm, idx, dist = tree.find_nearest(pl, 0.05)
                    if loc is None:
                        continue
                    wl = M @ loc; wn = (R @ nrm).normalized()
                    d = (p - wl).length
                    behind = (p - wl).dot(wn) < 0          # behind the nearest face (any depth up to 5 cm)
                    inside = behind and parity_inside(tree, pl)
                    near_back = behind and d < NEAR
                    if near_back and not inside and (p - wl).dot(wn) < -0.0005 and open_surface(o):
                        inside = True          # below an open sheet (ground, cloth): the face normal decides
                    sd = -d if inside else d
                    if best is None or sd < best[0]:
                        best = (sd, o.name)
            if best is not None and best[0] < NEAR:
                sd = best[0]
                st = "INSIDE" if sd < 0 else ("OK" if sd <= 0.003 else "GAP")
                contacts.append(dict(f=f, rig=n, tip=grp, obj=best[1], d_mm=round(sd * 1000, 2), status=st))
        be.to_mesh_clear()
    if f % 50 == 0:
        print("FSCAN", f, len(contacts), flush=True)

# group into runs
runs = {}
for c in contacts:
    k = (c["rig"], c["tip"], c["obj"])
    runs.setdefault(k, []).append(c)
groups = []
for k, cs in runs.items():
    cs.sort(key=lambda c: c["f"])
    cur = [cs[0]]
    for c in cs[1:]:
        if c["f"] - cur[-1]["f"] <= 2 * STEP:
            cur.append(c)
        else:
            groups.append((k, cur)); cur = [c]
    groups.append((k, cur))
G = []
for (rig, tip, obj), cs in groups:
    ds = [c["d_mm"] for c in cs]
    G.append(dict(rig=rig, tip=tip, obj=obj, f0=cs[0]["f"], f1=cs[-1]["f"], n=len(cs), min_mm=min(ds), max_mm=max(ds),
                  inside=sum(1 for c in cs if c["status"] == "INSIDE"), gap=sum(1 for c in cs if c["status"] == "GAP"),
                  inside_frames=[c["f"] for c in cs if c["status"] == "INSIDE"][:40]))
G.sort(key=lambda g: (g["f0"], g["rig"], g["tip"]))
summ = dict(frames=stats["frames"], step=STEP, contact_frames=len(contacts),
            inside=sum(1 for c in contacts if c["status"] == "INSIDE"),
            gap=sum(1 for c in contacts if c["status"] == "GAP"),
            ok=sum(1 for c in contacts if c["status"] == "OK"), groups=len(G))
json.dump(dict(summary=summ, groups=G, contacts=contacts), open(OUT, "w"))
print("FSCAN_SUMMARY", json.dumps(summ))
for g in G:
    print("FGROUP", g["rig"], g["tip"], g["obj"], g["f0"], g["f1"], "min", g["min_mm"], "max", g["max_mm"], "inside", g["inside"], "gap", g["gap"])
