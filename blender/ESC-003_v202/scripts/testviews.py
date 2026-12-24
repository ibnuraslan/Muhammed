"""blender -b X.blend --python testviews.py -- OUTDIR spec.json   spec: [[name, [cam xyz], [target xyz], lens, level, frame]]"""
import bpy, sys, json, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; spec = json.load(open(a[1]))
sc = bpy.context.scene
cam = sc.camera or bpy.data.objects.new('TestCam', bpy.data.cameras.new('TestCam'))
if cam.name not in sc.collection.all_objects: sc.collection.objects.link(cam)
sc.camera = cam; cam.data.clip_end = 40000; cam.data.clip_start = 0.05
sc.render.resolution_x, sc.render.resolution_y = 270, 480; sc.cycles.samples = 6; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sea = bpy.data.objects.get('Sea')
for name, c, t, lens, level, fr in spec:
    sc.frame_set(fr)
    if sea and level is not None:
        if 'level' in sc.keys(): pass
        sea.location.z = level; sea.scale.z = level + 2.2
    cam.animation_data_clear(); cam.constraints.clear() if hasattr(cam,'constraints') else None
    cam.location = c; d = Vector(t) - Vector(c); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True)
