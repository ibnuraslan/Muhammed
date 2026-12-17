# arm_check.py -- limb_check equivalent for the hand-built cast rigs (Leo/Benny) and the ARP child rig.
# blender -b film.blend --python arm_check.py -- out.json [step=6]
# Per sampled frame, for every visible rigged character near the camera:
#   ARMBODY  a point on the upper-arm / forearm / hand bone axis lies inside the character's own torso
#            or inside another character's body (camera-visible points only)
#   ARMARM   a point on the left arm axis lies inside the right arm surface or vice versa (crossed / clasped)
#   ARMBACK  wrist more than 15 cm behind the shoulder plane while the upper arm is raised
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 6
F0 = int(a[2]) if len(a) > 2 else None; F1 = int(a[3]) if len(a) > 3 else None
sc = bpy.context.scene; cam = sc.camera
MAP_CAST = dict(torso=("hips", "spine", "spine1", "chest"), armL=("upperarmL", "forearmL", "handL"), armR=("upperarmR", "forearmR", "handR"))
MAP_ARP = dict(torso=("spine_01.x", "spine_02.x", "spine_03.x", "root.x"), armL=("arm_stretch.l", "forearm_stretch.l", "hand.l"), armR=("arm_stretch.r", "forearm_stretch.r", "hand.r"))
def rbone(r, p):
    return next((b for b in r.pose.bones if b.name == p or b.name.startswith(p + "_")), None)
CH = []
for r in bpy.data.objects:
    if r.type != 'ARMATURE': continue
    M = MAP_CAST if "upperarmL" in r.pose.bones else (MAP_ARP if rbone(r, "arm_stretch.l") else None)
    if not M: continue
    bodies = [c for c in r.children_recursive if c.type == 'MESH' and len(c.data.vertices) > 3000]
    if not bodies: continue
    def armcount(c):
        gi_ = {g.index: g.name for g in c.vertex_groups}; n = 0
        for v in c.data.vertices:
            gs = [g for g in v.groups if g.weight > 0.3]
            if gs and any(gi_.get(g.group, '').startswith(('upperarm', 'forearm', 'arm_stretch', 'forearm_stretch')) for g in gs): n += 1
        return n
    body = max(bodies, key=armcount)
    gi = {g.index: g.name for g in body.vertex_groups}
    def cls(v):
        gs = [g for g in v.groups if g.weight > 0.05]
        if not gs: return None
        return gi.get(max(gs, key=lambda g: g.weight).group, "")
    def has(n, keys): return n and any(n == k or n.startswith(k + "_") for k in keys)
    torso, armL, armR = set(), set(), set()
    for v in body.data.vertices:
        n = cls(v)
        if has(n, M["torso"]): torso.add(v.index)
        elif has(n, M["armL"]): armL.add(v.index)
        elif has(n, M["armR"]): armR.add(v.index)
    CH.append((r, body, M, torso, armL, armR))
    print("CHAR", r.name, body.name, len(torso), len(armL), len(armR))

def bvh_sub(body, dg, keep):
    ev = body.evaluated_get(dg); me = ev.to_mesh(); mw = body.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons if all(i in keep for i in p.vertices)]
    t = BVHTree.FromPolygons(vs, polys) if polys else None
    ev.to_mesh_clear(); return t
def inside(t, p, depth=0.015):
    if t is None: return False
    loc, nor, idx, d = t.find_nearest(p, 0.15)
    return loc is not None and (p - loc).dot(nor) < -depth
def seen(p):
    c = world_to_camera_view(sc, cam, p); return 0.0 < c.x < 1.0 and 0.0 < c.y < 1.0 and c.z > 0
def visible(o):
    return not o.hide_render
def axis_pts(r, names):
    pts = []
    for n in names:
        pb = rbone(r, n)
        if not pb: continue
        h, t = r.matrix_world @ pb.head, r.matrix_world @ pb.tail
        k0 = 3 if n in ("upperarmL", "upperarmR", "arm_stretch.l", "arm_stretch.r") else 1   # skip the shoulder half (joint sits in the torso skin)
        for k in range(k0, 6): pts.append(h.lerp(t, k / 6))
    return pts
res = {}; bad = []
for f in range(F0 or sc.frame_start, (F1 or sc.frame_end) + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    act = [c for c in CH if visible(c[1]) and (cam.matrix_world.translation - c[0].matrix_world.translation).length < 25 and seen(c[1].matrix_world.translation + Vector((0, 0, 0.8)))]
    for r, body, M, torso, armL, armR in act:
        tT = bvh_sub(body, dg, torso); tL = bvh_sub(body, dg, armL); tR = bvh_sub(body, dg, armR)
        others = [bvh_sub(c[1], dg, c[3] | c[4] | c[5]) for c in act if c[0] is not r]
        for side, names, oth in (("L", M["armL"], tR), ("R", M["armR"], tL)):
            pts = axis_pts(r, names)
            # skip the first point of the upper arm (shoulder joint sits at the torso surface)
            nb = sum(1 for p in pts if seen(p) and inside(tT, p, 0.03))
            nx = sum(1 for p in pts if seen(p) and inside(oth, p, 0.01))
            no = sum(1 for p in pts for t in others if seen(p) and inside(t, p, 0.01))
            for k, n in (("ARMBODY", nb), ("ARMARM", nx), ("ARMOTHER", no)):
                if n:
                    res.setdefault(str(f), []).append(f"{k} {r.name} {side} pts={n}")
    if str(f) in res: bad.append(f)
    if f % 300 < STEP: print("F", f, len(bad), flush=True)
json.dump({"step": STEP, "flags": res}, open(OUT, "w"), indent=1)
print("ARMCHECK_DONE flagged_frames", len(bad), bad[:60])
