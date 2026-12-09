import bpy, math, sys
sc=bpy.context.scene
bpy.data.objects["Rescuer"].location.x=1.2
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co); sc.camera=co
co.location=(0.6,-4.5,1.0); co.rotation_euler=(math.radians(90),0,0); cam.lens=35
l=bpy.data.lights.new("s","SUN"); l.energy=4; lo=bpy.data.objects.new("s",l); sc.collection.objects.link(lo); lo.rotation_euler=(0.8,0.2,0.4)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.5,0.7,1,1)
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x=540; sc.render.resolution_y=480
sc.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
