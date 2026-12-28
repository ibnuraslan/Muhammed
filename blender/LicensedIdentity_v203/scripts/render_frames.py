"""Preview / test renderer: blender -b film.blend -t N --python render_frames.py -- OUTDIR SPP RESX SPEC
SPEC = comma list of 'a-b' (odd frames only = 30 fps preview) or 'a-b/s' (every s-th) or single frames. Skips existing files."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, spp, rx, spec = a[0], int(a[1]), int(a[2]), a[3]
fr = []
for part in spec.split(','):
    if '-' in part:
        rng, _, st = part.partition('/'); x, y = [int(v) for v in rng.split('-')]
        fr += [f for f in range(x, y + 1) if (f % 2 == 1 if not st else (f - x) % int(st) == 0)]
    else: fr.append(int(part))
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = rx, rx * 16 // 9, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = os.environ.get('LI_PERSIST', '1') == '1'; r.use_motion_blur = os.environ.get('LI_MB', '1') == '1'; r.compositor_device = 'CPU'
r.use_simplify = True; sc.cycles.texture_limit_render = os.environ.get('LI_TEXLIM', '512')
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
# static set visibility for this range (the keyed per-shot visibility makes every set object 'animated' -> full re-sync)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vis
from mathutils import Vector
def strip_vis(o):
    ad = o.animation_data
    if not ad or not ad.action: return
    try:
        for layer in ad.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in [fc for fc in cb.fcurves if fc.data_path in ('hide_render', 'hide_viewport')]: cb.fcurves.remove(fc)
    except AttributeError:
        for fc in [fc for fc in ad.action.fcurves if fc.data_path in ('hide_render', 'hide_viewport')]: ad.action.fcurves.remove(fc)
active = [k for k, (O, rr) in vis.SETS.items() if any(a <= fr[0] <= b or a <= fr[-1] <= b for a, b in rr)]
origins = {k: v[0] for k, v in vis.SETS.items()}
n_s = 0
for cname in vis.SETS:
    c = bpy.data.collections.get(cname)
    if not c: continue
    on = cname in active
    for o in list(c.all_objects):
        if o is None: continue
        if o.type == 'LIGHT' and o.data and o.data.type == 'SUN': continue
        ad = o.animation_data
        own = False
        if ad and ad.action:
            from hlib import iter_fcurves
            fcs = [fc for fc in iter_fcurves(ad.action) if fc.data_path == 'hide_render']
            # objects with their own story visibility (more keys than the set ranges) keep them when the set is active
            own = on and fcs and len(fcs[0].keyframe_points) > 2 * len(vis.SETS[cname][1]) + 1
        if own: continue
        strip_vis(o); o.hide_render = not on; o.hide_viewport = not on; n_s += 1
ex = bpy.data.collections.get('EXTRAS')
if ex:
    for o in ex.objects:
        best = min(vis.SETS, key=lambda k: (Vector((o.location.x, o.location.y, 0)) - origins[k]).length)
        strip_vis(o); on = best in active; o.hide_render = not on; o.hide_viewport = not on; n_s += 1
print('STATIC_VIS', active, n_s, flush=True)
T = time.time(); n = 0
for f in fr:
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'RANGE_DONE n={n} {time.time()-T:.0f}s', flush=True)
