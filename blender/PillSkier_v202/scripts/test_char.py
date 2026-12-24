import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; from char import *
A = sys.argv[sys.argv.index('--') + 1:]; RIG, AS, OUT = A
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.view_settings.view_transform = 'AgX'
C = coll('CHAR'); root, rig, body, cc = append_main(RIG, C)
cap, scarf = costume(body, rig, cc, AS)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(AS + '/hdri/snowy_field_2k.hdr')
w.node_tree.links.new(e.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
bpy.ops.mesh.primitive_plane_add(size=20); g = bpy.context.active_object; g.data.materials.append(mat_pbr('Snow', AS + '/snow_02', scale=0.5))
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(30))
# pose: right palm up in front, left arm relaxed
grip(rig, 1, 'R', 'palm'); grip(rig, 1, 'L', 'relaxed')
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
shots = [((3.2, 0, 1.1), (0, 0, 0.95), 35), ((0, 3.2, 1.1), (0, 0, 0.95), 35), ((-3.2, 0, 1.1), (0, 0, 0.95), 35),
         ((0.75, -0.35, 1.68), (0.05, 0, 1.64), 50), ((0.45, 0.55, 1.75), (0.05, 0, 1.66), 50), ((0.6, -0.5, 0.95), (0.05, -0.25, 0.85), 50)]
for i, (l, t, lens) in enumerate(shots):
    cam.location = l; cam.rotation_euler = look_euler(l, t); cam.data.lens = lens
    sc.render.filepath = f'{OUT}/c{i}.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/char_test.blend')
