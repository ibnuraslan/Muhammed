"""C27 stage 7 (director review): brighter, greener canopy in the wide shots (leaf Value 1.7 -> 3.2 from f850-890; macros unchanged).
blender -b film.blend --python b7_leaves.py -- out.blend"""
import bpy, sys
OUT = sys.argv[sys.argv.index("--") + 1]
for m in bpy.data.materials:
    if "leaves" in m.name and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'HUE_SAT':
                for f, v, s in ((850, 1.7, 1.3), (890, 4.3, 1.45)):
                    n.inputs["Value"].default_value = v; n.inputs["Saturation"].default_value = s
                    n.inputs["Value"].keyframe_insert("default_value", frame=f); n.inputs["Saturation"].keyframe_insert("default_value", frame=f)
# more sky fill light (lighting rays only; the camera-ray sky gradient is unchanged) so the canopy centre is not dark
wl = bpy.context.scene.world.node_tree.nodes["LightBG"].inputs[1]
for f, v in ((850, 1.7), (890, 2.4)):
    wl.default_value = v; wl.keyframe_insert("default_value", frame=f)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("LEAVES_SAVED", OUT)
