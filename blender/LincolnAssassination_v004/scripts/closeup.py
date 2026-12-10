"""closeups: blender -b f.blend --python closeup.py -- outdir 'frame:rig:bone:dist:ax,ay,az;...' [res] [spp]
Places a temp 50 mm camera at bone + dir*dist looking at the bone (fingers/hand crops)."""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; specs = a[1].split(";"); res = int(a[2]) if len(a) > 2 else 480; spp = int(a[3]) if len(a) > 3 else 16
sc = bpy.context.scene; r = sc.render
cd = bpy.data.cameras.new("TMPC"); cd.lens = 50; cd.clip_start = 0.01; co = bpy.data.objects.new("TMPC", cd); sc.collection.objects.link(co)
for o in bpy.data.objects:
    if o.name == "CAM_FlashCard": o.hide_render = True
sc.camera = co; r.resolution_x = r.resolution_y = res; r.resolution_percentage = 100
sc.cycles.samples = spp; sc.cycles.use_denoising = True; r.image_settings.file_format = 'JPEG'
for sp in specs:
    f, rig, bone, dist, d = sp.split(":"); f = int(f); dist = float(dist); d = Vector([float(x) for x in d.split(",")]).normalized()
    sc.frame_set(f); R = bpy.data.objects[rig]; p = R.matrix_world @ R.pose.bones[bone].head
    co.location = p + d * dist; co.rotation_euler = (p - co.location).to_track_quat('-Z', 'Y').to_euler()
    r.filepath = "%s/c_%04d_%s_%s_%s.jpg" % (out, f, rig, bone, sp.split(":")[4].replace(",", "_"))
    bpy.ops.render.render(write_still=True)
