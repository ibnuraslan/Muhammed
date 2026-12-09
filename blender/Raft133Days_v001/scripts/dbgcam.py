import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
outdir = a[0]; frames = [int(x) for x in a[1].split(",")]
pos = Vector([float(x) for x in a[2].split(",")]) if len(a) > 2 and a[2] != "cam" else None
tgt = Vector([float(x) for x in a[3].split(",")]) if len(a) > 3 else None
w = int(a[4]) if len(a) > 4 else 270
sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y = w, int(w * 16 / 9); sc.cycles.samples = 8; sc.cycles.use_adaptive_sampling = False
r.use_simplify = True; r.simplify_subdivision_render = 1; r.use_motion_blur = False
if pos is not None:
    cd = bpy.data.cameras.new("Dbg"); co = bpy.data.objects.new("Dbg", cd); sc.collection.objects.link(co); cd.lens = float(a[5]) if len(a) > 5 else 35
    co.location = pos; co.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    for m in bpy.data.markers if hasattr(bpy.data, 'markers') else []: pass
r.use_stamp = True; r.use_stamp_frame = True; r.use_stamp_date = r.use_stamp_time = r.use_stamp_render_time = r.use_stamp_camera = r.use_stamp_lens = r.use_stamp_scene = r.use_stamp_filename = False
for f in frames:
    sc.frame_set(f); r.filepath = "%s/d_%04d.png" % (outdir, f); bpy.ops.render.render(write_still=True)
