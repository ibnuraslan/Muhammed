"""One-time asset prep: Poly Haven pine/fir/shrub models ship every variant (a/b/c) at full LOD0 (up to 7 M polys
each, needles as geometry). Split the variants, decimate each to a render-friendly budget, centre it on its trunk base,
and save them to $SCRATCH/tri_cache/veg.blend (one object per variant) for linked instancing."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tk as T
import bpy
from mathutils import Vector
T.setup()
OUT = os.path.join(os.environ.get("SCRATCH", "/tmp"), "tri_cache", "veg.blend")
BUDGET = {"pine_tree_01": 220000, "fir_tree_01": 220000, "shrub_01": 40000, "shrub_03": 40000, "pine_sapling_small": 30000,
          "fern_02": 20000, "dry_branches_medium_01": 8000}
keep = []
for aid, budget in BUDGET.items():
    root, ms = T.ph.model(aid)
    for o in ms:
        n = len(o.data.polygons)
        if n > budget:
            d = o.modifiers.new("dec", "DECIMATE"); d.ratio = budget / n
            bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="dec")
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        bpy.context.view_layer.objects.active = o
        for s in bpy.context.selected_objects: s.select_set(False)
        o.select_set(True); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        # origin at the base centre
        lo = Vector((min(v.co.x for v in o.data.vertices), min(v.co.y for v in o.data.vertices), min(v.co.z for v in o.data.vertices)))
        hi = Vector((max(v.co.x for v in o.data.vertices), max(v.co.y for v in o.data.vertices), max(v.co.z for v in o.data.vertices)))
        off = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
        o.data.transform(__import__("mathutils").Matrix.Translation(-off)); o.location = (0, 0, 0)
        o.name = "veg_" + o.name.replace("_LOD0", ""); o["height"] = hi.z - lo.z
        print("VEG", o.name, len(o.data.polygons), round(hi.z - lo.z, 2))
        keep.append(o)
    bpy.data.objects.remove(root)
for o in list(bpy.data.objects):
    if o not in keep:
        bpy.data.objects.remove(o)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
