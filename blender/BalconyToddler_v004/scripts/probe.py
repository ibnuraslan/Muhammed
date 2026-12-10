"""quick camera-plan probe: visibility of people/props at chosen frames without keying the camera
blender -b film.blend --python probe.py -- plan.json f1,f2,...  (or 'cuts' for every swap frame pair)"""
import bpy, sys, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
PA = sys.argv[sys.argv.index("--") + 1:]
CAM_NOBUILD = True
sys.argv = ["x", "--", PA[0]]
exec(open("/home/user/Muhammed/blender/BalconyToddler_v004/scripts/02_camera.py").read())
if PA[1] == "cuts":
    FR = []
    for b in (554, 633, 692, 743, 807, 1256, 1405, 1497): FR += [b - 1, b]
else:
    FR = []
    for part in PA[1].split(","):
        if "-" in part: a_, b_ = part.split("-"); FR += list(range(int(a_), int(b_) + 1, 2))
        else: FR.append(int(part))
cd = bpy.data.cameras.new("PROBE"); cam = bpy.data.objects.new("PROBE", cd); sc.collection.objects.link(cam)
src = shots[0][0].data; cd.sensor_fit = src.sensor_fit; cd.sensor_width = src.sensor_width; cd.clip_end = 300
sc.camera = cam
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
BONES = ['head', 'spine03', 'spine05', 'wrist.L', 'wrist.R', 'foot.L', 'foot.R', 'lowerleg01.L', 'lowerleg01.R']
props = [bpy.data.objects[n] for n in ('ChairCarry', 'ChairTop', 'Table')]
def char_of(o):
    while o is not None:
        if o.type == 'ARMATURE': return o.name
        o = o.parent
for f in FR:
    st = state(f); sc.frame_set(f)
    cam.location = st["P"]; cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = fwd(st["yaw"], st["pitch"]).to_track_quat('-Z', 'Y'); cd.lens = lens_of(st["fov"])
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); C = cam.location.copy()
    seen = []
    items = [(a.name, [a.matrix_world @ a.pose.bones[b].head for b in BONES]) for a in arms] + [(p.name, [p.matrix_world @ Vector(c) for c in p.bound_box]) for p in props]
    for n, pts in items:
        k = 0
        for P in pts:
            v = world_to_camera_view(sc, cam, P)
            if not (0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0.05): continue
            d = P - C; hit, loc, nn, ii, ob, mm = sc.ray_cast(dg, C, d.normalized(), distance=d.length + 0.2)
            if (not hit) or (loc - C).length >= d.length - 0.10 or char_of(ob.original) == n or ob.name == n: k += 1
        if k: seen.append(f"{n}:{k}")
    hit, loc, nn, ii, ob, mm = sc.ray_cast(dg, C, fwd(st["yaw"], st["pitch"]), distance=100)
    print("PROBE", f, "cam(%.2f,%.2f,%.2f) yaw %.0f pitch %.0f lens %.0f" % (*st["P"], math.degrees(st["yaw"]), math.degrees(st["pitch"]), lens_of(st["fov"])),
          "center->", (ob.name if hit else "sky"), "| seen", " ".join(seen))
