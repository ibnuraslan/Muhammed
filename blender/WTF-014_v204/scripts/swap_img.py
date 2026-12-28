import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; name, path = a[0], a[1]
for im in bpy.data.images:
    if im.name.startswith(name):
        im.unpack(method='REMOVE') if im.packed_file else None
        im.filepath = path; im.reload(); im.pack(); print('SWAPPED', im.name)
bpy.ops.wm.save_mainfile(compress=True)
