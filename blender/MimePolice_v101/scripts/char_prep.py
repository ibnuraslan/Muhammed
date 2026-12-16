"""Import a Tripo cast GLB, decimate to ~180k verts, scale to height, face -Y, save .blend.
blender -b --python char_prep.py -- in.glb out.blend height_m"""
import bpy, sys, bmesh, mathutils, numpy as np
a = sys.argv[sys.argv.index("--")+1:]
src, out, H = a[0], a[1], float(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = [o for o in bpy.data.objects if o.type=='MESH'][0]
for o in list(bpy.data.objects):
    if o is not ob: 
        ob.parent = None if ob.parent==o else ob.parent
for o in list(bpy.data.objects):
    if o is not ob: bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
n = len(ob.data.vertices)
m = ob.modifiers.new("dec", 'DECIMATE'); m.ratio = min(1.0, 180000/n)
bpy.ops.object.modifier_apply(modifier="dec")
v = np.array([vv.co[:] for vv in ob.data.vertices])
print("verts", n, "->", len(v), "min", v.min(0), "max", v.max(0))
