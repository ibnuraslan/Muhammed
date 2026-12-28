"""Render chosen frames of the film at low res for review.  blender -b film.blend --python testsheet.py -- OUT RESX SPP f1 f2 ..."""
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]
OUT, RX, SPP = A[0], int(A[1]), int(A[2])
sc0 = bpy.context.scene
if A[3].startswith('auto'):
    J = list(sc0['joins']); part, nparts = [int(x) for x in A[3].split(':')[1:]] if ':' in A[3] else (0, 1)
    st = [1] + [j + 1 for j in J[:-1]]; FR = [(a + b) // 2 for a, b in zip(st, J)][part::nparts]
else: FR = [int(x) for x in A[3:]]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = RX, RX * 16 // 9, 100
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.use_simplify = True; sc.cycles.texture_limit_render = '1024'; r.use_persistent_data = False; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
for f in FR:
    sc.frame_set(f); r.filepath = os.path.join(OUT, f'f{f:05d}.jpg'); bpy.ops.render.render(write_still=True)
    print('DONE_FRAME', f, flush=True)
