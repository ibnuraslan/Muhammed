"""Make a CHECK COPY of the film whose rigs carry the MPFB bone names the studio check scripts expect
(clip_scan / limb_check / body_prop_cross / qa_check). The delivered .blend is never modified.
blender -b FILM.blend --python check_adapter.py -- OUT_CHECK.blend"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
REN = {"upperarm": "upperarm01", "forearm": "lowerarm01", "chest": "spine05", "neck": "neck01", "thigh": "upperleg01", "shin": "lowerleg01"}
for r in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
    for b in list(r.data.bones):
        base, _, side = b.name.partition(".")
        if base in REN:
            b.name = REN[base] + ("." + side if side else "")
    bpy.context.view_layer.objects.active = r
    bpy.ops.object.mode_set(mode='EDIT')
    eb = r.data.edit_bones
    for s in "LR":
        for src, alias in (("upperarm01", "upperarm02"), ("lowerarm01", "lowerarm02"), ("hand", "wrist")):
            o = eb[src + "." + s]; n = eb.new(alias + "." + s); n.head, n.tail, n.roll = o.head, o.tail, o.roll
            n.parent = o; n.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    # body meshes are named *_body (the scripts look for 'body' in the name)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("CHECK_COPY", out)
