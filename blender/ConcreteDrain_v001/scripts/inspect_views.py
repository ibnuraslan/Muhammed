"""Quick layout check: blender -b X.blend --python inspect_views.py -- OUTDIR "name:px,py,pz:tx,ty,tz:lens" ...  (+ prints prop bboxes)"""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
for n in ("Wheelbarrow", "CementBag", "HouseHer", "Grate", "Car", "Ruth", "Sign"):
    o = bpy.data.objects.get(n)
    if o and o.type == 'MESH':
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        print("BB", n, [round(min(v[i] for v in bb), 2) for i in range(3)], [round(max(v[i] for v in bb), 2) for i in range(3)])
cam = bpy.data.objects.get("InspectCam")
if not cam:
    cam = bpy.data.objects.new("InspectCam", bpy.data.cameras.new("InspectCam")); sc.collection.objects.link(cam)
sc.camera = cam
if not sc.world:
    sc.world = bpy.data.worlds.new("W")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get("Background")
if bg and not bg.inputs[0].is_linked: bg.inputs[0].default_value = (0.5, 0.65, 0.9, 1); bg.inputs[1].default_value = 1.0
if not [o for o in sc.objects if o.type == 'LIGHT']:
    s = bpy.data.objects.new("TmpSun", bpy.data.lights.new("TmpSun", 'SUN')); sc.collection.objects.link(s)
    s.data.energy = 4; s.rotation_euler = (0.8, 0.2, 2.5)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = int(os.environ.get("RX", 270)), int(os.environ.get("RY", 480)); r.resolution_percentage = 100
f = int(os.environ.get("FRAME", sc.frame_current)); sc.frame_set(f)
for spec in a[1:]:
    nm, p, t, lens = spec.split(":")
    p = Vector([float(x) for x in p.split(",")]); t = Vector([float(x) for x in t.split(",")])
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = float(lens)
    cam.data.clip_start = 0.02; cam.data.clip_end = 400
    r.filepath = os.path.join(out, nm + ".png"); bpy.ops.render.render(write_still=True)
print("INSPECT_DONE")
