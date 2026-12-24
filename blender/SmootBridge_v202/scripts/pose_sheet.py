"""Pose test sheet for MAIN: blender -b --python pose_sheet.py -- RIG.blend OUTDIR [names]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import hairfix, body as BD, poses as PS
a = sys.argv[sys.argv.index('--') + 1:]; RIG, OUT = a[0], a[1]; ONLY = a[2].split(',') if len(a) > 2 and a[2] else None
COL = a[3] if len(a) > 3 else 'Main'
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(RIG, link=False) as (s, d): d.collections = [COL]
sc = bpy.context.scene; sc.collection.children.link(bpy.data.collections[COL])
if COL == 'Main': hairfix.apply()
rig = bpy.data.objects[COL + '_Rig']; B = BD.Body(rig)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.78, 0.85, 1)
sun = bpy.data.objects.new('S', bpy.data.lights.new('S', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 4; sun.rotation_euler = (math.radians(40), 0, math.radians(70))
bpy.ops.mesh.primitive_plane_add(size=8); gp = bpy.context.object
gm = bpy.data.materials.new('G'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (0.5, 0.45, 0.4, 1); gp.data.materials.append(gm)
cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.render.resolution_x = 360; sc.render.resolution_y = 360
sc.view_settings.view_transform = 'AgX'
G_ALL = ('ballR', 'ballL', 'heelR', 'heelL', 'kneeR', 'kneeL', 'palmR', 'palmL', 'elbowR', 'elbowL', 'chest', 'toeR', 'toeL')
T = {
 'stand': (PS.stand(), PS.ORIENT_STAND(90)),
 'squat': (PS.squat(), PS.ORIENT_STAND(90)),
 'squat50': (PS.squat(lean=55), PS.ORIENT_STAND(90)),
 'kneel1': (PS.kneel1(), PS.ORIENT_STAND(90)),
 'allfours': (PS.allfours(), PS.ORIENT_PRONE(90)),
 'sphinx': (PS.sphinx(head=(0, -30, 0)), PS.ORIENT_PRONE(90)),
 'pushup': (PS.pushup(), PS.ORIENT_TILT(78, 90)),
 'fall45': (PS.plank_fall(), PS.ORIENT_TILT(45, 90)),
 'stepL': (PS.step('contact', 'L'), PS.ORIENT_STAND(90)),
 'passL': (PS.step('pass', 'L'), PS.ORIENT_STAND(90)),
}
for name, (pose, orient) in T.items():
    if ONLY and name not in ONLY: continue
    W = BD.bake(B, [(1, pose, orient, Vector((1.6, 0, 1.0)))], 1, 1, grounds=[(G_ALL, 1, 1, 0.0)],
                report={1: ['palmR', 'elbowR', 'kneeR', 'ballR', 'chest', 'head']})[1]
    sc.frame_set(1)
    hd = B.point(W, 'head'); c = (W['Hips'].translation + hd) / 2
    for view, off in (('side', Vector((3.2, 0.0, 0.25))), ('q34', Vector((2.2, 2.2, 0.9)))):
        cam.location = c + off; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 40
        sc.render.filepath = f'{OUT}/{name}_{view}.png'; bpy.ops.render.render(write_still=True)
    rig.animation_data_clear()
print('SHEET_DONE')
