import bpy, sys, math, re
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; OUTD = a[0]; RES = int(a[1]); SPP = int(a[2]); JOBS = a[3].split(';')
sc = bpy.context.scene; r = sc.render; OB = bpy.data.objects
r.resolution_x, r.resolution_y, r.resolution_percentage = RES, RES * 16 // 9, 100
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.use_motion_blur = False; r.image_settings.file_format = 'JPEG'
cd = bpy.data.cameras.new('SeatCam'); cd.lens = 30; cam = bpy.data.objects.new('SeatCam', cd); sc.collection.objects.link(cam)
for o in OB:
    if o.type == 'MESH' and re.search(r'laptop|LogoSticker|KB|Heart|Caption', o.name, re.I): o.hide_render = True
for job in JOBS:  # char,frame,label
    c, f, lab = job.split(','); f = int(f)
    sc.frame_set(f); sc.camera = cam
    rig = OB[c + '_Rig']; pel = rig.matrix_world @ rig.pose.bones['mixamorig:Hips'].head
    fwd = (rig.matrix_world.to_3x3() @ Vector((1, 0, 0))); fwd.z = 0; fwd.normalize()
    for name, ang in (('front', 0), ('34', 40), ('side', 90)):
        d = Vector((fwd.x * math.cos(math.radians(ang)) - fwd.y * math.sin(math.radians(ang)), fwd.x * math.sin(math.radians(ang)) + fwd.y * math.cos(math.radians(ang)), 0))
        tgt = pel + Vector((0, 0, 0.05)); pos = tgt + d * 2.3 + Vector((0, 0, 0.35))
        cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
        cd.clip_start = 1.1; cd.clip_end = 6
        sc.frame_set(f); cam.location = pos
        r.filepath = f'{OUTD}/{lab}_{name}.jpg'; bpy.ops.render.render(write_still=True)
        print('STILL', lab, name, flush=True)
