import bpy, math
from mathutils import Vector
Y0=0.004555
sc=bpy.context.scene
for o in list(sc.objects):
    if o.type in ('LIGHT','CAMERA'): bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.type=='MESH' and o.name!='Leo_Body': o.hide_render=True
m=bpy.data.materials['Leo_Skin']; nt=m.node_tree
tc=[n for n in nt.nodes if n.type=='TEX_IMAGE' and 'color' in n.image.name][0]
em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(tc.outputs['Color'],em.inputs['Color'])
out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; nt.links.new(em.outputs[0],out.inputs['Surface'])
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=False
sc.render.resolution_x=1000; sc.render.resolution_y=1300; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.sensor_fit='VERTICAL'; cd.ortho_scale=0.13
cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
cam.location=(1,Y0,0.895); cam.rotation_euler=Vector((-1,0,0)).to_track_quat('-Z','Y').to_euler()
sc.render.filepath='//look/flat_front.png'; bpy.ops.render.render(write_still=True)
