"""C17 contact solver (build order: 03 -> 04 -> 04b -> 04c -> 05).
blender -b anim_fx.blend --python 04c_contact_solve.py -- out.blend
For every keyed hand contact: measure the signed distance from the hand's vertices to the touched surface (evaluated
mesh, closest point, sign from its normal) and slide the IK target along that normal until the hand sits 1.5 mm off
the surface (touching, never inside). Four passes per key. contact_scan.py re-checks the result."""
import bpy, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; OB = bpy.data.objects
GAP = 0.0015
for o in OB:
    if o.type == 'MESH':
        for m in o.modifiers:
            if m.type in ("SUBSURF", "MASK") and m.show_viewport: m["_c17_was_on"] = True; m.show_viewport = False

def verts(o, dg, groups, side=None):
    gi = {vg.index for vg in o.vertex_groups if any(vg.name.startswith(g) for g in groups) and (side is None or vg.name.endswith("." + side))}
    e = o.evaluated_get(dg); mw = e.matrix_world
    return [mw @ e.data.vertices[v.index].co for v in o.data.vertices if any(g.group in gi and g.weight > 0.5 for g in v.groups)]

def trees(names, dg):
    ts = []
    for n in names:
        if n not in OB: continue
        e = OB[n].evaluated_get(dg); m = e.to_mesh()
        ts.append(BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons])); e.to_mesh_clear()
    return ts

def measure(pts, ts):
    """(signed distance, surface normal at that point): deepest point if anything is inside, else the closest gap"""
    deep, gap = (0.0, None), (9.0, None)
    for p in pts:
        for t in ts:
            loc, n, i, d = t.find_nearest(p, 0.35)
            if loc is None: continue
            if (p - loc).dot(n) < 0:
                if -d < deep[0]: deep = (-d, n.copy())
            elif d < gap[0]: gap = (d, n.copy())
    return deep if deep[1] is not None else gap

def nudge(rig, bone, f, move):
    pb = rig.pose.bones[bone]
    d_arm = rig.matrix_world.inverted().to_3x3() @ move
    pb.location = pb.location + pb.bone.matrix_local.to_3x3().inverted() @ d_arm
    pb.keyframe_insert("location", frame=f, group=bone)

# (label, rig, IK bone, source mesh, vertex-group prefixes, side filter, target meshes, frames)
HUG1, HUG2 = (1985, 2030, 2200, 2394), (2985, 3040, 3180)
MANH1, MANH2 = (1990, 2030, 2200, 2394), (2990, 3040, 3180)
SPECS = []
for s_ in "LR":
    SPECS += [("keeper hand on bottle", "Young", "IK_hand." + s_, "Young.body", ["finger", "metacarpal"], s_, ["Bottle"], (120, 250, 330, 420, 457)) if s_ == "R" else None,
              ("juvenile hand on keeper", "Juvenile", "IK_hand." + s_, "Juvenile.mesh", ["hand." + s_], None, ["Young.male_casualsuit03", "Young.body"], (458, 540, 644)),
              ("juvenile foot on keeper", "Juvenile", "IK_foot." + s_, "Juvenile.mesh", ["foot." + s_], None, ["Young.male_casualsuit03", "Young.body"], (458, 540, 644)),
              ("gorilla hand on his back 1", "Silverback", "IK_hand." + s_, "Silverback.mesh", ["hand." + s_], None, ["Old.male_casualsuit01", "Old.body"], HUG1),
              ("gorilla hand on his back 2", "Silverback", "IK_hand." + s_, "Silverback.mesh", ["hand." + s_], None, ["Old.male_casualsuit01", "Old.body"], HUG2),
              ("his hand on gorilla 1", "Old", "IK_hand." + s_, "Old.body", ["finger", "metacarpal"], s_, ["Silverback.mesh"], MANH1),
              ("his hand on gorilla 2", "Old", "IK_hand." + s_, "Old.body", ["finger", "metacarpal"], s_, ["Silverback.mesh"], MANH2)]
SPECS = [x for x in SPECS if x] + [("gorilla hand on his hand", "Silverback", "IK_hand.L", "Silverback.mesh", ["hand.L"], None, ["Old.body"], (2885, 2930))]
for label, rig, bone, src, groups, side, tgts, frames in SPECS:
    R = OB[rig]
    for f in frames:
        hist = []
        for it in range(5):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            pts = verts(OB[src], dg, groups, side)
            d, n = measure(pts, trees(tgts, dg))
            hist.append(round(d * 1000, 1))
            if n is None or 0.0 <= d <= 0.003 or it == 4: break
            nudge(R, bone, f, n * (GAP - d))       # inside: d<0 -> push out along n; gap: d>0 -> pull in
        print("SOLVE", label, bone, f, "mm:", hist)
for o in OB:
    if o.type == 'MESH':
        for m in o.modifiers:
            if m.get("_c17_was_on"): m.show_viewport = True; del m["_c17_was_on"]
bpy.ops.wm.save_as_mainfile(filepath=out)
print("CONTACT_SOLVE_DONE")
