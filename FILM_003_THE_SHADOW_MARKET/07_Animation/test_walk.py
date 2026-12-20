"""walk-cycle check: Mara + Elias walking side by side, side view, workbench, contact strip.
    blender -b -P 07_Animation/test_walk.py
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import anim_lib as A

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = bpy.data.collections.new("T"); sc.collection.children.link(C)
out = os.path.join(A.FILM, "review", "film", "_tests"); os.makedirs(out, exist_ok=True)
rigs = []
for nm, y in (("mara", 0.6), ("elias", -0.4)):
    r, m = A.load_hero(nm, C)
    r.location = (0, y, 0)
    R = A.Rig(r, m)
    for f in range(1, 49, 2):
        t = (f - 1) / 24
        P, x = A.walk_pose(R, t, speed=1.1 if nm == "mara" else 1.1, stride=0.34 * R.H if nm == "mara" else 0.42 * R.H, tired=0.3)
        R.key(P, f, face={"blink_L": A.blinks(t, [0.8]), "blink_R": A.blinks(t, [0.8])})
    R.finish()
    rigs.append(r)
# ground grid
bpy.ops.mesh.primitive_plane_add(size=10, location=(2, 0, 0))
cd = bpy.data.cameras.new("c"); cd.lens = 35
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (1.0, -4.0, 0.8); A.look_at(cam, (1.0, 0, 0.7)); cd.lens = 28
sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "TEXTURE"
for f in range(1, 49, 4):
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"walk_{f:03d}.png"); bpy.ops.render.render(write_still=True)
print("DONE")
