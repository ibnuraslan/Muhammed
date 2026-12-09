# Import the Filip "Free Eagle" (CC-BY), apply transforms, scale to a real bald eagle (2.0 m wingspan), face -Y.
import bpy, sys, mathutils
a = sys.argv[sys.argv.index("--")+1:]
src, out = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ms = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in ms:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o)
bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = ms[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
pts = [o.matrix_world @ v.co for o in ms for v in o.data.vertices]
mn = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
s = 2.0 / (mx.x - mn.x)
ctr = (mn + mx) / 2
names = {"Mainbody": "E_body", "Nabb_0": "E_beak_upper", "Nabb2": "E_beak_lower", "Winngs_0": "E_wing", "Feet": "E_feet",
         "backfeathers": "E_backfeathers", "Wingsfeathers": "E_wingfeathers", "Eyes": "E_eyes"}
for o in ms:
    for v in o.data.vertices: v.co = (v.co - ctr) * s
    for k, n in names.items():
        if k in o.name: o.name = n; break
    o.data.name = o.name
pts = [v.co for o in ms for v in o.data.vertices]
print("DIMS", [round(max(p[i] for p in pts) - min(p[i] for p in pts), 3) for i in range(3)])
for o in ms: print("PART", o.name, len(o.data.vertices), [round(x, 3) for x in o.dimensions], [m.name for m in o.data.materials])
bpy.ops.wm.save_as_mainfile(filepath=out)
