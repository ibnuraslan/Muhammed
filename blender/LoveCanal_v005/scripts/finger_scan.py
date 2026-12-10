"""FINGER SCAN: every fingertip that touches a surface must sit 0-3 mm above it, never inside.
blender -b film.blend -P finger_scan.py -- out.json [step=2] [f0 f1]
For every placed character and every `step`-th frame, each finger's tip (distal phalanx vertices) is measured against
every nearby render-visible mesh (see finger_common.py). A finger is a CONTACT when its closest tip vertex is within
6 mm of a surface or inside it:  INSIDE d < 0 (fault) | OK 0..3 mm | GAP 3..6 mm (fault: hovering, not touching).
`onscreen`: the fingertips' centre projects inside the camera frame."""
import bpy, sys, os, json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "finger_common.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; step = int(a[1]) if len(a) > 1 else 2
f0 = int(a[2]) if len(a) > 2 and a[2].isdigit() else sc.frame_start
f1 = int(a[3]) if len(a) > 3 and a[3].isdigit() else sc.frame_end
FR = None
for x in a:
    if x.startswith("frames="): FR = json.load(open(x[7:]))
cam = sc.camera; recs = []; summary = {}
for f in (FR if FR is not None else range(f0, f1 + 1, step)):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cache = {}
    for rn, r in RIGS.items():
        if parked(r): continue
        tips = tips_of(rn, dg)
        for s in "LR":
            pts = [p for (ss, k), l in tips.items() if ss == s for p in l]
            if not pts: continue
            c = sum(pts, Vector()) / len(pts); cv = world_to_camera_view(sc, cam, c)
            onscreen = 0.0 <= cv.x <= 1.0 and 0.0 <= cv.y <= 1.0 and cv.z > 0
            for k, (sd, n, tgt) in measure(rn, s, dg, cache, tips).items():
                st = status(sd)
                recs.append(dict(frame=f, rig=rn, side=s, finger=k, target=tgt, d_mm=round(sd * 1000, 2), status=st, onscreen=onscreen))
                S = summary.setdefault(f"{rn}.{s}->{tgt}", dict(OK=0, INSIDE=0, GAP=0, onscreen_faults=0, worst=99.0, first=f, last=f))
                S[st] += 1; S["worst"] = min(S["worst"], round(sd * 1000, 2)); S["last"] = f
                S["onscreen_faults"] += int(onscreen and st != "OK")
    if f % 100 < step: print("scan", f, len(recs), flush=True)
bad = [r for r in recs if r["status"] != "OK"]
json.dump(dict(step=step, frames=[f0, f1], contact_mm=CONTACT * 1000, ok_max_mm=OKMAX * 1000, contacts=len(recs), faults=len(bad),
               onscreen_faults=sum(1 for r in bad if r["onscreen"]), summary=summary, records=recs), open(out, "w"), indent=0)
print("FINGER_SCAN", out, "contacts", len(recs), "faults", len(bad), "onscreen_faults", sum(1 for r in bad if r["onscreen"]))
for k, S in sorted(summary.items()): print("  ", k, S)
