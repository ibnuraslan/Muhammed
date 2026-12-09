"""Prepare the CC-BY German Shepherd rig (Sketchfab 62b04b0d, PuppyClub): import the GLB, put it under a
Dog_root empty (scale so the withers are 0.62 m, facing -Y), rename parts, bone-parent the mouth parts, save.
blender -b --factory-startup --python 00_dog_prep.py -- dog.glb out.blend"""
import bpy, sys, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=a[0])
for o in list(bpy.data.objects):
    if o.name == "Icosphere": bpy.data.objects.remove(o, do_unlink=True)
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
bpy.context.view_layer.update()
NAMES = {"Object_7": "Dog_body", "Object_8": "Dog_head", "Object_12": "Dog_fur", "Object_10": "Dog_eyeA",
         "Object_14": "Dog_eyeB", "Object_29": "Dog_mouthUpper", "Object_31": "Dog_tongue", "Object_38": "Dog_jawLower"}
mouth = {}
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.parent and o.parent.type == 'EMPTY' and o.parent.parent_type == 'BONE':
        mouth[o.name] = o.parent.parent_bone
mw = {o.name: o.matrix_world.copy() for o in bpy.data.objects}
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'):
        o.parent = None; o.matrix_world = mw[o.name]
for o in [o for o in bpy.data.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()
rig.name = "Dog_rig"; rig.data.name = "Dog_rig"
for k, v in NAMES.items():
    o = bpy.data.objects.get(k)
    if o: o.name = v; o.data.name = v
# root: withers (spine.008 head) at 0.62 m, nose toward -Y
wz = (rig.matrix_world @ rig.data.bones["spine.008_31"].head_local).z
s = 0.62 / wz
root = bpy.data.objects.new("Dog_root", None); bpy.context.scene.collection.objects.link(root)
root.empty_display_size = 0.3
rig.parent = root; rig.matrix_parent_inverse = Matrix.Identity(4); rig.matrix_world = mw[[k for k in mw if k.startswith("GLTF_created")][0]]
bpy.context.view_layer.update()
root.scale = (s, s, s); root.rotation_euler = (0, 0, -math.pi / 2)
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    W = o.matrix_world.copy()
    if o.name in [NAMES.get(k, k) for k in mouth] or any(o.name == NAMES.get(k) for k in mouth):
        pass
for k, bone in mouth.items():
    o = bpy.data.objects[NAMES[k]]
    W = (root.matrix_world @ rig.matrix_basis @ rig.matrix_parent_inverse.inverted() @ rig.matrix_parent_inverse) if False else None
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    # world before reparent (the root scaled everything only through the rig; meshes are still unparented)
    Wm = root.matrix_world @ mw[o.name] if False else None
# meshes: parent to rig keeping their (unscaled) world relative to the rig, then the root scale carries them
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    src = [k for k, v in NAMES.items() if v == o.name]
    key = src[0] if src else o.name
    rel = mw[[k for k in mw if k.startswith("GLTF_created")][0]].inverted() @ mw[key]
    if key in mouth:
        o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = mouth[key]
        bpy.context.view_layer.update()
        o.matrix_world = rig.matrix_world @ rel
    else:
        o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_basis = rel
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
bb = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == 'MESH' for c in o.bound_box]
print("DOG extents x", round(min(v.x for v in bb), 3), round(max(v.x for v in bb), 3), "y", round(min(v.y for v in bb), 3),
      round(max(v.y for v in bb), 3), "z", round(min(v.z for v in bb), 3), round(max(v.z for v in bb), 3), "scale", s)
for o in bpy.data.objects: print("OBJ", o.name, o.type, o.parent.name if o.parent else None, o.parent_bone)
bpy.ops.wm.save_as_mainfile(filepath=a[1])
