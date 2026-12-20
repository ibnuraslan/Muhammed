"""Per-frame BVHTree penetration check (director rule: nothing may pass through anything).

    blender -b 07_Animation/_shot_030.blend -P 07_Animation/penetration_check.py -- 030 [--step 2] [--tol 0.01]
    (seq01_lower.py also calls run() after setting up shots 030/040 and refuses to render a failing shot)

For every frame on twos, each checked object is evaluated (armature-deformed) into world space and put in a BVHTree.
Pairs whose boxes overlap are tested with BVHTree.overlap(); for overlapping pairs, A's vertices are pushed onto B's
surface (find_nearest) and count as INSIDE when they lie behind B's face normal. The penetration depth is that
distance (only against CLOSED bodies; open shells such as the can's label sleeve are tested the other way round,
their vertices against the closed hand). A pair FAILS when at least MIN_HITS vertices are deeper than tol (default 1 cm). Requiring several hits
filters single stray vertices behind open cloth edges, which are not real intersections.

Checked:
  030  every walker (W##_*), Mara, every carried sack (not against its own carrier), the foundry gate, and street
       furniture (wood / iron / rust / sacks above the cobbles).
  040  each jointed hand (all its segments) against the bird parts, the wings, the bench plank, the other hand and
       Elias's body. The wrist stub, and hand vertices within 4 cm of the wrist, are skipped against the body: the hand
       is meant to emerge from inside the sleeve cuff.
"""
import sys, math, time
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MIN_HITS = 3


def _world_mesh(ob, dg, poly_filter=None):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons if poly_filter is None or poly_filter(p, verts)]
    ev.to_mesh_clear()
    return verts, polys


class Body:
    def __init__(self, name, objs, group, static=False, poly_filter=None, skip=(), closed=True):
        self.name, self.objs, self.group, self.static = name, objs, group, static
        self.closed = closed    # open shells (a label sleeve, a rim band) have no inside: only test THEIR verts against others
        self.poly_filter, self.skip = poly_filter, set(skip)
        self.tree = None; self.verts = []; self.lo = self.hi = None
        self.cuff = None        # world point: the sleeve cuff zone (wrist) is allowed to overlap the hand

    def build(self, dg):
        if self.static and self.tree is not None: return
        V, P = [], []
        for o in self.objs:
            v, p = _world_mesh(o, dg, self.poly_filter)
            off = len(V); V += v; P += [tuple(i + off for i in f) for f in p]
        if self.poly_filter:          # keep only vertices used by kept polygons
            used = sorted({i for f in P for i in f}); remap = {o: n for n, o in enumerate(used)}
            V = [V[i] for i in used]; P = [tuple(remap[i] for i in f) for f in P]
        self.verts = V
        if self.name in ("HandL", "HandR"):
            w = bpy.data.objects.get(f"ElHand_{self.name[-1]}")
            self.cuff = w.matrix_world.translation.copy() if w else None
        self.tree = BVHTree.FromPolygons(V, P, epsilon=0.0) if P else None
        if V:
            self.lo = Vector((min(v.x for v in V), min(v.y for v in V), min(v.z for v in V)))
            self.hi = Vector((max(v.x for v in V), max(v.y for v in V), max(v.z for v in V)))


def _boxes(a, b, pad=0.01):
    return all(a.lo[i] - pad <= b.hi[i] and b.lo[i] - pad <= a.hi[i] for i in range(3))


RAYS = (Vector((0.577, 0.578, 0.577)).normalized(), Vector((-0.61, 0.33, -0.72)).normalized(), Vector((0.21, -0.93, 0.30)).normalized())


def _inside(tree, v, max_hits=64):
    """ray parity in three directions, majority vote: robust where the nearest-face normal test is ambiguous (at
    edges and rims, a point beside a cap ring can sit 'behind' the cap plane while being outside the solid)"""
    odd = 0
    for d in RAYS:
        o = v.copy(); n = 0
        for _ in range(max_hits):
            hit = tree.ray_cast(o, d, 5.0)
            if hit[0] is None: break
            n += 1; o = hit[0] + d * 1e-5
        odd += n & 1
    return odd >= 2


CUFF_R = 0.04   # hand emerges from the sleeve: the first 4 cm past the wrist may sit inside the cuff


def _depth(a, b, tol):
    """vertices of a inside b deeper than tol -> (count, max depth)"""
    n = 0; mx = 0.0; at = None
    cuff = a.cuff if b.name == "EliasBody" else (b.cuff if a.name == "EliasBody" else None)
    lo, hi = b.lo - Vector((0.05,) * 3), b.hi + Vector((0.05,) * 3)
    for v in a.verts:
        if not (lo.x <= v.x <= hi.x and lo.y <= v.y <= hi.y and lo.z <= v.z <= hi.z): continue
        if cuff is not None and (v - cuff).length < CUFF_R: continue
        hit = b.tree.find_nearest(v, 0.06)
        if hit[0] is None: continue
        loc, nor, _, d = hit
        if (v - loc).dot(nor) < 0 and d > tol and _inside(b.tree, v):
            n += 1
            if d > mx: mx = d; at = v.copy()
    _depth.at = at
    return n, mx


