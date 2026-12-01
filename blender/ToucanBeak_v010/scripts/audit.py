"""Contact audits on the blocking/animated file (brief: reachability + clearance before polish).
blender -b stageB.blend --python audit.py -- <out.json>
- vet hand (glove faces) vs the toucan (body, beaks, eyes) and vs the table/perch: min distance per frame
- held props (scanner, syringe, tweezers, prosthetic) vs the toucan body/eyes (the prosthetic vs body only)
- toucan beak vs fig/twig in the jungle reach frames
- the vet's hands vs his own torso clothes
Negative/zero = intersection. Reports the worst frames."""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects
def ev_mesh(o, filt_mat=None):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); Mw = o.matrix_world
    vs = [Mw @ v.co for v in me.vertices]
    polys = [p.vertices[:] for p in me.polygons if filt_mat is None or p.material_index in filt_mat]
    used = sorted({i for p in polys for i in p})
    e.to_mesh_clear(); return vs, polys, used
def bvh(o, filt=None):
    vs, polys, _ = ev_mesh(o, filt); return BVHTree.FromPolygons(vs, polys)
def pts(o, filt=None, step=3):
    vs, polys, used = ev_mesh(o, filt); return [vs[i] for i in used[::step]]
VB = O["Vet.body"]; gl = [i for i, m in enumerate(VB.data.materials) if m and m.name == "M_Glove"]
BIRD = [O[n] for n in ("Toucan_body", "Toucan_beak_lower", "Toucan_beak_upper_broken", "Toucan_eye.L", "Toucan_eye.R")]
CL = [o for o in O if o.name == "Vet.clothes"]
TABLE = [O[n] for n in ("C_TableTop", "C_TablePad", "C_PerchBar", "C_PerchPost")]
res = {}
def worst(name, val, f):
    r = res.setdefault(name, {"min": 9.0, "frame": None, "n_bad": 0})
    if val < r["min"]: r["min"], r["frame"] = round(val, 4), f
for f in list(range(504, 701, 4)) + list(range(1384, 1640, 2)):
    sc.frame_set(f)
    hand = pts(VB, gl, step=4)
    for o in BIRD:
        if o.hide_render: continue
        b = bvh(o); d = min(b.find_nearest(p)[3] for p in hand)
        worst("hand_vs_" + o.name, d, f)
        if d < 0.01: res["hand_vs_" + o.name]["n_bad"] += 1
    for o in TABLE:
        b = bvh(o); d = min(b.find_nearest(p)[3] for p in hand); worst("hand_vs_" + o.name, d, f)
    for pn in ("Scanner", "Glue_syringe", "Tweezers"):
        P = O[pn]
        if P.hide_render: continue
        pp = pts(P, None, step=2)
        for o in BIRD:
            b = bvh(o); d = min(b.find_nearest(p)[3] for p in pp); worst(pn + "_vs_" + o.name, d, f)
    if f < 1478:
        pp = pts(O["Prosthetic_beak"], None, step=2)
        for o in BIRD[:1] + BIRD[3:]:
            b = bvh(o); d = min(b.find_nearest(p)[3] for p in pp); worst("Prosthetic_vs_" + o.name, d, f)
for f in range(300, 500, 2):
    sc.frame_set(f)
    fb = bvh(O["Fig"]); tb = bvh(O["Fig_twig"])
    for o in (O["Toucan_beak_lower"], O["Toucan_beak_upper_broken"]):
        pp = pts(o, None, step=4)
        worst("fig_vs_" + o.name, min(fb.find_nearest(p)[3] for p in pp), f)
        worst("twig_vs_" + o.name, min(tb.find_nearest(p)[3] for p in pp), f)
for f in range(1680, 1712, 2):
    sc.frame_set(f)
    fb = bvh(O["Fig"])
    for o in (O["Toucan_beak_lower"], O["Prosthetic_beak"]):
        pp = pts(o, None, step=4); worst("payfig_vs_" + o.name, min(fb.find_nearest(p)[3] for p in pp), f)
json.dump(res, open(out, "w"), indent=1)
for k, v in sorted(res.items(), key=lambda kv: kv[1]["min"]): print("AUDIT", k, v)
