"""Shared fingertip-contact geometry for finger_scan.py and the finger fixers (exec'd, not imported).

Expects: bpy, Vector, BVHTree in scope.
  build_info()              per character: body object, fingertip vertex lists per (side, finger), polygon filters
  frame_surfaces(f, ...)    renderable meshes near a hand at the current frame
  tip_points(I, s)          evaluated world positions of the distal-phalanx skin verts (MASK/SUBSURF off)
  signed(tree, solid, p)    (signed distance, nearest point): negative = inside
Inside/outside: bodies, clothes and props use ray-crossing parity over 3 directions (robust to flipped normals and
open hems); terrain, floors, table tops and set pieces use the face normal.
Only skin verts of the MPFB "body" vertex group count (helper cubes and joint helpers are ignored).
"""
ARM_GROUPS = ("upperarm", "lowerarm", "wrist", "metacarpal", "finger", "clavicle", "shoulder")
SKIP_SURF = ("Water", "Ripple", "Macro_Dome", "high-poly", "teeth", "tongue", "eyebrow", "eyelashes", "ponytail", "afro", "hair", "Flame")
DIRS = [Vector((0.31, 0.52, 0.80)).normalized(), Vector((-0.67, 0.21, -0.71)).normalized(), Vector((0.12, -0.93, 0.35)).normalized()]

def _dominant(o, bones):
    gi = {g.index: g.name for g in o.vertex_groups}
    out = {}
    for v in o.data.vertices:
        gs = [g for g in v.groups if gi[g.group] in bones and g.weight > 0]
        if gs: out[v.index] = gi[max(gs, key=lambda x: x.weight).group]
    return out

def build_info():
    sc = bpy.context.scene
    chars = [o for o in bpy.data.objects if o.type == 'ARMATURE' and any(c.name.endswith(".body") for c in o.children)]
    info = {}
    for arm in chars:
        body = next(c for c in arm.children if c.name.endswith(".body"))
        for m in body.modifiers:
            if m.type != 'ARMATURE': m.show_viewport = False
        bones = set(arm.data.bones.keys())
        dom = _dominant(body, bones)
        bg = body.vertex_groups.get("body")
        skin = set(range(len(body.data.vertices))) if bg is None else \
            {v.index for v in body.data.vertices if any(g.group == bg.index and g.weight > 0 for g in v.groups)}
        tips = {}
        armv = {"L": set(), "R": set()}
        for i, nm in dom.items():
            if i not in skin: continue
            if nm.startswith("finger") and nm[7:9] == "-3":
                tips.setdefault((nm[-1], nm[:7]), []).append(i)
            if any(nm.startswith(p) for p in ARM_GROUPS) and nm[-2:] in (".L", ".R"): armv[nm[-1]].add(i)
        polys = {sd: [p.index for p in body.data.polygons if all(i in skin for i in p.vertices) and not any(i in armv[sd] for i in p.vertices)] for sd in "LR"}
        # clothes: drop the faces that move with this side's arm (sleeves/cuffs), they travel with the hand
        cl = {}
        for c in arm.children:
            if c == body or c.type != 'MESH' or any(s in c.name for s in SKIP_SURF): continue
            d2 = _dominant(c, bones)
            av = {sd: {i for i, nm in d2.items() if any(nm.startswith(p) for p in ARM_GROUPS) and nm.endswith("." + sd)} for sd in "LR"}
            cl[c.name] = {sd: [p.index for p in c.data.polygons if not any(i in av[sd] for i in p.vertices)] for sd in "LR"}
        info[arm.name] = dict(arm=arm, body=body, tips=tips, polys=polys, clothes=cl)
    bpy.context.evaluated_depsgraph_get().update()
    return chars, info

def held_map(chars):
    held = {}
    for o in bpy.data.objects:
        for c in getattr(o, "constraints", []):
            if c.type == 'CHILD_OF' and c.target in chars and c.subtarget.startswith("wrist.") and c.influence > 0:
                held.setdefault((c.target.name, c.subtarget[-1]), []).append(o.name)
                for ch in o.children: held[(c.target.name, c.subtarget[-1])].append(ch.name)
    return held

_RENDERABLE = {}
def _lc_visible(lc, o):
    if lc.exclude or lc.collection.hide_render: return False
    if o.name in lc.collection.objects: return True
    return any(_lc_visible(ch, o) for ch in lc.children)
