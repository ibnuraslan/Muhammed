"""Test sheet: one (or 3) stills per camera framing at small size.
blender -b film.blend -t 4 --python testsheet.py -- OUTDIR [W=216] [mode=mid|ends|list:f1,f2,...] [spp=8]"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; W = int(a[1]) if len(a) > 1 else 216; mode = a[2] if len(a) > 2 else 'mid'; spp = int(a[3]) if len(a) > 3 else 8
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
J = list(sc.get('joins', []))
starts = [1] + [j + 1 for j in J[:-1]]
fr = []
if mode.startswith('list:'):
    fr = [int(x) for x in mode[5:].split(',')]
else:
    for s, e in zip(starts, J):
        fr += [(s + e) // 2] if mode == 'mid' else [s + 1, (s + e) // 2, e - 1]
r.resolution_x, r.resolution_y, r.resolution_percentage = W, int(W * 16 / 9), 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
r.use_motion_blur = False; r.use_persistent_data = True; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (int(220 * W / 1080),) * 2
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for f in sorted(set(fr)):
    p = f'{out}/t_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); print('T', f, flush=True)
print('SHEET_DONE', len(fr))
