"""Look test: FATHER + RICH side by side, bright studio, 540x960 still.  blender -b --factory-startup --python test_cast.py -- RIGDIR OUT.png"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector as V
from hlib import *
import chars, perf, char as CH
A_ = sys.argv[sys.argv.index('--') + 1:]; RD, OUTP = A_[0], A_[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'
C = coll('CHAR')
fr, frig, fbody, fik = chars.father(os.path.join(RD, 'Main_rig.blend'), C)
rr, rrig, rbody, rik = chars.rich(os.path.join(RD, 'Second_rig.blend'), C)
F = perf.Actor('f', fr, frig, fbody, fik, 100); R = perf.Actor('r', rr, rrig, rbody, rik, 100)
F.stance(1, 0, -0.45, 0, -70); R.stance(1, 0, 0.45, 0, -110)
for a in (F, R):
    a.body(1, lean=2, pitch=-3); a.legs(1, 'stand')
F.handL('R', 1, (0.32, -0.12, 1.15), (0.2, 0.3, 1), (0, -1, 0.2)); F.grip(1, 'R', 'pinch')
R.handL('L', 1, (0.3, 0.12, 1.05), (0.3, 0, 1), (0, 1, 0.2)); R.grip(1, 'L', 'relaxed')
F.fb(1, 'hopeful', 1); R.fb(1, 'cold_smile', 1)
F.finalize(breathe=False); R.finalize(breathe=False)
fl = bpy.data.objects.new('floor', bpy.data.meshes.new('floor')); import bmesh
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=10); bm.to_mesh(fl.data); sc.collection.objects.link(fl)
fl.data.materials.append(mat_basic('fl', '#8FB9C2', 0.6))
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.7, 0.8, 1)
for loc, en, col in (((3, -2, 3), 600, '#FFE6C8'), ((2, 3, 2.5), 300, '#BFE8FF'), ((-2, 0, 3), 400, '#FFFFFF')):
    l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA')); l.data.energy = en; l.data.size = 2; l.data.color = srgb(col)[:3]
    l.location = loc; sc.collection.objects.link(l); d = V((0, 0, 1.2)) - V(loc); l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (3.2, 0, 1.45); cam.rotation_euler = (V((0, 0, 1.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40
sc.frame_set(1)
r = sc.render; r.resolution_x, r.resolution_y = 540, 960; sc.cycles.samples = 24; sc.cycles.use_denoising = True
r.filepath = OUTP; bpy.ops.render.render(write_still=True)
# face close-ups
for nm, a in (('f', F), ('r', R)):
    hd = a.rig.matrix_world @ a.rig.pose.bones['mixamorig:Head'].head + V((0, 0, 0.08))
    cam.location = hd + a.WD(1, (0.55, 0, 0.02)); cam.rotation_euler = (hd - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 60
    r.filepath = OUTP.replace('.png', f'_{nm}face.png'); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTP.replace('.png', '.blend'))
