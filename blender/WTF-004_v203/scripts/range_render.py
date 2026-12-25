"""(from C27) Re-render film-frame ranges (odd frames, 30 fps preview) into a dir: blender -b X.blend -t N --python range_render.py -- OUTDIR SPP a-b,c-d"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, spp = a[0], int(a[1])
fr = [f for r in a[2].split(',') for f in range(int(r.split('-')[0]), int(r.split('-')[1]) + 1) if f % 2 == 1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = True; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 3
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (2, 2)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (2, 2)
for n in sc.compositing_node_group.nodes:          # WTF-004: big vignette blur as Fast Gaussian (same look, ~6 s/frame cheaper)
    if n.bl_idname == 'CompositorNodeBlur' and tuple(n.inputs['Size'].default_value)[0] > 50:
        try: n.inputs['Type'].default_value = 'Fast Gaussian'
        except Exception:
            try: n.filter_type = 'FAST_GAUSS'
            except Exception as e: print('blur type', e)
        n.inputs['Size'].default_value = (110, 110)      # sizes are pixels: the 1080-wide value 220 halved for 540
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
for f in fr:
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print('RANGE_DONE', len(fr))
