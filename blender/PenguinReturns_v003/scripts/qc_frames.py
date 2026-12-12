"""Per-frame framing QC of the packed or working file (no render).
blender --factory-startup -b file.blend --python qc_frames.py -- out.json [f0 f1]
For every frame it records whether the man's head and the penguin are in frame, head cuts, lens blockers
(ray from the lens to the subject hits another object), the penguin at the surface over open water,
the camera turn per frame, and hidden relocations. Prints the fault ranges."""
import bpy, sys, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera
f0 = int(a[1]) if len(a) > 1 else sc.frame_start; f1 = int(a[2]) if len(a) > 2 else sc.frame_end
MAN, PENG, SAND = O["Man"], O["Peng"], O["Sand"]
SKIP = ("Sea", "UW_Dome", "Spl_", "Bub_", "TubFoam", "TubWater", "SunDisc", "School", "DropShape")
def owner(o):
    while o is not None:
        if o.name in ("Man", "Peng"): return o.name
        o = o.parent
    return None
def wb(rig, b, tail=False):
    pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def inview(p, m=0.0):
    v = world_to_camera_view(sc, cam, p); return v.z > 0 and m < v.x < 1 - m and m < v.y < 1 - m, v
def blocker(dg, origin, target, me):
    d = target - origin; L = d.length; d.normalize(); o = origin.copy(); travelled = 0.0
    for _ in range(6):
        hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, d, distance=L - travelled)
        if not hit: return None
        t = (loc - o).length; travelled += t
        if owner(ob) == me: return None
        if ob.name.startswith(SKIP) or owner(ob) is not None:
            o = loc + d * 0.01; travelled += 0.01; continue
        if travelled < L - 0.15: return ob.name
        return None
    return None
def sand_z(x, y):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, 5.0)), Vector((0, 0, -1)), distance=20)
    # the first hit may be a prop; walk down to the sand
    o = Vector((x, y, 5.0))
    for _ in range(6):
        hit, loc, n, i, ob, m = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=20)
        if not hit: return -9.0
        if ob.name == "Sand": return loc.z
        o = loc - Vector((0, 0, 0.01))
    return -9.0
rows = []; prevq = None; prevM = prevP = None
for f in range(f0, f1 + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    cp = cam.matrix_world.translation.copy(); q = cam.matrix_world.to_quaternion()
    turn = 0.0 if prevq is None else math.degrees(prevq.rotation_difference(q).angle)
    prevq = q
    mh = wb(MAN, "head"); mt = wb(MAN, "head", True); mr = wb(MAN, "root"); mf = mr - Vector((0, 0, 0.85))
    ph = wb(PENG, "head").lerp(wb(PENG, "head", True), 0.5); pr = wb(PENG, "root"); pc = wb(PENG, "chest")
    face_in, vf = inview(mh.lerp(mt, 0.5), 0.02)
    top_in, vt = inview(mt + Vector((0, 0, 0.04)), 0.0)
    hip_in, vh = inview(mr, 0.0)
    peng_in, vp = inview(pc, 0.03); pengh_in, _ = inview(ph, 0.0)
    mdist = (mh - cp).length; pdist = (pc - cp).length
    r = dict(f=f, turn=round(turn, 1), face=face_in, top=top_in, hip=hip_in, peng=peng_in or pengh_in,
             md=round(mdist, 2), pd=round(pdist, 2), uw=cp.z < -0.12)
    # head cut: the man is the subject (big in frame) and his body shows but his head top is outside
    r["headcut"] = hip_in and not top_in and mdist < 6.0 and vh.z > 0
    r["nosubj"] = not ((face_in and mdist < 14) or (peng_in and pdist < 9))
    bl = []
    if face_in: b = blocker(dg, cp, mh.lerp(mt, 0.5), "Man"); bl += [b] if b else []
    if peng_in: b = blocker(dg, cp, pc, "Peng"); bl += [b] if b else []
    r["block"] = bl
    sz = sand_z(pr.x, pr.y) if peng_in else 0.0
    r["onwater"] = bool(peng_in and not r["uw"] and sz < -0.20 and pr.z > -0.30 and pdist < 9)
    if prevM is not None:
        if (mr - prevM).length > 0.25: r["jumpM"] = True
        if (pr - prevP).length > 0.25: r["jumpP"] = True
    prevM, prevP = mr.copy(), pr.copy()
    rows.append(r)
json.dump(rows, open(OUT, "w"))
def ranges(key, test=None):
    fr = [r["f"] for r in rows if (test(r) if test else r.get(key))]
    out = [];
    for x in fr:
        if out and x == out[-1][1] + 1: out[-1][1] = x
        else: out.append([x, x])
    return out
print("QC whip(>8deg)", ranges(None, lambda r: r["turn"] > 8))
print("QC nosubj", ranges("nosubj"))
print("QC headcut", ranges("headcut"))
print("QC onwater", ranges("onwater"))
print("QC block", ranges(None, lambda r: r["block"]), sorted({b for r in rows for b in r["block"]}))
print("QC jumpM", [r["f"] for r in rows if r.get("jumpM")], "jumpP", [r["f"] for r in rows if r.get("jumpP")])
print("QC_DONE", len(rows))
