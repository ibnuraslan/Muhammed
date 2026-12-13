"""C17 contact scan: every hand / knuckle contact, signed distance from the contact vertices to the touched surface.
blender -b film.blend --python contact_scan.py -- out.json
Run on the film BEFORE retime_to_vo (frames are on the blocked timeline). PASS = signed distance in [0, 3] mm
(touching, never inside). Inside/outside: ray-parity majority vote against the closed body ('skin'); a point under the
garment ('cloth') counts as inside. Knuckles/soles: for each stance (run of frames where the limb's lowest vertex is
within 2 cm of the terrain), the lowest point over the stance must sit 0-3 mm above the ground."""
import bpy, sys, json
from mathutils import Vector as V
sys.path.insert(0, "/home/user/Muhammed/blender/GorillaReunion_v002/scripts")
from contact_lib import tree, measure, group_verts, modifiers_off
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; OB = bpy.data.objects
modifiers_off([o for o in OB if o.type == 'MESH'])
CONTACTS = [
    ("keeper R hand on bottle", "Young.body", ["finger", "metacarpal"], "R", ["Bottle"], [], (130, 250, 400, 450)),
    ("keeper hands under juvenile feet", "Young.body", ["finger", "metacarpal"], None, ["Juvenile.mesh"], [], (480, 540, 620)),
    ("juvenile hands on keeper", "Juvenile.mesh", ["hand."], None, ["Young.body"], ["Young.male_casualsuit03"], (480, 540, 620)),
    ("juvenile feet on keeper", "Juvenile.mesh", ["foot."], None, ["Young.body"], ["Young.male_casualsuit03"], (480, 540, 620)),
    ("juvenile body vs keeper (no overlap)", "Juvenile.mesh", ["hips", "spine", "chest", "neck", "head"], None, ["Young.body"], ["Young.male_casualsuit03"], (480, 540, 620)),
    ("gorilla hands on his back (hug 1)", "Silverback.mesh", ["hand."], None, ["Old.body"], ["Old.male_casualsuit01"], (2030, 2150, 2270, 2394)),
    ("his hands on gorilla (hug 1)", "Old.body", ["finger", "metacarpal"], None, ["Silverback.mesh"], [], (2030, 2150, 2270, 2394)),
    ("gorilla palm on his shoulder (goodbye)", "Silverback.mesh", ["hand.L"], None, ["Old.body"], ["Old.male_casualsuit01"], (2885, 2910, 2930)),
    ("gorilla hands on his back (hug 2)", "Silverback.mesh", ["hand."], None, ["Old.body"], ["Old.male_casualsuit01"], (3040, 3090, 3135, 3180)),
    ("his hands on gorilla (hug 2)", "Old.body", ["finger", "metacarpal"], None, ["Silverback.mesh"], [], (3040, 3090, 3135, 3180)),
]
res = {"contacts": [], "knuckles": {}}
for name, src, groups, side, skins, cloths, frames in CONTACTS:
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        pts = group_verts(OB[src], dg, groups, side)
        d, n = measure(pts, [tree(OB[t], dg) for t in skins], [tree(OB[t], dg) for t in cloths])
        ok = (d >= 0.0) if "no overlap" in name else (0.0 <= d <= 0.003)
        res["contacts"].append(dict(name=name, frame=f, mm=round(d * 1000, 1), ok=ok))
        print("CONTACT", "OK  " if ok else "FAIL", name, f, round(d * 1000, 1), "mm")
gt = tree(OB["Ground"], bpy.context.evaluated_depsgraph_get())
def ground_gap(p):
    h = gt.ray_cast(V((p.x, p.y, p.z + 5.0)), V((0, 0, -1)), 20.0)
    return p.z - h[0].z if h[0] is not None else 9.0
for rig, mesh, rng in (("SilverbackOpen", "SilverbackOpen.mesh", range(1, 136)), ("Silverback", "Silverback.mesh", range(1300, 1901, 2)),
                       ("Juvenile", "Juvenile.mesh", range(715, 845)), ("Female", "Female.mesh", range(2400, 2641, 2)), ("Kid", "Kid.mesh", range(2400, 2641, 2))):
    low = {l: [] for l in ("hand.L", "hand.R", "foot.L", "foot.R")}
    for f in rng:
        sc.frame_set(f)
        if OB[mesh].hide_render: continue
        dg = bpy.context.evaluated_depsgraph_get()
        for l in low:
            pts = group_verts(OB[mesh], dg, [l])
            if pts: low[l].append((f, min(ground_gap(p) for p in pts)))
    stances, bad = 0, []
    for l, seq in low.items():
        run = []
        for f, g in seq + [(None, 9.0)]:
            if g < 0.02: run.append((f, g)); continue
            if run:
                m = min(run, key=lambda r: r[1]); stances += 1
                if not (0.0 <= m[1] <= 0.003): bad.append((l, run[0][0], run[-1][0], round(m[1] * 1000, 1)))
                run = []
    res["knuckles"][rig] = dict(stances=stances, bad=bad)
    print("KNUCKLES", rig, stances, "stances,", len(bad), "outside 0-3 mm:", bad[:8])
json.dump(res, open(out, "w"), indent=1)
print("CONTACT_SCAN_DONE")
