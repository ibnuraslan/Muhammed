import bpy, math
from mathutils import Vector, Euler, Quaternion
R=math.radians
sc=bpy.context.scene; rig=bpy.data.objects["Sailor"]; rig.parent=None
for o in bpy.data.objects:
    if o.name.startswith("Rescuer"): o.hide_render=True
cam=bpy.data.cameras.new("Cam"); co=bpy.data.objects.new("Cam",cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=85
H=rig.matrix_world@rig.data.bones["head"].head_local
co.location=H+Vector((0,-0.9,0.1)); co.rotation_euler=(H+Vector((0,0,0.1))-co.location).to_track_quat('-Z','Y').to_euler()
sun=bpy.data.lights.new("Sun","SUN"); sun.energy=4; so=bpy.data.objects.new("Sun",sun); sc.collection.objects.link(so); so.rotation_euler=(0.9,0,-0.4)
sc.cycles.samples=8; sc.render.resolution_x=160; sc.render.resolution_y=160
tests=[("neutral",[]),("jaw+X",[("jaw",'X',15)]),("jaw-X",[("jaw",'X',-15)]),
 ("oculi01+X",[("oculi01.L",'X',20),("oculi01.R",'X',20)]),("oculi01-X",[("oculi01.L",'X',-20),("oculi01.R",'X',-20)]),
 ("oculi02+X",[("oculi02.L",'X',20),("oculi02.R",'X',20)]),
 ("orb03+X",[("orbicularis03.L",'X',25),("orbicularis03.R",'X',25)]),("orb03-X",[("orbicularis03.L",'X',-25),("orbicularis03.R",'X',-25)]),
 ("orb04+X",[("orbicularis04.L",'X',25),("orbicularis04.R",'X',25)]),
 ("ris03+Z",[("risorius03.L",'Z',20),("risorius03.R",'Z',-20)]),("ris03-Z",[("risorius03.L",'Z',-20),("risorius03.R",'Z',20)]),
 ("lev05+X",[("levator05.L",'X',20),("levator05.R",'X',20)]),("oris04+Z",[("oris04.L",'Z',20),("oris04.R",'Z',-20)]),
 ("oris04-X",[("oris04.L",'X',-20),("oris04.R",'X',-20)]), ("temporalis02",[("temporalis02.L",'X',20),("temporalis02.R",'X',20)]),("special04",[("special04",'X',15)])]
for i,(n,rs) in enumerate(tests):
    for pb in rig.pose.bones: pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0)
    for b,ax,a in rs:
        e=[0,0,0]; e["XYZ".index(ax)]=R(a); rig.pose.bones[b].rotation_euler=e
    sc.render.filepath="//ft/%02d_%s.png"%(i,n); bpy.ops.render.render(write_still=True)
