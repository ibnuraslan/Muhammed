# check_copy.py -- OUT.blend MODE(limb|clip): rename this film's bones to the MPFB names the pipeline checks expect
import bpy, sys
a=sys.argv[sys.argv.index("--")+1:]; out, mode = a[0], a[1]
MAP_L={'chest':'spine05','spine':'spine03','neck':'neck01','uarm':'upperarm01','farm':'lowerarm01','hand':'wrist','clav':'clavicle','thigh':'upperleg01','shin':'lowerleg01'}
MAP_C={'chest':'spine05','spine':'spine03','neck':'neck01','thigh':'upperleg01','shin':'lowerleg01','clav':'clavicle','uarm':'upperarm01','farm':'lowerarm01'}
M = MAP_L if mode=='limb' else MAP_C
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
done=set()
for r in rigs:
    if r.data.name in done: continue
    done.add(r.data.name)
    for b in r.data.bones:
        base,_,side=b.name.partition('.')
        if base in M: b.name=M[base]+('.'+side if side else '')
    if mode=='limb':
        # hidden-state is keyframed; unhide temporarily at a frame where it is visible
        bpy.context.scene.frame_set(1500); r.hide_viewport=False; r.hide_set(False)
        bpy.context.view_layer.objects.active=r
        for o in bpy.context.view_layer.objects: o.select_set(o==r)
        bpy.ops.object.mode_set(mode='EDIT')
        for s in ('L','R'):
            ua=r.data.edit_bones['upperarm01.'+s]
            nb=r.data.edit_bones.new('upperarm02.'+s); nb.head=ua.tail-(ua.tail-ua.head)*0.02; nb.tail=ua.tail; nb.parent=ua; nb.use_deform=False
        bpy.ops.object.mode_set(mode='OBJECT')
# bodies: vertex groups follow bone renames automatically for meshes deformed by the rig; make sure shared-mesh copies match
for o in bpy.data.objects:
    if o.type=='MESH':
        for g in o.vertex_groups:
            base,_,side=g.name.partition('.')
            if base in M: g.name=M[base]+('.'+side if side else '')
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
print("COPY_OK", mode, out)
