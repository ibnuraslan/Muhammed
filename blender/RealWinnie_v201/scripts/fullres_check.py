import bpy, sys, time, os
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
for f in (1, 1301, 2701):
    sc.frame_set(f); sc.render.filepath = f'{out}/full_{f:04d}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FULLRES {f} {time.time()-t:.1f}s', flush=True)
