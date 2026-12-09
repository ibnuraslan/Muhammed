import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; frames = [int(x) for x in a[1].split(',')]; res = a[2] if len(a) > 2 else '270x480'
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y = map(int, res.split('x')); r.resolution_percentage = 100
sc.cycles.samples = int(a[3]) if len(a) > 3 else 8; r.use_motion_blur = False
r.image_settings.file_format = 'JPEG'
for f in frames:
    sc.frame_set(f); r.filepath = '%s/s_%04d.jpg' % (out, f); bpy.ops.render.render(write_still=True)
