import bpy, math, sys
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]
ao=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; pb=ao.pose.bones
me=[o for o in bpy.data.objects if o.type=='MESH'][0]
sc=bpy.context.scene
R=math.radians
def reset():
    for p in pb: p.rotation_euler=(0,0,0); p.location=(0,0,0)
poses={
 "armsup": {"upperarm.L":(0,0,R(50)),"upperarm.R":(0,0,R(-50)),"forearm.L":(R(-60),0,0),"forearm.R":(R(-60),0,0)},
 "sit": {"thigh.L":(R(-85),0,0),"thigh.R":(R(-85),0,0),"shin.L":(R(85),0,0),"shin.R":(R(85),0,0),"upperarm.L":(R(-20),0,R(-15)),"upperarm.R":(R(-20),0,R(15)),"forearm.L":(R(-50),0,0),"forearm.R":(R(-50),0,0)},
 "walk": {"thigh.L":(R(-30),0,0),"thigh.R":(R(20),0,0),"shin.R":(R(30),0,0),"upperarm.L":(R(20),0,0),"upperarm.R":(R(-20),0,0),"forearm.R":(R(-20),0,0),"head":(R(10),R(20),0)},
}
sc.render.engine='CYCLES'; sc.cycles.samples=8
sc.render.resolution_x=500; sc.render.resolution_y=800
w=sc.world or bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.4,0.6,0.8,1)
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=35
for nm,P in poses.items():
    reset()
    for b,r in P.items(): pb[b].rotation_euler=r
    for view,loc,rot in (("f",(0.4,-3.2,1.1),(88,0,7)),("s",(3.2,-0.6,1.1),(88,0,80))):
        co.location=loc; co.rotation_euler=[R(x) for x in rot]
        sc.render.filepath=f"{out}_{nm}_{view}.png"; bpy.ops.render.render(write_still=True)
