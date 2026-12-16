import bpy, sys, math, mathutils
a=sys.argv[sys.argv.index('--')+1:]
outp=a[0]
sc=bpy.context.scene
o=[o for o in sc.objects if o.type=='MESH'][0]
H=max((o.matrix_world@mathutils.Vector(c)).z for c in o.bound_box)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.0
w.node_tree.nodes['Background'].inputs[0].default_value=(0.6,0.7,0.8,1)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=True
sc.render.resolution_x=500; sc.render.resolution_y=int(500*H/ (H*0.6)) ; sc.render.resolution_y=830
for nm,loc,rot in (('front',(0,-5,H/2),(90,0,0)),('side',(5,0,H/2),(90,0,90))):
    c=bpy.data.cameras.new(nm); c.type='ORTHO'; c.ortho_scale=H*1.05
    co=bpy.data.objects.new(nm,c); sc.collection.objects.link(co); co.location=loc; co.rotation_euler=[math.radians(x) for x in rot]
    sc.camera=co; sc.render.filepath=outp+'_'+nm+'.png'; bpy.ops.render.render(write_still=True)
