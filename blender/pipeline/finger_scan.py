"""FINGER SCAN: every fingertip touching a surface must sit 0-3 mm above it, never inside.

blender -b film.blend --python blender/pipeline/finger_scan.py -- out.json [step=2] [f0-f1,f0-f1,...]

For every frame (every `step`), every MPFB character on set and every finger (thumb = finger1), the distal-phalanx
skin vertices (MPFB "body" group, armature deform only; subsurf would pull the rendered tip ~0.5 mm further out,
so the scan is conservative) get a signed distance to every nearby renderable surface: props, furniture, ground,
other bodies and clothes, the character's own clothes and body, and the OTHER hand (hands merging). Water planes,
splash rings, eyes, teeth, brows/lashes and hair are skipped. Geometry: pipeline/contact_lib.py.

Classes per fingertip and frame:
  INSIDE  < -0.5 mm          fail
  OK      -0.5 .. 3 mm        touching
  HOVER   3 .. 8 mm           fail when the hand holds that prop (a tip floating off the grip), otherwise a note
Rows list ranges per character/hand/finger/surface with the worst value and whether the tip was inside the frame.
Summary: FINGERSCAN inside=<tip-frames> inside_in_view=<n> hover_grip=<n> ok_contacts=<n> frames=<n>
"""
import bpy, sys, os, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "contact_lib.py")).read())

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 2
sc = bpy.context.scene
RANGES = [tuple(int(x) for x in r.split("-")) for r in a[2].split(",")] if len(a) > 2 else [(sc.frame_start, sc.frame_end)]
INSIDE_T, OK_T, NEAR_T = -0.0005, 0.003, 0.008

chars, info = build_info()
held = held_map(chars)
events = []; stats = dict(inside=0, inside_in_view=0, hover_grip=0, ok=0, frames=0)
for f0, f1 in RANGES:
    for f in range(f0, f1 + 1, STEP):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); stats["frames"] += 1
        surf = Surfaces(info, dg); cam = sc.camera
        for arm in chars:
            I = info[arm.name]
            if not visible(I["body"]) or arm.matrix_world.translation.length > 350: continue
            for s in "LR":
                pts = tip_points(I, s, dg)
                if pts is None: print("FINGERSCAN WARN eval", arm.name, f); continue
                hp = [h for h in held.get((arm.name, s), []) if visible(bpy.data.objects[h])]
                rep = tip_report(I, s, surf, pts, near=NEAR_T)
                for fing, (d, sn, p, loc) in rep.items():
                    grip = sn in hp
                    cls = "INSIDE" if d < INSIDE_T else ("OK" if d <= OK_T else "HOVER")
                    v = world_to_camera_view(sc, cam, p)
                    vis = 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0
                    if cls == "INSIDE":
                        stats["inside"] += 1; stats["inside_in_view"] += vis
                    elif cls == "HOVER" and grip: stats["hover_grip"] += 1
                    elif cls == "OK": stats["ok"] += 1
                    events.append(dict(f=f, char=arm.name, hand=s, finger=fing, d_mm=round(d * 1000, 2), surf=sn, cls=cls, grip=grip, in_view=vis))
        if f % 60 < STEP: print("FINGERSCAN frame", f, stats, flush=True)

rng = {}
for e in events:
    rng.setdefault((e["char"], e["hand"], e["finger"], e["cls"], e["surf"]), []).append(e)
rows = []
for (c, h, fi, cl, sn), es in rng.items():
    es.sort(key=lambda e: e["f"]); groups = [[es[0]]]
    for e in es[1:]:
        if e["f"] - groups[-1][-1]["f"] <= STEP * 2: groups[-1].append(e)
        else: groups.append([e])
    for g in groups:
        worst = min(g, key=lambda e: e["d_mm"]) if cl == "INSIDE" else max(g, key=lambda e: e["d_mm"])
        rows.append(dict(char=c, hand=h, finger=fi, cls=cl, surf=sn, f0=g[0]["f"], f1=g[-1]["f"], n=len(g), worst_mm=worst["d_mm"],
                         worst_f=worst["f"], grip=any(e["grip"] for e in g), in_view=any(e["in_view"] for e in g)))
rows.sort(key=lambda r: (r["cls"] != "INSIDE", r["char"], r["f0"]))
json.dump(dict(stats=stats, step=STEP, ranges=RANGES, rows=rows, held={"%s.%s" % k: v for k, v in held.items()}), open(OUT, "w"), indent=1)
for r in rows:
    if r["cls"] == "INSIDE" or (r["cls"] == "HOVER" and r["grip"]):
        print("FS", r["cls"], r["char"], r["hand"], r["finger"], r["surf"], "f%d-%d" % (r["f0"], r["f1"]), "worst %.2f mm @%d" % (r["worst_mm"], r["worst_f"]),
              "grip" if r["grip"] else "", "view" if r["in_view"] else "offscreen")
print("FINGERSCAN inside=%d inside_in_view=%d hover_grip=%d ok_contacts=%d frames=%d" % (stats["inside"], stats["inside_in_view"], stats["hover_grip"], stats["ok"], stats["frames"]))
