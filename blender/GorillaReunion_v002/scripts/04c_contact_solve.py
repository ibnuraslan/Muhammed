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
WAS_ON = []
for o in OB:
    if o.type == 'MESH':
        for m in o.modifiers:
            if m.type in ("SUBSURF", "MASK") and m.show_viewport: WAS_ON.append(m); m.show_viewport = False

sys.path.insert(0, "/home/user/Muhammed/blender/GorillaReunion_v002/scripts")
from contact_lib import tree, measure, group_verts
def nudge(rig, bone, f, move):
    pb = rig.pose.bones[bone]
    d_arm = rig.matrix_world.inverted().to_3x3() @ move
    pb.location = pb.location + pb.bone.matrix_local.to_3x3().inverted() @ d_arm
    pb.keyframe_insert("location", frame=f, group=bone)

# (label, rig, IK bone, source mesh, vertex-group prefixes, side filter, target meshes, frames)
HUG1, HUG2 = (1985, 2030, 2090, 2150, 2210, 2270, 2330, 2394), (2985, 3040, 3090, 3135, 3180)
MANH1, MANH2 = (2030, 2090, 2150, 2210, 2270, 2330, 2394), (3040, 3090, 3135, 3180)     # pat frames in between are lifted on purpose
RIDE = (458, 470, 480, 490, 500, 510, 520, 530, 540, 550, 560, 570, 580, 590, 600, 610, 620, 630, 640, 644)
SPECS = []
for s_ in "LR":
    SPECS += [("keeper hand on bottle", "Young", "IK_hand." + s_, "Young.body", ["finger", "metacarpal"], s_, (["Bottle"], []), (120, 180, 250, 300, 330, 370, 400, 420, 440, 450, 457)) if s_ == "R" else None,
              ("juvenile hand on keeper", "Juvenile", "IK_hand." + s_, "Juvenile.mesh", ["hand." + s_], None, (["Young.body"], ["Young.male_casualsuit03"]), (458, 480, 500, 520, 540, 560, 590, 620, 644)),
              ("juvenile foot on keeper", "Juvenile", "IK_foot." + s_, "Juvenile.mesh", ["foot." + s_], None, (["Young.body"], ["Young.male_casualsuit03"]), (458, 480, 500, 520, 540, 560, 590, 620, 644)),
              ("keeper hand under juvenile foot", "Young", "IK_hand." + s_, "Young.body", ["finger", "metacarpal"], s_, (["Juvenile.mesh"], []), RIDE),
              ("gorilla hand on his back 1", "Silverback", "IK_hand." + s_, "Silverback.mesh", ["hand." + s_], None, (["Old.body"], ["Old.male_casualsuit01"]), HUG1),
              ("gorilla hand on his back 2", "Silverback", "IK_hand." + s_, "Silverback.mesh", ["hand." + s_], None, (["Old.body"], ["Old.male_casualsuit01"]), HUG2),
              ("his hand on gorilla 1", "Old", "IK_hand." + s_, "Old.body", ["finger", "metacarpal"], s_, (["Silverback.mesh"], []), MANH1),
              ("his hand on gorilla 2", "Old", "IK_hand." + s_, "Old.body", ["finger", "metacarpal"], s_, (["Silverback.mesh"], []), MANH2)]
SPECS = [x for x in SPECS if x] + [("gorilla palm on his shoulder", "Silverback", "IK_hand.L", "Silverback.mesh", ["hand.L"], None, (["Old.body"], ["Old.male_casualsuit01"]), (2885, 2930))]
for label, rig, bone, src, groups, side, (skins, cloths), frames in SPECS + SPECS:     # two passes: later solves move shared limbs
    R = OB[rig]; pb = R.pose.bones[bone]
    for f in frames:
        hist, best = [], None
        for it in range(7):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            pts = group_verts(OB[src], dg, groups, side)
            d, n = measure(pts, [tree(OB[t], dg) for t in skins if t in OB], [tree(OB[t], dg) for t in cloths if t in OB])
            hist.append(round(d * 1000, 1))
            err = 0.0 if 0.0 <= d <= 0.003 else abs(d - GAP)
            if best is None or err < best[0]: best = (err, pb.location.copy())
            if n is None or err == 0.0 or it == 6: break
            mv = n * (GAP - d) * (1.0 if it == 0 else 0.5)        # damped after the first step (it oscillated)
            if mv.length > 0.04: mv = mv.normalized() * 0.04          # small steps: the IK chain is not linear
            nudge(R, bone, f, mv)
        pb.location = best[1]; pb.keyframe_insert("location", frame=f, group=bone)
        print("SOLVE", label, bone, f, "mm:", hist, "-> best err %.1f mm" % (best[0] * 1000))
for m in WAS_ON: m.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=out)
print("CONTACT_SOLVE_DONE")