def visible(o):
    if o.hide_render or o.hide_viewport: return False
    if o.name not in _RENDERABLE:
        _RENDERABLE[o.name] = _lc_visible(bpy.context.view_layer.layer_collection, o)
    return _RENDERABLE[o.name]

def world_bb(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))
def overlap(a0, a1, b0, b1, pad):
    return all(a0[i] - pad <= b1[i] and b0[i] - pad <= a1[i] for i in range(3))

def is_solid(o):
    """'prop': parity only (closed props, unreliable normals); 'char': parity AND normal (bodies/clothes: open hems
    fool parity, the outward normals are reliable); False: normal only (terrain, floors, table tops, set pieces)"""
    in_props = lambda x: any(c.name == "PROPS" for c in x.users_collection)
    if in_props(o) or (o.parent is not None and in_props(o.parent)): return "prop"
    if o.parent is not None and o.parent.type == 'ARMATURE': return "char"
    return False

def bvh_of(o, dg, polys=None):
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    M = o.matrix_world
    verts = [M @ v.co for v in me.vertices]
    if polys is None: faces = [tuple(p.vertices) for p in me.polygons]
    elif len(me.polygons) == len(o.data.polygons): faces = [tuple(me.polygons[i].vertices) for i in polys]
    else: faces = [tuple(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    return BVHTree.FromPolygons(verts, faces, all_triangles=False) if faces else None

def _crossings(tree, p, d):
    n = 0; o = p.copy()
    for _ in range(40):
        loc, nrm, idx, dist = tree.ray_cast(o, d, 10.0)
        if loc is None: break
        n += 1; o = loc + d * 1e-5
    return n
def signed(tree, solid, p, radius=0.06):
    r = tree.find_nearest(p, radius)
    if r[0] is None: return None, None
    loc, nrm, _, d = r
    behind = (p - loc).dot(nrm) < 0
    if solid == "prop": inside = sum(_crossings(tree, p, dd) % 2 for dd in DIRS) >= 2
    elif solid == "char": inside = behind and sum(_crossings(tree, p, dd) % 2 for dd in DIRS) >= 2
    else: inside = behind
    return (-d if inside else d), loc

def tip_points(I, s, dg):
    body = I["body"]; be = body.evaluated_get(dg); me = be.to_mesh(); M = body.matrix_world
    if len(me.vertices) != len(body.data.vertices):
        be.to_mesh_clear(); dg.update(); be = body.evaluated_get(dg); me = be.to_mesh()
    out = None
    if len(me.vertices) == len(body.data.vertices):
        out = {fing: [M @ me.vertices[i].co for i in idx] for (sd, fing), idx in I["tips"].items() if sd == s}
    be.to_mesh_clear()
    return out

class Surfaces:
    """per-frame cache of BVH trees; `exclude` = object names to skip (e.g. the prop this hand holds)"""
    def __init__(self, info, dg):
        self.info = info; self.dg = dg; self.trees = {}
        self.objs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and visible(o) and not any(x in o.name for x in SKIP_SURF)]
        self.bbs = {o.name: world_bb(o) for o in self.objs}
    def near(self, lo, hi, pad):
        return [o for o in self.objs if overlap(lo, hi, *self.bbs[o.name], pad)]
    def tree(self, o, arm_name, s):
        I = self.info.get(arm_name)
        own = I is not None and o.parent == I["arm"]
        key = o.name + ("#" + s if own else "")
        if key not in self.trees:
            if own and o == I["body"]: self.trees[key] = bvh_of(o, self.dg, I["polys"][s])
            elif own and o.name in I["clothes"]: self.trees[key] = bvh_of(o, self.dg, I["clothes"][o.name][s])
            else: self.trees[key] = bvh_of(o, self.dg)
        return self.trees[key]
    def drop(self, names):
        for k in list(self.trees):
            if k.split("#")[0] in names: del self.trees[k]

def tip_report(I, s, surf, pts_by_finger, exclude=(), near=0.008):
    """{finger: (d, surface_name, tip_point, nearest_point)} for the closest/deepest surface of each fingertip"""
    out = {}
    arm_name = I["arm"].name
    for fing, pts in pts_by_finger.items():
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        best = (1.0, None, None, None)
        for o in surf.near(lo, hi, near):
            if o.name in exclude: continue
            t = surf.tree(o, arm_name, s)
            if t is None: continue
            solid = is_solid(o)
            for p in pts:
                d, loc = signed(t, solid, p)
                if d is not None and d < best[0]: best = (d, o.name, p, loc)
        if best[1] is not None and best[0] <= near: out[fing] = best
    return out
