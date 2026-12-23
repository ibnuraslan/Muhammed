import bpy, sys, time
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; r = sc.render
r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.0, 0.9, 0.45, 0.85
sc.frame_set(1); r.filepath = out; t = time.time(); bpy.ops.render.render(write_still=True); print('CROP', time.time() - t)
