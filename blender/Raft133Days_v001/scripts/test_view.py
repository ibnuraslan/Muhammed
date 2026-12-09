import bpy, sys, math
from mathutils import Vector
sc=bpy.context.scene
bpy.data.objects["Rescuer"].location=(50,50,-20)
bpy.data.objects["Sailor"].location=(0,0.25,0.34)
sun=bpy.data.lights.new("Sun","SUN"); sun.energy=4.5; sun.color=(1,0.9,0.78); so=bpy.data.objects.new("Sun",sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(50),0,math.radians(150))
cam=bpy.data.cameras.new("Cam"); co=bpy.data.objects.new("Cam",cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=28
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.render.resolution_x=270; sc.render.resolution_y=480
for i,(loc,tgt) in enumerate([((2.6,-3.2,1.6),(0,0,0.7)),((1.0,-3.0,-1.2),(0,0,-0.3)),((0.5,-1.0,0.9),(0,0.2,1.1))]):
    co.location=loc; d=Vector(tgt)-Vector(loc); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath="//tv_%d.png"%i; bpy.ops.render.render(write_still=True)
