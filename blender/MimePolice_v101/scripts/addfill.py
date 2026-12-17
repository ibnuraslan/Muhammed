import bpy, sys
E = float(sys.argv[sys.argv.index("--")+1]); out = sys.argv[sys.argv.index("--")+2]
sc = bpy.context.scene
for cam, (f0, f1) in (("S07", (1562, 1777)), ("S08", (1777, 2016))):
    L = bpy.data.lights.new("Fill_" + cam, 'AREA'); L.shape = 'RECTANGLE'; L.size = 4.0; L.size_y = 3.0
    L.color = (1.0, 0.96, 0.9)
    o = bpy.data.objects.new("Fill_" + cam, L); sc.collection.objects.link(o)
    o.parent = bpy.data.objects[cam]; o.location = (0.0, 0.8, 0.6)
    for f, e in ((1, 0.0), (f0, E), (f1, 0.0)):
        L.energy = e; L.keyframe_insert("energy", frame=f)
    for fc in L.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("FILL ADDED", E)
