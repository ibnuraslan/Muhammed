"""MountainTunnel v004, step 2: restage the three shots that had no person on screen (one continuous camera, no
stretch over 0.7 s without a person), and the logo windows.
blender -b --factory-startup s1_look.blend --python 02_restage.py -- out.blend

Nothing is time-stretched. Every new stretch of animation is an exact 1x copy of animation already in the film:
- 6a (986-1150) "The nearest hospital was on the other side of the mountain"
    * the wife stays lying where she fell (her 5d state at f985 held) for 986-1086
    * V1 and V2 walk across the hospital forecourt toward the door: their own 13a walk (f1825-1888), 1x,
      moved 55 m north, for 1087-1150
- 7b (1232-1378) "stretched more than 40 miles": the 7a stretcher drag keeps going (02b_drag.py)
- 10a (1562-1627) "22 years": the 10b strike in the gorge, 1x, seamless loop that runs straight into 10b; the sun
  swings once round the sky (a time-lapse of the days passing), ending exactly where it started
- logos: Logo_Hospital (on the hospital crate) only in 13c (hopeful final beat, 103 frames = 1.7 s); the village
  crate logo stays as in v003 (3a + 4a); never in the sad beats 5-8
"""
import bpy, sys, math
from mathutils import Vector as V

OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
LOG = []

def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out

def anim_ids():
    ids = list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.node_groups) + \
          [m.node_tree for m in bpy.data.materials if m.node_tree] + list(bpy.data.materials)
    return [i for i in ids if fcurves(i)]

def copy_window(idbs, d0, d1, src, offset=None):
    """For every F-curve of idbs: frames d0..d1 get the value the curve has at src(d) (1x, frame by frame).
    offset(name, d) -> Vector added to an object's location. The frame before d0 and after d1 keep their old
    values, with a constant (stepped) change at the window edges, so nothing slides into or out of the window."""
    seen = set()
    for idb in idbs:
        for fc in fcurves(idb):
            if fc.as_pointer() in seen:
                continue
            seen.add(fc.as_pointer())
            vals = {d: fc.evaluate(src(d)) for d in range(d0, d1 + 1)}
            before, after = fc.evaluate(d0 - 1), fc.evaluate(d1 + 1)
            if offset and isinstance(idb, bpy.types.Object) and fc.data_path == "location":
                for d in vals:
                    vals[d] += offset(idb.name, d)[fc.array_index]
            for i in reversed([i for i, k in enumerate(fc.keyframe_points) if d0 - 1.5 < k.co.x < d1 + 1.5]):
                fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
            step = "hide" in fc.data_path
            k = fc.keyframe_points.insert(d0 - 1, before, options={"FAST"}); k.interpolation = "CONSTANT"
            for d, v in vals.items():
                k = fc.keyframe_points.insert(d, v, options={"FAST"})
                k.interpolation = "CONSTANT" if (step or d == d1) else "LINEAR"
            k = fc.keyframe_points.insert(d1 + 1, after, options={"FAST"}); k.interpolation = "CONSTANT" if step else "BEZIER"
            fc.update()

def has_keys_in(idb, a, b):
    return any(a <= k.co.x <= b for fc in fcurves(idb) for k in fc.keyframe_points)

def pose_vec(rig, f):
    sc.frame_set(f)
    a = bpy.data.objects[rig]
    root = a.pose.bones["root"].matrix.translation
    v = []
    for b in a.pose.bones:
        if b.name.startswith(("upperleg", "lowerleg", "foot", "upperarm", "lowerarm", "wrist", "spine", "neck", "head", "finger")):
            q = b.matrix.to_quaternion()
            v += [q.w, q.x, q.y, q.z, *(b.matrix.translation - root)]     # root drift (walking) removed
    return v

def best_period(rig, f0, f1, lmin, lmax, anchor):
    """period L whose loop is most seamless: mean pose error of pose(a) vs pose(a+L) over the whole window,
    weighted toward the seam at `anchor`"""
    P = {f: pose_vec(rig, f) for f in range(f0, f1 + 1)}
    best, table = None, []
    for L in range(lmin, lmax + 1):
        errs = [sum((x - y) ** 2 for x, y in zip(P[a], P[a + L])) for a in range(f0, f1 + 1 - L)]
        if len(errs) < 6:
            continue
        # worst mismatch at the seams the loop really uses (anchor and the next 3 frames)
        seam = max(sum((x - y) ** 2 for x, y in zip(P[a], P[a + L])) for a in range(anchor, anchor + 4))
        e = max(errs) + seam
        table.append((L, round(e, 4)))
        if best is None or e < best[0]:
            best = (e, L)
    print("PERIODS", rig, f0, f1, table)
    return best

def rig_pos(rig, f):
    sc.frame_set(f)
    a = bpy.data.objects[rig]
    return a.matrix_world @ a.pose.bones["root"].head

OBJ = bpy.data.objects

# ------------------------------------------------------------------ 10a: the 10b strike, looped into 10a, plus a sun time-lapse
e, L10 = best_period("Man", 1628, 1678, 30, 50, 1628)
chips = [o for o in OBJ if o.name.startswith("Chip") and has_keys_in(o, 1628, 1678)]
ids10 = [OBJ[n] for n in ("Man", "Hammer_10b", "Chisel_10b", "CutFace", "Cutter", "GorgeSky", "Man.beard", "Man.oldhair",
                          "Man.short03")] + chips + [m.node_tree for m in bpy.data.materials if m.node_tree and fcurves(m.node_tree)] + \
        [g for g in bpy.data.node_groups if fcurves(g)]
