"""Debug/contact stills: render frames of S01_anim.blend at low res.
  python3 06_Animation/S01/stills.py OUT_DIR "frame[:cam|auto:char:dist:height:az]" ...  [--res 480x270] [--blend path]
cam: a camera object name, 'shot' (the marker camera of that frame) or 'auto:<rig>:<dist>:<z>:<az deg>' (looks at the rig's hips)."""
import bpy, sys, os, math
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
blend = os.path.join(os.path.dirname(os.path.abspath(__file__)), "S01_anim.blend")
res = (480, 270)
if "--blend" in args:
    i = args.index("--blend"); blend = args[i + 1]; del args[i:i + 2]
if "--res" in args:
    i = args.index("--res"); res = tuple(int(x) for x in args[i + 1].split("x")); del args[i:i + 2]
out = args[0]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = res
sc.render.use_stamp = False
cam = bpy.data.objects.get("DBG_cam")
if cam is None:
    cam = bpy.data.objects.new("DBG_cam", bpy.data.cameras.new("DBG_cam"))
    sc.collection.objects.link(cam)
for spec in args[1:]:
    parts = spec.split(":")
    f = int(parts[0])
    sc.frame_set(f)
    name = f"{f:04d}"
    if len(parts) > 1 and parts[1] == "auto":
        rig = bpy.data.objects[parts[2] + "_rig"]
        dist, z, az = float(parts[3]), float(parts[4]), math.radians(float(parts[5]))
        lens = float(parts[6]) if len(parts) > 6 else 35
        h = rig.matrix_world @ rig.pose.bones["root"].tail
        tgt = Vector((h.x, h.y, z))
        cam.location = tgt + Vector((math.sin(az) * dist, -math.cos(az) * dist, 0.15))
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sc.camera = cam
        name += f"_{parts[2]}_{int(float(parts[5]))}"
    elif len(parts) > 1 and parts[1] != "shot":
        sc.camera = bpy.data.objects[parts[1]]
        name += "_" + parts[1]
    else:
        m = [mk for mk in sc.timeline_markers if mk.frame <= f]
        if m:
            mk = max(m, key=lambda x: x.frame)
            sc.camera = mk.camera
            name += "_" + mk.name
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("STILL", sc.render.filepath, flush=True)
