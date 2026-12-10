"""Per-frame camera checks on the delivered file:
CLEAR  camera within 0.12 m of any surface (26 ray directions)
BLOCK  >15% of a 9x16 view-ray grid hits something within 0.4 m of the lens (lens blocker)
NOPERSON runs: frames where no character point (head, chest, pelvis, hands) is in frame AND unoccluded; flash frames count as no-person
ROT    camera rotation per frame (deg); WHIP runs = consecutive frames > 4 deg/frame
usage: blender -b f.blend --python camcheck.py -- out.json [step]"""
import bpy, sys, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; step = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene; cam = sc.camera
RIGS = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name != "Horse"]
PTS = ("head", "spine03", "spine01", "pelvis", "wrist.L", "wrist.R", "neck01")
kids = {r.name: {c.name for c in r.children} for r in RIGS}
dirs = [Vector((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
flash = set()
for t in (893, 1131):
    flash |= set(range(t - 5, t + 5))
res = {"clear": [], "block": [], "noperson": [], "rot": {}}
prevq = None
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    c = cam.matrix_world.translation.copy(); M = cam.matrix_world.to_3x3()
    q = cam.matrix_world.to_quaternion()
    if prevq is not None: ang = math.degrees(prevq.rotation_difference(q).angle); res["rot"][f] = round(min(ang, 360 - ang) / step, 2)
    prevq = q
    mind = 9
    for d in dirs:
        hit, loc, n, i, ob, _ = sc.ray_cast(dg, c, d, distance=0.5)
        if hit and ob.name != "CAM_FlashCard": mind = min(mind, (loc - c).length)
    if mind < 0.12: res["clear"].append((f, round(mind, 3)))
    # view rays
    cd = cam.data; fr = cd.view_frame(scene=sc)
    near = 0; tot = 0
    for ix in range(9):
        for iy in range(16):
            u, v = (ix + 0.5) / 9, (iy + 0.5) / 16
            p = fr[2].lerp(fr[1], u); p2 = fr[3].lerp(fr[0], u); pp = p.lerp(p2, v)   # cam space
            d = (M @ pp).normalized()
            hit, loc, n, i, ob, _ = sc.ray_cast(dg, c + d * 0.04, d, distance=0.4)
            tot += 1
            if hit and ob.name != "CAM_FlashCard": near += 1
    if near / tot > 0.15: res["block"].append((f, round(near / tot, 2)))
    person = False
    if f not in flash:
        for r in RIGS:
            if r.matrix_world.translation.length > 1 and False: pass
            for b in PTS:
                pb = r.pose.bones.get(b)
                if not pb: continue
                p = r.matrix_world @ pb.head
                if abs(p.x) > 260: break
                v = world_to_camera_view(sc, cam, p)
                if not (0.02 < v.x < 0.98 and 0.02 < v.y < 0.98 and v.z > 0.1): continue
                d = (p - c); L = d.length; d.normalize()
                hit, loc, n, i, ob, _ = sc.ray_cast(dg, c + d * 0.05, d, distance=L)
                if (not hit) or ob.name in kids[r.name] or (loc - c).length > L - 0.25:
                    person = True; break
            if person: break
    if not person: res["noperson"].append(f)
def runs(fs, gap):
    o = []; 
    for f in fs:
        if o and f - o[-1][1] <= gap: o[-1][1] = f
        else: o.append([f, f])
    return o
np_runs = [r for r in runs(res["noperson"], step) if (r[1] - r[0] + step) > 0]
print("CLEAR", len(res["clear"]), runs([x[0] for x in res["clear"]], step)[:20], min([x[1] for x in res["clear"]], default=None))
print("BLOCK", len(res["block"]), runs([x[0] for x in res["block"]], step)[:20])
print("NOPERSON runs (frames)", [(r[0], r[1], r[1] - r[0] + step) for r in np_runs])
print("NOPERSON longest", max([r[1] - r[0] + step for r in np_runs], default=0))
rot = res["rot"]; fast = sorted(f for f, v in rot.items() if v > 4.0)
print("ROT max", max(rot.values()), "at", max(rot, key=rot.get), "WHIP runs >4deg/f", [(r[0], r[1], r[1] - r[0] + step) for r in runs(fast, step)])
json.dump(res, open(out, "w"))
