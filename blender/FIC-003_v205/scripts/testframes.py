"""render a list of frames at low res for staging review. blender -b film.blend --python testframes.py -- OUTDIR W SPP f1 f2 ..."""
import bpy, sys
A = sys.argv[sys.argv.index('--') + 1:]; OD, W, SPP = A[0], int(A[1]), int(A[2]); FR = [int(x) for x in A[3:]]
sc = bpy.context.scene; sc.cycles.samples = SPP; sc.render.use_motion_blur = False
sc.render.resolution_x = W; sc.render.resolution_y = int(W * 16 / 9); sc.render.resolution_percentage = 100
sc.cycles.use_denoising = True
for f in FR:
    sc.frame_set(f); sc.render.filepath = f'{OD}/f{f:04d}.png'; bpy.ops.render.render(write_still=True)
