# Decimate the Tripo cast GLBs (~2.5M verts) to ~150k faces, scale to real height, feet at z=0, save to a blend.
#   blender -b --factory-startup --python prep_cast.py -- <out.blend> name=glb=height ...
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
for spec in a[1:]:
    name, path, h = spec.split("="); h = float(h)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    o = [x for x in new if x.type == 'MESH'][0]
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new("d", 'DECIMATE'); m.ratio = 150000 / len(o.data.polygons)
    bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    zs = [v.co.z for v in o.data.vertices]; s = h / (max(zs) - min(zs))
    c = sum((Vector(b) for b in o.bound_box), Vector()) / 8
    o.data.transform(__import__("mathutils").Matrix.Translation(Vector((-c.x, -c.y, -min(zs)))))
    o.scale = (s, s, s); bpy.ops.object.transform_apply(scale=True)
    o.name = name; o.data.name = name
    print("CAST", name, len(o.data.vertices), tuple(round(x, 3) for x in o.dimensions))
    o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=a[0])
