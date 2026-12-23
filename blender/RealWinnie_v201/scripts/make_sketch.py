# make_sketch.py -- ink line drawing of the real black bear among pines (Freestyle, transparent bg) -> assets/sketch.png
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 60
c = coll("S")
ctrl, arm, acts, meshes = rigged("bear", "B", c, 1.0, (0, 0, 0), 60)
nla(arm, [(acts["Stand_Idle_01"], 1, 200)])
pines = imp("pines", 4.5, c=c, only=("SnowTree1_",), join=True)
place(pines, (-1.6, 3.5, 0), 0, 1.0)
p2 = inst(pines, (2.2, 4.5, 0), 40, 0.8, c)
hold = bpy.data.materials.new("H"); hold.use_nodes = True
nt = hold.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); h = nt.nodes.new("ShaderNodeHoldout"); nt.links.new(h.outputs[0], o.inputs[0])
for ob in c.all_objects:
    if ob.type == 'MESH':
        ob.data.materials.clear(); ob.data.materials.append(hold)
bpy.ops.mesh.primitive_plane_add(size=30); g = bpy.context.active_object; g.data.materials.append(hold)
sc.frame_set(40)
cam = bpy.data.cameras.new("c"); cam.lens = 50; co = bpy.data.objects.new("cam", cam); c.objects.link(co); sc.camera = co
co.location = (0.3, -6.5, 1.6); co.rotation_euler = (math.radians(84), 0, math.radians(3))
sc.render.engine = 'CYCLES'; sc.cycles.samples = 4
sc.render.resolution_x, sc.render.resolution_y = 840, 1188
sc.render.film_transparent = True; sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 2.2
vl = sc.view_layers[0]; vl.use_freestyle = True
ls = vl.freestyle_settings.linesets[0] if len(vl.freestyle_settings.linesets) else vl.freestyle_settings.linesets.new('L')
if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('LS')
ls.select_by_visibility = True; ls.select_silhouette = ls.select_border = ls.select_crease = True
ls.linestyle.color = (0.05, 0.1, 0.25)
w = bpy.data.worlds.new("w"); sc.world = w
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = D + "/assets/sketch.png"
bpy.ops.render.render(write_still=True)
