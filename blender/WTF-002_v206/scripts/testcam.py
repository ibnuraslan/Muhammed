"""blender -b FILM.blend --python testcam.py -- OUTDIR name:frame:px,py,pz:tx,ty,tz:lens ..."""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
cam = bpy.data.objects.get('TestCam') or bpy.data.objects.new('TestCam', bpy.data.cameras.new('TestCam'))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
sc.camera = cam; cam.data.clip_start = 0.005
r = sc.render; r.resolution_x, r.resolution_y = 270, 480; sc.cycles.samples = 8; sc.cycles.use_denoising = True
for spec in a[1:]:
    n, f, p, t, lens = spec.split(':')
    sc.frame_set(int(f)); P = Vector([float(x) for x in p.split(',')]); T = Vector([float(x) for x in t.split(',')])
    cam.location = P; cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = float(lens)
    r.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
