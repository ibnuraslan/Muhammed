import bpy, sys, math, mathutils
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
ms=[o for o in bpy.context.scene.objects if o.type=='MESH']
keep=sorted(ms,key=lambda o:-len(o.data.polygons))[:2]
for o in list(bpy.context.scene.objects):
    if o not in keep: bpy.data.objects.remove(o)
for o in keep:
    mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
bpy.ops.object.select_all(action='DESELECT')
for o in keep: o.select_set(True)
g=keep[0]; bpy.context.view_layer.objects.active=g
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.join()
bb=[mathutils.Vector(c) for c in g.bound_box]
mn=[min(v[i] for v in bb) for i in range(3)]; mx=[max(v[i] for v in bb) for i in range(3)]
c=mathutils.Vector([(mn[i]+mx[i])/2 for i in range(3)])
s=0.30/max(mx[i]-mn[i] for i in range(3))   # real glove ~30 cm long
for v in g.data.vertices: v.co=(v.co-c)*s
g.name='glove'; g.data.update()
bb=[mathutils.Vector(c) for c in g.bound_box]
print('GDIMS',[round(min(v[i] for v in bb),3) for i in range(3)],[round(max(v[i] for v in bb),3) for i in range(3)])
bpy.ops.wm.save_as_mainfile(filepath=a[1])
sc=bpy.context.scene
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.5
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.render.resolution_x=300; sc.render.resolution_y=300
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=0.4; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
for nm,loc,rot in (('mx',(-2,0,0),(90,0,-90)),('my',(0,-2,0),(90,0,0)),('pz',(0,0,2),(0,0,0))):
    co.location=loc; co.rotation_euler=[math.radians(x) for x in rot]; sc.render.filepath=a[2]+'_'+nm+'.png'; bpy.ops.render.render(write_still=True)
