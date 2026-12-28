"""SEATING RULE stills: front / side / 3-4 view of each seated set-up.  blender -b film.blend --python seat_stills.py -- OUT SET RIG:ROOT:FRAME ..."""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vis
A = sys.argv[sys.argv.index('--') + 1:]; OUT, SETN, JOBS = A[0], A[1], A[2:]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; r = sc.render
for cname in vis.SETS:
    c = bpy.data.collections.get(cname)
    if c:
        for o in list(c.all_objects):
            if o is None: continue
            if o.type == 'LIGHT' and o.data and o.data.type == 'SUN': continue
            if o.animation_data: o.animation_data_clear()
            o.hide_render = o.hide_viewport = cname != SETN
r.resolution_x, r.resolution_y = 540, 960; sc.cycles.samples = 8; r.use_motion_blur = False; r.use_compositing = False
sc.cycles.use_denoising = True; r.image_settings.file_format = 'JPEG'; r.use_simplify = True; sc.cycles.texture_limit_render = '1024'
cam = bpy.data.objects.new('SeatCam', bpy.data.cameras.new('SeatCam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = float(os.environ.get('SS_LENS', '30')); DIST = float(os.environ.get('SS_DIST', '2.0'))
for job in JOBS:
    rig_n, root_n, f = job.split(':'); f = int(f); sc.frame_set(f)
    rig = bpy.data.objects[rig_n]; root = bpy.data.objects[root_n]
    pv = rig.matrix_world @ rig.pose.bones['mixamorig:Hips'].head
    hb = rig.matrix_world.to_3x3() @ rig.pose.bones['mixamorig:Hips'].matrix.to_3x3()
    fwd = Vector((hb.col[2].x, hb.col[2].y, 0)).normalized(); left = Vector((-fwd.y, fwd.x, 0))
    for nm, d in (('front', fwd), ('side', left), ('34', (fwd + left).normalized())):
        cam.location = pv + d * DIST + Vector((0, 0, 0.25)); cam.rotation_euler = (pv + Vector((0, 0, 0.1)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        keep = {rig} | set(rig.children_recursive); hidden = []
        for _ in range(40):   # hide occluders between lens and pelvis (truss, other furniture) so the seat contact is visible
            dg = bpy.context.evaluated_depsgraph_get(); d_ = pv - cam.location
            hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, cam.location, d_.normalized(), distance=d_.length - 0.45)
            if not hit or ob in keep: break
            ob = bpy.data.objects.get(ob.name) or ob; ob.hide_render = ob.hide_viewport = True; hidden.append(ob)
        r.filepath = os.path.join(OUT, f'seat_{rig_n}_{f}_{nm}.jpg'); bpy.ops.render.render(write_still=True)
        for ob in hidden: ob.hide_render = ob.hide_viewport = False
