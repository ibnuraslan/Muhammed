import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector
import hairfix, wardrobe, char as CH, perf, assets as A, set_booth
from hlib import srgb, coll
OUT = sys.argv[sys.argv.index('--') + 1]; RIG = sys.argv[sys.argv.index('--') + 2]; RES = int(sys.argv[sys.argv.index('--') + 3])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer
BR = os.path.join(HERE, '..', '..', 'assets', 'brand')
C, CAMS, H = set_booth.build(Vector((0, 0, 0)), BR)
C_CH = coll('CHAR')
root, rig, body = CH.append_grafter(RIG, C_CH)
hairfix.apply(); wardrobe.add_restpos(bpy.data.objects['Main_Body']); wardrobe.add_restpos(bpy.data.objects['Main_Shirt']); wardrobe.lead()
ikt = CH.add_ik(rig, C_CH)
a = perf.Actor('lead', root, rig, body, ikt, 400)
a.stance(1, -0.10, 0, 0, 0)
a.legs(1, 'stool'); a.body(1, 4, -6, 8, 2)
for s, sg in (('L', 1), ('R', -1)):
    a.handL(s, 1, (0.30, sg * 0.13, 0.70), (1.0, -sg * 0.15, -0.3), (0, 0, -1), 1.0, 'low'); a.grip(1, s, 'relaxed')
a.fb(1, 'squint', 1)
a.finalize(breathe=False)
sc.frame_set(1); vl.update()
def evc(name):
    dg = bpy.context.evaluated_depsgraph_get(); o = bpy.data.objects[name].evaluated_get(dg); me = o.to_mesh()
    c = sum((o.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices); o.to_mesh_clear(); return c
E_ = (evc('Main_Eye_L') + evc('Main_Eye_R')) / 2; print('EYES', tuple(round(x, 3) for x in E_))
# world: dark studio HDRI for reflections only
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
t = N.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.join(A.PH, 'hdri', 'studio_kontrast_03_2k.hdr'))
L.new(t.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 0.08
A.hide_lib()
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.dof.use_dof = True
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.0
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9
def fire(idxs, e=60.0):
    for i, (piv, front, lt) in enumerate(CAMS):
        on = i in idxs; front['flash'] = 1.0 if on else 0.0; lt.data.energy = e if on else 0.0
def shot(name, loc, tgt, lens, fs):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = fs
    sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)
fire([3], 40.0)
sc.view_settings.exposure = -0.2
shot('booth_macro.png', E_ + Vector((0.55, 0.22, -0.06)), E_ + Vector((0, 0.0, -0.03)), 85, 2.4)
fire([0, 15])
shot('booth_mcu.png', E_ + Vector((1.25, -0.55, -0.35)), E_ + Vector((0, 0.05, -0.12)), 35, 2.8)
fire([5])
shot('booth_wide.png', Vector((2.0, -2.6, 2.1)), Vector((0, 0, 1.1)), 22, 5.6)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'test_booth.blend'))
