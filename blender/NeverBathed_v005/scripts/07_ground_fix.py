"""NeverBathed v005, step 7: undo a v004 side effect.

blender -b in.blend --python 07_ground_fix.py -- out.blend

v004's 05_review_fixes.py made the road ground (R_Ground, at x = -200) 3x wider and the rut strip 3x longer for the 6a
horizon. That wide ground reached into the village and covered its floor, burying the clay pots in 1a.
The horizon line was really the village ground's far edge, which is hidden for 6a anyway, so now the road ground and
the strip are only enlarged during 6a (756-845, keyed constant, texture scale keyed with them) and are back to their
v003 size everywhere else.
"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
OB = bpy.data.objects
for name, k in (("R_Ground", (3.0, 3.0)), ("R_Track", (1.0, 3.0))):
    o = OB[name]
    big = tuple(o.scale)
    small = (big[0] / k[0], big[1] / k[1], big[2])
    for f, sc_ in ((1, small), (756, big), (846, small)):
        o.scale = sc_; o.keyframe_insert("scale", frame=f)
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        if fc.data_path == "scale":
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
    for sl in o.material_slots:
        m = sl.material
        for n in m.node_tree.nodes:
            if n.type == 'MAPPING' and tuple(n.inputs["Scale"].default_value)[:2] == k and n.get("gfix") is None:
                n["gfix"] = 1
                for f, s in ((1, (1.0, 1.0, 1.0)), (756, (k[0], k[1], 1.0)), (846, (1.0, 1.0, 1.0))):
                    n.inputs["Scale"].default_value = s
                    n.inputs["Scale"].keyframe_insert("default_value", frame=f)
        if m.node_tree.animation_data and m.node_tree.animation_data.action:
            for lay in m.node_tree.animation_data.action.layers:
                for st in lay.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            if "Mapping" in fc.data_path:
                                for kp in fc.keyframe_points:
                                    kp.interpolation = 'CONSTANT'
    print("GROUND", name, "small", small, "big in 6a", big)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("GROUND_OK", out)
