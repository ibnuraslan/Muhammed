# blender -b file.blend --python stills.py -- outdir W samples f1 f2 ...
import bpy, sys
a = sys.argv[sys.argv.index("--")+1:]; out, W, S = a[0], int(a[1]), int(a[2])
sc = bpy.context.scene; sc.render.resolution_x = W; sc.render.resolution_y = int(W*16/9); sc.render.resolution_percentage = 100
sc.cycles.samples = S; sc.render.use_motion_blur = False; sc.cycles.use_denoising = True
sc.render.image_settings.file_format = 'JPEG'
for f in a[3:]:
    sc.frame_set(int(f)); sc.render.filepath = f"{out}/s_{int(f):04d}.jpg"; bpy.ops.render.render(write_still=True)
