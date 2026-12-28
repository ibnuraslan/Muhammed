"""blender -b X.blend --python testcam.py -- OUTDIR 'name:lx,ly,lz:tx,ty,tz:lens[:fstop]' ...  quick 270x480 views"""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 270, 480, 100
r.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SPP', 12)); sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
cam = bpy.data.objects.get('TestCam') or bpy.data.objects.new('TestCam', bpy.data.cameras.new('TestCam'))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
sc.camera = cam; cam.data.clip_start = 0.002; cam.data.sensor_width = 36
fr = int(os.environ.get('FRAME', 1)); sc.frame_set(fr)
for spec in a[1:]:
    p = spec.split(':'); nm = p[0]; L = Vector([float(x) for x in p[1].split(',')]); T = Vector([float(x) for x in p[2].split(',')])
    cam.data.lens = float(p[3]); cam.location = L; cam.rotation_euler = (T - L).to_track_quat('-Z', 'Y').to_euler()
    if len(p) > 4: cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = float(p[4]); cam.data.dof.focus_distance = (T - L).length
    else: cam.data.dof.use_dof = False
    r.filepath = f'{out}/{nm}.png'; bpy.ops.render.render(write_still=True)
