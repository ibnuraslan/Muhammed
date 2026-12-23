import bpy,sys
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
CY,CZ=float(a[2]),float(a[3]); PB=(a[4] if len(a)>4 else 'Main')+'_Body'
sc=bpy.context.scene
for o in sc.objects:
    if o.type=='MESH' and o.name!=PB: o.hide_render=True
lo=bpy.data.objects[PB]
for m in lo.data.materials:
    nt=m.node_tree; tex=[n for n in nt.nodes if n.type=='TEX_IMAGE' and 'color' in n.image.name.lower()]
    print('MAT',m.name,[n.image.name for n in nt.nodes if n.type=='TEX_IMAGE'])
    if not tex: continue
    em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(tex[0].outputs[0],em.inputs[0])
    out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; nt.links.new(em.outputs[0],out.inputs[0])
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.render.resolution_x=1000; sc.render.resolution_y=1000
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
cam.type='ORTHO'; cam.ortho_scale=0.1; co.location=(1,CY,CZ); co.rotation_euler=(1.5707963,0,1.5707963)
sc.render.filepath=a[1]; bpy.ops.render.render(write_still=True)
