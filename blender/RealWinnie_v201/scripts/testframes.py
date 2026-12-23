import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; frames = [int(x) for x in a[1].split(',')]; W = int(a[2]) if len(a) > 2 else 216
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, int(W * 16 / 9), 100
sc.cycles.samples = 4; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 2
for f in frames:
    sc.frame_set(f); r.filepath = f'{out}/t_{f:04d}.jpg'; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
