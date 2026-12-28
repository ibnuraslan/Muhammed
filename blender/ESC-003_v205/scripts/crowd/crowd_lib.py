import bpy, glob, os, math, mathutils, time
S='/tmp/claude-0/s/637868448172/scratchpad'
H={'adam_shah':1.78,'benny_walsh':1.76,'cole_maddox':1.85,'frank_doyle':1.68,'harold_pickett':1.66,'mia_chen':1.65,'leo_hartley':1.86,'child_tee':1.25}
bpy.ops.wm.read_factory_settings(use_empty=True)
col=bpy.data.collections.new('CROWD_LIB'); bpy.context.scene.collection.children.link(col)
for f in sorted(glob.glob(S+'/cast/*.glb')):
    nm=os.path.basename(f)[:-4]; t=time.time()
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    new=[o for o in bpy.data.objects if o not in before]
    me=[o for o in new if o.type=='MESH'][0]
    bpy.ops.object.select_all(action='DESELECT'); me.select_set(True); bpy.context.view_layer.objects.active=me
    me.parent=None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    md=me.modifiers.new('dec','DECIMATE'); md.ratio=14000/len(me.data.polygons)
    bpy.ops.object.modifier_apply(modifier='dec')
    s=H[nm]/0.98; me.scale=(s,s,s); bpy.ops.object.transform_apply(scale=True)
    for o in new:
        if o is not me: bpy.data.objects.remove(o)
    me.name='CR_'+nm; me.data.name='CR_'+nm
    for c in me.users_collection: c.objects.unlink(me)
    col.objects.link(me)
    # textures: downscale to 1024 to save memory
    for m in me.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.size[0]>1024: n.image.scale(1024,1024)
    print('LIB',nm,len(me.data.polygons),round(time.time()-t,1),flush=True)
for im in bpy.data.images: 
    if im.users: im.pack()
bpy.ops.wm.save_as_mainfile(filepath=S+'/crowd_lib.blend')
print('SAVED')
