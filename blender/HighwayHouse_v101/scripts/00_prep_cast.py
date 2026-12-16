import bpy,sys,numpy as np,math
from mathutils import Vector
name,height,out=sys.argv[-3],float(sys.argv[-2]),sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'/home/user/Muhammed/blender/characters/cast/models/{name}.glb')
o=[x for x in bpy.data.objects if x.type=='MESH'][0]
o.name=name; o.data.name=name
bpy.context.view_layer.objects.active=o; o.select_set(True)
m=o.modifiers.new('dec','DECIMATE'); m.ratio=180000/len(o.data.vertices)
bpy.ops.object.modifier_apply(modifier='dec')
s=height/0.981; o.scale=(s,s,s)
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.shade_smooth()
print('VERTS',len(o.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=out)
# renders from 4 sides
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE' if False else 'CYCLES'; sc.cycles.samples=8
sc.render.resolution_x=400; sc.render.resolution_y=800
w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.8,0.8,0.8)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=height*1.1
for nm,(x,y) in {'px':(5,0),'nx':(-5,0),'ny':(0,-5)}.items():
    cam.location=(x,y,height/2); cam.rotation_euler=(Vector((0,0,height/2))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=out.replace('.blend',f'_{nm}.png'); bpy.ops.render.render(write_still=True)