def check(bodies, frames, tol=0.01, log=print):
    sc = bpy.context.scene
    fails = []; worst = 0.0
    for f in frames:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for b in bodies: b.build(dg)
        live = [b for b in bodies if b.tree is not None]
        for i, a in enumerate(live):
            for b in live[i + 1:]:
                if a.group == b.group and a.group is not None: continue
                if a.static and b.static: continue
                if b.name in a.skip or a.name in b.skip: continue
                if not _boxes(a, b): continue
                if not a.tree.overlap(b.tree): continue
                n1, m1 = _depth(a, b, tol) if b.closed else (0, 0.0); at1 = _depth.at if b.closed else None
                n2, m2 = _depth(b, a, tol) if a.closed else (0, 0.0); at2 = _depth.at if a.closed else None
                at = at1 if m1 >= m2 else at2
                n, m = max(n1, n2), max(m1, m2)
                worst = max(worst, m if n >= MIN_HITS else 0.0)
                if n >= MIN_HITS:
                    fails.append((f, a.name, b.name, n, m))
                    log(f"PENFAIL f{f:04d} {a.name} x {b.name}: {n} verts, depth {m * 100:.1f} cm at "
                        + (f"({at.x:.3f}, {at.y:.3f}, {at.z:.3f})" if at is not None else "?"))
    log(f"PENCHECK {len(frames)} frames, {len(fails)} failing pairs, worst {worst * 100:.2f} cm (tol {tol * 100:.1f} cm)")
    return fails


# ------------------------------------------------------------------ shot configs
def _armature_meshes(prefix_rig):
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render: continue
        for m in o.modifiers:
            if m.type == "ARMATURE" and m.object and m.object.name.startswith(prefix_rig): out.append(o)
    return out


def bodies_030():
    B = []
    rigs = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name[:1] == "W" and o.name[1:3].isdigit() and not o.hide_render:
            arm = next((m.object for m in o.modifiers if m.type == "ARMATURE"), None)
            B.append(Body(o.name, [o], None)); rigs[o.name] = arm
    hero = bpy.data.collections.get("Heroes")
    if hero:
        for o in hero.all_objects:
            if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) and not o.hide_render:
                B.append(Body("Mara", [o], None))
    for o in bpy.data.objects:      # carried sacks: not against their own carrier
        if o.name.startswith("Sack_") and not o.hide_render:
            rig = o.parent
            own = [b.name for b in B if rigs.get(b.name) is rig]
            B.append(Body(o.name, [o], None, skip=own))

    def street(p, V):
        c = sum((V[i] for i in p.vertices), Vector()) / len(p.vertices)
        return c.z > 0.15 and abs(c.x) < 5.6 and -8.0 < c.y < 22.0
    for nm in ("Set_gateiron", "Set_wood", "Set_iron", "Set_rust", "Set_sack"):
        o = bpy.data.objects.get(nm)
        if o: B.append(Body(nm, [o], "set", static=True, poly_filter=street))
    return B


def bodies_040():
    B = []
    for s in "LR":
        parts = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("ElF_", "ElPalm_", "ElThenar_", "ElKnuckle_", "ElNail_"))
                 and o.name.split("_")[1] == s]
        B.append(Body(f"Hand{s}", parts, f"hand{s}"))
        w = bpy.data.objects.get(f"ElWrist_{s}")
        if w: B.append(Body(f"Wrist{s}", [w], f"hand{s}", skip=("EliasBody",)))
    bird = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Bird_") and not o.name.startswith("Bird_wing")]
    for o in bird: B.append(Body(o.name, [o], "bird", closed=not o.name.startswith(("Bird_label", "Bird_rim"))))
    for nm in ("Bird_wingL", "Bird_wingR"):
        o = bpy.data.objects.get(nm)
        if o: B.append(Body(nm, [o], "bird"))
    el = _armature_meshes("elias")
    if el: B.append(Body("EliasBody", el, None, skip=("WristL", "WristR")))
    hold = bpy.data.objects["Bird_root"].matrix_world.translation.copy()

    def bench(p, V):
        c = sum((V[i] for i in p.vertices), Vector()) / len(p.vertices)
        return (c.xy - hold.xy).length < 0.6 and c.z < hold.z
    for nm in ("Set_wood", "Set_wood2", "Set_rust", "Set_iron"):
        o = bpy.data.objects.get(nm)
        if o: B.append(Body(f"Bench:{nm}", [o], "set", static=True, poly_filter=bench))
    return B


def run(shot, frames, tol=0.01, log=print):
    t0 = time.time()
    bodies = bodies_030() if shot == "030" else bodies_040()
    log(f"PENCHECK {shot}: {len(bodies)} bodies: " + ", ".join(b.name for b in bodies[:12]) + (" ..." if len(bodies) > 12 else ""))
    fails = check(bodies, frames, tol, log)
    log(f"PENCHECK {shot} took {time.time() - t0:.0f}s")
    return fails


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    shot = a[0]
    step = int(a[a.index("--step") + 1]) if "--step" in a else 2
    tol = float(a[a.index("--tol") + 1]) if "--tol" in a else 0.01
    sc = bpy.context.scene
    fails = run(shot, list(range(sc.frame_start, sc.frame_end + 1, step)), tol)
    sys.exit(1 if fails else 0)
