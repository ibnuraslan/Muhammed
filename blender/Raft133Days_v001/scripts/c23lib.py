import bpy, math, mathutils
from mathutils import Vector, Matrix
JUNK = ("Icosphere", "Cube", "Camera", "Light")
def import_glb(path, name, length, axis_up_fix=None):
    """import glb, parent everything to empty <name>, scale longest bbox dim to `length`, centre bbox at origin (x,y) and bottom at z=0"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if (o.type in ("CAMERA", "LIGHT")) or (o.parent is None and o.name.split(".")[0] in JUNK and o.type == 'MESH'):
            new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
    for o in new:
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    d = mx - mn; s = length / max(d)
    ctr = Vector(((mn.x+mx.x)/2, (mn.y+mx.y)/2, mn.z))
    # insert an inner empty to hold the normalisation, so root stays clean for animation
    inner = bpy.data.objects.new(name + "_norm", None); bpy.context.scene.collection.objects.link(inner)
    for o in new:
        if o.parent == root: o.parent = inner
    inner.parent = root
    inner.matrix_basis = Matrix.Scale(s, 4) @ Matrix.Translation(-ctr)
    bpy.context.view_layer.update()
    return root, [o for o in new if o.type == 'MESH'], [o for o in new if o.type == 'ARMATURE'], (d * s)
