import bpy, sys, math
sys.path.insert(0, "scripts"); from c23lib import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
items = [("gull",.6),("gullfly",.9),("tuna",1.0),("smallfish",.3),("watercan",.5),("flashlight",.3),("shark_swim",2.0),("ship",90),("rescueboat",8),("torpedo",3)]
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.6,0.7,0.8,1)
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.render.resolution_x=300; sc.render.resolution_y=300
roots=[]
for n,L in items:
    r,ms,arms,d=import_glb("models/%s.glb"%n, n, L); roots.append((r,L,d)); print("DIM",n,tuple(round(x,3) for x in d))
for r,L,d in roots:
    r.hide_render=True
    for o in r.children_recursive: o.hide_render=True
for i,(r,L,d) in enumerate(roots):
    r.hide_render=False
    for o in r.children_recursive: o.hide_render=False
    for v,(loc,rot) in enumerate([((0,-3,0.5),(90,0,0)),((3,0,0.5),(90,0,90)),((0,0,3),(0,0,0))]):
        co.location=Vector(loc)*L; co.location.z=loc[2]*L if v<2 else 3*L; co.rotation_euler=[math.radians(a) for a in rot]; cam.ortho_scale=L*1.3
        sc.render.filepath="sheet/%s_%d.png"%(items[i][0],v); bpy.ops.render.render(write_still=True)
    r.hide_render=True
    for o in r.children_recursive: o.hide_render=True
