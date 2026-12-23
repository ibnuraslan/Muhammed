"""suit test: MAIN in the EVA suit, float pose, MCU + full body, sun + Earth-ish backdrop."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Euler
from clib import *
import char as CH, suit
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = 'AgX'
c = coll('MAIN')
root, rig, body = CH.append_grafter('/opt/assets/fic003/Main_rig.blend', c)
O = bpy.data.objects
parts = suit.build(rig, body, O['Main_Shirt'], O['Main_Trousers'], O['Main_Footwear'], c)
for n in ('Main_Shirt', 'Main_Trousers', 'Main_Footwear'): O[n].hide_render = True
# float pose
pose = {'LeftUpLeg': (-12, 0, 0), 'RightUpLeg': (-8, 0, 0), 'LeftLeg': (25, 0, 0), 'RightLeg': (18, 0, 0)}
CH.key_pose(rig, 1, pose)
T = CH.add_ik(rig, c)
CH.key_ik(T, 'L', 1, (0.22, 0.27, 1.02), (0, 0, 0), (-0.35, 0.45, 1.15), 1.0, 0.0)
CH.key_ik(T, 'R', 1, (0.30, -0.20, 1.18), (0, 0, 0), (-0.35, -0.45, 1.15), 1.0, 0.0)
CH.grip(rig, 1, 'L', 'relaxed'); CH.grip(rig, 1, 'R', 'relaxed')
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.006, 0.012, 1)
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 4.5; sd.angle = 0.02; s = O.new('Sun', sd); sc.collection.objects.link(s); s.rotation_euler = (math.radians(50), 0, math.radians(-60))
bpy.ops.mesh.primitive_uv_sphere_add(radius=60, location=(-30, 0, -75)); e = bpy.context.active_object
e.data.materials.append(mat_basic('EarthT', '#2F6FC2', rough=0.6))
fd = bpy.data.lights.new('Fill', 'AREA'); fd.energy = 30; fd.size = 1.5; f = O.new('Fill', fd); sc.collection.objects.link(f); f.location = (1.2, 0.6, 1.7)
f.rotation_euler = (0, math.radians(70), math.radians(25))
camd = bpy.data.cameras.new('C'); cam = O.new('C', camd); sc.collection.objects.link(cam); sc.camera = cam
tt = cam.constraints.new('TRACK_TO'); tg = O.new('T', None); sc.collection.objects.link(tg); tt.target = tg
for k, (loc, t, lens) in enumerate((((0.75, -0.25, 1.62), (0, 0, 1.58), 50), ((3.2, -1.3, 1.2), (0, 0, 0.95), 35), ((-0.9, 1.6, 1.4), (0, 0, 1.2), 30))):
    cam.location = loc; tg.location = t; camd.lens = lens
    sc.render.filepath = f'{OUT}_{k}.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '.blend')
