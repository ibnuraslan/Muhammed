"""Render named test views: blender -b X.blend --python testviews.py -- OUTDIR W H SPP 'name:x,y,z:tx,ty,tz:lens[:frame]' ..."""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, W, H, spp = a[0], int(a[1]), int(a[2]), int(a[3]); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = False
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 16
cam = sc.camera
if cam is None or cam.name != 'TestCam':
    cam = bpy.data.objects.new('TestCam', bpy.data.cameras.new('TestCam')); sc.collection.objects.link(cam)
sc.camera = cam; cam.animation_data_clear(); cam.data.animation_data_clear(); cam.data.clip_start = 0.02
for v in a[4:]:
    p = v.split(':'); nm = p[0]; loc = Vector([float(x) for x in p[1].split(',')]); tg = Vector([float(x) for x in p[2].split(',')])
    if len(p) > 4: sc.frame_set(int(p[4]))
    cam.location = loc; cam.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = float(p[3])
    r.filepath = f'{out}/{nm}.jpg'; r.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
