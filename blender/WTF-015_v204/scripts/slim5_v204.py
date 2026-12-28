"""v204 size pass 5 (< 95 MB): OLDER's cardigan (shoulder correctives dropped, decimate 0.6), MAIN's hair 0.75, pill props 0.5."""
import bpy
def dec(o, r, drop_keys=False):
    if o.data.shape_keys:
        if not drop_keys: return
        for kb in reversed(list(o.data.shape_keys.key_blocks)): o.shape_key_remove(kb)
    if o.data.users != 1: return
    m = o.modifiers.new('Dec', 'DECIMATE'); m.ratio = r
    o.modifiers.move(o.modifiers.find('Dec'), 0)
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier='Dec')
dec(bpy.data.objects['Older_Shirt'], 0.6, drop_keys=True)
dec(bpy.data.objects['Main_Hair'], 0.75)
for o in bpy.data.objects['PillBottle'].children_recursive:
    if o.type == 'MESH' and len(o.data.vertices) > 1500: dec(o, 0.5)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(compress=True)
print('SLIM5 DONE')