copy_window(ids10, 1562, 1627, lambda d: 1628 + ((d - 1628) % L10))
LOG.append(f"10a: 10b strike looped, period {L10} (err {e:.4f}), chips {len(chips)}")
sun = OBJ["Sun"]
r0 = sun.rotation_euler.copy()
sun.rotation_mode = "XYZ"
for f, turn in ((1561, 0.0), (1562, 0.0), (1627, 2 * math.pi), (1628, 2 * math.pi)):
    sun.rotation_euler = (r0.x, r0.y, r0.z + turn)
    sun.keyframe_insert("rotation_euler", index=2, frame=f)
for fc in fcurves(sun):
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"
    # after the time-lapse the sun stays where it started (z + 2 pi is the same direction)
LOG.append("10a: sun swings 360 deg about Z over 1562-1627, same direction before and after")

# 7b: the 7a drag keeps going. Its gait cycle (86 frames) is longer than 7a (81), so it cannot loop: 02b_drag.py
# regenerates the drag over 1151-1378 in one piece with the original generator instead.

# ------------------------------------------------------------------ 6a: wife still lying (5d), then V1 + V2 at the hospital
copy_window([OBJ["Wife"]], 986, 1086, lambda d: 985)
DH = V((0.0, 55.0, 0.0))
copy_window([OBJ["V1"], OBJ["V2"]], 1087, 1150, lambda d: d - 1087 + 1825, lambda n, d: DH)
LOG.append("6a: wife holds her f985 pose 986-1086; V1, V2 walk their 13a walk (1825-1888) 55 m north, 1087-1150")

# ------------------------------------------------------------------ map graphics seen from the new low cameras
# RouteLine was a 2.2 m-radius tube 3 m above the road (made for a 600 m-high map). In v004 7b the camera follows the
# man along the road, so it becomes a 15 cm white line lying on the asphalt, still drawing along the whole route.
rl = OBJ["RouteLine"]
rl.location.z = -2.97
rl.data.bevel_depth = 0.15
LOG.append("RouteLine: on the road surface, 0.15 m bevel")
# The blue arrow (village -> hospital, 40 m up) grew while the 6a camera was down at the wife; it now stays hidden
# until the camera lifts off (1050) and grows over the same 72 frames, shifted by +60 (no stretch).
def rekey(o, path, keys, index=None):
    for fc in fcurves(o):
        if fc.data_path != path:
            continue
        for i in reversed([i for i, k in enumerate(fc.keyframe_points) if 985.5 < k.co.x < 1150.5]):
            fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
        for f, v in keys:
            val = v[fc.array_index] if isinstance(v, tuple) else v
            k = fc.keyframe_points.insert(f, val, options={"FAST"})
            k.interpolation = "CONSTANT" if "hide" in path else "BEZIER"
        fc.update()
for n in ("ArrowBlue_Shaft", "ArrowBlue_Head"):
    o = OBJ[n]
    rekey(o, "hide_render", [(986, 1.0), (1050, 0.0)])
    rekey(o, "hide_viewport", [(986, 1.0), (1050, 0.0)])
for n in ("ArrowBlue_Shaft", "ArrowBlue_Head"):
    o = OBJ[n]
    rekey(o, "hide_render", [(986, 1.0), (1030, 0.0)])
    rekey(o, "hide_viewport", [(986, 1.0), (1030, 0.0)])
rekey(OBJ["ArrowBlue_Shaft"], "scale", [(1030, (1, 0.5, 1)), (1034, (1, 0.5, 1)), (1106, (1, 145.0, 1)), (1150, (1, 145.0, 1))])
rekey(OBJ["ArrowBlue_Head"], "location", [(1030, (0, -66.0, 40)), (1034, (0, -66.0, 40)), (1106, (0, 78.5, 40)), (1150, (0, 78.5, 40))])
LOG.append("ArrowBlue: hidden 986-1029, grows 1034-1106 (was 996-1068: shifted +38, same 72 frames)")
# the red X stamps on the crest while the camera is over it (was 1076-1090, shifted -20, same timing)
rekey(OBJ["RedX"], "scale", [(986, (0.01,) * 3), (1056, (0.01,) * 3), (1064, (1.25,) * 3), (1070, (1.0,) * 3), (1150, (1.0,) * 3)])
for n in ("RedX_A", "RedX_B"):
    rekey(OBJ[n], "hide_render", [(986, 1.0), (1056, 0.0)])
    rekey(OBJ[n], "hide_viewport", [(986, 1.0), (1056, 0.0)])
LOG.append("RedX: stamps 1056-1070 (was 1076-1090)")
# 5b: the long skirt's back slit opens when her trailing leg lifts; her stockings now match the skirt red, so the
# slit reads as a fold instead of a grey leg
ms = bpy.data.materials.get("Mother_Stockings")
if ms and ms.node_tree:
    for nd in ms.node_tree.nodes:
        if nd.type == "BSDF_PRINCIPLED":
            for lk in list(nd.inputs["Base Color"].links):
                ms.node_tree.links.remove(lk)
            nd.inputs["Base Color"].default_value = (0.55, 0.06, 0.07, 1.0)
    LOG.append("Mother_Stockings: skirt red")

# ------------------------------------------------------------------ hospital logo only in the final beat (13c)
lh = OBJ["Logo_Hospital"]
for fc in list(fcurves(lh)):
    pass
for f, hide in ((1, True), (1889, False)):
    lh.hide_render = hide; lh.hide_viewport = hide
    lh.keyframe_insert("hide_render", frame=f); lh.keyframe_insert("hide_viewport", frame=f)
for fc in fcurves(lh):
    for k in fc.keyframe_points:
        k.interpolation = "CONSTANT"
LOG.append("Logo_Hospital visible 1889-1991 only")

sc.frame_set(1)
for l in LOG:
    print("RESTAGE", l)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
