"""Fingertips into surfaces (director's mandatory check): per frame, every finger joint and fingertip of each MPFB rig near a
surface (trunk, crates, lid, matchbox, dynamite, desk, axe handle) must not be under that surface by more than 3 mm.
blender -b film.blend --python finger_scan.py -- out.json [step=1]
Reports per frame the deepest point per (bone, surface), and whether that point is inside the camera view."""
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene; O = bpy.data.objects; CAM = sc.camera
SURF = [n for n in ("Oak_Band", "Oak_Stump", "Crate", "Crate2", "CrateLid", "Matchbox", "Dynamite", "Strap", "NEWS_Desk", "AxeHandle", "AxeHead", "Logo_Crate") if n in O]
RIGS = [o for o in O if o.type == 'ARMATURE' and o.name in ("Man", "Reader")]
TOL = 0.003
res = {"frames": {}, "surfaces": SURF, "tol_mm": 3}
worst = {}
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); fr = {}
    pts = []
    for r in RIGS:
        if r.hide_render: continue
        for pb in r.pose.bones:
            n = pb.name
            if not (n.startswith("finger") or n.startswith("metacarpal")): continue
            for q, tag in ((pb.tail, "tip"), (pb.head, "jt")):
                pts.append((r.name + ":" + n + ":" + tag, r.matrix_world @ q))
    for sn in SURF:
        o = O[sn]
        if o.hide_render: continue
        ev = o.evaluated_get(dg); inv = o.matrix_world.inverted(); M3 = o.matrix_world.to_3x3()
        for key, p in pts:
            ok, loc, nrm, _ = ev.closest_point_on_mesh(inv @ p, distance=0.06)
            if not ok: continue
            w = o.matrix_world @ loc; nw = (M3 @ nrm).normalized()
            depth = -(p - w).dot(nw)            # > 0: under the surface
            if depth > TOL:
                v = world_to_camera_view(sc, CAM, p); inview = v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1
                k = key + "|" + sn
                if k not in fr or depth > fr[k][0]: fr[k] = (round(depth * 1000, 1), inview)
    if fr:
        res["frames"][f] = fr
        for k, (d, iv) in fr.items():
            wk = k.split(":")[0] + "|" + k.split("|")[1]
            if wk not in worst or d > worst[wk][0]: worst[wk] = (d, f, iv)
res["worst"] = worst
json.dump(res, open(OUT, "w"), indent=0)
print("FINGER_SCAN frames_with_hits", len(res["frames"]), "worst", worst)
