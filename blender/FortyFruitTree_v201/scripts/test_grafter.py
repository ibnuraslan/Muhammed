import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix, Euler
from lib import *
from char import *
from props import *
a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[0]; LEAN = float(a[1]) if len(a) > 1 else 10
sc = bpy.context.scene
bpy.context.view_layer.layer_collection.children['LIB'].exclude = True
C = coll('CHAR')
root, rig, body = append_grafter('/tmp/claude-0/s/343149946085/scratchpad/rig/main_rigged.blend', C)
root.location = (-0.02, -0.98, 0); root.rotation_euler = (0, 0, 0)
T = add_ik(rig, C)
f = 1
key_pose(rig, f, {'Spine': (LEAN * 0.4, 0, 0), 'Spine1': (LEAN * 0.4, 0, 0), 'Spine2': (LEAN * 0.2, 0, 0), 'Neck': (12, 0, 0), 'Head': (14, 0, 0),
                  'LeftArm': (0, 0, 0)})
G1 = Vector((0.40, -0.92, 1.34)); d = Vector((0.36, -0.905, 0.22)).normalized()
n0 = Vector((-1, 0, 0.5)); n = (n0 - n0.dot(d) * d).normalized(); S = G1 + n * 0.0285
Yh = Vector((0.75, 0.2, -0.6)).normalized(); bh = Vector((0.35, 0.1, -0.9))
M = frame_from(Yh, -bh)           # hand X = -blade direction
X, Y, Z = M.col[0], M.col[1], M.col[2]
wrist = S + X * 0.065 - Y * 0.068 + Z * 0.022
key_ik(T, 'R', f, wrist, [math.degrees(v) for v in M.to_euler('XYZ')], (0.0, -1.6, 0.9))
grip(rig, f, 'R', 'fist'); grip(rig, f, 'L', 'relaxed')
bpy.context.view_layer.update()
kn, kh, kb = knife(C)
kw = Matrix.Translation(S + X * 0.105 - X * 0.105) @ M.to_4x4()   # knife frame: origin at blade/handle joint
kw = Matrix.Translation(wrist + Y * 0.068 - Z * 0.022) @ M.to_4x4()
parent_to_bone(kn, rig, P + 'RightHand', kw)
cam = bpy.data.cameras.new('tc'); co = bpy.data.objects.new('tc', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x = 360; sc.render.resolution_y = 640; sc.cycles.samples = 24
for nm, loc, tg, lens, fs in (('macro', (0.25, -1.38, 1.52), S, 85, 5.6), ('med', (1.6, -2.6, 1.5), (0.2, -0.9, 1.25), 30, 5.6),
                              ('face', (0.75, -1.55, 1.62), (0.0, -0.95, 1.62), 50, 4.0), ('hand', (0.55, -0.55, 1.45), wrist, 60, 8)):
    co.location = loc; co.rotation_euler = (Vector(tg) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lens
    cam.dof.use_dof = True; cam.dof.aperture_fstop = fs; cam.dof.focus_distance = (Vector(tg) - Vector(loc)).length
    sc.render.filepath = OUT + '_' + nm + '.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '.blend')
