"""v204 size pass 3 (< 95 MB): props decimated where they are seen at medium distance (MRI scanner parts, bed, lamp,
reading table), the second bookshelf shares the first one's meshes, OLDER's cap-covered hair 0.6."""
import bpy
def dec(o, r):
    if o.data.shape_keys or o.data.users != 1: return
    m = o.modifiers.new('Dec', 'DECIMATE'); m.ratio = r
    o.modifiers.move(o.modifiers.find('Dec'), 0)
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier='Dec')
def under(top):
    t = bpy.data.objects[top]; return [o for o in t.children_recursive if o.type == 'MESH']
for top, r, mn in (('MRI', 0.5, 1500), ('Bed', 0.5, 1500), ('Lamp', 0.5, 1500), ('ReadTable', 0.6, 1500)):
    for o in under(top):
        if len(o.data.vertices) > mn: dec(o, r)
a = sorted(under('Bookshelf'), key=lambda o: o.name); b = sorted(under('Bookshelf2'), key=lambda o: o.name)
for oa, ob in zip(a, b):
    if len(oa.data.vertices) == len(ob.data.vertices): ob.data = oa.data
o = bpy.data.objects.get('Older_Hair')
if o: dec(o, 0.6)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(compress=True)
print('SLIM3 DONE')
