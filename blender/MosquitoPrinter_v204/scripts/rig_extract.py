import bpy
keep=set(bpy.data.collections['Grafter'].all_objects)
keepn=[o.name for o in keep]
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    if c.name!='Grafter': bpy.data.collections.remove(c)
sc=bpy.context.scene
for c in list(sc.collection.children): sc.collection.children.unlink(c)
g=bpy.data.collections['Grafter']; sc.collection.children.link(g); g.name='Main'
root=bpy.data.objects['Grafter_ROOT']
rig=bpy.data.objects['Main_Rig']
for o in [bpy.data.objects[n] for n in keepn if n!='Grafter_ROOT']:
    o.animation_data_clear()
    if o.type=='MESH' and o.data.shape_keys:
        o.data.shape_keys.animation_data_clear()
        for kb in o.data.shape_keys.key_blocks: kb.value=0
rig.animation_data_clear()
for pb in rig.pose.bones:
    for c in list(pb.constraints): pb.constraints.remove(c)
    pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
mw=rig.matrix_world.copy(); rig.parent=None; rig.matrix_world=mw
bpy.data.objects.remove(root, do_unlink=True)
print('RIG loc',tuple(rig.location),tuple(rig.rotation_euler),tuple(rig.scale))
rig.location=(0,0,rig.location.z) if False else rig.location
# recentre on hips XY
bpy.context.view_layer.update()
h=rig.matrix_world@rig.pose.bones['mixamorig:Hips'].head
rig.location.x-=h.x; rig.location.y-=h.y; rig.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
h=rig.matrix_world@rig.pose.bones['mixamorig:Hips'].head
hd=rig.matrix_world@rig.pose.bones['mixamorig:Head'].tail
print('HIPS',tuple(h),'HEADTOP',tuple(hd))
for o in bpy.data.objects: print(o.name, [m.type for m in o.modifiers])
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/579815722166/scratchpad/w/main_rig.blend', compress=True)
