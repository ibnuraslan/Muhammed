"""Close-up crops of hand contacts. blender -b film.blend -P hand_crops.py -- OUTDIR "Rig:side:frame[:dist]" ...
A temporary camera sits on the film camera's side of the hand, `dist` m from the fingertip centre (default 0.35),
aimed at the fingers; 270x480, Cycles 16 spp + OIDN. Image name: <rig>_<side>_<frame>.jpg"""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; jobs = a[1:]
sc = bpy.context.scene; r = sc.render; film = sc.camera
r.resolution_x, r.resolution_y, r.resolution_percentage = 270, 480, 100
sc.cycles.samples = 16; sc.cycles.use_denoising = True; r.image_settings.file_format = 'JPEG'
r.use_simplify = True; r.simplify_subdivision_render = 1
cd = bpy.data.cameras.new("CropCam"); cd.lens = 50; cd.clip_start = 0.01
cc = bpy.data.objects.new("CropCam", cd); sc.collection.objects.link(cc)
for j in jobs:
    parts = j.split(":"); rig, side, f = parts[0], parts[1], int(parts[2]); dist = float(parts[3]) if len(parts) > 3 else 0.35
    sc.frame_set(f); o = bpy.data.objects[rig]
    tips = [o.matrix_world @ o.pose.bones[f"finger{k}-3.{side}"].tail for k in range(1, 6)]
    c = sum(tips, Vector()) / 5
    d = (film.matrix_world.translation - c).normalized()
    cc.location = c + d * dist
    q = (c - cc.location).to_track_quat('-Z', 'Y'); cc.rotation_euler = q.to_euler()
    sc.camera = cc; r.filepath = f"{out}/{rig}_{side}_{f:04d}.jpg"
    bpy.ops.render.render(write_still=True); sc.camera = film
    print("CROP", r.filepath)
