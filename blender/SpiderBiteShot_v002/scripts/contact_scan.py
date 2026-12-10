"""SpiderBiteShot v002: per-frame hand-vs-surface scan of the delivered file (render subdivision, every hand of every
character, every frame). blender -b file.blend --python contact_scan.py -- out.csv [f0 f1]
Writes per frame/character/side: the surface under the hand, palm gap, each finger's lowest-point gap, each distal pad's
gap (mm; positive = above the surface, negative = inside it; blank = no surface within reach of that part)."""
import bpy, sys, os, time
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + "/lib_contact.py").read())
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]
sc = bpy.context.scene
F0, F1 = (int(a[1]), int(a[2])) if len(a) > 2 else (sc.frame_start, sc.frame_end)
O = bpy.data.objects
STATIC = [o for o in O if o.type == 'MESH' and o.name.startswith(("SET_", "BENCH_", "VV_", "CG_GridFloor"))
          and o.name not in ("SET_Ladder",) and not o.name.startswith(("SET_Win", "SET_Ovh", "SET_Overhead", "SET_Softbox", "SET_Cable"))]
sc.frame_set(F0)
SURF = []
for o in STATIC + [O["SET_Ladder"]]:
    b = bvh_of(o)
    if b is None: continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo_ = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    hi_ = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    SURF.append((o, b, 'solid' if o.name == "SET_Ladder" else 'top', lo_, hi_))
CHARS = [o.name[:-5] for o in O if o.name.endswith(".body") and o.name[:-5] in O and O[o.name[:-5]].type == "ARMATURE"]
U = Vector((0, 0, 1))
f = open(OUT, "w")
f.write("frame,char,side,surfaces,palm,f1,f2,f3,f4,f5,t1,t2,t3,t4,t5\n")
t0 = time.time()
for fr in range(F0, F1 + 1):
    sc.frame_set(fr)
    for ch in CHARS:
        rig = O[ch]; body = O[ch + ".body"]
        for s in "LR":
            # hand box from the bones (cheap), then only the surfaces near it
            pb = rig.pose.bones; mw = rig.matrix_world
            pts = [mw @ pb["wrist." + s].head] + [mw @ pb["finger%d-3.%s" % (k, s)].tail for k in range(1, 6)]
            lo_ = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))) - Vector((0.06, 0.06, 0.06))
            hi_ = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))) + Vector((0.06, 0.06, 0.06))
            near = [(o, b, m) for o, b, m, l, h in SURF if not o.hide_render and
                    all(l[i] <= hi_[i] and h[i] >= lo_[i] for i in range(3))]
            surfs = [(b, m) for o, b, m in near]; names = [o.name for o, b, m in near]
            if ch == "Actor" and s == "R":
                surfs.append((bvh_of(O["Actor.clothes"], leg_filter(O["Actor.clothes"], "R"), subsurf=True), 'top')); names.append("Actor.thigh")
            if not surfs: continue
            r = measure(rig, s, surfs, U)
            if r["palm"] is None and all(r["f"][k] is None for k in range(1, 6)): continue
            fm = lambda v: "" if v is None else "%.2f" % (v * 1000)
            f.write("%d,%s,%s,%s,%s,%s,%s\n" % (fr, ch, s, "+".join(names), fm(r["palm"]),
                    ",".join(fm(r["f"][k]) for k in range(1, 6)), ",".join(fm(r["tip"][k]) for k in range(1, 6))))
    if fr % 25 == 0: print("SCAN", fr, round(time.time() - t0, 1), flush=True); f.flush()
f.close(); print("SCAN_DONE")
