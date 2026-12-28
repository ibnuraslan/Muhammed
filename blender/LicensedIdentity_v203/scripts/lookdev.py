import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import hairfix, wardrobe
from hlib import srgb
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
hairfix.apply()
for n in ('Main_Body', 'Main_Shirt'): wardrobe.add_restpos(bpy.data.objects[n])
wardrobe.lead()
c, drig, mp = wardrobe.make_double(bpy.data.collections['Main'])
sc.collection.children.link(c)
drig.location.y += 0.9
lrig = bpy.data.objects['Main_Rig']; lrig.location.y -= 0.3
# light: key, fill, rim
def area(name, loc, e, size, col='#FFFFFF'):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); sc.collection.objects.link(l)
    l.location = loc; l.data.energy = e; l.data.size = size; l.data.color = srgb(col)
    d = Vector((0, 0.3, 1.4)) - Vector(loc); l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return l
area('Key', (2.2, -1.6, 2.2), 450, 1.2, '#FFE9D2'); area('Fill', (2.5, 2.0, 1.4), 90, 2.0, '#D8E8FF'); area('Rim', (-1.5, 1.8, 2.2), 380, 0.8, '#9FE8FF')
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.03, 0.035, 0.04, 1)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x, sc.render.resolution_y = 540, 960
def shot(name, loc, tgt, lens):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)
shot('ld_full.png', (4.2, 0.3, 1.1), (0, 0.3, 0.95), 32)
shot('ld_face_lead.png', (0.75, -0.3, 1.66), (0.06, -0.3, 1.64), 85)
shot('ld_face_dbl.png', (0.75, 0.9, 1.66), (0.06, 0.9, 1.64), 85)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'lookdev.blend'))
