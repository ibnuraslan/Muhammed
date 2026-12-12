"""FloatingCrosswalk v002: the flat-paint proof in the overhead. One oncoming car (a linked copy of the parked
Riverside '88, so the meshes and textures are shared) drives down the left lane straight across the painted "blocks"
with no bump, seen from the near-orthographic top view (about f625-660).
blender -b in.blend --python 14_traffic.py -- out.blend
It waits under the road until f560, enters out of frame at y +16 and leaves every shot behind the camera. At f1230 it
drops under the road again (out of view: every shot from 700 to 1229 looks +y, ahead of it)."""
import bpy, sys
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects
src = O["Parked0"]
X, Y0, V = -1.5, 16.0, 0.23                      # left lane, entry y, 0.23 m/frame = 50 km/h toward -y
F_IN, F_OUT = 560, 1230
root = bpy.data.objects.new("Traffic", None); root.empty_display_size = 1.0
for c in src.users_collection: c.objects.link(root)
root.rotation_euler = src.rotation_euler.copy()
copies = {src: root}
for o in sorted(src.children_recursive, key=lambda x: len(x.name)):
    pass
def dup(o, parent_new):
    n = bpy.data.objects.new("Traffic_" + o.name, o.data)
    for c in o.users_collection: c.objects.link(n)
    n.parent = parent_new; n.parent_type = o.parent_type; n.parent_bone = o.parent_bone
    n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    n.location, n.rotation_mode = o.location.copy(), o.rotation_mode
    n.rotation_euler = o.rotation_euler.copy(); n.rotation_quaternion = o.rotation_quaternion.copy(); n.scale = o.scale.copy()
    n.hide_render, n.visible_shadow = o.hide_render, o.visible_shadow
    for m in o.modifiers:
        nm = n.modifiers.new(m.name, m.type)
        for k in ("levels", "render_levels"):
            if hasattr(m, k): setattr(nm, k, getattr(m, k))
    for ch in o.children: dup(ch, n)
for ch in src.children: dup(ch, root)
n_copies = len(root.children_recursive)

def key(f, loc, interp='LINEAR'):
    root.location = loc; root.keyframe_insert("location", frame=f)
key(1, (X, Y0, -4.0)); key(F_IN - 1, (X, Y0, -4.0))
key(F_IN, (X, Y0, 0.0)); key(F_OUT - 1, (X, Y0 - V * (F_OUT - 1 - F_IN), 0.0))
key(F_OUT, (X, Y0 - V * (F_OUT - 1 - F_IN), -4.0))
act = root.animation_data.action
try: fcs = list(act.fcurves)
except AttributeError: fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for fc in fcs:
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT' if int(kp.co.x) in (1, F_IN - 1, F_OUT - 1) else 'LINEAR'
# the wheels turn with the speed (radius about 0.30 m)
import math
for o in root.children_recursive:
    if "wheel" in o.name.lower() and o.type == 'MESH' and "steer" not in o.name.lower():
        o.rotation_mode = 'XYZ'; r0 = o.rotation_euler.x
        o.rotation_euler.x = r0; o.keyframe_insert("rotation_euler", index=0, frame=F_IN)
        o.rotation_euler.x = r0 - V * (F_OUT - 1 - F_IN) / 0.30; o.keyframe_insert("rotation_euler", index=0, frame=F_OUT - 1)
        try: ff = list(o.animation_data.action.fcurves)
        except AttributeError: ff = [fc for l in o.animation_data.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in ff:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
sc.frame_set(640)
print("TRAFFIC copies", n_copies, "at f640", tuple(round(x, 2) for x in root.matrix_world.translation),
      "crosses y 1.5..-6 at f", F_IN + round((Y0 - 1.5) / V), "-", F_IN + round((Y0 + 6) / V))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("TRAFFIC_SAVED", OUT)
