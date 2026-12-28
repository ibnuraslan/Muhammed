import bpy, sys, os, math, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector
import hairfix, wardrobe, char as CH, perf, assets as A, set_office
from hlib import srgb, coll
args = sys.argv[sys.argv.index('--') + 1:]; OUT, RIG, RES, UI = args[0], args[1], int(args[2]), args[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
ui = dict(wall=sorted(glob.glob(os.path.join(UI, 'ad_*.png'))), emp_monitor=os.path.join(UI, 'emp_monitor.png'),
          pad_idle=os.path.join(UI, 'pad_idle.png'), elev=os.path.join(UI, 'elev_atlas.png'), city=os.path.join(UI, 'city.png'))
O = Vector((0, 0, 0))
C, OFF = set_office.build(O, ui, FONT)
C_CH = coll('CHAR')
root, rig, body = CH.append_grafter(RIG, C_CH)
hairfix.apply(); wardrobe.add_restpos(bpy.data.objects['Main_Body']); wardrobe.add_restpos(bpy.data.objects['Main_Shirt']); wardrobe.lead()
ikt = CH.add_ik(rig, C_CH)
a = perf.Actor('lead', root, rig, body, ikt, 400)
a.stance(1, 0.0, -0.78, 0, 90); a.legs(1, 'stand'); a.body(1, 14, 4, 0, 2)
for s, sg in (('L', 1), ('R', -1)):
    a.handL(s, 1, (0.42, sg * 0.30, 0.755), (0.9, sg * 0.25, 0), (0, 0, -1), 1.0, 'out'); a.grip(1, s, 'flat')
a.fb(1, 'shout', 1); a.finalize(breathe=False)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
t = N.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.join(A.PH, 'hdri', 'potsdamer_platz_2k.hdr'))
L.new(t.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 0.5
A.hide_lib()
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.dof.use_dof = True
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -0.3
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9
def shot(name, loc, tgt, lens, fs):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = fs
    sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)
shot('office_mcu.png', Vector((-0.55, 0.42, 1.28)), Vector((0.0, -0.78, 1.52)), 40, 2.8)
shot('office_wide.png', Vector((-1.2, -3.9, 1.65)), Vector((0.8, 2.5, 1.0)), 22, 8)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'test_office.blend'))
