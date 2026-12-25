import bpy, sys, os, math
OUT, PH = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4
sc.view_settings.view_transform = 'AgX'
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; Nw = w.node_tree.nodes
t = Nw.new('ShaderNodeTexEnvironment'); w.node_tree.links.new(t.outputs[0], Nw['Background'].inputs[0])
sc.render.resolution_x, sc.render.resolution_y = 2400, 1000; cam.data.lens = 16
for nm in ('canary_wharf', 'potsdamer_platz', 'modern_evening_street', 'urban_street_01', 'wide_street_01'):
    t.image = bpy.data.images.load(os.path.join(PH, 'hdri', nm + '_2k.hdr'))
    for yaw in (0, 90, 180, 270):
        cam.rotation_euler = (math.radians(96), 0, math.radians(yaw))
        sc.render.filepath = os.path.join(OUT, f'city_{nm}_{yaw}.png'); bpy.ops.render.render(write_still=True)
