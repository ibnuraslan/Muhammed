"""Close-up crops of hand contacts. blender -b film.blend --python hand_closeups.py -- OUT_DIR SPEC [size=360] [spp=12]
SPEC: comma list of frame:Rig:Side (e.g. 80:Hero:R,187:Hero:L). For each, a temporary 50 mm camera looks at
the hand's fingertip centroid from 0.32 m, once along the film camera's view direction (what the viewer sees)
and once from 90 deg to the side, so contacts hidden in the film view are still checked."""
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; SPEC = [s.split(":") for s in a[1].split(",")]
SIZE = int(a[2]) if len(a) > 2 else 360; SPP = int(a[3]) if len(a) > 3 else 12
sc = bpy.context.scene; O = bpy.data.objects; r = sc.render
r.resolution_x = r.resolution_y = SIZE; r.resolution_percentage = 100
sc.cycles.samples = SPP; sc.cycles.use_denoising = True; r.image_settings.file_format = 'JPEG'
r.use_stamp = True; r.use_stamp_note = True; r.stamp_font_size = 11
for k in ("date","time","render_time","camera","lens","scene","filename","memory","hostname","marker","sequencer_strip","frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True
film = sc.camera
cam = O.new("HC", bpy.data.cameras.new("HC")) if False else bpy.data.objects.new("HC", bpy.data.cameras.new("HC"))
sc.collection.objects.link(cam); cam.data.lens = 50; cam.data.clip_start = 0.01
for f, rig, side in SPEC:
    f = int(f); sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    body = next(c for c in O[rig].children if c.type == 'MESH' and c.vertex_groups.get("finger1-3.L") and len(c.data.vertices) > 10000)
    be = body.evaluated_get(dg); m = be.to_mesh(); mw = be.matrix_world
    gi = {body.vertex_groups[f"finger{k}-3.{side}"].index for k in range(1, 6)}
    pts = [mw @ v.co for v in m.vertices if any(g.group in gi and g.weight > 0.5 for g in v.groups)]
    be.to_mesh_clear()
    c = sum(pts, Vector()) / len(pts)
    view = (film.matrix_world.translation - c).normalized()
    side_dir = view.cross(Vector((0, 0, 1))).normalized()
    for tag, d in (("film", view), ("side", (side_dir + Vector((0, 0, 0.35))).normalized())):
        cam.location = c + d * 0.32
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.camera = cam; r.stamp_note_text = f"{rig} {side} {tag}"
        r.filepath = f"{OUT}/hc_{f:04d}_{rig}_{side}_{tag}.jpg"
        bpy.ops.render.render(write_still=True)
    sc.camera = film
print("CLOSEUPS_DONE")
