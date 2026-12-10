# LincolnAssassination v004, part 5 (render budget), run on the contacts_dense output before packaging:
#   blender -b work_v004d.blend --python v004_budget.py -- out.blend
# The barn smoke volumes (BarnFireVol*) cost ~40 % of a barn frame (f1200: 164 s full-res on 4 cores, over the 120 s
# rule). They only added a faint dark haze above the flame cards; they are left out of the render (kept in the file).
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
for n in ("BarnFireVolBack", "BarnFireVolLeft", "BarnFireVolRight"):
    o = bpy.data.objects[n]; o.hide_render = True; o.hide_viewport = True
    if o.animation_data:
        for fc in [fc for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []) if fc.data_path in ("hide_render", "hide_viewport")]:
            o.animation_data.action.fcurves.remove(fc)
    print("BUDGET hidden", n)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("BUDGET_SAVED", out)
